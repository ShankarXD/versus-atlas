"""Commentary for a comparison reel: writes what a presenter would say at each beat, has it acted by a natural voice, and mixes it over the music.
python3 narr.py <id>   needs out/<id>.json, out/<id>.tl.json, out/<id>.wav"""
import json,os,random,re,subprocess,sys,urllib.request
import numpy as np,soundfile as sf
import speech,numcheck,jury
ID=sys.argv[1];T=json.load(open(f'out/{ID}.json'));TL=json.load(open(f'out/{ID}.tl.json'));B=60/TL['bpm'];END=TL['end']*B;R=random.Random(T['seed']);K=T['template'];SR=44100
UN={'MT':'million tonnes','KG':'kilos','TWH':'terawatt hours','GWH':'gigawatt hours','KM':'kilometres','KM/H':'kilometres an hour','G':'grams','T':'tonnes','M':'metres','CM':'centimetres','SQ KM':'square kilometres','KM²':'square kilometres','%':'percent','YRS':'years'}
up=lambda s:s[:1].upper()+s[1:]
KEEP={'USA','UK','UAE','CO2','GDP','G20','G7','EU','NATO','IQ','TV','TEU','DR','UN','AI','F1','NBA','FIFA'}
def low(s):
    o=[];place=False
    for w in s.replace('₂','2').split():
        k=w.strip('(),:');o.append(w if k in KEEP else w.capitalize() if place and k not in('THE','AND','OF','WORLD') else w.lower());place=(place and k not in('BY',)) or k in('IN','FROM')
    s=' '.join(o).replace(' / ',' or ').replace('&','and')
    for w in('Wikipedia','World Cup','January','February','March','April','June','July','August','September','October','November','December'): s=re.sub(rf'\b{w}\b',w,s,flags=re.I)
    return s
def name(s): return ' '.join(w if w in('USA','UK','UAE','DR') else w.capitalize() for w in s.split())
def say(v): # "10,893 MT" -> "10,893 million tonnes"
    v=re.sub(r'(\d)\.0\b',r'\1',v)
    for u in sorted(UN,key=len,reverse=True):
        if v.endswith(' '+u): return v[:-len(u)]+UN[u]
    return v.lower().replace('$','$')
import topics
F=lambda v,f:say(topics.F(v,f))
title=low(T['title']);sub=low(T['sub']);S=[];HK=T.get('hooksay','');M=TL.get('m',{})
HK=' '.join(w.capitalize() if w.isupper() and w not in KEEP and len(w)>1 else w for w in HK.split())
if 'WIKIPEDIA' in T['sub']: sub=sub.replace('wikipedia','Wikipedia')
def slot(at,end,facts,fb): S.append(dict(at=round(at*B,2),room=round((end-at)*B,2),facts=facts,fb=fb))
if K=='goat':
    N=[name(p['n']) for p in T['pl']];RD=T['rounds'];q=M;alive=[0,1,2,3];W=N[T['win']];h=[name(' '.join(T['hook']))]
    slot(.3,q['names']+3.6,f"four football legends race up a mountain of stairs to a crown: {', '.join(N)}. After every test the one with the lowest number gets headbutted off the mountain by the goat king. Open with a bold short line that makes people pick one. On screen it says: {' '.join(T['hook']).lower()}. Do not say who wins.",f'Four legends, one crown. Pick yours, because the goat is not friendly.')
    for r,x in enumerate(RD):
        b=q['r0']+r*q['rl'];o=T['out'][r]
        slot(b+.5,b+8.3,f"test {r+1}: {low(x['t'])}. {'. '.join(f'{N[i]} {F(x["v"][i],x["fmt"])}' for i in alive)}. Say what the test is and react to the highest number only. Do not say who is last yet.",f"Test {['one','two','three'][r]}: {low(x['t'])}. {N[max(alive,key=lambda i:x['v'][i])]} is flying.")
        slot(b+12.7,b+15.8,f"{N[o]} was last with {F(x['v'][o],x['fmt'])} and just got headbutted into the sky. One short funny goodbye, kind, with the name.",f"Bye bye, {N[o]}.");alive.remove(o)
    slot(q['cr']+.3,q['win']-1.2,f'{W} is the only one left and walks up to the goat king. Tension: will the goat bow?',f'Only {W} is left. Will the king bow?')
    slot(q['win']+.3,q['fin']-.3,f'the goat king gives {W} the crown. {W} is the winner of the race of today.',f"And the crown goes to {W}!")
    slot(q['fin']+.3,TL['end']-1.3,f"ask the question on screen in your own words: {' '.join(T['ask']).lower()}",low(' '.join(T['ask'])).capitalize())
