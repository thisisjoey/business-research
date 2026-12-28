# one text record per company: everything already collected about it
import json,glob,sys,re,os,collections,pickle
from hosts import reg,host
D=json.load(open('../data/directory.json')); R=D['companies']; OUT=os.path.abspath('text.pkl'); os.chdir('crawl')
SITE={}
for f in glob.glob('meta/sites_*.jsonl')+glob.glob('meta/web_*.jsonl'):
    for l in open(f,errors='ignore'):
        try: x=json.loads(l)
        except ValueError: continue
        o=SITE.get(x['d'])
        if not o or (x['c']=='200' and (o['c']!='200' or x.get('n',0)>=o.get('n',0))): SITE[x['d']]=x
YC={y['slug']:y for y in json.load(open('yc/all.json'))}
PK=re.compile(r'domain (name )?(is |may be )?(for sale|available)|buy this domain|parked|hugedomains|this domain|domain for sale|account suspended|godaddy|afternic|sedo\b|slot gacor|togel|\bsitus (game|resmi|judi|slot|toto|online)|casino|\bjudi\b(?! (health|rx))|connectyourdomain|just a moment|access denied|attention required|index of /',re.I)
IND=json.load(open('in/inv.json')); 
def ck(s): return re.sub(r'[^a-z0-9]','',s.lower())
ID=collections.defaultdict(lambda:['',set()])
for k,c in IND['cos'].items():
    o=ID[ck(c['name'])]; o[0]=max(o[0],c['desc'] or '',key=len); o[1]|={x for x in c['sec'] if x and '#REF' not in x}
WI=collections.defaultdict(set)
for l in open('meta/wdind.tsv'):
    p=l.rstrip('\n').split('\t')
    if len(p)==3 and p[1].startswith('<http'):
        try: WI[reg(host(p[1][1:-1]))].add(p[2].split('"')[1])
        except (ValueError,IndexError): pass
india=D['countries'].index('India'); out=[]; c=collections.Counter()
for i,r in enumerate(R):
    d=reg(host(r[1])) if r[1] else ''; x=SITE.get(d) if d else None; ok=bool(x and x['c']=='200' and not PK.search(x['t']+' '+x['x']) and r[9]!=2 and x['e'] not in('hugedomains.com','godaddy.com','dan.com','sedo.com'))
    y=YC.get(r[2].rsplit('/',1)[1]) if len(r)>10 and '/companies/' in r[2] else None
    ind=ID.get(ck(r[0])) if r[7]==india else None
    o=dict(i=i,name=r[0],d=d,desc=r[4],sec=[D['sectors'][s] for s in r[6]],t=x['t'] if ok else '',x=x['x'] if ok else '',a=x.get('a','') if ok else '',z=x.get('z','') if ok else '',
      yi=y['industry'] if y else '',ys=y['subindustry'] if y else '',yt=y['tags'] if y else [],yl=(y['long_description'] or '')[:900] if y else '',yo=(y['one_liner'] or '') if y else '',
      il=sorted(ind[1]) if ind else [],idd=ind[0] if ind else '',wi=sorted(WI.get(d,()))[:4] if d else [])
    out.append(o); c['any text' if o['desc'] or o['x'] or o['a'] or o['yl'] or o['idd'] else 'labels only' if o['sec'] or o['il'] or o['wi'] else 'title only' if o['t'] else 'nothing']+=1; c['wd industry']+=bool(o['wi'])
pickle.dump(out,open(OUT,'wb')); print(c)
