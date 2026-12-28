# Match leaderboard / tracker names to directory companies.
import json,re,csv,collections,pickle
from tab import tables
D=json.load(open('../data/directory.json')); R=D['companies']; india=D['countries'].index('India')
sq=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
nb=collections.Counter(i for v in D['funds'].values() for i in v[0])
dom=lambda u:re.sub(r'^www\.','',re.sub(r'^https?://','',u or '').split('/')[0].split('?')[0].lower())
def keys(n):
    n0=re.sub(r'\(.*?\)','',n); out=[n0]+re.findall(r'\((.*?)\)',n)
    return {sq(x) for x in out if sq(x)}
K=collections.defaultdict(list)
for i,r in enumerate(R):
    for k in keys(r[0]):
        K[k].append(i)
        for s in ('ai','labs','inc','hq','app','technologies','io','com','co'):
            if k.endswith(s) and len(k)-len(s)>=4: K[k[:-len(s)]].append(i)
    d=dom(r[1])
    if d: K['@'+re.sub(r'^(get|try|use|join|hello)','',d.split('.')[0]).replace('-','')].append(i)
M=dict(b=1e9,m=1e6,k=1e3)
def money(s):
    m=re.search(r'\$\s?([\d.,]+)\s*([BMK])?',s); return float(m[1].replace(',',''))*M.get((m[2] or '').lower(),1) if m else None
L=[]  # name, usd, when, kind, source, url, hint
def clean(n): return re.split(r' (?:Foundation Models|Infrastructure & Data|Voice, Video|Coding & DevTools|Search & Answer|Enterprise Agents|Legal, Health)',n)[0]
for r in tables('arr/aft.html')[0][1:]:
    if len(r)>6 and r[0].isdigit(): L.append((clean(r[1]),money(r[2]),re.search(r'[A-Z][a-z]{2} 20\d\d',r[2])[0],'run-rate' if 'run' in r[2] else 'ARR','AI ARR leaderboard','https://aifundingtracker.com/ai-arr-leaderboard/'))
for r in tables('arr/vavc.html')[0][1:]:
    L.append((r[1],money(r[4]),r[5],{'Run-rate':'run-rate','ARR':'ARR','Revenue':'revenue'}[r[3]],'Value Add VC','https://valueaddvc.com/rankings/highest-revenue-private-companies-2026'))
for r in tables('arr/wars.html')[1][1:]:
    if r[0]=='xAI': continue
    k='ARR' if r[2].startswith('ARR') else 'run-rate' if 'run-rate' in r[2] else 'revenue'
    L.append((r[0],money(r[1]),r[3],k,'Value Add VC','https://valueaddvc.com/ai-revenue-wars'))
for r in csv.DictReader(open('lean/lean.csv',encoding='utf-8-sig')):
    v=money(r['Annual Revenue']); u=r['Source']; L.append((r['Company'],v,r['Snapshot Time'],'ARR','Lean AI leaderboard',u if u.startswith('http') else 'https://leanaileaderboard.com/'))
P=re.compile
HAND={}
exec(open('revhand.py').read()) if __import__('os').path.exists('revhand.py') else None
def find(n):
    if n in HAND: return HAND[n]
    c=[]
    for k in keys(n): c+=K.get(k,[])+K.get('@'+k,[])
    return list(dict.fromkeys(c))
if __name__=='__main__':
    seen=set()
    for x in L:
        if x[0] in seen: continue
        seen.add(x[0]); c=find(x[0])
        if x[0] in HAND: continue
        print(('?? ' if len(c)>1 else '-- ' if not c else 'ok ')+x[0],x[1],x[2],[(i,R[i][0],dom(R[i][1]),R[i][5],R[i][4][:45],nb[i]) for i in c][:6])
