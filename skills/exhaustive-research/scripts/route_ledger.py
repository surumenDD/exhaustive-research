"""経路の台帳と「無い」の関門。試した経路と結果を記録し、必須の経路が残っているうちは「無い」と書かせない。
（imozuru の ledger.py とは別物。こちらは経路を尽くしたかだけを見る）

  python -X utf8 route_ledger.py kinds                                     # 目録の種類と経路（core＝low でも必須）
  python -X utf8 route_ledger.py init    <dir> --level low|med|high --kinds x,code,web,...
  python -X utf8 route_ledger.py add     <dir> --round N --kind K --route R --status S [--url U] [--note T] [--by B]
  python -X utf8 route_ledger.py status  <dir>                             # 種類ごとの残り
  python -X utf8 route_ledger.py check   <dir> [--kind K] [--round N]      # 関門。届かなければ終了コード 1
  python -X utf8 route_ledger.py harvest <dir> [--apply] [--commit]        # 調査の終わり：状態の更新と新しい経路の候補
  python -X utf8 route_ledger.py promote --kind K --route R --level core|full --summary "要約"   # 利用者の承認のあとだけ

status の値：
  hit      取れた（1 件以上）
  zero     その経路は通ったが 0 件だった（語・条件を --note に書く）
  wall     壁で止まった（403・JS 描画・確認画面など）。まだ「試した」に数えない。walls.md の次の手を試す
  blocked  walls.md の次の手を全部試しても通らなかった。--note に試した手を書く（必須）
  user     利用者の操作が要る（ログイン・有料・ダウンロードの許可）。--note に URL と理由を書く（必須）

段：low は core の経路だけを必須にする。med・high は全部を必須にし、周ごとに目録に無い新しい経路を 1 つ以上求める。
目録（references/routes/required.tsv）に無い経路は「新しい経路」の印が付く。
記録は <dir>/route_ledger.jsonl、計画は <dir>/route_plan.json、候補は <dir>/route_candidates.md。

harvest：
  既存の経路の状態（効いた・0 件・塞がった・利用者の操作が要る）を日付つきで routes/<種類>.md の「## 状態の記録」へ書き足す（--apply）。
  --commit を付けると、スキルのリポジトリで pull --rebase・commit・push まで行う。事実の記録なので承認は要らない。
  目録に無い経路で取れたものは route_candidates.md に候補の表として書く。必須の表へ足すのは、利用者が承認してから promote で行う。
"""
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
SKILL = os.path.normpath(os.path.join(HERE, ".."))
ROUTES = os.path.join(SKILL, "references", "routes")
CATALOG = os.path.join(ROUTES, "required.tsv")
STATUSES = ("hit", "zero", "wall", "blocked", "user")
DONE = ("hit", "zero", "blocked", "user")
LABEL = {"hit": "効いた", "zero": "通ったが 0 件", "wall": "壁で止まった", "blocked": "塞がっている", "user": "利用者の操作が要る"}
sys.stdout.reconfigure(encoding="utf-8")


