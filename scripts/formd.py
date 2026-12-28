import gzip,csv,collections,re,json,pickle,random
from revlist import R,D,nb,dom
sq=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
SUF=r'[\s,]+(inc|incorporated|corp|corporation|co|company|ltd|limited|llc|l\.l\.c|pbc|plc|lp|public benefit corporation|holdings?|holdco|hold\s?co|usa|us)\.?$'
def base(n):
    n=re.sub(r'\(.*?\)|/[A-Z]{2,3}/?','',n).strip(' .,')
    for _ in range(3): n=re.sub(SUF,'',n,flags=re.I).strip(' .,')
    return sq(n)
RNG={'No Revenues':(0,0),'$1 - $1,000,000':(1,1e6),'$1,000,001 - $5,000,000':(1e6,5e6),'$5,000,001 - $25,000,000':(5e6,25e6),'$25,000,001 - $100,000,000':(25e6,1e8),'Over $100,000,000':(1e8,None)}
KEY=collections.defaultdict(list)
US=0
for i,r in enumerate(R):
    if r[7] in(-1,US) or r[7] is None: KEY[base(r[0])].append(i)
inv=collections.defaultdict(set)
for v in D['funds'].values():
    for i,y in zip(v[0],v[1]):
        if y: inv[i].add(y)
F=collections.defaultdict(lambda:collections.defaultdict(list))
for r in csv.DictReader(gzip.open('fd/offerings.csv.gz','rt',encoding='utf8')):
    if r['industry_group'] in('Pooled Investment Fund','REITS and Finance','Oil and Gas','Residential') : continue
    k=base(r['entity_name'])
    if k in KEY and len(k)>=3: F[k][r['cik']].append((r['filing_date'],r['revenue_range'],r['entity_name'],r['issuer_city'],r['issuer_state_or_country'],r['year_of_inc'],r['industry_group'],r['filing_index_url'],r['total_amount_sold']))
print('names with filings',len(F))
pickle.dump({k:dict(v) for k,v in F.items()},open('rev/fdraw.pkl','wb'))
