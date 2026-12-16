"""zip を全体を落とさずに HTTP の範囲指定で読む（中央ディレクトリ → 必要なファイルだけ）。
  python -X utf8 -I zipls.py <url.json> <entries.json> [<out_dir> <正規表現>]
url.json は {"url": "<署名つきの URL など>"}。目次を entries.json に書き、正規表現に合うファイル（30MB 未満）を out_dir へ。
プロキシは環境変数に従う。読んだら out_dir を消す。
"""
import sys,json,struct,urllib.request,zlib,os,re
# プロキシは環境変数 HTTP(S)_PROXY に従う
op=urllib.request.build_opener()
def rng(url,a,b):
    r=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}'})
    with op.open(r,timeout=120) as f: return f.read(),f.headers.get('Content-Range')
def entries(url):
    d,cr=rng(url,0,0); size=int(cr.split('/')[1])
    tail,_=rng(url,max(0,size-70000),size-1)
    i=tail.rfind(b'PK\x05\x06'); cdsz,cdoff=struct.unpack('<II',tail[i+12:i+20]); n=struct.unpack('<H',tail[i+10:i+12])[0]
    if cdoff==0xffffffff or n==0xffff:
        j=tail.rfind(b'PK\x06\x06'); n,cdsz,cdoff=struct.unpack('<QQQ',tail[j+32:j+56])
    cd,_=rng(url,cdoff,cdoff+cdsz-1); out=[];p=0
    while p<len(cd) and cd[p:p+4]==b'PK\x01\x02':
        meth,=struct.unpack('<H',cd[p+10:p+12]); csz,usz=struct.unpack('<II',cd[p+20:p+28]); fl,el,cl=struct.unpack('<HHH',cd[p+28:p+34]); lho,=struct.unpack('<I',cd[p+42:p+46])
        name=cd[p+46:p+46+fl].decode('utf-8','replace'); ex=cd[p+46+fl:p+46+fl+el]
        if 0xffffffff in (csz,usz,lho):
            q=0
            while q<len(ex):
                hid,hl=struct.unpack('<HH',ex[q:q+4]); body=ex[q+4:q+4+hl]
                if hid==1:
                    vals=list(struct.unpack('<'+'Q'*(hl//8),body[:hl//8*8])); k=0
                    if usz==0xffffffff: usz=vals[k];k+=1
                    if csz==0xffffffff: csz=vals[k];k+=1
                    if lho==0xffffffff: lho=vals[k];k+=1
                q+=4+hl
        out.append(dict(name=name,meth=meth,csz=csz,usz=usz,lho=lho)); p+=46+fl+el+cl
    return size,out
def extract(url,e):
    h,_=rng(url,e['lho'],e['lho']+29); fl,el=struct.unpack('<HH',h[26:30]); st=e['lho']+30+fl+el
    d,_=rng(url,st,st+e['csz']-1)
    return d if e['meth']==0 else zlib.decompress(d,-15)
if __name__=='__main__':
    url=json.load(open(sys.argv[1],encoding='utf-8'))['url']; size,es=entries(url)
    json.dump(es,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False)
    print(size,len(es))
    if len(sys.argv)>4:
        pat=re.compile(sys.argv[4]); od=sys.argv[3]
        for e in es:
            if pat.search(e['name']) and e['usz']<30_000_000 and not e['name'].endswith('/'):
                fn=os.path.join(od,re.sub(r'[\\/:*?"<>|]','_',e['name']))
                open(fn,'wb').write(extract(url,e)); print('got',e['name'],e['usz'])
