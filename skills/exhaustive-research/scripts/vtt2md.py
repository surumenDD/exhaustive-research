"""yt-dlp の字幕（.vtt）を [分:秒] つきの md にする。重複する行は落とす。
  python -X utf8 vtt2md.py <src.vtt> <題> <URL> <out.md>
取得: yt-dlp --skip-download --write-auto-subs --sub-langs "ja,en-orig" --sub-format vtt <URL>
"""
import datetime
import re
import sys

if len(sys.argv) < 5:
    print(__doc__)
    sys.exit(2)
src, title, url, out = sys.argv[1:5]
lines = open(src, encoding="utf-8").read().splitlines()
res, t, last = [], None, ""
for l in lines:
    m = re.match(r"(\d+):(\d+):(\d+)\.\d+ -->", l)
    if m:
        h, mi, s = map(int, m.groups())
        t = f"[{h * 60 + mi:02d}:{s:02d}]"
        continue
    if not l.strip() or l.startswith(("WEBVTT", "Kind:", "Language:")) or t is None:
        continue
    txt = re.sub(r"<[^>]+>", "", l).strip()
    if txt and txt != last:
        res.append(f"{t} {txt}")
        last = txt
today = datetime.date.today().isoformat()
open(out, "w", encoding="utf-8").write(
    f"# {title}\n\nURL: {url}\n（字幕を yt-dlp で取得、{today}。自動字幕の誤変換はそのまま残す）\n\n" + "\n".join(res) + "\n")
print(out, len(res))
