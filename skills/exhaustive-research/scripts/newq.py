"""続きの報告の queries のうち、既に queries.jsonl にある (by, query, method) を除いた JSON を出す。
  python -X utf8 newq.py <queries.jsonl> <by> <worker.json> > new.json
"""
import json, sys
seen = set()
for l in open(sys.argv[1], encoding="utf-8"):
    try: d = json.loads(l)
    except Exception: continue
    if d.get("by") == sys.argv[2]: seen.add((d.get("query"), d.get("method")))
arr = json.load(open(sys.argv[3], encoding="utf-8"))
print(json.dumps([q for q in arr if (q.get("query"), q.get("method")) not in seen], ensure_ascii=False))
