import json

def generate_manim_code(json_data: dict) -> str:
    """
    Generates a deterministic Manim python script based on the provided geometry JSON,
    synchronizing geometry creation with explanation steps.
    """
    lines_code = []
    lines_code.append("from manim import *")
    lines_code.append("import numpy as np")
    lines_code.append("")
    lines_code.append("class GeometryScene(Scene):")
    lines_code.append("    def construct(self):")
    lines_code.append("        scale_factor = 0.8")
    lines_code.append("")
    
    # 1. SETUP PHASE: Pre-define all Mobjects without playing them
    
    points = json_data.get("points", {})
    if not points:
        lines_code.append("        pass")
        return "\n".join(lines_code)
        
    lines_code.append("        # --- Object Instantiation ---")
    for pt_name, coords in points.items():
        if len(coords) >= 2:
            x, y = coords[0], coords[1]
            lines_code.append(f"        {pt_name}_coord = np.array([{x}, {y}, 0]) * scale_factor")
            lines_code.append(f"        dot_{pt_name} = Dot({pt_name}_coord, color=YELLOW)")
            
    lines_code.append("")
    
    labels = json_data.get("labels", {})
    pt_labels = labels.get("points", {})
    
    for pt_name in points.keys():
        direction = "DOWN" if pt_name == "O" else "UP"
        lbl_text = pt_labels.get(pt_name, pt_name)
        lines_code.append(f"        label_{pt_name} = MathTex(r\"{lbl_text}\").next_to(dot_{pt_name}, {direction})")

    lines_code.append("")
    
    circles = json_data.get("circles", [])
    for idx, c in enumerate(circles):
        center = c.get("center")
        r = c.get("radius", 1.0)
        if center in points:
            lines_code.append(f"        circle_{idx} = Circle(radius={r} * scale_factor, color=WHITE).move_to({center}_coord)")
            
    lines_code.append("")
    
    polygons = json_data.get("polygons", {})
    for poly_name, poly_data in polygons.items():
        p_names = poly_data.get("points", [])
        color = poly_data.get("color", "YELLOW")
        if all(p in points for p in p_names):
            lines_code.append(f"        points_for_{poly_name} = [{'_coord, '.join(p_names)}_coord]")
            lines_code.append(f"        poly_{poly_name} = Polygon(*points_for_{poly_name}, color={color}, stroke_width=2, fill_opacity=0.2)")
            lines_code.append(f"        hatch_lines_{poly_name} = VGroup()")
            lines_code.append(f"        for i in np.arange(-10, 10, 0.4):")
            lines_code.append(f"            hatch_lines_{poly_name}.add(Line(UP*10 + RIGHT*(i-10), DOWN*10 + RIGHT*(i+10), color={color}, stroke_width=2))")
            lines_code.append(f"        hatched_{poly_name} = Intersection(hatch_lines_{poly_name}, poly_{poly_name}, color={color}, fill_opacity=0)")
            lines_code.append(f"        group_{poly_name} = VGroup(poly_{poly_name}, hatched_{poly_name})")
            
    lines_code.append("")
    
    lines_list = json_data.get("lines", [])
    ln_labels = labels.get("lines", {})
    
    # helper mapping text key to line variable
    line_obj_map = []
    for idx, l in enumerate(lines_list):
        if len(l) != 2: continue
        p1, p2 = sorted([l[0], l[1]])
        if p1 not in points or p2 not in points: continue
        
        line_name = f"line_{p1}_{p2}"
        lines_code.append(f"        {line_name} = Line({p1}_coord, {p2}_coord, color=BLUE)")
        line_obj_map.append((p1, p2, line_name))
        
        lbl_text = ln_labels.get(f"{l[0]}-{l[1]}", "")
        if not lbl_text:
            lbl_text = ln_labels.get(f"{l[1]}-{l[0]}", "")
            
        if lbl_text:
            lines_code.append(f"        label_{line_name} = MathTex(r\"{lbl_text}\").move_to({line_name}.get_center())")
            lines_code.append(f"        label_{line_name}.shift(UP*0.2 + RIGHT*0.2)")

    lines_code.append("")
    lines_code.append("        # --- Animation Sequence ---")
    lines_code.append("        prev_exp = None")
    
    # tracks what has been drawn to prevent drawing twice
    drawn_objs = set()
    
    explanations = json_data.get("explanations", [])
    for i, step in enumerate(explanations):
        text = step.get("text", "").replace('"', '\\"').replace('\n', ' ')
        show_circles = step.get("show_circles", [])
        show_points = step.get("show_points", [])
        show_lines = step.get("show_lines", [])
        show_point_labels = step.get("show_point_labels", [])
        show_line_labels = step.get("show_line_labels", [])
        show_polygons = step.get("show_polygons", [])
        
        lines_code.append(f"        # Step {i}")
        lines_code.append(f"        anims_{i} = []")
        
        # Add text
        if text:
            lines_code.append(f"        import re")
            lines_code.append(f"        parts = re.split(r'\\$(.*?)\\$', r\"{text}\")")
            lines_code.append(f"        vg_{i} = VGroup()")
            lines_code.append(f"        for idx, part in enumerate(parts):")
            lines_code.append(f"            if not part: continue")
            lines_code.append(f"            if idx % 2 == 1:")
            lines_code.append(f"                vg_{i}.add(MathTex(part, font_size=28))")
            lines_code.append(f"            else:")
            lines_code.append(f"                vg_{i}.add(Text(part, font_size=24))")
            lines_code.append(f"        vg_{i}.arrange(RIGHT, buff=0.1).to_edge(DOWN)")
            lines_code.append(f"        exp_grp_{i} = vg_{i}")
            if i == 0:
                lines_code.append(f"        anims_{i}.append(Write(exp_grp_{i}))")
            else:
                lines_code.append(f"        if prev_exp:")
                lines_code.append(f"            anims_{i}.append(ReplacementTransform(prev_exp, exp_grp_{i}))")
                lines_code.append(f"        else:")
                lines_code.append(f"            anims_{i}.append(Write(exp_grp_{i}))")
            lines_code.append(f"        prev_exp = exp_grp_{i}")
        
        for c_idx in show_circles:
            obj = f"circle_{c_idx}"
            if obj not in drawn_objs:
                lines_code.append(f"        anims_{i}.append(Create({obj}))")
                drawn_objs.add(obj)
                
        for p_name in show_points:
            obj = f"dot_{p_name}"
            if obj not in drawn_objs and p_name in points:
                lines_code.append(f"        anims_{i}.append(FadeIn({obj}))")
                drawn_objs.add(obj)
                
        for p_name in show_point_labels:
            obj = f"label_{p_name}"
            if obj not in drawn_objs and p_name in pt_labels.keys() or p_name in points.keys():
                lines_code.append(f"        anims_{i}.append(Write({obj}))")
                drawn_objs.add(obj)
                
        for l_str in show_lines:
            parts = l_str.split("-")
            if len(parts) == 2:
                p1, p2 = sorted([parts[0], parts[1]])
                obj = f"line_{p1}_{p2}"
                if obj not in drawn_objs:
                    lines_code.append(f"        anims_{i}.append(Create({obj}))")
                    drawn_objs.add(obj)
                    
        for l_str in show_line_labels:
            parts = l_str.split("-")
            if len(parts) == 2:
                p1, p2 = sorted([parts[0], parts[1]])
                obj = f"line_{p1}_{p2}"
                lbl_obj = f"label_{obj}"
                if lbl_obj not in drawn_objs:
                    # assuming the label was actually generated (exists in ln_labels check previously)
                    # To be completely safe, we can just check if we generated it, but we'll assume valid json
                    lines_code.append(f"        try: anims_{i}.append(Write({lbl_obj}))")
                    lines_code.append(f"        except NameError: pass")
                    drawn_objs.add(lbl_obj)

        for poly_name in show_polygons:
            obj = f"group_{poly_name}"
            if obj not in drawn_objs and poly_name in polygons:
                lines_code.append(f"        anims_{i}.append(FadeIn({obj}))")
                drawn_objs.add(obj)

        lines_code.append(f"        if anims_{i}:")
        lines_code.append(f"            self.play(*anims_{i})")
        lines_code.append(f"            self.wait(2.5)")
        lines_code.append("")
        
    lines_code.append("        self.wait(3)")
    return "\n".join(lines_code)
