"""Five reels a day for US viewers: a Goat Race, a Stat Shootout and the three strongest other topics. python3 usplan.py FIRSTDAY
Nothing is lost: what is not chosen waits at the end of the plan."""
import json,random,re,sys,collections
import trend as TR
R=random.Random(4);P=json.load(open('plan.json'));D=P['days'];d0=int(sys.argv[1]);done={v.get('topic') for v in json.load(open('state.json'))['posted'].values()}
pool=[(x,d) for d,q in enumerate(D) for x in q if d>=d0-1 and x['_'] not in done]+[(x,len(D)) for x in P['reserve'] if x['_'] not in done];have={x['_'] for x,_ in pool}|done
W={x[0]:x for x in TR.WL};s=60000
for i in W:
    n=W[i][1]+' '+W[i][2]
    if i in [x[0] for x in TR.WL][[x[0] for x in TR.WL].index('nbapts'):] and n not in have: s+=1;pool.append((dict(k='wl',i=i,_=n,us=1),0))
for a,b in TR.SV:
    s+=1;pool.append((dict(k='st',a=a,b=b,_=f'{a.upper()} VS {b.upper()} STATE BATTLE'),0))
G={'st':'state','jb':'job','jv':'job','tp':'tp','iv':'money','bm':'money','p2':'money','pr':'money','ph':'money','bc':'money','wv':'fame','wr':'fame','wt':'fame','a2':'animal','ar':'animal','c2':'country','wb':'country','ow':'country','f2':'football','fr':'football'}
grp=lambda x:'us list' if x.get('us') else 'record' if x['k']=='wl' else G.get(x['k'],'other')
K=dict(st=9.2,jb=9,jv=8.6,iv=9,bm=8.4,wl=8,p2=7.4,wv=7.4,wr=6.4,wt=5.6,a2=6.2,pr=5.6,ar=4.6,ph=4,c2=4,wb=4,bc=3,ow=2,f2=4.5,fr=3,oa=2.5,gc=2,gw=2)
K['or']=3
FAR=re.compile(r'KHAN\b|KAPOOR|BACHCHAN|RAJINI|DHONI|KOHLI|TENDULKAR|STOKES|STEVE SMITH|VILLIERS|GAYLE|BIRYANI|MOMO|AMBANI|ADANI|CRORE|SOUTH & SOUTHEAST|IN AFRICA|IN ASIA|BABAR|AFRIDI|NEPAL|DEEPIKA|PRIYANKA|ALLU|PRABHAS|INDIAN|ROSHAN|SHARMA|BUMRAH|ANFIELD|TRANSFERS')
US=re.compile(r'\bUSA\b|LEBRON|JORDAN|KOBE|SHAQ|CURRY|BRADY|MAHOMES|TAYLOR|BEYONC|DRAKE|KENDRICK|EMINEM|MRBEAST|TRUMP|OBAMA|MUSK|BEZOS|ZUCKERBERG|GATES|BUFFETT|MARVEL|BATMAN|SPIDER|IRON MAN|NBA|NFL|KARDASHIAN|JENNER|ROCK|CENA|TYSON|COKE|COCA|PEPSI|MCDONALD|APPLE|TESLA|NIKE|DISNEY|NETFLIX|FORTNITE|MINECRAFT|GTA|SWIFT|BIEBER|PRESLEY|JACKSON|HARRY|STAR WARS')
def val(x,d): return K.get(x['k'],2)+(8.9-K['wl'] if x.get('us') else 0)+(1.2 if US.search(x['_']) else 0)-(3.5 if FAR.search(x['_']) else 0)-min(d,480)/260+R.random()*1.3+(.5 if x.get('sh') else 0)
kind=lambda k:[x for x,_ in pool if x['k']==k]
gr,so,tp=kind('gr'),kind('so'),kind('tp');rest=sorted(((val(x,d),x) for x,d in pool if x['k'] not in('gr','so','tp')),key=lambda z:-z[0]);N=min(len(gr),len(so));days=[];last={}
FIRST=['TEXAS VS CALIFORNIA STATE BATTLE','SOFTWARE DEVELOPER VS LAWYER JOB BATTLE IN THE USA','NBA ALL-TIME TOP SCORERS CAREER POINTS']
for n in range(N):
    day=[];g=set()
    if n%7 in(2,5) and tp: day.append(tp.pop(0));g.add('tp')
    i=0
    while len(day)<3 and i<len(rest):
        x=rest[i][1];q=grp(x)
        if n==0 and x['_'] not in FIRST: i+=1;continue
        if n==0 or q not in g and n-last.get(q,-9)>=(2 if q in('state','job','us list') else 1): day.append(x);g.add(q);last[q]=n;rest.pop(i)
        else: i+=1
    i=0
    while len(day)<3: x=rest.pop(0)[1];day.append(x)
    if n==0: day.sort(key=lambda x:FIRST.index(x['_']))
    else: day.sort(key=lambda x:-K.get(x['k'],8 if x['k']=='tp' else 2))
    a,b,c=day;days.append([b,gr[n],a,so[n],c])   # the strongest of the three gets the afternoon, before the evening shootout
left=[x for _,x in rest]+tp+gr[N:]+so[N:]
for x in [y for q in days for y in q]+left:
    if 's' not in x: s+=1;x.update(s=s,th=R.randrange(8),t='versus' if x['k']=='st' else R.choice(['race','columns','bubbles']),add=False,n=0,fl=False)
    if x['k']=='wl' and x.get('us') and 'sh' not in x and x['s']%3==0: x['sh']=1
P['days']=D[:d0-1]+days;P['reserve']=left[:0]+left
A=[x['_'] for q in P['days'][d0-1:] for x in q]+[x['_'] for x in left];assert len(A)==len(set(A)),[k for k,v in collections.Counter(A).items() if v>1][:9]
assert not set(A)&done;json.dump(P,open('plan.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(P['days']),'days, waiting',len(left));print(collections.Counter(grp(x) for q in days for x in q).most_common());print(collections.Counter(grp(x) for q in days[:30] for x in q).most_common())
for n in list(range(12))+[60,150,300]: print(d0+n,[x['_'][:44]+(' s' if x.get('sh') else '') for i,x in enumerate(days[n]) if i in(0,2,4)])
