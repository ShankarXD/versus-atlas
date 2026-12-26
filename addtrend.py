"""Weaves the trending topics into the plan: two a day first, then live weekly rankings all year. python3 addtrend.py plan.json FIRSTDAY"""
import json,random,sys
sys.path.insert(0,'.')
import trend as TR
R=random.Random(5);P=json.load(open('plan.json'));D=P['days'];d0=int(sys.argv[1]);have={x['_'] for q in D for x in q}|{x['_'] for x in P['reserve']}
T={x[0]:x for x in TR.WL};J={x[0]:x for x in TR.JB};V=[dict(k='jv',a=a,b=b,_=f'{a} VS {b} JOB BATTLE IN THE USA') for a,b in TR.JV]
W=lambda i:dict(k='wl',i=i,_=T[i][1]+' '+T[i][2]);B=lambda i:dict(k='jb',i=i,_=J[i][1]+' '+J[i][2]);I=lambda y:dict(k='iv',y=y,_=f'WHAT $1,000 BECAME SINCE JANUARY {y}')
A=[B('pay1'),V[0],W('insta'),I(2020),W('pass'),V[1],W('film'),W('peak'),B('pay2'),W('athl'),V[5],W('wage'),dict(k='bm',_='WHERE $50 BUYS THE MOST BURGERS BIG MACS FOR $50'),W('yt'),V[2],W('games'),I(2017),W('move'),V[3],W('spot'),B('tech'),W('minw'),W('build'),V[4],W('soc'),V[6],W('india'),W('phones'),B('trade'),W('console'),V[7],W('filmcost'),W('tiktok'),V[8],W('net'),W('franch'),B('hero'),W('ytv'),V[9],W('mega'),W('actor'),V[10],W('passasia'),W('prof'),B('art'),W('anim'),V[11],W('car'),W('air'),V[12],W('team'),I(2023),B('eng'),W('mob'),V[13],W('ytd'),W('nobel'),V[14],W('adv'),B('top'),W('rev'),V[15],W('filmadj'),W('passsea'),V[16],W('paint'),B('serv'),V[17],W('emp'),I(2025),V[18],W('route'),B('low'),V[19],W('passafr'),B('many')]+V[20:]
assert len({x['_'] for x in A})==len(A) and len(A)>=len(TR.WL)+len(TR.JB)+len(V)+3,(len(A),len(TR.WL),len(TR.JB),len(V))
s=20000;out=[]
def put(d,x,at):
    global s
    if x['_'] in have: return
    s+=1;day=D[d-1];x.update(s=s,th=R.randrange(8),add=False,n=0,fl=False);used=[y['t'] for y in day];x['t']='versus' if x['k']=='jv' else next((t for t in R.sample(['race','columns','bubbles'],3) if t not in used),'race')
    if s%3==0: x['sh']=1
    weak=0 if not day[0].get('new') else 1
    out.append(day[weak]);day[weak]=day[at];day[at]=x;x['new']=1;have.add(x['_'])
d=d0;i=0
while i<len(A):
    put(d,A[i],3);i+=1
    if i<len(A) and d%7 not in(1,4): put(d,A[i],2);i+=1
    d+=1
c=['movie','people','sport','tv']
for n,d in enumerate(x for x in range(d0,len(D)+1) if x%7 in(1,4)): put(d,dict(k='tp',i=c[n%4],_=f"{TR.TP[c[n%4]][0]} THIS WEEK (WEEK {n//2+1})"),2)
# topics that made room move to the far end, in place of the dullest ones there
tail=[(a,b) for a in range(len(D)-1,250,-1) for b in range(6) if not D[a][b].get('new')][:len(out)]
for x,(a,b) in zip(out,tail): P['reserve'].append(D[a][b]);D[a][b]=x
for q in D:
    for x in q: x.pop('new',None)
N=[x['_'] for q in D for x in q];print(len(N),len(set(N)),'out',len(out),'tail',len(tail));json.dump(P,open('plan.json','w'),separators=(',',':'),ensure_ascii=False)
for d in range(d0,d0+9): print(d,[x['_'][:44]+(' s' if x.get('sh') else '') for x in D[d-1]])
