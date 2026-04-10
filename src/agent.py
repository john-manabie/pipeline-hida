import os
import sys
import json
import re
import argparse
from llm_client import ask_for_json
from code_generator import generate_manim_code
from manim_runner import run_manim

# Matches {{image:\[FigureID\]}} tags (FigureID may contain \_ escapes)
IMG_TAG_RE = re.compile(r'\{\{image:\\\[(.+?)\\\]\}\}')

# Matches a content label that introduces a "大問" (no - suffix after the number).
# Examples that MATCH:   【設問文】24   【設問文】25   【設問文】26
# Examples that DON'T:   【設問文】24-(1)   【解説】25-(2)   【正解】25-(2)
_MAIN_LABEL_RE = re.compile(r'【[^】]+】\d+(?![\d\-])')

# Matches the start of ANY content label line (used as a backward-context boundary).
# The \n anchor keeps it to line-starts so mid-line brackets aren't false-matched.
_ANY_LABEL_BOUNDARY_RE = re.compile(r'\n【[^】]+】')


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _unescape_fig_id(raw: str) -> str:
    """Convert \\_ → _ and drop remaining lone backslashes from a figure ID."""
    return raw.replace('\\_', '_').replace('\\', '')


def _safe_filename(raw_id: str) -> str:
    """
    Return a filesystem-safe base name for *raw_id* (the captured tag content,
    still containing LaTeX escape sequences like \\_).
    Keeps Japanese chars, alphanumerics, hyphens, and underscores.
    """
    name = _unescape_fig_id(raw_id)
    # Replace characters that are problematic on most filesystems
    name = re.sub(r'[^\w\u3000-\u9fff\uff00-\uffef\-]', '_', name)
    return name


def _load_extraction_prompt() -> str:
    """Load the figure-extraction prompt template (contains {problem_text})."""
    prompt_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "resources", "extraction_prompt.md")
    )
    if not os.path.exists(prompt_path):
        # Legacy fallback location
        prompt_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "Documents", "code_generation_spec.md")
        )
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()


def _extract_image_blocks(text: str) -> list:
    """
    Scan *text* for all ``{{image:\\[ID\\]}}`` tags and build a context
    window for each one to pass to the extraction LLM.

    Context window rules
    --------------------
    Forward (before tag):
      Go back to the nearest **大問-level** content label — i.e. a label of
      the form ``【...】N`` where N is a bare integer with no ``-`` suffix
      (e.g. ``【設問文】24``).  Sub-question labels like ``【設問文】24-(1)``
      are skipped.  If no such label exists before this tag, fall back to the
      end of the previous image tag (or document start for the first tag).

    Backward (after tag):
      Include everything up to the next content label line (``\\n【...】``)
      or the next image tag, whichever comes first.  This captures the alt-text
      description and any immediately following figure-specific text, but stops
      before unrelated sections.

    Returns a list of dicts:
      fig_id    : human-readable figure ID (backslash-escapes removed)
      safe_name : filesystem-safe base name
      context   : combined forward + backward text for the LLM
      start/end : character offsets of the tag itself in *text*
    """
    results = []
    matches = list(IMG_TAG_RE.finditer(text))

    for i, m in enumerate(matches):
        raw_id = m.group(1)
        fig_id = _unescape_fig_id(raw_id)
        safe_name = _safe_filename(raw_id)

        # ---- Forward context: back to nearest 大問 label ----
        text_before = text[: m.start()]
        main_labels = list(_MAIN_LABEL_RE.finditer(text_before))
        if main_labels:
            # Use the last (nearest) 大問 label as the starting point
            forward_start = main_labels[-1].start()
        else:
            # No 大問 label found; fall back to end of previous tag or doc start
            forward_start = matches[i - 1].end() if i > 0 else 0
        context_before = text_before[forward_start:].strip()

        # ---- Backward context: until next label line or next image tag ----
        text_after = text[m.end():]
        end_bwd = len(text_after)

        label_boundary = _ANY_LABEL_BOUNDARY_RE.search(text_after)
        if label_boundary:
            end_bwd = min(end_bwd, label_boundary.start())

        img_boundary = IMG_TAG_RE.search(text_after)
        if img_boundary:
            end_bwd = min(end_bwd, img_boundary.start())

        context_after = text_after[:end_bwd].strip()

        # ---- Combine ----
        context = context_before
        if context_after:
            context += "\n" + context_after

        results.append({
            "fig_id": fig_id,
            "safe_name": safe_name,
            "context": context,
            "start": m.start(),
            "end": m.end(),
        })

    return results


