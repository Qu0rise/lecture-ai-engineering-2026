# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`（約 3 分，CloudFront の作成待ちが大半）
- STEP 4 の `cloudfront_distribution_id`：`E1OBBF75IGIRIW`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（本文は `{"message":"Unauthorized"}`）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行。`?Switching` も加えた）：

```text
2026-12-03T06:28:13.869000+00:00 2026/12/03/[$LATEST]d4c340d5e15a4397a43044b14cf45b51 Using model: us.amazon.nova-lite-v1:0
2026-12-03T06:28:16.028000+00:00 2026/12/03/[$LATEST]d4c340d5e15a4397a43044b14cf45b51 Switching to the shared Bedrock role (temporary, for lecture 7): arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock
2026-12-03T06:28:17.418000+00:00 2026/12/03/[$LATEST]d4c340d5e15a4397a43044b14cf45b51 Bedrock response: {"output": {"message": {"content": [{"text": "クラウドは、インターネットを通じて仮想化されたリソースやサービスを提供する仕組みやシステムのことです。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 27, "totalTokens": 41, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-03T06:28:17.430000+00:00 2026/12/03/[$LATEST]d4c340d5e15a4397a43044b14cf45b51 REPORT RequestId: e17419b3-789c-4139-8ee5-2fe8a1f8d97e	Duration: 5284.60 ms	Billed Duration: 5608 ms	Memory Size: 128 MB	Max Memory Used: 92 MB	Init Duration: 323.35 ms
```

- 気づき・疑問：
  - STEP 1 の `aws bedrock-runtime converse` は `ThrottlingException`（Too many tokens per day）で，自分のアカウントの Bedrock はまだ使えなかった．アプリ側はログのとおり共有の Bedrock に切り替わって回答が返った．
  - 最初の質問は Lambda の実行時間が 5.3 秒と長かった．ログの時刻を見ると `Using model` から `Switching` まで約 2.2 秒あり，自分のアカウントの Bedrock を呼んで再試行してから切り替えている分がそのまま待ち時間になっている．2 回目以降は 0.5〜0.6 秒だった．
  - plan を読むと，Lambda に許可される Bedrock の操作は `InvokeModel` と `InvokeModelWithResponseStream` の 2 つだけだが，対象（Resource）は `*` だった．授業の「指定モデル以外は使わない」は運用ルールで守る形になっていて，権限でモデルまで絞ってはいない．
  - ログインせずに呼ぶと 401 が返り，Lambda のログには何も出ない（API Gateway の Cognito オーソライザーで止まっている）ことも確認できた．

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2（2-1 まで．2-2 は未実施）
- やったこと：
  - 基礎：初回デプロイ，画面からのログインと質問，ログイン前の 401，ログ，構成の確認，月額試算
  - 実装：`model_id` を Nova Lite → Nova Micro に変え，plan の差分を確認して再デプロイし，同じ質問で比べてから元に戻した
  - 発展1：Lambda の呼び出し先を Gemini API（`gemini-3.5-flash-lite`）に変えた．API キーは Secrets Manager に CLI で保存し，Lambda からは ARN だけを環境変数で渡した．記録後に元へ戻した
  - 発展2-1：Lambda のバージョンとエイリアス `live` で Blue/Green を組み，10% カナリア → 切り替え → 切り戻し，さらに CLI で直接戻したときのずれを確認した
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：2026-12-03 06:28（UTC）の質問「クラウドとは何ですか？一文で教えてください。」に対し，`Using model: us.amazon.nova-lite-v1:0`，`usage` は入力 14・出力 27 トークン，`stopReason` は `end_turn`，Lambda の `Duration` 5284.60 ms（初回のため `Init Duration` 323.35 ms あり），使用メモリ 92 MB
  - 公開範囲：画面（CloudFront の URL）自体は誰でも開けるが，ログイン画面までしか進めない．ログインできるのは `allowed_emails` に書いた自分のアドレス 1 件だけで，画面にサインアップのタブはない．API はログインのトークンがないと 401 で，Lambda まで届かない．Bedrock を呼ぶのは Lambda の実行ロールだけ
  - 構成（`terraform state list`）：画面の配信は `aws_cloudfront_distribution.website`（＋`aws_cloudfront_origin_access_control.website`），画面ファイルは `aws_s3_bucket.website` と `aws_s3_object.*`（index.html，config.js，assets の js・css），認証は `aws_cognito_user_pool.chatbot`・`aws_cognito_user_pool_client.chatbot`・`aws_cognito_user.allowed[0]`，API の入口は `aws_api_gateway_rest_api.chatbot`（`/chat` の POST，`aws_api_gateway_authorizer.cognito`，`aws_api_gateway_stage.prod`），処理は `aws_lambda_function.chat`（＋`aws_lambda_permission.api_gateway`），回答の生成は `aws_iam_role_policy.chat_lambda_bedrock` で許可した Bedrock（Nova Lite），ログは `aws_cloudwatch_log_group.chat_lambda`
  - 月額試算（推論分）：単価は AWS の Price List API で確認した us-east-1 の Nova Lite（入力 0.00006 USD／1K トークン，出力 0.00024 USD／1K トークン，つまり 100 万トークンあたり 0.06／0.24 USD）．利用者 100 人 × 1 日 10 回 × 20 日 ＝ 20,000 回／月と仮定する
    - 実測の 1 往復（入力 14・出力 27）のままなら，20,000 ×（14 × 0.06 ＋ 27 × 0.24）／100 万 ＝ 約 0.15 USD／月
    - 会話を続けると履歴が入力に積まれるので，入力 2,000・出力 500 トークンを上限の目安にすると，20,000 ×（2,000 × 0.06 ＋ 500 × 0.24）／100 万 ＝ 4.80 USD／月
    - Lambda・API Gateway・CloudFront・S3・CloudWatch Logs は，この回数ならどれも推論より小さい見込みで，単価の確認は推論分だけにとどめた（無料利用枠の条件も未確認）
