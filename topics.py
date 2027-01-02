"""365-day plan (what to compare) + builder (fetch live numbers, write title, facts, caption, hashtags)."""
import json,math,random,re,sys,collections,datetime,itertools,os,hashlib
import sources as S, fame as FA, trend as TR
# ---------- indicator books:  code | TITLE | format | emoji | cat | additive?
WB=[l.split('|') for l in '''SP.POP.TOTL|MOST POPULATED COUNTRIES|n|1f465|population|1
SP.DYN.LE00.IN|WHERE PEOPLE LIVE LONGEST|u YEARS|1f475|life|0
SP.DYN.TFRT.IN|MOST CHILDREN PER WOMAN|u KIDS|1f476|population|0
SP.POP.65UP.TO.ZS|OLDEST POPULATIONS (65+)|%|1f474|population|0
SP.POP.0014.TO.ZS|YOUNGEST POPULATIONS (UNDER 15)|%|1f9d2|population|0
SP.URB.TOTL|MOST CITY DWELLERS|n|1f3d9|population|1
SP.URB.TOTL.IN.ZS|MOST URBAN COUNTRIES|%|1f306|population|0
EN.POP.DNST|MOST CROWDED COUNTRIES|u /KM²|1f3d8|population|0
SP.DYN.CBRT.IN|HIGHEST BIRTH RATES|u PER 1,000|1f37c|population|0
NY.GDP.MKTP.CD|BIGGEST ECONOMIES|$|1f4b0|money|1
NY.GDP.PCAP.CD|RICHEST COUNTRIES PER PERSON|$|1f911|money|0
NY.GDP.PCAP.PP.CD|HIGHEST BUYING POWER PER PERSON|$|1f6d2|money|0
NY.GDP.MKTP.PP.CD|BIGGEST ECONOMIES BY BUYING POWER|$|1f4b8|money|1
NE.EXP.GNFS.CD|BIGGEST EXPORTERS|$|1f6a2|trade|1
NE.IMP.GNFS.CD|BIGGEST IMPORTERS|$|1f4e6|trade|1
BX.TRF.PWKR.CD.DT|MOST MONEY SENT HOME BY WORKERS ABROAD|$|1f4b5|money|1
FI.RES.TOTL.CD|BIGGEST NATIONAL RESERVES (WITH GOLD)|$|1fa99|money|1
GC.DOD.TOTL.GD.ZS|HIGHEST GOVERNMENT DEBT (% OF GDP)|%|1f4c9|money|0
NV.IND.MANF.CD|BIGGEST MANUFACTURERS|$|1f3ed|industry|1
NV.AGR.TOTL.CD|BIGGEST FARMING ECONOMIES|$|1f33e|food|1
NV.SRV.TOTL.CD|BIGGEST SERVICE ECONOMIES|$|1f3e6|money|1
SI.POV.GINI|MOST UNEQUAL INCOMES (GINI)|u|2696|money|0
CM.MKT.LCAP.CD|BIGGEST STOCK MARKETS|$|1f4c8|money|1
NY.GNS.ICTR.ZS|BIGGEST SAVERS (% OF GDP)|%|1f437|money|0
NE.CON.PRVT.CD|BIGGEST SPENDERS: HOUSEHOLD SHOPPING|$|1f6cd|money|1
SL.UEM.TOTL.ZS|HIGHEST UNEMPLOYMENT|%|1f4bc|work|0
SL.UEM.1524.ZS|HIGHEST YOUTH UNEMPLOYMENT|%|1f393|work|0
MS.MIL.XPND.CD|BIGGEST MILITARY BUDGETS|$|1f396|military|1
MS.MIL.XPND.GD.ZS|MOST MILITARY SPENDING (% OF GDP)|%|1fa96|military|0
MS.MIL.TOTL.P1|BIGGEST ARMIES BY PERSONNEL|n|1fa96|military|1
ST.INT.ARVL|MOST VISITED COUNTRIES|n|1f9f3|travel|1
ST.INT.RCPT.CD|MOST TOURISM MONEY|$|1f3d6|travel|1
ST.INT.DPRT|WHO TRAVELS ABROAD THE MOST|n|1f6eb|travel|1
IS.AIR.PSGR|MOST AIRLINE PASSENGERS|n|2708|travel|1
IS.AIR.DPRT|MOST AIRLINE TAKEOFFS|n|1f6eb|travel|1
IS.AIR.GOOD.MT.K1|MOST AIR CARGO (MILLION TON-KM)|u|1f4e6|travel|1
IS.RRS.TOTL.KM|LONGEST RAILWAYS|u KM|1f686|travel|1
IS.RRS.PASG.KM|MOST TRAIN TRAVEL (MILLION PASSENGER-KM)|u|1f684|travel|1
IS.SHP.GOOD.TU|BUSIEST CONTAINER PORTS (TEU)|n|1f6a2|trade|1
IT.NET.USER.ZS|MOST INTERNET USERS (% OF PEOPLE)|%|1f310|tech|0
IT.CEL.SETS|MOST MOBILE SUBSCRIPTIONS|n|1f4f1|tech|1
IT.CEL.SETS.P2|MOST PHONES PER 100 PEOPLE|u|1f4f1|tech|0
IT.NET.BBND|MOST HOME INTERNET LINES|n|1f4bb|tech|1
IT.NET.SECR|MOST SECURE WEB SERVERS|n|1f512|tech|1
IP.PAT.RESD|MOST PATENTS FILED BY LOCALS|n|1f4a1|tech|1
IP.JRN.ARTC.SC|MOST SCIENCE PAPERS|n|1f52c|tech|1
GB.XPD.RSDV.GD.ZS|MOST RESEARCH SPENDING (% OF GDP)|%|1f9ea|tech|0
TX.VAL.TECH.CD|BIGGEST HIGH-TECH EXPORTERS|$|1f916|tech|1
SP.POP.SCIE.RD.P6|MOST SCIENTISTS PER MILLION PEOPLE|u|1f468-200d-1f52c|tech|0
AG.SRF.TOTL.K2|LARGEST COUNTRIES|u KM²|1f5fa|nature|1
AG.LND.FRST.K2|BIGGEST FORESTS|u KM²|1f333|nature|1
AG.LND.FRST.ZS|MOST FOREST-COVERED COUNTRIES|%|1f332|nature|0
AG.LND.AGRI.K2|MOST FARMLAND|u KM²|1f69c|food|1
AG.PRD.CREL.MT|BIGGEST GRAIN PRODUCERS|u TONNES|1f33e|food|1
ER.FSH.PROD.MT|BIGGEST FISH PRODUCERS|u TONNES|1f41f|food|1
ER.FSH.AQUA.MT|BIGGEST FISH FARMERS|u TONNES|1f990|food|1
ER.H2O.INTR.K3|MOST FRESH WATER (BILLION M³)|u|1f4a7|nature|1
AG.LND.PRCP.MM|RAINIEST COUNTRIES|u MM/YEAR|1f327|nature|0
EN.ATM.PM25.MC.M3|MOST POLLUTED AIR (PM2.5)|u µG/M³|1f637|pollution|0
EN.FSH.THRD.NO|MOST THREATENED FISH SPECIES|n|1f420|nature|0
EN.MAM.THRD.NO|MOST THREATENED MAMMAL SPECIES|n|1f98f|nature|0
EN.BIR.THRD.NO|MOST THREATENED BIRD SPECIES|n|1f99c|nature|0
AG.YLD.CREL.KG|BEST CROP YIELDS (KG PER HECTARE)|u|1f33d|food|0
EG.USE.ELEC.KH.PC|MOST ELECTRICITY USED PER PERSON|u KWH|1f50c|energy|0
EG.USE.PCAP.KG.OE|MOST ENERGY USED PER PERSON (KG OIL)|u|26a1|energy|0
EG.FEC.RNEW.ZS|MOST RENEWABLE ENERGY SHARE|%|267b|energy|0
SH.XPD.CHEX.PC.CD|MOST HEALTH SPENDING PER PERSON|$|1f3e5|life|0
SH.MED.PHYS.ZS|MOST DOCTORS PER 1,000 PEOPLE|u|1fa7a|life|0
SH.MED.BEDS.ZS|MOST HOSPITAL BEDS PER 1,000 PEOPLE|u|1f6cf|life|0
SH.MED.NUMW.P3|MOST NURSES PER 1,000 PEOPLE|u|1f469-200d-2695-fe0f|life|0
SH.PRV.SMOK|WHERE PEOPLE USE THE MOST TOBACCO|%|1f6ac|life|0
SH.ALC.PCAP.LI|WHO DRINKS THE MOST ALCOHOL|u LITRES|1f37a|life|0
SE.XPD.TOTL.GD.ZS|MOST EDUCATION SPENDING (% OF GDP)|%|1f4da|education|0
SE.PRM.ENRL.TC.ZS|MOST PUPILS PER TEACHER|u|1f3eb|education|0
SG.GEN.PARL.ZS|MOST WOMEN IN PARLIAMENT|%|1f3db|society|0
SL.TLF.CACT.FE.ZS|MOST WOMEN IN THE WORKFORCE|%|1f469-200d-1f4bc|work|0
SL.TLF.TOTL.IN|BIGGEST WORKFORCES|n|1f477|work|1
IC.BUS.NREG|MOST NEW COMPANIES STARTED|n|1f680|money|1
IC.BUS.NDNS.ZS|MOST NEW COMPANIES PER 1,000 ADULTS|u|1f680|money|0
FB.ATM.TOTL.P5|MOST ATMS PER 100,000 ADULTS|u|1f3e7|money|0
SL.AGR.EMPL.ZS|MOST PEOPLE WORKING IN FARMING|%|1f468-200d-1f33e|work|0
SL.IND.EMPL.ZS|MOST PEOPLE WORKING IN INDUSTRY|%|1f3ed|work|0
SL.SRV.EMPL.ZS|MOST PEOPLE WORKING IN SERVICES|%|1f6ce|work|0
MS.MIL.XPRT.KD|BIGGEST WEAPONS EXPORTERS (SIPRI)|$|1f680|military|1
MS.MIL.MPRT.KD|BIGGEST WEAPONS IMPORTERS (SIPRI)|$|1f6e1|military|1'''.splitlines()]
EN='https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv';CO='https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv';GR='https://ourworldindata.org/grapher/%s.csv?csvType=full&useColumnShortNames=true'
OW=[l.split('|') for l in '''E:solar_electricity|BIGGEST SOLAR POWER PRODUCERS|u TWH|2600|energy|1
E:wind_electricity|BIGGEST WIND POWER PRODUCERS|u TWH|1f32c|energy|1
E:nuclear_electricity|BIGGEST NUCLEAR POWER PRODUCERS|u TWH|2622|energy|1
E:hydro_electricity|BIGGEST HYDRO POWER PRODUCERS|u TWH|1f30a|energy|1
E:coal_production|BIGGEST COAL PRODUCERS|u TWH|26cf|energy|1
E:oil_production|BIGGEST OIL PRODUCERS|u TWH|1f6e2|energy|1
E:gas_production|BIGGEST GAS PRODUCERS|u TWH|1f525|energy|1
E:electricity_generation|MOST ELECTRICITY GENERATED|u TWH|1f4a1|energy|1
E:coal_electricity|MOST COAL-POWERED ELECTRICITY|u TWH|1f3ed|energy|1
E:gas_electricity|MOST GAS-POWERED ELECTRICITY|u TWH|1f525|energy|1
E:renewables_electricity|MOST RENEWABLE ELECTRICITY|u TWH|267b|energy|1
E:oil_consumption|WHO BURNS THE MOST OIL|u TWH|26fd|energy|1
E:gas_consumption|WHO USES THE MOST GAS|u TWH|1f525|energy|1
E:coal_consumption|WHO BURNS THE MOST COAL|u TWH|26ab|energy|1
E:primary_energy_consumption|BIGGEST ENERGY USERS|u TWH|26a1|energy|1
E:solar_share_elec|WHO RUNS ON SUNSHINE (% OF POWER)|%|1f31e|energy|0
E:wind_share_elec|WHO RUNS ON WIND (% OF POWER)|%|1f343|energy|0
E:nuclear_share_elec|WHO RUNS ON NUCLEAR (% OF POWER)|%|269b|energy|0
E:renewables_share_elec|CLEANEST ELECTRICITY (% RENEWABLE)|%|1f33f|energy|0
E:coal_share_elec|MOST COAL-DEPENDENT GRIDS|%|1f32b|pollution|0
E:per_capita_electricity|MOST ELECTRICITY MADE PER PERSON|u KWH|1f50b|energy|0
C:co2|BIGGEST CO2 EMITTERS|u MT|1f3ed|pollution|1
C:co2_per_capita|MOST CO2 PER PERSON|u TONNES|1f9cd|pollution|0
C:cumulative_co2|MOST CO2 IN ALL HISTORY|u MT|1f30d|pollution|1
C:coal_co2|MOST CO2 FROM COAL|u MT|1f32b|pollution|1
C:oil_co2|MOST CO2 FROM OIL|u MT|1f6e2|pollution|1
C:gas_co2|MOST CO2 FROM GAS|u MT|1f525|pollution|1
C:cement_co2|MOST CO2 FROM CEMENT|u MT|1f3d7|pollution|1
C:consumption_co2|MOST CO2 FROM WHAT WE BUY|u MT|1f6cd|pollution|1
C:methane|BIGGEST METHANE EMITTERS|u MT CO2E|1f404|pollution|1
C:nitrous_oxide|BIGGEST NITROUS OXIDE EMITTERS|u MT CO2E|1f4a8|pollution|1
C:flaring_co2|MOST CO2 FROM GAS FLARING|u MT|1f525|pollution|1
C:energy_per_capita|BIGGEST ENERGY USE PER PERSON|u KWH|1f50c|energy|0
pisa-test-score-mean-performance-on-the-mathematics-scale|SMARTEST STUDENTS: PISA MATH SCORES|u PTS|1f9ee|education|0
pisa-test-score-mean-performance-on-the-reading-scale|BEST STUDENT READERS: PISA SCORES|u PTS|1f4d6|education|0
nuclear-warhead-stockpiles-lines|BIGGEST NUCLEAR ARSENALS|n|2622|military|1
number-of-internet-users|MOST PEOPLE ONLINE|n|1f4f6|tech|1
happiness-cantril-ladder|HAPPIEST COUNTRIES (0-10)|u|1f600|life|0
average-height-of-men|TALLEST MEN BY BIRTH YEAR|u CM|1f9cd-200d-2642-fe0f|life|0
daily-per-capita-caloric-supply|WHO HAS THE MOST FOOD (KCAL A DAY)|u|1f354|food|0
electric-car-sales|MOST ELECTRIC CARS SOLD|n|1f697|tech|1
cumulative-number-of-objects-launched-into-outer-space|MOST OBJECTS SENT TO SPACE|n|1f6f0|space|1
yearly-number-of-objects-launched-into-outer-space|MOST SPACE LAUNCH OBJECTS PER YEAR|n|1f680|space|1
annual-working-hours-per-worker|LONGEST WORKING HOURS (PER YEAR)|u HOURS|23f0|work|0
mean-years-of-schooling-long-run|MOST YEARS OF SCHOOL|u YEARS|1f392|education|0
human-development-index|MOST DEVELOPED COUNTRIES (HDI)|u|1f3c6|life|0
beer-consumption-per-person|WHO DRINKS THE MOST BEER (LITRES OF ALCOHOL)|u L|1f37a|food|0
chocolate-consumption-per-person|BIGGEST CHOCOLATE LOVERS (KG A YEAR)|u KG|1f36b|food|0
meat-supply-per-person|BIGGEST MEAT EATERS (KG A YEAR)|u KG|1f969|food|0'''.splitlines()]
s=str.split
EUR=s('ALB AUT BEL BGR BIH BLR CHE CYP CZE DEU DNK ESP EST FIN FRA GBR GRC HRV HUN IRL ISL ITA LTU LUX LVA MDA MKD MLT MNE NLD NOR POL PRT ROU RUS SRB SVK SVN SWE UKR')
REG={'WORLD':('IN THE WORLD',None),'EUROPE':('IN EUROPE',EUR),'ASIA':('IN ASIA',s('AFG ARE ARM AZE BGD BTN CHN GEO IDN IND IRN IRQ ISR JOR JPN KAZ KGZ KHM KOR KWT LAO LBN LKA MMR MNG MYS NPL OMN PAK PHL PRK QAT SAU SGP SYR THA TJK TKM TUR UZB VNM YEM')),
'AFRICA':('IN AFRICA',s('DZA AGO BEN BWA BFA BDI CMR CPV CAF TCD COM COD COG CIV DJI EGY GNQ ERI ETH GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MAR MOZ NAM NER NGA RWA SEN SLE SOM ZAF SSD SDN SWZ TZA TGO TUN UGA ZMB ZWE')),
'AMERICAS':('IN THE AMERICAS',s('ARG BHS BRB BLZ BOL BRA CAN CHL COL CRI CUB DOM ECU SLV GTM GUY HTI HND JAM MEX NIC PAN PRY PER SUR TTO USA URY VEN')),
'MIDEAST':('IN THE MIDDLE EAST',s('ARE BHR EGY IRN IRQ ISR JOR KWT LBN OMN PSE QAT SAU SYR TUR YEM')),
'G20':('IN THE G20',s('ARG AUS BRA CAN CHN FRA DEU IND IDN ITA JPN KOR MEX RUS SAU ZAF TUR GBR USA')),
'LATAM':('IN LATIN AMERICA',s('ARG BOL BRA CHL COL CRI CUB DOM ECU SLV GTM HTI HND MEX NIC PAN PRY PER URY VEN')),
'SEASIA':('IN SOUTH & SOUTHEAST ASIA',s('BGD BTN IND LKA MDV NPL PAK KHM IDN LAO MMR MYS PHL SGP THA VNM TLS BRN'))}
SHORT={'United States':'USA','United Kingdom':'UK','Korea, Rep.':'SOUTH KOREA',"Korea, Dem. People's Rep.":'NORTH KOREA','Russian Federation':'RUSSIA','Iran, Islamic Rep.':'IRAN','Egypt, Arab Rep.':'EGYPT','Venezuela, RB':'VENEZUELA','Viet Nam':'VIETNAM','United Arab Emirates':'UAE','Congo, Dem. Rep.':'DR CONGO','Congo, Rep.':'CONGO','Yemen, Rep.':'YEMEN','Lao PDR':'LAOS','Syrian Arab Republic':'SYRIA','Hong Kong SAR, China':'HONG KONG','Macao SAR, China':'MACAO','Turkiye':'TURKEY','Türkiye':'TURKEY','Slovak Republic':'SLOVAKIA','Kyrgyz Republic':'KYRGYZSTAN','Brunei Darussalam':'BRUNEI','Bosnia and Herzegovina':'BOSNIA','Central African Republic':'C. AFRICAN REP.','Dominican Republic':'DOMINICAN REP.','Trinidad and Tobago':'TRINIDAD','Gambia, The':'GAMBIA','Bahamas, The':'BAHAMAS','Papua New Guinea':'PAPUA N. GUINEA','West Bank and Gaza':'PALESTINE','Somalia, Fed. Rep.':'SOMALIA','Equatorial Guinea':'EQ. GUINEA'}
PAL='#ff3b3b #ff9a2e #3d7bff #16b364 #ffd21f #b05cff #0fb5c9 #ff5d8f #a6d822 #7f8cff #ff7043 #2bd4a0 #e056fd #c9a227 #5ad1ff #ff8fab'.split()
nm=lambda i:SHORT.get(S.countries()[i]['n'],S.countries()[i]['n'].upper())
def sig(v,n=5): return 0 if not v else round(v,max(0,n-1-int(math.floor(math.log10(abs(v))))))
def F(v,f):
    if f=='r': return f'{v:.2f}'
    if f=='c': return f'${v:,.2f}'
    a=abs(v);cur='$' if f[0]=='$' else ''
    if f[0]=='%': return f'{v:.1f}%'
    u=f[1:].strip() if f[0] in'un' else '';sp='' if u.startswith('/') else ' '
    for d,w in((1e12,'TRILLION'),(1e9,'BILLION'),(1e6,'MILLION')):
        if a>=d: return f'{cur}{v/d:.2f} {w}'.replace('.00 ',' ')+(sp+u if u else '')
    t=f'{v:,.0f}' if a>=100 or (f[0]in'n$' and a>=10) else (f'{v:.1f}' if a>=10 else f'{v:.2f}'.rstrip('0').rstrip('.'))
    return cur+t+(sp+u if u else '')
