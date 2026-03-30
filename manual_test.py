import os
import sys
sys.path.append(os.path.abspath("src"))
from code_generator import generate_manim_code
from manim_runner import run_manim

mock_json = {
  "points": {
    "O": [0, 0],
    "A": [0, 3.5],
    "B": [-3, -1.5],
    "C": [3.5, 0.4],
    "D": [2.7, 2.2]
  },
  "lines": [
    ["A", "B"],
    ["B", "C"],
    ["C", "D"],
    ["D", "A"],
    ["A", "C"]
  ],
  "circles": [
    { "center": "O", "radius": 3.6 }
  ],
  "polygons": {
    "ABCD": {
      "points": ["A", "B", "C", "D"],
      "color": "YELLOW"
    }
  },
  "labels": {
    "lines": {
      "A-B": "6",
      "B-C": "7",
      "C-D": "2",
      "D-A": "3",
      "A-C": "\\sqrt{22}"
    },
    "points": {
      "A": "A",
      "B": "B",
      "C": "C",
      "D": "D"
    }
  },
  "explanations": [
    {
      "text": "円に内接する四角形ABCDを考えます。",
      "show_circles": [0],
      "show_points": ["O", "A", "B", "C", "D"],
      "show_lines": ["A-B", "B-C", "C-D", "D-A"],
      "show_point_labels": ["A", "B", "C", "D"],
      "show_line_labels": []
    },
    {
      "text": "辺の長さは $AB=6, BC=7, CD=2, DA=3$ です。",
      "show_circles": [],
      "show_points": [],
      "show_lines": [],
      "show_point_labels": [],
      "show_line_labels": ["A-B", "B-C", "C-D", "D-A"]
    },
    {
      "text": "三角形ABCとADCの両方で余弦定理を用い、$AC^2$を2通りで表します。",
      "show_lines": ["A-C"]
    },
    {
      "text": "連立して解くことで、$\\cos B = \\frac{3}{4}$ が得られます。"
    },
    {
      "text": "代入して計算を進めると $AC = \\sqrt{22}$ となります。",
      "show_line_labels": ["A-C"]
    },
    {
      "text": "面積$S$は、三角形ABC と 三角形ADC の和です。"
    },
    {
      "text": "したがって、面積$S$は $6\\sqrt{7}$ です。",
      "show_polygons": ["ABCD"]
    }
  ]
}

gen_dir = os.path.abspath("output")
os.makedirs(gen_dir, exist_ok=True)
out_script = os.path.join(gen_dir, "generated_scene.py")

py_code = generate_manim_code(mock_json)
with open(out_script, "w", encoding='utf-8') as f:
    f.write(py_code)

print("Generated Code saved to output/generated_scene.py")
err = run_manim(out_script, "GeometryScene")
if not err:
    print("Success! Manim video generated successfully.")
else:
    print("Error:\n", err)
