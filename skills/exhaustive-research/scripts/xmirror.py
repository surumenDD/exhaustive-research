#!/usr/bin/env python3
"""X mirror helper (read-only).

search: nitter.mie.foundation の検索を引き、投稿を JSON で返す（演算子は効かないので素の語で）
post:   api.fxtwitter.com で投稿1件（本文・引用・メディア・リンク）を返す

Usage:
  python xmirror.py search "語1" ["語2" ...] [--limit 25] [--pages 1]
  python xmirror.py post <status_url_or_id> [...]
出力は imozuru digest.py add に渡せる形:
  [{"query":..., "method":"nitter-mirror", "hits":[{"title":..., "url":..., "date":..., "text":...}]}]
"""
import sys, re, json, time, html, urllib.request, urllib.parse, os

MIRRORS = ["https://nitter.mie.foundation"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
STAMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".last_call")
MIN_GAP = 10.0


def throttle():
    try:
        last = float(open(STAMP).read().strip())
    except Exception:
        last = 0.0
    wait = MIN_GAP - (time.time() - last)
    if wait > 0:
        time.sleep(wait)
    open(STAMP, "w").write(str(time.time()))


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "ignore")


def clean(s):
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", lambda m: m.group(2) if not m.group(1).startswith("http") else f"{m.group(2)} <{m.group(1)}>", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


def parse_timeline(page):
    out = []
    for block in re.split(r'<div class="timeline-item', page)[1:]:
        m = re.search(r'class="tweet-link" href="([^"#]+)', block)
        if not m:
            continue
        path = m.group(1)
        d = re.search(r'class="tweet-date"><a [^>]*title="([^"]+)"', block)
        c = re.search(r'class="tweet-content[^"]*"[^>]*>(.*?)</div>', block, re.S)
        rt = 'retweet-header' in block
        quote = re.search(r'class="quote-link" href="([^"#]+)', block)
        stats = re.findall(r'class="icon-(comment|retweet|quote|heart|views)"[^<]*</span>\s*([\d,]*)', block)
        att = len(re.findall(r'class="attachment', block))
        out.append({
            "url": "https://x.com" + path.split("?")[0],
            "date": d.group(1) if d else None,
            "text": clean(c.group(1)) if c else "",
            "is_retweet": rt,
            "quote_of": ("https://x.com" + quote.group(1)) if quote else None,
            "stats": {k: v for k, v in stats},
            "attachments": att,
        })
    cur = re.search(r'<div class="show-more"><a href="\?([^"]*cursor=[^"]+)"', page)
    return out, (html.unescape(cur.group(1)) if cur else None)


def search(q, limit=25, pages=1):
    hits, err, cursor = [], None, None
    for p in range(pages):
        params = {"f": "tweets", "q": q}
        base = MIRRORS[0] + "/search?" + urllib.parse.urlencode(params)
        url = base if not cursor else MIRRORS[0] + "/search?" + cursor
        throttle()
        try:
            st, page = get(url)
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            break
        if "No items found" in page:
            break
        got, cursor = parse_timeline(page)
        hits += got
        if not cursor or len(hits) >= limit:
            break
    return {"query": q, "method": "nitter-mirror(mie.foundation)", "error": err,
            "hits": [{"title": (h["text"][:80] or h["url"]), **h} for h in hits[:limit]]}


def post(ref):
    m = re.search(r"(?:x|twitter)\.com/([^/]+)/status/(\d+)", ref)
    sid = m.group(2) if m else re.sub(r"\D", "", ref)
    user = m.group(1) if m else "i"
    url = f"https://api.fxtwitter.com/{user}/status/{sid}"
    try:
        st, body = get(url)
        d = json.loads(body).get("tweet", {})
    except Exception as e:
        return {"ref": ref, "error": f"{type(e).__name__}: {e}"}
    def slim(t):
        if not t:
            return None
        media = (t.get("media") or {}).get("all") or []
        return {
            "url": t.get("url"), "author": (t.get("author") or {}).get("screen_name"),
            "name": (t.get("author") or {}).get("name"), "created_at": t.get("created_at"),
            "text": t.get("text"), "lang": t.get("lang"),
            "likes": t.get("likes"), "retweets": t.get("retweets"), "replies": t.get("replies"),
            "quotes": t.get("quotes"), "views": t.get("views"),
            "media": [{"type": x.get("type"), "url": x.get("url")} for x in media],
            "links": re.findall(r"https?://[^\s]+", t.get("text") or ""),
            "replying_to": t.get("replying_to"), "replying_to_status": t.get("replying_to_status"),
            "article": (t.get("article") or {}).get("title") if t.get("article") else None,
        }
    out = slim(d)
    out["quote"] = slim(d.get("quote"))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    if a[0] == "search":
        limit, pages, qs, i = 25, 1, [], 1
        while i < len(a):
            if a[i] == "--limit": limit = int(a[i + 1]); i += 2
            elif a[i] == "--pages": pages = int(a[i + 1]); i += 2
            else: qs.append(a[i]); i += 1
        print(json.dumps([search(q, limit, pages) for q in qs], ensure_ascii=False, indent=1))
    elif a[0] == "post":
        print(json.dumps([post(r) for r in a[1:]], ensure_ascii=False, indent=1))
    else:
        print(__doc__); sys.exit(2)