elif K=='pens':
    a,b=[name(p['n']) for p in T['pl']];RD=T['rounds'];q=M;sc=[0,0]
    slot(.3,q['r0']-.1,f'who is better, {a} or {b}? Five rounds, the bigger number wins the round. Say both names and make people pick one right now. Do not say who wins.',f'{a} or {b}. Who is better? Pick one now.')
    for i,x in enumerate(RD):
        w=0 if x['a']>x['b'] else 1;tie=sc[0]==sc[1] and i==4;sc[w]+=1;z=q['r0']+i*q['rl']
        slot(z+.3,z+q['rl']-.3,f"{'It is two all, so this last one decides everything. ' if tie else ''}{low(x['q'])} {low(x['sub'])}. {a} {F(x['a'],x['fmt'])}, {b} {F(x['b'],x['fmt'])}. {[a,b][w]} wins this round. Ask the question first in a few very plain words, then say both numbers with the names, then a tiny reaction. A child must understand it without looking. Never call league and country goals 'total' or 'career' goals, say 'league and country goals'.",f"{low(x['q']).capitalize()} {a} {F(x['a'],x['fmt'])}, {b} {F(x['b'],x['fmt'])}.")
    W=0 if sc[0]>sc[1] else 1
    slot(q['win']+.2,q['fin']-.3,f'final result: {[a,b][W]} wins {max(sc)} to {min(sc)}. The big reveal.',f'{[a,b][W]} wins it, {max(sc)} to {min(sc)}!')
    slot(q['fin']+.3,TL['end']-.8,f"all five results are on screen now. Ask the question on screen in your own words: {' '.join(T['ask']).lower()}",low(' '.join(T['ask'])).capitalize())
elif K=='quiz':
    T['next']=T.get('next','').replace(' VS ',' AGAINST ');Q=T['rows'];q=M;nm=lambda s:name(s) if not re.search(r'\d',s) else s.lower()
    slot(.2,q['st'][0]-.05,f"say the question of this quiz in your own words as a dare, very short: {T['q']}? Eight of them, and they get harder.",f"{up(T['q'])}? All eight?")
    for i,x in enumerate(Q):
        pre=q.get('pre') or [0]*len(Q);end=q['st'][i+1]-pre[i+1] if i+1<len(Q) else q['fin'];c_='Last one!' if i==len(Q)-1 else 'Speed round!'
        if pre[i]: S.append(dict(at=round((q['st'][i]-pre[i]+.05)*B,2),room=round((pre[i]-.08)*B,2),facts=f'only say: {c_}',fb=c_))
        it=nm(x['n']) if x['n']!='?' else ['this one','and this','number three','next','halfway, this one','and now','almost done','last one'][i%8]
        if x['n']=='?': slot(q['st'][i]+.05,q['rv'][i]-.1,'only say: '+it+'?',up(it)+'?')
        else: S.append(dict(at=round((q['st'][i]+.05)*B,2),room=round((q['rv'][i]-q['st'][i]-.15)*B,2),facts=f'the thing is {it}. Only say its name as a question, nothing else.',fb=up(it)+'?',must=it))
        a=nm(x['a']);S.append(dict(at=round(q['rv'][i]*B,2),room=round((end-q['rv'][i]-.05)*B,2),facts=f'the answer for {it}: {a}. Say the answer, and if there is room one or two words of reaction. Never add a fact.',fb=a+'.',must=a))
    slot(q['fin']+.2,q.get('again',TL['end'])-.1,'ask how many of the eight they got, then say what the number means: all eight is genius, six or seven is sharp, three to five is normal, less means watch it again. Last ask which one fooled them'+(f". Then say that tomorrow it is {name(T['next'])}" if T.get('next') else ''),'So, how many did you get? All eight is genius. Less than three? Watch it again. Which one fooled you?'+(f" Tomorrow: {name(T['next']).rstrip('?')}." if T.get('next') else ''))
    if q.get('again'): S.append(dict(at=round(q['again']*B+.05,2),room=1.15,facts='only say: One more try?',fb='One more try?'))
