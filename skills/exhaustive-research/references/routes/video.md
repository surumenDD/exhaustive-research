# 動画

## youtube
- 検索：ego-browser で `youtube.com/results?search_query=…` を開き、`ytd-video-renderer` の `a#video-title`・チャンネル名・メタ行を抜く。講演（GDC など）はこれで拾う。
- 説明文：`yt-dlp -J <URL>`。説明文で ID や語を grep する。
- チャンネル内検索 `/@<channel>/search` は 404 のことがある。

## youtube-subs
- `yt-dlp --skip-download --write-auto-subs --sub-langs "ja,en-orig" --sub-format vtt <URL>` → `scripts/vtt2md.py` で [分:秒] つきの md にして取り込む。続けると 429、時間をおいて取り直す。

## youtube-comments
- `yt-dlp --write-comments --extractor-args "youtube:max_comments=3000,all,all;comment_sort=new"`（説明文で当たった動画だけ）。

## bilibili
- 検索：`yt-dlp --flat-playlist -J "bilisearch50:<語>"`。記事 API、recArchivesByKeywords。
- 本文をブラウザで保存すると自動翻訳で日本語になることがある（原文でない旨を書く）。

## nicovideo
- スナップショット検索 API。

## 動きを数字で測る
- ffmpeg でコマを抜き、周期・振幅・減衰比（ζ）を測る。測ったら動画とコマを消す。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-07 youtube：GDC Vault の検索は語が効かず、YouTube の検索で講演を拾えた
- 2026-12-07 bilibili：「乳摇」系の語は 412
- 2026-12-07 nicovideo：成人向け×エージェントは 0 件、全年齢の制作記録は出た
