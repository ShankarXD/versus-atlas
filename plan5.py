"""Five reels a day: 1 a guessing reel, 2 countries (rankings and rivals), 3 goat race, 4 the USA or a guessing reel, 5 stat shootout.
python3 plan5.py FIRSTDAY    nothing is lost: what is not chosen waits at the end of the plan"""
import json,random,re,sys,guess
R=random.Random(11);P=json.load(open('plan.json'));D=P['days'];d0=int(sys.argv[1]);S=json.load(open('state.json'));done={v.get('topic') for v in S['posted'].values()}
now8={x['_'] for x in D[d0-2]}|{v for k,v in S.get('swap',{}).items() if k.split('-')[0]==str(d0-1)}
pool=[x for q in D[:d0-2]+D[d0-1:] for x in q if x['_'] not in done|now8 and x['k']!='gu']+[x for x in P['reserve'] if x['_'] not in done and x['k']!='gu'];by={x['_']:x for x in pool}
used=set();take=lambda n:(used.add(n),by[n])[1]
# the world's favourites first: power, money and rivals; then everything else about countries
TOP='''BIGGEST ARMIES BY PERSONNEL IN THE WORLD|INDIA VS PAKISTAN|MOST POPULATED COUNTRIES IN THE WORLD|NIGERIA VS SOUTH AFRICA|BIGGEST OIL PRODUCERS IN THE WORLD|INDONESIA VS PHILIPPINES|RICHEST COUNTRIES PER PERSON IN THE WORLD|KENYA VS NIGERIA|BIGGEST MILITARY BUDGETS IN THE WORLD|UK VS FRANCE|BIGGEST NATIONAL RESERVES (WITH GOLD) IN THE WORLD|PHILIPPINES VS VIETNAM|LARGEST COUNTRIES IN THE WORLD|EGYPT VS MOROCCO|BIGGEST WEAPONS EXPORTERS (SIPRI) IN THE WORLD|BRAZIL VS ARGENTINA|HAPPIEST COUNTRIES (0-10) IN THE WORLD|JAPAN VS SOUTH KOREA|MOST VISITED COUNTRIES IN THE WORLD|AUSTRALIA VS NEW ZEALAND|SMARTEST STUDENTS: PISA MATH SCORES IN THE WORLD|EGYPT VS NIGERIA|BIGGEST MANUFACTURERS IN THE WORLD|MALAYSIA VS SINGAPORE|LONGEST WORKING HOURS (PER YEAR) IN THE WORLD|CHINA VS INDIA|MOST OBJECTS SENT TO SPACE IN THE WORLD|UK VS GERMANY|BIGGEST GAS PRODUCERS IN THE WORLD|THAILAND VS VIETNAM|WHERE PEOPLE LIVE LONGEST IN THE WORLD|BANGLADESH VS PAKISTAN|MOST CROWDED COUNTRIES IN THE WORLD|EGYPT VS SOUTH AFRICA|BIGGEST NUCLEAR POWER PRODUCERS IN THE WORLD|SPAIN VS PORTUGAL|BIGGEST EXPORTERS IN THE WORLD|CHILE VS PERU|BIGGEST CHOCOLATE LOVERS (KG A YEAR) IN THE WORLD|SAUDI ARABIA VS IRAN|MOST MONEY SENT HOME BY WORKERS ABROAD IN THE WORLD|UAE VS QATAR|BIGGEST STOCK MARKETS IN THE WORLD|NORWAY VS SWEDEN|HIGHEST GOVERNMENT DEBT (% OF GDP) IN THE WORLD|UK VS AUSTRALIA|BIGGEST MEAT EATERS (KG A YEAR) IN THE WORLD|ARGENTINA VS CHILE|MOST DEVELOPED COUNTRIES (HDI) IN THE WORLD|INDIA VS JAPAN|BIGGEST WEAPONS IMPORTERS (SIPRI) IN THE WORLD|COLOMBIA VS VENEZUELA|BIGGEST COAL PRODUCERS IN THE WORLD|BANGLADESH VS INDIA|MOST ELECTRIC CARS SOLD IN THE WORLD|AUSTRALIA VS SOUTH AFRICA|MOST AIRLINE PASSENGERS IN THE WORLD|JAPAN VS INDONESIA|YOUNGEST POPULATIONS (UNDER 15) IN THE WORLD|INDIA VS PHILIPPINES'''.split('|')
def nm(n): return n if n in by else n+' COUNTRY BATTLE'
miss=[n for n in TOP if nm(n) not in by and not {n,nm(n)}&done];assert not miss,miss
C=[take(nm(n)) for n in TOP if nm(n) in by]
FEW=re.compile(r'NITROUS|METHANE|CEMENT|FLARING|TEU|HECTARE|PASSENGER-KM|TON-KM|WEB SERVERS|GINI|PUPILS|KG OIL|ALCOHOL|BEER|TOBACCO|THREATENED|NEW COMPANIES|WORKING IN|UNEMPLOY|AFRICA VS|WHAT WE BUY')
later=[x for x in pool if x['_'] not in used and 'USA' not in x['_'] and not FEW.search(x['_']) and (x['k']=='c2' or x['k'] in('wb','ow') and x['r'] in('WORLD','AFRICA','ASIA','EUROPE','G20'))];R.shuffle(later)
a=[x for x in later if x['k']=='c2'];b=[x for x in later if x['k']!='c2' and x['r']=='WORLD'];c=[x for x in later if x['k']!='c2' and x['r']!='WORLD'];b+=c
while a or b:
    if b: C.append(take(b.pop(0)['_']))
    if a: C.append(take(a.pop(0)['_']))
