// A printed-collage opener: complete from the first frame, used as the cover too, then ripped away to reveal the race.
import {W,H,FPS,topic,x,cl,ss,eo,cv,avatar,done,th} from './lib.js';
const p=new URL(import.meta.url).searchParams.get('p');await import('./'+p+'.js');
let s0=(topic.seed*48271+7)>>>0;const R=()=>{s0=(s0*1664525+1013904223)>>>0;return s0/2**32};R();
const vs=topic.vs,INK='#15131a',HOT=['#ff3b30','#ff5a1f','#e6007a','#0a63ff','#00935a'][topic.seed%5],PAPER=['#f6efdf','#f2f0ea','#fff4d6'][topic.seed%3],MARK=['#ffe14a','#9dff6e','#ffb3d1','#8fe3ff'][topic.seed%4];
const it=vs?vs.map((d,i)=>({...d,c:i?'#2ec4b6':'#ff7f50'})):[...topic.items].sort((a,b)=>b.v.at(-1)-a.v.at(-1)).slice(0,4);
if(!vs)for(let i=it.length-1;i>0;i--){const j=R()*(i+1)|0;[it[i],it[j]]=[it[j],it[i]]} // the order gives nothing away
const im=await Promise.all(it.map(async d=>(await avatar(d)).image));
// paper: grain, halftone corner, printer's marks
const [pc,g]=cv(W,H);g.fillStyle=PAPER;g.fillRect(0,0,W,H);for(let i=0;i<9000;i++){g.fillStyle=`rgba(60,40,20,${R()*.07})`;g.fillRect(R()*W,R()*H,1+R()*2,1+R()*2)}
g.fillStyle=HOT;for(let a=0;a<44;a++)for(let b=0;b<78;b++){const X=a*26+(b%2)*13,Y=b*26,d=topic.seed%2?(X+Y*.55)/(W+H*.55):(W-X+Y*.55)/(W+H*.55),r=11*cl((d-.62)*3);if(r>.6){g.beginPath();g.arc(X,Y,r,0,7);g.fill()}}
g.strokeStyle=INK;g.lineWidth=3;for(const[a,b]of[[54,54],[W-54,54],[54,H-54],[W-54,H-54]]){g.beginPath();g.moveTo(a-18,b);g.lineTo(a+18,b);g.moveTo(a,b-18);g.lineTo(a,b+18);g.stroke();g.beginPath();g.arc(a,b,10,0,7);g.stroke()}
const fit=(s,px,mw,f='Anton')=>{for(;px>20;px-=2){x.font=`${f=='Anton'?'':'700 '}${px}px ${f}`;if(x.measureText(s).width<=mw)break}return px};
const split=(s,n)=>{const w=s.split(' '),L=[];let best=null;const go=(i,l)=>{if(i==w.length){if(l.length<=n){const m=Math.max(...l.map(z=>z.length));if(!best||m<best[0]||(m==best[0]&&l.length<best[1].length))best=[m,l]}return}for(let k=i+1;k<=w.length;k++)if(l.length<n)go(k,[...l,w.slice(i,k).join(' ')])};go(0,[]);return best[1]};
const print=(i,X,Y,w,a,cap)=>{const h=w*.75,b=w*.035;x.save();x.translate(X,Y);x.rotate(a);x.shadowColor='rgba(20,10,0,.38)';x.shadowBlur=26;x.shadowOffsetX=7;x.shadowOffsetY=14;x.fillStyle='#fffdf7';x.fillRect(-w/2-b,-h/2-b,w+2*b,h+2*b+(cap?w*.17:0));x.shadowColor='transparent';x.drawImage(im[i],-w/2,-h/2,w,h);x.strokeStyle='rgba(0,0,0,.14)';x.lineWidth=2;x.strokeRect(-w/2,-h/2,w,h);if(cap){const q=fit(cap,w*.15,w*.94);x.fillStyle=INK;x.textAlign='center';x.fillText(cap,0,h/2+w*.095+q*.28)}
 x.rotate(-a*1.6+.04);x.fillStyle='rgba(255,236,170,.72)';x.fillRect(-w*.13,-h/2-b-w*.05,w*.26,w*.085);x.restore()};
