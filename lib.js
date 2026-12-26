import * as T from 'three';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {geoEquirectangular,geoPath,geoCentroid} from 'd3-geo';import {feature} from 'topojson-client';
export {T,RoundedBoxGeometry};
export const W=1080,H=1920,FPS=60,J=async u=>(await fetch(u)).json();
export const topic=await J('out/'+new URLSearchParams(location.search).get('t')+'.json');
export const BPM=[122,128,134,138][topic.seed%4],B=60/BPM;
export const o=document.getElementById('o'),x=o.getContext('2d');
await Promise.all([document.fonts.load('100px Anton'),document.fonts.load('700 50px Barlow'),document.fonts.load('700 50px Barlow','ąğőșžćÉÍ'),document.fonts.load('100px Anton','ąğőșžćÉÍ')]);
let _s=(topic.seed*7919+13)>>>0;export const R=()=>{_s=(_s*1664525+1013904223)>>>0;return _s/2**32};R();R();
export const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ss=v=>{v=cl(v);return v*v*(3-2*v)},eo=v=>1-(1-cl(v))**3,mix=(a,b,k)=>a+(b-a)*k,back=v=>{v=cl(v)-1;return 1+2.2*v**3+1.2*v*v};
// [centre, mid, edge, accent, stroke]
const TH=[['#2546c9','#14237e','#070b33','#ffd84d'],['#a3246b','#5a1050','#1d0522','#ffe06a'],['#0d8a7b','#07504f','#021c22','#ffd257'],['#c4501c','#74210f','#22070a','#ffe98a'],['#5a35c9','#2f1a80','#0d0630','#5cf2d0'],['#2b7a2f','#114a2a','#041a12','#fff07a'],['#1579b8','#0a3f78','#041530','#ff9f5a'],['#4a5068','#23283c','#0a0c16','#ff5d73']];
export const th=TH[topic.theme%8],ACC=th[3],DK=th[2];
export const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},tex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t};
export const [bgc,bg]=cv(W,H);{const g=bg.createRadialGradient(560,760,60,560,900,1250);g.addColorStop(0,th[0]);g.addColorStop(.45,th[1]);g.addColorStop(1,th[2]);bg.fillStyle=g;bg.fillRect(0,0,W,H);bg.globalCompositeOperation='lighter';const m=topic.seed%5,c=a=>`rgba(255,255,255,${a})`;
 if(m==0)for(let i=0;i<9;i++){bg.fillStyle=c(.02+R()*.04);const X=-300+i*190+R()*80,w=40+R()*120;bg.beginPath();bg.moveTo(X,0);bg.lineTo(X+w,0);bg.lineTo(X+w-520,H);bg.lineTo(X-520,H);bg.fill()}
 if(m==1)for(let i=0;i<24;i+=2){bg.fillStyle=c(.045);bg.beginPath();bg.moveTo(540,860);bg.arc(540,860,1600,i*Math.PI/12,(i+1)*Math.PI/12);bg.fill()}
 if(m==2)for(let i=1;i<9;i++){bg.strokeStyle=c(.05);bg.lineWidth=26;bg.beginPath();bg.arc(540,900,i*140,0,7);bg.stroke()}
 if(m==3)for(let a=0;a<28;a++)for(let b=0;b<48;b++){bg.fillStyle=c(.035+.05*Math.abs(Math.sin(a*.4+b*.23)));bg.beginPath();bg.arc(20+a*40,20+b*40,5,0,7);bg.fill()}
 if(m==4){bg.strokeStyle=c(.06);bg.lineWidth=3;for(let i=0;i<=12;i++){bg.beginPath();bg.moveTo(i*90,0);bg.lineTo(i*90,H);bg.stroke()}for(let i=0;i<=22;i++){bg.beginPath();bg.moveTo(0,i*90);bg.lineTo(W,i*90);bg.stroke()}}}
