"""Bluesky・Misskey・Pawoo の公開 API で投稿を探す（ログインなし）。
使い方: python -X utf8 -I fedi.py bsky "語" [--limit 100] | misskey "語" | misskey-tag "タグ" | pawoo-tag "タグ"
出力: queries 形式の JSON 1 件（query, method, hits[{title,url,date,author}]）"""
import json,sys,time,urllib.request,urllib.parse
UA={'User-Agent':'Mozilla/5.0'}  # '(research)' を付けると bsky が 403（2026-12-10）
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
def post(u,d):
    b=json.dumps(d,ensure_ascii=False).encode('utf-8')
    return json.load(urllib.request.urlopen(urllib.request.Request(u,data=b,headers={**UA,'Content-Type':'application/json'}),timeout=30))
mode,q=sys.argv[1],sys.argv[2]
lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 100
hits=[]
if mode=='bsky':
    cur=None
    while len(hits)<lim:
        u='https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?'+urllib.parse.urlencode({'q':q,'limit':100,**({'cursor':cur} if cur else {})})
        d=get(u)
        for p in d.get('posts',[]):
            h=p['author']['handle']; rk=p['uri'].split('/')[-1]
            hits.append({'title':p['record'].get('text','')[:300],'url':f'https://bsky.app/profile/{h}/post/{rk}','date':p['record'].get('createdAt',''),'author':h})
        cur=d.get('cursor')
        if not cur or not d.get('posts'): break
        time.sleep(2)
elif mode in('misskey','misskey-tag'):
    d=post('https://misskey.io/api/notes/search' if mode=='misskey' else 'https://misskey.io/api/notes/search-by-tag',{('query' if mode=='misskey' else 'tag'):q,'limit':100})
    if isinstance(d,dict): d=[] 
    for n in d:
        hits.append({'title':(n.get('text') or '')[:300],'url':'https://misskey.io/notes/'+n['id'],'date':n.get('createdAt',''),'author':n['user'].get('username')})
elif mode=='pawoo-tag':
    d=get('https://pawoo.net/api/v1/timelines/tag/'+urllib.parse.quote(q)+'?limit=40')
    for s in d:
        hits.append({'title':s.get('content','')[:300],'url':s.get('url'),'date':s.get('created_at'),'author':s['account'].get('acct')})
print(json.dumps({'query':q,'method':'api:'+mode,'hits':hits[:lim]},ensure_ascii=False))
