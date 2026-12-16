"""Yahoo!リアルタイム検索で X の投稿を引く（curl 相当、AND 検索が効く、直近およそ1か月）。
  python -X utf8 -I yrt.py "語1 語2" ["語3"...] [--pages 5] > out.json
出力: [{"query":..., "method":"yahoo-realtime", "total":N, "hits":[{"title":"@user YYYY-MM-DD: 本文", "url":"https://x.com/u/status/id"}]}]
間隔は 3 秒以上。
"""
import sys, json, time, urllib.request, urllib.parse, datetime, re

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
args = sys.argv[1:]
pages = 5
if "--pages" in args:
    i = args.index("--pages"); pages = int(args[i + 1]); del args[i:i + 2]


def get(q, oldest=None):
    p = {"p": q, "results": "40"}
    if oldest:
        p["oldestTweetId"] = oldest
    url = "https://search.yahoo.co.jp/realtime/api/v1/pagination?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://search.yahoo.co.jp/realtime/search?p=" + urllib.parse.quote(q)})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


out = []
for q in args:
    hits, total, oldest, err = [], None, None, None
    for _ in range(pages):
        time.sleep(3)
        try:
            d = get(q, oldest)
        except Exception as e:
            err = str(e)[:80]; break
        tl = d.get("timeline", {})
        total = tl.get("head", {}).get("totalResultsAvailable", total)
        ents = tl.get("entry", [])
        if not ents:
            break
        for e in ents:
            day = datetime.datetime.fromtimestamp(e.get("createdAt", 0), datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
            text = re.sub(r"\tSTART\t|\tEND\t", "", e.get("displayText", "")).replace("\n", " ")
            hits.append({"title": f"@{e.get('screenName')} {day}: {text[:240]}", "url": f"https://x.com/{e.get('screenName')}/status/{e.get('id')}"})
        oldest = ents[-1]["id"]
        if len(ents) < 40:
            break
    seen = set(); uniq = []
    for h in hits:
        if h["url"] not in seen:
            seen.add(h["url"]); uniq.append(h)
    out.append({"query": q, "method": "yahoo-realtime", "total": total, "error": err, "hits": uniq})
    print(q, total, len(uniq), err or "", file=sys.stderr, flush=True)
json.dump(out, sys.stdout, ensure_ascii=False, indent=0)