export const G=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});G.setSize(W,H);G.setClearColor(0,0);
export const S=new T.Scene(),C=new T.PerspectiveCamera(30,W/H,1,200);{const pm=new T.PMREMGenerator(G);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.42;const sun=new T.DirectionalLight(0xffffff,1.5);sun.position.set(-6,9,14);S.add(sun)}
export const std=(c,r=.32,m=.05)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const loadImg=u=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>j(new Error('img '+u));i.src=u});
const E='node_modules/@lobehub/fluent-emoji-3d/assets/';const EM={};
export const emoji=async c=>EM[c]||(EM[c]=await loadImg(E+c+'.webp').catch(()=>loadImg(E+c+'-fe0f.webp')).catch(()=>loadImg(E+'1f4ca.webp')));
const FL={};export const flag=async cc=>FL[cc]||(FL[cc]=await loadImg(`node_modules/flag-icons/flags/4x3/${cc}.svg`).catch(()=>null));
export async function avatar(d){const [c,g]=cv(640,480);if(d.em){const e=await emoji(d.em);const k=g.createRadialGradient(320,200,20,320,240,430);k.addColorStop(0,'#ffffff');k.addColorStop(1,d.c);g.fillStyle=k;g.fillRect(0,0,640,480);
  if(d.person){g.fillStyle='#14121f';g.textAlign='center';const w=d.n.split(' ').filter(x=>x),s=w.length>1?w[0][0]+w.at(-1)[0]:d.n.slice(0,2);g.font='290px Anton';g.lineWidth=22;g.strokeStyle='#fff';g.strokeText(s,320,335);g.fillText(s,320,335);g.drawImage(e,14,270,196,196);const f=d.cc&&await flag(d.cc);if(f){g.fillStyle='#fff';g.fillRect(444,336,184,132);g.drawImage(f,450,342,172,120)}}
  else g.drawImage(e,110,30,420,420)}else{const f=d.cc&&await flag(d.cc);if(f)g.drawImage(f,0,0,640,480);else{g.fillStyle=d.c;g.fillRect(0,0,640,480)}}return tex(c)}
// ---- numbers
const f0=topic.fmt||'n';
export function long(v,f=f0){const a=Math.abs(v),cur=f[0]=='$'?'$':'';if(f[0]=='%')return v.toFixed(1)+'%';const u='un'.includes(f[0])?f.slice(1).trim():'',sp=u.startsWith('/')?'':' ';for(const [d,w] of [[1e12,'TRILLION'],[1e9,'BILLION'],[1e6,'MILLION']])if(a>=d)return cur+(v/d).toFixed(2)+' '+w+(u?sp+u:'');
 const t=a>=100||('n$'.includes(f[0])&&a>=10)||(f[0]=='n')?Math.round(v).toLocaleString('en-US'):a>=10?v.toFixed(1):v.toFixed(2).replace(/\.?0+$/,'')||'0';return cur+t+(u?sp+u:'')}
