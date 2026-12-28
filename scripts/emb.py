import pickle,re,sys,numpy as np,time
from fastembed import TextEmbedding
T=pickle.load(open('text.pkl','rb'))
def txt(o):
    p=[o['name']]
    if o['t'] and o['t'].lower()!=o['name'].lower(): p.append(o['t'][:110])
    ds=max([o['desc'],o['x'],o['idd']],key=len); p.append(ds[:330])
    if o['yl']: p.append(o['yl'][:350])
    elif len(ds)<140 and o['a']: p.append(re.sub(r'\s*\|\s*',' ',o['a'])[:380])
    return '. '.join(x.strip(' .') for x in p if x)
if __name__=='__main__':
    L=[o for o in T if o['desc'] or o['x'] or o['a'] or o['yl'] or o['idd'] or o['t']]; S=[txt(o) for o in L]; order=np.argsort([len(s) for s in S]); t=time.time(); print(len(S),flush=True)
    m=TextEmbedding('BAAI/bge-small-en-v1.5',cache_dir='models',threads=6); E=np.zeros((len(S),384),np.float32)
    for n,(k,v) in enumerate(zip(order,m.embed((S[k] for k in order),batch_size=64))):
        E[k]=v
        if n%4000==0: print(n,round(time.time()-t),flush=True)
    np.save('emb.npy',E); np.save('emb_i.npy',np.array([o['i'] for o in L])); print('done',round(time.time()-t))
