"""queries.jsonl の U+2028 などの区切り文字をエスケープに置き換える（digest.py の「Unterminated string」を直す）。
  python -X utf8 fixq.py <queries.jsonl>
"""
import json, sys
p = sys.argv[1]
t = open(p, encoding="utf-8", newline="").read()
seps = ["\u2028", "\u2029", "\x85", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e"]
print({hex(ord(s)): t.count(s) for s in seps if t.count(s)})
for s in seps:
    t = t.replace(s, chr(92) + "u%04x" % ord(s))
n = 0
for l in t.splitlines():
    json.loads(l); n += 1
open(p, "w", encoding="utf-8", newline="").write(t)
print("ok", n)
