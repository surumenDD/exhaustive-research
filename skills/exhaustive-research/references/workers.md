# 検索役（Orca の workers・サブエージェント）に頼むとき

## 起動と続き
- Orca の workers：依頼文を `specs<周>/<担当>.md` に書き、`orca orchestration worker-start --environment local --spec-file <file> --worktree current --agent claude --json`。複数は 1 つのシェルで `&` して `wait`。起動したらターンを終え、Orca が起こすのを待つ（ポーリングしない）。
- 続き：`orca orchestration send --to dispatch:<済んだ id> --subject "<担当> 続き" --body-file <file> --json`（`--item` は付けない）。API の接続切れで止まった worker は「続けて」と送れば再開する。
- 取得中の worker は止めずに、次の担当に「二重に起動しない・読むだけ」と書いて渡す（worker-stop で裏の処理も止まることがある）。
- 止めるときは `orca terminal close --terminal <term>` で端末を閉じ、python の残りが無いか確かめる（自分の祖先の PID を先に確かめ、親を止めない）。

## 依頼文に必ず書くこと
- 目的の一文、担当の範囲、既知の一覧（重ねて探させない）、割り当てた経路（台帳の残り＋新しい経路 1 つ以上）。
- 報告は `inbox<周>/<担当>.md` と `.json`（queries 形式：query・method・hits を全件）。取ったページの原文は `inbox<周>/<担当>/pages/` に保存させ、親が ingest.py で検査して取り込む。研究フォルダ（sources）は書かせない。
- 経路ごとの結果（hit・zero・wall・blocked・user と URL・試した手）を報告に書かせる。親が台帳に写す。
- 報告の最後の行は `挙がった人と資料 N 件のうち既知 M 件`（数字は半角）。
- Python の open() には必ず `encoding="utf-8"` を付ける。作業ファイルは `inbox<周>/<担当>/work/`。
- `pkill`・`kill`・`rm`・`nohup`・`&`・`sleep` を使わない（確認の画面で人の返事待ちになり止まる）。
- 調査の HTTP・HTTPS はプロキシを通す（environment.md）。プロキシが絞られたら止めて待つ。
- 同じサイトへの要求は接続を使い回す。間隔は etiquette.md。
- gh の結果で `.private` が true のものは載せない。
- **切り上げの逃げ道を書かない**（「苦しくなったら途中までで報告」など）。最後までやらせる。
- **利用者が決めていない除外を書かない**（「載せない・保存しない」）。報告には取れた事実と、取れなかった URL と試した経路だけを書かせる。「できない」の感想は書かせない。
- worker 側の自動の許可の判定に止められたら、裏をかかず URL と経路を報告の「探していない」に書かせる。親が利用者の Chrome で取る。
- 利用者の Chrome（Claude in Chrome）は workers に使わせない。親だけが使う。

## 戻った報告の扱い
- 「無い」「推定」は親が原文で確かめてから書く。
- 文脈が尽きて裏の処理を残したまま報告することがある。log を見て空回り（例外で全件失敗など）を見つける。
- json の行に `"round": "続き"` のような文字があると digest.py add が拒む。round を外して `--round <周>` で足す。U+2028 は `scripts/fixq.py` でエスケープ。続きの報告は `scripts/newq.py` で新しい分だけ足す。

## 後片付け
- 走査のために落としたビルドの写しは 1 本ずつ、読んだらすぐ消す。worker_done の前に work に残っていないか確かめさせ、親も確かめる。結果の記録（報告・pages・jsonl・json・ログ・道具の .py）は残す。
