import pickle,json,re,collections,random
from urllib.parse import urlparse
D=json.load(open('../data/directory.json')); CO=D['companies']; TAG=pickle.load(open('tags_final.pkl','rb')) if __name__=='__main__' else None
W=set(w.strip().lower() for w in open('/usr/share/dict/words'))
key=lambda n: re.sub(r'[^a-z0-9]','',re.sub(r'\b(inc|ltd|llc|corp|limited|pvt|private|the|gmbh|labs?|technologies|technology)\b\.?','',n.lower()))
def host(u):
    try: h=urlparse(u).hostname or ''
    except: h=''
    return re.sub(r'^www\d?\.','',h.lower())
inv=collections.defaultdict(set)
for f,(ids,*_) in D['funds'].items():
    for i in ids: inv[i].add(f)
G=collections.defaultdict(list)
for i,r in enumerate(CO): G[key(r[0])].append(i)
def kind(n):
    k=key(n); w=[x for x in re.findall(r'[a-z0-9]+',n.lower())]
    if len(k)<5: return 'short'
    if k in W or k.rstrip('s') in W: return 'dictionary word'
    if len(w)>=2 and all(x in W for x in w): return 'several plain words'
    return 'coined, 5-7' if len(k)<8 else 'coined, 8+'
if __name__=='__main__':
    st=collections.defaultdict(lambda:[0,0,0,0])
    for k,v in G.items():
        t=[i for i in v if any(TAG[i]) and TAG[i][0]]; b=[i for i in v if not any(TAG[i])]
        c=kind(CO[v[0]][0])
        if b and t: st[c][2]+=len(b); st[c][3]+=sum(1 for x in b if CO[x][7]>=0 and any(CO[x][7]==CO[y][7] for y in t))
        for a in range(len(t)):
            for z in range(a+1,len(t)):
                x,y=t[a],t[z]
                if host(CO[x][1])==host(CO[y][1]) and host(CO[x][1]): continue
                if inv[x]&inv[y]: continue
                st[c][1]+=1; st[c][0]+=bool(set(TAG[x][0])&set(TAG[y][0]))
    for c,v in st.items(): print(c,'| tagged pairs, different site: share an industry',v[0],'/',v[1],round(v[0]/max(v[1],1),2),'| blanks that could be filled',v[2],'same country',v[3])
    random.seed(3); b=[i for i,t in enumerate(TAG) if not any(t) and kind(CO[i][0]).startswith('coined') and any(TAG[j][0] for j in G[key(CO[i][0])])]
    for i in random.sample(b,25):
        j=[j for j in G[key(CO[i][0])] if TAG[j][0]]; print(CO[i][0],CO[i][1],sorted(inv[i])[:3],'<-',[(CO[x][0],CO[x][1],sorted(inv[x])[:3],TAG[x][0]) for x in j][:2])