elif K=='versus':
    a,b=[name(x['n']) for x in T['vs']];rd=T['rounds'];P=TL['passes'];L=P[1]-P[0] if len(P)>1 else 10;win=TL['big'][-1];sc=[0,0]
    slot(.3,P[0]+2.6,f'{a} against {b}, {len(rd)} rounds.{" It is about which one more people look up on Wikipedia." if "WIKIPEDIA" in T["sub"] else ""} Open with this true surprise: {HK}. Say both names, it is a fight. Do not say who wins.',f'{a} or {b}? {up(HK)}.')
    for i,r in enumerate(rd):
        w=None if abs(r['a']-r['b'])<1e-9 else 0 if r['a']>r['b'] else 1
        if w is not None: sc[w]+=1
        x,y=F(r['a'],r['fmt']),F(r['b'],r['fmt']);n=[a,b][w] if w is not None else 'nobody'
        slot(P[i]+(2.8 if i==0 else .8),P[i]+L+.3,f"round {i+1}, {low(r['t'])}: {a} {x}, {b} {y}. The bigger number wins this one: {n}.{' '+str(sc[0])+' to '+str(sc[1])+' overall.' if i in(len(rd)//2,) else ''}",f"{low(r['t']).split(' or ')[0].capitalize()}. {n}, with {[x,y][w]}." if w is not None else f"{low(r['t']).capitalize()}. It's a tie.")
    W=None if sc[0]==sc[1] else [a,b][sc[1]>sc[0]]
    slot(win,win+9,f"final result: {W or 'a draw'}, {max(sc)} to {min(sc)}. The big reveal.",f"{W} takes it, {max(sc)} to {min(sc)}!" if W else f"It's a draw. {sc[0]} all!")
    slot(win+9.3,TL['end']-.6,'ask one short question that makes people comment, about this exact result','Did you see that coming?')
else:
    it=sorted(T['items'],key=lambda d:-d['v'][-1])[:10];N=[name(d['n']) for d in it];V=[F(d['v'][-1],T['fmt']) for d in it];fx=[' / '.join(low(z) for z in q) for q in T['facts']];yrs=(lambda d:f" from {T['times'][0]//d} to {T['times'][-1]//d}")(12 if T.get('months') else 1) if T.get('times') else ''
    lead=name(sorted(T['items'],key=lambda d:-d['v'][0])[0]['n']) if T.get('times') else None
    ctx=f"{title} {sub}{yrs}."
    if K=='towers':
        P=TL['passes'];big=TL['big'];n=len(P);A=sorted(T['items'],key=lambda d:d['v'][-1])[-n:];nm=lambda i:name(A[i]['n']);va=lambda i:F(A[i]['v'][-1],T['fmt'])
        slot(.3,P[1]+1,ctx+' Open with a question or a bold claim that makes people stay.',f'{up(title)} {sub}. Watch how fast this gets out of hand.')
        slot(P[2]+.3,P[4]+1,f'{nm(2)} has {va(2)}, {nm(3)} has {va(3)}. They look big now, but not for long.',f'{nm(3)}, {va(3)}. Looks huge, right? Just wait.')
        slot(P[5]+.3,P[n-2]-.5,f'{nm(n-3)} is third with {va(n-3)}.',f'{nm(n-3)} takes third with {va(n-3)}.')
        slot(P[n-2]+.8,P[n-1]-.2,f'second place: {nm(n-2)} with {va(n-2)}.',f'Second place, {nm(n-2)}. {va(n-2)}.')
        slot(P[n-1]+2.2,TL['end']-10.5,f'number one: {nm(n-1)} with {va(n-1)}. {fx[0]}. The big reveal: hold the name back for a moment.',f'And number one... {nm(n-1)}! {va(n-1)}.')
        slot(TL['end']-9.6,TL['end']-1,'ask one short question that makes people comment, about this exact result','Would you have guessed that?')
    else:
        sh=T.get('short');r1,p3,p2,g1,p1,fin=[M.get(k,d) for k,d in(('r1',56),('p3',60),('p2',69),('g1',78),('p1',82),('fin',91))]
        slot(.3,8.5,ctx+f' Open with this true surprise: {HK}. Then the topic in a few words. Do not say who wins.',f'{up(HK)}. {up(title)} {sub}.')
        qa=[] if sh else M.get('qa') or []
        if qa:
            for k,(q0,a0) in enumerate(qa):
                z=(qa[k+1][0] if k+1<len(qa) else r1-3)-.2
                if k==0: qt,at_,af,bf=('who just misses the top three?',f'the answer: number four is {N[3]} with {V[3]}. So {N[3]} misses the top three. React, surprised.','Who just misses the top three?',f'{N[3]}! {V[3]}, only number four.')
                elif k==1: qt,at_,af,bf=(f'and who is only number {len(N)}?',f'the answer: number {len(N)} is {N[-1]} with {V[-1]}. React to it.',f'And who is only number {len(N)}?',f'{N[-1]}. {V[-1]}.')
                else: qt,at_,af,bf=(f'how far is it from number {len(N)} up to number one?',f'the answer: number one is {M["ratio"]:g} times as big as number {len(N)}. Do not say who is number one. Then ask who it is.',f'So how far is it up to number one?',f'{M["ratio"]:g} times as big! So who is it?')
                slot(q0+.15,a0-.2,f'only ask this, as a tease: {qt}',af);slot(a0+.2,z,at_,bf)
        else:
            o=[x for x in N[3:7]];slot(11 if sh else 13,r1-1 if sh else 25,f'the chart is moving{yrs}. Outside the top three: {", ".join(f"{n} {v}" for n,v in zip(N[3:7],V[3:7]))}. Say one surprising true thing about who misses the top three.' ,f'And look, {o[0] if o else N[-1]} does not even make the top three.')
            if not sh: slot(27,40,(f'at the start {lead} was the number one. Answer what was open, then open the next question: does {lead} stay on top? Do not say it.' if lead else f'the smallest of this top ten is {N[-1]} with {V[-1]}. React to it, then ask who you would put on top. Do not say it.'),(f'{lead} starts on top. But does it stay there?' if lead else f'{N[-1]}, last of the ten, {V[-1]}. So who is on top?'));slot(42,r1-1,'tension before the podium: the top three are about to lock in. Do not name them.','Keep your eyes on the top. It is about to lock in.')
        slot(p3,p2-.2,f'third place: {N[2]} with {V[2]}.',f'Third place, {N[2]}. {V[2]}.')
        slot(p2,g1-.2,f'second place: {N[1]} with {V[1]}.',f'Second, {N[1]}, with {V[1]}.')
        slot(g1+.3,fin-.5,f'number one: {N[0]} with {V[0]}. {fx[0]}. Build up for a second, then the name.',f'And number one... {N[0]}! {V[0]}.')
        slot(fin+.3,TL['end']-.8,'the list of places four to ten appears now. '+('Tell people to find their own country on the list, and ask where it is.' if all(x.get('cc') and not x.get('person') for x in it) else 'Ask who on the list is placed too low.'),'Now find yours on the list.' if all(x.get('cc') and not x.get('person') for x in it) else 'So who is way too low here?')