export function tick(v,f=f0){const a=Math.abs(v),c=f[0]=='$'?'$':'';if(f[0]=='%')return v.toFixed(1)+'%';for(const [d,w] of [[1e12,'T'],[1e9,'B'],[1e6,'M']])if(a>=d)return c+(v/d).toFixed(a/d>=100?1:2)+w;return c+(a>=100||f[0]=='n'?Math.round(v).toLocaleString('en-US'):a>=10?v.toFixed(1):v.toFixed(2))}
// ---- text
export function text(s,X,y,px,fill,o={}){const f=p=>`${o.b?'700 ':''}${p}px ${o.b?'Barlow':'Anton'}`;x.font=f(px);x.textAlign=o.al||'center';const w=x.measureText(s).width;if(o.max&&w>o.max){px*=o.max/w;x.font=f(px)}x.lineJoin='round';if(o.st!==0){x.lineWidth=px*(o.st||.14);x.strokeStyle=o.sc||DK;x.strokeText(s,X,y)}x.fillStyle=fill;x.fillText(s,X,y);return px}
export const pop=(q,X,Y,f)=>{if(q<=0)return;const s=q<1?1+.4*(1-q)**3:1,ga=x.globalAlpha;x.save();x.globalAlpha=ga*cl(q*4);x.translate(X,Y);x.scale(s,s);x.translate(-X,-Y);f();x.restore()};
export const plate=(s,y,c,X=540)=>{x.font='700 54px Barlow';const w=Math.min(960,x.measureText(s).width+56);x.fillStyle=DK+'d8';x.beginPath();x.roundRect(X-w/2,y-50,w,66,16);x.fill();text(s,X,y,54,c,{b:1,max:900,st:.01})};
export const badge=(a,b,X,Y,q)=>pop(q,X,Y,()=>{x.save();x.translate(X,Y);x.rotate(-.05);x.fillStyle='#ff2d55';x.beginPath();x.roundRect(-235,-78,470,150,26);x.fill();text(a,0,-14,56,'#fff',{b:1,st:.01,max:430});text(b,0,55,64,'#ffe27a',{st:.01,max:430});x.restore()});
const wrap=(s,n)=>{if(s.length<=n)return[s];const w=s.split(' ');let b=1e9,k=1;for(let i=1;i<w.length;i++){const d=Math.abs(w.slice(0,i).join(' ').length-w.slice(i).join(' ').length);if(d<b){b=d;k=i}}return[w.slice(0,k).join(' '),w.slice(k).join(' ')]};
export const header=(a=1)=>{const L=wrap(topic.title,24);x.globalAlpha=a;if(L.length==1){text(L[0],540,288,92,'#fff',{max:940});text(topic.sub,540,356,50,ACC,{max:900,b:1})}else{text(L[0],540,240,74,'#fff',{max:940});text(L[1],540,322,74,'#fff',{max:940});text(topic.sub,540,378,46,ACC,{max:900,b:1})}x.globalAlpha=1};
export const mark=(y=1592)=>{x.globalAlpha=.7;text('VERSUS ATLAS',540,y,34,'#fff',{b:1,st:.08});x.globalAlpha=1};
export const V=new T.Vector3(),pj=(a,b,c)=>{V.set(a,b,c).project(C);return[(V.x+1)*540,(1-V.y)*960]};
export const flash=(z,big)=>{if(z>=0&&z<.45){x.fillStyle=`rgba(255,250,230,${(1-z/.45)*(big?.85:.45)})`;x.fillRect(0,0,W,H)}};
// ---- waving banner
export const uT={value:0};
export const banner=(t,w,h)=>new T.Mesh(new T.PlaneGeometry(w,h,44,14),new T.ShaderMaterial({side:T.DoubleSide,uniforms:{t:uT,m:{value:t}},vertexShader:'uniform float t;varying vec2 u;varying float s;void main(){u=uv;vec3 p=position;float a=uv.x,w=a*5.2-t*7.+uv.y*.8;p.z+=sin(w)*.28*a;p.y+=sin(w*.6)*.08*a;s=cos(w)*a;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:'uniform sampler2D m;varying vec2 u;varying float s;void main(){vec3 c=texture2D(m,u).rgb*(.92-.26*s);gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}'}));
// ---- globe or topic medallion
export async function world(it){const g=new T.Group();S.add(g);const ok=it.filter(d=>d.id).length>=it.length*.7;const api={g,ok,hi:()=>{},size:()=>{},geo:()=>null};
 if(!ok){const e=await emoji(topic.emoji),[c,q]=cv(512,512);q.shadowColor='rgba(0,0,0,.45)';q.shadowBlur=26;q.shadowOffsetY=14;q.drawImage(e,26,20,460,460);const p=new T.Mesh(new T.PlaneGeometry(2.2,2.2),new T.MeshBasicMaterial({map:tex(c),transparent:true,side:T.DoubleSide}));g.add(p);api.p=p;return api}
 g.add(new T.Mesh(new T.SphereGeometry(.985,48,32),std(new T.Color(th[1]).multiplyScalar(.6),.55,.2)));const topo=await J('node_modules/world-atlas/countries-110m.json'),fs=feature(topo,topo.objects.countries).features;
 const [c,q]=cv(2048,1024),p=geoPath(geoEquirectangular().translate([1024,512]).scale(2048/6.283185),q);fs.forEach((f,i)=>{q.fillStyle=`rgb(${i+1},0,0)`;q.beginPath();p(f);q.fill()});const D=q.getImageData(0,0,2048,1024).data,P=[],col=[],own=[],N=16000;
 for(let i=0;i<N;i++){const y=1-2*(i+.5)/N,lo=((i*2.399963)%6.283185)-3.141593,la=Math.asin(y),X=Math.floor((lo/6.283185+.5)*2048)%2048,Y=Math.floor((.5-la/3.141593)*1024),k4=(Y*2048+X)*4,id=D[k4]-1;if(D[k4+3]<255||id<0||!fs[id])continue;P.push(Math.cos(la)*Math.sin(lo),y,Math.cos(la)*Math.cos(lo));const k=it.findIndex(d=>d.id===fs[id].id);own.push(k);const cc=new T.Color(k<0?'#9fb2d8':it[k].c);col.push(cc.r,cc.g,cc.b)}
 const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(P,3));ge.setAttribute('color',new T.Float32BufferAttribute(col,3));ge.setAttribute('own',new T.Float32BufferAttribute(own,1));
 const m=new T.ShaderMaterial({uniforms:{hi:{value:-1},s:{value:6},pu:{value:0}},vertexShader:'attribute vec3 color;attribute float own;uniform float hi,s,pu;varying vec3 c;void main(){bool h=hi>=0.&&abs(own-hi)<.5;c=h?vec3(1.,.76,.15)*(1.2+.6*pu):color*(hi>=0.?.45:1.);vec4 m=modelViewMatrix*vec4(position*(h?1.035:1.),1.);gl_Position=projectionMatrix*m;gl_PointSize=s*(h?1.5:1.);}',fragmentShader:'varying vec3 c;void main(){vec2 d=gl_PointCoord-.5;if(dot(d,d)>.25)discard;gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}'});g.add(new T.Points(ge,m));
 const cen=it.map(d=>{const f=fs.find(f=>f.id===d.id);return f?geoCentroid(f):null});api.geo=i=>cen[i];api.hi=(i,p)=>{m.uniforms.hi.value=i;m.uniforms.pu.value=p};api.size=v=>m.uniforms.s.value=v;return api}
export function confetti(){const N=260,cf=new T.InstancedMesh(new T.PlaneGeometry(.2,.32),new T.MeshBasicMaterial({side:T.DoubleSide}),N),cd=[...Array(N)].map((_,i)=>{cf.setColorAt(i,new T.Color(['#ffc22e','#ff4d6d','#35d6ff','#7dff8a','#ffffff'][i%5]));return[(R()-.5)*11,7+R()*13,(R()-.5)*6+1,2.4+R()*2.4,R()*6,R()*7+2]});S.add(cf);const O=new T.Object3D();cf.frustumCulled=false;
 return ce=>{cf.visible=ce>0;if(ce>0){cd.forEach((c,i)=>{const y=c[1]-ce*c[3];O.position.set(c[0]+Math.sin(ce*2+c[4])*.5,((y+9)%20+20)%20-9+(ce<2.2&&y>9?20:0),c[2]);O.rotation.set(ce*c[5]+c[4],ce*c[5]*.7,c[4]);O.updateMatrix();cf.setMatrixAt(i,O.matrix)});cf.instanceMatrix.needsUpdate=true}}}
export const CTA=[['WHAT SHOULD','WE RACE NEXT?','COMMENT YOUR IDEA'],['DID YOU','GUESS #1?','BE HONEST IN THE COMMENTS'],['FOLLOW FOR','6 BATTLES A DAY','NEW FACTS EVERY DAY'],['DO YOU AGREE','WITH THE TOP 3?','TELL US BELOW'],['WHAT DID YOU','EXPECT TO SEE?','TELL US IN THE COMMENTS']][topic.seed%5];
export const done=()=>o.toDataURL('image/jpeg',.93);
