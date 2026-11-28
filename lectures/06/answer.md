# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：
- STEP 2 の [tool call]：
- STEP 3 の [tool call]：
- STEP 4 の [tool call]：
- 気づき・疑問：

## 宿題
- 取り組んだレベル：基礎
- やったこと：`app/mcp_server.py` に `server.tool()(tools.get_lecture_summary)` を1行追加し、エージェント側（`app/mcp_agent.py`・`app/mcp_servers.json`）を変更せずに `git status`、`--list-tools`、`--trace "第2回では何を学びますか？"`、`uv run pytest -q` を実行した。
- 結果：
  - `git status`: 変更ファイルが `app/mcp_server.py` のみであることを確認
  - `--list-tools`: モデルに見えているツールが 2 個になり、`glossary_get_lecture_summary` が追加されたことを確認
  - `--trace`: `[tool call]   glossary_get_lecture_summary({'lecture': 2})` が呼ばれ（入力 1,274 tokens / 出力 299 tokens / モデル応答 2 回）、第2回「ファインチューニングとLoRA」の内容が正しく回答された
  - `uv run pytest -q`: `27 passed in 4.53s` で全テスト通過を確認
- 気づき・疑問：エージェントは起動するたびに MCP サーバーへ公開ツール一覧（`tools/list`）を問い合わせる仕組みのため、エージェント側のコードや設定を一切変えずにサーバー側へ1行足すだけで新しいツールが認識・呼び出しされることを実動作で確認できた。

(aie2026-exercises) @kim-8888 ➜ /workspaces/lecture-ai-engineering-2026 (lec06) $ git status
git log -n 2 --oneline
On branch lec06
Your branch is up to date with 'origin/lec06'.

nothing to commit, working tree clean
e093044 (HEAD -> lec06, origin/main, origin/lec06, origin/HEAD) Merge branch 'matsuolab:main' into main
d0e7f91 Merge pull request #809 from matsuolab/lec07-prep
(aie2026-exercises) @kim-8888 ➜ /workspaces/lecture-ai-engineering-2026 (lec06) $ uv sync --frozen
git status
uv run python -m app.mcp_agent --list-tools
uv run python -m app.mcp_agent --trace "第2回では何を学びますか？"
uv run pytest -q
Checked 77 packages in 47ms
On branch lec06
Your branch is up to date with 'origin/lec06'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
        modified:   app/mcp_server.py

no changes added to commit (use "git add" and/or "git commit -a")
[server] glossary: コマンドで起動（uv run python -m app.mcp_server）
モデルに見えているツール: 2 個

[glossary_search_glossary]
  講座の用語集から用語を検索し、定義と、どの回で扱うかを返す。
  
  AIエンジニアリングの用語や、この講座（AIE2026）に固有の言葉について
  答える前に使うこと。query には調べたい用語を1つだけ入れる（例: "LoRA"）。
  引数: {"query": {"title": "Query", "type": "string"}}

[glossary_get_lecture_summary]
  指定した回（1始まりの整数）の講義の要点を返す。
  
  「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
  引数: {"lecture": {"title": "Lecture", "type": "integer"}}
[server] glossary: コマンドで起動（uv run python -m app.mcp_server）
[model] gemini-3.5-flash-lite
[tools] MCP サーバー（app/mcp_servers.json）
第2回では、「ファインチューニングとLoRA」をテーマに以下の内容を学びます。

1. **事前学習とファインチューニングの違い**
   - 事前学習で汎用的な言語能力を身につけたモデルを、目的に合うデータで追加学習させる仕組みや、向く場面・向かない場面について学びます。
2. **SFT（教師あり微調整）**
   - 入力と望ましい出力のペアを用いて学習させる方法と、データが結果に与える影響を理解します。
3. **PEFTとLoRA**
   - 全パラメータを更新せず、小さな低ランク行列のみを学習させることでGPUメモリや保存容量を大きく削減できるLoRAの仕組みや、主なハイパーパラメータ（ランク $r$、学習率、エポック数）について学びます。
4. **QLoRAとの関係や過学習の注意点**
   - 重みを量子化して組み合わせるQLoRAの考え方や、過学習への注意点についても触れます。
5. **演習（Google Colab）**
   - 小さなモデル（Qwen3.5-0.8B）を架空FAQのデータでLoRA学習させ、学習前後での変化を体験します。

第2回

--- trace ---
[tool call]   glossary_get_lecture_summary({'lecture': 2})
[tool return] glossary_get_lecture_summary -> # 第2回 ファインチューニングとLoRA

## この回のねらい

- 事前学習とファインチューニングの違い、ファインチューニングが向く場面と向かない場面を理解する
- LoRAの考え方を理解し、Google Colab上で小さなモデルを…
[usage] 入力 1,274 tokens / 出力 299 tokens / モデル応答 2 回
...........................                                                               [100%]
27 passed in 4.53s
(aie2026-exercises) @kim-8888 ➜ /workspaces/lecture-ai-engineering-2026 (lec06) $ 
<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎 
- やったこと：
- 結果：
- 気づき・疑問：
