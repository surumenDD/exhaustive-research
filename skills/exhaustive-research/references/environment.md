# この PC の環境

## 調査の通信はプロキシを通す（利用者の決まり、2026-12-09）
- 説明：`C:\Users\ryo52\net-watch\research-traffic\README.md`。調査の前に `start.ps1`、後に `stop.ps1`。
- 環境変数は大文字と小文字の両方：`HTTPS_PROXY`・`HTTP_PROXY`・`https_proxy`・`http_proxy`＝`http://127.0.0.1:8899`（curl は小文字の http_proxy しか見ない）。Node は `NODE_USE_ENV_PROXY=1`。
- 設定を変えたとき・制限を受けたときは `04_変更の台帳.md` に 1 行。
- 理由：住居のルーターが IP ごとに帯域を絞る。多数のサイトから取り続けると制限が続く。

## ブラウザ
- 使う前に gui-ops スキルを読む。
- 調査の Web は ego-browser：.mjs に書いて `ego-browser nodejs -e 'await import("file:///<path>.mjs")'`（Bash では `dangerouslyDisableSandbox: true`）。`taskSpace("名前")` → `task.newPage()` → `{title, text, links}` を JSON で保存 → `task.finish({keep: []})`。保存した JSON は md にして ingest。
- 利用者の Chrome（Claude in Chrome、ログイン済み）：Ci-en・FANBOX・Fantia・Newgrounds・Threads など。1 ページずつ間隔をあける。

## Claude in Chrome の型
- javascript_tool は約 45 秒で切れ、出力は約 1,500 字で切れる。長い処理は待たずに起動し、結果は window と localStorage（または IndexedDB）に置く。
- 本文を読むときは `document.body` を `<main><pre>本文</pre></main>` に置き換えて get_page_text（1,500 字の切れを避け、取り直しの通信も増やさない）。
- 戻り値に URL のクエリが入ると「BLOCKED: Cookie/query string data」で返らない。戻り値は数だけにし、本文は `<pre>` に書く（クエリは落として host+path だけ）。
- 裏のループの待ちは Web Worker の setTimeout（裏のタブの間引きを避ける）。ページ遷移で止まる。止まったかは localStorage の状態の数字が増えるかで確かめる（二重に走らせない。再開の前に停止の印を立てる）。
- 同じグループの別タブを閉じると、グループごと外れて残りのタブを操作できなくなる。タブを閉じるのは全部読み終えてから。
- 127.0.0.1 への POST で手元に送る方法は Failed to fetch（使えない）。
- reddit.com は開けない（拡張の安全上の制限）。ego-browser を使う。

## 道具の置き場
- このスキルの scripts/（yrt・xmirror・jpblog・fedi・fq・vtt2md・asar_read・zipls・webscan・route_ledger・known_ratio・user_statements・newq・fixq）。
- imozuru：`~/.claude/plugins/cache/imozuru/imozuru/<版>/skills/imozuru/scripts/`（fetch.py・ingest.py・digest.py・scholar.py）。imozuru-x：x_search.py・x_verify.py。版は `~/.claude/plugins/installed_plugins.json` で確かめる。
- いつも `python -X utf8`、他人の資料を読むときは `-I`。
- PDF は `pdftotext -layout`（/mingw64/bin）。7-Zip は `C:/Program Files/7-Zip/7z.exe`。

## 回線の制限
- 制限の形は rate-proxy の M 行の rxMax・rxAvg がともに約 16 で頭打ち。解けるまで約 30 分。
- autotune.py（research-traffic）が上限を調整する。試験の結果は 1 か所だけなら信じず、別の 2 か所で確かめる。
