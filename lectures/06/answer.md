# 第6回 解答

## 演習

<!-- 実行ログは lectures/06/logs/ に置いた（step*.txt）．モデルは gemini-3.5-flash-lite -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング 概要', 'topics': ['general']})，続けて aws_aws___search_documentation({'search_phrase': 'Versioning S3 overview what is it', 'topics': ['general']})
- 気づき・疑問：
  - `app.agent --list-tools` は 5 個（search_glossary, get_lecture_summary, make_quiz, save_learning_log, search_materials），`app.mcp_agent --list-tools` は glossary_search_glossary の 1 個だった．同じ search_glossary でも，MCP 経由だと引数が `{"title": "Query", "type": "string"}` のように JSON Schema の形で渡っていて，サーバー側が型ヒントからスキーマを作っていることが見えた
  - ツールの数は glossary 1 → fetch を足して 2 → aws を足して 7 個．設定ファイルに 1 行足すだけで 5 個増えるので，便利な反面「何がモデルに見えているか」を毎回 `--list-tools` で確かめないと把握できなくなると感じた
  - STEP 4 は 1 回目の日本語の検索語で上位に来たのが `querying-aws-s3`（S3 のメタデータを問い合わせるスキル）で，バージョニングの説明ではなかった．モデルが自分で英語の検索語に言い換えて 2 回目を呼び，S3 FAQ の「What is Versioning?」を引いて答えた．モデル応答 3 回・入力 11,302 トークンで，STEP 2（715 トークン）の約 16 倍になった
  - STEP 3 では fetch サーバーがページの前に robots.txt を取りに行き，`/` が 307 で `/docs/2026-07-28/getting-started/intro.md` に転送されていた（ログの HTTP Request 行）．README にある「robots.txt で禁止されたページは取得しない」既定の動作を実際に確認できた
  - aws のツール名が `aws_aws___search_documentation` と下線 3 本になるのは，サーバー名 `aws` ＋ `_` ＋ サーバー側のツール名 `aws___search_documentation` だから．サーバー側の名前をこちらで選べない以上，プレフィックスで区別する仕組みが要るのだと納得した
  - 疑問：fetch_fetch の説明文には「以前はインターネットにアクセスできず断るように言われていたが，このツールで今はアクセスできる」という，モデルへの指示に近い英文が入っている（`--list-tools` で確認）．他人が作ったサーバーは中身を見ないまま使うことになるうえ，説明文もモデルへの入力そのものなので，追加前に README だけでなく `--list-tools` の説明文まで読むべきだと思った

## 宿題

<!-- 実装と発展の両方に取り組んだ．実行ログは lectures/06/logs/hw_*.txt -->

- 取り組んだレベル：実装・発展（両方）
- やったこと：
  - 実装
    - `app/mcp_server.py` で，基礎の get_lecture_summary に加えて，第3回で作った make_quiz を `server.tool()(tools.make_quiz)` で公開した（`--list-tools` で 9 個に増え，`glossary_make_quiz` の引数は `{"lecture": {"type": "integer"}}`）
    - `app/tools.py` の make_quiz を，範囲外を 2 種類に分けて文で返すように直した．AIE2026 は全 13 回なので，1〜13 の外は「第N回はありません．全13回なので 1〜13 を指定してください」，範囲内でも用語集に用語が無い回は「講座の範囲内ですが，用語集にまだこの回の用語がないため出題できません」とし，どちらも出題できる回（用語集から機械的に作る）を添えた．回の総数は `TOTAL_LECTURES = 13` として 1 か所にまとめた
    - `tests/test_make_quiz.py`（3 件）：0・−1・14・99 で範囲外の文になること，用語の無い回で「範囲内」の文になること，用語のある回で question と answer の JSON が返ること．既存と合わせて 37 件 pass
    - 比較のため，範囲外のときに `return` ではなく `raise ValueError(...)` にした版でも同じ質問を流し，結果を記録してから `return` に戻した
  - 発展：Claude Code の MCP 設定を公式ドキュメントで調べ，演習の `app/mcp_servers.json` と比べた（下の表）
- 結果：
  - 実装（`--trace`）