def series(raw,want=10,minpop=None,span=60):
    """raw {key:{t:v}} -> times, {key:[v...]} on a common grid, interpolated, recent values carried up to 4 steps"""
    ts=sorted({t for d in raw.values() for t in d});last=ts[-1]
    # last year that most of the leaders have reported
    lead=sorted(raw,key=lambda k:-raw[k][max(raw[k])])[:want*2]
    while last>ts[0] and sum(any(last-3<=t<=last for t in raw[k]) and last in raw[k] for k in lead)<max(3,len(lead)*.45): last-=1
    raw={k:d for k,d in raw.items() if any(last-5<=t<=last for t in d)}
    top=sorted(raw,key=lambda k:-raw[k][max(t for t in raw[k] if t<=last)])[:want]
    if len(top)<5: return None
    first=min(last-3,sorted(min(raw[k]) for k in top)[min(len(top)-1,int(len(top)*.7))]);first=max(first,last-span)
    T=list(range(first,last+1));out={}
    for k,d in raw.items():
        p=sorted(d.items());v=[]
        for t in T:
            a=[x for x in p if x[0]<=t];b=[x for x in p if x[0]>=t]
            v.append(a[-1][1] if a and (not b or b[0][0]==a[-1][0]) else 0 if not a else a[-1][1]+(b[0][1]-a[-1][1])*(t-a[-1][0])/(b[0][0]-a[-1][0]))
        out[k]=v
    keep=set(top)
    for i in range(0,len(T)): keep|=set(sorted(out,key=lambda k:-out[k][i])[:want])
    keep=sorted(keep,key=lambda k:-out[k][-1])[:24]
    return T,{k:[max(0,x) for x in out[k]] for k in keep}
def staged(vals,seed):
    """no history: numbers climb from 0 at different speeds so places change on the way to the real value"""
    r=random.Random(seed);n=40;o=[]
    for v in vals:
        p=r.uniform(.75,1.9);o.append([sig(v*(i/n)**p,6) for i in range(n+1)])
    return o
