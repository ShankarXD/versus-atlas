"""Puts the strongest topics first. python3 replan.py FIRSTDAY  -> rewrites plan.json from that day on; days before stay as they were."""
import json,random,re,sys,collections
import topics as T,fame as FA
R=random.Random(77);P=json.load(open('plan.json'));D0=int(sys.argv[1]);st=json.load(open('state.json'));done={x.get('topic') for x in st['posted'].values()}|{x.get('topic') for x in st.get('cards',{}).values()}
old=[x for d in P['days'] for x in d]+P['reserve'];kept=[x for d in P['days'][:D0-1] for x in d]+P['reserve'][:st.get('reserve',0)];pool={x['_']:x for x in old if x['_'] not in done and x not in kept}
# how much people care about each number, 0 to 10
W=dict(l.rsplit(':',1) for l in '''NY.GDP.PCAP.CD:10 SP.DYN.LE00.IN:9 NY.GDP.MKTP.CD:9 MS.MIL.XPND.CD:9 MS.MIL.TOTL.P1:9 SH.ALC.PCAP.LI:9 ST.INT.ARVL:8 SP.POP.TOTL:9 EN.POP.DNST:8 AG.SRF.TOTL.K2:8 SL.UEM.TOTL.ZS:7 FI.RES.TOTL.CD:7 GC.DOD.TOTL.GD.ZS:8 EN.ATM.PM25.MC.M3:8 SP.DYN.TFRT.IN:8 NY.GDP.PCAP.PP.CD:7 MS.MIL.XPRT.KD:8 BX.TRF.PWKR.CD.DT:7 SI.POV.GINI:7 SP.POP.65UP.TO.ZS:6 SP.POP.0014.TO.ZS:6 SH.PRV.SMOK:7 IS.AIR.PSGR:6 IT.CEL.SETS.P2:6 SP.DYN.CBRT.IN:6 SL.UEM.1524.ZS:6 ST.INT.RCPT.CD:6 NE.EXP.GNFS.CD:6 NV.IND.MANF.CD:6 CM.MKT.LCAP.CD:6 MS.MIL.XPND.GD.ZS:7 MS.MIL.MPRT.KD:6 IT.NET.USER.ZS:6 TX.VAL.TECH.CD:6 AG.LND.PRCP.MM:6 AG.LND.FRST.ZS:5 SG.GEN.PARL.ZS:5 SL.TLF.CACT.FE.ZS:5 IS.RRS.TOTL.KM:5 IP.PAT.RESD:5 SH.MED.PHYS.ZS:6 ST.INT.DPRT:5 AG.LND.FRST.K2:5 ER.H2O.INTR.K3:5 SH.XPD.CHEX.PC.CD:5 NY.GDP.MKTP.PP.CD:6 EG.USE.ELEC.KH.PC:4 IP.JRN.ARTC.SC:4 GB.XPD.RSDV.GD.ZS:4 IS.RRS.PASG.KM:4 NE.IMP.GNFS.CD:4 SP.URB.TOTL:4
happiness-cantril-ladder:10 average-height-of-men:10 nuclear-warhead-stockpiles-lines:10 annual-working-hours-per-worker:9 beer-consumption-per-person:9 chocolate-consumption-per-person:9 pisa-test-score-mean-performance-on-the-mathematics-scale:9 meat-supply-per-person:8 human-development-index:8 electric-car-sales:7 daily-per-capita-caloric-supply:7 E:oil_production:7 C:co2_per_capita:6 C:co2:6 number-of-internet-users:6 mean-years-of-schooling-long-run:6 pisa-test-score-mean-performance-on-the-reading-scale:6 cumulative-number-of-objects-launched-into-outer-space:7 yearly-number-of-objects-launched-into-outer-space:6 E:nuclear_share_elec:5 E:solar_electricity:5 E:gas_production:5 E:coal_production:4 C:cumulative_co2:6'''.split())
W={k:int(v) for k,v in W.items()}
REG=dict(WORLD=2.5,EUROPE=.8,ASIA=1,SEASIA=1.2,G20=.4,AMERICAS=.4,AFRICA=.3,MIDEAST=.2,LATAM=0)
RIV={frozenset(x.split('/')):9.5-i*.03 for i,x in enumerate('IND/PAK USA/CHN USA/RUS BRA/ARG KOR/JPN DEU/FRA GBR/FRA ESP/PRT IND/CHN USA/MEX USA/CAN AUS/NZL GBR/USA GBR/DEU IND/USA CHN/JPN TUR/GRC SAU/IRN IDN/MYS IND/BGD NPL/IND NPL/BGD NPL/LKA PHL/IDN PHL/VNM NGA/GHA NGA/ZAF KEN/NGA EGY/MAR SGP/MYS SGP/ARE THA/VNM ITA/FRA ITA/ESP SWE/NOR NLD/BEL POL/DEU PAK/BGD CHN/RUS DEU/JPN USA/JPN IND/GBR IND/RUS QAT/ARE CHE/AUT COL/VEN CHL/ARG PER/CHL IND/IDN CAN/AUS USA/DEU BRA/MEX KOR/CHN ZAF/EGY'.split())}
FOOT={frozenset(x.split('/')):9-i*.05 for i,x in enumerate('Brazil/Argentina, Germany/Brazil, England/Germany, France/Argentina, Spain/Portugal, Germany/Italy, England/France, Netherlands/Germany, Argentina/England, Portugal/Argentina, France/Brazil, Spain/Italy, United States/Mexico, Portugal/France, Spain/Germany, Japan/South Korea, Italy/France, England/Scotland, Netherlands/Argentina, Italy/Brazil, Spain/France, Uruguay/Argentina, Belgium/France, Croatia/France, Morocco/Spain, Brazil/Uruguay, Nigeria/Ghana, Egypt/Morocco, Netherlands/Brazil'.split(', '))}
ICON='Lion Tiger|Great white shark|African bush elephant|Gorilla|Polar bear|Nile crocodile|Blue whale|Brown bear|Komodo dragon|Gray wolf|Hippopotamus|White rhinoceros|Giraffe|Leopard|Giant panda|Bald eagle|Human|Chimpanzee|Domestic cat|Domestic dog'.replace('Lion ','Lion|').split('|')
FAMED='taylor-swift cristiano-ronaldo donald-trump kim-kardashian michael-jordan lebron-james rihanna jay-z beyonce-knowles-carter oprah-winfrey sam-altman tiger-woods jk-rowling elon-musk jeff-bezos mark-zuckerberg bill-gates warren-buffett jensen-huang bernard-arnault steven-spielberg arnold-schwarzenegger mukesh-ambani gautam-adani'.split()
def score(x):
    k=x['k'];n=R.random()*1.6
    if k in('wb','ow'): return W.get(x['i'],2)+REG[x['r']]-2+n
    if k=='c2':
        p=frozenset((x['a'],x['b']));return RIV.get(p) or 3.4+2.4*sum(q in'USA CHN IND RUS GBR DEU JPN BRA'.split() for q in p)/2+n
    if k=='f2': return FOOT.get(frozenset((x['a'],x['b']))) or 3.2+2.2*sum(q in T.TEAMS[:9] for q in(x['a'],x['b']))/2+n
    if k=='a2': i=sum(q in ICON for q in(x['a'],x['b']));return (8.6 if {x['a'],x['b']}=={'Lion','Tiger'} else [2.6,4.6,7][i])+n
    if k=='p2': i=sum(q in FAMED for q in(x['a'],x['b']));return [2.4,4.6,7.2][i]+n
    if k in('pr','ph'):
        t=x['_'];return (9 if 'CELEBRITIES' in t else 8.5 if 'ALIVE' in t else 7.5 if re.search(r'WOMEN BY|UNDER 40|CRYPTO|VIDEO GAME|AI BILL|POLITICS|GOOGLE',t) else 6 if re.search(r'FROM (USA|INDIA|CHINA|RUSSIA|UK|GERMANY|JAPAN)',t) else 3.2)+n*.6
    if k=='bc': return (7 if re.match(r'MOST BILLIONAIRES BY|MOST WOMEN',x['_']) else 3.2)+n
    if k in('or','oa'):
        t=x['_'];return (7.5 if 'ALL SPORTS' in t else 5.6 if re.search('SWIMMING|ATHLETICS|FOOTBALL|BASKETBALL|BOXING|GYMNASTICS|TENNIS|WRESTLING|BADMINTON|HOCKEY',t) else 2.6)+n
    if k=='fr': return (7.5 if 'AT THE WORLD CUP' in x['_'] else 5)+n
    if k=='gc': return (5.5 if x['c'] in('US','IN','CN','GB','JP','BR','NP','PK','PH','ID','NG') else 3.2)+n
    if k=='gw': return 5.2+n
    if k=='ar': return (6 if re.search('SHARKS|CATS|BEARS|DOG FAMILY|MAMMALS|WHALES|REPTILES|BIRDS A',x['_']) else 3.2)+n
    return 3+n
