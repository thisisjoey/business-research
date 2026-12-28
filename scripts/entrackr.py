import re,json,collections
D=json.load(open('../data/directory.json')); R=D['companies']; india=D['countries'].index('India')
sq=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
nb=collections.Counter(i for v in D['funds'].values() for i in v[0])
def cl(n): return re.sub(r'\s*\(.*?\)|\b(pvt|private|ltd|limited)\b\.?','',n,flags=re.I)
N={}; PRE=collections.defaultdict(list)
for i,r in enumerate(R):
    if r[7]==india or r[7]<0:
        k=sq(cl(r[0]))
        if len(k)>=3 and (r[7]==india or nb[i]>=2) and (k not in N or (r[7]==india,nb[i])>(R[N[k]][7]==india,nb[N[k]])): N[k]=i
        if r[7]==india: PRE[k[:5]].append((k,i))
NUM=r'rs-(\d+)-(cr|crore|crores|lakh)\b'; ADJ=r'(?:(?:gross|operating|total|net|annual|consolidated|standalone|adjusted|in)-)*'; WORD=r'(?:revenue|income|topline|turnover|sales|scale)'
P2=re.compile(NUM+'-'+ADJ+WORD+r'(?!-club)'); P2b=re.compile(r'posts-(\d+)-(cr)-revenue')
P1=re.compile(WORD+r'(?:-(?!and\b|loss|losses|profit|profits|pat|ebitda|funding|raises|in\b.*and)[a-z0-9]+){0,7}?-'+NUM+r'(?!-(?:loss|profit|pat|pbt|ebitda|net-loss|adjusted|operating-loss|valuation))')
BAD=re.compile(r'q[1-4]-?fy|\bq[1-4]\b|\bh[12]\b|9m|9-months|quarter|gmv|valuation|esop|\barr\b|project(s|ed)\b(?!.*fy\d\d-revenue)|targets?-rs(?!.*for-fy)|on-track|by-fy|eyes-rs|google-india|amazon|apple-india|from-us')
FIX={'scripbox-reports-rs-8433':84.33,'eldercare-platform-emoha-reports-rs-7435':74.35}
WRONG={'blue','just','loom','morgan','peak','flipkart','vlcc','bloom','prism','clear' if 0 else '-','incredfinance' if 0 else '-'}
def parse(u):
    s=re.sub(r'-\d{6,}$','',u.rsplit('/',1)[1])
    if not re.search(r'fy-?\d\d',s) or BAD.search(s): return
    if re.search(r'project|target',s) and not re.search(r'reports-rs|revenue-grows-to-rs',s): return
    m=P2.search(s) or P2b.search(s) or P1.search(s)
    if not m: return
    v=int(m[1])/(100 if m[2]=='lakh' else 1); a=re.search(r'fy-?(\d\d)',s[m.start():]); b=re.findall(r'fy-?(\d\d)',s[:m.start()]); y=2000+int(b[-1] if b else a[1])
    for k,x in FIX.items():
        if s.startswith(k): v=x
    return s,v,y,u
def match(s):
    w=re.sub(r'^(exclusive|decoding|snippets?|fintrackr|how|why|with|profitable-bootstrapped-d2c-brand)-','',s).split('-')
    for n in range(min(6,len(w)),0,-1):
        k=''.join(w[:n])
        for q in (k,k[:-1] if k.endswith('s') else ''):
            if q in N and q not in WRONG and len(q)>=3: return N[q],q
    return None
A={'atombergs':'Atomberg','physicswallah':'Physics','tata-1mg':'1mg','cultfit':'Cult','fnp-':'Ferns','bose-funded-noise':'Noise','zoho-backed-ultraviolette':'Ultraviolette'}
MAN={'atomberg':[38474,57040],'scripbox-turns-profitable':[53310],'scripbox':[53310],'nutrifresh':[60201],'sirona':[59386,37017],'noise-revenue':[60675],'funded-noise':[60675],'cashfree':[5053],'brand-plum':[58769],
'dailyobjects':[54944],'attero':[36604],'lead-group':[22823],'lead-hits':[22823],'falca-':[54581],'werize':[29388],'famapp':[4436],'nao-spirits':[59507],'keka':[54143,59460],'minimalist':[59524],'truemeds':[36249],'zingbus':[3950],
'intrcity':[60434],'just-dogs':[54893],'mosaic-wellness':[36151],'milky-mist':[54226],'unicorn-open-posts':[36704,37415],'platform-stage':[53266,54801],'bankbazaar':[36407],'scapia':[36426],'vetic':[9174],'supertails':[37187],
'prisms-fy26':[39803,60488,8065,37290],'bold-care':[37440],'redcliffe-labs':[3863],'scaler-':[36371],'brand-comet':[36448],'juspay':[39771],'zoff':[60061,61316],'sterling-accuris':[59733],'tata-1mg':[36350,53126],
'zypes':[60538],'servify':[54719,37624],'wrogn':[59979],'ustraa':[60138],'orange-health':[4082],'zolostays':[36598],'ultraviolette':[21364,58739],'krutrim':[36675],'jetsynthesys':[59118],'dcgpac':[],'moglix':[36309]}
def manual(s):
    for k,v in MAN.items():
        if v and k in s and not re.search(r'coinswitch|just-dogs' if k=='x' else r'^$',s): return v
rows=[p for u in open('ent/urls.txt') for p in [parse(u.strip())] if p]; out={}; miss=[]
for s,v,y,u in rows:
    m_=manual(s); h=match(s)
    hs=[(i,k_) for k_ in ['MAN'] for i in m_] if m_ else [h] if h else []
    if hs:
        for h in hs:
            if h[0] not in out or y>out[h[0]][1]: out[h[0]]=(v,y,u,s,h[1])
    else: miss.append((s,v,y,u))
if __name__=='__main__':
    print(len(rows),'parsed',len(out),'matched',len(miss),'unmatched')
    json.dump({i:v for i,v in out.items()},open('rev/ent.json','w'))
    for i,(v,y,u,s,k) in sorted(out.items(),key=lambda x:x[1][3]):
        print(k,'|',R[i][0],R[i][1][8:35],'|',v,y,'|',s[:90])
    print('== unmatched, with possible companies')
    allk=[(sq(cl(r[0])),i) for i,r in enumerate(R) if r[7]==india]
    stop=set('backed owned based startup platform fintech brand revenue posts reports crosses nears fashion coaching chain recycler parent income bank'.split())
    seen=set()
    for s,v,y,u in miss:
        t=[x for x in s.split('-') if len(x)>=4 and x not in stop and not x.isdigit()][:4]
        c=[]
        for a in [''.join(s.split('-')[:2])]+t:
            for q in (a,a.rstrip('s')):
                c+=[i for k,i in allk if len(q)>=4 and k.startswith(q) and len(k)<=len(q)+14][:3]
        c=list(dict.fromkeys(c))[:5]
        if c: print(v,y,s[:62],'->',[(i,R[i][0]) for i in c])
