# 動画の作り方（AIが読む）

動画は `videos/<slug>/script.json` 1つで決まる。3Dの絵・動き・カメラ・字幕・効果音・表紙・投稿文は、ここから自動で作られる。

## テーマから動画まで

1. **テーマ決定と資料調査** — 1テーマ1チャット、1つの `reel/<slug>` ブランチ。まず `docs/github-workflow.md` に従いGitHub権限を確認する。資料は許可された公式本文に限り、原文の引用を `videos/<slug>/sources.json` に残す。
   `[{"claim": "台本の主張", "quote": "資料の原文そのまま", "url": "https://..."}]`
2. **台本作成** — `templates/quiz.json`（クイズ）、`explain.json`（解説）、`ranking.json`（ランキング）、`journey.json`（試行錯誤・発明史）から選ぶ。各場面の絵・見せたい主役・ナレーション・目安時間も用意する。
3. **初心者レビュー・修正** — `docs/beginner-review.md` に従い独立したレビュー専用チャットに台本・絵コンテを渡し、言葉、因果関係、興味、映像の飛躍を修正する。
4. **裏取り** — 主張ごとに資料の原文を照合する。数字だけでなく、開発の事実、順序、材料の選択理由、反論や例外も調べる。台本を変えた場合は必要なレビューを再度実施する。
5. **持ち主に台本を提示して承認を得る** — 見出し・ナレーション・映像の流れ・尺の目安・出典を見せる。承認後、`templates/review.json` をもとに実際のレビュー、裏取り、本人承認の記録を作る。記録のハッシュと台本・資料が一致している必要がある。
6. **動画生成と品質チェック** — 既存の型と動きから作り、主役が大きく見えるよう `focus`、`size`、寄りのカメラを使う。自動チェックに合格するPRを1つ出し、静止画一覧を自分で見て主役の大きさ・文字との重なり・場面のつながりを確認する。生成目安とActionsリンクを伝える。
   ```bash
   python3 pipeline/check_script.py videos/<slug>/script.json
   python3 pipeline/check_review.py videos/<slug>
   ```
   GitHub Actionsは、PRで本番音声の台本・映像チェックと静止画を生成する。手元に環境があるときは `DRAFT=1` で声なしの下書きも確認できる。自動チェックの失敗は原因を直す。
7. **完成通知・動画確認** — PRが本人にマージされるとGitHubで動画を生成し、【確認】Issueで動画リンク・チェック結果・出典・制作時間を通知する。GitHubのWatchと通知設定を初回に確認し、AIが頻繁に監視する必要はない。
8. **投稿承認・自動投稿** — 本人が【確認】Issueに `/approve` または `/now` と書いたときだけ投稿する。見本は投稿しない。

## 試行錯誤型
- 身近な材料・日常の疑問から入り、試して起きた結果、欠陥、改善に使った材料とその理由の順でつなぐ。
- `hook → start → try1 → problem1 → improve1 → why1 → result → end`。試行を増やす場合は `try2 → problem2 → improve2 → why2` を追加する。
- 史実の説明には資料を付け、想像で実際の開発手順や発言を作らない。身近な例を用いる場合はたとえと史実を区別する。
- 新しい素材・専門用語を出す前に「なぜ必要か」を示し、後から視聴者が自分の言葉で説明できる構成にする。

## 映像の見やすさ
- 伝えたい物を話している瞬間に大きく、中央付近で見せる。背景・脇役・ラベルで主役を隠さない。部品を同時に出しすぎず、重要な比較は寄りのカットを入れる。
- `focus: "主役のID"` を場面に設定する。試行錯誤型では各場面に必須。他の型でも show / reveal / grid / bars がある場面では指定する（grid は明示ID、棒グラフは bar0 など）。画面上で十分大きく文字に隠れずに見える時間を自動検査する。
- `cam: {"view":"near","on":"主役のID","zoom":0.8}` のように寄る。zoomは小さいほど近い。 `size` と `at` も調整できる。画面をはみ出さないようにする。
- 静止画一覧で、スマホで見てもどれを見るべきか分かることを確認。台本が分かりやすくても映像が分かりにくい場合は修正する。

## 台本のコツ

- 最初の1文（hook）は34文字まで。答えが気になる問いか、当たり前を疑う一言にする
- 1場面 = 1つのこと。ナレーションは62文字まで。全体で40〜60秒
- 見出し（`head`）は2行、1行13文字まで。`hl` は強調する行の番号（0から）
- **答えを先に出さない。** 答えが入る見出しは `"hlOn": "言葉"` で、その言葉を言う瞬間に出す。`"answer"` に答えの言葉を書いておくと、先に出ていないかを自動で調べる
- 解説は「予想（普通ならこうなるはず）」のすぐ次に「ところが実際は」を置き、続けて読んで話がつながるか確かめる
- 読みまちがえる言葉は `"yomi"` に読みを書く
- 言い切らない。例外や限界は `citation.note` に書く

