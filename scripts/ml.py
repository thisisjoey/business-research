# Tags for companies whose own text is not in English: models trained on the multilingual vectors of English companies.
import warnings; warnings.filterwarnings('ignore')
import pickle,numpy as np,random,sys
from sklearn.linear_model import LogisticRegression
from rules import IND,TYP,SEL,SEC2
T=pickle.load(open('text.pkl','rb')); R_,EI=pickle.load(open('tags_plain.pkl','rb')); z=np.load('emb_ml.npz'); E,K,nf=z['E'],z['K'],int(z['nf'])
E=E/np.linalg.norm(E,axis=1,keepdims=True); fo,en=K[:nf],K[nf:]; Ef,Ee=E[:nf],E[nf:]; ho=np.arange(len(en))%5==0
IK=[a for a,_ in IND]; TK=[a for a,_ in TYP]; SK=[a for a,_ in SEL]
y=np.array([(R_[k][0] or ['-'])[0] for k in en]); ok=y!='-'
def ind(tr): return LogisticRegression(C=8,max_iter=600,class_weight='balanced').fit(Ee[tr],y[tr])
m=ind(ok&~ho); P=m.predict_proba(Ee[ho&ok]); top=m.classes_[P.argmax(1)]; g=[R_[k][0] for k in en[ho&ok]]
c=P.max(1); 
for th in(0,.2,.3,.4): print('industry floor',th,'kept',round((c>=th).mean(),2),'agrees with the English tagger',round(np.mean([a in b for a,b,x in zip(top,g,c) if x>=th]),3))
m=ind(ok); PF=m.predict_proba(Ef); IN=[(m.classes_[p.argmax()],p.max()) for p in PF]
out={}; TH={}
for kind,KK in((1,TK),(2,SK)):
    tp=fp=fn=0
    for lab in KK:
        Y=np.array([lab in R_[k][kind] for k in en]); 
        if Y.sum()<25: continue
        q=LogisticRegression(C=4,max_iter=400).fit(Ee[~ho],Y[~ho]).predict_proba(Ee[ho])[:,1]; h=Y[ho]; best=(0,.5)
        for th in np.arange(.25,.8,.05):
            a=(q>=th); t=(a&h).sum(); pr=t/max(a.sum(),1); rc=t/max(h.sum(),1); f=1.25*pr*rc/max(.25*pr+rc,1e-9)
            if f>best[0]: best=(f,th,pr,rc,t,a.sum(),h.sum())
        if best[0]<.45 or best[2]<.55: continue
        TH[lab]=best[1]; tp+=best[4]; fp+=best[5]-best[4]; fn+=best[6]-best[4]
        out[lab]=LogisticRegression(C=4,max_iter=400).fit(Ee,Y).predict_proba(Ef)[:,1]>=best[1]
    print('types' if kind==1 else 'sells','agreement: precision',round(tp/(tp+fp),3),'recall',round(tp/(tp+fn),3),[x for x in KK if x in TH])
import re
PARKF=re.compile(r'域名.{0,10}(转让|出售|待售)|(购买|購買).{0,6}域名|このドメイン(は|を)|お名前\.com|Domain (steht|ist) (zum|zu) verk|dominio .{0,24}(in vendita|en venta|à venda)|domaine .{0,24}à vendre|домен .{0,24}(прода|припаркован)|도메인.{0,8}(판매|만료)|棋牌|娱乐城|博彩|彩票|赌场|六合彩|乐鱼|华体会|皇冠体育|开云(体育|app)|成人视频|オンラインカジノ|nhà cái|bandar|situs judi',re.I)
parked=[]
F={}
for n,k in enumerate(fo):
    i=int(EI[k]); old=R_[k]; o=T[i]
    if not any(old) and not o['sec'] and not o['desc'] and not o['yl']: F[int(k)]=old; continue   # parked or spam site
    if not o['desc'] and not o['yl'] and PARKF.search(o['t']+' '+o['x']+' '+o['a'][:300]): F[int(k)]=([],[],[]); parked.append(o['name']); continue
    sec=[SEC2[s] for s in o['sec'] if SEC2.get(s)] if o['sec'] and isinstance(o['sec'][0],str) else []
    a,p=IN[n]; i1=[str(a)] if p>=.3 else []
    if sec and a not in sec and p<.6: i1=sec[:1]
    if not i1: i1=sec[:1] or old[0][:1]
    t=[x for x in TK if x in TH and out[x][n]]; t+= [x for x in old[1] if x in('saas','ai','agent','chain','robot','game') and x not in t]
    s=[x for x in SK if x in TH and out[x][n]]
    F[int(k)]=(i1,[x for x in TK if x in t][:4],s)
pickle.dump(F,open('tags_ml.pkl','wb')); print(len(F),'non-English; industry',sum(1 for v in F.values() if v[0]),'type',sum(1 for v in F.values() if v[1]),'sells',sum(1 for v in F.values() if v[2]))
print('parked or spam',len(parked),parked[:40]); random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
for k in random.sample(sorted(F),40): o=T[int(EI[k])]; print(o['name'],'|',(o['desc'] or o['x'] or o['yl'] or o['a'])[:120].replace('\n',' '),'|',o['sec'],'=>',F[k],'was',R_[k])
