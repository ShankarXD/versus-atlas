// skyscraper reveal: every lit window = a fixed amount
import {T,topic as tp,BPM,B,x,R,cl,ss,eo,mix,W,H,FPS,ACC,avatar,tick,long,text as tx,CTA,done} from './lib.js';
const GAP=5.6,BW=3.2,COLS=10,CELL=BW/COLS;
const src=tp.items.map(d=>({...d,s:d.v,v:d.v.at(-1)})).sort((a,b)=>a.v-b.v).slice(-10),mxv=src.at(-1).v,sym=v=>tick(v);
const nice=(()=>{const q=mxv/1450,e=10**Math.floor(Math.log10(q));return [1,2,2.5,5,10].map(m=>m*e).find(m=>m>=q)})();
const M3=[src[0],src.at(-3)],half=nice*500,YR=tp.times;
const topic={perWindow:nice,items:src,hook:['IF EVERY WINDOW','WAS '+long(nice),tp.noun||'...'],key:'1 WINDOW = '+long(nice)+(tp.noun?' '+tp.noun:''),markers:[...M3.map(d=>({v:d.v,av:d,t:d.n})),{v:half,t:sym(half)},{v:src.at(-2).v,av:src.at(-2),t:src.at(-2).n}],payoff:['#1 '+src.at(-1).n,long(mxv),(tp.facts[0]||[])[0]||''],cta:[CTA[0],CTA[1]],source:'Data: '+tp.source};
const it=topic.items,N=it.length;for(const d of it)d.ft=await avatar(d);
// timeline in beats: each shot = {start,len,hit}
let b=4;const big=i=>i>=N-2;
it.forEach((d,i)=>{d.b0=b;d.len=big(i)?(i==N-1?10:8):4;d.hit=big(i)?6:2;b+=d.len;d.h=d.v/topic.perWindow/COLS*CELL;d.x=i*GAP;});
const FIN=b,END=b+12;window.TL={bpm:BPM,passes:it.map(d=>d.b0),hits:it.filter((d,i)=>!big(i)).map(d=>d.b0+d.hit),big:it.filter((d,i)=>big(i)).map(d=>d.b0+d.hit),rolls:it.filter((d,i)=>big(i)).map(d=>[d.b0,d.b0+d.hit]),end:END,frames:Math.round(END*B*FPS),seed:tp.seed};
const G=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});G.setSize(W,H);G.outputColorSpace=T.SRGBColorSpace;
const S=new T.Scene(),C=new T.PerspectiveCamera(42,W/H,.5,900);
const tex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t},cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
// dusk sky
S.add(new T.Mesh(new T.SphereGeometry(600,24,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:`varying vec3 p;float h(vec3 q){return fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5);}void main(){float y=normalize(p).y;vec3 c=mix(vec3(.98,.42,.20),vec3(.52,.13,.36),smoothstep(-.02,.09,y));c=mix(c,vec3(.13,.07,.30),smoothstep(.07,.26,y));c=mix(c,vec3(.02,.03,.12),smoothstep(.22,.6,y));gl_FragColor=vec4(c,1.);}`})));
// stars, far city, clouds
{const p=[];for(let i=0;i<500;i++){const a=R()*6.28,e=.2+R()*1.2;p.push(500*Math.cos(a)*Math.cos(e),500*Math.sin(e),500*Math.sin(a)*Math.cos(e))}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));S.add(new T.Points(g,new T.PointsMaterial({color:0xcfd6ff,size:2.4,sizeAttenuation:false,transparent:true,opacity:.7})));}
{const [c,g]=cv(64,128);g.fillStyle='#1a1030';g.fillRect(0,0,64,128);for(let i=0;i<16;i++)for(let j=0;j<8;j++)if(R()<.35){g.fillStyle=`rgba(255,${170+R()*60|0},120,${.15+R()*.5})`;g.fillRect(j*8+2,i*8+2,4,4)}
const t=tex(c),m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshBasicMaterial({map:t}),260),M=new T.Matrix4();
for(let i=0;i<260;i++){const z=-35-R()*170,h=(3+R()*R()*16)*(1+(-z)/200);M.makeScale(5+R()*6,h,5);M.setPosition(-130+R()*320,h/2,z);m.setMatrixAt(i,M)}S.add(m)}
const clouds=[];{const [c,g]=cv(256,128);for(let i=0;i<40;i++){const X=40+R()*176,Y=50+R()*36,r=14+R()*26,q=g.createRadialGradient(X,Y,0,X,Y,r);q.addColorStop(0,'rgba(255,190,190,.2)');q.addColorStop(1,'rgba(255,170,190,0)');g.fillStyle=q;g.fillRect(0,0,256,128)}
const t=tex(c);for(let i=0;i<26;i++){const m=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true,depthWrite:false,opacity:.75}));const s=16+R()*18;m.scale.set(s,s*.42,1);m.position.set(20+R()*60,20+R()*30,-8-R()*40);clouds.push(m);S.add(m)}}
// glossy plaza: mirrored towers under a translucent floor
const floor=new T.Mesh(new T.PlaneGeometry(1200,1200),new T.MeshBasicMaterial({color:0x120a22,transparent:true,opacity:.8}));floor.rotation.x=-Math.PI/2;floor.renderOrder=2;S.add(floor);
const mirror=new T.Group();mirror.scale.y=-1;S.add(mirror);
const uT={value:0};
for(const d of it){const rows=Math.ceil(d.v/topic.perWindow/COLS),P=22,[c,g]=cv(COLS*P,rows*P);g.fillStyle='#160d28';g.fillRect(0,0,c.width,c.height);
 let left=Math.round(d.v/topic.perWindow);for(let r=0;r<rows;r++)for(let k=0;k<COLS&&left>0;k++,left--){const w=R();g.fillStyle=w<.08?d.c:`hsl(${34+R()*14},100%,${58+R()*28}%)`;g.fillRect(k*P+4,c.height-(r+1)*P+4,P-8,P-7)}
 d.h=rows*CELL;const t=d.tex=tex(c);t.wrapT=T.RepeatWrapping;const [c2,g2]=cv(64,rows*P);g2.fillStyle='#0e0820';g2.fillRect(0,0,64,rows*P);g2.fillStyle=d.c;g2.globalAlpha=.55;for(let r=0;r<rows;r+=2)g2.fillRect(0,r*P,64,3);g2.globalAlpha=1;g2.fillRect(0,0,5,rows*P);g2.fillRect(59,0,5,rows*P);const t2=d.tex2=tex(c2);t2.wrapT=T.RepeatWrapping;
 const side=new T.MeshBasicMaterial({map:t2}),front=new T.MeshBasicMaterial({map:t}),cap=new T.MeshBasicMaterial({color:d.c});
 const geo=new T.BoxGeometry(BW,1,BW);geo.translate(0,.5,0);
 d.m=new T.Mesh(geo,[side,side,cap,cap,front,front]);d.m2=d.m.clone();d.m.position.x=d.m2.position.x=d.x;S.add(d.m);mirror.add(d.m2);d.m.material.forEach(m=>m.side=T.DoubleSide);
 const top=d.top=new T.Group();top.position.x=d.x;const pole=new T.Mesh(new T.CylinderGeometry(.06,.08,4.3,8),new T.MeshBasicMaterial({color:0xf3e9ff}));pole.position.set(-2,2.15,0);
 const base=new T.Mesh(new T.BoxGeometry(BW+.3,.18,BW+.3),cap);base.position.x=0;pole.position.x=-1.5;top.add(pole,base);
 const fm=new T.Mesh(new T.PlaneGeometry(3.6,2.7,48,16),new T.ShaderMaterial({side:T.DoubleSide,uniforms:{t:uT,m:{value:d.ft},ph:{value:R()*6}},
 vertexShader:'uniform float t,ph;varying vec2 u;varying float s;void main(){u=uv;vec3 p=position;float a=uv.x;float w=a*5.2-t*6.5+ph+uv.y*.8;p.z+=sin(w)*.34*a;p.y+=sin(w*.6)*.10*a-a*a*.12;s=cos(w)*a;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
 fragmentShader:'uniform sampler2D m;varying vec2 u;varying float s;void main(){vec3 c=texture2D(m,u).rgb;c=c*(.80-.30*s)+max(0.,-s)*.10;gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}'}));
 fm.position.set(.33,2.9,0);top.add(fm);S.add(top);
 // sparks
 const K=140,v=[];for(let i=0;i<K;i++){const a=R()*6.28,q=2+R()*8;v.push([Math.cos(a)*q,3+R()*9,Math.sin(a)*q*.7])}d.sv=v;const sg=new T.BufferGeometry();sg.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(K*3),3));
 d.sp=new T.Points(sg,new T.PointsMaterial({color:d.c,size:.22,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));d.sp.frustumCulled=false;S.add(d.sp);}
