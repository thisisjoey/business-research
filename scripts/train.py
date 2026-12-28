import sys,time
from clf import *
z=np.load('rulev.npz'); RI,RS,RT,RE,RC=[z[k] for k in('RI','RS','RT','RE','RC')]; N=len(EI); X=E/np.linalg.norm(E,axis=1,keepdims=True)
O=[T[int(i)] for i in EI]
G1,G2=load('lab1.txt'),load('lab2.txt'); 
def rows(G): return [(n,pos[int(S[n])]) for n in G if int(S[n]) in pos]
P1,P2=rows(G1),rows(G2); hold=set(k for _,k in P1+P2)
# weak industry labels
yi=np.full(N,-1); w=np.zeros(N,np.float32)
YI=[yind(o) for o in O]
for k,o in enumerate(O):
    if k in hold: continue
    s=RS[k]; r=RI[k]; q=RC[k]
    if YI[k]: yi[k]=ii[YI[k]]; w[k]=1.5; continue
    tot=r+1.5*s+2.0*q; m=tot.argmax(); so=np.sort(tot)
    if tot[m]>=4 and so[-1]-so[-2]>=2 and (s[m]>0 or q[m]>0): yi[k]=m; w[k]=1 if so[-1]-so[-2]>=4 else .6
def feats(): return np.hstack([X*3,np.minimum(RI,6)/6,RS/4,RC,np.minimum(RT,5)/5])
XF=feats().astype(np.float32)
def ind_model(C=2.0,cap=1500,seed=0):
    rng=np.random.default_rng(seed); tr=[]
    for c in range(len(IK)):
        q=np.where(yi==c)[0]; tr+=list(rng.choice(q,min(cap,len(q)),replace=False))
    tr=np.array(tr); m=LogisticRegression(C=C,max_iter=300); m.fit(XF[tr],yi[tr],sample_weight=w[tr]); 
    P=np.zeros((N,len(IK)),np.float32); P[:,m.classes_]=m.predict_proba(XF); return P
def ind_score(P,rows,G):
    a=b=n=0
    for no,k in rows:
        g=G[no][0]
        if not g: continue
        n+=1; o=np.argsort(-P[k]); a+=IK[o[0]] in g; b+=IK[o[0]] in g or IK[o[1]] in g
    return a/n,b/n,n
if __name__=='__main__':
    t=time.time(); print('weak',(yi>=0).sum(),{IK[c]:int((yi==c).sum()) for c in range(len(IK))})
    rule=RI+1.5*RS+2*RC; print('rules only',ind_score(rule,P1,G1))
    P=ind_model(); print('model',ind_score(P,P1,G1),round(time.time()-t))
    np.save('P_ind.npy',P)
    rn=rule/np.maximum(rule.sum(1,keepdims=True),1)
    for a in (.2,.4,.6,1): print('blend',a,ind_score(P+a*rn,P1,G1))
    for no,k in P1:
        g=G1[no][0]; o=np.argsort(-P[k])
        if g and IK[o[0]] not in g: print(no,O[k]['name'],'| gold',g,'| got',IK[o[0]],round(float(P[k][o[0]]),2),IK[o[1]],round(float(P[k][o[1]]),2),'|',(O[k]['desc'] or O[k]['x'] or O[k]['yl'])[:110])