| 質問 | 版 | [tool call] | モデルに渡った内容 | 回答 |
|---|---|---|---|---|
| 第99回のクイズを作って | return | glossary_make_quiz({'lecture': 99}) | `[tool return]` 第99回はありません．AIE2026 は全13回なので…出題できる回: 1, 2, 3, 4, 6 | 「全13回」と「出題できる回は第1〜4回と第6回」を正しく伝え，どの回にするかを聞き返した |
| 第99回のクイズを作って | raise | glossary_make_quiz({'lecture': 99}) | `[tool error]` Error executing tool make_quiz のみ | 「用語集やカリキュラムに含まれていない」と推測で答え，何回まであるか・どの回なら出せるかは言えなかった |
| 第8回のクイズを作って | return | glossary_make_quiz({'lecture': 8}) | `[tool return]` 第8回は講座の範囲内ですが，用語集にまだ… | 「まだ用語が登録されていない」と理由を区別して伝え，出せる回を案内した |
| 第2回のクイズを作って | return | glossary_make_quiz({'lecture': 2}) | `[tool return]` {"question": "「過学習」の意味は？", "answer": "…"} | 問題だけを出し，答えは伏せた |

  - raise にしたとき，例外の文面（「全13回」「出題できる回」）はサーバー側のログ（Traceback）に出るだけで，モデルには「Error executing tool make_quiz」という固定の文しか届かなかった．つまり今回のサーバーでは，モデルに理由を伝えたいなら `return` で文にして返すしかない．入力トークンは return 版 5,802，raise 版 5,760 でほぼ同じで，差は情報量だけだった
  - 範囲外を確かめる途中で，用語集には第5回の用語が無い（出題できるのは 1, 2, 3, 4, 6）ことに気づいた．「第5回のクイズ」は以前なら「用語集にありません」としか返らなかったが，今回の直しで「範囲内だが未登録」と区別して返る
  - 発展（調べた日：2026-11-30，参照：https://code.claude.com/docs/ja/mcp ）

| 調べること | 演習の `app/mcp_servers.json` | Claude Code |
|---|---|---|
| 設定を書く場所 | `app/mcp_servers.json`（`app/mcp_agent.py` が読む） | `claude mcp add` で登録．プロジェクトで共有するならリポジトリ直下の `.mcp.json`，自分だけなら `~/.claude.json` |
| コマンドで起動 | `"command": "uv", "args": [...]` | `.mcp.json` も `command`／`args`（`env` も可）で同じ形．CLI なら `claude mcp add fetch -- uvx mcp-server-fetch==2026.11.11 --no-readability-js` のように `--` の後ろにコマンドを書く |
| URL で接続 | `{"url": "https://…"}` だけ | `"type": "http"` と `"url"` が必要（`headers` で認証ヘッダも書ける）．CLI は `claude mcp add --transport http aws https://knowledge-mcp.global.api.aws` |
| 有効になる範囲 | このリポジトリの mcp_agent だけ | ローカル（既定．今のプロジェクトだけ・自分だけ），プロジェクト（`.mcp.json` をコミットしてチームで共有），ユーザー（全プロジェクト）の 3 段階．同じ名前があればローカル＞プロジェクト＞ユーザーの順で優先 |

  - いちばん大きな違いは URL の書き方で，演習の `"aws": {"url": "…"}` を `.mcp.json` にそのまま写すと，Claude Code では `type` が無いエントリは stdio（コマンド起動）として読まれるため設定エラーになり，そのサーバーは読み込まれない（ドキュメントに `has a "url" but no "type"; add "type": "http"` というメッセージまで書かれている）．`mcpServers` というキー名と `command`／`args` は同じなので，写すときは aws に `"type": "http"` を足すだけでよい
  - `.mcp.json` のサーバーは，初めて使うときに承認を求められ，クローンしたリポジトリ側の設定だけでは自動で有効にならない．出所の分からないサーバーを勝手に動かさないことを，Claude Code は仕組みとして求めている
  - `${VAR}` で環境変数を展開でき（`${VAR:-既定値}` も可），API キーを `.mcp.json` に直接書かずに済む．演習の設定ファイルにはこの仕組みが無い
  - Codespaces で `npx @anthropic-ai/claude-code` を取得し（2.1.332），`claude mcp list` で実際に読み込ませようとしたが，ログインしていない状態では応答が返らず止まったので，上の比較はドキュメントで確かめた範囲にとどめた
- 気づき・疑問：
  - 実装で一番の学びは，エラーの伝え方を決めるのはツール側だということ．raise はプログラムとしては自然だが，モデルからは失敗したことしか見えず，回答が推測になった．人に向けたエラー文を丁寧に書くことが，MCP ではそのまま「モデルが次の行動を選べるようにする」ことになると思う
  - 第2回のクイズでは，ツールが答えも返すのでモデルは答えを知った状態で出題している．今回は伏せてくれたが，問題文に「性能をどう測るべきか」という答えの一部をにじませていた．出題と採点を別のツールに分ける（答えは採点時にだけ返す）方が，モデルに必要なものだけを渡すという点でよいと思う
  - 疑問：fetch の説明文のように，サーバー作者が書いた文がそのままモデルに入る．Claude Code の承認は「サーバーを起動してよいか」の確認だが，説明文の中身まで利用者が読むことは少ないと思うので，説明文の変更（版の更新）を検知する仕組みがあると安心できる．演習で fetch の版を `==2026.11.11` と固定しているのも，こうした変化を防ぐ意味があるのだと思う