def race(title,sub,fmt,rows,T,src,cat,emoji,seed,add=False,world=None,unitword=None,static=False):
    """rows: [(name,avatar dict,values)] best last value first"""
    rows=sorted(rows,key=lambda r:-r[2][-1]);it=[]
    for i,(n,av,v) in enumerate(rows): it.append(dict(n=n,c=PAL[(i*7+seed)%len(PAL)],v=[sig(x) for x in v],**av))
    tot=sum(r[2][-1] for r in rows[:10]) or 1;fx=[]
    for i,(n,av,v) in enumerate(rows[:3]):
        f=[];o=rows[1 if i==0 else 0]
        if world: f.append(f'{v[-1]/world*100:.1f}% OF THE WORLD TOTAL')
        elif add: f.append(f'{v[-1]/tot*100:.0f}% OF THE TOP {min(10,len(rows))} COMBINED')
        if not static and v[0]>0 and T and T[0]!=T[-1]:
            f.append((f'UP FROM {F(v[0],fmt)}' if v[-1]>=v[0] else f'DOWN FROM {F(v[0],fmt)}')+f' IN {T[0]}')
        if len(f)<2 and i==0 and o[2][-1]>0: f.append(f'{v[-1]/o[2][-1]:.1f}× THE RUNNER-UP' if v[-1]/o[2][-1]>=1.1 else 'WON BY A HAIR')
        if len(f)<2 and i and len(rows)>4 and rows[min(9,len(rows)-1)][2][-1]>0 and v[-1]/rows[min(9,len(rows)-1)][2][-1]>1.15: f.append(f'{v[-1]/rows[min(9,len(rows)-1)][2][-1]:.1f}× THE #{min(10,len(rows))} SPOT')
        fx.append(f[:2])
    return dict(title=title,sub=sub,fmt=fmt,items=it,times=T if not static else None,facts=fx,win=[F(r[2][-1],fmt) for r in rows[:3]],source=src,cat=cat,emoji=emoji,additive=bool(add))
GIANT=['USA','CHN','IND','GBR','DEU','JPN','RUS','FRA','BRA','CAN','AUS']
def giants(raw,y):
    v={k:next((d[t] for t in range(y,y-6,-1) if t in d),None) for k,d in raw.items()};o=sorted((k for k in v if v[k]),key=lambda k:-v[k]);return [[nm(k),o.index(k)+1] for k in GIANT if k in o]
def order(R):
    """the side that wins in the end starts behind, so nobody can stop watching after round one"""
    w=lambda x:0 if abs(x['a']-x['b'])<1e-9 else 1 if x['a']>x['b'] else -1;s=sum(map(w,R));gap=lambda x:max(x['a'],x['b'])/max(1e-9,min(x['a'],x['b']))
    A=sorted([x for x in R if w(x)*(1 if s>=0 else -1)>0],key=gap);B=sorted([x for x in R if w(x)*(1 if s>=0 else -1)<0],key=gap);D=[x for x in R if w(x)==0]
    if s==0: # level at the end: swap the lead all the way
        o=[]
        while A or B: o+=([B.pop(0)] if B else [])+([A.pop(0)] if A else [])
        return D+o
    if len(B)>=2: return B[:2]+D+A if len(B)==2 else B[:2]+[A[0]]+B[2:]+D+A[1:]
    return B+D+A
def money(v): return F(v,'$').replace(' MILLION','M').replace(' BILLION','B').replace(' TRILLION','T')
def hook(t,sp):
    """one short true line that makes people stop: (on screen, for the presenter)"""
    r=random.Random(sp['s']*31);k=sp['k']
    if 'vs' in t:
        a,b=[x['n'] for x in t['vs']];Q={x['t']:x for x in t['rounds']};gap=max(((max(x['a'],x['b'])/min(x['a'],x['b']),x) for x in t['rounds'] if min(x['a'],x['b'])>0),key=lambda z:z[0],default=(1,None));w=sum((x['a']>x['b'])-(x['a']<x['b']) for x in t['rounds'])
        if k=='a2' and 'BODY WEIGHT' in Q:
            x=Q['BODY WEIGHT'];g=max(x['a'],x['b'])/min(x['a'],x['b'])
            if g>=3: return f'ONE IS {g:,.0f}× HEAVIER',f'one of them is {g:,.0f} times heavier, but weight is only one round'
        if k=='p2' and 'WEALTH PER DAY ALIVE' in Q:
            m=max(Q['WEALTH PER DAY ALIVE']['a'],Q['WEALTH PER DAY ALIVE']['b']);return f'{money(m)} FOR EVERY DAY ALIVE',f'one of them has made {F(m,"$").lower()} for every single day alive'
        if k=='wv':
            x=next(x for x in t['rounds'] if x['t'].startswith('VIEWS SINCE'));n=x['a']+x['b']
            if abs(w)<=2: return 'CLOSER THAN YOU THINK','this one is much closer than people think, and the lead changes'
            return f"LOOKED UP {n/1e6:.0f} MILLION TIMES",f"together they were looked up {n/1e6:.0f} million times, but one is far ahead"
        if k=='f2': n=int(Q['GOALS']['a']+Q['GOALS']['b']);return f'{n} GOALS. ONE BOSS.',f'{n} goals between these two so far'
        if k=='st':
            r=next((q for q in t['rounds'] if q['t']=='TYPICAL HOUSEHOLD INCOME'),None);w=[x['n'] for x in t['vs']]
            o=[(' OR '.join(w)+'?',f"{' or '.join(proper(x) for x in w)}? Pick your state before the count starts")]
            if r: i=0 if r['a']>r['b'] else 1;d=abs(r['a']-r['b']);o.append((f'FAMILIES HERE EARN ${d:,.0f} MORE',f'a typical family in one of these states earns {d:,.0f} dollars more every year'))
            return o[sp['s']%len(o)]
        if k=='jv':
            m=Q['AVERAGE PAY'];g=max(m['a'],m['b'])/min(m['a'],m['b']);e=max(m['a'],m['b'])-min(m['a'],m['b'])
            return (f'${e:,.0f} APART EVERY YEAR',f'the pay gap between these two is {e:,.0f} dollars every single year') if g>=1.12 else ('ALMOST THE SAME PAY','these two earn almost the same, so which one would you pick')
        if gap[0]>=4: return f'{gap[0]:,.0f}× APART IN ONE ROUND',f"in one round they are {gap[0]:,.0f} times apart"
        return ('IT GOES TO THE LAST ROUND','it goes down to the very last round') if abs(w)<=1 else ('THE FIRST ROUND LIES','do not trust the first round')
    if t.get('now'): return 'TRENDING THIS WEEK','this is what the whole world is looking up this week'
    it=sorted(t['items'],key=lambda d:-d['v'][-1]);top={x['n'] for x in it[:3]};G=[g for g in t.get('giants',[]) if g[0] not in top and g[1]>=5]
    if G:
        n,p=G[0] if G[0][0]=='USA' or r.random()<.5 else r.choice(G[:3]);return f'{n} IS ONLY #{p}',f'{n} only comes in at number {p}'
    v=it[0]['v'][-1];s=sum(x['v'][-1] for x in it[:10])
    if t.get('additive') and v/s>=.4: return f'#1 HAS {v/s*100:.0f}% OF THIS LIST',f'number one alone holds {v/s*100:.0f} percent of this whole top ten'
    if t.get('times'):
        f=max(t['items'],key=lambda d:d['v'][0])
        if f['n']!=it[0]['n']: return f"{f['n']} LOSES THE LEAD",f"{f['n']} starts in front and does not stay there"
    if len(it)>1 and it[1]['v'][-1] and v/it[1]['v'][-1]>=1.8: g=v/it[1]['v'][-1];return f'#1 IS {g:.1f}× AHEAD'.replace('.0×','×'),f'number one is {g:.1f} times ahead of number two'
    return r.choice([*r.sample([('YOU WILL MISS #2','almost nobody guesses number two'),('#3 WILL SURPRISE YOU','wait until you see number three'),('NOBODY GETS ALL THREE','nobody gets all of the top three right'),('GUESS #1 RIGHT NOW','guess number one before it lands')],4),('#1 WINS BY A HAIR','the top spot is very close')][:4 if v/max(1e-9,it[1]['v'][-1])>1.08 else 5])
def by_country(d,row,reg,src,seed,want=10):
    C=S.countries();ok=REG[reg][1];pop=None
    code,title,fmt,emoji,cat,add=row;add=add=='1'
    if not add:                                     # per-person rankings: skip micro-states
        pop={k:v[max(v)] for k,v in S.wb('SP.POP.TOTL').items()}
    raw={k:v for k,v in d.items() if k in C and (not ok or k in ok) and (not pop or pop.get(k,0)>=(1e6 if not ok else 3e5))}
    if len(raw)<6: return None
    r=series(raw,want)
    if not r: return None
    T,o=r;w=d.get('WLD') or d.get('OWID_WRL');w=w.get(T[-1]) if (add and w and reg=='WORLD') else None
    return race(title,REG[reg][0],fmt,[(nm(k),dict(cc=C[k]['cc'],id=S.NUM[C[k]['cc']]),v) for k,v in o.items()],T,f'{src}, {T[0]}–{T[-1]}',cat,emoji,seed,add,w)|{'noun':NOUN.get(code,''),'giants':giants(raw,T[-1])}
