# 壁ごとの次の手

壁に当たったら、台帳に `--status wall` と書き、下の表の次の手を上から順に全部試す。全部試して通らなかったときだけ `--status blocked --note "<試した手>"` にする。
「タブを操作できなくなった」「403 だった」は理由にならない。復活させるか、別の手で取る。

## 越えない線（これだけ）
- CAPTCHA・確認画面（Cloudflare・Anubis）をすり抜ける細工。ブラウザで普通に開いて、待つだけで通るものは使ってよい。
- アカウントを作ること。ログインが要るものは、利用者の Chrome がログイン済みなら使い、そうでなければ URL と理由を並べて利用者に渡す。
- 有料の支援・購入・書き込み・いいね。
- 暗号化の鍵を取り出す細工。
- Claude の自動の許可の判定の裏をかく細工。止められたら、URL と経路を記録し、親が利用者の Chrome で取る。

利用者が決めていないほかの除外は作らない。

## 表

| 壁 | 次の手（上から順に） |
|---|---|
| 403（curl・fetch.py） | ego-browser で開く → 利用者の Chrome の同一オリジンの fetch → 公開 API（JSON の口）を探す → 別のミラー・redlib などの代わりの表示 → Wayback の CDX と `/web/<ts>id_/` → archive.ph → 検索エンジンの抜粋 → 著者の他の発信 |
| JS 描画・本文が短い | ページが後から読む API を探す（HTML の中の JSON、Nuxt・Next の data、通信） → ego-browser で描画してから本文を保存 → sitemap・RSS |
| fetch.py は OK だが枠だけ | 本文の語を grep して確かめる → ego-browser で本文 |
| Anubis・Cloudflare の確認画面 | ego-browser か利用者の Chrome で普通に開いて待つ → 別のミラー → アーカイブ |
| CAPTCHA | すり抜けない。アーカイブ → 別のミラー → 同じ情報の別の置き場（作り手の他の発信・引用した人） → URL を利用者に渡す |
| 429・回数制限 | 止めて間隔を広げる → 語を分ける → 接続を使い回す（requests.Session、curl は URL を並べて 1 回） → 時間をおいて取り直す。台帳には wall のまま残し、後で戻る |
| ログインが要る | 利用者の Chrome がログイン済みか確かめて使う → 無料のフォローで読めるなら読む（Ci-en） → 公開 API・公開投稿 → URL と理由を利用者に渡す（user） |
| 削除済み・凍結 | Wayback の CDX → fxtwitter（X） → pullpush・arctic-shift（Reddit） → archive.ph → 引用した人・転載 → 著者の他の発信 |
| 検索が語を受けない（ハッシュの検索・演算子が効かない） | 1 語で引く → URL の型を変える → サイトの API → 外の検索エンジンの site: |
| 年齢確認 | Cookie（routes/doujin.md・games.md）・アカウントの表示設定（利用者の許可済み） |
| 自動の許可の判定で止められた | 裏をかかない。親が利用者の Chrome で取る → 利用者に示す |
| Claude in Chrome のタブが外れた・結果が消えた | タブを開き直す。結果は window だけでなく localStorage・IndexedDB にも書く。同じグループの別タブを閉じない |
| WebSearch の回数が尽きた | Orca の新しいセッション（workers）で続ける → URL の型の検索（サイトの API・タグのページ） |
| Grok の回数が尽きた | ミラー・Yahoo・fxtwitter で代える → 利用者にログイン・回数の追加を頼む |
| プロキシが絞られた（回線の制限） | 止めて待つ（environment.md） |
