# 作品の中身を読む（実行しない）

配布物の扱い（空のフォルダ・python -I・読んだら消す）は etiquette.md に従う。

## zip-range
- zip は全体を落とさず、HTTP の範囲指定で末尾の中央ディレクトリ → 必要なファイルだけ：`python -X utf8 -I scripts/zipls.py <url.json> <entries.json> [<out_dir> <正規表現>]`（url.json は `{"url": ...}`）。
- 手元の zip・rar・7z：`"C:/Program Files/7-Zip/7z.exe" l` で目次 → `x -r <パターン>` で必要なファイルだけ。

## godot
- exe の末尾 12 バイト（size u64＋'GDPC'）から埋め込み PCK の位置。PCK のディレクトリから res:// のファイルを取り出す。.gdshader は平文。
- .gdc は版ごとにトークン表が違う（GDSC 100・101、4.6 は zstd と識別子の XOR）。

## unity
- WebGL：buildUrl＋".data.br" を Node の `zlib.brotliDecompressSync` で解き、ScriptingAssemblies.json の names を読む（Python に brotli が無いとき）。
- global-metadata の識別子・fieldDefaultValues の表（定数の既定値）。IL2CPP の式は metadata → methodPointers → wasm の関数を wabt で切り出す。
- Mono のビルドは ilspycmd でソースに戻せる。

## electron
- `python -X utf8 -I scripts/asar_read.py <zip|app.asar> list|dump <out>`。zip を展開せず app.asar のヘッダー（JSON）から JS・JSON だけを抜く。

## rpgmaker
- `js/plugins.js` → `js/plugins/<名>.js`。プラグインの `@author`。

## renpy
- game.zip は展開せず python -I の zipfile で目次と .rpy・.txt・.json だけ。

## 状態の記録

新しい行を下に足す。消さない。
- 2026-12-09 unity：IL2CPP の式を wasm の関数から読めた
- 2026-12-09 godot：.gdc の版 100 のトークン表を作った
- 2026-12-09 electron：体験版の app.asar を展開せずに読めた
- 2026-12-11 godot：4.6 の pck と .gdc（GDSC 101）を戻せた
