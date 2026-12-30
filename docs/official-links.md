# 設定に使う公式リンク集

手順の各段階で該当するリンクを1つ提示し、本人が開く場所・押す場所を2〜3手で説明する。
スクリーンショットに秘密情報がある場合は隠してもらう。URLを推測して案内せず、公式資料を参照する。

| 用途 | 公式の案内・本人用の画面 |
|---|---|
| GitHub登録・リポジトリ | [登録](https://github.com/signup) / [新規作成](https://github.com/new) |
| GitHub連携・403 | [アプリのアクセス管理](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps) / [本人の設定](https://github.com/settings/installations) / [APIエラー](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api) |
| GitHub通知 | [公式手順](https://docs.github.com/en/subscriptions-and-notifications/get-started/configuring-notifications) / [本人の設定](https://github.com/settings/notifications) / [iPhone](https://apps.apple.com/app/github/id1477376905) / [Android](https://play.google.com/store/apps/details?id=com.github.android) |
| Codexクラウド | [公式ネット接続の説明（旧クラウド）](https://learn.chatgpt.com/docs/cloud/internet-access) |
| GitHub CLI | [公式サイト](https://cli.github.com/) / [ログイン案内](https://cli.github.com/manual/gh_auth_login) |
| Claude Cloud | [公式環境設定](https://code.claude.com/docs/en/cloud-environments) / [本人が接続](https://claude.ai/connect-github) |
| VOICEVOX | [公式利用規約・音声](https://voicevox.hiroshiba.jp/) / [ずんだもん等](https://zunko.jp/) |
| Instagram・Threads・Facebook | [Meta公式開発者ドキュメント](https://developers.facebook.com/docs/) / [本人のアプリ設定](https://developers.facebook.com/apps/) / [本人のトークン確認](https://developers.facebook.com/tools/debug/accesstoken/) |
| YouTube | [YouTube Data API公式](https://developers.google.com/youtube/v3/getting-started) / [本人のGoogle Cloud設定](https://console.cloud.google.com/) |

制作リポジトリが決まったら以下を実際の `OWNER/REPO` に置き換えて渡す。
- Actions（動画）：https://github.com/OWNER/REPO/actions/workflows/render.yml
- Issues（完成通知）：https://github.com/OWNER/REPO/issues
- Secrets（本人のみ）：https://github.com/OWNER/REPO/settings/secrets/actions
- Actions（接続確認）：https://github.com/OWNER/REPO/actions/workflows/check.yml

公開された公式説明ページは許可一覧にある範囲で資料として読み取る。アカウント作成、ログイン、権限付与、規約同意、秘密情報の画面、SNS管理画面は本人が操作する。
