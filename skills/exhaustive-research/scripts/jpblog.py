"""Zenn・Qiita・note を公開 API で検索する（認証なし）。
  python -X utf8 -I jpblog.py "語1" "語2" ... > out.json
出力: [{"query": "<媒体>: 語", "method": "zenn-api|qiita-api|note-api", "hits": [{"title": "日付 題", "url": ...}]}]
"""
import sys, json, time, urllib.request, urllib.parse

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-client"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


out = []
for q in sys.argv[1:]:
    qq = urllib.parse.quote(q)
    for name, url, parse in [
        ("zenn-api", f"https://zenn.dev/api/search?q={qq}&order=alltime&source=articles&page=1",
         lambda d: [(a.get("published_at", "")[:10] + " " + a.get("title", ""), "https://zenn.dev" + a.get("path", "")) for a in d.get("articles", [])]),
        ("qiita-api", f"https://qiita.com/api/v2/items?page=1&per_page=20&query={qq}",
         lambda d: [(a.get("created_at", "")[:10] + " " + a.get("title", ""), a.get("url")) for a in d]),
        ("note-api", f"https://note.com/api/v3/searches?context=note&q={qq}&size=20&start=0",
         lambda d: [(n.get("publish_at", "")[:10] + " " + n.get("name", ""), f"https://note.com/{(n.get('user') or {}).get('urlname','')}/n/{n.get('key')}") for n in (((d.get("data") or {}).get("notes") or {}).get("contents") or [])]),
    ]:
        err, hits = None, []
        try:
            hits = [{"title": t, "url": u} for t, u in parse(get(url))]
        except Exception as e:
            err = str(e)[:80]
        out.append({"query": f"{name.split('-')[0]}: {q}", "method": name, "error": err, "hits": hits})
        print(name, q, len(hits), err or "", file=sys.stderr, flush=True)
        time.sleep(2)
json.dump(out, sys.stdout, ensure_ascii=False, indent=0)
