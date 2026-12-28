import warnings; warnings.filterwarnings('ignore')
from stack import *
S3=json.load(open('samples.json'))['second']; G3=load('lab3.txt')
DEV=[(k,G1[n]) for n,k in P1]+[(pos[S3[n]],G3[n]) for n in G3 if S3[n] in pos]
kd=np.array([k for k,_ in DEV]); kt=np.array([k for _,k in P2]); GT=[G2[n] for n,_ in P2]
P=np.load('P_ind.npy') 
Z=np.stack([M[x] for x in TK+SK],1); Z=(Z-Z.mean(0))/Z.std(0)
def feat(kind,lab,mode):
    KK=TK if kind==1 else SK; q=KK.index(lab); r=(RT if kind==1 else RE)[:,q]; own=np.stack([M[lab]/2,np.minimum(r,3)/1.5,(r>0)*1.],1)
    if mode=='own': return own
    return np.hstack([own*1.5,Z*.35,P*1.0])
def cv(kind,lab,mode,al,folds=8):
    A=feat(kind,lab,mode)[kd]; g=np.array([lab in G[kind] for _,G in DEV]); f=np.random.default_rng(3).permutation(len(g))%folds; pr=np.zeros(len(g))
    for x in range(folds):
        t=f!=x
        if g[t].sum()<2: continue
        m=LogisticRegression(alpha=al,max_iter=400); m.fit(A[t],g[t]); pr[~t]=m.predict_proba(A[~t])[:,1]
    return g,pr
if __name__=='__main__':
    tot={}
    for kind,KK in ((1,TK),(2,SK)):
        for lab in KK:
            g=np.array([lab in G[kind] for _,G in DEV]); row=[]
            z=M[lab][kd]; r=(RT if kind==1 else RE)[kd,KK.index(lab)]
            b=max((round(float(f1(g,(z/3+b*np.minimum(r,3)/3)>=th)[3]),2),b,round(float(th),2)) for b in (0,.5,1) for th in np.arange(-1.5,2.6,.25))
            for mode,al in (('own',.3),('all',1),('all',3)):
                _,pr=cv(kind,lab,mode,al); B=max((round(float(f1(g,pr>=t)[3]),2),t)+tuple(int(x) for x in f1(g,pr>=t)[:3]) for t in (.2,.25,.3,.35,.4,.45,.5)); row.append(B)
            print(lab,int(g.sum()),'simple(fit)',b,'| own',row[0],'| all1',row[1],'| all3',row[2])
    I=[(k,G) for k,G in DEV if G[0]]; o=np.argsort(-P[[k for k,_ in I]],1); print('industry dev',np.mean([IK[a[0]] in G[0] for a,(_,G) in zip(o,I)]),np.mean([IK[a[0]] in G[0] or IK[a[1]] in G[0] for a,(_,G) in zip(o,I)]),len(I))
