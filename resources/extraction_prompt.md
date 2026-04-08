以下の数学の問題文および解説文から、作図すべき平面図形の状況と、解説の流れを抽出し、指定フォーマットのJSONとして出力してください。
JSONのみを出力し、マークダウンのコードブロック(```json ... ```)を含めない純粋なJSON文字列として返してください。

【問題文・解説文】
{problem_text}

【出力JSONの構造例】
{{
  "points": {{
    "O": [0, 0],
    "A": [0, 3.5],
    "B": [-3, -1.5],
    "C": [3.5, 0.4],
    "D": [2.7, 2.2]
  }},
  "lines": [
    ["A", "B"],
    ["B", "C"],
    ["C", "D"],
    ["D", "A"],
    ["A", "C"]
  ],
  "circles": [
    {{ "center": "O", "radius": 3.6 }}
  ],
  "polygons": {
    "ABCD": {
      "points": ["A", "B", "C", "D"],
      "color": "YELLOW"
    }
  },
  "labels": {{
    "lines": {{
      "A-B": "6",
      "B-C": "7",
      "A-C": "\\sqrt{22}"
    }},
    "points": {{
      "A": "A",
      "B": "B"
    }}
  }},
  "explanations": [
    {{
      "text": "円に内接する四角形ABCDを考えます。",
      "show_circles": [0],
      "show_points": ["O", "A", "B", "C", "D"],
      "show_lines": ["A-B", "B-C", "C-D", "D-A"],
      "show_point_labels": ["A", "B", "C", "D"],
      "show_line_labels": []
    }},
    {
      "text": "各辺の長さは $AB=6$, $BC=7$, $CD=2$, $DA=3$ です。",
      "show_circles": [],
      "show_points": [],
      "show_lines": [],
      "show_point_labels": [],
      "show_line_labels": ["A-B", "B-C", "C-D", "D-A"],
      "show_polygons": []
    },
    {{
      "text": "対角線ACを引き、余弦定理を用います。",
      "show_lines": ["A-C"]
    }},
    {
      "text": "連立して計算を進めると $AC = \\sqrt{22}$ となります。",
      "show_line_labels": ["A-C"]
    },
    {
      "text": "面積$S$は $6\\sqrt{7}$ です。",
      "show_polygons": ["ABCD"]
    }
  ]
}}

問題が**座標平面上の関数グラフ**（1次関数の利用、面積、直線の交点など）を扱う場合は、代わりに以下の `function_graph` フォーマットを使用してください。

【function_graph フォーマット例】
{{
  "type": "function_graph",
  "axes_config": {{ "x_range": [-2, 10], "y_range": [-1, 14], "x_step": 2, "y_step": 2 }},
  "functions": [
    {{
      "expr": "2*x + 6",
      "color": "BLUE",
      "label": "y=2x+6",
      "x_range": [-3, 5],
      "label_side": "end"
    }},
    {{
      "expr": "-1.5*x + 12",
      "color": "RED",
      "label": "y=-\\frac{{3}}{{2}}x+12",
      "x_range": [0, 8],
      "label_side": "start"
    }}
  ],
  "points": {{
    "A": [-3, 0],
    "B": [8, 0],
    "C": [1.714, 9.429]
  }},
  "shaded_polygon": ["A", "B", "C"],
  "labels": {{
    "points": {{
      "A": "(-3,\\ 0)",
      "B": "(8,\\ 0)",
      "C": "\\left(\\frac{{12}}{{7}},\\ \\frac{{66}}{{7}}\\right)"
    }}
  }},
  "annotations": [
    {{ "type": "brace", "from": "A", "to": "B", "direction": "DOWN", "label": "11" }},
    {{ "type": "dashed_line", "from": "C", "to": "A" }}
  ],
  "explanations": [
    {{
      "text": "2直線と x 軸で囲まれた三角形の面積を求めます。",
      "show_functions": [0, 1],
      "show_points": [],
      "show_labels": []
    }},
    {{
      "text": "$y=0$ を代入して $A(-3,0)$、$B(8,0)$、底辺 $=11$",
      "show_functions": [],
      "show_points": ["A", "B"],
      "show_labels": ["A", "B"],
      "show_annotations": [0]
    }},
    {{
      "text": "交点 $C\\left(\\frac{{12}}{{7}}, \\frac{{66}}{{7}}\\right)$、高さ $=\\frac{{66}}{{7}}$",
      "show_functions": [],
      "show_points": ["C"],
      "show_labels": ["C"],
      "show_annotations": [1]
    }},
    {{
      "text": "面積 $= \\frac{{1}}{{2}} \\times 11 \\times \\frac{{66}}{{7}} = \\frac{{363}}{{7}}$",
      "show_functions": [],
      "show_points": [],
      "show_labels": [],
      "show_shaded": true
    }}
  ]
}}