- AI ツールを使った箇所と、自分で確かめた範囲：発展1 の `index.py` の Gemini 呼び出し部分と，発展2-1 のカナリアの回数・応答時間を集計するスクリプトは AI ツールに下書きさせた．plan の差分，apply の結果，ログの `Using model`・`usage`・`REPORT` の行，切り替え前後の振り分け回数は自分で出力を読んで確かめた
- 気づき・疑問：
  - plan の件数を先に決めておき（実装なら `0 to add, 1 to change, 0 to destroy`），それと一致しなければ apply しない，という手順にしたら，毎回落ち着いて進められた．講義の「plan を読んでから apply」は，何を読むかを先に決めておくと実行しやすい
  - 発展2 で 30 回呼んで Green に当たったのは 1 回だけだった．10% のカナリアで判断に必要な件数を集めるには，思ったより多くの呼び出しが要る

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` → `us.amazon.nova-micro-v1:0`．短い質問なら小さいモデルで足りるか，速さと回答の違いを見たかった（共有の Bedrock でも使える Nova の範囲で選んだ）
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`．変わるのは `aws_lambda_function.chat`（update in-place）の環境変数 `MODEL_ID` が `"us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"` になるところだけで，出力の `model_id` も同じように変わる
- 変更の前後の結果（同じ質問での違い）：同じ質問を Lambda に直接 2 回ずつ送った（画面と同じ本文）

| | モデル（ログ） | 回答 | 出力トークン | Lambda の Duration |
|---|---|---|---|---|
| 前 | nova-lite | 「インターネットを通じて共有されるデータやアプリケーションなどの情報資源を利用するサービスや技術」 | 30，31 | 551 ms，567 ms |
| 後 | nova-micro | 「インターネットを通じてオンデマンドでアクセス可能で，スケーリング可能な共有インフラストラクチャーサービス」 | 33，34 | 5708 ms（設定変更直後の初回），445 ms |

  入力はどちらも 14 トークン．一文の説明ならどちらも十分で，速さも初回以外は大差がなかった．単価は Micro のほうが安い（入力 0.035・出力 0.14 USD／100 万トークン）ので，この用途なら Micro でもよいと思う．なお設定を変えた直後の 1 回目は，新しい実行環境の起動と共有 Bedrock への切り替えが重なって 5 秒以上かかった
- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を手で `us.amazon.nova-lite-v1:0` に書き直し（Git に入っていないので `git restore` では戻らない），plan が `0 to add, 1 to change, 0 to destroy.` で `MODEL_ID` が逆向きに変わるだけであることを見てから apply．`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` のあと，同じ質問で 200 が返った

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Gemini API（`generativelanguage.googleapis.com` の `v1beta`），`gemini-3.5-flash-lite`
- API の仕様（認証・リクエストとレスポンスの形）：
  - 先に Codespaces から `curl` で最小の 1 リクエストを送り，HTTP 200（0.68 秒）で回答が `candidates[0].content.parts[0].text`，トークン数が `usageMetadata`（このときは prompt 9・candidates 73）に入ることを確かめた
  - 認証は IAM ロールではなくヘッダー `x-goog-api-key`．履歴は `contents` で，役割は `user` と `model`，本文は `parts[].text`．生成の設定は `generationConfig`（`maxOutputTokens`・`temperature`・`topP`）で，Bedrock の `inferenceConfig` の値をそのまま移した
  - Lambda には `index.py` しか載せていないので，HTTP は標準ライブラリの `urllib.request` で書いた．`MODEL_ID` が `gemini` で始まるときだけ Gemini を呼び，それ以外は今までどおり Bedrock を呼ぶ分岐にした
- API キーの渡し方：`aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"` で CLI から保存した（Terraform の変数を通さないので state にキーは残らない）．`lambda.tf` に `data "aws_secretsmanager_secret"`（名前から ARN を引くだけ），このシークレットだけを対象にした `secretsmanager:GetSecretValue` のポリシー，環境変数 `GEMINI_SECRET_ARN` を足し，`index.py` は初回だけ `get_secret_value` で読んでグローバルに持つ．plan は `Plan: 1 to add, 1 to change, 0 to destroy.`（ポリシーの作成と Lambda の更新）
- 観測した失敗と、その原因・修正の根拠：
  - 最初の版では，画面から来る履歴の役割 `assistant` をそのまま Gemini に送っていた．仕様では `user` と `model` なので 400 になると予想して，履歴付きの質問（「では，オンプレミスとの違いを一文で」）を送ったが，実際には 200 で正しく答えが返った．エラーにならないまま仕様と違う形で動いているのはかえって気持ちが悪いので，ドキュメントどおり Gemini に送るときだけ `assistant` → `model` に変える修正を入れた（plan は `0 to add, 1 to change, 0 to destroy.`）．修正後も履歴付きの質問は 200 で，内容も前の発言を踏まえた比較になっていた
  - 出力の形の違い：最初の版の 1 回目の回答は `**…**` のように Markdown の強調付きで返り，この画面ではそのまま記号として表示される．Nova ではこうした記号は付かなかった．モデルを替えるときは，API の形だけでなく出力の書式も画面側で扱えるかを確かめる必要がある
  - 429（レート制限）やタイムアウトは今回の回数では出なかった
