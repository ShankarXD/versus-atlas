// The result card: one printed page with the final table or scoreboard, posted as a picture some time after the reel.
import {topic,cl,cv,avatar,long as lo,tick as ti} from './lib.js';
const nice=s=>s.replace(/(\.\d*?)0+(?=\D|$)/,'$1').replace(/\.(?=\D|$)/,''),long=(...a)=>nice(lo(...a)),tick=(...a)=>nice(ti(...a));
const W=1080,H=1350,Z=4/3,[o,x]=cv(W*Z,H*Z);x.scale(Z,Z);x.lineJoin='round';
let s0=(topic.seed*48271+11)>>>0;const R=()=>{s0=(s0*1664525+1013904223)>>>0;return s0/2**32};R();
const vs=topic.vs,sd=topic.seed,dark=sd%4==3,HOT=['#ff3b30','#ff5a1f','#e6007a','#0a63ff','#00935a'][sd%5],PAPER=dark?'#191720':['#f6efdf','#f2f0ea','#fff4d6'][sd%3],INK=dark?'#fbf5e6':'#15131a',SOFT=dark?'#a9a3b3':'#6d6673',LINE=dark?'rgba(255,245,225,.16)':'rgba(21,19,26,.14)',BAR=dark?'#6f6a80':'#3a3644',MARK=['#ffe14a','#9dff6e','#ffb3d1','#8fe3ff'][sd%4];
const f=(px,b)=>x.font=b?`700 ${px}px Barlow`:`${px}px Anton`;
const fit=(s,px,mw,b)=>{for(;px>16;px-=1){f(px,b);if(x.measureText(s).width<=mw)break}return px};
const put=(s,X,Y,px,c,{al='left',b=0,max=0}={})=>{px=max?fit(s,px,max,b):px;f(px,b);x.textAlign=al;x.fillStyle=c;x.fillText(s,X,Y);return x.measureText(s).width};
const strip=(s,X,Y,px,bg,fg,a=0,al='left')=>{x.save();x.translate(X,Y);x.rotate(a);f(px);const w=x.measureText(s).width+px*.5,o=al=='center'?-w/2:al=='right'?-w:0;x.fillStyle=bg;x.beginPath();x.moveTo(o,-px*1.02);x.lineTo(o+w+px*.05,-px*1.06);x.lineTo(o+w,px*.24);x.lineTo(o-px*.04,px*.2);x.fill();x.fillStyle=fg;x.textAlign='left';x.fillText(s,o+px*.25,0);x.restore();return w};
const split=(s,n)=>{const w=s.split(' ');let best=null;const go=(i,l)=>{if(i==w.length){const m=Math.max(...l.map(z=>z.length));if(!best||m<best[0]||(m==best[0]&&l.length<best[1].length))best=[m,l];return}for(let k=i+1;k<=w.length;k++)if(l.length<n)go(k,[...l,w.slice(i,k).join(' ')])};go(0,[]);return best[1]};
const print=(im,X,Y,w,a)=>{const h=w*.75,b=w*.035;x.save();x.translate(X,Y);x.rotate(a);x.shadowColor='rgba(20,10,0,.4)';x.shadowBlur=22*Z;x.shadowOffsetX=5*Z;x.shadowOffsetY=11*Z;x.fillStyle='#fffdf7';x.fillRect(-w/2-b,-h/2-b,w+2*b,h+2*b);x.shadowColor='transparent';x.drawImage(im,-w/2,-h/2,w,h);x.strokeStyle='rgba(0,0,0,.14)';x.lineWidth=2;x.strokeRect(-w/2,-h/2,w,h);x.rotate(-a*1.6+.04);x.fillStyle='rgba(255,236,170,.75)';x.fillRect(-w*.13,-h/2-b-w*.05,w*.26,w*.085);x.restore()};
const chip=(im,X,Y,w)=>{const h=w*.75;x.save();x.beginPath();x.roundRect(X,Y-h/2,w,h,5);x.clip();x.drawImage(im,X,Y-h/2,w,h);x.restore();x.strokeStyle='rgba(0,0,0,.25)';x.lineWidth=1.5;x.beginPath();x.roundRect(X,Y-h/2,w,h,5);x.stroke()};
const bar=(X,Y,w,h,c)=>{x.fillStyle=c;x.beginPath();x.roundRect(X,Y-h/2,Math.max(5,w),h,[0,5,5,0]);x.fill()};
// ---- paper
x.fillStyle=PAPER;x.fillRect(0,0,W,H);for(let i=0;i<7000;i++){x.fillStyle=dark?`rgba(255,240,210,${R()*.05})`:`rgba(60,40,20,${R()*.07})`;x.fillRect(R()*W,R()*H,1+R()*1.6,1+R()*1.6)}
x.fillStyle=HOT;for(let a=0;a<50;a++)for(let b=0;b<60;b++){const X=a*22+(b%2)*11,Y=b*22,d=(sd%2?X:W-X)*.6/W+(1-Y/H)*.75,r=9*cl((d-1.0)*3.4)*cl((430-Y)/170);if(r>.6){x.beginPath();x.arc(X,Y,r,0,7);x.fill()}}
const foot=()=>{put('SOURCE: '+topic.source.toUpperCase().replace(/_/g,' '),60,1301,23,SOFT,{b:1,max:640});x.textAlign='right';f(27,0);const w=x.measureText('VERSUS ATLAS').width;strip('VERSUS ATLAS',1024,1304,27,INK,PAPER,-.012,'right')};
const F=topic.fmt||'n',y=topic.times,yr=v=>topic.months?Math.floor(v/12):v,rows=[];
if(!vs){
 const it=[...topic.items].sort((a,b)=>b.v.at(-1)-a.v.at(-1)).slice(0,10),im=await Promise.all(it.map(async d=>(await avatar(d)).image)),max=it[0].v.at(-1),pod=sd%2&&it.length>5;
 const grow=d=>{if(!y||!(d.v[0]>0))return'';const a=d.v[0],b=d.v.at(-1),k=b/a;if(F[0]=='%'){const z=b-a;return Math.abs(z)<.05?'0':(z>0?'+':'−')+Math.abs(z).toFixed(1)}return k>=3?`${k>=10?Math.round(k):k.toFixed(1)}×`:Math.abs(k-1)<.005?'0%':(k>1?'+':'−')+Math.round(Math.abs(k-1)*100)+'%'};
 const G=it.map(grow),gr=G.filter(Boolean).length>=it.length*.7,L=split(topic.title,2),big=[];
 // heading: the last line on a coloured strip, the winner's photo beside it
 const tw=pod?920:600;const p=Math.min(108,...L.map(s=>fit(s,108,tw)));let Y=52+Math.min(p*1.2,fit(L[0],130,tw))*.92;L.forEach((s,i)=>{const q=Math.min(p*1.2,fit(s,130,tw)*(i==L.length-1?.95:1));if(i)Y+=q*1.18;if(i==L.length-1)strip(s,56,Y,q,HOT,'#fff',-.012);else put(s,62,Y,q,INK)});
 Y+=66;strip('FINAL RESULT',62,Y,34,MARK,'#15131a',.008);f(34);const fw=x.measureText('FINAL RESULT').width+40;put(topic.sub+(y?`, ${['olympics','football'].includes(topic.cat)?yr(y[0])+'–':''}${yr(y.at(-1))}`:''),62+fw,Y-1,34,INK,{b:1,max:tw-fw+(pod?0:10)});
 let a=0,top=Y+58;
 if(pod){const cy=Y+186,P=[[540,312,-.02],[212,240,-.05],[868,240,.05]];for(const i of[1,2,0])print(im[i],P[i][0],cy+(i?26:0),P[i][1],P[i][2]);
  for(let i=0;i<3;i++){const[X,w]=P[i],yy=cy+(i?26:0)+w*.375;strip('#'+(i+1),X-w/2+16,yy-w*.75+20,i?44:62,i?INK:HOT,i?PAPER:'#fff',-.05);put(it[i].n,X,yy+58,i?38:46,INK,{al:'center',max:w});put(long(it[i].v.at(-1)),X,yy+(i?98:106),i?33:40,HOT,{al:'center',max:w})}
  a=3;top=cy+276}
 else print(im[0],876,178,276,.045);
 const n=it.length-a,rh=Math.min(92,(1235-top)/n),fs=Math.min(40,rh*(pod?.56:.5)),tiny=pod&&it[a].v.at(-1)<max*.06,bx=pod?120:120;
 if(gr){put(F[0]=='%'?`POINTS SINCE ${yr(y[0])}`:`CHANGE SINCE ${yr(y[0])}`,1020,top-(pod?6:10),22,SOFT,{al:'right',b:1})}
 for(let i=a;i<it.length;i++){const d=it[i],yy=top+(i-a)*rh+rh/2,v=d.v.at(-1);x.fillStyle=LINE;if(i>a)x.fillRect(60,yy-rh/2,960,1.5);const one=!i;
  put(String(i+1),92,yy+fs*.38,fs*1.12,one?HOT:INK,{al:'center'});chip(im[i],128,yy,rh*.74);const nx=128+rh*.74+20;put(d.n,nx,yy+fs*.36,fs,INK,{max:292});
  const b0=nx+308,vw=(()=>{f(fs*.92);return Math.max(...it.slice(a).map(e=>x.measureText(long(e.v.at(-1))).width))})(),end=gr?890:1020,bw=Math.max(40,end-b0-vw-16);const w=bw*Math.max(0,v)/max;if(tiny)put(long(v),gr?850:1020,yy+fs*.34,fs*.95,INK,{al:'right'});else{bar(b0,yy,w,rh*.3,one?HOT:BAR);put(long(v),b0+w+13,yy+fs*.34,fs*.92,one?HOT:INK)}
  if(gr&&G[i])put(G[i],1020,yy+fs*.32,fs*.8,SOFT,{al:'right',b:1})}
 it.forEach((d,i)=>rows.push([d.n,long(d.v.at(-1)),G[i]]));
}else{
 const im=await Promise.all(vs.map(async(d,i)=>(await avatar({...d,c:i?'#2ec4b6':'#ff7f50'})).image)),rd=topic.rounds,sa=rd.filter(r=>r.a>r.b).length,sb=rd.filter(r=>r.b>r.a).length,win=sa>sb?0:sb>sa?1:-1,CA=HOT,CB=dark?'#e9e2d2':INK;
 strip('FINAL SCORE',540,96,44,MARK,'#15131a',-.012,'center');put(topic.sub,540,142,32,INK,{al:'center',b:1,max:620});
 print(im[0],206,316,286,-.045);print(im[1],874,316,286,.045);
 vs.forEach((d,i)=>put(d.n,i?856:224,500,52,INK,{al:'center',max:370}));
 put(String(sa),500,386,176,win?INK:HOT,{al:'right'});put(String(sb),580,386,176,win==1?HOT:INK);put('–',540,362,84,SOFT,{al:'center'});
 if(win>=0)strip('WINNER',win?874:206,224,40,HOT,'#fff',win?.07:-.07,'center');else strip('IT IS A DRAW',540,470,40,HOT,'#fff',-.02,'center');
 const top=560,rh=(1240-top)/rd.length,fs=Math.min(46,rh*.4);
 rd.forEach((r,i)=>{const yy=top+i*rh,m=yy+rh*.68,T=Math.max(r.a,r.b)||1,FF=r.fmt||'n';x.fillStyle=LINE;x.fillRect(60,yy,960,1.5);put(r.t,540,yy+rh*.32,fs*.68,SOFT,{al:'center',b:1,max:420});
  const mw=290,wa=r.a>r.b,wb=r.b>r.a;for(const s of[0,1]){const v=s?r.b:r.a,w=Math.max(5,mw*Math.max(0,v)/T),on=s?wb:wa;x.fillStyle=on?HOT:BAR;x.globalAlpha=on?1:.75;x.beginPath();x.roundRect(s?544:536-w,m-rh*.11,w,rh*.22,s?[0,5,5,0]:[5,0,0,5]);x.fill();x.globalAlpha=1;const t=tick(v,FF)+(('un'.includes(FF[0])&&FF.slice(1).trim())?' '+FF.slice(1).trim():'');put(t,s?1020:60,m+fs*.36,fs,on?HOT:INK,{al:s?'right':'left',max:178})}
  rows.push([r.t,long(r.a,FF),long(r.b,FF)])})}
foot();window.rows=rows;window.TL={};window.card=()=>[o.toDataURL('image/jpeg',.94),rows];window.ready2=1;