const grow=(d,i,bt)=>{const q=(bt-d.b0)/d.hit;return big(i)?mix(cl((q-.08)/.92),ss((q-.08)/.92),.55):eo((q-.12)/.88)};
const pose=(i,bt)=>{const d=it[i],g=grow(d,i,Math.max(bt,d.b0)),l=(bt-d.b0)/d.len,sg=i%2?1:-1;const a=sg*(.42-.22*l),q=bt-d.b0,w=big(i)?ss(q/1.1)*(1-ss((q-5)/1.3)):0,r=16.5-1.6*l+11*w;const y=Math.max(1.2,d.h*g);return{t:[d.x,y+3.15-1.9*w,0],a,r,e:(big(i)?.02:.10)}};
const toCam=p=>({p:[p.t[0]+Math.sin(p.a)*p.r,p.t[1]+p.r*p.e,Math.cos(p.a)*p.r],t:p.t});
const mx=(A,Z,k)=>({p:A.p.map((v,i)=>mix(v,Z.p[i],k)),t:A.t.map((v,i)=>mix(v,Z.t[i],k))});
const mid=(N-1)*GAP/2,hook=bt=>{const k=bt/4;return{p:[2+k*1.5,1.6+k*1.6,3.4+k*7],t:[0,1.7+k*.8,0]}};
const fin=bt=>{const k=(bt-FIN)/12;return{p:[mid+mix(-34,20,k),33,146-8*k],t:[mid,36.5,0]}};
const text=(s,y,px,fill,o={})=>{x.font=`${o.w||''} ${px}px ${o.f||'Anton'}`;x.textAlign=o.al||'center';const w=x.measureText(s).width;if(o.max&&w>o.max){px*=o.max/w;x.font=`${o.w||''} ${px}px ${o.f||'Anton'}`}x.lineJoin='round';x.lineWidth=px*.13;x.strokeStyle='rgba(10,4,24,.85)';x.strokeText(s,o.x??540,y);x.fillStyle=fill;x.fillText(s,o.x??540,y)};
const pop=(q,f)=>{const k=cl(q);const s=k<1?1+.35*(1-k)**3-.0:1;x.save();x.globalAlpha=cl(q*4);x.translate(540,450);x.scale(s,s);x.translate(-540,-450);f();x.restore()};
const V=new T.Vector3();
window.draw=f=>{const t=f/FPS,bt=t/B;uT.value=t;let cur=-1;it.forEach((d,i)=>{if(bt>=d.b0)cur=i});const isFin=bt>=FIN,isHook=bt<4;
 let cam;if(isHook)cam=hook(bt);else if(isFin)cam=mx(toCam(pose(N-1,bt)),fin(bt),ss((bt-FIN)/3.2));else{cam=toCam(pose(cur,bt));const k=ss((bt-it[cur].b0)/1.1);if(k<1)cam=mx(cur?toCam(pose(cur-1,bt)):hook(bt),cam,k)}
 let sh=0;it.forEach(d=>{const q=bt-d.b0-d.hit;if(q>=0&&q<1)sh=Math.max(sh,(1-q)**3*(d.len>4?.42:.16))});
 C.position.set(cam.p[0]+Math.sin(f*2.1)*sh,cam.p[1]+Math.sin(f*2.9+1)*sh,cam.p[2]);C.lookAt(...cam.t);C.updateMatrixWorld();
 clouds.forEach((m,i)=>{m.material.opacity=isFin?.3:.5});
 it.forEach((d,i)=>{let g=isHook?(i==0?1:0):grow(d,i,bt);if(i==0&&!isHook)g=Math.max(g,1-ss((bt-4)*3));g=cl(g);const vis=g>.002;d.m.visible=d.m2.visible=d.top.visible=vis;if(isHook)d.top.visible=true;if(vis){const h=d.h*g;d.m.scale.y=d.m2.scale.y=h;d.tex.repeat.y=d.tex2.repeat.y=g;d.top.position.y=h;const fs=isFin?mix(1,1.32,ss((bt-FIN)/3)):1;d.top.scale.setScalar(fs)}
 const q=(bt-d.b0-d.hit)*B;d.sp.visible=q>=0&&q<1.6;if(d.sp.visible){const p=d.sp.geometry.attributes.position;d.sv.forEach((v,k)=>p.setXYZ(k,d.x+v[0]*q*(1-.25*q),d.h+.5+v[1]*q-6*q*q,v[2]*q));p.needsUpdate=true;d.sp.material.opacity=1-q/1.6}});
 G.render(S,C);x.globalAlpha=1;x.drawImage(G.domElement,0,0);
 let g=x.createLinearGradient(0,0,0,820);g.addColorStop(0,'rgba(12,5,30,.78)');g.addColorStop(1,'rgba(12,5,30,0)');x.fillStyle=g;x.fillRect(0,0,W,820);
 if(isHook){topic.hook.forEach((s,i)=>pop((bt-(i?i*.8:-1))*2,()=>text(s,430+i*170,150,i==1?'#ffc24b':'#fff',{max:900})))}
 else if(!isFin){const d=it[cur],q=bt-d.b0,gr=grow(d,cur,bt);
  // height markers on the giants
  if(big(cur))topic.markers.forEach(m=>{if(m.t===d.n||m.v>d.v)return;const y=m.v/topic.perWindow/COLS*CELL;V.set(d.x+BW/2,y,BW/2).project(C);const X=(V.x+1)*540,Y=(1-V.y)*960;V.set(d.x-BW/2,y,BW/2).project(C);const X0=(V.x+1)*540;if(Y<740||Y>1880||d.h*gr<y)return;x.strokeStyle='#fff';x.lineWidth=6;x.beginPath();x.moveTo(X0,Y);x.lineTo(X+30,Y);x.stroke();let L=X+40;if(m.av){x.drawImage(m.av.ft.image,L,Y-27,72,54);L+=84}text(m.t,Y+18,52,'#fff',{al:'left',x:L,f:'Barlow',w:700,max:1050-L})});
  pop(q*2.2,()=>{text('#'+(N-cur),330,130,d.c);text(d.n,500,150,'#fff',{max:940})});
  const done1=q>=d.hit,sc=done1?1+.22*(1-cl((q-d.hit)*1.6))**2:1;x.save();x.translate(540,600);x.scale(sc,sc);x.translate(-540,-600);text(long(done1?d.v:d.v*cl(gr)),650,128,done1?'#ffc24b':'#ffe7b8',{max:940});x.restore();
  const g0=d.s[0],pc=g0>0&&YR?(d.v/g0-1)*100:0;if(done1&&pc)pop((q-d.hit)*3,()=>text(`${pc<0?'DOWN':'UP'} ${pc>=1000?Math.round(d.v/g0)+'×':Math.abs(pc).toFixed(0)+'%'} SINCE ${YR[0]}`,728,56,pc<0?'#ff8d85':'#8df0b4',{f:'Barlow',w:700}))}
 else{const q=bt-FIN-1.5;if(q>0)pop(q*2,()=>{text(topic.payoff[0],360,130,'#fff',{max:900});text(topic.payoff[1],530,165,'#ffc24b',{max:900});text(topic.payoff[2],630,66,'#fff',{f:'Barlow',w:700,max:900})});if(q>4)pop((q-4)*2,()=>{const c=topic.cta;text(c[0],985,84,'#fff',{x:400,max:620});text(c[1],1085,84,'#ffc24b',{x:400,max:620})});if(q>3.5)text(topic.source,1150,34,'#d9cdea',{f:'Barlow',w:700,x:400})}
 if(!isFin&&!(cur>=0&&big(cur)&&bt-it[cur].b0<it[cur].hit+.3)){x.fillStyle='rgba(14,6,32,.86)';x.beginPath();x.roundRect(150,1572,780,92,46);x.fill();text(topic.key,1637,54,'#ffd98a',{f:'Barlow',w:700,max:720})}
 it.forEach(d=>{const z=bt-d.b0-d.hit;if(z>=0&&z<.35){x.fillStyle=`rgba(255,240,220,${(1-z/.35)*(d.len>4?.6:.22)})`;x.fillRect(0,0,W,H)}});
 text('@VERSUS.ATLAS',1700,34,'rgba(255,255,255,.7)',{f:'Barlow',w:700});if(bt<4)text(tp.title+' '+tp.sub,900,64,ACC,{max:920});return done()};
window.ready=1;