問題が**動点問題のアニメーション（点Pが辺上を実際に動く様子を見せる）**を扱う場合は、`moving_point_geometry` フォーマットを使用してください。このフォーマットは静止画ではなく、P が動きながら図形が変化するアニメーションを生成します。

【moving_point_geometry フォーマット例】
{{
  "type": "moving_point_geometry",
  "fixed_points": {{
    "A": [0, 4], "B": [0, 0], "C": [6, 0]
  }},
  "lines": [["A","B"], ["B","C"], ["A","C"]],
  "fixed_labels": {{
    "points": {{ "A": "A", "B": "B", "C": "C" }},
    "lines": {{ "A-B": "4\\text{{cm}}", "B-C": "6\\text{{cm}}" }}
  }},
  "moving_point": {{ "name": "P", "color": "RED", "start": "A" }},
  "dynamic_polygon": {{
    "vertices": ["A", "P", "C"],
    "color": "YELLOW"
  }},
  "stops": [
    {{
      "position": "A",
      "text": "直角三角形ABCで点PがA→B→Cと動く。$\\triangle APC$の面積を $y$ とする",
      "pause": 2.0
    }},
    {{
      "position": [0, 2],
      "text": "P on AB：底辺 $= AP = x$、高さ $= BC = 6$、面積 $y = 3x$",
      "show_polygon": true,
      "pause": 3.0
    }},
    {{
      "position": "B",
      "text": "P が B に到達（$x=4$、$y=12$）。次は辺BC上へ",
      "pause": 2.0
    }},
    {{
      "position": [3, 0],
      "text": "P on BC：底辺 $= PC = 10-x$、高さ $= AB = 4$、面積 $y = -2x+20$",
      "pause": 3.0
    }},
    {{
      "position": "C",
      "text": "P が C に到達（$x=10$、$y=0$）。面積は再びゼロ",
      "pause": 2.5
    }}
  ]
}}

フィールド説明：

- `fixed_points`：動かない頂点 {{名前: [x, y]}}
- `lines`：描画する辺のペアリスト
- `fixed_labels.points`／`fixed_labels.lines`：頂点・辺のラベル（LaTeX、日本語禁止）
- `moving_point.start`：Pが出発する頂点名
- `dynamic_polygon.vertices`：Pを含む多角形の頂点（Pの名前を1つ含める）。Pの移動に合わせて自動更新される
- `stops[].position`：停止位置（頂点名 または [x, y] 座標）
- `stops[].show_polygon`：true にした時点でシェード領域が表示され始める（以降ずっと表示）
- `stops[].pause`：停止秒数（省略時2.5秒）

動点が**静止した図の解説**だけでよい場合は、従来通り `geometry` フォーマット（P を特定位置に固定したスナップショット）を使用してください。

問題が**動点問題の図形（三角形・台形の辺上を点が動く）**を静止図として扱う場合は、`geometry` フォーマットを使用してください（デフォルトフォーマット）。

【動点問題での geometry フォーマット活用例】
{{
  "type": "geometry",   ← 省略可（デフォルト）
  "points": {{
    "A": [0, 4], "B": [0, 0], "C": [6, 0], "P": [0, 2]
  }},
  "lines": [["A","B"], ["B","C"], ["A","C"]],
  "polygons": {{
    "APC": {{ "points": ["A","P","C"], "color": "YELLOW" }}
  }},
  "labels": {{
    "points": {{ "A": "A", "B": "B", "C": "C", "P": "P" }},
    "lines":  {{ "A-B": "4\\text{{cm}}", "B-C": "6\\text{{cm}}" }}
  }},
  "explanations": [
    {{
      "text": "点PがAからBへ動く。$AP = x$ cm",
      "show_points": ["A","B","C"], "show_lines": ["A-B","B-C","A-C"],
      "show_point_labels": ["A","B","C"], "show_line_labels": ["A-B","B-C"]
    }},
    {{
      "text": "$\\triangle APC$：底辺 $= x$、高さ $= 6$",
      "show_points": ["P"], "show_point_labels": ["P"], "show_polygons": ["APC"]
    }},
    {{
      "text": "面積 $y = \\frac{{1}}{{2}} \\times x \\times 6 = 3x$（$0 \\leq x \\leq 4$）"
    }}
  ]
}}

