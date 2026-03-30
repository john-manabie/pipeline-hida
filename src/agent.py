import os
import sys
import json
from llm_client import ask_for_json
from code_generator import generate_manim_code
from manim_runner import run_manim

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/agent.py <path_to_markdown>")
        sys.exit(1)
        
    md_path = sys.argv[1]
    
    if not os.path.exists(md_path):
        print(f"File not found: {md_path}")
        sys.exit(1)
        
    with open(md_path, 'r', encoding='utf-8') as f:
        problem_text = f.read()
        
    prompt_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resources", "extraction_prompt.md"))
    with open(prompt_path, 'r', encoding='utf-8') as f:
        extraction_prompt = f.read()
        
    print("=== Step 1: Extracting Geometry JSON ===")
    prompt1 = extraction_prompt.replace("{problem_text}", problem_text)
    
    json_str = ask_for_json(prompt1)
    print("--- Extracted JSON String ---")
    print(json_str)
    
    try:
        json_data = json.loads(json_str)
    except json.JSONDecodeError as e:
        print("Failed to parse JSON from LLM output:", e)
        # Try to salvage if there's syntax mistakes or just exit
        sys.exit(1)
        
    gen_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "output"))
    os.makedirs(gen_dir, exist_ok=True)
    out_script = os.path.join(gen_dir, "generated_scene.py")
    
    print("\n=== Step 2: Generating Deterministic Manim Code ===")
    py_code = generate_manim_code(json_data)
    
    with open(out_script, "w", encoding='utf-8') as f:
        f.write(py_code)
        
    print("--- Generated Code saved to output/generated_scene.py ---")
    
    print("\n=== Step 3: Running Manim ===")
    err = run_manim(out_script, "GeometryScene")
    
    if not err:
        print("\nSuccess! Manim video generated successfully.")
    else:
        print("\nManim Execution Error:")
        print(err)

if __name__ == "__main__":
    main()