const lines=split(vs?topic.sub:topic.title,vs?1:3);
const strip=(s,X,Y,px,bg,fg,a=0,al='left')=>{x.save();x.translate(X,Y);x.rotate(a);x.font=`${px}px Anton`;const w=x.measureText(s).width+px*.5,o=al=='center'?-w/2:0;x.fillStyle=bg;x.beginPath();x.moveTo(o,-px*1.02);x.lineTo(o+w+px*.05,-px*1.06);x.lineTo(o+w,px*.24);x.lineTo(o-px*.04,px*.2);x.fill();x.fillStyle=fg;x.textAlign='left';x.fillText(s,o+px*.25,0);x.restore()};
const Q=vs?['WHO WINS?','PICK A SIDE','YOUR MONEY ON?'][topic.seed%3]:['WHO IS #1?','GUESS THE #1','YOU WILL GET #1 WRONG'][topic.seed%3];
function art(t){const z=.85*(1+.035*t);x.save();x.drawImage(pc,0,0);x.translate(540,962);x.scale(z,z);x.translate(-540,-965); // everything stays inside the 3:4 crop of the Instagram grid

 if(vs){print(0,385,545,630,-.06,it[0].n);print(1,700,1165,630,.05,it[1].n);x.save();x.translate(890,770);x.rotate(-.12);x.fillStyle=HOT;x.beginPath();for(let k=0;k<28;k++){const r=k%2?128:158;x.lineTo(Math.cos(k*Math.PI/14)*r,Math.sin(k*Math.PI/14)*r)}x.fill();x.font='150px Anton';x.textAlign='center';x.fillStyle='#fff';x.fillText('VS',0,56);x.restore();strip(lines[0],70,236,fit(lines[0],92,820),INK,PAPER,-.02);strip(Q,540,1770,fit(Q,170,880),MARK,INK,-.025,'center')}
 else{let y=250;const px=Math.min(178,...lines.map(s=>fit(s,178,900)));lines.forEach((s,i)=>{const q=Math.min(px*1.25,fit(s,220,905)),hot=i==lines.length-1;y+=i?q*1.12:q*.55;if(hot)strip(s,64,y,q,HOT,'#fff',-.012);else{x.font=`${q}px Anton`;x.textAlign='left';x.fillStyle=INK;x.fillText(s,76,y)}});y+=88;strip(topic.sub,72,y,fit(topic.sub,58,820),INK,PAPER,.006);
  const top=y+70,mid=(top+1560)/2,w=Math.min(410,(1545-top)/2.12),P=[[285,-1,-.07],[795,-1,.05],[300,1,.045],[790,1,-.06]];it.forEach((d,i)=>print(i,P[i][0],mid+P[i][1]*w*.515-w*.06,w,P[i][2],d.n));strip(Q,540,1755,fit(Q,170,900),MARK,INK,-.025,'center')}
 x.restore()}
const edge=[...Array(25)].map(()=>R()*46-23),HOLD=1.05,RIP=.34;
const d0=window.draw;
window.draw=f=>{const t=f/FPS;if(t>=HOLD+RIP)return d0(f);d0(f);const k=ss((t-HOLD)/RIP);if(k<=0){art(t);return done()}
 const [c,q]=cv(W,H);const live=x.getImageData(0,0,W,H);art(t);q.drawImage(x.canvas,0,0);x.putImageData(live,0,0); // torn in two along a rough edge
 for(const s of[-1,1]){x.save();x.translate(s*k*k*760,s*k*60);x.rotate(s*k*.16);x.beginPath();x.moveTo(s<0?-80:W+80,-80);for(let i=0;i<25;i++)x.lineTo(610-i*6+edge[i],i*82-20);x.lineTo(s<0?-80:W+80,H+80);x.closePath();x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=30;x.fillStyle='#fff';x.fill();x.shadowColor='transparent';x.clip();x.drawImage(c,s*9,0);x.restore()}return done()};
window.cover=()=>{art(0);return done()};window.ready2=1;
