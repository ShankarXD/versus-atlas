import {T,topic,G,S,C,std,world,tex,cv,avatar,RoundedBoxGeometry,o,x} from './lib.js';
const it=topic.items,w=await world(it);w.hi(-1);const g=w.g;const pts=g.children[1].geometry.attributes,col=pts.color,pos=pts.position;
const pals=[];const setCol=rot=>{for(let i=0;i<col.count;i++){const X=pos.getX(i)*Math.cos(rot)+pos.getZ(i)*Math.sin(rot);const c=new T.Color(X<.02?'#ff4b57':'#ffffff');col.setXYZ(i,c.r,c.g,c.b)}col.needsUpdate=true};
g.children[0].material=new T.MeshStandardMaterial({color:'#101a4e',roughness:.45,metalness:.25});
const flags=[];for(const d of it.slice(0,8)){const m=new T.Group(),f=await avatar(d);m.add(new T.Mesh(new RoundedBoxGeometry(1.75,1.35,.22,3,.09),std('#ffffff',.2)));const p=new T.Mesh(new T.PlaneGeometry(1.62,1.22),new T.MeshBasicMaterial({map:f}));p.position.z=.12;m.add(p);S.add(m);flags.push(m)}
const bg=(c,W,H,tilt)=>{const a=c.createLinearGradient(0,0,W,0);a.addColorStop(0,'#c81e3a');a.addColorStop(.5,'#7a1140');c.fillStyle=a;c.fillRect(0,0,W,H);const b=c.createLinearGradient(0,0,W,0);b.addColorStop(.4,'#13236f');b.addColorStop(1,'#1f56e0');c.fillStyle=b;c.beginPath();c.moveTo(W/2+tilt,0);c.lineTo(W,0);c.lineTo(W,H);c.lineTo(W/2-tilt,H);c.fill();c.globalCompositeOperation='lighter';c.strokeStyle='rgba(255,255,255,.05)';c.lineWidth=H*.03;for(let i=1;i<9;i++){c.beginPath();c.arc(W/2,H/2,i*H*.15,0,7);c.stroke()}c.globalCompositeOperation='source-over'};
const vs=(c,X,Y,s)=>{c.font=`${s}px Anton`;c.lineJoin='round';c.textBaseline='alphabetic';c.lineWidth=s*.12;c.strokeStyle='#0a0f33';c.textAlign='right';const sp=s*.015;c.strokeText('V',X-sp,Y);c.textAlign='left';c.strokeText('S',X+sp,Y);c.textAlign='right';c.fillStyle='#ffd23f';c.fillText('V',X-sp,Y);c.textAlign='left';c.fillStyle='#fff';c.fillText('S',X+sp,Y)};
window.TL={frames:2};
window.draw=k=>{const [W,H]=k?[1640,624]:[1080,1080];G.setSize(W,H);C.aspect=W/H;C.fov=30;C.position.set(0,0,k?20:20);C.lookAt(0,0,0);C.updateProjectionMatrix();C.updateMatrixWorld();const [c,q]=cv(W,H);bg(q,W,H,k?60:90);
 const rot=-.35;g.rotation.set(.28,rot,0);setCol(rot);w.size(k?5:9);g.position.set(0,k?.9:0,-2);g.scale.setScalar(k?3.9:4.6);
 flags.forEach((m,i)=>{m.visible=!!k;const s=i%2?1:-1,j=i>>1;m.position.set(s*[6.6,9.9,8.4,12.2][j],[2.4,.6,-2.6,-2.7][j]*.95,-j*.4);m.scale.setScalar([1.25,1.2,1.15,1.05][j]);m.rotation.set(0,-s*.4,s*-.08)});
 G.render(S,C);q.drawImage(G.domElement,0,0);
 if(!k)vs(q,540,745,560);else{vs(q,820,345,260);q.textAlign='center';q.font='118px Anton';q.lineWidth=16;q.strokeStyle='#0a0f33';q.strokeText('VERSUS ATLAS',820,480);q.fillStyle='#fff';q.fillText('VERSUS ATLAS',820,480);q.font='700 46px Barlow';q.lineWidth=9;q.strokeText('6 data battles a day. Real numbers. Who wins?',820,548);q.fillStyle='#ffd23f';q.fillText('6 data battles a day. Real numbers. Who wins?',820,548)}
 return c.toDataURL('image/jpeg',.96)};
window.ready=1;
