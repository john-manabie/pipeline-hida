# 進捗ログ

## 背景 (2026-03-25)

### 初期リクエスト

数学の問題や解説に対して自動で解説図版や動画を作成するエージェントのプロトタイプを作成します。今回はpythonのmanimを利用した実装を試みます。

### 決定事項 (2026-03-25)

#### 会話

プロジェクトの初期ディレクトリ構造とGitリポジトリ設定を行い、Homebrewによる依存パッケージ（ffmpeg等）の確認、Python仮想環境への `manim` のインストールを行いました。
テスト用スクリプト（`sample_scene.py`）により、動画が正常に生成されることを確認。またLaTeX環境（Mactex/basictex）はユーザー側ですでにセットアップ済みであることが確認できました。

#### 主な要件 (2026-03-25)

- 入力（問題文・数式のテキスト）から自動的にmanimコードを生成・実行するパイプラインの構築
- LLM API（Gemini/OpenAI等）を使用して、解説手順からPythonスケッチを生成する処理の実装
- サブプロセス経由で `manim` を実行し、結果動画（`mp4`）を出力する流れの自動化

#### 実装の詳細 (2026-03-25)

- `manim` 用の依存関係をすべて含む仮想環境（`.venv`）を構築し、`Documents/requirements.txt` を生成・保存
- 自動生成される動画を管理できるよう、`.gitignore` に `media/` などを追記

#### そのほか (2026-03-25)

- GitHubへの初期状態（コミットハッシュ: `cbb9766`）の同期が完了

### 次回のタスク (2026-03-25)

- どのLLM APIを利用するか決定後、必要なライブラリを追加インストール
- パイプライン全体を制御し、問題文から動画出力までを行うメインスクリプト（例: `agent.py`）のベース作成

## 進捗状況 (2026-03-27)

### 決定事項と作業内容 (2026-03-27)

#### アプローチの設計

- 「問題文からの図形情報抽出(JSON)」→「Manimコードの生成」→「Manim自動実行とエラー自己修正ループ」という3段階のパイプライン（Agentの基本アーキテクチャ）を検討・設計しました。
- POCとして、まずはローカルにインストール済みの `gemini` CLIをサブプロセスから呼び出してテキストを処理する方式を採用しました。

#### 実装の詳細 (2026-03-27)

- `src/prompts.py`: 情報抽出用およびコード生成用の汎用プロンプトを作成。
- `src/llm_client.py`: `gemini` CLIを呼び出し、Markdown出力からJSONやPythonコード部分のみをクリーニングして抽出する処理を実装。
- `src/manim_runner.py`: 仮想環境の `manim` を実行し、結果やエラーを拾うモジュールを作成。
- `src/agent.py`: これらを統合し、エラー時に修正リクエストを投げ直す自動化パイプラインを構築。

#### 現在の状況・課題

- サンプル問題 (`samples/mathmatics_geometry_sampel.md`) を入力として実行検証 (`python src/agent.py`) を試みましたが、`gemini` CLI側でAPIクォータ制限 (`You have exhausted your capacity on this model.`) のエラーが発生し、動作確認は一時中断しています。

### 次回の作業予定 (ネクストアクション)

- API制限の解除後に、改めて `agent.py` を実行して一連のワークフローが通るかテストする。
- もし引き続き制限がかかる・不安定なようであれば、CLIベースの実装から Python SDK (`google-generativeai`) ベースへと移行し、自身のAPIキーを明示的に指定して実行する方式へ改修する。

## 進捗状況 (2026-03-30) - Commit: acc7c9b

### 実施内容 (2026-03-30)

GeminiのAPIクォータ制限を回避するため、LLMバックエンドをClaude APIへ切り替え、かつAPIキー未設定時はモックファイルを使うフォールバック機構を実装。パイプライン全体の動作を確認し、動画生成まで通しで成功した。

### 決定事項 (2026-03-30)

#### 会話 (2026-03-30)

- GeminiのAPIクォータ制限が継続中であったため、「Claudeで代替実行してほしい」という指示を受けた。
- APIキーが必要なため、「今回は試験なのでAPIキーの設定なしで動かせるようにして、後でAPIキーを設定できるようにしておいてほしい」という方針となった。
- モックファイル（`resources/mock_responses/geometry.json`）の内容はClaudeが問題文を解析して直接生成し、パイプラインのテストを実施した。

#### 主な要件 (2026-03-30)

- `ANTHROPIC_API_KEY` が設定されている場合はClaude APIを呼び出す
- 未設定の場合は `resources/mock_responses/` 以下のJSONファイルを読み込むモックモードで動作する
- 切り替えはコードの変更なく環境変数の有無で自動判定する

#### 実装の詳細 (2026-03-30)

- `src/llm_client.py` をGemini CLIベースからClaude API（`anthropic` SDK）ベースへ全面書き換え
  - `call_llm(prompt, mock_name)` が中心関数。`ANTHROPIC_API_KEY` の有無でAPI/モックを自動選択
  - `ask_for_json()` / `ask_for_python_code()` に `mock_name` 引数を追加
- `resources/mock_responses/geometry.json` を新規作成
  - 円に内接する四角形ABCD（AB=6, BC=7, CD=2, DA=3）の問題に対してClaudeが解析・生成
  - 5ステップの解説アニメーション（円・点・辺の表示 → 辺ラベル → 対角線 → AC長さ → 面積強調）を定義
- `.venv` に `anthropic` SDK（v0.86.0）を追加インストール
- `input/sample_geometry.md` をサンプル問題ファイルとして新規作成

#### そのほか (2026-03-30)

- モックモード起動時は `[llm_client] ANTHROPIC_API_KEY not set — running in mock mode.` とコンソールに表示される
- 生成動画: `media/videos/generated_scene/480p15/GeometryScene.mp4`（480p15, Manim `-ql` オプション）

### 次回のタスク (2026-03-30)

- `ANTHROPIC_API_KEY` を設定して本番APIモードでの動作確認を行う
- エラー自己修正ループ（agent.pyのリトライ処理）のテストと改善
- 別の問題タイプ（方程式、関数グラフ等）への対応拡張を検討する

## 進捗状況 (2026-03-31) - Commit: 56884bd

### 実施内容 (2026-03-31)

パッケージ管理を venv + pip から uv へ移行。あわせてグローバルスキル定義ファイル（`_global_skills/loading-projects/SKILL.md`）の Python 環境セットアップ手順を uv ベースに書き換えた。

### 決定事項 (2026-03-31)

#### 変更内容

- `loading-projects/SKILL.md` の仮想環境セットアップ手順を以下に変更
  - 旧: `venv/bin/activate` を実行 → `pip install -r requirements.txt`
  - 新: `uv sync`（pyproject.toml がある場合）または `uv pip install -r requirements.txt`（requirements.txt がある場合）
- `_global_skills` 配下の他スキル定義ファイルに venv の記述がないことを確認済み

#### そのほか (2026-03-31)

- `procedure.md` 内の `.venv` への言及（過去の作業ログ）は履歴として残置

### 次回のタスク (2026-03-31)

- `ANTHROPIC_API_KEY` を設定して本番APIモードでの動作確認を行う
- エラー自己修正ループのテストと改善
- 別の問題タイプ（方程式、関数グラフ等）への対応拡張を検討する
