# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```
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
      + source_code_hash               = "ViUGuAuVGZr3M5rOjdYeXB0JTR2TFVdsZfFalmfvEOc="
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
              + "MODEL_ID" = "us.amazon.nova-lite-v1:0"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }

```

- STEP 4 の apply の最後の行：36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：E2CN5JHPINNKI2
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```
Bedrock response: {"output": {"message": {"content": [{"text": "私について知りたい情報をいくつか提供しましょう：\n\n1. **名前と役割**：\n   - **名前**：私は「Open Assistant」と呼ばれています。これは、オープンソースのコミュニティによって開発・改善されているAIアシスタントです。\n   - **役割**：私の主な役割は、さまざまな質問に答え、情報を提供し、ユーザーのニーズに応じて対話することです。幅広いトピックに関する質問に対応できるよう設計されています。\n\n2. **機能と能力**：\n   - **自然言語処理**：会話を理解し、それに対して適切な回答を生成する能力があります。これにより、ユーザーとの自然な対話が可能です。\n   - **知識ベース**：多岐にわたるトピックに関する情報を持っており、それに基づいて質問に答えることができます。ただし、常に最新の情報ではない可能性があるため、特に重要な決定を行う際には、追加の情報源を確認することをお勧めします。\n   - **言語サポート**：複数の言語での対話が可能ですが、言語によっては対応が限られることがあります。\n\n3. **開発と更新**：\n   - **オープンソース**：オープンソースプロジェクトとして開発されており、世界中のボランティアや開発者によって継続的に改善されています。誰もが貢献できる仕組みになっています。\n   - **継続的な学習**：新しいデータや情報を学習し、それに基づいて回答の精度や品質を向上させるための継続的な更新が行われています。\n\n4. **プライバシーとセキュリティ**：\n   - **データ保護**：ユーザーのプライバシーを尊重し、対話内容を保存したり個人情報を収集したりすることはありません（ただし、特定のプラットフォームやサービスによっては異なるポリシーが適用される場合があります）。\n   - **セキュリティ対策**：開発・運用においてセキュリティ対策が施されており、データの安全性を確保するよう努めています。\n\n5. **制限と注意点**：\n   - **知識の限界**：人間の専門家と同等の知識を持っていることはありません。特に専門的なトピックや最新の動向については、信頼できる専門家や情報源に確認することをお勧めします。\n   - **バイアスと誤情報**：トレーニングデータに含まれるバイアスや誤情報が回答に反"}], "role": "assistant"}}, "stopReason": "max_tokens", "usage": {"inputTokens": 402, "outputTokens": 512, "totalTokens": 914, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}

```

- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展1・発展2のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：発展1
- やったこと：Gemini APIへ接続先を変更し、CloudFront経由で回答を取得した。Lambdaのログでプロバイダー、モデル名、トークン数、実行時間を確認した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
- AI ツールを使った箇所と、自分で確かめた範囲：

AIツールには、Geminiへ切り替えるためにMODEL_PROVIDERとBedrock/Geminiの呼び出し処理を分ける構成案、Terraformで必要になるSecrets Manager参照・IAM権限・環境変数、計画確認の手順を尋ねた。生成されたコード案はそのまま適用せず、index.py内の既存関数、ロール変換、応答解析、Terraformの差分を読んで理解し、必要箇所を自分で変更した。

自分で確認した範囲は、Gemini APIへのローカルテスト、Secrets Managerへキーを保存したこと、Terraformのmodel_providerとmodel_idの設定、terraform validateとterraform planの成功、1対1のIAMポリシー変更、CloudFrontからの動作確認、LambdaログのUsing provider、Using model、Gemini token usage、REPORTである。
- 気づき・疑問：外部APIではレスポンス形式、認証ヘッダー、生成設定、トークン数の項目が異なることを確認できた。

### 実装 の記録

<!-- 実装に取り組んだ場合だけ書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方（実際に戻した場合はその結果）：

### 発展1 の記録

<!-- 発展1 に取り組んだ場合だけ書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：GeminiAPI（generativelanguage.googleapis.com）、gemini-3.5-flash-lite

- API の仕様（認証・リクエストとレスポンスの形）：

| 項目 | Bedrock（元のコード） | Gemini API（宿題で取り組んだコード） |
| :---: | :---: | :---: |
|呼び出し先|bedrock_client.invoke_model(modelId=...)|POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent|
| 認証 | Lambda の実行ロール（IAM） | ヘッダー x-goog-api-key |
| 会話履歴 | messages。役割は user・assistant | contents。役割は user・model |
|質問本文|"content": [{"text": ...}]|"parts": [{"text": ...}]|
|生成の設定|inferenceConfig（maxTokens・temperature など）|generationConfig（maxOutputTokens・temperature など）|
|モデルの回答|output.message.content[0].text|candidates[0].content.parts[0].text|
|トークン数|usage|usageMetadata|

- API キーの渡し方：

1.aws secretsmanager create-secretでシークレットを作成した

2.simplechat/gemini-api-keyという名前をTerraformのdataで参照した

3.Lambdaにsecretsmanager:GetSecretValue権限を付けた

4.シークレットのARNを環境変数でLambdaに渡した

5.コード内でget_secret_value()を使って読み出した

- 観測した失敗と、その原因・修正の根拠：観測した失敗なし
- 動作の結果（Lambda のログなど）：
```
実際の入力：こんにちは。回答中のモデルについて教えて
実際の出力：こんにちは！私についてのご質問ですね。

      私はGoogleが開発したAIアシスタントです。特定の固有名詞というよりは、Googleの最先端の大規模言語モデル（LLM）をベースに動作しています。

      主な特徴や、私にできることは以下の通りです：

      * **自然な対話**: 日本語をはじめとする多くの言語で、自然な会話や質問への回答ができます。

      * **情報提供**: 科学、歴史、文化、日常の雑学など、幅広いトピックについてお答えします。

      * **文章作成・編集**: メールの作成、ブログ記事の構成案、翻訳、要約、添削などが得意です。

      * **アイデア出し**: ブレインストーミングの相手や、企画のアイデア出し、ネーミングの提案などもお手伝いします。

      * **プログラミングサポート**: PythonやJavaScriptなど、さまざまな言語のコード作成やエラーチェックができます。

      何かお手伝いできることはありますか？気になることや、聞いてみたいことがあれば何でも気軽に話しかけてくださいね！

------------------------------------------------------------------------------------
Using provider: gemini

Using model: gemini-3.5-flash-lite

Gemini token usage: {"promptTokenCount": 8, "candidatesTokenCount": 228, "totalTokenCount": 236}

Duration: 3839.42 ms    
Billed Duration: 4181 ms        
Memory Size: 128 MB
Max Memory Used: 91 MB   
Init Duration: 341.42 ms
```

### 発展2 の記録

<!-- 発展2 に取り組んだ場合だけ書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます）。 -->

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

- 片付けの状況：済
- `terraform destroy` の最後の行：Destroy complete! Resources: 37 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：バケット simplechat-tfstate-アカウントID-us-east-1 を削除しました。