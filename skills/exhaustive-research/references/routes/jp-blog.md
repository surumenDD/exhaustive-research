# 日本語のブログ（Zenn・Qiita・note）

`python -X utf8 -I scripts/jpblog.py "語1" "語2" > out.json`（公開 API、認証なし、2 秒間隔）。日付で絞り、題で拾ってから fetch.py で本文。

## zenn
- `zenn.dev/api/search?q=<語>&order=alltime&source=articles`。AND が効く。

## qiita
- `qiita.com/api/v2/items?query=<語>`。ほぼ OR（関連の薄いものが混ざる）。

## note
- 検索：`note.com/api/v3/searches?context=note&q=<語>`。件数が多い。
- 作り手の全記事：`/api/v2/creators/<user>/contents?kind=note&page=N`、本文：`/api/v3/notes/<key>`（3 秒間隔）。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 zenn・qiita・note：効いた
- 2026-12-12 note：Fantia の本文のリンクから作り手の日記を全件読めた（90 本）
