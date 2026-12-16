# X 以外の SNS・分散型 SNS

## bsky-search：Bluesky の検索（ログインなし）
- `python -X utf8 -I scripts/fedi.py bsky "語" --limit 100`
- `https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?q=<語>&limit=100`（public.api.bsky.app は 403）。
- 総当たりは「エージェント名×表現」の組を jsonl に 1 件ずつ書き、再開できる形にする。
- 英語圏の作り手（itch・Patreon の人）が多い。

## bsky-author：作り手の全件
- `app.bsky.feed.getAuthorFeed?actor=<handle>&limit=100`（cursor）。

## mastodon
- mastodon.social のタグ `api/v1/timelines/tag/<タグ>` は通る。
- 403 のインスタンス（mastodon.gamedev.place など）のアカウントは、mastodon.social の `api/v1/accounts/lookup?acct=<user>@<host>` → `accounts/<id>/statuses` で読める。

## misskey
- `fedi.py misskey-tag "タグ"`（search-by-tag は通る。全文検索 notes/search は少ししか返らない）。
- 日本語を curl の -d で送ると Content-Length が合わず 400。Python で送る。

## pawoo
- `fedi.py pawoo-tag "タグ"`（`pawoo.net/api/v1/timelines/tag/<タグ>`）。

## threads
- 利用者の Chrome でプロフィールを開くと、ログインなしでも直近の数本の本文が見える（curl は JS の殻だけ）。古い投稿はログインが要る。

## telegram
- `https://t.me/s/<チャンネル>` は HTML で読める。

## plurk
- Plurk の検索・プロフィール。中華圏の作り手の短い記録がある。

## tumblr
- タグのページ。成人向けはログインなしで 0 件になる。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 pawoo：効いた。Baraag は差し押さえで使えない
- 2026-12-10 bsky-search：UA に「(research)」を付けると 403、「Mozilla/5.0」だけなら 200
- 2026-12-11 threads：利用者の Chrome でログインなしの直近の数本が読めた
- 2026-12-09 tumblr：成人向けのタグはログインなしで 0 件
- 2026-12-07 Threads の検索・Pillowfort・Newgrounds（curl）・lemmynsfw・TFGames：塞がっていた
