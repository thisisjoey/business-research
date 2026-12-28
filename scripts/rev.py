import json,re,collections,html,pickle,os
from revlist import R,D,K,L,find,sq,india,nb,dom,keys,money
import inc
O='crawl/'
FX=json.load(open('rates.json')); FX=FX.get('rates',FX); FX['USD']=1
FX.setdefault('TWD',31.5)
DOM=collections.defaultdict(list)
HOSTS={'linkedin.com','facebook.com','apps.apple.com','play.google.com','sites.google.com','google.com','twitter.com','x.com','instagram.com','youtube.com','medium.com','github.com','linktr.ee','crunchbase.com','notion.so','angel.co','wixsite.com','bit.ly','en.wikipedia.org','web.archive.org','amazon.com','t.me'}
for i,r in enumerate(R):
    d=dom(r[1])
    if d and d not in HOSTS: DOM[d].append(i)
C=collections.defaultdict(list)  # i -> [(usd, cur, val, year, month, kind, prio, source, url)]
def add(i,cur,val,y,m,kind,prio,src,url):
    if cur not in FX or not val or val<=0 or not y or val/FX[cur]<1000: return
    C[i].append((val/FX[cur],cur,val,y,m,kind,prio,src,url))
MON={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
stat=collections.Counter()

OKN={39803}|{i for i,r in enumerate(R) if re.search(r'FLEETCOR|MEDNAX|Healthsouth|Phillips-Van Heusen|WebEx|Select Comfort|Transaction Sys|Idea Cellular|ICICI Pru|GoodRx|Capstone Turbine|Lending Club|^Huanju|^Instacart|^Amd$|^Ibm$|^Ppg$|^Att$|^F5$|^Vfc$|^APEI$|^DBV$|Thewaltdisney|^Relxtech|^Pure Storage|^Outbrain|Fortis|^BATS$x',r[0])}
def corp(i,*ents):
    n=nk(R[i][0]) or sq(R[i][0]); d=dom(R[i][1]).split('.')[0].replace('-','')
    if i in OKN or not n: return True
    for z in [d]+[nk(e) or sq(e) for e in ents if e]:
        if z and (z==n or (min(len(z),len(n))>=3 and (z.startswith(n) or n.startswith(z))) or (len(n)>=5 and n in z) or (len(z)>=5 and z in n)): return True
    return False
DROP={'octopusinvestments.com','mhi.com','oculus.com','ennoblecare.com','improbable.io','keep.com','jimdo.com','weebly.com','getir.com','awaytravel.com','ashianahousing.com'}
DROPI={i for i,r in enumerate(R) if r[0] in('Chevron Technology Ventures','bp Ventures','Cookpad (previously Shahiya)','Oxy Low Carbon Ventures','Buzzi Unicem USA','Lundbeck Seattle BioPharmaceuticals, Inc.','Ticketmaster','Wonder Dynamics','ConteXtream')}
# 1 SEC filings
F={}
for tag in ('Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','RevenueFromContractWithCustomerIncludingAssessedTax','RevenuesNetOfInterestExpense'):
    for y in (2023,2024,2025,2026):
        try: j=json.load(open(f'sec/{tag}-{y}.json'))
        except Exception: continue
        for x in j['data']:
            c=x['cik']; e=x['end']; o=F.setdefault(c,{'n':x['entityName'],'y':{}}); 
            if tag=='RevenuesNetOfInterestExpense' and e in o['y']: continue
            o['y'][e]=max(o['y'].get(e,0),x['val'])
CIK=json.load(open('rev/cik.json')); link=collections.defaultdict(set)
suf=r'\b(inc|incorporated|corp|corporation|co|company|ltd|limited|plc|llc|holdings?|group|n\.?v|s\.?a|ag|se|lp|the|class a|international|technologies|technology|therapeutics|pharmaceuticals|systems|labs?|software|global|com|de|new)\b'
nk=lambda s:sq(re.sub(suf,'',re.sub(r'/.*?/|\(.*?\)|[.,]',' ',s.lower())))
for c,ds in CIK.items():
    for d in ds:
        for i in DOM.get(d,[]): link[int(c)].add(i)
byname=collections.defaultdict(list); full=collections.defaultdict(list)
pub=next(i for i,s in enumerate(D['standings']) if s[0]=='Public')
for i,r in enumerate(R):
    if any(s[0]==pub for s in r[8]): full[sq(re.sub(r'[.,]','',r[0]))].append(i)
f1=lambda s:sq(re.sub(r'\b(inc|incorporated|corp|corporation|co|company|ltd|limited|plc|llc|holdings?|group|the)\b','',re.sub(r'/.*?/|\(.*?\)|[.,]',' ',s.lower())))
seced=set()
for c,o in F.items():
    for k in {f1(o['n']),sq(o['n'])}:
        for i in full.get(k,[]):
            if len(k)>=4: link[c].add(i)
SECN={}; skipped=[]
for c,ii in link.items():
    if c not in F: continue
    e=max(F[c]['y']); v=F[c]['y'][e]
    for i in ii:
        if not corp(i,F[c]['n']) or i in DROPI: skipped.append((R[i][0],dom(R[i][1]),F[c]['n'])); continue
        add(i,'USD',v,int(e[:4]),int(e[5:7]),'annual revenue',0,'SEC filing',f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c}&type=10-K'); SECN[i]=F[c]['n']; stat['sec']+=1
# 2 Wikipedia infobox
W=json.load(open(O+'meta/wiki.json')); WT=json.load(open(O+'meta/wiki_titles.json'))
SC={'trillion':1e12,'tn':1e12,'billion':1e9,'bn':1e9,'b':1e9,'million':1e6,'mn':1e6,'mil':1e6,'m':1e6,'crore':1e7,'crores':1e7,'cr':1e7,'c':1e7,'lakh crore':1e12,'lakhcrore':1e12,'lakh':1e5,'l':1e5,'thousand':1e3,'k':1e3,'t':1e12,'lc':1e12}
CUR=[(r'NZ\$|NZD','NZD'),(r'(?<![A-Za-z])A\$|AU\$|AUD','AUD'),(r'(?<![A-Za-z])C\$|CA\$|CAD','CAD'),(r'HK\$|HKD|Hong Kong','HKD'),(r'(?<![A-Za-z])S\$|SGD','SGD'),(r'(?<![A-Za-z])R\$|BRL|Brazilian','BRL'),(r'NT\$|TWD','TWD'),(r'US\s*\$|USD|(?<![A-Za-z])\$|United States dollar','USD'),(r'€|EUR\b|euro','EUR'),(r'£|GBP|Pound','GBP'),(r'₹|INR|Rs|rupee|crore','INR'),(r'CN¥|CNY|CHN|RMB|yuan|renminbi','CNY'),(r'JP¥|JPY|JPN|yen|(?<![A-Za-z])¥','JPY'),(r'₩|KRW|won\b','KRW'),(r'SEK','SEK'),(r'NOK','NOK'),(r'DKK','DKK'),(r'CHF','CHF'),(r'ILS|₪|NIS','ILS'),(r'ZAR','ZAR'),(r'MXN','MXN'),(r'PLN|zł','PLN'),(r'IDR|Rp','IDR')]
def wparse(s,yr):
    s=html.unescape(s).replace('\xa0',' ').replace('&nbsp;',' ').replace('{{nbsp}}',' ').replace('{{nbs}}',' ')
    s=re.sub(r'<ref[^>]*/>|<ref.*?(</ref>|$)|<!--.*?-->|\[\[File:[^\]]*\]\]','',s,flags=re.S); s=re.sub(r'\|\s*\w+\s*=.*$','',s) if re.match(r'^\s*\|',s) else s
    s=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',s); s=re.sub(r'</?\w+[^>]*>',' ',s)
    s=re.sub(r"\|\s*(link|lk|cursign|to|class|round|sigfig)\s*=\s*[^|}]*",'',s); s=re.sub(r"''+",'',s)
    m=re.search(r'\{\{\s*INR\s?[Cc]onvert\s*\|\s*([\d,.]+)\s*(?:\|\s*(\w+))?(?:\|\s*year\s*=\s*(\d{4}))?',s)
    if m: v,u,cur,e=m[1],(m[2] or '').lower(),'INR',m.end(); y=m[3]
    else:
        m=re.search(r'\{\{\s*FX[Cc]onvert\s*\|\s*(\w+)\s*\|\s*([\d,.]+)\s*(?:\|\s*(\w+))?(?:\|\s*year\s*=\s*(\d{4}))?',s)
        if m: v,u,cur,e,y=m[2],(m[3] or '').lower(),{'CHN':'CNY','JPN':'JPY','KOR':'KRW','IND':'INR','GBR':'GBP','EUR':'EUR','BRA':'BRL','CAN':'CAD','AUS':'AUD','ISR':'ILS','SWE':'SEK','EUZ':'EUR','DEU':'EUR'}.get(m[1].upper()),m.end(),m[4]
        else:
            m=re.search(r'([\d][\d,.]*)(?:\|[A-Z]{3})?\s*[|}\s\[\]]*(?:1,000,000\|)?(trillion|billion|million|crores?|lakh crore|lakh|thousand|bn|mn|cr|mil|[bmkt]\b)?',re.sub(r'\b(FY|Q\d)?\s*(19|20)\d\d\b(?![\d,.])',lambda k:'#'*len(k[0]),s),re.I)
            if not m: return
            v,u,e,y=m[1],(m[2] or '').lower(),m.end(),None; w=s[max(0,m.start()-45):m.end()+22]
            pre=s[max(0,m.start()-45):m.start()]; hit=[(max(k.start() for k in re.finditer(p,pre,re.I)),-n,c) for n,(p,c) in enumerate(CUR) if re.search(p,pre,re.I)]
            cur=max(hit)[2] if hit else next((c for p,c in CUR if re.search(p,s[m.end():m.end()+22],re.I)),None)
    if not cur: return
    v=float(v.replace(',','').rstrip('.') or 0)*SC.get(u,1)
    t=s[e:e+90]; ym=re.search(r'(?:FY|fiscal year|20)?\s?\'?(20\d\d)(?:\s?[-–/]\s?(\d\d(?:\d\d)?))?',t) or re.search(r'FY\s?\'?(\d\d)\b',t)
    if not y and yr:
        q=re.search(r'(20\d\d|19\d\d)(?:\s?[-–/]\s?(\d\d(?:\d\d)?))?',str(yr)); 
        if q and not str(yr).strip().startswith('|'): ym=q
    if not y and ym: y=int(ym[1]) if len(ym[1])==4 else 2000+int(ym[1]); y=(2000+int(ym[2][-2:]) if len(ym.groups())>1 and ym[2] else y)
    kind='ARR' if re.search(r'\bARR\b|annual recurring',s) else 'run-rate' if re.search('run.?rate|annuali[sz]ed',s,re.I) else 'annual revenue'
    if re.search(r'\bQ[1-4]\b|\bH[12]\b|quarter|half',s): return
    return v,cur,int(y) if y else 0,kind,s
def bold(x):
    b=re.findall(r"'''+\s*(.+?)\s*'''",x.get('lead') or ''); return [re.sub(r'\[\[(?:[^\]|]*\|)?|\]\]|\{\{.*?\}\}','',z) for z in b[:3]]
wlog=[]
ALLOW=set('aciworldwide.com adc.com ast-science.com myavista.com bakerlaw.com bbumgames.com zhipin.com ynsect.com cafecoffeeday.com ehang.com ftx.com lendingclub.com hmhco.com iwgplc.com is.com lixiang.com lightspeedhq.com lithium.com chromadex.com onemedical.com ppg.com rpxcorp.com schrodinger.com ted.com vfc.com ridewithvia.com myvi.in iciciprulife.com amec-inc.com'.split())
for d,ti in WT.items():
    x=W.get(ti); f=(x or {}).get('f') or {}
    if not isinstance(f,dict) or not f.get('revenue') or d not in DOM: continue
    p=wparse(f['revenue'],f.get('revenue_year'))
    if not p: 
        if not re.match(r'\s*\|',f['revenue']): wlog.append(('noparse',d,ti,f['revenue'][:80])); 
        continue
    nm=[R[i][0] for i in DOM[d]]; bs=[ti]+[] ; b=bold(x)
    core=lambda a:nk(a) or sq(a)
    def same(a,bb):
        a,bb=core(a),core(bb); return a and bb and (a==bb or (len(a)>=4 and bb.startswith(a)) or (len(bb)>=4 and a.startswith(bb)))
    dm=d.split('.')[0]
    ok=any(same(n,z) for n in nm+[dm] for z in b) if b else any(same(n,ti) for n in nm)
    wlog.append(('ok' if ok else 'PARENT?',d,nm[0],ti,b[:2],p[:4],f['revenue'][:70].replace('\n',' ')))
    if not ok and d not in ALLOW: continue
    for i in DOM[d]:
        if d in DROP or i in DROPI or not corp(i,ti,*b): skipped.append((R[i][0],d,ti)); continue
        add(i,p[1],p[0],p[2],0,p[3],3,'Wikipedia','https://en.wikipedia.org/wiki/'+ti.replace(' ','_')); stat['wikipedia']+=1
# 3 Wikidata
wd={}
for d,v,cur,dt,q in json.load(open('rev/wdrev.json')):
    if d in DOM and dt and (d not in wd or dt>wd[d][2]): wd[d]=(v,cur,dt,q)
for d,(v,cur,dt,q) in wd.items():
    for i in DOM[d]:
        if d in DROP or i in DROPI or not corp(i): skipped.append((R[i][0],d,'WD')); continue
        add(i,cur,v,int(dt[:4]),0,'annual revenue',4,'Wikidata','https://www.wikidata.org/wiki/'+q); stat['wikidata']+=1
# 4 Inc42
IM={'Eternal':[36162],'Fi Money':[37455],'RENEE':[54648],'Indiqube Spaces':[54133],'LendingKart Finance':[36770],'Nazara Tech':[53116],'Perfora':[54553],'Meritto':[57272],'NoPaperForms':[57272],'Fractal':[42694],'Go Digit':[36142,55979],'Navi':[60815],'Navi Finserv':[],'slice':[],'OPEN':[36704,37415],'PRISM':[8065,37290,39803,60488],'AceVector':[],'Kiwi':[],'Jar':None,'Flipkart Internet':[60684],'Flipkart':[7545],'Veefin Solutions':[59467],'Veefin':[59467],'super.money':[],'Porter':[53119,36178],'CoinSwitch':[6691,62511],'Atomberg Technologies':[38474,57040],'InCred':None}
sl=[i for i,r in enumerate(R) if r[0].lower() in('slice',) and r[1] and 'slicegroup' in r[1]]; IM['slice']=sl
inclog=[]
for n,(a,y,u) in inc.rows().items():
    c=IM.get(n) if IM.get(n) is not None else inc.pick(n)[0]
    inclog.append((n,a,y,[(i,R[i][0],dom(R[i][1])) for i in c]))
    for i in c: add(i,'INR',a*1e7,y,3,'annual revenue',1,'Inc42',u); stat['inc42']+=1
# 5 Entrackr
T=json.load(open('ent/titles/t.json')); E=json.load(open('rev/ent.json'))
EM={19384:[42694],58499:[58499,58256],59004:[59004,60271],6691:[6691,62511]}
for i,(v,y,u,s,k) in E.items():
    t,ds=T.get(u,['','']); num=[float(x.replace(',','')) for x in re.findall(r'(?:Rs\.?|₹)\s*([\d,]+(?:\.\d+)?)',t)]
    if num and v not in num: v=min(num,key=lambda x:min(abs(x*10-v),abs(x*100-v)))
    for m in re.finditer(r'(?:Rs\.?|₹)\s*([\d,]+(?:\.\d+)?)\s*(?:crore|cr)\b.{0,25}?FY(\d\d)',ds,re.I):
        x=float(m[1].replace(',',''))
        if 2000+int(m[2])==y and abs(x/v-1)<.12: v=x; break
    for j in EM.get(int(i),[int(i)]): add(j,'INR',v*1e7,y,3,'annual revenue',1,'Entrackr',u); stat['entrackr']+=1
for j in (6691,62511): add(j,'INR',38e7,2024,3,'annual revenue',1,'Entrackr',next(l.strip() for l in open('ent/urls.txt') if 'coinswitchs-parent-peepalco' in l))
# 6 leaderboards
PR={'AI ARR leaderboard':2,'Value Add VC':2.5,'Lean AI leaderboard':2.7}
for n,v,w,k,src,u in L:
    m=re.match(r'([A-Z][a-z]{2})[a-z]* (\d{4})',w or ''); 
    if m: y,mo=int(m[2]),MON[m[1].lower()]
    else: y,mo=int(w[:4]),int(w[5:7])
    for i in find(n): add(i,'USD',v,y,mo,{'revenue':'annual revenue'}.get(k,k),PR[src],src,u); stat[src]+=1
if os.path.exists('revown.py'): exec(open('revown.py').read())
BEST={}
for i,c in C.items():
    BEST[i]=max(c,key=lambda x:(x[3],x[4] if x[6]<3 or x[4] else 0,-x[6]))
if __name__=='__main__':
    print(stat,len(BEST)); print(collections.Counter(b[7] for b in BEST.values()),collections.Counter(b[3] for b in BEST.values()))
    pickle.dump((dict(C),BEST,wlog,inclog,SECN),open('rev/best.pkl','wb'))
    print('--skipped',skipped)
    print('--noparse'); [print(x) for x in wlog if x[0]=='noparse']
    print('--parent'); [print(x[1:]) for x in wlog if x[0]=='PARENT?']
