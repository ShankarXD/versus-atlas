"""Puts one Goat Race and one Stat Shootout into every day. python3 addlegends.py FIRSTDAY   What they replace moves to the end of the plan."""
import json,random,itertools,sys,collections
import legends as L
R=random.Random(11);P=json.load(open('plan.json'));DS=P['days'];d0=int(sys.argv[1]);N=len(DS)-d0+1;D={k:L.finish(k) for k in L.P};K=list(L.P);f=L.fame
# ---- pairs: famous together, close enough to argue about
TOP='messi/ronaldo pele/maradona ronaldo/mbappe messi/maradona r9/ronaldo mbappe/haaland neymar/ronaldinho messi/neymar cruyff/maradona zidane/ronaldinho pele/ronaldo r9/vanbasten r9/mbappe ibra/lewa messi/pele zidane/maradona henry/ronaldo xavi/iniesta gerrard/lampard salah/neymar vanbasten/batistuta ronaldinho/neymar messi/r9 lewa/benzema modric/zidane kane/rooney pele/r9 maldini/ramos drogba/etoo suarez/aguero puskas/distefano muller/klose totti/delpiero baggio/delpiero haaland/lewa cruyff/vanbasten beckham/figo gullit/vanbasten shearer/henry kaka/ronaldinho'.split()
S=[]
for a,b in itertools.combinations(K,2):
    o=L.duel(a,b,D,1)
    if not o: continue
    w=sum(D[a][s]>D[b][s] for s in o);close=min(w,5-w)==2;same=L.P[a][3]==L.P[b][3];era=abs(int(L.P[a][10])-int(L.P[b][10]))
    S.append((f(a)+f(b)+min(f(a),f(b))*.6+(1.6 if close else 0)+(.7 if same else 0)-era/40+R.random()*2.2+(20 if f'{a}/{b}' in TOP or f'{b}/{a}' in TOP else 0),a,b))
S.sort(reverse=True);pairs=[];last={};pool=S[:]
for d in range(N):
    for i,(s,a,b) in enumerate(pool):
        gap=lambda k:d-last.get(k,-99)
        if gap(a)>=(2 if f(a)>=9.5 else 4) and gap(b)>=(2 if f(b)>=9.5 else 4): break
    else: i=0;s,a,b=pool[0]
    pool.pop(i);last[a]=last[b]=d;pairs.append((a,b) if R.random()<.5 else (b,a))
# ---- races: one giant, three who could beat him on the day
def theme():
    r=R.random();g=R.choice([k for k in K if f(k)>=9.5])
    if r<.3: n=L.P[g][3];C=[k for k in K if L.P[k][3]==n]
    elif r<.55: e=int(L.P[g][10]);C=[k for k in K if abs(int(L.P[k][10])-e)<=10]
    else: C=K
    return g,C
races=[];seen=set();cnt=collections.Counter();lastw={};lw=[];last={}
while len(races)<N:
    d=len(races);best=None
    for _ in range(60):
        g,C=theme();C=[k for k in C if k!=g]
        if len(C)<3: continue
        q=[g]+R.sample(C,3);key=frozenset(q)
        if key in seen or any(d-last.get(k,-99)<(2 if f(k)>=9.5 else 3) for k in q): continue
        sd=30000+d;b=L.race(q,D,sd)
        if not b: continue
        s=sum(f(k) for k in q)*.9-sum(cnt[k] for k in q)*.12-(3 if b[3] in lw[-3:] else 0)+(1 if b[2][-1]==g else 0)+R.random()
        if best is None or s>best[0]: best=(s,q,b[3])
    if not best: last={};continue
    _,q,w=best;R.shuffle(q);races.append(q);seen.add(frozenset(q));lw.append(w)
    for k in q: last[k]=d;cnt[k]+=1
FIRST=[['messi','pele','ronaldinho','vanbasten'],['ronaldo','r9','muller','haaland'],['maradona','mbappe','cruyff','henry']]
for i,q in enumerate(FIRST):
    if frozenset(q) not in seen and L.race(q,D,30000+i): races[i]=q
nm=lambda k:L.P[k][1]
KEEP={'tp','jb','jv','wl','iv','bm'};LOW='gc gw or oa ph bc fr pr ow wb ar a2 wr wt p2 c2 f2 wv'.split();rank=lambda x:99 if x['k'] in KEEP else LOW.index(x['k']) if x['k'] in LOW else 50
out=[]
for n in range(N):
    q=DS[d0-1+n];go=sorted(range(6),key=lambda i:rank(q[i]))[:2];out+=[q[i] for i in go];stay=[x for i,x in enumerate(q) if i not in go]
    a,b=pairs[n];so=dict(k='so',a=a,b=b,_=f'{nm(a)} VS {nm(b)} STAT SHOOTOUT',s=40000+n,t='pens',th=n%8);gr=dict(k='gr',p=races[n],_='GOAT RACE: '+', '.join(map(nm,races[n])),s=30000+n,t='goat',th=n%8)
    DS[d0-1+n]=[stay[0],so,gr,*stay[1:]]
while len(out)>=6: DS.append(out[:6]);out=out[6:]
P['reserve']+=out
A=[x['_'] for q in DS for x in q];assert len(A)==len(set(A)),[k for k,v in collections.Counter(A).items() if v>1][:5]
json.dump(P,open('plan.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(DS),'days',len(A));print(cnt.most_common(12));print('winners',collections.Counter(lw).most_common(14))
for n in range(12): print(d0+n,[x['_'][:60] for x in DS[d0-1+n]][1:3])
