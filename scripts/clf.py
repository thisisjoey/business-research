import pickle,re,numpy as np,collections,sys,json,time
from rules import *
from ev import load
from sklearn.linear_model import LogisticRegression
T=pickle.load(open('text.pkl','rb')); S=json.load(open('samples.json'))['first']
E=np.load('emb.npy'); EI=np.load('emb_i.npy'); pos={int(i):k for k,i in enumerate(EI)}
IK=[a for a,_ in IND]; TK=[a for a,_ in TYP]; SK=[a for a,_ in SEL]; ii={k:n for n,k in enumerate(IK)}
def parts(o):
    d=max([o['desc'],o['x'],o['idd']],key=len); return o['name'],o['t'],o['desc']+' '+(o['x'] if o['x'] not in o['desc'] else '')+' '+o['idd'],o['yl'] or '',o['a']+' '+o['z']
def cnt(rx,s,cap=3): return min(cap,len(rx.findall(s))) if s else 0
def rulevec(o):
    n,t,d,l,a=parts(o); a=a[:900]; l=l[:900]; d=d[:700]; t=t[:200]
    ind=np.array([(1.5*cnt(R_IND[k],n,1)+1.5*cnt(R_IND[k],t,2)+1.5*cnt(R_IND[k],d)+.6*cnt(R_IND[k],l,4)+.35*cnt(R_IND[k],a,4)) if k in R_IND else 0 for k in IK],np.float32)
    st=np.array([(2*bool(S_IND[k].search(n+' . '+t))+2*bool(S_IND[k].search(d[:300]))+.5*bool(S_IND[k].search(l))) if k in S_IND else 0 for k in IK],np.float32)
    ty=np.array([(1.2*cnt(R_TYP[k],n+' . '+t,2)+1.2*cnt(R_TYP[k],d)+.5*cnt(R_TYP[k],l,3)+.35*cnt(R_TYP[k],a,3)) if k in R_TYP else (1.2*cnt(AIW,n+' . '+t,2)+1.2*cnt(AIW,d)+.5*cnt(AIW,l,3)+.3*cnt(AIW,a,3)) if k=='ai' else 0 for k in TK],np.float32)
    se=np.array([1.2*cnt(R_SEL[k],t,2)+1.2*cnt(R_SEL[k],d)+.5*cnt(R_SEL[k],l,3)+.35*cnt(R_SEL[k],a,3) for k in SK],np.float32)
    sec=np.zeros(len(IK),np.float32)
    for q in set(SEC2.get(s) for s in o['sec'])-{None}: sec[ii[q]]=1
    return ind,st,ty,se,sec
def one(i): return rulevec(T[i])
if __name__=='__main__':
    import multiprocessing as mp
    t0=time.time(); [one(int(i)) for i in EI[:200]]; print('200 in',time.time()-t0,flush=True)
    with mp.get_context('fork').Pool(7) as p: V=p.map(one,[int(i) for i in EI],chunksize=300)
    RI,RS,RT,RE,RC=[np.array([v[k] for v in V]) for k in range(5)]
    np.savez('rulev.npz',RI=RI,RS=RS,RT=RT,RE=RE,RC=RC); print(round(time.time()-t0),RI.shape)