# new: fame battles, fame races, classic rivals that were never in the plan
new=[];s=9000
def add(sp,sc):
    global s
    s+=1;sp['s']=s
    try: t=T.topic(sp|dict(t='versus' if sp['k'] in T.VSK else 'race',th=0))
    except Exception as e: print('skip',sp,repr(e)[:100],flush=True);return
    nm=t['title']+' '+t['sub']
    if nm in pool or nm in done or any(y['_']==nm for y,_ in new): return
    if sp['k'] in('wv','c2'):
        w=abs(sum((r['a']>r['b'])-(r['a']<r['b']) for r in t['rounds']));sc+=1 if w<=2 else -.7 if w>=6 else 0
    sp.update(_=nm,add=t.get('additive',False),n=len(t.get('items',[])),fl=False);new.append((sp,sc));print(round(sc,1),nm,'|',t['hookline'],flush=True)
for i,(g,a,b) in enumerate(FA.PAIRS): add(dict(k='wv',g=g,a=a,b=b),9.6-i*.021)
for i,g in enumerate('foot club sing app hero act game bolly kpop tv star cric nba car city sight food anime comp brand fight wwe land hist ten f1 phone planet'.split()): add(dict(k='wr',g=g),9.7-i*.12);add(dict(k='wt',g=g),7.4-i*.08)
QS=['POPULATION','ECONOMY (GDP)','GDP PER PERSON','MILITARY BUDGET','ARMED FORCES','LIFE EXPECTANCY','PEOPLE ONLINE','LAND SIZE','EXPORTS']
for p in RIV:
    a,b=sorted(p)
    if any(x['k']=='c2' and {x['a'],x['b']}==p for x in old): continue
    add(dict(k='c2',a=a,b=b,q=QS),RIV[p])
