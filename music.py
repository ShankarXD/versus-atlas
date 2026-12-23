"""Original synth track cut to the reel's own beats (no licence needed). python3 music.py tl.json out.wav
Key, melody, lead sound, bass rhythm and drum kit all come from the topic seed, so tracks differ from reel to reel."""
import sys,json,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
TL=json.load(open(sys.argv[1]));SR=44100;B=60/TL['bpm'];end=TL['end'];n=int((end*B+.05)*SR);sd=TL['seed'];R=np.random.default_rng(sd)
D=np.zeros(n);M=np.zeros(n);FX=np.zeros(n);duck=np.ones(n)
tt=lambda d:np.arange(int(d*SR))/SR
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
put(M,end-2,brass([mid(roots[0]+x) for x in(0,12,19)],2*B),1);put(FX,end-2,boom(1.2),1)
x=D*.8+M*duck*.75+FX*.7*np.maximum(duck,.5);d=int(.16*SR);e=np.stack([x,x],1);e[d:,0]+=M[:-d]*.13;e[2*d:,1]+=M[:-2*d]*.13
e=np.tanh(e*.8);f=int(.35*SR);e[-f:]*=np.linspace(1,0,f)[:,None];e*=.84/np.abs(e).max();wavfile.write(sys.argv[2],SR,(e*32767).astype(np.int16))
