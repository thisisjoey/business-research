# Final revenue record per company: [low usd, high usd or None, as reported, year, when, kind, source, url]
import pickle,json,collections
C,BEST,w,inc,S=pickle.load(open('rev/best.pkl','rb')); F=pickle.load(open('rev/fd.pkl','rb'))
D=json.load(open('../data/directory.json'))['companies']
MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SYM={'USD':'$','INR':'₹','EUR':'€','GBP':'£','JPY':'¥','KRW':'₩','ILS':'₪','CNY':'CN¥','AUD':'A$','CAD':'C$','SGD':'S$','HKD':'HK$','BRL':'R$','NZD':'NZ$','TWD':'NT$'}
def short(v):
    for d,u in((1e12,'T'),(1e9,'B'),(1e6,'M'),(1e3,'K')):
        if v>=d*.9995:
            x=v/d; return (f'{x:,.0f}' if x>=100 else f'{x:,.1f}'.rstrip('0').rstrip('.') if x>=10 else f'{x:,.2f}'.rstrip('0').rstrip('.'))+u
    return f'{v:,.0f}'
def orig(cur,v):
    if cur=='INR':
        x=v/1e7; return '₹'+(f'{x:,.0f}' if x>=100 else f'{x:,.1f}'.rstrip('0').rstrip('.') if x>=1 else f'{x:,.2f}')+' Cr'
    return (SYM[cur] if cur in SYM else cur+' ')+short(v)
KIND={'annual revenue':'Annual revenue','ARR':'ARR','run-rate':'Run rate'}
OUT={}
for i,(usd,cur,v,y,m,k,p,src,url) in BEST.items():
    when=f'year to {MON[m-1]} {y}' if k=='annual revenue' and 1<=m<=11 else f'{MON[m-1]} {y}' if m and k!='annual revenue' else str(y)
    OUT[i]=[round(usd),round(usd),orig(cur,v),y,when,KIND[k],src,url]
# Form D gives only a range. Old filings say little about a company now, so 2016 on.
BAD={'groundswell','vested finance','trustlayer','prime meridian','struct','guesty','change healthcare','deepinvent','forcyte biotechnologies'}
LAB={(0,0):'No revenue',(1,1e6):'Under $1M',(1e6,5e6):'$1M to $5M',(5e6,25e6):'$5M to $25M',(25e6,1e8):'$25M to $100M',(1e8,None):'Over $100M'}
n=0
for i,(r,d,url,ent,g,s,why) in F.items():
    if i in OUT or d[:4]<'2016' or D[i][0].lower() in BAD: continue
    n+=1; OUT[i]=[int(r[0]),r[1] and int(r[1]),LAB[tuple(r)],int(d[:4]),f'{MON[int(d[5:7])-1]} {d[:4]}','Declared range','SEC Form D',url]
if __name__=='__main__':
    pickle.dump(OUT,open('rev/final.pkl','wb')); print(len(OUT),'with revenue;',n,'as a Form D range')
    print(collections.Counter(v[2].split()[0][:1] if v[5]!='Declared range' else 'range' for v in OUT.values()))
    print('years',sorted(collections.Counter(v[3] for v in OUT.values()).items()))
    import random; random.seed(2)
    for i in random.sample(sorted(OUT),22): print(i,D[i][0],OUT[i])
    print('odd urls',[(i,v[7]) for i,v in OUT.items() if not v[7].startswith('https://')][:5])