# ---------- people
CEL='steven-spielberg george-lucas michael-jordan oprah-winfrey sam-altman tim-cook jay-z taylor-swift kim-kardashian tiger-woods lebron-james tyler-perry jk-rowling cristiano-ronaldo arnold-schwarzenegger bruce-springsteen jerry-seinfeld beyonce-knowles-carter rihanna donald-trump mark-cuban peter-jackson'.split()
# ---------- animals: AnAge name -> emoji
ANI={'Lion':'1f981','Tiger':'1f42f','African bush elephant':'1f418','Giraffe':'1f992','Hippopotamus':'1f99b','White rhinoceros':'1f98f','Polar bear':'1f43b-200d-2744-fe0f','Brown bear':'1f43b','Giant panda':'1f43c','Gorilla':'1f98d','Orangutan':'1f9a7','Gray wolf':'1f43a','Leopard':'1f406','Blue whale':'1f40b','Red kangaroo':'1f998','Koala':'1f428','Domestic cat':'1f408','Domestic dog':'1f415','Domestic cattle':'1f404','Wild boar':'1f417','Domestic goat':'1f410','American beaver':'1f9ab','Bald eagle':'1f985','Barn owl':'1f989','Greater flamingo':'1f9a9','Mallard':'1f986','Nile crocodile':'1f40a','Komodo dragon':'1f98e','Green sea turtle':'1f422','Great white shark':'1f988','House mouse':'1f401','Norway rat':'1f400','Golden hamster':'1f439','Dromedary':'1f42a','Bactrian camel':'1f42b','Llama':'1f999','American bison':'1f9ac','Red fox':'1f98a','Striped skunk':'1f9a8','Mute swan':'1f9a2','Wild turkey':'1f983','African buffalo':'1f403','Harbor seal':'1f9ad','Sea otter':'1f9a6','Western European hedgehog':'1f994','Little brown bat':'1f987','Chimpanzee':'1f412','Human':'1f9cd'}
NICE={'African bush elephant':'ELEPHANT','White rhinoceros':'RHINO','Hippopotamus':'HIPPO','Red kangaroo':'KANGAROO','Domestic cat':'CAT','Domestic dog':'DOG','Domestic cattle':'COW','Domestic goat':'GOAT','American beaver':'BEAVER','Greater flamingo':'FLAMINGO','House mouse':'MOUSE','Norway rat':'RAT','Golden hamster':'HAMSTER','Bactrian camel':'BACTRIAN CAMEL','Striped skunk':'SKUNK','Western European hedgehog':'HEDGEHOG','Little brown bat':'BAT','Green sea turtle':'SEA TURTLE','American bison':'BISON','Great white shark':'GREAT WHITE','African buffalo':'BUFFALO'}
W_,L_,G_,B_,N_='Adult weight (g)','Maximum longevity (yrs)','Gestation/Incubation (days)','Birth weight (g)','Litter/Clutch size'
MET={W_:('HEAVIEST','u KG',.001),L_:('LONGEST-LIVING','u YEARS',1),G_:('LONGEST PREGNANCY / INCUBATION:','u DAYS',1),B_:('BIGGEST BABIES:','u KG',.001),N_:('MOST BABIES AT ONCE:','u',1)}
GRP=[('Class','Mammalia','MAMMALS','1f418'),('Class','Aves','BIRDS','1f985'),('Class','Reptilia','REPTILES','1f40a'),('Class','Amphibia','AMPHIBIANS','1f438'),('Class','Teleostei','BONY FISH','1f41f'),('Class','Chondrichthyes','SHARKS & RAYS','1f988'),('Order','Carnivora','CARNIVORES','1f981'),('Order','Primates','PRIMATES','1f435'),('Order','Rodentia','RODENTS','1f42d'),('Order','Artiodactyla','HOOFED ANIMALS','1f98c'),('Order','Chiroptera','BATS','1f987'),('Order','Diprotodontia','KANGAROOS & KIN','1f998'),('Order','Cetacea','WHALES & DOLPHINS','1f433'),('Order','Lagomorpha','RABBITS & HARES','1f430'),('Order','Perissodactyla','HORSES, RHINOS & TAPIRS','1f40e'),('Family','Felidae','WILD & HOUSE CATS','1f406'),('Family','Canidae','DOG FAMILY','1f43a'),('Family','Ursidae','BEARS','1f43b'),('Family','Bovidae','CATTLE & ANTELOPES','1f402'),('Family','Cervidae','DEER','1f98c'),('Family','Delphinidae','DOLPHINS','1f42c'),('Order','Psittaciformes','PARROTS','1f99c'),('Order','Falconiformes','BIRDS OF PREY','1f985'),('Order','Strigiformes','OWLS','1f989'),('Order','Anseriformes','DUCKS, GEESE & SWANS','1f986'),('Order','Testudines','TURTLES & TORTOISES','1f422'),('Order','Squamata','SNAKES & LIZARDS','1f40d'),('Order','Passeriformes','SONGBIRDS','1f426'),('Family','Mustelidae','WEASELS & OTTERS','1f9a6'),('Family','Cercopithecidae','OLD WORLD MONKEYS','1f412'),('Family','Sciuridae','SQUIRRELS','1f43f')]
KW='sperm whale:1f40b whale:1f433 dolphin:1f42c porpoise:1f42c orca:1f40b seal:1f9ad walrus:1f9ad elephant:1f418 rhino:1f98f hippo:1f99b giraffe:1f992 bison:1f9ac buffalo:1f403 camel:1f42a llama:1f999 alpaca:1f999 zebra:1f993 horse:1f40e donkey:1facf ass:1facf moose:1face deer:1f98c elk:1f98c gorilla:1f98d orangutan:1f9a7 monkey:1f412 macaque:1f412 baboon:1f435 lemur:1f435 gibbon:1f435 sloth:1f9a5 otter:1f9a6 badger:1f9a1 skunk:1f9a8 fox:1f98a wolf:1f43a jackal:1f43a coyote:1f43a dog:1f415 lion:1f981 tiger:1f42f leopard:1f406 jaguar:1f406 cheetah:1f406 cat:1f408 bear:1f43b panda:1f43c kangaroo:1f998 wallaby:1f998 koala:1f428 beaver:1f9ab squirrel:1f43f chipmunk:1f43f rabbit:1f430 hare:1f407 bat:1f987 hedgehog:1f994 mouse:1f401 rat:1f400 hamster:1f439 pig:1f437 boar:1f417 goat:1f410 sheep:1f411 ox:1f402 penguin:1f427 owl:1f989 eagle:1f985 hawk:1f985 vulture:1f985 condor:1f985 parrot:1f99c macaw:1f99c cockatoo:1f99c swan:1f9a2 goose:1fabf duck:1f986 flamingo:1f9a9 dove:1f54a pigeon:1f54a turkey:1f983 peafowl:1f99a crocodile:1f40a alligator:1f40a snake:1f40d python:1f40d boa:1f40d cobra:1f40d viper:1f40d rattlesnake:1f40d anaconda:1f40d turtle:1f422 tortoise:1f422 lizard:1f98e iguana:1f98e gecko:1f98e dragon:1f98e frog:1f438 toad:1f438 salamander:1f98e newt:1f98e shark:1f988 ray:1f988'.split(' ')
KW=[x.replace('_',' ').split(':') for x in ' '.join(KW).replace('sperm whale','sperm_whale').split(' ')]
def aem(n,d): return next((e for w,e in KW if re.search(r'\b'+w+r's?\b',n.lower())),d)
NOUN={'SP.POP.TOTL':'PEOPLE','SP.URB.TOTL':'CITY PEOPLE','MS.MIL.TOTL.P1':'TROOPS','ST.INT.ARVL':'TOURISTS','ST.INT.DPRT':'TRAVELLERS','IS.AIR.PSGR':'PASSENGERS','IS.AIR.DPRT':'TAKEOFFS','IS.SHP.GOOD.TU':'CONTAINERS','IT.CEL.SETS':'PHONES','IT.NET.BBND':'HOME LINES','IT.NET.SECR':'SERVERS','IP.PAT.RESD':'PATENTS','IP.JRN.ARTC.SC':'PAPERS','SL.TLF.TOTL.IN':'WORKERS','IC.BUS.NREG':'NEW FIRMS','EN.FSH.THRD.NO':'SPECIES','EN.MAM.THRD.NO':'SPECIES','EN.BIR.THRD.NO':'SPECIES','number-of-internet-users':'PEOPLE','nuclear-warhead-stockpiles-lines':'WARHEADS','electric-car-sales':'CARS','cumulative-number-of-objects-launched-into-outer-space':'OBJECTS','yearly-number-of-objects-launched-into-outer-space':'OBJECTS'}
# ---------- geography via Wikidata: type, value path, unit, title, emoji, min fame, scale
GEO={'mountain':('wd:Q8502','P2044','u M','TALLEST MOUNTAINS','1f3d4',6,1),'river':('wd:Q4022','P2043','u KM','LONGEST RIVERS','1f30a',12,.001),'island':('wd:Q23442','P2046','u KM²','BIGGEST ISLANDS','1f3dd',8,1e-6)}
GC={'US':'USA','CN':'CHINA','IN':'INDIA','JP':'JAPAN','DE':'GERMANY','FR':'FRANCE','GB':'UK','IT':'ITALY','ES':'SPAIN','CA':'CANADA','BR':'BRAZIL','RU':'RUSSIA','AU':'AUSTRALIA','MX':'MEXICO','ID':'INDONESIA','TR':'TURKEY','CH':'SWITZERLAND','NO':'NORWAY','SE':'SWEDEN','NP':'NEPAL','PK':'PAKISTAN','AR':'ARGENTINA','CL':'CHILE','PE':'PERU','NZ':'NEW ZEALAND','ZA':'SOUTH AFRICA','KR':'SOUTH KOREA','IR':'IRAN','GR':'GREECE','PH':'PHILIPPINES','CO':'COLOMBIA','MY':'MALAYSIA','AE':'UAE','PL':'POLAND','UA':'UKRAINE','FI':'FINLAND','IS':'ICELAND','EG':'EGYPT','NG':'NIGERIA','KE':'KENYA','VN':'VIETNAM','TH':'THAILAND','AT':'AUSTRIA','RO':'ROMANIA','NL':'NETHERLANDS'}
QID=dict(US='Q30',CN='Q148',IN='Q668',JP='Q17',DE='Q183',FR='Q142',GB='Q145',IT='Q38',ES='Q29',CA='Q16',BR='Q155',RU='Q159',AU='Q408',MX='Q96',ID='Q252',TR='Q43',CH='Q39',NO='Q20',SE='Q34',NP='Q837',PK='Q843',AR='Q414',CL='Q298',PE='Q419',NZ='Q664',ZA='Q258',KR='Q884',IR='Q794',GR='Q41',PH='Q928',CO='Q739',MY='Q833',AE='Q878',PL='Q36',UA='Q212',FI='Q33',IS='Q189',EG='Q79',NG='Q1033',KE='Q114',VN='Q881',TH='Q869',AT='Q40',RO='Q218',NL='Q55')
# ---------- football
FT={'England':'gb-eng','Scotland':'gb-sct','Wales':'gb-wls','Northern Ireland':'gb-nir','United States':'us','South Korea':'kr','North Korea':'kp','Ivory Coast':'ci','DR Congo':'cd','Iran':'ir','Russia':'ru','Turkey':'tr','Egypt':'eg','Venezuela':'ve','Vietnam':'vn','Republic of Ireland':'ie','China PR':'cn','China':'cn','Czech Republic':'cz','Slovakia':'sk','Syria':'sy','Bosnia and Herzegovina':'ba','Cape Verde':'cv','Congo':'cg','Hong Kong':'hk','Gambia':'gm','Yemen':'ye','Curaçao':'cw','Palestine':'ps','Taiwan':'tw','Kosovo':'xk','Laos':'la','Brunei':'bn','Kyrgyzstan':'kg','Bahamas':'bs','Guadeloupe':'gp','Martinique':'mq'}
def ft(t):
    if t in FT: return FT[t]
    return next((c['cc'] for c in S.countries().values() if c['n']==t),None)
