import pickle,collections,re,json,random,sys
from revlist import R,D,nb,dom
F=pickle.load(open('rev/fdraw.pkl','rb')); sq=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
src=open('formd.py').read(); exec(src[src.index('SUF='):src.index('RNG=')]); exec(src[src.index('RNG='):src.index('F=collections')])
WORDS={w.strip().lower() for w in open('/usr/share/dict/words')}
cands=collections.defaultdict(list)
for k,cs in F.items():
    for i in KEY[k]:
        r=R[i]
        for cik,fs in cs.items():
            ys=[int(f[0][:4]) for f in fs]; inc=[int(f[5]) for f in fs if f[5].isdigit()]; s=0; why=[]
            if r[5] and inc:
                d=min(abs(r[5]-x) for x in inc)
                if d<=1: s+=2; why.append('founded')
                elif d>4: s-=3; why.append('founded far')
            elif r[5] and min(ys)<r[5]-1: s-=3; why.append('filed before founded')
            near=[y for y in inv[i] if any(abs(y-x)<=1 for x in ys)]
            if near: s+=2; why.append('round year')
            elif inv[i] and min(ys)>max(inv[i])+9: s-=1
            if len(k)>=9: s+=1
            if len(k)<5: s-=1
            if len(re.findall(r'[A-Za-z0-9]+',r[0]))==1 and k in WORDS: s-=1.5; why.append('word')
            if len(cs)>1: s-=1; why.append('several issuers')
            if len(KEY[k])>1: s-=.5
            g=collections.Counter(f[6] for f in fs).most_common(1)[0][0]
            cands[i].append((s,cik,fs,g,why))
if __name__=='__main__':
    c=collections.Counter(); 
    for i,v in cands.items(): c[max(x[0] for x in v)]+=1
    print(len(cands),sorted(c.items())); dec=sum(1 for i,v in cands.items() if any(f[1] in RNG for x in v for f in x[2])); print('with a declared range',dec)
    print('have founded',sum(1 for i in cands if R[i][5]),'have inv year',sum(1 for i in cands if inv[i]))
