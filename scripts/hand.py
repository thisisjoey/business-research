import pickle,json,re
from rules import IND,TYP,SEL
D=json.load(open('../data/directory.json'))['companies']; REV=pickle.load(open('rev/final.pkl','rb'))
I,T,S=[{a for a,_ in x} for x in(IND,TYP,SEL)]; ORD=[[a for a,_ in x] for x in(IND,TYP,SEL)]
H={}; bad=[]
for l in open('hand.txt'):
    l=l.strip()
    if not l: continue
    n,v=l.rsplit('=',1); a,b,c=v.split('|'); a=[x for x in a.split(',') if x]; b=[x for x in b.split(',') if x]; c=list(c)
    if set(a)-I or set(b)-T or set(c)-S or len(a)>2 or len(b)>4: bad.append(l)
    H[n.lower()]=[a,[x for x in ORD[1] if x in b],[x for x in ORD[2] if x in c]]
# only for the entries whose revenue was matched, so a namesake is never touched
HAND={i:H[D[i][0].lower()] for i in REV if D[i][0].lower() in H}
if __name__=='__main__':
    print('bad lines',bad); print(len(H),'names ->',len(HAND),'companies'); print('unused',[n for n in H if n not in {D[i][0].lower() for i in HAND}])