TEAMS='Brazil Argentina Germany France England Spain Italy Netherlands Portugal Uruguay Belgium Croatia Mexico|United States|Japan|South Korea|Morocco|Senegal|Nigeria|Egypt|Cameroon|Ghana|Colombia|Chile|Peru|Paraguay|Ecuador|Denmark|Sweden|Switzerland|Poland|Austria|Hungary|Scotland|Wales|Turkey|Russia|Iran|Saudi Arabia|Australia|India|Canada|Costa Rica|Algeria|Tunisia|Ivory Coast|Greece|Norway|Serbia|Czech Republic'.split('|');TEAMS=TEAMS[0].split()+TEAMS[1:]
FR=[('ALL MATCHES',None),('AT THE WORLD CUP','FIFA World Cup'),('IN WORLD CUP QUALIFYING','FIFA World Cup qualification'),('AT THE EUROS','UEFA Euro'),('AT THE COPA AMÉRICA','Copa América'),('AT THE AFRICA CUP','African Cup of Nations'),('AT THE ASIAN CUP','AFC Asian Cup'),('AT THE GOLD CUP','Gold Cup'),('IN FRIENDLIES','Friendly'),('IN THE NATIONS LEAGUE','UEFA Nations League')]
NOC={'GER':'de','GDR':'de','FRG':'de','URS':'ru','RUS':'ru','EUN':'ru','TCH':'cz','YUG':'rs','SCG':'rs','BOH':'cz','NED':'nl','SUI':'ch','DEN':'dk','GRE':'gr','POR':'pt','BUL':'bg','CRO':'hr','SLO':'si','LAT':'lv','RSA':'za','CHI':'cl','URU':'uy','PAR':'py','IRI':'ir','MGL':'mn','TPE':'tw','INA':'id','MAS':'my','PHI':'ph','VIE':'vn','NGR':'ng','ALG':'dz','ZIM':'zw','KSA':'sa','UAE':'ae','KUW':'kw','PUR':'pr','HAI':'ht','BAH':'bs','GUA':'gt','CRC':'cr'}
NON={'de':'GERMANY','ru':'RUSSIA / USSR','cz':'CZECHIA / CZECHOSLOVAKIA','rs':'SERBIA / YUGOSLAVIA','tw':'CHINESE TAIPEI','us':'USA','gb':'GREAT BRITAIN','kr':'SOUTH KOREA','kp':'NORTH KOREA'}
# ---------- country v country rounds
RND=[('SP.POP.TOTL','POPULATION','n'),('NY.GDP.MKTP.CD','ECONOMY (GDP)','$'),('NY.GDP.PCAP.CD','GDP PER PERSON','$'),('MS.MIL.XPND.CD','MILITARY BUDGET','$'),('MS.MIL.TOTL.P1','ARMED FORCES','n'),('SP.DYN.LE00.IN','LIFE EXPECTANCY','u YEARS'),('AG.SRF.TOTL.K2','LAND SIZE','u KM²'),('IT.NET.USER.ZS','PEOPLE ONLINE','%'),('AG.LND.FRST.K2','FOREST AREA','u KM²'),('NE.EXP.GNFS.CD','EXPORTS','$'),('IS.AIR.PSGR','AIRLINE PASSENGERS','n'),('SP.URB.TOTL.IN.ZS','CITY DWELLERS','%'),('IP.JRN.ARTC.SC','SCIENCE PAPERS','n'),('FI.RES.TOTL.CD','NATIONAL RESERVES','$')]
STAR=s('USA CHN IND RUS GBR FRA DEU JPN BRA ITA CAN KOR MEX ESP AUS TUR SAU IRN PAK IDN EGY ZAF NGA ARG UKR POL SWE CHE NLD ISR GRC NPL BGD VNM PHL THA MYS SGP ARE QAT KEN ETH MAR COL CHL PER NZL NOR IRL PRT')
def d2(a,b): return dict(a=a,b=b)
def named(sp,sub):
    # in the finished plan 't' holds the chart type, so the title comes from the full name
    f=sp.get('_','');return f[:-len(sub)].strip() if f.endswith(sub) else f or sp['t']
