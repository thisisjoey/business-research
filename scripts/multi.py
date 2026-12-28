import warnings; warnings.filterwarnings('ignore')
from train import *
import sys
rng=np.random.default_rng(0); XX=(X*3).astype(np.float32)
def fit(y,wt=None,C=.3,neg=4000,pos_=3000):
    a=np.where(y==1)[0]; b=np.where(y==0)[0]; a=rng.permutation(a)[:pos_]; b=rng.permutation(b)[:max(neg,2*len(a))]; q=np.concatenate([a,b]); m=LogisticRegression(alpha=1/C,max_iter=200,class_weight='balanced'); m.fit(XX[q],y[q]); return m.decision_function(XX)
HM=np.zeros(N,bool); HM[list(hold)]=True
YT_=[set(YT.get(t) for t in o['yt'])-{None} for o in O]
def lab_t(q,lab):
    r=RT[:,q]; y=np.full(N,-1); y[r==0]=0; y[r>=(1.5 if lab in('saas','ai') else 1.2)]=1
    for k,s in enumerate(YT_):
        if lab in s: y[k]=1
    y[HM]=-1; return y
def lab_s(q):
    r=RE[:,q]; y=np.full(N,-1); y[r==0]=0; y[r>=1.2]=1; y[HM]=-1; return y
if __name__=='__main__':
    part=sys.argv[1]; t=time.time(); out={}
    KK=TK[:9] if part=='1' else TK[9:18] if part=='2' else TK[18:] if part=='3' else SK
    for lab in KK:
        q=(SK if part=='4' else TK).index(lab); y=lab_s(q) if part=='4' else lab_t(q,lab); out[lab]=fit(y)
    np.savez(f'multi{part}.npz',**out); print(part,round(time.time()-t))