if T.get('next'): T['next']=T['next'].replace(' VS ',' AGAINST ')
if T.get('next') and K!='quiz':
    n=name(T['next']).rstrip('?')
    if S[-1]['room']<3.6: S[-1].update(facts=f'only say what comes tomorrow: {n}',fb=f'Tomorrow: {n}.',must=n)   # little time: just the promise
    else: S[-1]['facts']+=f'. End with: tomorrow, {n}';S[-1]['fb']+=f' Tomorrow: {n}.'
for s in S: s['max']=max(len(s['fb'].split()) if s.get('must') else 4,int(s['room']*(2.25 if K=='versus' else 2.7)))
def script():
    if not speech.KEY: return None
    p=f"""You are the voice of a fast comparison video: "{T['title']} {T['sub']}". You talk like a quick, funny friend who cannot believe these numbers, never like an advert or a news reader. Short spoken sentences, contractions, small reactions like "wait", "no way", "okay". Vary how each line starts. Round long numbers the way people say them only if the result is still true ("almost 60 million"), or keep them exact. Never say "round one", "round two" or read out the score each time: react to the number itself, compare the two in a funny or vivid way, and make each line a different shape. The listener may not be looking at the screen, so every line must say in plain words what is being compared ("in average pay", "for how many people do it"): a line like "Pilot at two hundred thousand wins" is bad, "Average pay? Pilots clear almost a hundred grand more" is good when it is true. Speak about people, places and jobs the natural way, plural where a person would ("pilots", "dentists"). End with a question somebody would really want to answer. Tease the loser kindly. Never suggest cheating, rigging or crime, and never insult a person or a country. Use only the facts given: every figure must be one of these, said correctly (381,530 is "three hundred eighty-one thousand", never "thirty-eight"), no sums of your own, no other numbers, no reasons or explanations that are not given.

"""+(f'''
This film was sent back by a strict judge. Do what his commands ask as far as words can: {' | '.join(T['orders'])}. Every line shorter, sharper and more surprising than usual, each one making people wait for the next.
''' if T.get('orders') else '')+f"""{jury.CHAIN}\nHere the lines are the chain: each one answers what the line before left open and ends on the next thing one has to know. Use only the facts given for that moment; if nothing may be told yet, ask.\nWrite one line for each moment. Never go over the word limit.
"""+'\n'.join(f"{i+1}. (at most {s['max']} words) {s['facts']}" for i,s in enumerate(S))+'\n\nAnswer only with JSON: {"lines": ["...", ...]} with exactly '+str(len(S))+' lines. Plain words only: no emojis, no hashtags, no stage directions.'
    try: ms=[m['name'] for m in json.load(urllib.request.urlopen(urllib.request.Request(speech.G+'/models?pageSize=300',headers={'x-goog-api-key':speech.KEY}),timeout=60))['models']]
    except Exception as e: print('no model list',repr(e)[:80]);return None
    z=sorted([m for m in ms if re.fullmatch(r'models/gemini-\d+(\.\d+)?-flash(-lite)?',m)],key=lambda m:('lite' in m,-float(re.search(r'gemini-(\d+(?:\.\d+)?)',m)[1])))
    lite=[m for m in z if 'lite' in m];full=[m for m in z if 'lite' not in m];best=None
    for m in full[:2]+['models/gemma-4-31b-it']*('models/gemma-4-31b-it' in ms)+lite[:2]+full[2:3]+lite[2:]:
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f'{speech.G}/{m}:generateContent',json.dumps(dict(contents=[dict(parts=[dict(text=p)])],generationConfig=dict(temperature=1,maxOutputTokens=16000,**({} if 'gemma' in m else dict(responseMimeType='application/json'))))).encode(),{'Content-Type':'application/json','x-goog-api-key':speech.KEY}),timeout=170))
            L=(lambda t:json.loads(t[t.index('{'):t.rindex('}')+1]))(''.join(q.get('text','') for q in r['candidates'][0]['content']['parts'] if not q.get('thought')))['lines']
        except Exception as e: print('  script',m[7:],repr(e)[:90].replace(speech.KEY,'***'));continue
        if len(L)!=len(S): continue
        out=[];bad=0
        for l,s in zip(L,S):
            l=re.sub(r'\s+',' ',re.sub(r'[*_#"“”]','',str(l)).replace('—',', ').replace('–',', ').replace('’',"'")).strip();facts=s['facts']+' '+T['title']+' '+T['sub']
            ok=len(l.split())<=s['max']+2 and numcheck.true(l,facts) and s.get('must','').lower() in l.lower()
            bad+=not ok;out.append(l if ok else s['fb'])
        print('  script',m[7:],'replaced',bad,'of',len(L))
        if best is None or bad<best[0]: best=(bad,out)
        if bad<=1: break
    return best and best[1]