US=[x for x in pool if x['k']=='st' or x['k']=='c2' and 'USA' in x['_'] or x.get('us')];st=[x for x in US if x['k']=='st'];uc=[x for x in US if x['k']=='c2'];ul=[x for x in US if x.get('us')];U=[]
while st or uc or ul:
    for q in(uc,st,ul):
        if q: U.append(take(q.pop(0)['_']))
# guessing reels: kinds take turns, a second list of one kind comes much later
B=guess.bank();ids=[i for i in B if i in guess.ok()];ids.sort(key=lambda i:(int(i[-1]),R.random()));FIRST=['invent1','flag1','brand1','born1','letters1','cap1','cars1','real1','food1','old1'];ids=[i for i in FIRST if i in ids]+[i for i in ids if i not in FIRST]
G=[dict(k='gu',i=i,_=guess.name(B[i],0),s=70000+n,th=n%6,t='quiz',add=False,n=0,fl=False) for n,i in enumerate(ids)];G=[x for x in G if x['_'] not in done]
F=[x for x in pool if x['_'] not in used and x['k'] not in('gr','so','tp')];F.sort(key=lambda x:(x['k'] not in('a2','p2','iv','wl','wb','ow'),R.random()));nc=lambda:C.pop(0) if C else F.pop(0)
gr=[x for x in pool if x['k']=='gr'];so=[x for x in pool if x['k']=='so'];N=min(len(gr),len(so),len(D)-d0+1);days=[];g=list(G)
for n in range(N):
    one=g.pop(0) if g else nc();four=(g.pop(0) if g and n%2 else U.pop(0) if U else nc());days.append([one,nc(),gr[n],four,so[n]])
for q in days:
    for x in q: x.setdefault('t','race')
u={x['_'] for q in days for x in q};left=[x for x in C+U+g if x['_'] not in u]+[x for x in pool if x['_'] not in u and x['_'] not in {y['_'] for y in C+U+g}]
P['days']=D[:d0-1]+days;P['reserve']=left;A=[x['_'] for q in days for x in q]+[x['_'] for x in left];assert len(A)==len(set(A)),'twice';assert not set(A)&done
json.dump(P,open('plan.json','w'),separators=(',',':'),ensure_ascii=False);S['swap']={k:v for k,v in S.get('swap',{}).items() if int(k.split('-')[0])<d0};json.dump(S,open('state.json','w'),indent=0)
print(len(P['days']),'days',len(left),'waiting,',len(G),'guessing lists');
for n in range(12): print(d0+n,[x['_'][:40] for i,x in enumerate(days[n]) if i in(0,1,3)])
