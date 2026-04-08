import os
import re
import json
import subprocess
from llm_client import call_llm

def ask_for_latex_code(prompt: str, mock_name: str = "tikz_mock.tex") -> str:
    """Gets LaTeX code from LLM and cleans up markdown blocks."""
    res = call_llm(prompt, mock_name=mock_name)
    match = re.search(r"```latex(.*?)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```(.*?)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    return res.strip()

def run_tikz(json_data: dict, base_name: str, out_dir: str) -> str:
    """
    Generates TikZ (LaTeX) code using LLM, writes it to a file,
    and runs pdflatex to generate a PDF.
    
    Returns None if successful, otherwise returns an error message.
    """
    prompt_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "prompts", "tikz_generation.md"))
    if not os.path.exists(prompt_path):
        return f"Error: TikZ prompt file not found at {prompt_path}"
        
    with open(prompt_path, 'r', encoding='utf-8') as f:
        tikz_prompt_base = f.read()
        
    json_str = json.dumps(json_data, ensure_ascii=False, indent=2)
    prompt = f"{tikz_prompt_base}\n\nHere is the structured JSON data:\n{json_str}\n\nPlease generate the LaTeX code."
    
    # In mock mode, we might need a dummy tex file or just let the LLM mock return something.
    # We will pass a mock_name assuming the user might create one later, or it will just fail if not found.
    # To prevent immediate crash in mock mode if the mock file doesn't exist, we can handle it or just pass base_name + ".tex".
    mock_name = base_name + ".tex"
    try:
        latex_code = ask_for_latex_code(prompt, mock_name=mock_name)
    except FileNotFoundError:
        # Fallback if no specific mock exists: we just create a minimal working tex file
        print(f"[tikz_runner] Warning: Mock file {mock_name} not found. Using a default minimal TikZ code.")
        latex_code = "\\documentclass[tikz]{standalone}\n\\begin{document}\n\\begin{tikzpicture}\n\\draw (0,0) circle (1);\n\\end{tikzpicture}\n\\end{document}"
    
    out_tex = os.path.join(out_dir, f"{base_name}.tex")
    with open(out_tex, "w", encoding='utf-8') as f:
        f.write(latex_code)
        
    print(f"--- Generated LaTeX Code saved to {out_tex} ---")
    print(f"--- Running pdflatex on {base_name}.tex ---")
    
    try:
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", f"-output-directory={out_dir}", out_tex],
            capture_output=True,
            text=True,
            errors="replace"
        )
        if result.returncode != 0:
            return f"pdflatex failed with return code {result.returncode}:\n{result.stdout}\n{result.stderr}"
    except FileNotFoundError:
        return "Error: pdflatex command not found. Please ensure LaTeX is installed and in your PATH."
    except Exception as e:
        return f"Unexpected error running pdflatex: {e}"
        
    # Optional: convert PDF to PNG if pdftocairo is available
    out_pdf = os.path.join(out_dir, f"{base_name}.pdf")
    if os.path.exists(out_pdf):
        print(f"PDF successfully generated at {out_pdf}")
        out_png = os.path.join(out_dir, f"{base_name}.png")
        try:
            # Using sips (macOS built-in) to convert PDF to PNG
            result = subprocess.run(
                ["sips", "-s", "format", "png", out_pdf, "--out", out_png],
                capture_output=True,
                text=True,
                errors="replace"
            )
            if result.returncode == 0:
                print(f"PNG successfully generated at {out_png}")
            else:
                print(f"Warning: PNG conversion using sips failed: {result.stderr}")
        except FileNotFoundError:
            print("Warning: sips command not found, skipping PNG conversion.")
    else:
        return "Error: pdflatex succeeded but PDF file was not found."
        
    return None
