# One tag record per company: English tagger, then the non-English tagger, then sector labels for companies with no text.
import pickle,json,re,collections
from rules import IND,TYP,SEL,SEC2
SITE='../data/'
D=json.load(open(SITE+'directory.json')); CO=D['companies']; SN=D['sectors']
T=pickle.load(open('text.pkl','rb')); R_,EI=pickle.load(open('tags_plain.pkl','rb')); F=pickle.load(open('tags_ml.pkl','rb')); REV=pickle.load(open('rev/final.pkl','rb'))
WALL=re.compile(r'prove that you are human|보안절차|verify(ing)? (that )?you are (a )?human|just a moment\.\.\.|checking your browser|attention required!|access denied|403 forbidden|enable javascript and cookies|pardon our interruption',re.I)
TAG=[None]*len(CO); how=collections.Counter()
for k,i in enumerate(EI):
    i=int(i); o=T[i]; t=F.get(k,R_[k]); body=(o['desc'] or o['yl'])
    if not body and WALL.search((o['t']+' '+o['x']+' '+o['a'][:200])): t=([],[],[]); how['blocked page']+=1
    TAG[i]=[list(map(str,x)) for x in t]
STY={'AI and machine learning':'ai','Crypto and web3':'chain'}; SSE={'Enterprise software':'b','Consumer':'c','Developer tools and infrastructure':'b'}
for i,r in enumerate(CO):
    t=TAG[i] or [[],[],[]]; sec=[SN[s] for s in r[6]]; bare=not any(t) and not r[4]
    if sec and not t[0]:
        g=[]
        for s in sec:
            c=SEC2.get(s)
            if c and c not in g: g.append(c)
        # "AI" and "Enterprise software" say little about the industry when another label is there
        g.sort(key=lambda c:c=='IT'); t[0]=g[:2]; how['industry from sector label']+=1
    if bare and sec:
        t[1]=[STY[s] for s in sec if s in STY]; t[2]=sorted({SSE[s] for s in sec if s in SSE})
    TAG[i]=t
from rules import YT
# "AI agents" needs a mention of agents (or a near word) somewhere, or YC's own tag.
MENTION=re.compile(r'\bagents?\b|agentic|agenten|agentes|digital (worker|employee|coworker)s?|\bai[- ](employee|worker|workforce|coworker|assistant|receptionist|sdr|analyst|engineer|marketer|teammate|associate|copilot|scientist)s?|voice (ai|bot)|copilot|chatbot|autonomous|エージェント|에이전트|智能体',re.I)
for i,t in enumerate(TAG):
    if 'agent' in t[1] and i<len(T) and T[i]:
        o=T[i]; txt=' '.join(str(o[k]) for k in('name','t','desc','x','yl','yo','a'))
        if not MENTION.search(txt) and not any('agent' in str(YT.get(y,'')) for y in o['yt']): t[1]=[x for x in t[1] if x!='agent']; how['agent tag dropped']+=1
# Descriptions that are only a blocked, parked or unfinished page say nothing about the company.
PLACE=re.compile(r'request has been blocked|checking your browser|page not found|website is for sale|(is|page|currently|\|) under (construction|development)|placeholder page',re.I)
for i,r in enumerate(CO):
    if r[4] and len(r)<=10 and PLACE.search(r[4]) and any(TAG[i]): TAG[i]=[[],[],[]]; how['placeholder page']+=1
from hand import HAND
import twins
for i,t in HAND.items(): TAG[i]=[list(x) for x in t]; how['by hand']+=1
# A blank entry takes the tags of the one other company with that name, when the name is distinctive enough.
base=[any(t) for t in TAG]
for k,v in twins.G.items():
    b=[i for i in v if not base[i]]; t=[i for i in v if base[i] and TAG[i][0]]
    if not b or not t or not set.intersection(*[set(TAG[i][0]) for i in t]): continue
    best=max(t,key=lambda i:(i in HAND,bool(CO[i][4]),len(TAG[i][1])))
    for x in b:
        c=twins.kind(CO[x][0]); same=any(twins.host(CO[x][1]) and twins.host(CO[x][1])==twins.host(CO[y][1]) for y in t); inv=any(twins.inv[x]&twins.inv[y] for y in t); land=any(CO[x][7]>=0 and CO[x][7]==CO[y][7] for y in t)
        if same or inv or c in('coined, 8+','several plain words') or (c=='coined, 5-7' and land): TAG[x]=[list(z) for z in TAG[best]]; how['same name']+=1
if __name__=='__main__':
    pickle.dump(TAG,open('tags_final.pkl','wb')); n=len(CO); IDX=dict(IND); TY=dict(TYP); SE=dict(SEL)
    print(how); 
    for j,l in enumerate(('industry','type','sells')): print(l,sum(1 for t in TAG if t[j]),round(sum(1 for t in TAG if t[j])/n,3))
    print('any',sum(1 for t in TAG if any(t))); 
    for j,N in enumerate((IDX,TY,SE)): c=collections.Counter(x for t in TAG for x in t[j]); print([(N[a],b) for a,b in c.most_common()])
    top=sorted(REV,key=lambda i:-REV[i][0])
    for i in top[:0]: t=TAG[i]; print(i,CO[i][0],REV[i][2],'|',','.join(t[0]),'|',','.join(t[1]),'|',''.join(t[2]))
