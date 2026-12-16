"""利用者の発言を Claude Code の会話の記録（jsonl）から原文のまま抜き出し、原文図鑑（md）を作り直す。
  python -X utf8 user_statements.py --projects-dir <~/.claude/projects/<フォルダ>> --marker "<最初の依頼の一部>" --out <docs/USER_STATEMENTS.md> [--title <題>]
--marker を含む会話だけを対象にする（同じフォルダの別の仕事を混ぜない）。Orca の workers の会話は除く。
拾うもの：発言・入力中に送った文・質問への回答。継続書を書くたびに回し、周の始めと報告の前に全文を読む。
"""
import glob
import json
import os
import sys

args = sys.argv[1:]


def opt(name, default=None):
    if name in args:
        i = args.index(name)
        return args[i + 1]
    return default


P, MARK, OUT = opt("--projects-dir"), opt("--marker"), opt("--out")
TITLE = opt("--title", "利用者の発言の原文図鑑")
if not (P and MARK and OUT):
    print(__doc__)
    sys.exit(2)
SKIP = ("<system-reminder", "<command", "This session is being continued", "[Request interrupted", "Caveat:",
        "<local-command", "<task-notification", "Base directory for this skill", "Another Claude session sent a message")
rows = []
for f in sorted(glob.glob(os.path.join(os.path.expanduser(P), "*.jsonl")), key=os.path.getmtime):
    _all = open(f, encoding="utf-8", errors="replace").read()
    if MARK not in _all or "You are a worker started by Orca" in _all[:200000]:
        continue
    sid = os.path.basename(f)[:8]
    for i, l in enumerate(open(f, encoding="utf-8", errors="replace")):
        try:
            d = json.loads(l)
        except Exception:
            continue
        ts = d.get("timestamp", "")
        if d.get("type") == "queue-operation" and d.get("operation") == "enqueue":
            s = (d.get("content") or "").strip()
            if s and "orca orchestration check" not in s and not s.startswith(SKIP):
                rows.append((ts, sid, i + 1, "入力中に送った", s))
            continue
        if d.get("type") != "user":
            continue
        c = d.get("message", {}).get("content")
        items = [c] if isinstance(c, str) else (c or [])
        for x in items:
            if isinstance(x, str):
                t, kind = x, "発言"
            elif isinstance(x, dict) and x.get("type") == "text":
                t, kind = x["text"], "発言"
            elif isinstance(x, dict) and x.get("type") == "tool_result":
                cc = x.get("content")
                t = cc if isinstance(cc, str) else " ".join(y.get("text", "") for y in (cc or []) if isinstance(y, dict))
                if not (t.lstrip().startswith(("User has answered", "The user answered")) or "questions have been answered" in t[:120]):
                    continue
                if "json.loads" in t or "===== USER" in t:
                    continue
                kind = "質問への回答"
            else:
                continue
            s = t.strip()
            if not s or s.startswith(SKIP) or "orca orchestration check" in s:
                continue
            rows.append((ts, sid, i + 1, kind, s))
seen, uniq = set(), []
for r in rows:
    k = r[4][:200]
    if k in seen:
        continue
    seen.add(k)
    uniq.append(r)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as o:
    o.write(f"# {TITLE}\n\n")
    o.write("user_statements.py が会話の記録から自動で作る。言い換えない。継続書を書くたびに回し直す。周の始めと報告の前に全文を読み、漏れを洗い出す。\n\n")
    for ts, sid, n, kind, s in uniq:
        o.write(f"## {ts[:16].replace('T', ' ')}（{kind}、{sid}:{n}）\n\n")
        o.write("\n".join("> " + x for x in s.split("\n")) + "\n\n")
print(len(uniq), OUT)
