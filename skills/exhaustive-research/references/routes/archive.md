# アーカイブ・過去ログ

## wayback
- CDX：`http://web.archive.org/cdx/search/cdx?url=<URL>&output=json`（`*` で前方一致）。保存日を並べ、大きさが急に変わる日が削除の境目。
- 生の HTML：`/web/<ts>id_/<URL>`。gzip のまま返ることがある（`gzip -t` で見て展開）。
- WebFetch は web.archive.org を拒否するが、curl は通る。

## archive-ph
- archive.ph は CAPTCHA で止まることが多い（すり抜けない）。

## reddit-archives
- pullpush：`api.pullpush.io/reddit/search/comment/?q=<語>`（`submission` も）。数字の ID で引くと推薦の書き込みがまとまって出る。created_utc は文字列のことがある。
- arctic-shift：`api/comments/tree?link_id=<記事>&parent_id=<コメント>` で返信の木。混むと 422。
- pullpush の parent_id の指定は効かず、無関係なものが返った。

## chan-archives
- 4chan 公式の読み取り API：`a.4cdn.org/<板>/threads.json`・`thread/<n>.json`。
- 過去ログ：desuarchive.org の FoolFuuka API（boards= で板を絞る）、arch.b4k.dev（/vg/ /v/）、warosu（/vt/ /ic/ /jp/ /vr/）、capybarachan（/mg/）。8kun は threads.json。

## jp-boards
- 5ch の dat・find.5ch.net。ふたばの保管庫 tsumanne.net。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-09 chan-archives：desuarchive・b4k が効いた。archiveofsins・archived.moe・thebarchive・palanq・4plebs は確認画面の 403。2chen・Endchan（502）・したらばは塞がっていた
- 2026-12-09 archive-ph：CAPTCHA で止まった
- 2026-12-11 reddit-archives：pullpush の索引が 2026-10-08 で止まっていた。arctic-shift は混むと 422
- 2026-12-10 wayback：削除済みの素材のページの保存日と生の HTML が取れた
