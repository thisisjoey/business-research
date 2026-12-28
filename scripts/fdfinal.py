import pickle,collections,re,json,random,sys
from fdmatch import *
Rt,EI=pickle.load(open('tags_plain.pkl','rb')); TG={int(i):t for i,t in zip(EI,Rt)}
OKG={'Biotechnology':'BI HC AG FB','Pharmaceuticals':'BI HC','Other Health Care':'HC BI SE CS','Hospitals and Physicians':'HC','Health Insurance':'HC FI','Insurance':'FI','Commercial Banking':'FI','Investment Banking':'FI','Other Banking and Financial Services':'FI CR IT','Restaurants':'FB CS TR','Agriculture':'AG FB BI','Construction':'RC MF','Commercial':'RC','Other Real Estate':'RC FI','Telecommunications':'TE IT EL ME','Manufacturing':'MF EL CG FB EN TL AD HC BI CS','Retailing':'RE CG FB CS ME','Other Energy':'EN MF TL','Energy Conservation':'EN MF RC','Electric Utilities':'EN','Environmental Services':'EN MF AG','Coal Mining':'EN','Lodging and Conventions':'TR RC','Tourism and Travel Services':'TR','Other Travel':'TR TL','Airlines and Airports':'TL TR AD','Investing':'FI CR RC'}
def finalscore(i,s,g):
    t=TG.get(i,([],[],[]))[0]
    if g in OKG and t: s+= (1.5 if any(x in OKG[g].split() for x in t) else -2)
    elif g in('Other Technology','Computers') and t: s+= .5 if any(x in 'IT SE MK HR FI CR ED ME LG RE TL TE HC EL'.split() for x in t) else -.5
    return s
sel={}
for i,v in cands.items():
    v=[(finalscore(i,s,g),cik,fs,g,w) for s,cik,fs,g,w in v]; v.sort(key=lambda x:-x[0]); b=v[0]
    if len(v)>1 and v[1][0]>b[0]-1: continue   # two equally likely issuers
    sel[i]=b
byc=collections.defaultdict(list)
for i,b in sel.items(): byc[b[1]].append((b[0],i))
OUT={}
for i,b in sel.items():
    s,cik,fs,g,w=b
    k=base(R[i][0]); strong=any(x in w for x in('founded','round year')); two=len(re.findall(r'[A-Za-z0-9]+',R[i][0]))
    if s<2 and not (s>=1.5 and len(k)>=9 and 'several issuers' not in w and 'founded far' not in w and 'filed before founded' not in w): continue
    if not strong and R[i][5]==0 and k in('primemeridian',): continue
    if any(x>s for x,j in byc[cik] if j!=i): continue
    d=sorted((f for f in fs if f[1] in RNG),key=lambda f:f[0])
    if d: OUT[i]=(RNG[d[-1][1]],d[-1][0],d[-1][7],d[-1][2],g,s,w)
if __name__=='__main__':
    print(len(OUT),collections.Counter(o[1][:4] for o in OUT.values()),collections.Counter(str(o[0]) for o in OUT.values()))
    pickle.dump(OUT,open('rev/fd.pkl','wb')); random.seed(4)
    for i in random.sample(sorted(j for j in OUT if OUT[j][5]<2),min(45,sum(1 for j in OUT if OUT[j][5]<2))):
        o=OUT[i]; f=[x for x in sel[i][2]][-1]; print(round(o[5],1),'|',R[i][0],dom(R[i][1]),R[i][5],sorted(inv[i]),TG.get(i,[''])[0],'|',(R[i][4] or '')[:55],'||',o[3],f[3],f[4],'inc',f[5],o[4],o[1],o[0],o[6])