- 動作の結果（Lambda のログなど）：`Using model: gemini-3.5-flash-lite`，`Gemini usage` の行に `promptTokenCount` 12・`candidatesTokenCount` 25（1 問だけ），履歴付きでは `promptTokenCount` 45・`candidatesTokenCount` 28．Bedrock を呼ばないので `Switching to the shared Bedrock role` の行は出なくなった．初回はシークレットの読み出しも重なって 5 秒ほど，2 回目以降は 2 秒前後
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：`git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf` と `model_id` の手での書き直しのあと，`Plan: 0 to add, 1 to change, 1 to destroy.`（Gemini 用ポリシーの削除と Lambda の更新），apply 後のログは `Using model: us.amazon.nova-lite-v1:0`．シークレットは片付けで削除した

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：① Green のエラーが 0 件（StatusCode・本文とも 200，ログに `Error:` がない），② コールドスタートを除いた `Duration` の中央値が Blue の 2 倍を超えない，③ 回答が途中で切れていない（`stopReason` が `end_turn`）．Green が 3 件未満のときは，さらに 30 回呼んでから判断する
- 2-1 Green の変更：`model_id` を `us.amazon.nova-micro-v1:0` にした（1 か所だけ）．`stable_version = "1"`，`canary_weight = 0.1`
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化：`Plan: 3 to add, 3 to change, 2 to destroy.`（`aws_lambda_alias.live` の作成，API Gateway のデプロイと Lambda の許可の置き換え，統合・ステージ・Lambda の更新）．適用後の最初のバージョンは `1`
  - カナリア：`Plan: 0 to add, 2 to change, 0 to destroy.`（Lambda の環境変数と新しいバージョン `2`，エイリアスの `routing_config`）
  - 切り替え：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "1" -> "2"`，`routing_config` が消える）
  - 切り戻し：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "2" -> "1"`）
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：1 回目の 30 回は Blue 29・Green 1 で基準の件数に足りず，追加の 30 回は Blue 26・Green 4．合計 60 回で Green は 5 回（約 8%）

| バージョン | 回数 | エラー | Duration 中央値（コールドスタート除く） | stopReason | 出力トークン中央値 | Using model |
|---|---|---|---|---|---|---|
| 1（Blue） | 55 | 0 | 596 ms | すべて end_turn | 52 | nova-lite |
| 2（Green） | 5 | 0 | 403 ms | すべて end_turn | 32 | nova-micro |

  ログストリーム名の `[1]`・`[2]` でバージョンを分けて集計した．各バージョンの最初の 1 回はコールドスタート（`Init Duration` あり）なので除いた
- 2-1 切り替えたか、切り戻したか、その理由：3 つの基準をすべて満たしたので，いったん全体を Green に切り替えた（その後の 10 回はすべてバージョン 2）．そのうえで，切り戻しの手順と時間を確かめるために Blue に戻した（その後の 10 回はすべてバージョン 1）．なお Green は 5 件しかなく，「回答が質問に沿っているか」は中身を目で見た範囲の判断なので，本番なら件数を増やしてから決めたい
- 2-1 切り戻しにかかった時間：`stable_version = "1"` に書き換えてから plan と apply を終えるまで 32.8 秒．エイリアスの指す先を変えるだけなので，Lambda や API Gateway を作り直す必要はなかった
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：`aws lambda update-alias --function-version 2` は 1.6 秒で終わった（コードは `stable_version = "1"` のまま）．そのあとの `terraform plan` には `function_version = "2" -> "1"` と `Plan: 0 to add, 1 to change, 0 to destroy.` が出て，実物とコードがずれていることが分かる．今回はコードを正として apply し，実物を 1 に戻した（その後の 6 回はすべてバージョン 1）．緊急時に CLI で先に止めるのは速くてよいが，そのままにすると次に誰かが apply したときに意図せず元に戻るので，落ち着いたらコード側を実物に合わせるか，実物をコードに合わせるかを決めて，どちらかに必ずそろえる必要がある
- 2-2 使った AI と、指示（貼り付け）：未実施
- 2-2 ① デプロイの報告と、自分の判断：未実施
- 2-2 ② カナリアの状況の報告と、自分の判断：未実施
- 2-2 ③ 切り替えの報告と、自分の判断：未実施
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：未実施（2-1 を自分で一周したところで時間切れとなった）

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：`Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`（37 件は演習の 36 件と発展2 のエイリアス）（`terraform plan -destroy -out=...` で `Plan: 0 to add, 0 to change, 37 to destroy.` と削除だけであることを確かめてから，その計画を apply したので，最後の行は Destroy ではなく Apply の表示になった）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`（版 40 件と削除マーカー 25 件も削除）
- そのほか：発展1 のシークレット `simplechat/gemini-api-key` を `delete-secret --force-delete-without-recovery` で削除．CLI で Lambda・S3・CloudFront・API Gateway・Cognito・CloudWatch Logs・Secrets Manager に `simplechat` のものが残っていないことを確認した．Codespace は提出後に停止する．