def load_catalog():
    cat = {}
    for line in open(CATALOG, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        a = line.rstrip("\n").split("\t")
        if len(a) >= 4:
            cat.setdefault(a[0], []).append((a[1], a[2], a[3]))
    return cat


def opts(args):
    o, rest, i = {}, [], 0
    while i < len(args):
        if args[i].startswith("--"):
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                o[args[i][2:]] = args[i + 1]
                i += 2
            else:
                o[args[i][2:]] = True
                i += 1
        else:
            rest.append(args[i])
            i += 1
    return o, rest


def read_ledger(d):
    p = os.path.join(d, "route_ledger.jsonl")
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def read_plan(d):
    p = os.path.join(d, "route_plan.json")
    if not os.path.exists(p):
        sys.exit("計画が無い。先に init を回す")
    return json.load(open(p, encoding="utf-8"))


def latest(entries):
    """経路ごとの状態。DONE の記録が一度でもあれば、そのあとの wall では戻さない。"""
    st = {}
    for e in entries:
        k = (e["kind"], e["route"])
        if st.get(k) in DONE and e["status"] == "wall":
            continue
        st[k] = e["status"]
    return st


def cmd_kinds(o, rest):
    for k, routes in load_catalog().items():
        print(f"## {k}")
        for r, lv, s in routes:
            print(f"- {r}{'（core）' if lv == 'core' else ''}：{s}")


def cmd_init(o, rest):
    d = rest[0]
    level = o.get("level", "low")
    if level not in ("low", "med", "high"):
        sys.exit("--level は low・med・high のどれか")
    cat = load_catalog()
    kinds = [k.strip() for k in str(o.get("kinds", "")).split(",") if k.strip()]
    bad = [k for k in kinds if k not in cat]
    if not kinds or bad:
        sys.exit(f"--kinds が空か、目録に無い種類がある：{bad}。kinds で一覧を見る")
    os.makedirs(d, exist_ok=True)
    plan = {"created": datetime.datetime.now().isoformat(timespec="seconds"), "level": level,
            "kinds": {k: [r for r, lv, _ in cat[k] if level != "low" or lv == "core"] for k in kinds}}
    json.dump(plan, open(os.path.join(d, "route_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"計画（{level}）：{len(kinds)} 種類、必須の経路 {sum(len(v) for v in plan['kinds'].values())} 本")


def cmd_add(o, rest):
    d = rest[0]
    for k in ("round", "kind", "route", "status"):
        if k not in o:
            sys.exit(f"--{k} が要る")
    if o["status"] not in STATUSES:
        sys.exit(f"--status は {STATUSES} のどれか")
    if o["status"] in ("blocked", "user") and not o.get("note"):
        sys.exit(f"{o['status']} には --note（試した手、または URL と理由）が要る")
    cat = load_catalog()
    is_new = o["route"] not in [r for r, _, _ in cat.get(o["kind"], [])]
    e = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "round": str(o["round"]), "kind": o["kind"],
         "route": o["route"], "status": o["status"], "url": o.get("url", ""), "note": o.get("note", ""),
         "by": o.get("by", ""), "new_route": is_new}
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "route_ledger.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("記録した" + ("（目録に無い新しい経路）" if is_new else ""))


def cmd_status(o, rest):
    d = rest[0]
    plan, ent = read_plan(d), read_ledger(d)
    st = latest(ent)
    print(f"段：{plan.get('level', 'low')}")
    for k, routes in plan["kinds"].items():
        done = sum(1 for r in routes if st.get((k, r)) in DONE)
        hits = sum(1 for r in routes if st.get((k, r)) == "hit")
        new = sorted({e["route"] for e in ent if e["kind"] == k and e.get("new_route")})
        print(f"## {k}：必須 {done}/{len(routes)} 済み（取れた {hits}）、新しい経路 {len(new)} 本")
        for r in routes:
            if st.get((k, r)) not in DONE:
                print(f"- 残り：{r}（{st.get((k, r), '未')}）")
        for r in new:
            print(f"- 新：{r}")


def cmd_check(o, rest):
    d = rest[0]
    plan, ent = read_plan(d), read_ledger(d)
    st, ok = latest(ent), True
    for k, routes in plan["kinds"].items():
        if o.get("kind") and k != o["kind"]:
            continue
        left = [(r, st.get((k, r), "未")) for r in routes if st.get((k, r)) not in DONE]
        if left:
            ok = False
            print(f"NG {k}：必須の経路が {len(left)} 本残っている → " + "、".join(f"{r}（{s}）" for r, s in left))
        else:
            print(f"OK {k}")
    if "round" in o and plan.get("level") in ("med", "high"):
        new = {e["route"] for e in ent if e["round"] == str(o["round"]) and e.get("new_route")}
        if not new:
            ok = False
            print(f"NG 周 {o['round']}：目録に無い新しい経路を 1 つも試していない")
        else:
            print(f"OK 周 {o['round']}：新しい経路 {len(new)} 本")
    print("関門：通過。「探した範囲では無い」と書いてよい（試した経路の一覧を添える）" if ok
          else "関門：未通過。「無い」「取れない」と書かず、残りの経路を試す")
    sys.exit(0 if ok else 1)


def git(*a):
    r = subprocess.run(["git", "-C", SKILL, *a], capture_output=True, text=True, encoding="utf-8")
    print(f"git {' '.join(a)} → {r.returncode} {r.stdout.strip()[-200:]} {r.stderr.strip()[-200:]}")
    return r.returncode


def cmd_harvest(o, rest):
    d = rest[0]
    ent = read_ledger(d)
    if not ent:
        sys.exit("台帳が空")
    topic = os.path.basename(os.path.normpath(d))
    known = {(k, r) for k, rs in load_catalog().items() for r, _, _ in rs}
    last = {}
    for e in ent:
        last[(e["kind"], e["route"])] = e
    st = latest(ent)
    updates, cands = {}, []
    for (k, r), e in last.items():
        s = st[(k, r)]
        if (k, r) in known:
            line = f"- {e['ts'][:10]} {r}：{LABEL[s]}。{e['note']}".rstrip("。") + f"（調査：{topic}）"
            updates.setdefault(k, []).append(line)
        elif s == "hit":
            hits = [x for x in ent if (x["kind"], x["route"]) == (k, r) and x["status"] == "hit"]
            cands.append((k, r, len(hits), "；".join(x["note"] for x in hits if x["note"])[:200],
                          " ".join(x["url"] for x in hits if x["url"])[:300]))
    print("## 状態の更新（事実。--apply で routes/<種類>.md に書き足す）")
    for k, lines in updates.items():
        print(f"### {k}")
        print("\n".join(lines))
    md = ["# 新しい経路の候補（利用者の承認を受けてから promote で必須の表へ）", "",
          "| 種類 | 経路 | 取れた回数 | 中身 | URL の例 |", "|---|---|---|---|---|"]
    md += [f"| {k} | {r} | {n} | {note} | {url} |" for k, r, n, note, url in cands]
    open(os.path.join(d, "route_candidates.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n" + "\n".join(md))
    if o.get("apply"):
        for k, lines in updates.items():
            p = os.path.join(ROUTES, f"{k}.md")
            t = open(p, encoding="utf-8").read() if os.path.exists(p) else f"# {k}\n"
            if "## 状態の記録" not in t:
                t = t.rstrip("\n") + "\n\n## 状態の記録\n\n新しい行を下に足す。消さない。\n"
            t = t.rstrip("\n") + "\n" + "\n".join(lines) + "\n"
            open(p, "w", encoding="utf-8", newline="\n").write(t)
        print(f"\n書き足した：{len(updates)} 種類")
        if o.get("commit"):
            git("pull", "--rebase", "--autostash")
            git("add", "references/routes")
            if git("commit", "-m", f"Record route states from {topic}") == 0:
                git("push")


def cmd_promote(o, rest):
    for k in ("kind", "route", "level", "summary"):
        if k not in o:
            sys.exit(f"--{k} が要る")
    if o["level"] not in ("core", "full"):
        sys.exit("--level は core か full")
    cat = load_catalog()
    if o["route"] in [r for r, _, _ in cat.get(o["kind"], [])]:
        sys.exit("既に表にある。段を変えるときは required.tsv を直接直す（利用者の承認のあと）")
    with open(CATALOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(f"{o['kind']}\t{o['route']}\t{o['level']}\t{o['summary']}\n")
    print(f"足した：{o['kind']} {o['route']}（{o['level']}）。routes/{o['kind']}.md にも使い方を書く")


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("kinds", "init", "add", "status", "check", "harvest", "promote"):
        print(__doc__)
        sys.exit(2)
    o, rest = opts(a[1:])
    if a[0] in ("init", "add", "status", "check", "harvest") and not rest:
        print(__doc__)
        sys.exit(2)
    globals()["cmd_" + a[0]](o, rest)


if __name__ == "__main__":
    main()
