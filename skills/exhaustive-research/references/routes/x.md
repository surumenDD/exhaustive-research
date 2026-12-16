# X（旧 Twitter）

x.com 本体で大量に検索しない（BAN のおそれ）。複数の経路を重ねる。どの経路にも得手と不得手がある。

## yahoo-realtime：Yahoo!リアルタイム検索
- `python -X utf8 -I scripts/yrt.py "語1 語2" "語3" --pages 3 > out.json`
- api/v1/pagination を oldestTweetId でたどる。**AND 検索が効く**。日付つき。1 ページ 40 件。3 秒間隔。
- **直近約 1 か月だけ**。日本語の索引で、英・韓・中の語はほぼ 0 件。
- 語の立て方：「道具名＋表現」（例「Claude 揺れもの」「Codex Live2D」）。成人向けの語や俗称は、利用者の一覧に無くても自分で立てる。

## yahoo-id：返信を拾う
- 「ID:<名前> <語>」。fxtwitter の時系列に出ない返信が出る。

## yahoo-media：画像・動画つきだけ
- 検索の URL に mtype=image / mtype=video。

## nitter-curl：検索が通る nitter
- `python -X utf8 -I scripts/xmirror.py search "語" --limit 25`（10 秒間隔は道具が守る）
- **1 語で引く**。複数語・演算子（since・until・from・lang）は 0 件。日付で絞れず、直近 25 件。プロフィールは数回で 429。
- ミラーの生死は変わる。使う前に LibRedirect・Farside・nitter の wiki の一覧を curl で確かめ直す。

## nitter-browser：Anubis 系の nitter
- ego-browser で `/search?f=tweets&q=…`。Anubis はブラウザで普通に待てば通る。1 語だけ効く。
- 検索が 0 件でも、プロフィールの時系列は取れるインスタンスがある。

## fxtwitter-post：投稿 1 件
- `scripts/xmirror.py post <URL…>`。削除済みでも本文が取れることがある。
- 年齢制限つきの投稿は、oEmbed が返さなくても fxtwitter は本文・いいね数を返す。

## fxtwitter-timeline：作り手の時系列
- `api.fxtwitter.com/2/profile/<名前>/statuses`（cursor で遡る）。nitter が落ちていても使える。

## oembed-verify：照合
- `python -X utf8 <imozuru-x>/scripts/x_verify.py save --research-dir <dir> --url <URL> --json`
- VERIFIED だけを本文に載せる。`--url` は 1 件ずつ（並べると最後の 1 件だけになる）。
- **DELETED_OR_PRIVATE は削除とは限らない**。fxtwitter で日時が取れたら「oEmbed では照合できない（年齢制限の可能性）」と書く。
- Grok の結果は本文を言い換えて返すので、`--from-search-json` は TEXT_MISMATCH が多い。1 件ずつ照合し直す。

## grok：引用一覧・スレッド
- imozuru-x の `x_search.py`（`check-auth` で確かめる。ログインは利用者）。
- `search --axis seed --query '(A OR B) (C OR D)' --since --until --limit 25`、`--axis source --handle <h>`。
- 回数に上限がある安いプランのことが多い。ミラーで取れるものはミラーで取り、Grok は引用一覧・スレッドに回す。

## wayback-twitter：凍結・削除のアカウント
- Wayback の CDX で `twitter.com/<名前>/status/*`（x.com ではなく）。X API v2 の JSON（data・includes.media）が保存されていることがある。`/web/<ts>id_/<URL>` で取る。

## websearch-site
- WebSearch で `site:x.com` と各言語の語・俗称。

## follow-links：リンク先
- 出た投稿のリンク先（GitHub・note・ツールのサイト・ストア）は必ず取りに行く。GitHub は clone してコードまで読む。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 nitter-curl：nitter.mie.foundation だけ検索が通る。Anubis：catsarch・tiekoetter（Search disabled）・xitter.cc・xnologin・mizuki・kareem。Cloudflare：lightbrd・freedit・perennialte・nitter.space・nuku・sotwe・twstalker。xcancel は 451
- 2026-12-07 nitter-browser：catsarch は検索が 1 語で通る。mizuki は検索 0 件、プロフィールの時系列は取れる
- 2026-12-07 yahoo-realtime：効いた。最も使える経路。Muse（Meta の端末エージェント）の語で作り手の投稿が多く出た
- 2026-12-09 fxtwitter-timeline：効いた（mie が落ちていても使えた）
- 2026-12-12 wayback-twitter：効いた。凍結されたアカウントの投稿の JSON が取れた。メディアは配信元が 404 で Wayback にも無いことが多い