if not speech.KEY and '--backup' not in sys.argv: print('no voice key yet, music only');sys.exit()
L=script() or [s['fb'] for s in S]
for s,l in zip(S,L): s['t']=l;print(f"{s['at']:5.1f}s {s['room']:4.1f}s | {l}",flush=True)
voice=['Puck','Fenrir','Laomedeia','Sadachbia','Zephyr','Achird','Aoede','Charon'][T['seed']%8]
how=['curious, leaning in, quick']+['quick, natural, a little amused']*(len(S)-4)+['building up','excited, the big reveal','relaxed, straight to the listener']
how=(how+['natural']*9)[:len(S)]
r=speech.speak([dict(sp='Host',text=s['t'],style=h+', like a real person talking to a friend, never like an announcer') for s,h in zip(S,how)],{'Host':voice},'A quick, natural, lively voice, like a friend showing you something unbelievable on their phone. Real reactions, varied rhythm, small breaths. Not an advert, not a news reader.',need=.62)
C=[]
if r:
    x,W=r;x=x.astype(np.float64)
    for k,s in enumerate(S):
        a=max(W[k-1][-1][2] if k else 0,W[k][0][1]-.12);b=min(W[k+1][0][1] if k+1<len(S) else len(x)/speech.SR,W[k][-1][2]+.28);q=x[int(a*speech.SR):int(max(a+.2,b)*speech.SR)].copy();f=min(200,len(q)//4);q[:f]*=np.linspace(0,1,f);q[-f:]*=np.linspace(1,0,f);C.append(q)
elif os.path.exists('kokoro-v1.0.int8.onnx'):
    from kokoro_onnx import Kokoro
    k=Kokoro('kokoro-v1.0.int8.onnx','voices-v1.0.bin');v=['am_puck','am_fenrir','af_heart','am_michael','af_bella','bm_george'][T['seed']%6]
    for s in S: C.append(k.create(s['t'],voice=v,speed=1.12,lang='en-gb' if v[0]=='b' else 'en-us')[0].astype(np.float64))
else: print('no voice available, music only');sys.exit()
def fader(spans,n,low,SR=44100,down=.32,up=.75,hold=.55):
    """music level: glides down just before a voice starts, stays down through short pauses, rises gently after it"""
    S=[]
    for a,b in sorted(spans):
        if S and a-S[-1][1]<hold+up*.5: S[-1][1]=max(b,S[-1][1])
        else: S.append([a,b])
    t=np.arange(n)/SR;g=np.ones(n);sm=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
    for a,b in S: g=np.minimum(g,1-(1-low)*sm((t-(a-down))/down)*(1-sm((t-b-.12)/up)))
    return g
spans=[]
import kit
mus,efx=[f'out/{ID}.{k}.wav' for k in 'mx'];real=kit.ready() and os.path.exists(mus)
m,_=sf.read(f'out/{ID}.wav');m=m if m.ndim>1 else np.stack([m,m],1);n=len(m);v=np.zeros(n);free=0
for i,(s,q) in enumerate(zip(S,C)):
    loud=np.where(np.convolve(np.abs(q),np.ones(480)/480,'same')>.008)[0]
    if len(loud): q=q[max(0,loud[0]-240):loud[-1]+1200]
    at=max(s['at'],free+.05);room=max(1.0,(S[i+1]['at'] if i+1<len(S) else END-.3)-at-.08);d=len(q)/speech.SR;sp=min(1.3,max(1,d/room));sf.write('out/_n.wav',q/np.abs(q).max()*.8,speech.SR)
    if real: g=np.gcd(speech.SR,SR);from_=kit.stretch(np.stack([q,q],1)/np.abs(q).max()*.8,sp,speech.SR)[:,0];from scipy.signal import resample_poly;sf.write('out/_m.wav',resample_poly(from_,SR//g,speech.SR//g),SR)
    else: subprocess.run(['ffmpeg','-y','-v','error','-i','out/_n.wav','-af',f'atempo={sp:.3f},aresample={SR}','out/_m.wav'],check=True)
    q,_=sf.read('out/_m.wav');q=q*(.13/np.sqrt((q**2).mean()));q=np.tanh(q*1.3)/1.2;j=int(at*SR);q=q[:max(0,n-j)];v[j:j+len(q)]+=q;free=at+len(q)/SR;spans.append((at,free))
    if sp>1.05: print(f'   line {i+1} sped up {sp:.2f}')
if real: # studio voice, music glides under it, effects stay alive, one clean master
    v=kit.polish(v,SR);mu,ex=[sf.read(f,always_2d=True)[0][:n] for f in(mus,efx)];R_=np.random.default_rng(3);h=R_.normal(size=(int(.4*SR),2))*np.exp(-np.arange(int(.4*SR))/SR*12)[:,None];h/=np.sqrt((h**2).sum(0))
    from scipy.signal import oaconvolve
    wet=np.stack([oaconvolve(v,h[:,c])[:n] for c in(0,1)],1)*.035;low=10**(-9.5/20);o=mu*(fader(spans,n,low,down=.25,up=.55,hold=.35)[:,None])+ex*(fader(spans,n,10**(-4.5/20),down=.15,up=.4,hold=.3)[:,None])+v[:,None]+wet
    sf.write(f'out/{ID}.wav',kit.master(o,SR),SR);json.dump([dict(at=s['at'],t=s['t']) for s in S],open(f'out/{ID}.say.json','w'));print('narrated by',voice if r else v if isinstance(v,str) else 'backup voice','| studio mix');sys.exit()
duck=fader(spans,n,.20,down=.28,up=.6,hold=.3);o=m*.8*duck[:,None]+v[:,None]*1.35;o=np.tanh(o*1.05);o*=.84/np.abs(o).max();sf.write(f'out/{ID}.wav',o,SR);json.dump([dict(at=s['at'],t=s['t']) for s in S],open(f'out/{ID}.say.json','w'));print('narrated by',voice if r else v if isinstance(v,str) else 'backup voice')
