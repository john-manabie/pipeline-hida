# Manim Code Generation Specification

この仕様書は、LLMによって抽出されたJSONデータを元に、`src/code_generator.py` が決定論的(Deterministic)に `manim` スクリプトを自動生成する仕組みの変換ルールを定義します。

## 1. 入力フォーマット (JSON)
入力されるJSONは以下のような構造を前提とします。
```json
{
  ...
  "polygons": { "ABCD": { "points": ["A", "B", "C", "D"], "color": "YELLOW" } },
  "labels": { "lines": { "A-B": "6" }, "points": { "A": "A" } },
  "explanations": [
    {
      "text": "テキスト",
      "show_circles": [0],
      "show_points": ["A"],
      "show_lines": ["A-B"],
      "show_point_labels": ["A"],
      "show_line_labels": ["A-B"]
    }
  ]
}
```

## 2. 変換ルール (Manim Object Mapping)

### Setup & Scale
- `scale_factor = 0.8` などを導入し、LLMが算出した座標が画面サイズに収まるよう調整します。

### Object Instantiation (準備フェーズ)
1. 全ての Point の `np.array` 座標変数、`Dot` オブジェクト、および `label` の `MathTex` オブジェクトを事前に生成して変数に格納します。（例: `dot_A`, `label_A`）
2. 全ての Circle の `Circle` オブジェクトを事前に生成します。（例: `circle_0`）
3. 全ての Line の `Line` オブジェクト、および `val_` を冠したラベル `MathTex` オブジェクトを事前に生成します。（例: `line_AB`, `val_line_AB`）
4. 全ての Polygon を VGroup(Polygon本体, 斜線用のIntersection) として事前に生成します。（例: `group_ABCD`）
これらは `self.play()` せず、変数に保持するだけに留めます。

### Explanations & Synchronized Animation (再生フェーズ)
- `explanations` の配列をループ処理します。
- 各ステップ `exp` について：
  1. `text` を `re.split` にて `$` 記号をデリミタとして分割。分割されたパーツの奇数インデックスを `MathTex(font_size=28)`、偶数インデックスを `Text(font_size=24)` として `VGroup` に詰め、`.arrange(RIGHT)` して画面下部に配置します。これによりOSの日本語フォントとLaTeX数式フォントが美しく混在表示されます。
  2. `animations_list = []` というリストを用意。
  3. テキストグループの `Write()` アニメーションをリストに追加（前のステップのテキストがあれば `FadeOut()` も同時に追加するか `ReplacementTransform()` を使用）。
  4. `show_circles` に含まれるインデックスの円に対して `Create(circle_idx)` をリストに追加。
  5. `show_points` に含まれる点の `FadeIn(dot_X)` をリストに追加。
  6. `show_lines` に含まれる線の `Create(line_XYZ)` をリストに追加。
  7. `show_polygons` に含まれるポリゴン名のハッチング群 `group_XYZ` に対し `FadeIn(group_XYZ)` をリストに追加。
  8. `show_point_labels` 及び `show_line_labels` に対し `Write(label_X)` をリストに追加。
  9. 最後に `self.play(*animations_list)` として全ての同時アニメーションを実行。
  10. `self.wait(2.5)`  等を挟む。

## 3. アニメーションの流れ (Sequence)
静的に出力される Pythonコード （`GeometryScene` の `construct` メソッド）は、最初にすべてのMobject変数を宣言し、後半で `explanations` 内のタイミング指示に従って一括で `self.play()` を呼び出す構造になります。これによって問題の解説と図面の展開が完璧にリンクします。