## 場面の書き方

```json
{ "id": "peanut", "say": "次は、ピーナッツ。細かくひいて入れる、味の決め手だよ。",
  "head": ["材料2", "ピーナッツ"], "hl": 1, "cam": ["right", "near"],
  "acts": [ { "do": "drop", "item": "peanut", "count": 3, "on": "ピーナッツ", "color": "#c58f52" },
            { "do": "label", "text": "味の決め手！", "to": "pot", "color": "y", "on": "味の決め手" } ] }
```

- `on` … 動き出す時。ナレーションの中の言葉（その言葉を読み始める瞬間）か、場面の頭からの秒。`"wait": 0.3` で少し遅らせる
- `set` … 部屋。場面ごとに変えられる。`keep: true` … 前の場面の物を残す（書かなければ片づく）
- `cam` … カメラ。2つ以上並べるとカットが変わる。書かなければ自動

**部屋:** `kitchen`（鍋つき。材料を入れる動画）/ `room` / `lab` / `shop` / `street` / `stage`（台の上。数字やランキング）

**カメラ:** `front` `near`（寄り） `left` `right` `high` `low` `far`。`{"view":"near","on":"物の名前"}` で物に寄る

**置き場所（at / to）:** `center` `left` `right` `back` `frontleft` `frontright`、`row`（同じ場面の row どうしを横一列に並べる）、`[x, y, z]`

## 動き

| do | 何が起きるか | 主な書き方 |
|---|---|---|
| `show` | 上から弾んで出る | `item` か `who`、`at`、`size`、`from: "left"`（人が歩いて入る） |
| `drop` | 鍋に落ちて、しぶきが上がり、色が変わって具が浮かぶ | `item`（複数なら並び）、`count`、`color`（スープの色） |
| `stir` | おたまで混ぜる | `sec` |
| `move` / `walk` | 物が弧を描いて移る／人が歩く | `item` か `who`、`to` |
| `give` | 人から人へ渡す | `who`、`to`、`item` |
| `gesture` | 人のしぐさ | `who`、`pose`: think / point / cheer / hold / shrug / work / idle / nod / shake |
| `say` | 口を動かして吹き出し | `who`、`text`（10文字くらいまで） |
| `label` | 物の上に札 | `text`、`to`、`color`: red / teal / blue / y / w、`big` |
| `bars` | 棒グラフが1本ずつ伸びる | `bars: [{label, value, text, cls}]`、`gap` |
| `grid` | たくさん並べて数を見せる | `item`、`n`、`per`（横の数）、`at`、`id` |
| `count` | 3・2・1 のカウントダウン | `sec` |
| `reveal` | 光と紙ふぶきで答えが出る | `item` |
| `shake` / `hide` / `confetti` | 揺れる／消える／紙ふぶき | `item` |

**人** は `cast` に書き、`who` か `item` で呼ぶ: `"cast": {"a": {"shirt": "#2a9d8f", "hair": "#5b3a26", "style": "bun / long", "glasses": true, "coat": true}}`

**部品:** 食べ物 beef peanut rice annatto bananaflower eggplant beans greens paste stew tomato carrot onion egg apple fish bread jar cup ／ もの book phone laptop clock coin bill box gift pill bulb heart brain flask key mail magnifier trophy bed table chair tree house car sign（`text`） card（`text`） plant　（`color` で色を変えられるもの: jar cup book phone box gift heart flask table chair house car）

## 無い部品を足す

`videos/<slug>/items.js` に書く。床に置いた状態（底が y=0）、正面が +z、高さ 0.5 くらい。丸・箱・円柱・回転体の組み合わせで作り、**特徴を2〜3個**入れる（1色の丸だけにしない）。同じ名前にすれば、元の部品を置きかえられる。

```js
import {V, mat, ball, box, cyl, lathe, tube, limb} from '/video3d/parts.js';
export default {
  lemon(g) {
    ball(.2, mat(0xffd83b, {roughness: .35}), V(0, .2, 0), g, [1.25, 1, 1]);
    ball(.05, mat(0xf2c62c), V(.25, .2, 0), g);
    limb(V(-.24, .2, 0), V(-.3, .24, 0), .015, mat(0x5a8f3c), g);
  },
};
```

## 同じに見えないように

型と部品が同じでも、テーマごとに部屋・色・カメラ・見せ方を変える。似た動画の量産は SNS に嫌われ、YouTube では収益化の対象外になることがある。前の2本と同じ部屋・同じフックの言い方は避ける。
