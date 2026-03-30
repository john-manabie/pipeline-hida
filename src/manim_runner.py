import subprocess
import os
import sys

def run_manim(script_path: str, scene_name: str = "GeometryScene") -> str:
    """
    Runs manim script.
    Looks for the .venv/bin/manim executable.
    Returns:
        err_msg (str): Error message if any, else empty string.
    """
    venv_manim = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".venv", "bin", "manim"))
    if not os.path.exists(venv_manim):
        # Fallback to global manim
        venv_manim = "manim"
    
    # Run in media directory or project root
    cmd = [venv_manim, script_path, scene_name, "-p", "-ql"]
    
    try:
        # cwd should be the parent dir of src
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        result = subprocess.run(cmd, cwd=project_root, capture_output=True, text=True)
        
        if result.returncode != 0:
            return result.stderr.strip() or result.stdout.strip()
        return "" # Success
    except Exception as e:
        return str(e)
