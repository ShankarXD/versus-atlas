"""Original synth track cut to the reel's own beats (no licence needed). python3 music.py tl.json out.wav
Key, melody, lead sound, bass rhythm and drum kit all come from the topic seed, so tracks differ from reel to reel."""
import sys,json,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
TL=json.load(open(sys.argv[1]));SR=44100;B=60/TL['bpm'];end=TL['end'];n=int((end*B+.05)*SR);sd=TL['seed'];R=np.random.default_rng(sd)
D=np.zeros(n);M=np.zeros(n);FX=np.zeros(n);duck=np.ones(n)
tt=lambda d:np.arange(int(d*SR))/SR
def real():
    """real music and recorded effects from the sound kit, cut to the same beats: the track's strongest moment falls on the last big one of the reel"""
    import os,kit
    from scipy.signal import sosfiltfilt
    if not kit.ready(): return False
    try: K=json.load(open(sys.argv[1].replace('.tl.json','.json'))).get('template','')
    except Exception: K=''
    G=dict(quiz=['duel','phonk'],goat=['stad','phonk'],pens=['stad']).get(K,['duel','duel','phonk'] if sd%3 else ['phonk','stad']);dur=n/SR;big=[a*B for a in TL['big']];P=big[-1] if big else dur*.8
    x,m=kit.bed(G,sd,dur,bpm=TL['bpm'],peak=P,sr=SR,tail=.5)
    if x is None: return False
    x=np.pad(x[:n],((0,n-len(x[:n])),(0,0)));t=np.arange(n)/SR;L=lambda y,w=.05:np.sqrt(max(np.convolve((y**2).mean(1)[::16],np.ones(max(1,int(w*SR/16)))/max(1,int(w*SR/16)),'same').max(),1e-12))
    env=np.sqrt(np.convolve((x**2).mean(1)[::64],np.ones(SR//64)/(SR//64),'same')+1e-12);x*=.17/np.percentile(env,80);hp=sosfiltfilt(butter(2,260,'high',fs=SR,output='sos'),x,axis=0)
    for a,z in TL['rolls']: # before a big moment the bass leaves, then it all falls back in
        a,z=max(a*B,z*B-3.2),z*B;u=np.clip((t-a)/max(.2,z-a),0,1)*(t<z);x=x*(1-.85*u[:,None])+hp*(.85*u[:,None])
    o=np.zeros((n,2));last={}
    def add(name,at,g,cut=None,k=0,to=None):
        q=kit.fx(name,int(at*7)+k+sd,SR)
        if not q or at<0 or at>dur-.05: return
        if at-last.get(name,-9)<.09: return
        last[name]=at;y,sy=q;y=y if not to else kit.stretch(y,len(y)/SR/to,SR)
        if cut: y=y[:int(cut*SR)].copy();f=min(len(y),int(min(.12,cut/3)*SR));y[-f:]*=np.linspace(1,0,f)[:,None]
        y=y*(.17*10**(g/20)/L(y));i=int((at-(sy if not to else sy*to/(len(q[0])/SR)))*SR);y=y[max(0,-i):];i=max(0,i);y=y[:n-i];o[i:i+len(y)]+=y
    add('hit',0,-1)
    for a in TL['passes']: add('whoosh',a*B,-6)
    for a in TL['hits']: add('hit',a*B,-4)
    for j,a in enumerate(big): add('big',a,1 if a==P else -2);add('sub',a,-4)
    for a,z in TL['rolls']:
        d=(z-a)*B
        if d>.6: add('riser4' if d>3 else 'riser2' if d>1.4 else 'riser1',z*B,-5)
    FX2=dict(kick=('hit',0),bonk=('fail',-2),post=('crack',-3),glove=('tap',0),net=('swish',-2),whoosh=('whoosh',-4),slam=('big',-2),twinkle=('twinkle',-3),tick=('tick',-8),scratch=('scratch',-3),whistle=('whistle',-6),crowd=('cheer',-3))
    for a,k in TL.get('fx',[]):
        if k in FX2: add(FX2[k][0],a*B,FX2[k][1],{'crowd':2.8,'scratch':.55,'whistle':.8,'tick':.2}.get(k))
        else: y=fx_(k);y=np.stack([y,y],1);y=y*(.17*.7/L(y));i=int(max(0,a)*B*SR);y=y[:n-i];o[i:i+len(y)]+=y
    if K=='quiz':
        for a,k in TL.get('fx',[]):
            if k=='scratch': add('ding',a*B+.5,-5)
    add('sting',dur-2*B,-7)
    f=int(.35*SR);x[-f:]*=np.linspace(1,0,f)[:,None];o[-f:]*=np.linspace(1,0,f)[:,None]
    wavfile.write(sys.argv[2].replace('.wav','.m.wav'),SR,x.astype(np.float32));wavfile.write(sys.argv[2].replace('.wav','.x.wav'),SR,o.astype(np.float32))   # narr.py mixes them with the voice
    wavfile.write(sys.argv[2],SR,(np.clip(kit.master(x+o,SR),-1,1)*32767).astype(np.int16));print('music',m['id'],m['bpm'],'x',m['rate'],flush=True);return True
def filt(x,f,k):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def put(b,at,x,g=1):
    i=int(at*B*SR)
    if 0<=i<n: x=x[:n-i];b[i:i+len(x)]+=x*g
kit=sd%4;t=tt(.42);KICK=np.tanh([2.2,2.8,3.4,2.5][kit]*np.sin(2*np.pi*([46,50,43,48][kit]*t+5.6*(1-np.exp(-t*26))))*np.exp(-t*[7,8,6,9][kit]))
t=tt(.28);CLAP=filt(R.normal(size=len(t)),[[900,6500],[1400,8000],[600,5000],[1100,7000]][kit],'band')*np.exp(-t*[17,22,13,19][kit])*1.1
t=tt(.05);HAT=filt(R.normal(size=len(t)),8500,'high')*np.exp(-t*75)
mid=lambda m:440*2**((m-69)/12)
def lead(f,k=int(sd//4%4)):
    t=tt(.34)
    if k==0: x=np.sign(np.sin(2*np.pi*f*t))*.5+np.sign(np.sin(2*np.pi*f*1.48*t))*.5;return filt(x,[500,5200],'band')*np.exp(-t*11)      # cowbell
    if k==1: x=sum(((f*c*t)%1-.5) for c in(1,1.007,.993));return filt(x,3200,'low')*np.exp(-t*8)*.6                                      # saw pluck
    if k==2: return (np.sin(2*np.pi*f*t+2.2*np.exp(-t*9)*np.sin(2*np.pi*f*3.5*t)))*np.exp(-t*9)*.75                                     # fm bell
    return filt(np.where((f*t)%1<.25,1.,-1.),4200,'low')*np.exp(-t*10)*.42                                                               # chip pulse
def bass(f,d):
    t=tt(d);return np.tanh(3.2*np.sin(2*np.pi*f*t+.5*np.sin(4*np.pi*f*t)))*np.minimum(1,t*200)*np.exp(-t*1.6)*np.minimum(1,(d-t)*60)
def brass(fs,d):
    t=tt(d);x=sum(((f*k*t)%1-.5) for f in fs for k in(1,1.006,.994));return filt(x,1500,'low')*np.minimum(1,t*30)*np.exp(-t*1.3)*.4
def boom(d=2.2):
    t=tt(d);return np.tanh(2*np.sin(2*np.pi*(32*t+9*(1-np.exp(-t*8))))*np.exp(-t*2))+.35*filt(R.normal(size=len(t)),1800,'low')*np.exp(-t*4)
def riser(b):
    t=tt(b*B);u=t/t[-1];return filt(R.normal(size=len(t)),1500,'high')*u**2.2*.35+.22*u**1.5*np.sin(2*np.pi*(180*t+520*t*u))
key=38+sd*5%8;prog=[[0,0,3,-2],[0,-4,3,-2],[0,3,5,-2],[0,-2,-4,-2],[0,5,3,-4]][sd%5];roots=[key+p for p in prog];N_=None
mel=[[0,N_,0,3,N_,0,7,N_,5,N_,3,0,N_,3,5,N_],[0,0,N_,7,N_,5,3,N_,0,N_,8,7,N_,5,3,N_],[0,N_,N_,3,N_,N_,5,N_,7,N_,N_,5,N_,3,0,N_],[12,N_,7,N_,3,7,N_,0,12,N_,10,N_,7,N_,3,N_],[0,3,7,N_,0,3,8,N_,0,3,7,10,N_,7,3,N_],[7,N_,7,5,N_,3,N_,0,N_,0,3,N_,5,N_,3,N_],[0,N_,12,N_,10,N_,7,8,N_,7,N_,5,3,N_,N_,2]][sd%7]
bs=[(0,3,6,10,12),(0,3,8,11,14),(0,2,6,8,12),(0,6,7,12,14)][sd//3%4]
rolls=TL['rolls'];inroll=lambda b:any(a<=b<z for a,z in rolls)
put(FX,0,boom(),.9);put(FX,0,riser(4));put(M,0,brass([mid(roots[0]),mid(roots[0]+12),mid(roots[0]+15)],4*B),.7)
for q in range(16,int((end-2)*4)):
    b=q/4;root=roots[int(b//4)%4];s=q%16
    if inroll(b): continue
    if q%4==0 or (kit==2 and s==14): put(D,b,KICK,.95);i=int(b*B*SR);k=min(n-i,int(.3*SR));duck[i:i+k]=np.minimum(duck[i:i+k],.25+.75*np.linspace(0,1,k)**.7)
    if s in(4,12): put(D,b,CLAP,.7)
    put(D,b,HAT,.34 if q%4==2 else .15 if kit!=1 or q%2==0 else .22)
    if s in bs: put(M,b,bass(mid(root-12+(3 if s==10 else 0)),B*.7),.62)
    m=mel[s]
    if m is not None and not(int(b//16)%3==2 and s%2): put(M,b,lead(mid(root+36+m)),.42)
for a,z in rolls:
    if z-a<.5: continue
    put(FX,a,riser(z-a),1.15);k=a
    while k<z-.01:
        u=(k-a)/(z-a);put(D,k,CLAP,.12+.42*u);put(M,k,bass(mid(roots[0]-12),.18),.3+.2*u);k+=.5 if u<.5 else .25 if u<.83 else .125
for a in TL['big']: put(FX,a,boom(3),1.25);put(M,a,brass([mid(roots[0]+x) for x in(0,12,15,19)],4*B),.9)
for a in TL['hits']: put(FX,a,boom(.9),.55)
for a in TL['passes']: w=tt(.34);put(FX,a-.2,filt(R.normal(size=len(w)),[900,5200],'band')*np.sin(np.pi*w/.34)**2,.38)
# ---------- things that happen on screen
def env(x,a,d): n=len(x);e=np.minimum(1,np.arange(n)/(a*SR+1))*np.exp(-np.maximum(0,np.arange(n)/SR-a)*d);return x*e
def crowd(d=2.6):
    t=tt(d);x=sum(filt(R.normal(size=len(t)),[f*.8,f*1.25],'band')*g for f,g in((420,1),(780,.9),(1350,.55),(2300,.25)));w=np.convolve(R.normal(size=len(t)//400+2),np.ones(5)/5,'same');w=np.interp(np.arange(len(t)),np.arange(len(w))*400,w);return x*(1+.35*w)*np.minimum(1,t*7)*np.exp(-np.maximum(0,t-.5)*1.5)*1.5
def bleat(d=.62,f0=430):
    t=tt(d);vib=1+.055*np.sign(np.sin(2*np.pi*17*t))*.6+.05*np.sin(2*np.pi*17*t);f=f0*(1.06-.22*t/d)*vib;p=np.cumsum(f)/SR;s=(p%1-.5)+.5*((2*p)%1-.5);y=filt(s,[620,980],'band')*1.6+filt(s,[1500,2300],'band')*1.2+filt(s,[2700,3300],'band')*.5;return y*(.72+.28*np.sin(2*np.pi*17*t))*np.minimum(1,t*40)*np.minimum(1,(d-t)*14)*1.5
def fx_(k):
    if k=='kick': t=tt(.22);return np.tanh(3*np.sin(2*np.pi*(70*t+4*(1-np.exp(-t*60))))*np.exp(-t*20))+.5*filt(R.normal(size=len(t)),[1200,5000],'band')*np.exp(-t*90)
    if k=='bonk': t=tt(.75);return np.tanh(2.6*np.sin(2*np.pi*(95*t+7*(1-np.exp(-t*30))))*np.exp(-t*9))+.8*np.sin(2*np.pi*(620*t+26*np.sin(2*np.pi*9*t)*np.exp(-t*3)/9))*np.exp(-t*7)+.45*filt(R.normal(size=len(t)),[700,3500],'band')*np.exp(-t*45)
    if k=='post': t=tt(.9);return sum(np.sin(2*np.pi*f*t)*g for f,g in((523,1),(1387,.7),(2710,.45),(4110,.25)))*np.exp(-t*6)*.7
    if k=='glove': t=tt(.16);return filt(R.normal(size=len(t)),[300,2600],'band')*np.exp(-t*34)*1.8
    if k=='net': t=tt(.5);return filt(R.normal(size=len(t)),[2500,8500],'band')*np.exp(-t*9)*np.minimum(1,t*50)*.8
    if k=='whoosh': t=tt(.55);return filt(R.normal(size=len(t)),[600,4200],'band')*np.sin(np.pi*t/.55)**2*1.1
    if k=='slam': t=tt(.8);return boom(.8)*1.1
    if k=='twinkle': t=tt(.9);return sum(np.where(t>i*.07,np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-i*.07)*7),0) for i,f in enumerate((1568,2093,2637,3136)))*.35
    if k=='tick': t=tt(.07);return np.sin(2*np.pi*1650*t)*np.exp(-t*70)*.55
    if k=='scratch': t=tt(.5);return filt(R.normal(size=len(t)),[2200,8200],'band')*(.35+.65*np.abs(np.sin(np.pi*12*t)))*np.minimum(1,t*40)*np.minimum(1,(.5-t)*30)*.95
    if k=='whistle': t=tt(.75);return np.sin(2*np.pi*(2350*t+1.6*np.sin(2*np.pi*32*t)))*np.minimum(1,t*60)*np.minimum(1,(.75-t)*30)*(.75+.25*np.sin(2*np.pi*32*t))*.45
    if k=='crowd': return crowd()
    if k=='bleat': return bleat(f0=390+R.random()*110)
if real(): sys.exit()
SX=np.zeros(n)
for a,k in TL.get('fx',[]): put(SX,max(0,a),fx_(k),dict(crowd=.42,bleat=.75,whistle=.6,bonk=1.15,kick=1.05,post=.8).get(k,.8))
put(M,end-2,brass([mid(roots[0]+x) for x in(0,12,19)],2*B),1);put(FX,end-2,boom(1.2),1)
x=D*.8+M*duck*.75+FX*.7*np.maximum(duck,.5);d=int(.16*SR);e=np.stack([x,x],1);e[d:,0]+=M[:-d]*.13;e[2*d:,1]+=M[:-2*d]*.13
e+=SX[:,None]*1.05;e=np.tanh(e*.8);f=int(.35*SR);e[-f:]*=np.linspace(1,0,f)[:,None];e*=.84/np.abs(e).max();wavfile.write(sys.argv[2],SR,(e*32767).astype(np.int16))