注意：`labels.lines` のキーは `"A-B"` のように `"点名1-点名2"` の形式で指定する。`\text{{cm}}` など ASCII のみの `\text{{}}` は使用可。

問題が**折れ線グラフ（動点問題の面積 y と x の関係）**を扱う場合は、`function_graph` フォーマットで2つの関数を隣接する x_range に分けて記述してください。

【折れ線グラフの function_graph フォーマット例】
{{
  "type": "function_graph",
  "axes_config": {{ "x_range": [0, 6], "y_range": [0, 45], "x_step": 1, "y_step": 5 }},
  "functions": [
    {{
      "expr": "12*x",
      "color": "BLUE",
      "label": "y=12x",
      "x_range": [0, 2.5],
      "label_side": "end"
    }},
    {{
      "expr": "4*x + 20",
      "color": "BLUE",
      "label": "y=4x+20",
      "x_range": [2.5, 5],
      "label_side": "end"
    }}
  ],
  "points": {{
    "M": [2.5, 30]
  }},
  "labels": {{
    "points": {{ "M": "\\left(\\frac{{5}}{{2}},\\ 30\\right)" }}
  }},
  "explanations": [
    {{
      "text": "$x$ と $y$ の関係をグラフに表す（折れ線グラフ）",
      "show_functions": [], "show_points": [], "show_labels": []
    }},
    {{
      "text": "$0 \\leq x \\leq \\frac{{5}}{{2}}$ のとき $y = 12x$",
      "show_functions": [0], "show_points": [], "show_labels": []
    }},
    {{
      "text": "$x = \\frac{{5}}{{2}}$ で折れ曲がる",
      "show_functions": [], "show_points": ["M"], "show_labels": ["M"]
    }},
    {{
      "text": "$\\frac{{5}}{{2}} \\leq x \\leq 5$ のとき $y = 4x+20$",
      "show_functions": [1], "show_points": [], "show_labels": []
    }}
  ]
}}

注意：2つの関数の x_range が連続している（端点が一致している）場合、グラフ上では折れ線として連続して表示される。

【フォーマット選択の指針】

- 静的な図形（円、三角形、四角形、辺の長さ・角度）→ **geometry**（デフォルト）
- 動点の図形（点Pが動く時の面積の式、三角形の変化）→ **geometry**（動点Pをある位置に固定して描く）
- 座標平面上の直線・放物線のグラフ → **function_graph**
- 動点問題の y-x 関係グラフ（折れ線含む）→ **function_graph**（複数関数、異なる x_range）

【要件】
1. "points" には、登場する点とその相対座標(浮動小数点数の配列 `[x, y]`)を指定してください。画面に収まるよう、xは-6から6、yは-3から3程度の範囲にスケーリングした数値を推測・計算して入れてください。
2. "lines" には、結ぶべき2点のペアのリストを指定してください。
3. "circles" は必要な円があれば指定してください。"center" は点の名前(例: "O")、"radius" は半径の数値です。不明な場合は推測値を設定してください。
4. "labels" には各点や辺として画面上に表示すべきテキスト(数式はLaTeX形式表記可)を指定してください。
5. "polygons" は、図形の「面積」や「特定の面・範囲」を強調して表示（塗りつぶし・斜線）させる必要がある場合に指定します。多角形の名前をキーとし、"points" にその頂点の配列、"color" に "YELLOW", "BLUE", "RED" などの色を指定してください。
6. "explanations" は、動画上で順次表示させる「解説の過程オブジェクト」の配列として出力してください。
   - `text`: 字幕として表示するテキスト（1かたまりごと）。**数式部分は必ず `$` で囲んでください**(例: `面積Sは $6\sqrt{7}$ です。`)。数式はLaTeX形式(`\\sqrt{22}` など)を使用してください。
   - `show_points`, `show_lines`, `show_circles`, `show_point_labels`, `show_line_labels`, `show_polygons`: その字幕が表示されるタイミングで**新しく画面上に出現させる**図形のIDリストを指定してください。既に出現済みのものは除外してください。
7. **【重要】MathTexフィールドに日本語を含めないこと。** `labels.points`、`labels.lines`、`functions[].label`、`annotations[].label` などLaTeXとしてレンダリングされるすべてのフィールドには、**日本語文字（ひらがな・カタカナ・漢字）を一切使用しないでください**。これらのフィールドにはLaTeX数式・英字・数字・記号のみ使用可能です。直線名などを表したい場合は `\ell_A`、`f`、`g` など数式表現を使ってください。日本語テキストは `explanations[].text` フィールド内（`$...$` の外側）にのみ記述してください。