A=[(score(x),x) for x in pool.values()]+[(c+R.random()*.8,x) for x,c in new];A.sort(key=lambda z:-z[0]);print('ready',len(A),'new',len(new))
key=lambda x:[x.get('i') or 0,x.get('a') or 0,x.get('b') or 0,(x['k'],x.get('g')) if x['k'] in('wr','wt','wv') else 0]
grp=lambda x:{'wb':'c','ow':'c','wv':'w','wr':'w','wt':'w','p2':'p','pr':'p','ph':'p','bc':'p','a2':'a','ar':'a','f2':'f','fr':'f','or':'o','oa':'o','c2':'v','gc':'g','gw':'g'}[x['k']]
CAPS=dict(c=2,w=2,p=1,a=1,f=1,o=1,v=1,g=1);GAP=dict(i=12,a=5,b=5,g=4);last={};days=[]
for d in range(D0,len(P['days'])+1):
    day=[];cnt=collections.Counter()
    for tight in(1,0):
        for z in list(A[:900]):
            if len(day)>=6: break
            x=z[1];g=grp(x)
            if cnt[g]>=CAPS[g]+(0 if tight else 2): continue
            if tight and any(q and d-last.get(q,-99)<(12 if n==0 else 4) for n,q in enumerate(key(x))): continue
            if tight and sum(y['k'] in T.VSK for y in day)>=3 and x['k'] in T.VSK: continue
            day.append(x);cnt[g]+=1;A.remove(z)
            for q in key(x):
                if q: last[q]=d
    st4=['race','columns','bubbles','pie'];R.shuffle(st4)
    for x in day:
        if x['k'] in T.VSK: x['t']='versus'
        else:
            c=[q for q in st4 if (q!='pie' or x['add']) and q not in[y.get('t') for y in day if y is not x]] or ['race'];x['t']=c[0]
            if x['k'] in('wb','ow') and d%4==2 and x.get('fl') and not any(y.get('t')=='towers' for y in day): x['t']='towers'
        x.setdefault('th',R.randrange(8));x.pop('sh',None)
    for x in R.sample([y for y in day if y['t']!='towers'],2): x['sh']=1        # two short ones a day, to learn which length holds people
    o=[4,3,5,2,1,0];slots=[None]*6                                                   # best topics at the busiest hours
    for i,x in zip(o,day): slots[i]=x
    days.append(slots)
P['days'][D0-1:]=days
P['reserve']=P['reserve'][:st.get('reserve',0)]+[x|dict(t='versus' if x['k'] in T.VSK else 'race',th=R.randrange(8)) for _,x in A];json.dump(P,open('plan.json','w'),separators=(',',':'),ensure_ascii=False)
N=[x['_'] for d in P['days'] for x in d];print('days',len(P['days']),'topics',len(N),'different',len(set(N)),'reserve',len(P['reserve']))
for d in list(range(D0-1,D0+5))+[59,199,364]: print(d+1,[x['_']+(' (short)' if x.get('sh') else '') for x in P['days'][d]])
