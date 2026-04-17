import json
import os

mock_dir = "resources/mock_responses"
os.makedirs(mock_dir, exist_ok=True)

# 11-(1)
json_13 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": []
}
json_ans_11_1 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": [{"expr": "-2*x + 3", "color": "BLUE", "label": "y=-2x+3"}]
}

# 11-(2)
json_14 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": []
}
json_ans_11_2 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": [{"expr": "0.5*x - 2", "color": "BLUE", "label": "y=x/2-2"}]
}

# 11-(3)
json_15 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": []
}
json_ans_11_3 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 7], "y_range": [-3, 7], "x_step": 1, "y_step": 1 },
  "functions": [{"expr": "0.8*x + 2", "color": "BLUE", "label": "y=4/5x+2"}]
}

# 11-(4)
json_16 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": []
}
json_ans_11_4 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": [{"expr": "-0.666*x - 2", "color": "BLUE", "label": "y=-2/3x-2"}]
}

# 12
json_17 = {
  "type": "function_graph",
  "axes_config": { "x_range": [-5, 5], "y_range": [-5, 5], "x_step": 1, "y_step": 1 },
  "functions": [
    {"expr": "x + 1", "color": "RED", "label": "1"},
    {"expr": "-0.5*x", "color": "BLUE", "label": "2"},
    {"expr": "-2", "color": "GREEN", "label": "3"}
  ]
}

# 13 -> 15 use existing check20 files
import shutil

mappings = {
    "test_sample02_図版13.json": json_13,
    "test_sample02_図版_正解_11-1.json": json_ans_11_1,
    "test_sample02_図版14.json": json_14,
    "test_sample02_図版_正解_11-2.json": json_ans_11_2,
    "test_sample02_図版15.json": json_15,
    "test_sample02_図版_正解_11-3.json": json_ans_11_3,
    "test_sample02_図版16.json": json_16,
    "test_sample02_図版_正解_11-4.json": json_ans_11_4,
    "test_sample02_図版17.json": json_17
}

for filename, data in mappings.items():
    with open(os.path.join(mock_dir, filename), "w") as f:
        json.dump(data, f, indent=2)

shutil.copy(os.path.join(mock_dir, "check20_13.json"), os.path.join(mock_dir, "test_sample02_図版18.json"))
shutil.copy(os.path.join(mock_dir, "check20_14_1.json"), os.path.join(mock_dir, "test_sample02_図版19.json"))
shutil.copy(os.path.join(mock_dir, "check20_14_2.json"), os.path.join(mock_dir, "test_sample02_図版20.json"))
shutil.copy(os.path.join(mock_dir, "check20_14_3.json"), os.path.join(mock_dir, "test_sample02_図版21.json"))
