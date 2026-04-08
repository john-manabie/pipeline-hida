import json


def generate_manim_code(json_data: dict) -> str:
    """Dispatch to the appropriate generator based on the 'type' field."""
    t = json_data.get("type", "")
    if t == "function_graph":
        return _generate_function_graph_code(json_data)
    if t == "moving_point_geometry":
        return _generate_moving_point_code(json_data)
    return _generate_geometry_code(json_data)


# ---------------------------------------------------------------------------
# Function-graph generator  (1次関数 / coordinate-plane problems)
# ---------------------------------------------------------------------------

def _generate_function_graph_code(json_data: dict) -> str:
    """
    Generates a Manim script for problems involving function graphs on a
    coordinate plane (1次関数, shaded regions, etc.).

    Expected JSON fields:
      axes_config  : {x_range, y_range, x_step, y_step}
      functions    : [{expr, color, label, x_range}]
      points       : {name: [x, y]}
      shaded_polygon : [point_name, ...]   (vertices in order)
      labels       : {points: {name: text}}
      explanations : [{text, show_functions, show_points, show_labels,
                       show_shaded, show_annotations}]
    """
    L = []

    def emit(line=""):
        L.append(line)

    emit("from manim import *")
    emit("import numpy as np")
    emit("import re as _re")
    emit()
    emit("class GeometryScene(Scene):")
    emit("    def construct(self):")

    # ---- Axes ----
    ax = json_data.get("axes_config", {})
    xr = ax.get("x_range", [-6, 10])
    yr = ax.get("y_range", [-2, 14])
    xs = ax.get("x_step", 2)
    ys = ax.get("y_step", 2)
    emit(f"        axes = Axes(")
    emit(f"            x_range=[{xr[0]}, {xr[1]}, {xs}],")
    emit(f"            y_range=[{yr[0]}, {yr[1]}, {ys}],")
    emit(f"            x_length=7.5, y_length=5.5,")
    emit(f"            axis_config={{\"color\": GREY, \"include_numbers\": True, \"font_size\": 18}},")
    emit(f"            tips=True,")
    emit(f"        ).shift(DOWN * 0.3)")
    emit(f"        axis_labels = axes.get_axis_labels(")
    emit(f"            x_label=MathTex('x', font_size=26),")
    emit(f"            y_label=MathTex('y', font_size=26),")
    emit(f"        )")
    emit()

    # ---- Pre-define function plots ----
    functions = json_data.get("functions", [])
    default_colors = ["BLUE", "RED", "GREEN_B", "ORANGE", "PURPLE"]
    for i, fn in enumerate(functions):
        expr   = fn.get("expr", "0")
        color  = fn.get("color", default_colors[i % len(default_colors)])
        xplot  = fn.get("x_range", xr)
        lbl    = fn.get("label", "")
        lbl_side = fn.get("label_side", "end")  # "start" or "end"
        emit(f"        func_{i} = axes.plot(lambda x: {expr}, x_range={xplot}, color={color})")
        if lbl:
            anchor = f"func_{i}.get_end()" if lbl_side == "end" else f"func_{i}.get_start()"
            emit(f"        label_func_{i} = MathTex(r\"{lbl}\", color={color}, font_size=24).next_to({anchor}, RIGHT, buff=0.1)")
        emit()

    # ---- Pre-define points ----
    points = json_data.get("points", {})
    pt_labels = json_data.get("labels", {}).get("points", {})
    for pt_name, coords in points.items():
        if len(coords) >= 2:
            emit(f"        {pt_name}_coord = axes.coords_to_point({coords[0]}, {coords[1]})")
            emit(f"        dot_{pt_name} = Dot({pt_name}_coord, color=YELLOW, radius=0.07)")
    emit()

    for pt_name in points:
        lbl_text = pt_labels.get(pt_name, pt_name)
        emit(f"        label_{pt_name} = MathTex(r\"{lbl_text}\", font_size=22).next_to(dot_{pt_name}, DOWN, buff=0.15)")
    emit()

    # ---- Pre-define shaded polygon ----
    shaded_pts = json_data.get("shaded_polygon", [])
    if shaded_pts:
        verts = ", ".join(f"{p}_coord" for p in shaded_pts)
        emit(f"        shaded_region = Polygon({verts}, color=YELLOW, fill_opacity=0.35, stroke_width=2)")
    emit()

    # ---- Pre-define annotations (aux lines, braces, etc.) ----
    annotations = json_data.get("annotations", [])
    for ai, ann in enumerate(annotations):
        atype = ann.get("type", "")
        if atype == "dashed_line":
            p1, p2 = ann["from"], ann["to"]
            emit(f"        ann_{ai} = DashedLine({p1}_coord, {p2}_coord, color=GREY, stroke_width=1.5)")
        elif atype == "brace":
            p1, p2 = ann["from"], ann["to"]
            direction = ann.get("direction", "DOWN")
            lbl_tex = ann.get("label", "")
            emit(f"        ann_{ai} = BraceBetweenPoints({p1}_coord, {p2}_coord, direction={direction})")
            if lbl_tex:
                emit(f"        ann_{ai}_lbl = MathTex(r\"{lbl_tex}\", font_size=22)")
                emit(f"        ann_{ai}.put_at_tip(ann_{ai}_lbl)")
    emit()

    # ---- Animation sequence ----
    emit("        prev_exp = None")
    emit()

    # Always show axes first
    emit("        self.play(Create(axes), Write(axis_labels))")
    emit("        self.wait(1)")
    emit()

    explanations = json_data.get("explanations", [])
    for i, step in enumerate(explanations):
        text           = step.get("text", "").replace('"', '\\"').replace('\n', ' ')
        show_funcs     = step.get("show_functions", [])
        show_pts       = step.get("show_points", [])
        show_pt_labels = step.get("show_labels", [])
        show_shaded    = step.get("show_shaded", False)
        show_anns      = step.get("show_annotations", [])

        emit(f"        # --- Step {i} ---")
        emit(f"        anims_{i} = []")

        if text:
            emit(f"        _parts = _re.split(r'\\$(.*?)\\$', r\"{text}\")")
            emit(f"        _vg = VGroup()")
            emit(f"        for _idx, _part in enumerate(_parts):")
            emit(f"            if not _part: continue")
            emit(f"            if _idx % 2 == 1:")
            emit(f"                _vg.add(MathTex(_part, font_size=26))")
            emit(f"            else:")
            emit(f"                _vg.add(Text(_part, font_size=22))")
            emit(f"        exp_{i} = _vg.arrange(RIGHT, buff=0.1).to_edge(DOWN)")
            if i == 0:
                emit(f"        anims_{i}.append(Write(exp_{i}))")
            else:
                emit(f"        if prev_exp is not None:")
                emit(f"            anims_{i}.append(ReplacementTransform(prev_exp, exp_{i}))")
                emit(f"        else:")
                emit(f"            anims_{i}.append(Write(exp_{i}))")
            emit(f"        prev_exp = exp_{i}")

        for fi in show_funcs:
            emit(f"        anims_{i}.append(Create(func_{fi}))")
            emit(f"        try: anims_{i}.append(Write(label_func_{fi}))")
            emit(f"        except NameError: pass")

        for pt in show_pts:
            emit(f"        anims_{i}.append(FadeIn(dot_{pt}))")

        for pt in show_pt_labels:
            emit(f"        anims_{i}.append(Write(label_{pt}))")

        if show_shaded:
            emit(f"        anims_{i}.append(FadeIn(shaded_region))")

        for ai in show_anns:
            emit(f"        anims_{i}.append(Create(ann_{ai}))")
            emit(f"        try: anims_{i}.append(Write(ann_{ai}_lbl))")
            emit(f"        except NameError: pass")

        emit(f"        if anims_{i}:")
        emit(f"            self.play(*anims_{i})")
        emit(f"            self.wait(2.5)")
        emit()

    emit("        self.wait(3)")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Moving-point geometry generator  (動点問題: P animates along a path)