# ---------------------------------------------------------------------------
# Multi-image pipeline
# ---------------------------------------------------------------------------

def run_multi_image(problem_text: str, base_name: str, engine: str) -> None:
    """
    Process a document that contains multiple ``{{image:\\[...\\]}}`` tags.

    For each tag:
    1. Extract the surrounding context as problem text for the LLM.
    2. Call the extraction LLM to get geometry JSON.
    3. Generate a TikZ/Manim image.
    4. Collect results and write an output Markdown file.
    """
    blocks = _extract_image_blocks(problem_text)
    if not blocks:
        print("No {{image:}} tags found in the input file.")
        sys.exit(1)

    print(f"Found {len(blocks)} {{{{image:}}}} tag(s).")

    extraction_prompt_tmpl = _load_extraction_prompt()
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    gen_dir = os.path.join(project_root, "output", base_name)
    os.makedirs(gen_dir, exist_ok=True)

    # fig_id → relative path of generated image (for output Markdown)
    image_paths: dict = {}

    for idx, block in enumerate(blocks):
        fig_id = block["fig_id"]
        safe_name = block["safe_name"]
        context = block["context"]

        print(f"\n=== [{idx + 1}/{len(blocks)}] {fig_id} ===")

        # ---- Step 1: Extract geometry JSON ----
        prompt = extraction_prompt_tmpl.replace("{problem_text}", context)
        mock_json_name = f"{base_name}_{safe_name}.json"

        try:
            json_str = ask_for_json(prompt, mock_name=mock_json_name)
            json_data = json.loads(json_str)
        except FileNotFoundError:
            print(
                f"  [WARN] Mock file '{mock_json_name}' not found — "
                f"using empty geometry stub for {fig_id}."
            )
            json_data = {"points": {}, "lines": [], "explanations": []}
        except json.JSONDecodeError as e:
            print(f"  [ERROR] JSON parse failed for {fig_id}: {e} — skipping.")
            continue

        # ---- Step 2: Generate image ----
        if engine == "tikz":
            try:
                from tikz_runner import run_tikz
            except ImportError:
                print("  [ERROR] tikz_runner not found.")
                continue

            err = run_tikz(json_data, safe_name, gen_dir)
            if err:
                print(f"  [ERROR] TikZ failed for {fig_id}: {err}")
                continue

            img_abs = os.path.join(gen_dir, f"{safe_name}.png")

        elif engine == "manim":
            py_code = generate_manim_code(json_data)
            out_script = os.path.join(gen_dir, f"{safe_name}.py")
            with open(out_script, "w", encoding="utf-8") as f:
                f.write(py_code)
            err = run_manim(out_script, "GeometryScene")
            if err:
                print(f"  [ERROR] Manim failed for {fig_id}: {err}")
                continue
            # Manim generates a video, not a PNG; store the script path
            img_abs = out_script

        else:
            print(f"  [ERROR] Unknown engine: {engine}")
            continue

        img_rel = os.path.relpath(img_abs, project_root)
        image_paths[fig_id] = img_rel
        print(f"  => {img_abs}")

    # ---- Step 3: Write output Markdown ----
    _write_output_markdown(problem_text, blocks, image_paths, base_name, gen_dir)


