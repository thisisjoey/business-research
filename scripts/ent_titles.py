import json,subprocess,re,html,time,os
from concurrent.futures import ThreadPoolExecutor
O=json.load(open('rev/ent.json')); U=sorted({v[2] for v in O.values()}); F='ent/titles/t.json'; T=json.load(open(F)) if os.path.exists(F) else {}
def get(u):
    if u in T: return
    for k in range(5):
        r=subprocess.run(['curl','-sSL','--compressed','--max-time','25','-A','Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/140 Safari/537.36','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf8','replace')
        c=r[-3:]
        if c=='200':
            t=re.search(r'<title>([^<]*)',r); d=re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)',r) or re.search(r'property="og:description"[^>]*content="([^"]*)',r)
            T[u]=[html.unescape(t[1]).strip() if t else '',html.unescape(d[1]).strip() if d else '']; time.sleep(.5); return
        if c=='403': print('403',u,flush=True); return
        time.sleep(6*(k+1))
    print('fail',c,u,flush=True)
with ThreadPoolExecutor(3) as p: list(p.map(get,U))
json.dump(T,open(F,'w')); print(len(T),'of',len(U))
