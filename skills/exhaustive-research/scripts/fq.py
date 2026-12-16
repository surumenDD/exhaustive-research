"""引用の行番号を引く。標準入力に「ファイル<TAB>部分文字列」を 1 行ずつ渡す。
  python -X utf8 fq.py <sources_dir> < quotes.tsv
出力: [行番号の先頭 3 つ]<TAB>ファイル<TAB>部分文字列、見つからなければ MISS、ファイルが無ければ NOFILE。
"""
import os
import sys

if len(sys.argv) < 2:
    print(__doc__)
    sys.exit(2)
T = sys.argv[1]
sys.stdout.reconfigure(encoding="utf-8")
for line in sys.stdin:
    line = line.rstrip("\n")
    if not line or "\t" not in line:
        continue
    f, sub = line.split("\t", 1)
    try:
        L = open(os.path.join(T, f), encoding="utf-8", errors="replace").read().split("\n")
    except Exception:
        print("NOFILE", f)
        continue
    hits = [i + 1 for i, l in enumerate(L) if sub in l]
    print(f"{hits[:3]}\t{f}\t{sub}" if hits else f"MISS\t{f}\t{sub}")
