import os
import sys
import json
import argparse
from llm_client import ask_for_json
from code_generator import generate_manim_code
from manim_runner import run_manim

def main():
    parser = argparse.ArgumentParser(description="Run the agent pipeline for Manim or TikZ.")
    parser.add_argument("input_file", help="Path to the input markdown file.")
    parser.add_argument("--engine", choices=["manim", "tikz"], default="manim", help="Rendering engine to use.")
    args = parser.parse_args()

    md_path = args.input_file

    if not os.path.exists(md_path):
        print(f"File not found: {md_path}")
        sys.exit(1)

    # Derive names from input filename
    base_name = os.path.splitext(os.path.basename(md_path))[0]
    mock_name = base_name + ".json"

    with open(md_path, 'r', encoding='utf-8') as f:
        problem_text = f.read()

    # Step 1: Extracting Geometry JSON
    print(f"=== Step 1: Extracting Geometry JSON (Engine: {args.engine}) ===")
    prompt_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resources", "extraction_prompt.md"))
    if not os.path.exists(prompt_path):
        # Fallback if resources path is different
        prompt_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Documents", "code_generation_spec.md"))
    
    with open(prompt_path, 'r', encoding='utf-8') as f:
        extraction_prompt = f.read()

    prompt1 = extraction_prompt.replace("{problem_text}", problem_text)
    json_str = ask_for_json(prompt1, mock_name=mock_name)
    
    try:
        json_data = json.loads(json_str)
    except json.JSONDecodeError as e:
        print("Failed to parse JSON from LLM output:", e)
        sys.exit(1)

    # Setup output directory
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    gen_dir = os.path.join(project_root, "output")
    os.makedirs(gen_dir, exist_ok=True)

    if args.engine == "manim":
        # --- Manim Pipeline ---
        print(f"\n=== Step 2: Generating Manim Code ===")
        py_code = generate_manim_code(json_data)
        out_script = os.path.join(gen_dir, base_name + ".py")
        
        with open(out_script, "w", encoding='utf-8') as f:
            f.write(py_code)
        print(f"--- Generated Code saved to {out_script} ---")

        print("\n=== Step 3: Running Manim ===")
        # Note: We assume 'GeometryScene' is the standard class name for Manim
        err = run_manim(out_script, "GeometryScene")
        if not err:
            print("\nSuccess! Manim video generated successfully.")
        else:
            print("\nManim Execution Error:")
            print(err)

    elif args.engine == "tikz":
        # --- TikZ Pipeline ---
        # We need to import tikz_runner here to avoid error if it doesn't exist yet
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
            print("\nError: tikz_runner.py not found. Please implement it first.")
            sys.exit(1)

if __name__ == "__main__":
    main()
