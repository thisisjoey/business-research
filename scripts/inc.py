import re
from revlist import R,K,sq,india,nb,dom,keys
from tab import tables
f=lambda s:float(re.sub(r'[^\d.]','',s) or 0)
SW=[]
def rows():
    out={}
    for fn,y,u in (('inc25',2025,'https://inc42.com/features/fy25-financial-tracker-tracking-the-financial-performance-of-indian-startups/'),('inc26',2026,'https://inc42.com/features/fy26-financial-tracker-tracking-the-financial-performance-of-indian-startups/')):
        for r in tables('arr/%s.html'%fn)[0][1:]:
            n=r[0].replace('’s','').strip(); a,b=f(r[1]),f(r[2]); p=float(re.sub(r'[^\d.-]','',r[3]) or 0)
            if n in('FINO Payments Bank',): continue
            if n=='NoPaperForms': a,b,p=115.7,92.3,25
            up=(a/b-1)*100 if b else 0; dn=(b/a-1)*100 if a else 0
            if y==2026 and a<b and p>0 and abs(dn-p)<max(1.5,p*.05) and abs(-up-p)>1.5: a,b=b,a; SW.append(n)
            out[n]=(a,y,u) if n not in out or y>out[n][1] else out[n]
    return out
IH={'PB Fintech (Policybazaar)':'Policybazaar','PB Fintech':'Policybazaar','Honasa (Mamaearth)':'Mamaearth','NoPaperForms':'Meritto','PRISM':'OYO','LEAD Group':'LEAD School','Lead School':'LEAD School','Kissht':'Kissht','Physics Wallah':'Physics Wallah','PhysicsWallah':'Physics Wallah','OPEN':'Open','AceVector':'Snapdeal'}
def pick(n):
    n=IH.get(n,n); c=[]
    for k in keys(n): c+=K.get(k,[])+K.get('@'+k,[])
    c=list(dict.fromkeys(c)); ind=[i for i in c if R[i][7]==india or dom(R[i][1]).endswith('.in')]
    return ind or [i for i in c if R[i][7]<0 and nb[i]>=1],c
if __name__=='__main__':
    o=rows(); print('swapped',SW)
    for n,(a,y,u) in sorted(o.items()):
        c,al=pick(n)
        t='-- ' if not c else 'ok ' if len(c)==1 and sq(R[c[0]][0])==sq(n) else '?? '
        if t!='ok ': print(t+n,a,y,[(i,R[i][0],dom(R[i][1]),nb[i]) for i in (c or al)][:6])
