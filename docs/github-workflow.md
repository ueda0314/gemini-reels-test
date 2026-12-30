# GitHubを使う制作・通知の運用

## 制作開始前（毎テーマ）
- 接続されたリポジトリと既定ブランチ、対象動画、既存PRを確認。GitHubコネクタ→クラウドの公式CLI（gh）→ユーザーが必要な画面を開く、の順で進める。自分のリポジトリ以外や無関係なファイルは操作しない。
- 認証済み gh を使える場合は `python3 pipeline/github_preflight.py OWNER/REPO`。接続先の読み取りと表示される権限を確認。新規制作なら `python3 pipeline/github_preflight.py OWNER/REPO reel/SLUG` で実際に使うブランチを作成し、書き込みできることを確認。コネクタでも同じ手順。既に同じ動画のブランチがあるなら再利用し、別の作業を上書きしない。
- GitHub Appでは対象リポジトリ、Contents（読み書き）、Pull requests（読み書き）、Actions（読み取り・必要時の実行）、Issues（必要な操作）の許可を確かめる。ActionsのGITHUB_TOKENとAIの接続権限は別。
- 403/404等が出たらエラーと失敗した操作、対象リポジトリを確認。403は権限や利用制限などがあり、同じ失敗を何度も試さない。権限変更画面は本人へ案内し、許可後に失敗した操作を再試行。無関係なローカルフォルダをクローンしない。ブラウザでの迂回を標準にしない。
- 公式：[GitHub Appのアクセス確認](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) ／ [APIエラー](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api) ／ [Actionsのトークン](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) ／ [接続済みアプリ設定（本人）](https://github.com/settings/installations)

## 1テーマ1チャット・1ブランチ
- `reel/<slug>` を使用し、動画ごとの `videos/<slug>/` で台本・資料・レビューを管理する。メインへの直接書き込みや既存動画の巻き戻しは避ける。
- 台本承認前に本番動画を生成しない。承認後にPRを出し、自動チェック・静止画の確認を済ませてから持ち主がマージする。
- 本人がローカルを使いたい場合は、対象リポジトリだけを開く。ローカル作業の可否は本人の意向を優先する。

## 完成通知（Codexが待機し続ける必要はない）
1. 初回の見本実行より先に、本人がリポジトリの Watch → All Activity（または Issues と Actions の通知）を設定し、[通知設定](https://github.com/settings/notifications) でメール・モバイル等の受け取り先を選ぶ。 [公式の通知設定](https://docs.github.com/en/subscriptions-and-notifications/get-started/configuring-notifications)
2. PRチェック開始時は数分〜十数分、本番生成開始時は通常10〜40分程度を目安として、対応するPR / Actionsリンクを提示。長尺・混雑時は長くなる。過去の所要時間が分かれば更新する。
3. Actionsが本番動画をReleaseに置き、【確認】Issue（動画・チェック・出典・投稿文・所要時間・確認操作のリンク）を作成する。失敗時はActions通知と実行ログを確認する。
4. 通知を設定済みなら、AIによる頻繁な進捗確認や定期ポーリングは不要。持ち主が状況確認や修正を頼んだときに確認する。
5. 初回見本の通知が届くことを確認する。見本は投稿できない。通常動画は持ち主が確認Issueに /approve または /now と書くまで投稿しない。
