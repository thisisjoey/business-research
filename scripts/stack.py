import warnings; warnings.filterwarnings('ignore')
from train import *
def getP():
    rng=np.random.default_rng(0); tr=np.concatenate([rng.permutation(np.where(yi==c)[0])[:1200] for c in range(len(IK))]); XX=(X*3).astype(np.float32)
    m=LogisticRegression(alpha=1/.3,max_iter=200); m.fit(XX[tr],yi[tr],sample_weight=w[tr]); P=np.zeros((N,len(IK)),np.float32); P[:,m.classes_]=m.predict_proba(XX)
    r=RI+1.5*RS+2*RC; Q=P+.4*r/np.maximum(r.sum(1,keepdims=True),1); return Q/Q.sum(1,keepdims=True)
M={}
for p in '1234':
    z=np.load(f'multi{p}.npz'); M.update({k:z[k] for k in z.files})
def F(kind,lab,P):
    q=(TK if kind==1 else SK).index(lab); r=(RT if kind==1 else RE)[:,q]
    base=[M[lab]/3,np.minimum(r,3)]
    if lab in('saas','b','c','app','ai','svc','ecom','mkt'):  # context from related labels
        base+=[M[x]/6 for x in('saas','b','c','app','hw','drug','brand') if x!=lab]
    return np.stack(base,1)
def f1(g,p): 
    tp=(g&p).sum(); fp=(p&~g).sum(); fn=(g&~p).sum(); return tp,fp,fn,2*tp/max(1,2*tp+fp+fn)
if __name__=='__main__':
    P=getP(); np.save('P_ind.npy',P)
    ks=np.array([k for _,k in P1]); 
    for kind,KK in ((1,TK),(2,SK)):
        TPs=np.zeros(3)
        for lab in KK:
            g=np.array([lab in G1[no][kind] for no,_ in P1]); 
            z=M[lab][ks]; r=(RT if kind==1 else RE)[ks,KK.index(lab)]
            best=[(round(f1(g,(z/3+b*np.minimum(r,3)/3)>=th)[3],2),b,round(th,2)) for b in (0,.5,1) for th in np.arange(-1.5,2.6,.25)]; b=max(best)
            s=''
            if g.sum()>=14:
                A=F(kind,lab,P)[ks]; pr=np.zeros(len(g)); fold=np.arange(len(g))%6
                for f in range(6):
                    m=LogisticRegression(alpha=1/.3,max_iter=500); m.fit(A[fold!=f],g[fold!=f]); pr[fold==f]=m.predict_proba(A[fold==f])[:,1]
                s=str([(t,)+tuple(int(x) for x in f1(g,pr>=t)[:3])+(round(f1(g,pr>=t)[3],2),) for t in (.3,.4,.5)])
            print(lab,int(g.sum()),'simple',b,f1(g,(z/3+b[1]*np.minimum(r,3)/3)>=b[2])[:3],'| stack cv',s)
