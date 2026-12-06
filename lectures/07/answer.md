# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text

```

- STEP 4 の apply の最後の行：
- STEP 4 の `cloudfront_distribution_id`：
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text

```

- 気づき・疑問：

## 宿題

どこまで進んだか：基礎
やったこと：演習の STEP 1〜5 で、AWS への SSO ログイン、state 用 S3 バケットの作成、画面のビルド、plan の確認、apply、公開 URL でのログインと質問、ログイン前の 401 の確認、Lambda のログの確認を行い、基礎の 4 項目（動作・公開範囲・構成・月額試算）を記録した

Apply complete! Resources: 36 added, 0 changed, 0 destroyed. と cloudfront_distribution_id = E3BIIG7C4RZBF0

基礎の記録：

動作：2026-12-06 に画面から「桃太郎の話を3行で教えて」を送り、桃から生まれた桃太郎が犬・猿・雉を仲間にして鬼退治をする、という 3 行の回答が返った。Lambda のログでは、使ったモデルは us.amazon.nova-lite-v1:0、トークン数は入力 11／出力 84（合計 95）、実行時間は Duration 3145.92 ms（課金 3417 ms、Init Duration 270.62 ms を含むコールドスタート）、メモリは 128 MB 中 90 MB を使用

公開範囲：

画面の URL（CloudFront）：URL を知っていれば誰でも画面（HTML・JS）は表示できる。S3 バケットは一般公開を禁止していて、CloudFront 経由でしか読めない
API（API Gateway の POST /chat）：Cognito のトークンがないと 401 になる。ログインした利用者だけが使える
サインアップ：画面からはできない（Create Account のタブがない）。allowed_emails に書いた自分のアドレスだけが、Terraform で作られたユーザーとしてログインできる
ログインしないとできないこと：質問を送ること（Lambda と Bedrock の呼び出し）。料金がかかる処理は、ログインが必須になっている
構成（terraform state list で確認）：

役割	リソース
画面の配信（CDN）	aws_cloudfront_distribution.website、aws_cloudfront_origin_access_control.website

画面ファイルの保存	aws_s3_bucket.website（_policy・_public_access_block・_cors_configuration）、aws_s3_object.frontend・index_html・config_js
利用者の認証	aws_cognito_user_pool.chatbot、aws_cognito_user_pool_client.chatbot、aws_cognito_user.allowed

API の入口	aws_api_gateway_rest_api.chatbot、aws_api_gateway_authorizer.cognito、aws_api_gateway_resource.chat、aws_api_gateway_method.chat_post、aws_api_gateway_integration.chat_post、OPTIONS（CORS）一式、aws_api_gateway_deployment.chatbot、aws_api_gateway_stage.prod
アプリの処理	aws_lambda_function.chat、aws_iam_role.chat_lambda、aws_lambda_permission.api_gateway

回答の生成	Bedrock 自体は Terraform のリソースではない。aws_iam_role_policy.chat_lambda_bedrock（InvokeModel の許可）と、Lambda の環境変数 MODEL_ID で使う
ログ	aws_cloudwatch_log_group.chat_lambda（保持 7 日）、aws_iam_role_policy_attachment.chat_lambda_basic（ログを書く権限）


月額試算（推論のみ）：

質問数の仮定：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回／月
単価：Amazon Nova Lite（米国内のクロスリージョン推論・Standard）は、100 万トークンあたり入力 $0.06・出力 $0.24（Amazon Bedrock の料金ページ）
実測（1 回あたり入力 11・出力 84 トークン）のままの場合：20,000 ×（11 × 0.06 ＋ 84 × 0.24）÷ 1,000,000 = 20,000 × 0.00002082 ≒ $0.42／月
会話を続けると、それまでの履歴が入力に積み上がる。平均を入力 300・出力 300 トークンと見積もると：20,000 ×（300 × 0.06 ＋ 300 × 0.24）÷ 1,000,000 = $1.80／月
推論以外（概算）：Lambda はリクエスト料金 ≒ $0.004 と実行時間（128 MB × 約 3.4 秒 × 20,000 回 ≒ 8,500 GB 秒）≒ $0.14、API Gateway（REST）は 100 万件あたり $3.50 で ≒ $0.07。CloudFront・S3・CloudWatch Logs はこの規模では数セント程度。Cognito は月間アクティブユーザー合わせて 月 $1〜2.5 程度 の見込み

：AWS へのログインと実行先のアカウント・ロール、plan の件数（36 to add、destroy 0）、apply の結果、ブラウザでのログインと回答、ログイン前の 401、Lambda のログの値（モデル・トークン数・実行時間）

気づき・疑問：
出力の単価は入力の 4 倍なので、回答の長さ（maxTokens）が費用に効く。会話の履歴が長くなるほど入力が増える（Lambda は履歴を 20 件で打ち切っている）
Codespaces を止めても AWS の料金は止まらない。state を S3 に置いているので、Codespace を作り直しても destroy できる
応答の約 3 秒はほとんど LLM の生成時間なので、長い回答では API Gateway の 29 秒の上限に近づく可能性がある。そのときは stream で返すなど、応答の方法を変える必要がありそう


<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎 
- やったこと：


- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
- AI ツールを使った箇所と、自分で確かめた範囲：
- 気づき・疑問：

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
