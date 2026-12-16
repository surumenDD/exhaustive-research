# ゲームのストア・ポータル・データベース

## itch
- タグ：`itch.io/games/ai-code/tag-adult?page=N`（AI 開示がコードの成人向け）、tag-jiggle・tag-physics など。
- 作品ページの「AI Disclosure」欄（Code・ツール名）。
- 無料のダウンロード版：作品ページの `csrf_token` → `POST https://<作り手>.itch.io/<作品>/file/<upload_id>?source=view_game&as_props=1&after_download_lightbox=true`（`--form-string csrf_token=…`、同じ Cookie の jar）で署名つきの URL。zip は zipls.py で目次と必要なファイルだけ。

## itch-build：ブラウザ版の中身
- 作品ページ → iframe → `html-classic.itch.zone/html/<id>/index.html` と参照ファイル（.js・.pck・.wasm・.data）を curl。`scripts/webscan.py` が一括で痕跡を数える。
- 説明文と中身の差を確かめる（no-ai の札でも pck に MCP のアドオンが残る例がある）。

## steam
- 年齢確認の Cookie：`birthtime=0; mature_content=1; wants_mature_content=1; lastagecheckage=1-0-1990`。
- 作品ページの「AI 生成コンテンツの開示」欄。検索：`store.steampowered.com/search/results/?tags=<ID>&infinite=1`。ニュース：`api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=`。

## newgrounds
- curl は 403（UA の偽装はしない）。利用者の Chrome（ログイン・メールの確認済み、評価の絞り込みの A をオン）で同一オリジンの fetch：`/search/conduct/games?terms=<語>&page=N`（30 秒間隔）。URL の suitabilities は効かず、アカウントの設定が効く。
- 本体は CDN で curl が通る：作品ページの `uploads.ungrounded.net/alternate/<n>/<…>.zip/` → `<それ>/index.html`。

## portals
- Gamcore：一覧 `/new?page=N`、本体は `*.fgn.cdn.serverable.com/common/flashes/nf/<slug>/…/index.html`。外部の置き場 playforceone.com は Cookie `age_verified_access=true`。
- lewdgames.to：WordPress の REST `wp-json/wp/v2/posts?search=<語>`。
- erogemy.com の sitemap、elog.tokyo の作品ページ（/web/ は robots.txt で除外）。
- godot-play-hub.pages.dev：トップの HTML に全作品の id・題・tags・説明が埋め込まれている。

## vndb
- VNDB の API（`api.vndb.org/kana/vn`・`/release`、minage=18）。エロゲー批評空間の SQL のフォーム。

## nexus
- Nexus Mods の GraphQL（`api.nexusmods.com/v2/graphql`、成人フラグ×語、ゲームごと）。

## jp-portals
- unityroom のブラウザ版、PLiCy、ニコニコのゲーム。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 itch：ai-code/tag-adult で 1,210 件
- 2026-12-07 steam：AI の開示欄が効いた
- 2026-12-10 newgrounds：未確認のアカウントでは成人向けは「Validate your account to view」。確認済みで取れた
- 2026-12-11 itch-build：全年齢の ai-code のブラウザ版 9,908 本を走査した
- 2026-12-10 godot-play-hub：本体の pck が暗号化（flags 3・エントロピー 8.0）。鍵を取り出す細工はしない
