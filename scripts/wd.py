import json,sys,subprocess,collections,re
from concurrent.futures import ThreadPoolExecutor
from hosts import reg,host
from urllib.parse import urlparse
D=json.load(open('../data/directory.json')); U={reg(host(r[1])) for r in D['companies'] if r[1]}
def rows(f):
    for l in open(f):
        p=l.rstrip('\n').split('\t')
        if len(p)>1 and p[1].startswith('<http'):
            u=p[1][1:-1]
            try:
                if urlparse(u).path in('','/') and (urlparse(u).hostname or '').count('.')<=2: yield p[0].rsplit('/',1)[1].strip('>'),reg(host(u)),p[2] if len(p)>2 else ''
            except ValueError: pass
it=collections.defaultdict(set)
for q,d,_ in rows('rev/items.tsv'):
    if d in U: it[q].add(d)
cik=collections.defaultdict(set)
for q,d,c in rows('rev/cik.tsv'):
    if d in U: cik[int(re.sub(r'\D','',c))].add(d)
print('wikidata companies matched',len(it),'cik',len(cik))
json.dump({str(k):sorted(v) for k,v in cik.items()},open('rev/cik.json','w'))
Q=sorted(it); B=[Q[i:i+250] for i in range(0,len(Q),250)]
def go(b):
    q='SELECT ?c ?v ?u ?t WHERE { VALUES ?c { '+' '.join('wd:'+x for x in b)+' } ?c p:P2139 ?s . ?s psv:P2139 ?n ; pq:P585 ?t . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit ?u }'
    for a in range(3):
        r=subprocess.run(['curl','-sS','--compressed','--max-time','40','-A','research-script/1.0','-H','Accept: application/sparql-results+json','https://query.wikidata.org/sparql','--data-urlencode','query='+q],capture_output=True,text=True)
        try: return [(x['c']['value'].rsplit('/',1)[1],float(x['v']['value']),x['u']['value'].rsplit('/',1)[1],x['t']['value'][:10]) for x in json.loads(r.stdout)['results']['bindings']]
        except Exception: pass
    print('failed batch'); return []
cur={l.split('\t')[0].rsplit('/',1)[1].strip('>'):l.split('"')[1] for l in open('rev/cur.tsv').read().splitlines()[1:]}
out=[]
with ThreadPoolExecutor(4) as p:
    for r in p.map(go,B): out+=r
res=[(d,v,cur.get(u,u),t,q) for q,v,u,t in out for d in it[q]]
json.dump(res,open('rev/wdrev.json','w')); print(len(B),'batches',len(res),'values',len({r[0] for r in res}),'domains'); print(collections.Counter(r[2] for r in res).most_common(12)); print(collections.Counter(r[3][:4] for r in {x[0]:x for x in sorted(res,key=lambda x:x[3])}.values()).most_common(12))
