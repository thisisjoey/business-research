import pickle,re,numpy as np,time
from fastembed import TextEmbedding
from emb import txt
T=pickle.load(open('text.pkl','rb')); EI=np.load('emb_i.npy'); fo=[]
for k,i in enumerate(EI):
    o=T[int(i)]; s=(o['desc'] or o['x'] or o['yl'] or o['a'])[:300]
    if not s: continue
    na=sum(ord(c)>0x2ff for c in s)/len(s); e=len(re.findall(r'\b(the|and|for|with|your|to|of|is|we|our|in|that|from|by|on|a)\b',s,re.I)); f=len(re.findall(r'\b(de|la|le|les|des|et|der|die|und|das|für|mit|para|con|los|las|el|que|por|una|os|do|da|em|voor|het|een|og|och|di|il|per|pour|votre|vos|du)\b',s,re.I))
    if na>.3 or (f>e and f>=3): fo.append(k)
rng=np.random.default_rng(1); en=np.setdiff1d(np.arange(len(EI)),fo); tr=rng.choice(en,5000,replace=False); K=np.concatenate([fo,tr]); S=[txt(T[int(EI[k])])[:420] for k in K]; o=np.argsort([len(s) for s in S]); t=time.time()
m=TextEmbedding('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2',cache_dir='models',threads=4); E=np.zeros((len(S),384),np.float32)
for n,(k,v) in enumerate(zip(o,m.embed((S[k] for k in o),batch_size=64))): E[k]=v
np.savez('emb_ml.npz',E=E,K=K,nf=len(fo)); print('done',len(fo),len(K),round(time.time()-t))