# ---------------------------------------------------------------------------

def _generate_moving_point_code(json_data: dict) -> str:
    """
    Generates a Manim script where a point P animates along a path while a
    dynamic polygon (e.g. △APC) updates every frame via add_updater.

    Expected JSON fields:
      fixed_points   : {name: [x, y]}
      lines          : [[p1, p2], ...]
      fixed_labels   : {points: {name: tex}, lines: {"P1-P2": tex}}
      moving_point   : {name, color, start}
      dynamic_polygon: {vertices: [name, ...], color}
        (exactly one vertex must be the moving point name)
      stops          : [{position, text, show_polygon, pause}]
        position: named-point string OR [x, y] list
        show_polygon: bool (default false); once true, polygon stays visible
        pause: float seconds (default 2.5)
    """
    L = []

    def emit(line=""):
        L.append(line)

    emit("from manim import *")
    emit("import numpy as np")
    emit("import re as _re")
    emit()
    emit("class GeometryScene(Scene):")
    emit("    def construct(self):")
    emit("        scale_factor = 0.8")
    emit()

    # ---- Fixed points ----
    fixed_pts = json_data.get("fixed_points", {})
    fixed_labels_data = json_data.get("fixed_labels", {})
    pt_labels = fixed_labels_data.get("points", {})
    ln_labels = fixed_labels_data.get("lines", {})

    for name, coords in fixed_pts.items():
        emit(f"        {name}_coord = np.array([{coords[0]}, {coords[1]}, 0]) * scale_factor")
        emit(f"        dot_{name} = Dot({name}_coord, color=YELLOW, radius=0.07)")
    emit()

    for name, coords in fixed_pts.items():
        lbl = pt_labels.get(name, name)
        # Heuristic label placement
        if coords[1] <= 0.2:
            direction = "DOWN"
        elif coords[0] <= 0.2 and coords[1] > 1:
            direction = "LEFT"
        else:
            direction = "UP"
        emit(f"        label_{name} = MathTex(r\"{lbl}\", font_size=22).next_to(dot_{name}, {direction}, buff=0.15)")
    emit()

    # ---- Lines ----
    lines = json_data.get("lines", [])
    line_obj_names = []
    line_lbl_obj_names = []
    for pair in lines:
        if len(pair) != 2:
            continue
        p1, p2 = sorted(pair)
        obj = f"line_{p1}_{p2}"
        line_obj_names.append(obj)
        emit(f"        {obj} = Line({p1}_coord, {p2}_coord, color=BLUE_B, stroke_width=2)")
        lbl = ln_labels.get(f"{pair[0]}-{pair[1]}", ln_labels.get(f"{pair[1]}-{pair[0]}", ""))
        if lbl:
            lbl_obj = f"label_line_{p1}_{p2}"
            line_lbl_obj_names.append(lbl_obj)
            c0 = fixed_pts.get(pair[0], [0, 0])
            c1 = fixed_pts.get(pair[1], [0, 0])
            dx, dy = c1[0] - c0[0], c1[1] - c0[1]
            if abs(dy) > abs(dx):
                side = "LEFT" if (c0[0] + c1[0]) / 2 <= 1.0 else "RIGHT"
            else:
                side = "DOWN" if (c0[1] + c1[1]) / 2 <= 1.0 else "UP"
            emit(f"        {lbl_obj} = MathTex(r\"{lbl}\", font_size=20).next_to({obj}.get_center(), {side}, buff=0.15)")
    emit()

    # ---- Moving point ----
    moving = json_data.get("moving_point", {})
    mp_name = moving.get("name", "P")
    mp_color = moving.get("color", "RED")
    mp_start = moving.get("start", next(iter(fixed_pts), "A"))
    start_c = fixed_pts.get(mp_start, [0, 0])

    emit(f"        dot_{mp_name} = Dot(np.array([{start_c[0]}, {start_c[1]}, 0]) * scale_factor,")
    emit(f"                            color={mp_color}, radius=0.09, z_index=2)")
    emit(f"        label_{mp_name} = always_redraw(")
    emit(f"            lambda: MathTex(r\"{mp_name}\", font_size=22, color={mp_color})")
    emit(f"                    .next_to(dot_{mp_name}, RIGHT, buff=0.1)")
    emit(f"        )")
    emit()

    # ---- Dynamic polygon ----
    dyn_data = json_data.get("dynamic_polygon", {})
    has_poly = bool(dyn_data)
    if has_poly:
        verts = dyn_data.get("vertices", [])
        poly_color = dyn_data.get("color", "YELLOW")
        init_verts = []
        vert_getters = []
        for v in verts:
            if v == mp_name:
                init_verts.append(f"np.array([{start_c[0]}, {start_c[1]}, 0]) * scale_factor")
                vert_getters.append(f"dot_{mp_name}.get_center()")
            else:
                init_verts.append(f"{v}_coord")
                vert_getters.append(f"{v}_coord")
        emit(f"        dynamic_poly = Polygon(")
        emit(f"            {', '.join(init_verts)},")
        emit(f"            color={poly_color}, fill_opacity=0.35, stroke_width=2")
        emit(f"        )")
        emit(f"        def _update_poly(mob):")
        emit(f"            mob.become(Polygon(")
        emit(f"                {', '.join(vert_getters)},")
        emit(f"                color={poly_color}, fill_opacity=0.35, stroke_width=2")
        emit(f"            ))")
        emit(f"        dynamic_poly.add_updater(_update_poly)")
    emit()

    # ---- Helper: position spec → code string ----
    def pos_to_code(spec):
        if isinstance(spec, str):
            return f"{spec}_coord"
        return f"np.array([{spec[0]}, {spec[1]}, 0]) * scale_factor"

    # ---- Show background ----
    bg = (
        [f"Create({o})" for o in line_obj_names]
        + [f"FadeIn(dot_{n})" for n in fixed_pts]
        + [f"Write(label_{n})" for n in fixed_pts if n in pt_labels]
        + [f"Write({l})" for l in line_lbl_obj_names]
    )
    emit(f"        self.play({', '.join(bg)})")
    emit("        self.wait(1)")
    emit()

    # ---- Process stops ----
    stops = json_data.get("stops", [])
    prev_exp_var = None
    poly_added = False

    def emit_build_text(idx, text):
        safe = text.replace('"', '\\"').replace('\n', ' ')
        emit(f"        _parts = _re.split(r'\\$(.*?)\\$', r\"{safe}\")")
        emit(f"        _vg = VGroup()")
        emit(f"        for _i, _p in enumerate(_parts):")
        emit(f"            if not _p: continue")
        emit(f"            _vg.add(MathTex(_p, font_size=26) if _i % 2 == 1 else Text(_p, font_size=22))")
        emit(f"        exp_{idx} = _vg.arrange(RIGHT, buff=0.1).to_edge(DOWN)")

    for i, stop in enumerate(stops):
        text = stop.get("text", "")
        pos_spec = stop.get("position", None)
        show_poly = stop.get("show_polygon", False)
        pause_dur = stop.get("pause", 2.5)

        emit(f"        # --- Stop {i} ---")

        if text:
            emit_build_text(i, text)

        if i == 0:
            # Add polygon to scene (starts degenerate at P=start, then grows as P moves)
            if has_poly:
                emit(f"        self.add(dynamic_poly)")
                poly_added = True
            # Show P and text
            anims = [f"FadeIn(dot_{mp_name})", f"Write(label_{mp_name})"]
            if text:
                anims.append(f"Write(exp_{i})")
            emit(f"        self.play({', '.join(anims)})")
        else:
            # Move P to new position
            if pos_spec is not None:
                target = pos_to_code(pos_spec)
                emit(f"        self.play(dot_{mp_name}.animate.move_to({target}), run_time=1.5)")

            # Make polygon visible if first time flagged
            if show_poly and not poly_added and has_poly:
                emit(f"        self.add(dynamic_poly)")
                poly_added = True

            # Replace or write text
            if text:
                if prev_exp_var:
                    emit(f"        self.play(ReplacementTransform({prev_exp_var}, exp_{i}))")
                else:
                    emit(f"        self.play(Write(exp_{i}))")

        emit(f"        self.wait({pause_dur})")
        if text:
            prev_exp_var = f"exp_{i}"
        emit()

    emit("        self.wait(3)")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Geometry generator  (original: circles, polygons, etc.)
# ---------------------------------------------------------------------------

def _generate_geometry_code(json_data: dict) -> str:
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

    line_obj_map = []
    for idx, l in enumerate(lines_list):
        if len(l) != 2:
            continue
        p1, p2 = sorted([l[0], l[1]])
        if p1 not in points or p2 not in points:
            continue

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
