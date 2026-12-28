import json,csv,io,pickle,collections,sys
from rules import IND,TYP,SEL
SITE='../data/'; raw=open(SITE+'directory.json',encoding='utf-8').read(); D=json.loads(raw)
dump=lambda d: json.dumps(d,ensure_ascii=False,separators=(',',':'))
NEW=('industries','types','sells','revenueKinds','revenueSources','about','revenue')
for k in NEW: D.pop(k,None)
CO=D['companies']; TAG=pickle.load(open('tags_final.pkl','rb')); REV=pickle.load(open('rev/final.pkl','rb')); assert len(TAG)==len(CO)
P=[{a:n for n,(a,_) in enumerate(x)} for x in(IND,TYP,SEL)]; N=[[b for _,b in x] for x in(IND,TYP,SEL)]
KIND=['Annual revenue','ARR','Run rate','Declared range']; SRC=[a for a,_ in collections.Counter(v[6] for v in REV.values()).most_common()]
D['industries'],D['types'],D['sells']=N; D['revenueKinds']=KIND; D['revenueSources']=SRC
D['about']=[[[P[j][x] for x in t[j]] for j in range(3)] for t in TAG]
D['revenue']={str(i):[lo,hi,said,y,when,KIND.index(k),SRC.index(s),u] for i,(lo,hi,said,y,when,k,s,u) in sorted(REV.items())}
COLS=['Industry','Business type','Sells to','Revenue in USD','Revenue as reported','Revenue type','Revenue year','Revenue period','Revenue source','Revenue source link']
def extra(i):
    t=TAG[i]; g=['; '.join(N[j][P[j][x]] for x in t[j]) or 'No data' for j in range(3)]; r=REV.get(i)
    return g+(['' if r[5]=='Declared range' else r[0],r[2],r[5],r[3],r[4],r[6],r[7]] if r else ['','No data','','','','',''])
def table(name,index,keep=None):
    t=open(SITE+name,encoding='utf-8-sig',newline='').read(); rows=list(csv.reader(io.StringIO(t))); h=rows[0]; n=h.index(COLS[0]) if COLS[0] in h else len(h)
    out=io.StringIO(newline=''); w=csv.writer(out,lineterminator='\r\n' if '\r\n' in t[:5000] else '\n'); w.writerow(h[:n]+COLS); miss=0
    for k,r in enumerate(rows[1:]):
        i=index(k,dict(zip(h,r))); miss+=i is None; w.writerow(r[:n]+(extra(i) if i is not None else ['No data']*3+['','No data']+['']*5))
    s=out.getvalue()
    # the old columns must come back byte for byte
    b=io.StringIO(newline=''); q=csv.writer(b,lineterminator='\r\n' if '\r\n' in t[:5000] else '\n'); q.writerows([r[:n] for r in rows]); same=(b.getvalue()==t) if n==len(h) else 'rerun'
    return s,len(rows)-1,miss,same
byurl={r[2]:i for i,r in enumerate(CO) if r[2]}; names=collections.defaultdict(list)
fix=lambda v:"'"+v if v[:1] in '=+-@' and v else v
for i,r in enumerate(CO): names[(fix(r[0]),r[1])].append(i)
def order(k,row): assert row['Name']==fix(CO[k][0]),(k,row['Name'],CO[k][0]); return k
funds={f['name']:f['id'] for f in json.load(open(SITE+'funds.json'))}; mem={f:set(v[0]) for f,v in D['funds'].items()}
def fund(k,row):
    c=names.get((row['Company'],row['Company website']),[]); m=[i for i in c if i in mem.get(funds.get(row['Investor']),())]
    return (m or c or [None])[0]
def yc(k,row):
    c=byurl.get(row['YC page']); return c if c is not None else (names.get((row['Name'],row['Website'])) or [None])[0]
R={n:table(n,f) for n,f in(('all-companies.csv',order),('fund-companies.csv',fund),('yc-companies.csv',yc))}
old=json.loads(raw); [old.pop(k,None) for k in NEW]; print('json style kept',dump(json.loads(raw))==raw.rstrip('\n'),'old data unchanged',all(D[k]==old[k] for k in old))
for n,(s,a,b,c) in R.items(): print(n,'rows',a,'not matched',b,'old columns identical',c,'size',round(len(s.encode())/1e6,1),'MB')
if 'write' in sys.argv:
    open(SITE+'directory.json','w',encoding='utf-8').write(dump(D)+('\n' if raw.endswith('\n') else ''))
    for n,(s,*_) in R.items(): open(SITE+n,'w',encoding='utf-8-sig',newline='').write(s)
    print('written')
