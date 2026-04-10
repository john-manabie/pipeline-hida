import math
import os
import re
import json
import subprocess
from llm_client import call_llm, is_mock_mode

MAX_RETRIES = 3


def ask_for_latex_code(prompt: str, mock_name: str = "tikz_mock.tex") -> str:
    """Gets LaTeX code from LLM and cleans up markdown fences."""
    res = call_llm(prompt, mock_name=mock_name)
    match = re.search(r"```latex(.*?)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```(.*?)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    return res.strip()


def _parse_pdflatex_errors(log_text: str) -> list:
    """Extracts error lines and their context from a pdflatex log."""
    errors = []
    lines = log_text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("!"):
            errors.append(line)
            # Append the next few lines for context (l.NN references etc.)
            for j in range(i + 1, min(i + 4, len(lines))):
                ctx = lines[j]
                if ctx.strip():
                    errors.append(ctx)
                if re.match(r"l\.\d+", ctx):
                    break
        elif "Emergency stop" in line:
            errors.append(line)
    return errors


def _parse_pdflatex_warnings(log_text: str) -> list:
    """Extracts Overfull/Underfull hbox warnings from a pdflatex log."""
    warnings = []
    for line in log_text.splitlines():
        if line.startswith("Overfull") or line.startswith("Underfull"):
            warnings.append(line)
    return warnings


def _build_correction_prompt(base_prompt: str, latex_code: str, errors: list) -> str:
    """Wraps the original prompt with a correction request including error context."""
    error_block = "\n".join(errors)
    return (
        f"{base_prompt}\n\n"
        f"The previous attempt produced the following LaTeX code:\n"
        f"```latex\n{latex_code}\n```\n\n"
        f"It failed to compile with these pdflatex errors:\n"
        f"```\n{error_block}\n```\n\n"
        f"Please fix every error and return corrected LaTeX code only."
    )


def _minimal_tikz_from_json(json_data: dict) -> str:
    """
    Generates a minimal but valid TikZ figure from JSON data.
    Used as a fallback when no mock .tex file exists and no API key is set.
    Renders the geometry points connected in order with labels.
    """
    points = json_data.get("fixed_points", json_data.get("points", {}))
    title = json_data.get("title", json_data.get("problem_id", ""))

    lines = [
        r"\documentclass[tikz,border=12pt]{standalone}",
        r"\usepackage{tikz}",
        r"\usepackage{amsmath}",
        r"\begin{document}",
        r"\begin{tikzpicture}[scale=0.8]",
    ]

    pt_names = list(points.keys())
    n = len(pt_names)

    if n > 0:
        for name in pt_names:
            coords = points[name]
            if isinstance(coords, (list, tuple)) and len(coords) >= 2:
                x, y = float(coords[0]), float(coords[1])
            else:
                # Fallback: place on unit circle
                idx = pt_names.index(name)
                angle = 2 * math.pi * idx / n
                x, y = 2 * math.cos(angle), 2 * math.sin(angle)
            lines.append(f"  \\coordinate ({name}) at ({x},{y});")

        # Draw polygon
        path = " -- ".join(f"({name})" for name in pt_names) + " -- cycle"
        lines.append(f"  \\draw[thick] {path};")

        # Vertices and labels
        for name in pt_names:
            lines.append(f"  \\fill ({name}) circle (2.5pt);")
            lines.append(f"  \\node[above right=3pt] at ({name}) {{${name}$}};")
    else:
        lines.append(r"  \node at (0,0) {(no geometry data)};")

    if title:
        # Place title below the figure
        lines.append(f"  \\node[below=8pt] at (current bounding box.south) {{\\small {title}}};")

    lines += [r"\end{tikzpicture}", r"\end{document}"]
    return "\n".join(lines)


def run_tikz(json_data: dict, base_name: str, out_dir: str) -> str:
    """
    Generates TikZ LaTeX code via LLM, compiles with pdflatex, and retries
    up to MAX_RETRIES times on compilation failure (API mode only).
    Converts the output PDF to PNG when successful.

    Returns None on success, or an error message string on final failure.
    """
    prompt_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "prompts", "tikz_generation.md")
    )
    if not os.path.exists(prompt_path):
        return f"Error: TikZ prompt file not found at {prompt_path}"

    with open(prompt_path, "r", encoding="utf-8") as f:
        tikz_prompt_base = f.read()

    json_str = json.dumps(json_data, ensure_ascii=False, indent=2)
    base_prompt = (
        f"{tikz_prompt_base}\n\n"
        f"Here is the structured JSON data:\n{json_str}\n\n"
        f"Please generate the LaTeX code."
    )

    mock_name = base_name + ".tex"
    mock = is_mock_mode()
    current_prompt = base_prompt
    latex_code = None

    # ---- Determine retry budget ----
    # In mock mode the LLM is unavailable, so retrying cannot fix errors.
    max_attempts = 1 if mock else MAX_RETRIES

    for attempt in range(1, max_attempts + 1):
        # --- Step 1: Obtain LaTeX code ---
        if attempt == 1:
            try:
                latex_code = ask_for_latex_code(current_prompt, mock_name=mock_name)
            except FileNotFoundError:
                print(
                    f"[tikz_runner] Warning: mock file '{mock_name}' not found. "
                    f"Falling back to auto-generated stub."
                )
                latex_code = _minimal_tikz_from_json(json_data)
        else:
            # Retry: call LLM with correction context (API mode only)
            try:
                latex_code = ask_for_latex_code(current_prompt, mock_name=mock_name)
            except Exception as e:
                return f"Error getting corrected code on attempt {attempt}: {e}"

        # --- Step 2: Write .tex file ---
        out_tex = os.path.join(out_dir, f"{base_name}.tex")
        with open(out_tex, "w", encoding="utf-8") as f:
            f.write(latex_code)
        print(f"[tikz_runner] Attempt {attempt}/{max_attempts}: LaTeX written to {out_tex}")

        # --- Step 3: Run pdflatex ---
        try:
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", f"-output-directory={out_dir}", out_tex],
                capture_output=True,
                text=True,
                errors="replace",
            )
        except FileNotFoundError:
            return "Error: pdflatex not found. Please ensure LaTeX is installed and in PATH."
        except Exception as e:
            return f"Unexpected error running pdflatex: {e}"

        log_output = result.stdout + result.stderr

        if result.returncode == 0:
            # Report any layout warnings even on success
            warnings = _parse_pdflatex_warnings(log_output)
            if warnings:
                print(f"[tikz_runner] Layout warnings ({len(warnings)} Overfull/Underfull):")
                for w in warnings[:5]:
                    print(f"  {w}")
            break  # Compilation succeeded

        # --- Compilation failed ---
        errors = _parse_pdflatex_errors(log_output)
        if not errors:
            errors = [f"pdflatex exited with code {result.returncode} (no specific error line found)"]

        print(f"[tikz_runner] Attempt {attempt} FAILED:")
        for e in errors[:6]:
            print(f"  {e}")

        if attempt < max_attempts:
            print(f"[tikz_runner] Retrying with correction prompt ({attempt}/{max_attempts})...")
            current_prompt = _build_correction_prompt(base_prompt, latex_code, errors)
        else:
            return (
                f"pdflatex failed after {max_attempts} attempt(s).\n"
                f"Last errors:\n" + "\n".join(errors)
            )

    # --- Verify PDF exists ---
    out_pdf = os.path.join(out_dir, f"{base_name}.pdf")
    if not os.path.exists(out_pdf):
        return "Error: pdflatex reported success but PDF file was not found."
    print(f"[tikz_runner] PDF generated: {out_pdf}")

    # --- Convert PDF to PNG (macOS sips) ---
    out_png = os.path.join(out_dir, f"{base_name}.png")
    try:
        conv = subprocess.run(
            ["sips", "-s", "format", "png", out_pdf, "--out", out_png],
            capture_output=True,
            text=True,
            errors="replace",
        )
        if conv.returncode == 0:
            print(f"[tikz_runner] PNG generated: {out_png}")
        else:
            print(f"[tikz_runner] Warning: PNG conversion failed: {conv.stderr.strip()}")
    except FileNotFoundError:
        print("[tikz_runner] Warning: sips not found, skipping PNG conversion.")

    return None
