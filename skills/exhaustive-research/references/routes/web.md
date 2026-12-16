# Web 全般

## websearch
- 各言語（英・日・中・韓）・俗称・言い換え・略語で引く。1 つの語で止めない。
- WebSearch はセッションに回数の上限がある（前回は約 200 回で尽きた）。尽きたら Orca の新しいセッション（workers）で続ける。

## fetch
- `python -X utf8 <imozuru>/scripts/fetch.py <sources> <name> <url>`。OK だけが原文の表に入る。FAIL は理由を log へ。
- **OK でも本文の無い枠だけのことがある**（約 2.5KB の枠だけが OK になった例）。取り込んだら本文の語を grep して確かめる。

## browser
- FAIL が 403・JS 描画・短すぎ（壁）のとき：ego-browser で開いて本文を保存し、`<imozuru>/scripts/ingest.py <sources> --file <md> --name <name> --url <url>`（本当に短い資料は `--short-ok`）。
- 検索語をハッシュ（`#keyword=`）で受けるサイトは、語が効かず既定の一覧が返る。結果に検索語が出ているか確かめてから取り込む。

## user-chrome
- 利用者の Chrome（Claude in Chrome、ログイン済み）。同一オリジンの fetch でサイトの API を呼べる。細かい型は environment.md と walls.md。

## site-search
- サイト内の検索の URL の型を見つける（検索フォームを一度送り、URL を見る）。複数語が語句の一致になるサイト（Ci-en）では 1 語で引く。

## site-api
- ページが後から読む API を探す（ブラウザの開発ツールの通信、HTML の中の JSON、Nuxt・Next の data）。
- WordPress の REST `/wp-json/wp/v2/posts?search=<語>`、Discourse の `.json`、sitemap.xml、RSS。
- サイトの API を CSRF トークン付きで直接呼ぶのは利用者が許可済み（間隔は etiquette.md）。

## author-channels
- 作り手が見つかったら、他の発信（ブログ・GitHub・別の SNS・ストア・プロフィールの自己紹介）を全部たどる。

## backlinks
- 引用元・リンク元・被引用（OpenAlex）・同じ URL を貼った投稿（Reddit の pullpush を ID で引く）。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 websearch：セッション全体で約 200 回の上限に 5 周目で到達。Orca の新しいセッションで回避できた
- 2026-12-07 fetch：DCinside で枠だけが OK になった
- 2026-12-07 browser：GDC Vault の検索はハッシュで語を受け、語が効かなかった
- 2026-12-10 site-api：lewdgames.to の WordPress の REST で作り手の説明文が引けた
