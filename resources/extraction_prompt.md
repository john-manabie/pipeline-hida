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

【要件】
1. "points" には、登場する点とその相対座標(浮動小数点数の配列 `[x, y]`)を指定してください。画面に収まるよう、xは-6から6、yは-3から3程度の範囲にスケーリングした数値を推測・計算して入れてください。
2. "lines" には、結ぶべき2点のペアのリストを指定してください。
3. "circles" は必要な円があれば指定してください。"center" は点の名前(例: "O")、"radius" は半径の数値です。不明な場合は推測値を設定してください。
4. "labels" には各点や辺として画面上に表示すべきテキスト(数式はLaTeX形式表記可)を指定してください。
5. "polygons" は、図形の「面積」や「特定の面・範囲」を強調して表示（塗りつぶし・斜線）させる必要がある場合に指定します。多角形の名前をキーとし、"points" にその頂点の配列、"color" に "YELLOW", "BLUE", "RED" などの色を指定してください。
6. "explanations" は、動画上で順次表示させる「解説の過程オブジェクト」の配列として出力してください。
   - `text`: 字幕として表示するテキスト（1かたまりごと）。**数式部分は必ず `$` で囲んでください**(例: `面積Sは $6\sqrt{7}$ です。`)。数式はLaTeX形式(`\\sqrt{22}` など)を使用してください。
   - `show_points`, `show_lines`, `show_circles`, `show_point_labels`, `show_line_labels`, `show_polygons`: その字幕が表示されるタイミングで**新しく画面上に出現させる**図形のIDリストを指定してください。既に出現済みのものは除外してください。
