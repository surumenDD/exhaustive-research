"""Web ゲーム（itch のページ・ブラウザ版・ツクール・Unity WebGL）の中身を curl で辿り、エージェントの痕跡と物理の語を数える。
  python -X utf8 -I webscan.py <ids.txt> <out.jsonl>
ids.txt は「ID URL」の行。1 本ずつ out.jsonl に書き、既にある ID は飛ばす（止まっても続きから）。
Unity の .br は Node の zlib で解く。プロキシは環境変数に従う。
"""
import re, sys, json, os, gzip, subprocess, tempfile, urllib.request, urllib.parse, html
# プロキシは環境変数 HTTP(S)_PROXY に従う
op = urllib.request.build_opener()
TR = [rb'MCPForUnity', rb'IvanMurzak', rb'Unity\.AI\.MCP', rb'ClaudeCodeConfigurator', rb'[Cc]laude', rb'CLAUDE\.md', rb'AGENTS\.md', rb'GEMINI\.md', rb'\.claude/', rb'\bCodex\b', rb'[Aa]nthropic', rb'Gemini', rb'Copilot', rb'ChatGPT', rb'OpenAI', rb'opencode', rb'godot_mcp', rb'\.cursor/', rb'cursorrules', rb'Antigravity', rb'Generated with', rb'@author\s+(?:AI|GPT|Grok|DeepSeek|Kiro)']
PH = [rb'[Jj]iggle', rb'[Ss]pring', rb'[Dd]amp', rb'[Bb]reast', rb'[Bb]oob', rb'Verlet', rb'[Ss]oft[Bb]ody', rb'PhysicsConstraint', rb'Live2D', rb'[Ss]pine', rb'[Xx][Rr]ay', rb'blush', rb'lipsync|LipSync|mouth', rb'blink|Blink', rb'sweat|Sweat', rb'piston|Piston']
UA = {'Accept-Encoding': 'identity'}
def get(u, lim=300_000_000):
    try:
        r = op.open(urllib.request.Request(u, headers=UA), timeout=180); return r.status, r.read(lim), r.geturl()
    except Exception as e: return str(e)[:80], b'', u
def dec(name, b):
    if b[:2] == b'\x1f\x8b':
        try: return gzip.decompress(b)
        except Exception: return b
    if name.split('?')[0].endswith('.br'):
        t = tempfile.NamedTemporaryFile(delete=False, suffix='.br'); t.write(b); t.close()
        try:
            o = subprocess.run(['node', '-e', "process.stdout.write(require('zlib').brotliDecompressSync(require('fs').readFileSync(process.argv[1])))", t.name], capture_output=True).stdout
            return o or b
        finally: os.unlink(t.name)
    return b
SKIPEXT = ('.png', '.jpg', '.jpeg', '.gif', '.css', '.ico', '.webp', '.ogg', '.mp3', '.m4a', '.wav', '.woff', '.woff2', '.ttf', '.svg', '.mp4', '.webm', '.rpgmvp', '.png_', '.ogg_', '.rpgmvo')
def refs_of(b, base):
    out = set()
    for m in re.findall(rb'(?:src|href|data-src)\s*=\s*["\']([^"\'#]+)["\']', b): out.add(m)
    for m in re.findall(rb'["\'`]([\w./%-]+\.(?:js|mjs|pck|wasm|data|json|unityweb|br|gz|zip))(?:\?[^"\'`]*)?["\'`]', b): out.add(m)
    for m in re.findall(rb'(?:import|from)\s*["\']([^"\']+\.m?js)["\']', b): out.add(m)
    r = []
    for m in out:
        s = html.unescape(m.decode('utf-8', 'replace'))
        if s.startswith(('data:', 'javascript:', 'mailto:')): continue
        u = urllib.parse.urljoin(base, s)
        if urllib.parse.urlparse(u).netloc != urllib.parse.urlparse(base).netloc and 'itch.zone' not in u: continue
        if u.split('?')[0].lower().endswith(SKIPEXT): continue
        r.append(u)
    return r
def scan(nid, url):
    st, b, real = get(url)
    files = {}
    # itch page → iframe
    m = re.search(rb'(https?:)?//html(?:-classic)?\.itch\.zone/html/[\w/.-]+?/index\.html', html.unescape(b.decode('utf-8','replace')).encode())
    if 'itch.io' in real and m:
        url = urllib.parse.urljoin('https:', m.group(0).decode()); st, b, real = get(url)
    files[real] = b
    base = real if real.endswith('/') or real.split('/')[-1].count('.') else real + '/'
    q = refs_of(b, base); seen = set(q)
    # RPG Maker plugins
    if re.search(rb'rmmz_|rpg_core|js/main\.js', b):
        for p in ['js/plugins.js']:
            u = urllib.parse.urljoin(base, p)
            if u not in seen: q.append(u); seen.add(u)
    # Unity buildUrl
    bu = re.search(rb'buildUrl\s*=\s*"([^"]*)"', b)
    for n in re.findall(rb'buildUrl\s*\+\s*"(/[^"]+)"', b):
        u = urllib.parse.urljoin(base, (bu.group(1).decode() if bu else 'Build') + urllib.parse.quote(n.decode()))
        if u not in seen: q.append(u); seen.add(u)
    n = 0
    while q and n < 160:
        u = q.pop(0); n += 1
        s2, c, r2 = get(u); c = dec(u, c); files[u] = c
        if u.endswith('plugins.js'):
            for nm in re.findall(rb'"name"\s*:\s*"([^"]+)"', c):
                pu = urllib.parse.urljoin(u, nm.decode() + '.js') if False else urllib.parse.urljoin(base, 'js/plugins/' + urllib.parse.quote(nm.decode()) + '.js')
                if pu not in seen: q.append(pu); seen.add(pu)
        if u.split('?')[0].endswith(('.js', '.mjs', '.html', '.json')) and len(c) < 30_000_000:
            for x in refs_of(c, u):
                if x not in seen: q.append(x); seen.add(x)
    hits, ctx, asm = {}, [], []
    for name, c in files.items():
        mm = re.search(rb'\{"names":\[([^\]]*)\]', c)
        if mm: asm = [x.decode('utf-8','replace') for x in re.findall(rb'"([^"]+)"', mm.group(1)) if not x.startswith((b'System', b'UnityEngine', b'Mono.', b'mscorlib', b'netstandard'))]
        for t in TR + PH:
            k = len(re.findall(t, c))
            if k: hits.setdefault(t.decode(), []).append(f'{name.split("/")[-1][:60]}:{k}')
        for t in TR:
            for m2 in list(re.finditer(t, c))[:2]:
                ctx.append(name.split('/')[-1][:50] + ': ' + c[max(0, m2.start()-100):m2.end()+120].decode('utf-8', 'replace').replace('\n', ' '))
    return {'id': nid, 'url': url, 'status': st, 'nfiles': len(files), 'bytes': sum(len(v) for v in files.values()), 'asm': asm[:60], 'hits': hits, 'ctx': ctx[:30]}
OUT = sys.argv[2]
done = {json.loads(l)['id'] for l in open(OUT, encoding='utf-8')} if os.path.exists(OUT) else set()
for line in open(sys.argv[1], encoding='utf-8'):
    if not line.strip(): continue
    nid, url = line.split()[:2]
    if nid in done: continue
    rec = scan(nid, url)
    open(OUT, 'a', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False) + '\n')
    print(nid, rec['status'], rec['nfiles'], rec['bytes'], {k: v for k, v in rec['hits'].items() if k in [x.decode() for x in TR]}, flush=True)
