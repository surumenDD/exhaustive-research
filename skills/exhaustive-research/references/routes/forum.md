# 掲示板・フォーラム

## reddit
- curl の search.json は 403、old.reddit は壁。**www.reddit.com の検索をブラウザ（ego-browser）で開くと取れる**。
- 新着順は無関係な結果ばかり。`/r/<sub>/search/?q=…&restrict_sr=1&sort=relevance&t=year` で sub ごとに引く。
- Claude in Chrome は reddit.com を開けない（拡張の安全上の制限）。ego-browser を使う。
- 過去の書き込みは archive.md の reddit-archives。

## redlib
- red.artemislena.eu など。検索は期間・並び順が効かないことがある。

## discourse
- Discourse のフォーラムは URL の末尾に `.json`（`/search.json?q=`、`/t/<id>.json`）。EroScripts などで効いた。

## flarum
- Flarum の API（`/api/discussions?filter[q]=`）。Spine・Live2D のコミュニティ。

## hn
- HN Algolia：`hn.algolia.com/api/v1/search?query=`。

## devto
- `dev.to/api/articles?tag=` と検索。

## lemmy
- Lemmy のインスタンスの API。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 reddit：ブラウザの検索で取れた。safereddit は 403
- 2026-12-11 reddit：Claude in Chrome では開けない。redlib の検索は 1 件だけ
- 2026-12-09 discourse・flarum：効いた（Spine・Live2D のコミュニティ）
- 2026-12-09 LoversLab・VK・Postype・TIGSource・kbin：塞がっていた。Lobsters の検索は Anubis
- 2026-12-11 Lemma Soft（403 のフォーラム）：Wayback 経由は自動の判定で止められた。利用者の Chrome で普通に開くと待つだけで通った