def _write_output_markdown(
    original_text: str,
    blocks: list,
    image_paths: dict,
    base_name: str,
    gen_dir: str,
) -> None:
    """
    Replace each ``{{image:\\[ID\\]}}`` tag in *original_text* with an
    inline Markdown image reference ``![ID](path)``.
    Writes the result to ``<gen_dir>/<base_name>_output.md``.
    """
    result = original_text

    # Process in reverse order so earlier offsets remain valid
    for block in reversed(blocks):
        fig_id = block["fig_id"]
        img_path = image_paths.get(fig_id)

        if img_path:
            replacement = f"![{fig_id}]({img_path})"
        else:
            replacement = f"<!-- image generation failed: {fig_id} -->"

        result = result[: block["start"]] + replacement + result[block["end"] :]

    out_md = os.path.join(gen_dir, f"{base_name}_output.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(result)
    print(f"\nOutput Markdown: {out_md}")


# ---------------------------------------------------------------------------
# Single-image pipeline (original flow, kept for backward compatibility)
# ---------------------------------------------------------------------------

def run_single_image(
    problem_text: str, base_name: str, engine: str, gen_dir: str
) -> None:
    """Original single-document → single-image flow."""
    mock_name = base_name + ".json"

    print(f"=== Step 1: Extracting Geometry JSON (Engine: {engine}) ===")
    extraction_prompt = _load_extraction_prompt()
    prompt1 = extraction_prompt.replace("{problem_text}", problem_text)
    json_str = ask_for_json(prompt1, mock_name=mock_name)

    try:
        json_data = json.loads(json_str)
    except json.JSONDecodeError as e:
        print("Failed to parse JSON from LLM output:", e)
        sys.exit(1)

    if engine == "manim":
        print(f"\n=== Step 2: Generating Manim Code ===")
        py_code = generate_manim_code(json_data)
        out_script = os.path.join(gen_dir, base_name + ".py")
        with open(out_script, "w", encoding="utf-8") as f:
            f.write(py_code)
        print(f"--- Generated Code saved to {out_script} ---")

        print("\n=== Step 3: Running Manim ===")
        err = run_manim(out_script, "GeometryScene")
        if not err:
            print("\nSuccess! Manim video generated successfully.")
        else:
            print("\nManim Execution Error:")
            print(err)

    elif engine == "tikz":
        try:
            from tikz_runner import run_tikz
            print(f"\n=== Step 2: Generating TikZ LaTeX Code ===")
            err = run_tikz(json_data, base_name, gen_dir)
            if not err:
                print("\nSuccess! TikZ PDF/PNG generated successfully.")
            else:
                print("\nTikZ Execution Error:")
                print(err)
        except ImportError:
            print("\nError: tikz_runner.py not found.")
            sys.exit(1)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Run the agent pipeline for Manim or TikZ."
    )
    parser.add_argument("input_file", help="Path to the input markdown file.")
    parser.add_argument(
        "--engine",
        choices=["manim", "tikz"],
        default="tikz",
        help="Rendering engine to use (default: tikz).",
    )
    args = parser.parse_args()

    md_path = args.input_file
    if not os.path.exists(md_path):
        print(f"File not found: {md_path}")
        sys.exit(1)

    base_name = os.path.splitext(os.path.basename(md_path))[0]

    with open(md_path, "r", encoding="utf-8") as f:
        problem_text = f.read()

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    gen_dir = os.path.join(project_root, "output")
    os.makedirs(gen_dir, exist_ok=True)

    # Auto-detect: use multi-image mode when {{image:}} tags are present
    if IMG_TAG_RE.search(problem_text):
        print(f"Multi-image mode: {{{{image:}}}} tags detected in '{md_path}'.")
        run_multi_image(problem_text, base_name, args.engine)
    else:
        run_single_image(problem_text, base_name, args.engine, gen_dir)


if __name__ == "__main__":
    main()
