"""止めどきの判定。周ごと・担当ごとの「挙がった N 件のうち既知 M 件」を inbox<周>/*.md の最後の行から拾う。
  python -X utf8 known_ratio.py <project_dir> --level med|high [--threshold X] [--streak N] [--overrides <tsv>]
段の既定：med は既知 6 割を 2 周続けて、high は既知 8 割を 2 周続けて（low は既知の割合を使わない）。
<project_dir>/inbox<周>/<担当>.md を読む。報告の最後の行は「挙がった人と資料 N 件のうち既知 M 件」。
overrides の TSV は「担当<TAB>N<TAB>M」（報告の数字を手で直すとき）。既定は <project_dir>/tools/known_overrides.tsv。
止めどき：--streak 周続けて、担当の過半で既知が --threshold を超える。残りの一覧が空かどうかは別に確かめる。
終了コード：止めどきに届いていれば 0、届いていなければ 1。
"""
import glob
import os
import re
import sys

args = sys.argv[1:]
if not args:
    print(__doc__)
    sys.exit(2)


def opt(name, default):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


level = opt("--level", "high")
if level not in ("med", "high"):
    sys.exit("--level は med か high（low は route_ledger.py check だけで止める）")
th = float(opt("--threshold", {"med": "0.6", "high": "0.8"}[level]))
streak = int(opt("--streak", "2"))
ovp = opt("--overrides", None)
base = args[0]
ovp = ovp or os.path.join(base, "tools", "known_overrides.tsv")
sys.stdout.reconfigure(encoding="utf-8")
pat = re.compile(r"(\d[\d,]*)\s*件(?:中|のうち)?、?\s*(?:そのうち)?既知(?:は|が)?\s*(\d[\d,]*)\s*件")
OV = {}
if os.path.exists(ovp):
    for line in open(ovp, encoding="utf-8"):
        a = line.rstrip("\n").split("\t")
        if len(a) == 3:
            OV[a[0]] = (int(a[1]), int(a[2]))
results = []
dirs = [d for d in glob.glob(os.path.join(base, "inbox*")) if re.sub(r"\D", "", os.path.basename(d))]
for d in sorted(dirs, key=lambda p: int(re.sub(r"\D", "", os.path.basename(p)))):
    r = re.sub(r"\D", "", os.path.basename(d))
    rows = []
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        name = os.path.basename(f)[:-3]
        if name in OV:
            rows.append((name,) + OV[name])
            continue
        m = None
        for m in pat.finditer(open(f, encoding="utf-8").read()):
            pass
        if m:
            rows.append((name, int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))))
    if not rows:
        continue
    over = sum(1 for _, n, k in rows if n and k / n > th)
    ok = over * 2 > len(rows)
    results.append(ok)
    tn = sum(n for _, n, _ in rows)
    tk = sum(k for _, _, k in rows)
    print(f"## 周 {r}：担当 {len(rows)} 本、既知 {th:.0%} 超え {over} 本（過半 {'はい' if ok else 'いいえ'}）、合計 {tk}/{tn}（{tk / max(tn, 1):.0%}）")
    for name, n, k in rows:
        print(f"- {name}: {k}/{n}（{k / max(n, 1):.0%}）")
done = len(results) >= streak and all(results[-streak:])
print(f"\n止めどき：{'届いた（残りの一覧が空かも確かめる）' if done else '届いていない。続ける'}（直近 {streak} 周の過半の判定 {results[-streak:]}）")
sys.exit(0 if done else 1)