def build(sp):
    k=sp['k'];sd=sp['s']
    if k=='wb':
        row=next(r for r in WB if r[0]==sp['i']);D=S.wb(sp['i'])
        if sp['i'][:3]=='ST.': D={k:{y:x for y,x in v.items() if y<2020} for k,v in D.items()};D={k:v for k,v in D.items() if v}   # leave out the Covid shutdown
        return by_country(D,row,sp['r'],'World Bank',sd)
    if k=='ow':
        row=next(r for r in OW if r[0]==sp['i']);i=sp['i']
        d=S.owid(EN,i[2:]) if i[:2]=='E:' else S.owid(CO,i[2:]) if i[:2]=='C:' else S.owid(GR%i,None)
        return by_country(d,row,sp['r'],'Our World in Data',sd)
    if k=='gu':
        import guess;return guess.build(sp,sd,sys.modules[__name__])
    if k in('gr','so'):
        import legends as LG;return LG.GO[k](sp,sd,sys.modules[__name__])
    if k in TR.GO: return TR.GO[k](sp,sd,sys.modules[__name__])
    if k=='wv':
        g=FA.group(sp['g']);W={x[0]:x for x in g['who']};P=[W[sp['a']],W[sp['b']]];D=[FA.reads(x[1]) for x in P];e=FA.end();M=sorted(set(D[0])&set(D[1]));R=[]
        if len(M)<13 or e not in M or min(sum(d.values()) for d in D)<3e5: return None
        old=M[0]<=2016*12+6;y0=M[0]//12+(M[0]%12>0 and not old);yr=lambda d:sum(v for m,v in d.items() if m>e-12);S0=[[m for m in M if D[i][m]>D[1-i][m]] for i in(0,1)]
        def add(t,a,b,f):
            if a or b: R.append(dict(t=t,a=sig(a),b=sig(b),fmt=f))
        add('VIEWS IN '+datetime.date(2000,e%12+1,1).strftime('%B').upper(),D[0][e],D[1][e],'n');add('VIEWS IN 12 MONTHS',yr(D[0]),yr(D[1]),'n');add(f'VIEWS SINCE {max(2016,M[0]//12)}',sum(D[0][m] for m in M),sum(D[1][m] for m in M),'n')
        add('BIGGEST MONTH EVER',max(D[0].values()),max(D[1].values()),'n');add('MONTHS IN THE LEAD',len(S0[0]),len(S0[1]),'n MONTHS')
        if sp['g']=='foot':
            G=FA.cupgoals();a,b=[G.get(x[1],0) for x in P]
            if a and b: R.pop(1);add('WORLD CUP GOALS',a,b,'n GOALS')
        l=FA.tongues([x[1] for x in g['who']]);l=[l[g['who'].index(x)] for x in P]
        if min(l)>1: add('LANGUAGES ON WIKIPEDIA',*l,'n')
        if len(R)<5: return None
        return dict(vs=[dict(n=x[0],**FA.look(sp['g'],x)) for x in P],rounds=R[:6],title=f"{P[0][0]} VS {P[1][0]}",sub='FAME BATTLE: WIKIPEDIA VIEWS',source=f"Wikipedia page views, {max(2016,M[0]//12)}–{e//12}"+(' and match records' if any('GOALS' in x['t'] for x in R) else ''),cat=g['cat'],emoji=g['em'])
    if k in('wr','wt'):
        g=FA.group(sp['g']);e=FA.end();raw={};by={x[0]:x for x in g['who']}
        for x in g['who']:
            try: d=FA.reads(x[1])
            except RuntimeError: continue
            if e in d and len(d)>14: raw[x[0]]=d
        if len(raw)<8: return None
        a=2016*12+(11 if k=='wr' else 0);T=list(range(a,e+1));V={}
        for n,d in raw.items():
            if k=='wr': V[n]=[sum(d.get(m-j,0) for j in range(12)) for m in T]
            else:
                z=0;v=[]
                for m in T: z+=d.get(m,0);v.append(z)
                V[n]=v
        q=race(g['title'],'BY YEARLY WIKIPEDIA VIEWS' if k=='wr' else 'BY ALL WIKIPEDIA VIEWS SINCE 2016','n',[(n,FA.look(sp['g'],by[n]),v) for n,v in V.items()],T,f'Wikipedia page views, 2016–{e//12}',g['cat'],g['em'],sd,False)
        q['months']=1;q['noun']='VIEWS';q['facts']=[[x.replace(str(T[0]),str(T[0]//12)) for x in f] for f in q['facts']];return q
    if k=='c2':
        C=S.countries();a,b=sp['a'],sp['b'];R=[]
        for i,t,f in RND:
            if t not in sp['q']: continue
            d=S.wb(i);
            if a in d and b in d:
                ya,yb=max(d[a]),max(d[b])
                if min(ya,yb)>=2016: R.append(dict(t=t,a=sig(d[a][ya]),b=sig(d[b][yb]),fmt=f))
        if len(R)<5: return None
        av=lambda x:dict(n=nm(x),cc=C[x]['cc'],id=S.NUM[C[x]['cc']]);return dict(vs=[av(a),av(b)],rounds=R[:6],title=f'{nm(a)} VS {nm(b)}',sub='COUNTRY BATTLE',source='World Bank, latest year for each number',cat='battle',emoji='1f94a')
    if k=='f2':
        a,b=sp['a'],sp['b'];M=[m for m in S.football() if {m['home_team'],m['away_team']}=={a,b} and m['home_score'].isdigit()]
        if len(M)<6: return None
        X={a:collections.Counter(),b:collections.Counter()}
        for m in M:
            for t,g,o,h in((m['home_team'],int(m['home_score']),int(m['away_score']),1),(m['away_team'],int(m['away_score']),int(m['home_score']),0)):
                c=X[t];c['WINS']+=g>o;c['GOALS']+=g;c['CLEAN SHEETS']+=o==0;c['BIGGEST WIN MARGIN']=max(c['BIGGEST WIN MARGIN'],g-o);c['MOST GOALS IN A GAME']=max(c['MOST GOALS IN A GAME'],g);c['WINS SINCE 2000']+=(g>o and m['date']>='2000')
        R=[dict(t=t,a=X[a][t],b=X[b][t],fmt='n') for t in('WINS','GOALS','CLEAN SHEETS','MOST GOALS IN A GAME','BIGGEST WIN MARGIN','WINS SINCE 2000')]
        return dict(vs=[dict(n=a.upper(),cc=ft(a)),dict(n=b.upper(),cc=ft(b))],rounds=R,title=f'{a} VS {b}'.upper(),sub=f'{len(M)} MATCHES SINCE {M[0]["date"][:4]}',source=f'international_results dataset, to {M[-1]["date"]}',cat='football',emoji='26bd')
    if k=='a2':
        D={x['Common name']:x for x in S.animals() if x['Common name'] in ANI};A,Bb=D[sp['a']],D[sp['b']];R=[]
        for key,t,f,m in((W_,'BODY WEIGHT','u KG',.001),(L_,'LONGEST LIFE RECORDED','u YEARS',1),(G_,'PREGNANCY / INCUBATION','u DAYS',1),(B_,'BABY WEIGHT','u KG',.001),(N_,'BABIES AT ONCE','u',1),('Female maturity (days)','DAYS TO GROW UP','u DAYS',1)):
            if key==W_ and 'Tiger' in(sp['a'],sp['b']): continue  # the database holds a small female average here
            if A[key] and Bb[key]: R.append(dict(t=t,a=sig(float(A[key])*m,4),b=sig(float(Bb[key])*m,4),fmt=f))
        if len(R)<4: return None
        n=lambda x:NICE.get(x,x.upper());return dict(vs=[dict(n=n(sp['a']),em=ANI[sp['a']]),dict(n=n(sp['b']),em=ANI[sp['b']])],rounds=R,title=f"{n(sp['a'])} VS {n(sp['b'])}",sub='ANIMAL BATTLE',source='AnAge animal database (HAGR)',cat='animals',emoji='1f43e')
    if k=='ar':
        g=GRP[sp['g']];t,f,m=MET[sp['m']];D=[x for x in S.animals() if x[g[0]]==g[1] and x[sp['m']] and x['Common name'] and (sp['m']!=L_ or x['Data quality'] not in('low','questionable'))]
        D={x['Common name']:float(x[sp['m']])*m for x in D};D=sorted(D.items(),key=lambda x:-x[1])[:10]
        if len(D)<8 or D[0][1]<=0 or len({round(v,3) for _,v in D[:3]})<2: return None
        if D[0][1]<1: f='u G';D=[(n,v*1000) for n,v in D]
        v=staged([x[1] for x in D],sd);return race(f'{t} {g[2]}','ANIMAL RANKING',f,[(n.upper(),dict(em=ANI.get(n) or aem(n,g[3])),v[i]) for i,(n,_) in enumerate(D)],None,'AnAge animal database (HAGR)','animals',g[3],sd,static=True)
    if k=='p2':
        J=S.rich();by={p['uri']:p for p in J['list']};R=[];P=[];today=max(S.rich_hist(sp['a']))
        for u in(sp['a'],sp['b']):
            h=S.rich_hist(u);i=S.rich_info(u);d=sorted(h);now=h[d[-1]][1]*1e6;yr=str(int(d[-1][:4])-1)+d[-1][4:];ago=[x for x in d if x<=yr];born=datetime.date.fromisoformat(i['birthDate']);days=(datetime.date.fromisoformat(d[-1])-born).days
            P.append(dict(n=re.sub(r' & family| Knowles-Carter','',i['name']).upper(),cc=i['citizenship'],em=who(u,i),now=now,ago=h[ago[-1]][1]*1e6 if ago else 0,peak=max(x[1] for x in h.values())*1e6,rk=min(x[0] for x in h.values()),age=days//365.25,day=now/days,up=max(x[2] for x in h.values())*1e6))
        a,b=P
        for t,q,f in(('NET WORTH NOW','now','$'),('NET WORTH A YEAR AGO','ago','$'),('HIGHEST EVER NET WORTH','peak','$'),('BIGGEST ONE-DAY GAIN','up','$'),('WEALTH PER DAY ALIVE','day','$'),('AGE','age','u YEARS')):
            if a[q] and b[q]: R.append(dict(t=t,a=sig(a[q]),b=sig(b[q]),fmt=f))
        if len(R)<5: return None
        return dict(vs=[dict(n=x['n'],cc=x['cc'],em=x['em'],person=1) for x in P],rounds=R,title=f"{a['n']} VS {b['n']}",sub='NET WORTH BATTLE',source=f'Forbes real-time estimates, {today}',cat='people',emoji='1f4b0')
    if k in('pr','ph'):
        J=S.rich();L=[p for p in J['list'] if match(p,sp['f'])][:24 if k=='ph' else 10]
        if len(L)<6: return None
        n=lambda p:re.sub(r' & family| Knowles-Carter','',p['name']).upper();av=lambda p:dict(cc=p['citizenship'],em=who(p['uri'],p),person=1)
        if k=='pr': v=staged([p['networth']*1e6 for p in L],sd);return race(named(sp,'BY NET WORTH'),'BY NET WORTH','$',[(n(p),av(p),v[i]) for i,p in enumerate(L)],None,f"Forbes real-time estimates, {J['date']}",'people','1f4b0',sd,True,static=True)
        raw={};
        for p in L[:16]:
            h=S.rich_hist(p['uri']);
            raw[p['uri']]={}
            for d,x in h.items(): y,m=int(d[:4]),int(d[5:7]);raw[p['uri']][y*12+m-1]=x[1]*1e6
        r=series(raw,10,span=84)
        if not r: return None
        T,o=r;by={p['uri']:p for p in L};q=race(named(sp,'NET WORTH RACE'),'NET WORTH RACE','$',[(n(by[u]),av(by[u]),v) for u,v in o.items()],T,'Forbes real-time estimates','people','1f4b0',sd,True)
        q['months']=1;q['facts']=[[x.replace(str(T[0]),str(T[0]//12)) for x in f] for f in q['facts']];return q
    if k=='bc':
        J=S.rich();c=collections.Counter(p['citizenship'] for p in J['list'] if match(p,sp['f'])).most_common(10)
        if len(c)<6: return None
        CC={x['cc']:nm(i) for i,x in S.countries().items()};CC['tw']='TAIWAN';v=staged([x[1] for x in c],sd)
        return race(named(sp,'BY COUNTRY'),'BY COUNTRY','n PEOPLE',[(CC.get(a,a.upper()),dict(cc=a,id=S.NUM.get(a)),v[i]) for i,(a,_) in enumerate(c)],None,f"Forbes real-time list, {J['date']}",'people','1f911',sd,True,static=True)
    if k=='gc':
        D={}
        for r in S.cities():
            if r[8]==sp['c'] and r[7] not in('PPLX','PPLH','PPLQ','PPLW') and r[1] not in('Brooklyn','Queens','Manhattan','The Bronx','Bronx','Staten Island'): D[r[2]]=max(D.get(r[2],0),int(r[14]))
        D=sorted(D.items(),key=lambda x:-x[1])[:10]
        if len(D)<8: return None
        v=staged([x[1] for x in D],sd);return race('BIGGEST CITIES',f"IN {GC[sp['c']]}",'n PEOPLE',[(n.upper(),dict(em='1f306',cc=sp['c'].lower()),v[i]) for i,(n,_) in enumerate(D)],None,'GeoNames, city limits where available','places','1f306',sd,static=True)
    if k=='gw':
        q,p,f,t,em,fame,sc=GEO[sp['g']];c=sp['c']
        norm=f'?i p:{p} ?st.?st a wikibase:BestRank;psn:{p}/wikibase:quantityAmount ?v.' if f[0]=='u' else f'?i wdt:{p} ?v.'
        typ=q
        rows=S.wikidata('SELECT ?iLabel (MAX(?v) AS ?x) WHERE{VALUES ?t{%s} ?i wdt:P31 ?t;wdt:P17 wd:%s;wikibase:sitelinks ?s.%s FILTER(?s>=%d)FILTER NOT EXISTS{?i wdt:P576 []}SERVICE wikibase:label{bd:serviceParam wikibase:language "en".}}GROUP BY ?i ?iLabel ORDER BY DESC(?x) LIMIT 14'%(typ,QID[c],norm,fame))
        D={}
        for r in rows:
            if not re.match(r'^Q\d+$|.*(metropolitan|urban area|county|region)',r['iLabel'],re.I): D[re.sub(r'\s*\(.*','',r['iLabel'])]=max(float(r['x'])*sc,D.get(r['iLabel'],0))
        D=sorted(D.items(),key=lambda x:-x[1])[:10]
        if len(D)<7: return None
        v=staged([x[1] for x in D],sd);return race(t,f'IN {GC[c]}',f,[(n.upper(),dict(em=em,cc=c.lower()),v[i]) for i,(n,_) in enumerate(D)],None,'Wikidata','places',em,sd,static=True)
    if k=='fr':
        name,tour=FR[sp['c']];key=sp['m'];fr,to=sp.get('y',[1872,2100]);raw=collections.defaultdict(collections.Counter);Y=set()
        for m in S.football():
            y=int(m['date'][:4])
            if (tour and m['tournament']!=tour) or not fr<=y<=to or not m['home_score'].isdigit(): continue
            Y.add(y);h,a=int(m['home_score']),int(m['away_score'])
            for t,g,o in((m['home_team'],h,a),(m['away_team'],a,h)):
                if ft(t): raw[t][y]+={'w':g>o,'g':g,'c':o==0}[key]
        if len(raw)<8: return None
        T=list(range(min(Y),max(Y)+1));cum={}
        for t,c in raw.items():
            z=0;v=[]
            for y in T: z+=c[y];v.append(z)
            cum[t]=v
        keep=set()
        for i in range(len(T)): keep|=set(sorted(cum,key=lambda t:-cum[t][i])[:10])
        keep=sorted(keep,key=lambda t:-cum[t][-1])[:24];ti={'w':'MOST FOOTBALL WINS','g':'MOST GOALS SCORED','c':'MOST CLEAN SHEETS'}[key]
        return race(ti,name+(f' {T[0]}–{T[-1]}' if 'y' in sp else ''),{'w':'n WINS','g':'n GOALS','c':'n GAMES'}[key],[(t.upper(),dict(cc=ft(t),id=S.NUM.get(ft(t))),cum[t]) for t in keep],T,f'international_results dataset, {T[0]}–{T[-1]}','football','26bd',sd,True)
    if k in('or','oa'):
        O=[r for r in S.olympics() if r['Medal']!='NA' and (not sp.get('p') or r['Sport']==sp['p']) and (not sp.get('x') or r['Sex']==sp['x']) and (not sp.get('g') or r['Medal']==sp['g'])]
        i3={**{a:b[0] for a,b in S.I3.items()},**NOC};sub='AT THE OLYMPICS'+(' (WOMEN)' if sp.get('x')=='F' else ' (MEN)' if sp.get('x')=='M' else '');word={'Gold':'GOLD MEDALS'}.get(sp.get('g'),'MEDALS')
        ev={};
        for r in O:
            c=i3.get(r['NOC'])
            if not c: continue
            key=(r['ID'],r['Name'],c) if k=='oa' else c
            ev.setdefault(key,set()).add((int(r['Year']),r['Event'],r['Medal'],r['ID'] if k=='oa' else ''))
        if len(ev)<8: return None
        Y=sorted({e[0] for v in ev.values() for e in v});T=list(range(Y[0],Y[-1]+1));cum={a:[sum(e[0]<=y for e in v) for y in T] for a,v in ev.items() if len(v)>(2 if k=='oa' else 0)}
        if len(cum)<8: return None
        keep=set()
        for i in range(0,len(T),2): keep|=set(sorted(cum,key=lambda t:-cum[t][i])[:10])
        keep|=set(sorted(cum,key=lambda t:-cum[t][-1])[:10]);keep=sorted(keep,key=lambda t:-cum[t][-1])[:24];CC={x['cc']:nm(i) for i,x in S.countries().items()}
        def per(n): n=re.sub(r'\(.*?\)|"[^"]*"|,.*','',n).split();return (n[0]+' '+n[-1]).upper()
        rows=[((per(a[1]) if k=='oa' else NON.get(a,CC.get(a,a.upper()))),dict(cc=a[2] if k=='oa' else a,id=S.NUM.get(a) if k=='or' else None),cum[a]) for a in keep]
        nmz=(sp.get('p') or 'ALL SPORTS').upper();return race(f'MOST {nmz} {word}' if k=='or' else f'GREATEST {nmz} ATHLETES' ,sub if k=='or' else 'BY OLYMPIC MEDALS',('n GOLDS' if sp.get('g') else 'n MEDALS'),rows,T,f'Olympic history dataset, {T[0]}–{T[-1]}','olympics','1f3c5',sd,k=='or')
def who(u,i):
    ind=(i.get('industry') or [''])[0];src=' '.join(i.get('source') or []).lower()
    return '1f3a4' if 'music' in src else '1f3c0' if u in('michael-jordan','lebron-james') else '26f3' if 'golf' in src else '26bd' if 'ronaldo' in u else {'media-entertainment':'1f3ac','sports':'1f3c6','technology':'1f4bb','finance-investments':'1f4c8','fashion-retail':'1f6cd','food-beverage':'1f354','automotive':'1f697','energy':'1f6e2','real-estate':'1f3e2','healthcare':'1f3e5','metals-mining':'26cf','telecom':'1f4e1','logistics':'1f6a2','manufacturing':'1f3ed','gambling-casinos':'1f3b0','construction-engineering':'1f3d7','diversified':'1f310','service':'1f6ce'}.get(ind,'1f4b0')
def match(p,f):
    a=p.get('age') or 0
    return all({'c':lambda v:p['citizenship']==v,'i':lambda v:v in p['industry'],'g':lambda v:p['gender']==v,'lo':lambda v:a>=v,'hi':lambda v:0<a<=v,'u':lambda v:p['uri'] in v,'src':lambda v:any(v.lower() in x.lower() for x in p['source'])}[k](v) for k,v in f.items())
IND={'technology':'TECH','finance-investments':'FINANCE','manufacturing':'MANUFACTURING','fashion-retail':'FASHION & RETAIL','healthcare':'HEALTHCARE','food-beverage':'FOOD & DRINK','diversified':'CONGLOMERATE','real-estate':'REAL ESTATE','media-entertainment':'MEDIA & ENTERTAINMENT','energy':'ENERGY','metals-mining':'MINING','automotive':'CAR','logistics':'SHIPPING','construction-engineering':'CONSTRUCTION','service':'SERVICE','sports':'SPORTS','telecom':'TELECOM','gambling-casinos':'CASINO'}
POL='michael-bloomberg donald-trump howard-lutnick andrej-babis najib-mikati bidzina-ivanishvili binod-chaudhary thaksin-shinawatra aziz-akhannouch petro-poroshenko'.split()
# ---------- the year plan
def pools(rnd):
    P=collections.defaultdict(list)
    imp={'WORLD':0,'EUROPE':1,'ASIA':1,'AFRICA':2,'AMERICAS':1,'MIDEAST':3,'G20':2,'LATAM':3,'SEASIA':3}
    for r in WB:
        for g in REG: (P['mil'] if r[4]=='military' else P['wb']).append((imp[g]+rnd.random()*1.5,dict(k='wb',i=r[0],r=g)))
    for r in OW:
        for g in REG:
            if ('nuclear-warhead' in r[0] or 'electric-car' in r[0] or 'working-hours' in r[0]) and g not in('WORLD','EUROPE','G20'): continue
            (P['mil'] if r[4]=='military' else P['ow']).append((imp[g]+rnd.random()*1.5,dict(k='ow',i=r[0],r=g)))
    for a,b in itertools.combinations(STAR,2): P['c2'].append(((STAR.index(a)+STAR.index(b))/12+rnd.random()*3,dict(k='c2',a=a,b=b,q=['POPULATION','ECONOMY (GDP)']+rnd.sample([x[1] for x in RND[2:]],7))))
    for a,b in itertools.combinations(TEAMS,2): P['f2'].append(((TEAMS.index(a)+TEAMS.index(b))/10+rnd.random()*3,dict(k='f2',a=a,b=b)))
    wt={x:i for i,x in enumerate(ANI)}
    for a,b in itertools.combinations(ANI,2): P['a2'].append((rnd.random(),dict(k='a2',a=a,b=b)))
    for gi in range(len(GRP)):
        for m in MET: P['ar'].append((rnd.random(),dict(k='ar',g=gi,m=m)))
    J=S.rich()['list'];top=[p['uri'] for p in J[:45]];ppl=list(dict.fromkeys(CEL+top))
    for a,b in itertools.combinations(ppl,2):
        ia,ib=ppl.index(a),ppl.index(b);same=(a in CEL)==(b in CEL);P['p2'].append(((0 if same else 4)+(ia+ib)/40+rnd.random()*2.5,dict(k='p2',a=a,b=b)))
    add=lambda k,t,f:P['pr'].append((rnd.random(),dict(k=k,t=t,f=f)))
    cn={x['cc']:nm(i) for i,x in S.countries().items()};cnt=collections.Counter(p['citizenship'] for p in J)
    for c,n in cnt.items():
        if n>=8 and c in cn: add('pr',f'RICHEST PEOPLE FROM {cn[c]}',{'c':c})
        if n>=25 and c in cn: add('ph',f'RICHEST PEOPLE FROM {cn[c]}: THE RACE',{'c':c})
    for i,t in IND.items():
        add('pr',f'RICHEST {t} BILLIONAIRES',{'i':i});add('ph',f'{t} BILLIONAIRES: THE RACE',{'i':i});add('bc',f'MOST {t} BILLIONAIRES',{'i':i})
        for c in('us','cn','in','de','gb','it','fr'):
            if sum(match(p,{'i':i,'c':c}) for p in J)>=8: add('pr',f'RICHEST {t} BILLIONAIRES IN {cn[c]}',{'i':i,'c':c})
    for t,f in(('RICHEST WOMEN',{'g':'f'}),('RICHEST PEOPLE UNDER 40',{'hi':40}),('RICHEST PEOPLE UNDER 50',{'hi':50}),('RICHEST PEOPLE OVER 80',{'lo':80}),('RICHEST PEOPLE OVER 90',{'lo':90}),('RICHEST PEOPLE ALIVE',{}),('RICHEST CELEBRITIES',{'u':CEL}),('RICHEST PEOPLE IN POLITICS',{'u':POL}),('RICHEST WOMEN IN TECH',{'g':'f','i':'technology'}),('RICHEST CRYPTO BILLIONAIRES',{'src':'crypto'}),('RICHEST HEDGE FUND BOSSES',{'src':'hedge fund'}),('RICHEST GOOGLE BILLIONAIRES',{'src':'google'}),('RICHEST VIDEO GAME BILLIONAIRES',{'src':'games'}),('RICHEST REAL ESTATE WOMEN',{'g':'f','i':'real-estate'}),('RICHEST AI BILLIONAIRES',{'src':'AI'})):
        add('pr',t,f);add('ph',t+': THE RACE',f)
    for t,f in(('MOST BILLIONAIRES',{}),('MOST WOMEN BILLIONAIRES',{'g':'f'}),('MOST BILLIONAIRES UNDER 50',{'hi':50}),('MOST BILLIONAIRES OVER 80',{'lo':80})): add('bc',t,f)
    for g in GEO:
        for c in GC: P['gw'].append((list(GC).index(c)/14+rnd.random()*2,dict(k='gw',g=g,c=c)))
    for c in GC: P['gc'].append((rnd.random(),dict(k='gc',c=c)))
    for c in range(len(FR)):
        for m in 'wgc': P['sp'].append((rnd.random(),dict(k='fr',c=c,m=m)))
    for y in range(1920,2021,10):
        for m in 'wg': P['sp'].append((rnd.random(),dict(k='fr',c=0,m=m,y=[y,y+9])))
    sports=[x for x,_ in collections.Counter(r['Sport'] for r in S.olympics() if r['Medal']!='NA').most_common(42)]
    for q in [None]+sports:
        for z in({}, {'g':'Gold'},{'x':'F'},{'x':'M'}): P['sp'].append((rnd.random(),dict(k='or',p=q,**z)))
        for z in({}, {'x':'F'}): P['sp'].append((rnd.random(),dict(k='oa',p=q,**z)))
    for v in P.values(): v.sort(key=lambda x:x[0])
    return {k:[x[1] for x in v] for k,v in P.items()}
VSK={'so','st','c2','f2','a2','p2','wv','jv'};CTRY={'wb','ow','bc','or','fr'}
def plan(seed=2027,days=365,check=True):
    rnd=random.Random(seed);P=pools(rnd);good=collections.defaultdict(list);seen=set();bad=0
    need=dict(gc=45,wb=640,ow=300,mil=70,c2=190,f2=130,a2=230,ar=110,p2=180,pr=170,gw=14,sp=250);n=0
    for k,q in need.items():
        for sp in P[k]:
            if len(good[k])>=q: break
            sp['s']=n=n+1
            try: t=build(sp)
            except Exception as e: t=None;print('skip',k,sp,repr(e)[:120],file=sys.stderr)
            if not t or t['title']+t['sub'] in seen: bad+=1;continue
            seen.add(t['title']+t['sub']);sp['_']=t['title']+' '+t['sub'];sp['add']=t.get('additive',False);sp['n']=len(t.get('items',[]));sp['fl']=bool(t.get('items') and all(x.get('cc') for x in t['items']));good[k].append(sp)
        print(k,len(good[k]),'of',q,file=sys.stderr)
    for v in good.values(): rnd.shuffle(v)
    # six different lanes a day
    lanes=[['wb'],['c2','f2'],['a2','ar'],['p2','pr'],['ow','mil'],['sp','sp','gw','gc','wb']];out=[];last={}
    for d in range(days):
        day=[]
        for ln in lanes:
            ks=[k for k in ln if good[k]] or [k for k in good if good[k]];w=[len(good[k]) for k in ks];k=rnd.choices(ks,w)[0]
            v=good[k];j=next((i for i,x in enumerate(v[:60]) if d-last.get(x.get('i') or x.get('a') or x.get('p') or x.get('g'),-99)>6),0);sp=v.pop(j);last[sp.get('i') or sp.get('a') or sp.get('p') or sp.get('g')]=d
            day.append(sp)
        st=['race','columns','bubbles','pie','race','columns','bubbles'];rnd.shuffle(st)
        for sp in day:
            if sp['k'] in VSK: sp['t']='versus'
            else:
                c=[x for x in st if (x!='pie' or sp['add']) and x not in[z.get('t') for z in day]] or ['race'];sp['t']=c[0]
                if sp['k'] in('wb','ow') and d%5==2 and 'towers' not in[z.get('t') for z in day] and sp['fl']: sp['t']='towers'
            sp['th']=rnd.randrange(8)
        rnd.shuffle(day);out.append(day)
    reserve=[x for v in good.values() for x in v]
    for sp in reserve: sp['t']='versus' if sp['k'] in VSK else 'race';sp['th']=rnd.randrange(8)
    return dict(days=out,reserve=reserve)
# ---------- words
HOOK=['Did you guess #1? 👀','Pause at the podium… were you right?','The ending surprised us 😳','Wait for the final 10 seconds 🔥','Nobody expects who takes 3rd place 👇','Watch how fast the lead changes 🏁','Guess the winner before it drops ⬇️','One of these will shock you 🤯','Your guess vs the data. Who wins?','Blink and you miss the overtake ⚡','Only a few people get the whole top 3 right 🏆','Sound on for this one 🔊']
HVS=['Call the winner before round 1 👀','Closer than you think 😳','It flips in the last rounds 🔥','Round by round, number by number 🥊','Your pick vs the data. Who wins?','Do not skip to the end 🤐','Most people pick the wrong side 🤯','Sound on for this one 🔊','One round changes everything ⚡','Pick a side now. No switching 😤']
ASK=['Who did you think would win? Comment below 💬','Is your country on the list? Tell us where you are watching from 🌍','What should we race next? Best idea gets made 👇','What place did you expect your favourite to finish in?','Drop your top 3 guess in the comments ✍️','Which result surprised you most?','Agree with this ranking? Let us know 👇','What would you add to this list?']
AVS=['Pick a side: {a} or {b}? 👇','{a} or {b}? Comment your pick 💬','Were you team {a} or team {b}?','Did {w} deserve it? Tell us below 👇']
TAG=dict(usa='#usa #america #unitedstates',legends='#football #soccer #footballlegends',population='#population #demographics',life='#life #health #worldfacts',money='#money #economy #wealth',trade='#trade #economy #business',industry='#industry #manufacturing',food='#food #farming #foodfacts',work='#work #jobs #economy',military='#military #defense #army',travel='#travel #tourism #travelfacts',tech='#technology #tech #innovation',nature='#nature #planet #environment',pollution='#pollution #climate #environment',energy='#energy #power #electricity',education='#education #school #students',society='#society #world',space='#space #satellite #science',animals='#animals #wildlife #animalfacts #nature',people='#networth #billionaire #rich #forbes',places='#geography #travel #amazingplaces',football='#football #soccer #worldcup #footballfacts',olympics='#olympics #sports #medals #athletes',battle='#versus #countrycomparison #geography',fame='#popculture #famous',sport='#sports #athletes',jobs='#jobs #salary #career #money',film='#movies #cinema #boxoffice',game='#gaming #videogames #gamer',social='#socialmedia #youtube #viral',music='#music #spotify #songs')
credit=lambda t:(t['note']+'\n' if t.get('note') else '')+('Photos: '+', '.join(t['credits'])+', via Wikimedia Commons\n' if t.get('credits') else '')
def label(s):
    s=s.capitalize().replace('gdp','GDP').replace('Gdp','GDP').replace('co2','CO2')
    for w in('Wikipedia','World Cup','November','December','January','February','March','April','May','June','July','August','September','October'): s=re.sub(rf'\b{w}\b',w,s,flags=re.I)
    return s
MON='january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec'
def subl(s): return re.sub(rf'\b(usa|oecd|big macs?|{MON})\b',lambda m:m[0].upper() if m[0].lower() in('usa','oecd') else m[0].title(),label(s),flags=re.I)
def words(t,sp):
    r=random.Random(sp['s']*7919);vs='vs' in t;tt=t['title'].title().replace('Vs','vs').replace("'S","'s").replace('Usa','USA').replace('Uk ','UK ').replace('Gdp','GDP').replace('Co₂','CO2').replace('Uae','UAE').replace('Tv ','TV ').replace('Oecd','OECD').replace('Tiktok','TikTok').replace('Youtube','YouTube')
    if vs:
        a,b=[x['n'] for x in t['vs']];sa=sum(x['a']>x['b'] for x in t['rounds']);sb=sum(x['b']>x['a'] for x in t['rounds']);w=a if sa>sb else b if sb>sa else 'nobody'
        T=lambda x:x if len(x)<4 else x.title();l1=f"{tt}: {len(t['rounds'])} rounds, one winner 🥊";l2='Rounds: '+', '.join(label(x['t']) for x in t['rounds'])+'.';ask=r.choice(AVS).format(a=T(a),b=T(b),w=T(w));tags=['#'+re.sub(r'\W','',T(a)),'#'+re.sub(r'\W','',T(b)),'#versus']
    else:
        l1=f"{tt}{', '+(lambda s:s[0].lower()+s[1:] if s[:4] not in('OECD','Big ') else s)(subl(t['sub'])) if sp['k'] in TR.GO and sp['k']!='iv' else ' '+t['sub'].title()} 📊";y=t.get('times');l2=(f"Real numbers, year by year, from {y[0]} to {y[-1]}." if y and not t.get('months') else f"The race from {y[0]//12} to {y[-1]//12}." if y else 'Watch the numbers climb until the top 3 step up.');ask=r.choice(ASK);tags=['#top10','#ranking']+(['#'+re.sub(r'\W','',x['n'].title()) for x in t['items'][:3]] if r.random()<.6 else ['#datavisualization','#didyouknow'])
    tags+=TAG.get(t['cat'],'').split()+r.sample(['#facts','#comparison','#data','#stats','#learn','#world','#didyouknow'],3)
    tags=list(dict.fromkeys(x for x in tags if len(x)>2))[:11]
    hs=t.get('hooksay','');hs=(hs[:1].upper()+hs[1:]+'.') if hs else r.choice(HVS if vs else HOOK)
    for x in(t['vs'] if vs else t['items']): hs=hs.replace(x['n'],proper(x['n']))
    return dict(text=f"{hs}\n\n{l1}\n{l2}\n\n{ask}\n\n📌 Source: {t['source']}\n{credit(t)}New battles every day on Versus Atlas.",tags=' '.join(tags[:6]),title=tt[:90])
def proper(s):
    s=' '.join(w if w in('US','USA','UAE','UK','USSR','TV','SSC','RS','TT','EB','CTR','BTR','RUF','BTS','TSMC','ICBC','NBA','NFL','NHL','MLB','GTA','PS2','PS4','XL','CVS','JD.COM','GDP','CO2','CO₂','DR') else w.lower() if w in('OF','THE','AND','IN','ON','AT','PER','FROM','VS') and i else w.capitalize() if not re.search(r"[-/.]",w) else w.title() for i,w in enumerate(s.split()));return s.replace('Co₂','CO2')
def value(v):
    v=re.sub(r'\bKG\b','kg',re.sub(r'\bTWH\b','TWh',re.sub(r'\bMT\b','Mt',re.sub(r'\bKM\b','km',v))));return re.sub(r'\b(TRILLION|BILLION|MILLION|MEDALS|GOLDS|MONTHS|GOALS|WINS|GAMES|YEARS|DAYS|PEOPLE|HOURS|KIDS|BABIES|TONNES|LITRES|[A-Z]{4,})\b',lambda m:m[0].lower(),v).replace('km/H','km/h')
def card(t,rows,sp):
    """the description under a result card, written from the figures on it"""
    r=random.Random(sp['s']*104729);sub=t['sub'].lower().replace('g20','G20').replace('fame battle: wikipedia','fame battle, by Wikipedia').replace('wikipedia','Wikipedia')
    sub=re.sub(r'\b(january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec|big macs?|instagram|tiktok|youtube|spotify|oecd)\b',lambda m:m[0].upper() if m[0]=='oecd' else m[0].title().replace('Tiktok','TikTok').replace('Youtube','YouTube'),sub)
    for w in('africa','asia','europe','latin america','america','oceania','world cup','olympics','middle east','china','usa','uk','india','south africa'): sub=re.sub(rf'\b{w}\b',w.title() if w not in('usa','uk') else w.upper(),sub)
    if 'vs' in t:
        a,b=[proper(x['n']) for x in t['vs']];sa=sum(x['a']>x['b'] for x in t['rounds']);sb=sum(x['b']>x['a'] for x in t['rounds']);n=len(rows)
        head=f"{a} {sa} – {sb} {b}. Final score of the {sub}." if sa!=sb else f"{a} {sa} – {sb} {b}. It ends in a draw."
        gap=max(((max(x['a'],x['b'])/min(x['a'],x['b']),x) for x in t['rounds'] if min(x['a'],x['b'])>0),key=lambda z:z[0],default=None);desc=''
        if gap and gap[0]>=1.5: x=gap[1];k=gap[0];desc=f"The widest gap was in {x['t'].lower().replace('gdp','GDP')}: {a if x['a']>x['b'] else b} is {k:.0f} times ahead." if k>=10 else f"The widest gap was in {x['t'].lower().replace('gdp','GDP')}, with {a if x['a']>x['b'] else b} {k:.1f} times ahead."
        table='\n'.join(f"{label(q[0])}: {value(q[1])} vs {value(q[2])}" for q in rows);ask=r.choice([f'Was {a} or {b} your pick?','Which round surprised you?','Is that a fair result?','Who should the winner face next?' if sa!=sb else 'Who deserved to win it?'])
        tags=['#'+re.sub(r'\W','',a),'#'+re.sub(r'\W','',b),'#versus']
    else:
        it=sorted(t['items'],key=lambda d:-d['v'][-1])[:10];N=[proper(q[0]) for q in rows];y=t.get('times');yr=lambda v:v//12 if t.get('months') else v;a,b=it[0]['v'][-1],it[1]['v'][-1];title=proper(t['title'])
        head=f"{title}{',' if sub=='animal ranking' or sp['k'] in TR.GO and sp['k']!='iv' else ''} {sub}{f', {yr(y[0])}–{yr(y[-1])}' if y and t['cat'] in('olympics','football') else f', {yr(y[-1])}' if y and sp['k']!='iv' else ''}: the full result.";d=[]
        if b>0: d.append(f"{N[0]} finishes first with {value(rows[0][1])}, "+(f"{a/b:.0f} times the figure of {N[1]} in second." if a/b>=10 else f"{a/b:.1f} times the figure of {N[1]} in second." if a/b>=1.5 else f"{(a/b-1)*100:.0f}% ahead of {N[1]}." if a/b>=1.01 else f"with {N[1]} almost level."))
        if t.get('additive'):
            s=sum(x['v'][-1] for x in it)
            if a/s>=.3: d.append(f"That is {a/s*100:.0f}% of this top 10 combined.")
        if y and str(t.get('fmt','n'))[0]!='%':
            g=[(x['v'][-1]/x['v'][0],proper(x['n'])) for x in it if x['v'][0]>0]
            if len(g)>=7:
                g.sort();k,w=g[-1]
                if k>=1.2: d.append(f"The fastest climb since {yr(y[0])} belongs to {w}, now at {k:.0f} times its old figure." if k>=3 else f"The fastest climb since {yr(y[0])} belongs to {w}, up {(k-1)*100:.0f}%.")
                if g[0][0]<.95: d.append(f"{g[0][1]} went the other way, down {(1-g[0][0])*100:.0f}%.")
        desc=' '.join(d);table='\n'.join(f"{i}. {n}: {value(q[1])}" for i,(n,q) in enumerate(zip(N,rows),1));ask=r.choice(['Which place surprised you most?','Who is missing from this list?','Did you expect that number one?','What should we rank next?','Is your country on it?' if it[0].get('cc') and not it[0].get('person') else 'Who did you expect higher up?']);tags=['#top10','#ranking','#'+re.sub(r'\W','',N[0])]
    tags=list(dict.fromkeys(tags+TAG.get(t['cat'],'').split()+['#facts']))[:5]
    return dict(text='\n\n'.join(x for x in(head,desc,table,ask,f"Source: {t['source'].replace('_',' ')}\n{credit(t)}The animated version is in our reels.") if x),tags=' '.join(tags))
def topic(sp):
    t=build(sp)
    if not t: raise ValueError('not enough live data')
    if t.get('cap'): t.update(hookline='',hooksay=' '.join(t['hook']),credits=[],short=False,template=sp['t'],theme=sp['th'],seed=sp['s'],caption=t['cap']);return t
    if 'vs' in t:
        if 0 and len(t['rounds'])>5: # short reel: five rounds, the closest-looking duplicate goes
            i=next((i for i,x in enumerate(t['rounds']) if x['t'] in('NET WORTH A YEAR AGO','VIEWS IN 12 MONTHS','CLEAN SHEETS','BABY WEIGHT')),len(t['rounds'])-1);t['rounds'].pop(i)
        t['rounds']=order(t['rounds'])
    for x in t.get('vs') or t['items']: # free photos of places, food and planets are kept beside the reel while it is drawn
        if x.get('ph'):
            p='out/ph_'+hashlib.md5(x['ph'].encode()).hexdigest()[:12]+'.jpg'
            try:
                if not os.path.exists(p): os.makedirs('out',exist_ok=True);open(p,'wb').write(S.get(x['ph'],60))
                x['ph']=p
            except Exception as e: x.pop('ph');x.pop('by',None);print('no photo',x['n'],repr(e)[:80])
    t['credits']=sorted({f"{x['by']} ({x['lic']})" for x in t.get('vs') or t['items'][:10] if x.get('ph') and x['lic'].startswith('CC BY')})
    t['hookline'],t['hooksay']=hook(t,sp);t['short']=False   # every film is 40 to 60 seconds since 2 January 2027
    t.update(template=sp['t'],theme=sp['th'],seed=sp['s'],caption=words(t,sp));return t
if __name__=='__main__':
    if sys.argv[1]=='plan': json.dump(plan(),open('plan.json','w'),separators=(',',':'),ensure_ascii=False);p=json.load(open('plan.json'));print(len(p['days']),sum(map(len,p['days'])),len({x['_'] for d in p['days'] for x in d}),'reserve',len(p['reserve']))
    else:
        p=json.load(open('plan.json'));sp=p['days'][int(sys.argv[2])-1][int(sys.argv[3])-1];print(json.dumps(topic(sp),ensure_ascii=False)[:1500])
