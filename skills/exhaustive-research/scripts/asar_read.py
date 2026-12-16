"""Electron の app.asar を展開せずに読む。zip の中の asar も、asar の単体も扱う。実行はしない。
  python -X utf8 -I asar_read.py <file.zip|app.asar> list
  python -X utf8 -I asar_read.py <file.zip|app.asar> dump <out_dir>   # .js .html .json .css .md .txt だけ（node_modules を除く）
読み終えたら、取得した zip と抜き出したファイルを消す。
"""
import collections
import json
import os
import struct
import sys
import zipfile

if len(sys.argv) < 3:
    print(__doc__)
    sys.exit(2)
src, mode = sys.argv[1], sys.argv[2]
if zipfile.is_zipfile(src):
    z = zipfile.ZipFile(src)
    names = [n for n in z.namelist() if n.endswith("app.asar")]
    if not names:
        print("zip の中に app.asar が無い")
        sys.exit(1)
    data = z.read(names[0])
else:
    data = open(src, "rb").read()
hsize = struct.unpack("<I", data[12:16])[0]
header = json.loads(data[16:16 + hsize])
base = 8 + struct.unpack("<I", data[4:8])[0]
files = []


def walk(node, path):
    for k, v in node.get("files", {}).items():
        p = path + "/" + k
        if "files" in v:
            walk(v, p)
        else:
            files.append((p, int(v.get("offset", 0)), v.get("size", 0), v.get("unpacked", False)))


walk(header, "")
MEDIA = (".mp4", ".webm", ".png", ".jpg", ".webp", ".ogg", ".mp3", ".wav", ".m4a")
if mode == "list":
    for p, o, s, u in files:
        if not p.lower().endswith(MEDIA):
            print(s, p)
    print(collections.Counter(p.rsplit(".", 1)[-1] for p, _, _, _ in files).most_common(15))
elif mode == "dump":
    out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    n = 0
    for p, o, s, u in files:
        if p.endswith((".js", ".html", ".json", ".css", ".md", ".txt")) and "node_modules" not in p and not u:
            open(os.path.join(out, p.strip("/").replace("/", "__")), "wb").write(data[base + o: base + o + s])
            n += 1
    print("dumped", n)
else:
    print(__doc__)
    sys.exit(2)
