# 同人・支援サイト（成人向けを含む）

年齢確認は Cookie や設定で越えてよい（利用者の許可）。ログインが要るものは利用者の Chrome を使う。有料の支援・購入・書き込み・いいねはしない。無料のフォローはしてよい。

## ci-en（ci-en.dlsite.com）
- 検索：`/search?keyword=<語>&mode=article&page=N`（作り手は `mode=creator`）。**スペース区切りの複数語は語句の一致になり 0 件**なので 1 語で引く。1 ページ 20 件。カードに作り手の種類（ゲーム・イラスト…）が出る。
- 作り手の記事一覧：`/creator/<id>/article?page=N`。
- curl：既定の UA・1 分 6 本で通る（`curl -x <proxy> --rate 6/m -o a_<id>.html <URL…>`、URL を並べて 1 回）。独自の UA を付けた一括取得は止められた。検索ページは curl だと Cloudflare の確認画面、利用者の Chrome では通る。
- フォロワー限定（無料）：利用者の Chrome で記事ページの「フォローする」を JS で押す → 同じ作り手の記事を同一オリジンの fetch で読める（12 秒以上の間隔）。続きが有料プランなら、そこまでを保存する。
- R-18：利用者の Chrome の Cookie `accepted_rating=r18g`。
- 添付（`media.ci-en.jp/private/attachment/…`）は curl で 403。利用者の Chrome の記事ページから `fetch(添付のURL)` で読める。

## fanbox
- 利用者の Chrome の fanbox.cc のタブから `credentials:'include'` で：
  - `api.fanbox.cc/post.listTagged?tag=<タグ>&page=<n>`（タグの完全一致、1 ページ 50 件）
  - `creator.search?q=<語>&page=<n>`（成人向けのサークルも出る）
  - `post.paginateCreator?creatorId=<id>` → `body.pageUrls` → 各 URL の `body.posts`
  - `post.info?postId=<id>` の `body.text` か `body.blocks[].text`（無料＝feeRequired 0 だけ開く）
- api.fanbox.cc は workers の curl だと自動判定で拒否されることがある。利用者の Chrome からは通る。

## fantia
- 投稿の検索：`/posts?keyword=<語>&keyword_type=all&category[]=game&brand_type=0`（keyword_type=all で本文も対象、既定は題だけ。brand_type 0＝男性向け、3＝全年齢）。1 ページ 20 本。
- 本文：利用者の Chrome（ログイン済み）から `fetch('/api/v1/posts/<id>', {headers:{'X-CSRF-Token': <meta csrf-token>, 'X-Requested-With':'XMLHttpRequest'}})`。`post.comment`・`post_contents[].comment`・`visible_status`・`plan.price`。
- 作り手の投稿一覧：`/fanclubs/<id>/posts?page=N`。Fantia は AI 主体の作品を禁じている（AI の作品は Ci-en に置く作り手が多い）。

## dlsite
- 年齢確認の Cookie `adultchecked=1`、`curl -L`。URL の空白は `+`（%20 だと 403）。
- 同人ゲームの検索：`/maniax/fsr/=/language/jp/keyword/<語+語>/work_category%5B0%5D/doujin/work_type_category%5B0%5D/game/order/trend/per_page/100/`。AI の区分は `options/AIP/`・`AIG/`（JSON の page_info.count）。/aix/ は 301。
- 説明文：`/maniax/api/=/product.json?workno=<RJ>`。作品ページの「AI一部利用について」に使った道具の名。
- 更新情報：`/api/product/maniax/fetchRevision?product_id=<RJ>&page=1&locale=ja_JP`（HTML に無い。説明文に無い追加の内容が出る）。
- レビュー API・サークルの全作品。
- 体験版：作品ページの HTML の `//trial.dlsite.com/doujin/RJ0<千に切り上げ>/<RJ>_trial.zip`（配布物の扱いは etiquette.md）。

## booth
- 成人向けだけの検索：`booth.pm/ja/search/<語>?adult=only`（Cookie `adult=t`）。カードの `data-product-id`・`data-product-name`。
- 「AI生成」タグ×カテゴリ：`/ja/browse/ゲーム?adult=only&tags[]=AI生成`。
- 説明は HTML（`/ja/items/<id>`）を見る。`/items/<id>.json` の description には長い商品紹介が入らない。

## fanza
- 同人の一部 AI の一覧：`/dc/doujin/-/list/=/article=ai/id=3/media=game/section=mens/`。作品コメントに使った道具の名が DLsite より多い。アップデート情報も見る。

## patreon
- 公開投稿の API（`content_json_string`）。SubscribeStar の公開投稿。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 fanbox：#断面図 は R-18 の表示をオンにしても 0 件＝そのタグの投稿が無い
- 2026-12-07 メロンブックス（AUTH_ADULT=1）・とらのあな（adflg=0）：成人向けのゲームが出なかった
- 2026-12-09 dlsite：ブラウザ版は年齢確認の Cookie の curl を拒否。fetchRevision・product.json は通る
- 2026-12-10 ci-en：curl は既定の UA・1 分 6 本で通った
- 2026-12-11 fantia：本文はログインが要る（当時の利用者の Chrome は未ログイン）
- 2026-12-12 fantia：利用者の Chrome（ログイン済み）から /api/v1/posts で本文が取れた
- 2026-12-07 小紅書・F95zone：ログインが要る（検索結果を出さない）
