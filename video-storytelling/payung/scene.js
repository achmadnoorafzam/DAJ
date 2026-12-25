// "Payung Merah" - 62 s, tanpa sebarang perkataan. draw(t) deterministik.
const W=1080,H=1920,GY=1330,DUR=62;window.DUR=DUR;
const main=document.getElementById('c').getContext('2d');let g=main;
const off=new OffscreenCanvas(W,H).getContext('2d');
const CUT=[0,10,20,28,38,48,62];
// ---------- utiliti ----------
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lp=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,t)=>{const k=cl((t-a)/(b-a));return k*k*(3-2*k)};
const back=(a,b,t)=>{const k=cl((t-a)/(b-a))-1;return 1+2.4*k*k*k+1.4*k*k};
const win=(t,a,b,f=.3)=>ss(a,a+f,t)*(1-ss(b-f,b,t));
const P=(x,y)=>({x,y}),mix=(a,b,k)=>P(lp(a.x,b.x,k),lp(a.y,b.y,k));
const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const mc=(a,b,k)=>{const x=hex(a),y=hex(b);return '#'+x.map((v,i)=>Math.round(lp(v,y[i],cl(k))).toString(16).padStart(2,'0')).join('')};
const lin=(ks,t)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<=ks[i][0])return lp(ks[i-1][1],ks[i][1],(t-ks[i-1][0])/(ks[i][0]-ks[i-1][0]));return ks[ks.length-1][1]};
const pos=(ks,t)=>{let s=0;for(let i=0;i<9;i++)s+=lin(ks,t+(i-4)*.055);return s/9}; // laju tetap, sudut licin
const vel=(ks,t)=>(pos(ks,t+.03)-pos(ks,t-.03))/.06;
const circ=(x,y,r)=>{g.beginPath();g.arc(x,y,Math.max(0,r),0,7)};
const dot=(x,y,r,c)=>{circ(x,y,r);g.fillStyle=c;g.fill()};
const al=(a,f)=>{if(a<=0)return;g.save();g.globalAlpha*=Math.min(1,a);f();g.restore()};
const glow=(x,y,r,c,a)=>al(a,()=>{g.globalCompositeOperation='lighter';const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(.35,c+'66');q.addColorStop(1,c+'00');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)});
const line=(p,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(q.x,q.y):g.moveTo(q.x,q.y));g.stroke()};
const poly=(p,c)=>{g.fillStyle=c;g.beginPath();p.forEach((q,i)=>i?g.lineTo(q.x,q.y):g.moveTo(q.x,q.y));g.closePath();g.fill()};
const rr=(x,y,w,h,r,c)=>{g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()};
const vg=(y0,y1,...c)=>{const q=g.createLinearGradient(0,y0,0,y1);c.forEach((k,i)=>q.addColorStop(i/(c.length-1),k));return q};
function ik(a,b,l1,l2,dir){const dx=b.x-a.x,dy=b.y-a.y,d=Math.min(Math.hypot(dx,dy)||1,l1+l2-.5),q=Math.atan2(dy,dx),c=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));
  return[a,P(a.x+l1*Math.cos(q+dir*c),a.y+l1*Math.sin(q+dir*c)),P(a.x+d*Math.cos(q),a.y+d*Math.sin(q))]}
// ---------- rangka ----------
const BODY={mom:{leg:180,tor:126,hr:45},old:{leg:166,tor:120,hr:45},b5:{leg:86,tor:78,hr:44},b10:{leg:128,tor:98,hr:45},b16:{leg:188,tor:132,hr:46},man:{leg:204,tor:142,hr:47},girl:{leg:78,tor:74,hr:43}};
// p:{k,x,v,dir,lean,ht,cr,hop,hF,hB(sasaran dunia),kF,kB(campuran),brow,smile,closed,look}
function J(p){const b=BODY[p.k],d=p.dir||1,wa=cl(Math.abs(p.v||0)/90),run=ss(260,480,Math.abs(p.v||0)),A=b.leg*(.33+.2*run)*(.35+.65*wa),hop=p.hop||0;
  const ph=(p.x*Math.sign(p.v||1))/(4*b.leg*(.33+.2*run)),foot=o=>{const u=(((ph+o)%1)+1)%1;const st=u<.5;return P(p.x+d*wa*(st?A*(1-4*u):-A+2*A*ss(0,1,(u-.5)*2))+d*(o?-1:1)*(1-wa)*b.leg*.07,GY-7-hop-(st?0:Math.sin((u-.5)*2*Math.PI)*b.leg*(.13+.2*run)*wa))};
  const fF=foot(0),fB=foot(.5),bob=wa*Math.cos(ph*4*Math.PI)*b.leg*.022,lean=(p.lean||0)+wa*.05+run*.16;
  const hip=P(p.x,GY-b.leg-hop+bob+(p.cr||0)),sh=P(hip.x+Math.sin(lean)*d*b.tor,hip.y-Math.cos(lean)*b.tor),ha=lean*.7+(p.ht||0);
  const head=P(sh.x+Math.sin(ha)*d*(b.hr*1.15),sh.y-Math.cos(ha)*(b.hr*1.2)),L=b.tor*.6,sw=Math.sin(ph*2*Math.PI);
  let hF=P(sh.x+d*(8-sw*L*(.75+.5*run)*wa),sh.y+L*(1.86-.6*run)),hB=P(sh.x+d*(4+sw*L*(.75+.5*run)*wa),sh.y+L*(1.86-.6*run));
  if(p.hF)hF=mix(hF,p.hF,p.kF??1);if(p.hB)hB=mix(hB,p.hB,p.kB??1);
  const aF=ik(sh,hF,L,L,d),aB=ik(sh,hB,L,L,d);
  return{...p,b,d,hip,sh,head,fF,fB,aF,aB,L,wa,run,rot:(p.ht||0)*d*.8+(p.tilt||0)*d}}
function face(j,c){const r=j.b.hr/29,d=j.d,h=j.head;g.save();g.translate(h.x,h.y);g.rotate(j.rot);g.scale(d*r,r);const ink='#2a1a1c',lx=j.lx||0,ly=j.ly||0;
  g.strokeStyle=g.fillStyle=ink;g.lineCap='round';g.lineWidth=2.4;
  const bl=((j.T||0)*.31%1)<.035;
  for(const x of[5,18])if(j.closed||bl){g.beginPath();g.arc(x,j.smile?3:-1,4,j.smile?3.4:.25,j.smile?6.0:2.9);g.stroke()}else{g.beginPath();g.ellipse(x+lx,ly,2.6,3.7,0,0,7);g.fill()}
  const b=j.brow||0;g.strokeStyle=c||ink;g.beginPath();g.moveTo(0,-9+b*3);g.lineTo(8,-9-b*3);g.moveTo(15,-9-b*3);g.lineTo(22,-9+b*3);g.stroke();
  g.strokeStyle=ink;g.beginPath();
  if(j.open){g.ellipse(12,11,4.6,5,0,0,Math.PI);g.closePath();g.fillStyle='#8c2f39';g.fill()}
  else if(j.smile)g.arc(12,7,6,.35,2.8);else if(b>.3)g.arc(12,16,5,3.6,5.9);else{g.moveTo(8,12);g.lineTo(16,12)}g.stroke();
  al(.35,()=>{g.beginPath();g.ellipse(21,8,4.5,3,0,0,7);g.fillStyle='#ff7272';g.fill()});
  if(j.wr){g.strokeStyle='#8a5b45';g.lineWidth=1.3;g.beginPath();g.moveTo(-1,3);g.lineTo(-5,1);g.moveTo(-1,5);g.lineTo(-5,6);g.moveTo(4,9);g.quadraticCurveTo(3,13,6,16);g.stroke();g.strokeStyle='#6d5a50';g.lineWidth=1.8;for(const x of[5,18]){g.beginPath();g.arc(x,0,6.4,0,7);g.stroke()}g.beginPath();g.moveTo(11.4,0);g.lineTo(11.6,0);g.stroke()}
  if(j.tear>0){const k=j.tear;g.fillStyle='#d9f3ff';g.beginPath();g.ellipse(7,5+k*13,2.1,3.2,0,0,7);g.fill()}
  g.restore()}
const limb=(q,w,c1,c2,k=.55)=>{if(c2){line(q,w,c2);line([q[0],q[1],mix(q[1],q[2],k)],w+3,c1)}else line(q,w,c1)};
function shoe(f,d,s,c){g.save();g.translate(f.x,f.y);g.scale(d*s,s);g.beginPath();g.moveTo(-11,-12);g.lineTo(8,-12);g.quadraticCurveTo(26,-6,27,7);g.lineTo(-12,7);g.closePath();g.fillStyle=c;g.fill();g.restore()}
// ---------- ibu ----------
function mom(j,t){const a=j.age||0,wet=j.wet||0,sk='#d79b74',sk2='#c4875f',top=mc(mc('#2a9d8f','#7a93a8',a),'#10373f',wet*.38),top2=mc(top,'#0b2a33',.28),skt=mc(mc('#1f6f78','#5b6f86',a),'#0c2a33',wet*.35),tu=mc(mc('#f7d9a8','#d9cfe0',a),'#8c7a78',wet*.3),tu2=mc(tu,'#8c5f58',.28);
  const d=j.d,h=j.hip,s=j.sh,e=j.head,r=j.b.hr,wd=j.wind||0,fl=Math.sin(t*8)*7*wd;
  limb(j.aB,23,top2);dot(j.aB[2].x,j.aB[2].y,12,sk2);if(j.cane)cane(j.aB[2]);
  shoe(j.fB,d,.95,'#5a3a3a');shoe(j.fF,d,.95,'#6b4545');
  const x0=Math.min(j.fF.x,j.fB.x,h.x-20)-20,x1=Math.max(j.fF.x,j.fB.x,h.x+20)+20;
  g.beginPath();g.moveTo(h.x-32,h.y-20);g.quadraticCurveTo(h.x-46,h.y+70,x0-d*wd*14+fl,GY-22-(j.hop||0));g.lineTo(x1-d*wd*14+fl,GY-22-(j.hop||0));g.quadraticCurveTo(h.x+46,h.y+70,h.x+32,h.y-20);g.closePath();g.fillStyle=skt;g.fill();
  const kx=j.wa*Math.sin(j.x/60)*5;
  g.beginPath();g.moveTo(s.x-28,s.y+2);g.quadraticCurveTo(s.x,s.y-14,s.x+28,s.y+2);g.quadraticCurveTo(h.x+34,h.y-34,h.x+50+kx-d*wd*8,h.y+72);g.quadraticCurveTo(h.x,h.y+84,h.x-50+kx-d*wd*16+fl,h.y+72);g.quadraticCurveTo(h.x-34,h.y-34,s.x-28,s.y+2);g.fillStyle=top;g.fill();
  g.save();g.clip();for(let i=0;i<16;i++){const k=i/16*1.6,x=lp(s.x,h.x,k)+(i%3-1)*24+(i%2)*6,y=lp(s.y,h.y,k)+18;for(let q=0;q<4;q++)dot(x+Math.cos(q*1.57)*4,y+Math.sin(q*1.57)*4,2.7,mc('#ffe3b0',top,.35+a*.2))}g.restore();
  // tudung
  g.beginPath();g.moveTo(e.x-d*r*.7,e.y-r*.4);g.bezierCurveTo(e.x-d*r*(1.4+wd*.8),e.y+r*.4,e.x-d*r*(1.4+wd*1.8),e.y+r*1.3+fl,e.x-d*r*(1.15+wd*2.5),e.y+r*2.25-wd*r*1.2+fl*2);g.lineTo(e.x,e.y+r*1.3);g.closePath();g.fillStyle=tu2;g.fill();
  g.beginPath();g.moveTo(e.x-d*r*.98,e.y);g.quadraticCurveTo(e.x-d*r*1.15,e.y+r*1.4,s.x-d*36,s.y+32);g.quadraticCurveTo(s.x+d*8,s.y+68,s.x+d*36,s.y+20);g.quadraticCurveTo(e.x+d*r*.95,e.y+r,e.x+d*r*.84,e.y+r*.3);g.closePath();g.fillStyle=tu;g.fill();
  dot(e.x,e.y,r*1.06,tu);g.beginPath();g.ellipse(e.x+d*r*.32,e.y+r*.06,r*.69,r*.8,j.rot,0,7);g.fillStyle=sk;g.fill();
  g.strokeStyle=tu2;g.lineWidth=3;g.beginPath();g.arc(e.x-d*2,e.y,r*.92,d>0?3.5:4.6,d>0?4.8:5.9);g.stroke();
  face({...j,T:t+1.3,wr:a>.6},a>.6?'#a9a3a3':0);
  limb(j.aF,24,mc(top,'#ffffff',.06));dot(j.aF[2].x,j.aF[2].y,12.5,sk);
  if(wet>.15&&!j.dry)for(let i=0;i<6;i++){const k=(t*.9+rnd(i))%1,q=[j.aF[1],j.aB[1],P(h.x-44,h.y+70),P(h.x+40,h.y+74),P(e.x-d*r*.9,e.y+r*1.7),P(s.x+d*30,s.y+30)][i];al(wet*(1-k),()=>dot(q.x,q.y+8+k*k*110,3.4,'#dff3ff'))}}
function cane(h){line([P(h.x,h.y),P(h.x+0,GY-3)],9,'#7b5233');g.strokeStyle='#7b5233';g.lineWidth=9;g.beginPath();g.arc(h.x-10,h.y-2,10,Math.PI,0);g.stroke()}
// ---------- anak lelaki (kuning = dia, semua umur) ----------
function boy(j,t){const k=j.k,sk='#c98a5e',sk2='#b57a50',Y='#f5b83d',Y2='#d99a22',nv='#26395c',nv2='#1c2b48',d=j.d,h=j.hip,s=j.sh,e=j.head,r=j.b.hr,b=j.b,w={b5:20,b10:21,b16:26,man:29}[k];
  const top=k=='b10'?'#f4f4ef':Y,top2=k=='b10'?'#d6d9dc':Y2,sho=k=='b5'?'#3fa7d6':k=='b10'?'#22242e':k=='man'?'#3b2a24':'#f0f0f0';
  const kd=-d,lg=(f)=>{const D=Math.hypot(f.x-h.x,f.y-8-h.y),q=lp(D*.503,b.leg*.52,cl(j.wa*1.4+(j.cr||0)/20+(j.hop||0)/20));return ik(h,P(f.x,f.y-8),q,q,kd)};
  limb(j.aB,w-2,top2,k=='b5'||k=='b10'?sk2:0,-.4+.0);dot(j.aB[2].x,j.aB[2].y,w*.52,sk2);
  if(j.bag)bag(j.aB[2]);
  const short=k=='b5'||k=='b10';
  for(const[f,c,c2]of[[j.fB,nv2,sk2],[j.fF,nv,sk]]){const q=lg(f);if(short){line(q,w,c2);line([q[0],mix(q[0],q[1],.86)],w+9,c)}else line(q,w+3,c);shoe(f,d,k=='b5'?.72:k=='b10'?.82:1.02,sho)}
  if(k=='b10'){g.save();g.translate((s.x+h.x)/2-d*32,(s.y+h.y)/2+2);g.rotate(Math.atan2(s.x-h.x,h.y-s.y));rr(-24,-42,48,80,18,Y2);rr(-24+(d>0?0:12),-6,36,34,10,Y);g.restore()}
  const tw={b5:52,b10:52,b16:64,man:70}[k];
  line([P(lp(h.x,s.x,.08),lp(h.y,s.y,.08)),P(lp(h.x,s.x,.86),lp(h.y,s.y,.86))],tw,top);
  if(k=='man'){const fx=d*22;line([P(s.x+fx,s.y+10),P(h.x+fx,h.y-14)],16,'#fff7e6');line([P(s.x+fx+d*2,s.y+14),P(h.x+fx+d*2,h.y-40)],7,'#b3362f')}
  if(k=='b16'){line([P(s.x-d*30,s.y+2),P(s.x+d*14,s.y+4)],24,Y2)}
  if(k=='b10')line([P(s.x+d*8,s.y+2),P(h.x+d*10,h.y-26)],8,Y2);
  line([s,mix(s,e,.6)],22,sk2);dot(e.x,e.y,r,sk);dot(e.x-(j.hd||d)*r*.3,e.y+r*.12,r*.2,sk2);
  g.save();g.translate(e.x,e.y);g.rotate(j.rot);g.scale((j.hd||d)*r/29,r/29);g.beginPath();g.arc(-2,-4,30.5,Math.PI*.8,Math.PI*1.87);g.quadraticCurveTo(12,-12,0,-13);g.quadraticCurveTo(-10,-10,-13,-2);g.quadraticCurveTo(-16,6,-23,15);g.closePath();g.fillStyle='#1b1620';g.fill();
  g.strokeStyle='#1b1620';g.lineWidth=5;g.lineCap='round';g.beginPath();g.moveTo(-6,-32);g.quadraticCurveTo(-4,-43,6,-42);g.moveTo(-10,-31);g.quadraticCurveTo(-13,-40,-5,-45);g.stroke();
  if(k=='b16'){g.strokeStyle='#e9ecf5';g.lineWidth=5;g.beginPath();g.arc(-3,-3,33,Math.PI*1.02,Math.PI*1.72);g.stroke();g.beginPath();g.roundRect(-14,-8,14,22,6);g.fillStyle='#e9ecf5';g.fill()}
  g.restore();face({...j,d:j.hd||d,T:t});
  if(j.phone){const q=j.aF[2];glow(q.x+d*6,q.y-24,120,'#8fd0ff',.5);g.save();g.translate(q.x+d*4,q.y-18);g.rotate(d*.25);rr(-11,-20,22,40,4,'#141a2c');rr(-d*2-8,-17,16,34,2,'#a9dcff');g.restore()}
  limb(j.aF,w,mc(top,'#ffffff',.12),short?sk:0,-.4);dot(j.aF[2].x,j.aF[2].y,w*.54,sk)}
function bag(q){line([P(q.x,q.y),P(q.x,q.y+22)],7,'#51382a');rr(q.x-46,q.y+20,92,GY-q.y-30,10,'#8a5a3b');for(const o of[-26,18])rr(q.x+o,q.y+20,9,GY-q.y-30,0,'#6b4229');dot(q.x-32,GY-6,6,'#222');dot(q.x+32,GY-6,6,'#222')}
function girl(j,t){const sk='#d79b74',d=j.d,h=j.hip,s=j.sh,e=j.head,r=j.b.hr,p='#f27aa0',p2='#d95d86';
  limb(j.aB,19,p2);dot(j.aB[2].x,j.aB[2].y,10,sk);
  for(const f of[j.fB,j.fF]){line(ik(h,P(f.x,f.y-8),40,40,-d),17,sk);shoe(f,d,.74,'#f5b83d')}
  poly([P(s.x-20,s.y),P(s.x+20,s.y),P(h.x+42,h.y+26),P(h.x-42,h.y+26)],p);
  for(const o of[-1,1]){const sw=Math.sin(t*9+o)*6*j.wa;g.beginPath();g.ellipse(e.x-d*r*.8+(o>0?-d*8:d*4),e.y+10+sw,15,26,d*.4,0,7);g.fillStyle='#1b1620';g.fill()}
  dot(e.x,e.y,r,sk);g.save();g.translate(e.x,e.y);g.rotate(j.rot);g.scale(d*r/29,r/29);g.beginPath();g.arc(-1,-3,30.5,Math.PI*.85,Math.PI*1.95);g.quadraticCurveTo(8,-14,-8,-6);g.quadraticCurveTo(-15,4,-22,12);g.closePath();g.fillStyle='#1b1620';g.fill();g.restore();face({...j,T:t+.6});
  limb(j.aF,20,mc(p,'#ffffff',.12));dot(j.aF[2].x,j.aF[2].y,10,sk)}
// ---------- payung ----------
// u:{c:pusat kanopi, h:tangan, R, o:buka, f:terbalik, patch, col}
function umb(u,t){const c=u.c,h=u.h,a=Math.atan2(c.x-h.x,h.y-c.y),R=u.R,o=lp(.13,1,u.o??1),C=u.col||['#e63946','#c22b3a','#f2606b'],f=1-2*(u.f||0);
  const e=P(h.x-Math.sin(a)*34,h.y+Math.cos(a)*34);line([e,P(c.x+Math.sin(a)*R*.5,c.y-Math.cos(a)*R*.5)],7,'#3a2a2a');g.strokeStyle='#7b4a2c';g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(h.x-Math.sin(a)*14,h.y+Math.cos(a)*14);g.lineTo(e.x,e.y);g.arc(e.x-9,e.y,9,0,Math.PI);g.stroke();
  g.save();g.translate(c.x,c.y);g.rotate(a);g.scale(o,(f<0?f*.8:f)*(1+(1-o)*.5));const top=-R*.62,n=6;
  const X=i=>-R+2*R*(.5-.5*Math.cos(i/n*Math.PI)),B=i=>Math.sin(i/n*Math.PI)*R*.06;
  // bahagian dalam
  g.beginPath();g.ellipse(0,0,R*.97,R*.13,0,0,7);g.fillStyle=mc(C[1],'#200810',.5);g.fill();
  for(let i=0;i<n;i++){g.beginPath();g.moveTo(0,top);g.quadraticCurveTo(X(i)*.92,top*.92,X(i),B(i));const m=(X(i)+X(i+1))/2;g.quadraticCurveTo(m,(B(i)+B(i+1))/2-R*.1,X(i+1),B(i+1));g.quadraticCurveTo(X(i+1)*.92,top*.92,0,top);g.closePath();g.fillStyle=[C[1],C[0],C[2],C[0],C[1],mc(C[1],'#000000',.15)][i];g.fill()}
  g.strokeStyle='#00000022';g.lineWidth=2;for(let i=1;i<n;i++){g.beginPath();g.moveTo(0,top);g.quadraticCurveTo(X(i)*.92,top*.92,X(i),B(i));g.stroke()}
  for(let i=0;i<=n;i++)dot(X(i),B(i)+2,4,'#f3e3d0');
  if(u.patch){g.save();g.translate(-R*.38,top*.52);g.rotate(-.35);rr(-19,-16,38,32,4,'#f7d9a8');g.setLineDash([6,5]);g.strokeStyle='#8a5a3b';g.lineWidth=2.5;g.strokeRect(-15,-12,30,24);g.setLineDash([]);g.restore()}
  line([P(0,top),P(0,top-R*.12)],7,'#3a2a2a');g.restore()}
// ---------- latar ----------
function palm(x,y,h,q,t,c='#3f8468',tr='#5f4636'){g.strokeStyle=tr;g.lineWidth=20;g.lineCap='round';g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+q*10,y-h*.5,x+q*46,y-h);g.stroke();for(let i=0;i<8;i++){const an=-Math.PI*(-.06+i/7*1.12)+Math.sin(t*1.7+i+x)*.06,X=x+q*46,Y=y-h,ex=X+Math.cos(an)*150,ey=Y+Math.sin(an)*80+52;g.strokeStyle=i%2?c:mc(c,'#0f3d33',.3);g.lineWidth=20;g.beginPath();g.moveTo(X,Y);g.quadraticCurveTo((X+ex)/2,Y+Math.sin(an)*110-14,ex,ey);g.stroke()}}
function hut(x,L,k){g.save();g.translate(x,GY-60);g.scale(1.15,1.15);const w=mc('#e6cfa6','#9d8f82',k),ro=mc('#a8452f','#6f4138',k);
  for(const q of[-170,-60,50,160])rr(q,-90,16,96,2,'#54382a');rr(-190,-300,370,214,4,w);for(let i=0;i<9;i++)rr(-190,-282+i*23,370,3,0,mc(w,'#6b4a33',.3));
  poly([P(-240,-292),P(-120,-440),P(120,-440),P(230,-292)],ro);poly([P(-120,-440),P(120,-440),P(108,-466),P(-108,-466)],mc(ro,'#000000',.25));
  for(const q of[-150,80]){rr(q,-240,70,82,3,mc('#40506a','#ffd676',L));line([P(q+35,-240),P(q+35,-158)],5,'#6b4a33');line([P(q,-200),P(q+70,-200)],5,'#6b4a33');glow(q+35,-200,170,'#ffc860',L*.5)}
  rr(-36,-232,70,144,3,'#6b4a33');rr(-200,-90,392,16,2,'#6b4a33');for(let i=0;i<4;i++)rr(-38-i*5,-66+i*18,76+i*10,9,2,'#6b4a33');g.restore()}
function school(x){const y=GY-70;rr(x-520,y-420,1040,420,4,'#93a7b5');rr(x-540,y-450,1080,40,4,'#5f7488');rr(x-520,y-225,1040,22,0,'#6f8597');for(let r=0;r<2;r++)for(let i=0;i<8;i++){rr(x-485+i*125,y-375+r*215,80,95,3,'#5b7186');rr(x-485+i*125,y-375+r*215,80,44,3,'#e6cf8f')}rr(x-60,y-150,120,150,3,'#4b5f73');line([P(x+610,y+10),P(x+610,y-560)],10,'#cfd8de')}
function flagc(x,t){g.fillStyle='#f5b83d';g.beginPath();const y=GY-625;g.moveTo(x,y);for(let i=0;i<=10;i++)g.lineTo(x+i*17,y+Math.sin(i*.8-t*9)*7*(i/10+.2));for(let i=10;i>=0;i--)g.lineTo(x+i*17,y+90+Math.sin(i*.8-t*9)*7*(i/10+.2));g.fill()}
function shops(x,n,c){for(let i=0;i<n;i++){const X=x+i*250,y=GY-64,h=430+rnd(i+3)*110,k=c[i%c.length];rr(X,y-h,246,h,0,k);rr(X-4,y-h-18,254,24,2,mc(k,'#000000',.3));for(const q of[28,140]){rr(X+q,y-h+60,76,110,36,mc(k,'#101828',.55));if(rnd(i*3+q)>.4)rr(X+q+6,y-h+92,64,72,2,'#e9cf95')}
  poly([P(X-6,y-218),P(X+252,y-218),P(X+264,y-166),P(X-18,y-166)],i%2?'#8f5d63':'#55758a');rr(X+16,y-160,214,160,2,mc(k,'#0d1424',.65));rr(X+30,y-146,120,100,2,'#d9c48c')}}
function bus(x,t,mv,sonK){const y=GY+6;g.save();g.translate(x,Math.sin(t*(mv>0?22:14))*1.6);
  al(.35,()=>{g.beginPath();g.ellipse(520,y+4,560,20,0,0,7);g.fillStyle='#0a1020';g.fill()});
  rr(0,y-560,1060,520,46,'#f1e6d0');rr(0,y-250,1060,210,20,'#2a7f8c');rr(0,y-262,1060,16,0,'#f5b83d');rr(30,y-580,900,30,12,'#d9ccb4');
  rr(40,y-505,130,430,10,'#17243a');rr(48,y-497,55,412,6,mc('#2b3f5e','#ffe2a0',.32));rr(109,y-497,54,412,6,mc('#2b3f5e','#ffe2a0',.32));
  for(let i=0;i<5;i++){rr(205+i*150,y-500,132,190,14,'#22344f');rr(205+i*150,y-500,132,190,14,'#ffe2a044')}rr(960,y-505,100,250,18,'#a9c8d6');
  if(sonK>0){const hx=271,hy=y-385;g.save();g.beginPath();g.roundRect(205,y-500,132,190,14);g.clip();al(sonK,()=>{const w=win(t,34.6,37.6,.3);line([P(hx,hy+100),P(hx,hy+70)],90,'#f5b83d');const jj={b:BODY.man,d:-1,head:P(hx,hy),rot:0,smile:1,brow:.6,T:t};dot(hx,hy,47,'#c98a5e');g.save();g.translate(hx,hy);g.scale(-47/29,47/29);g.beginPath();g.arc(-2,-4,30.5,Math.PI*.8,Math.PI*1.87);g.quadraticCurveTo(12,-12,0,-13);g.quadraticCurveTo(-10,-10,-13,-2);g.quadraticCurveTo(-16,6,-23,15);g.closePath();g.fillStyle='#1b1620';g.fill();g.restore();face(jj);const hh=P(hx-52+Math.sin(t*9)*9*w,hy+18-10*w);dot(hh.x,hh.y,13,'#c98a5e')});g.restore()}
  for(const w of[250,820]){dot(w,y-42,66,'#0f3f4a');dot(w,y-42,54,'#1c1f2b');dot(w,y-42,25,'#b9c0cc');for(let i=0;i<5;i++){const a=x/54+i*1.256;dot(w+Math.cos(a)*15,y-42+Math.sin(a)*15,4,'#5a6170')}}
  rr(1035,y-170,26,46,8,'#ffe9a8');glow(1055,y-148,260,'#ffe2a0',.7);rr(-3,y-170,16,46,6,'#e63946');glow(4,y-148,130,'#ff4d4d',.5);g.restore()}
function city(cx,t){for(let l=0;l<2;l++)for(let i=-3;i<16;i++){const w=150+rnd(i+l*50)*110,h=(l?420:680)+rnd(i+9+l*50)*(l?330:420),x=i*190+(l?40:0),y=GY-60;rr(x,y-h,w,h,3,l?'#1d2550':'#161c41');for(let a=0;a<Math.floor(w/34)-1;a++)for(let b=0;b<Math.floor(h/46)-1;b++){const q=rnd(i*31+a*7+b*13+l*101);if(q>.62)rr(x+18+a*34,y-h+24+b*46,16,24,2,q>.9?'#8fd0ff':q>.74?'#ffd889':'#6b6c8f')}}}
const lamp=(x,on)=>{line([P(x,GY-20),P(x,GY-560),P(x+90,GY-590)],13,'#1a2140');rr(x+70,GY-600,64,18,8,'#1a2140');if(on){dot(x+102,GY-580,13,'#fff2c8');glow(x+102,GY-575,330,'#ffd27a',.75);al(.10,()=>poly([P(x+82,GY-575),P(x+122,GY-575),P(x+290,GY),P(x-90,GY)],'#ffe2a0'))}};
const PAL=[['#5b7c98','#c3d6d6','#86a8ab','#5f8a80','#6f8483'],['#2b3b56','#74879a','#55697d','#45606a','#4d5e6c'],['#4a4d6d','#a89fb0','#7c7b96','#666684','#5e6079'],['#3c4c69','#c9a594','#7d7f95','#5f6a80','#59627a'],['#0b1030','#303a70','#1c2450','#161c41','#1b2347'],['#46536f','#9aa3ae','#70808f','#557267','#5f6f74']];
const SUN=['#6db4d3','#ffe0a1','#9cc4a8','#5aa07a','#9fb3a2'];
function wipe(t){for(let i=1;i<6;i++){const T=CUT[i],k=(t-T)/1.3+.5;if(k<=0||k>=1)continue;const rev=i==5,ww=1560;let x=lp(W+170,-ww-170,k);if(rev)x=lp(-ww-170,W+170,k);
  g.save();g.translate(x,0);
  if(i==1||i==5){const c=i==1?'#1d3a3c':'#141b33';rr(0,-40,ww,2000,0,c);for(let q=0;q<13;q++)for(const X of[0,ww])dot(X+(rnd(q+X)-.5)*70,q*165,115+rnd(q)*40,c);for(let q=0;q<70;q++)al(.5,()=>dot(rnd(q)*ww,rnd(q+70)*1920,40+rnd(q+9)*70,mc(c,'#3a6b62',.22)))}
  else if(i==2){rr(0,-40,ww,2000,0,'#59414a');for(let r=0;r<26;r++)for(let q=-1;q<11;q++)rr(Math.max(0,q*150+(r%2)*75),r*76+4,Math.min(142,q<0?67:142),68,4,mc('#6e4e54','#80595a',rnd(r*11+q)))}
  else{const c=i==3?'#3f4a60':'#0f1430';rr(0,-40,ww,2000,0,c);for(let q=0;q<5;q++)rr(60+q*300,-40,16,2000,0,mc(c,'#000000',.25));rr(0,0,26,1920,0,mc(c,'#ffffff',.12))}
  g.restore()}}
// ---------- cerita ----------
function story(t){const s=t<10?0:t<20?1:t<28?2:t<38?3:t<48?4:5,o={s,ppl:[],umb:[],rain:1,sl:-.12,wind:.12,z:1.5,cx:0,line:1420,sun:0,glo:[]};
  const add=(d,p)=>{const j=J(p);o.ppl.push([d,j]);return j};
  if(s==0||s==9){Object.assign(o,act1(t,add));}
  if(s==1){ // sekolah + ribut
    const K=[[10,-100],[13,330],[16.4,330],[20,900]],kx=pos(K,t),v=vel(K,t),hug=win(t,13.6,15.8,.45),fl=ss(13.15,13.35,t)*(1-ss(15.75,15.95,t)),sq=ss(12.4,13.2,t)*(1-ss(16,17.4,t)),sh=Math.sin(t*30)*2.5*hug;
    const mx=kx-168+hug*86,hand0=P(kx-54,GY-272),up=ss(15.6,16.1,t);
    const c=mix(P(kx+24+Math.sin(t*2)*4,GY-402),P(kx+100+sh*3,GY-455),fl),hand=mix(hand0,P(kx+26,GY-330),hug*(1-up));
    const m=add(mom,{k:'mom',x:mx,v:v||(vel(K,t)),lean:.03+hug*.42,ht:hug*.25,hF:hand,hB:P(kx+40,GY-165),kB:hug,brow:.5+sq*.5,closed:hug>.6,smile:t>17||t<12,wind:.15+sq*.85,wet:.75,age:.12});
    const b=add(boy,{k:'b10',x:kx+sh,v,lean:-hug*.1,cr:hug*26,ht:-hug*.2,brow:hug,closed:hug>.6,smile:hug<.3,hF:P(kx+6,GY-170),kF:hug*.9,hB:P(kx-20,GY-175),kB:hug*.9});
    if(hug>.004)o.ppl.reverse();
    o.umb.push({c:P(c.x+sh,c.y),h:m.aF[2],R:150,f:fl,o:1,beh:hug<.004});o.noShelter=fl>.5;
    Object.assign(o,{cx:kx-55+ (1-ss(10,12,t))*30,z:1.42+.28*win(t,13.4,16.2,.8),sl:-.14-sq*.6,rain:1.15+sq*.7,wind:.15+sq,shake:win(t,13.1,14,.2)})}
  if(s==2){ // remaja
    const T=[[20,0],[23.3,560],[24.7,900],[28,1370]],M=[[20,-172],[23.3,388],[23.7,410],[24.75,410],[26.1,955],[28,1198]],tx=pos(T,t),mx=pos(M,t),gap=ss(23.2,23.6,t)*(1-ss(25.6,26.2,t)),sh=win(t,22.95,23.75,.25);
    const near=P(tx+30,GY-492),c=mix(near,P(mx+118,GY-470-ss(25,26,t)*22),gap),sad=win(t,23.3,25.2,.4);
    const m=add(mom,{k:'mom',x:mx,v:vel(M,t),lean:.12-sad*.08,ht:sad*.35-.12*(1-sad),hF:mix(P(mx+118,GY-352),P(mx+92,GY-300),gap),brow:.35+sad*.65,wind:.15,wet:.85,age:.35,closed:0,ly:sad*1.6});
    add(boy,{k:'b16',x:tx,v:vel(T,t),lean:.06+gap*.1,ht:.3,ly:1.8,brow:-.35-sh*.5,phone:1,hF:P(tx+78,GY-262),hB:P(tx-96+Math.sin(t*16)*18*sh,GY-372),kB:sh});
    o.umb.push({c,h:m.aF[2],R:156,patch:1,beh:1});
    Object.assign(o,{cx:lp((tx+mx)/2+30,(tx+mx)/2+30,1),z:1.36-.12*gap+.12*sad*0,sl:-.15})}
  if(s==3){ // perpisahan
    const S=[[28,152],[32.7,152],[34,470]],M=[[28,0],[38,0]],bx=360+Math.pow(Math.max(0,t-35.2),2.2)*270,hug=win(t,30.9,32.6,.45),giv=ss(29.7,30.5,t),go=ss(32.6,33,t),inn=ss(33.75,34.05,t);
    let sx=pos(S,t)-hug*66;const mx=hug*16,wv=win(t,34.7,37.4,.4),alone=ss(33.6,35.2,t),dn=ss(37,37.8,t);
    const hs=P(sx-70,GY-300),hm=P(mx+94,GY-318),c0=P(sx+34,GY-500),c=mix(mix(c0,P(mx+70,GY-512),hug),P(sx+48,GY-496),go);
    o.bus=[bx,t,t>35.2?1:0,inn];
    const m=add(mom,{k:'mom',x:mx,v:0,lean:.02+hug*.12+dn*.08,ht:-.12*(1-dn)+dn*.25,age:.55,wet:.55+.45*alone,wind:.12+.1*alone,hF:mix(mix(hm,P(sx+22,GY-262),hug),mix(P(mx+42,GY-175),P(mx+62+Math.sin(t*9)*22,GY-425),wv),go),kF:1-ss(37,37.6,t)*.9,hB:P(sx+16,GY-225),kB:hug,brow:.45+alone*.5,smile:t<37.1,closed:hug>.5,tear:ss(36,37.6,t)*.98});
    const b=J({k:'man',x:sx,v:vel(S,t),dir:go>.5?1:-1,ht:go<.5?.12:0,brow:.55,smile:1,closed:hug>.5,lean:hug*.12,hF:mix(mix(P(sx-52,GY-262),P(mx+92,GY-306),win(t,29.4,30.3,.4)),mix(hs,P(sx+80,GY-300),go),giv),hB:hug>.02&&0?0:P(sx+(go>.5?-46:44),GY-170),bag:1});
    const u={c,h:mix(m.aF[2],b.aF[2],giv),R:156,patch:1,o:1-ss(33.5,33.85,t)};
    if(inn<1){o.ppl.push([(j,t)=>al(1-inn,()=>{boy(j,t);if(go>=.5)umb(u,t);else hd(u)}),b]);if(go<.5)o.umbB=[u];if(inn<.5)o.shel=[u]}
    if(hug>.05)o.ppl.reverse();
    Object.assign(o,{cx:lp(100,120,go)+230*win(t,33.7,36.4,.8)-ss(35.6,37.5,t)*70,z:1.42-.27*ss(32.4,34.2,t)-.07*ss(35,38,t),sl:-.1,rain:1+alone*.25})}
  if(s==4){ // bandar, teringat
    const S=[[38,-430],[40.7,0],[46.5,0],[48,-900]],x=pos(S,t),v=vel(S,t),back2=t>46.35,rea=win(t,44.6,46.3,.5),dw=win(t,45.3,46.4,.35),lookL=t>41&&t<43.4;
    const d=back2||lookL?-1:1;
    const f1=lp(1,-1,Math.max(ss(40.8,41.2,t)*(1-ss(43.2,43.6,t)),ss(46.2,46.5,t)));
    const b=add(boy,{k:'man',x,v,dir:d,brow:.25+ss(41.5,44,t)*.75,ht:dw*.35-(1-dw)*.02,ly:dw*2,hF:P(x+f1*82,GY-312),hB:P(x+150,GY-300),kB:rea*(d>0?1:0),closed:0,tear:ss(45,46.3,t)});
    o.umb.push({c:P(x+f1*46,GY-505),h:b.aF[2],R:158,patch:1});
    if(rea>.3)o.palm=b.aB[2];
    if(t>40.9&&t<46.4){o.ghost=1;o.ga=win(t,41,46.3,.8)}
    Object.assign(o,{cx:x+20-(1-ss(38,40.6,t))*0+(back2?-ss(46.4,47.4,t)*90:0),z:1.36+.16*ss(43.5,45.5,t)-.2*ss(46.3,47,t),sl:-.1,rain:1.1})}
  if(s==5){ // giliran anak
    const M=[[48,330],[50.7,200],[55,200],[62,-330]],mx=pos(M,t),S=[[48,1500],[49.4,1150],[50.9,372],[55,372],[62,-158]],sx=pos(S,t),rch=ss(50.3,51,t),up=win(t,51.1,52,.3),face2=t>51.95&&t<54.8,tch=win(t,52.6,54.6,.5);
    const G=[[48,1500],[55.6,820],[57.1,372-85+175-0],[62,-158+152]],gx=pos(G,t),gk=ss(56.9,57.4,t);
    o.sun=ss(57,60.5,t);const calm=ss(56.8,59.8,t);
    const c=mix(P(sx-60,GY-505),P(mx-14,GY-456+ss(51,51.6,t)*-14),rch);
    const m=add(mom,{k:'old',x:mx,v:vel(M,t),dir:face2?1:-1,lean:.3-.1*win(t,51,55,.5),ht:-.15-up*.5-tch*.3,age:1,wet:1-ss(51,57,t)*.6,dry:t>51.2,wind:.12,brow:.9*(1-ss(51.6,52.6,t)),smile:t>52,closed:t>53.4&&t<54.4,cane:1,hB:P(mx+(face2?52:-62),GY-160),hF:face2?P(sx-24,GY-392):P(mx-14,GY-190),kF:face2?tch:.6,tear:face2?ss(52.2,54.2,t):0});
    const see=win(t,57.6,59.6,.4);
    const b=add(boy,{k:'man',x:sx,v:vel(S,t),dir:-1,hd:see>.5?1:-1,ht:(t<55?.28*rch:.05)+see*.12*0,ly:see*1.5,hF:P(sx-104*rch-60*(1-rch)-0,GY-318),hB:P(sx+30,GY-190),smile:t>51.4,open:see>.6,brow:.7*(1-ss(51.5,52.5,t)),closed:t>53.4&&t<54.4,lean:rch*.04});
    if(see>.5)b.rot=.3*see;
    o.umb.push({c,h:b.aF[2],R:158,patch:1});
    if(t>55){const j=add(girl,{k:'girl',x:gx,v:vel(G,t),dir:-1,ht:-.3*gk,smile:1,open:gk>.5&&t<60,hop:gk*Math.abs(Math.sin(t*5))*8*(1-calm),hF:P(gx-44,GY-215-gk*34),hB:P(gx-30,GY-200-gk*30)});o.umb.push({c:P(gx-62+(1-gk)*62,GY-295-gk*62),h:j.aF[2],R:92,col:['#f5b83d','#d99a22','#ffd06b']})}
    Object.assign(o,{cx:lp(mx+30,(mx+sx)/2+20+gk*45,rch),z:1.5+.22*win(t,51.4,55,.8)-.22*ss(56,58.6,t),sl:-.1,rain:1.1*(1-calm),line:1420})}
  return o}
function act1(t,add){const K=[[0,150],[3.7,150],[10,900]],kx=pos(K,t),v=vel(K,t),mx=kx-150,op=back(.45,.85,t),mv=ss(2.3,3.1,t),cold=win(t,1,3,.3),hp=t>5.9&&t<6.7?Math.sin((t-5.9)/.8*Math.PI)*62:t>8&&t<8.7?Math.sin((t-8)/.7*Math.PI)*46:0;
  const c=mix(P(mx+26,GY-478),P(kx+24,GY-348),mv),hand=mix(P(mx+58,GY-300),P(kx-44,GY-222),mv);
  const m=add(mom,{k:'mom',x:mx,v,lean:.03+mv*.05,ht:.1+cold*.2,ly:1.5,hF:hand,brow:.2+cold*.7*(1-mv),smile:t>2.9,wet:ss(3,8,t)*.75,wind:.12,closed:t>6.2&&t<7.2,hB:P(kx-34,GY-108),kB:0});
  add(boy,{k:'b5',x:kx+Math.sin(t*42)*1.6*cold*(1-mv),v,hop:hp,brow:cold*(1-mv),ht:-.12*(1-cold),smile:t>2.9||t<.8,open:hp>5,hF:mix(P(kx+18,GY-104),P(kx+60,GY-190),hp>0?ss(0,30,hp):0),kF:Math.max(cold*(1-mv),hp>0?ss(0,30,hp):0),hB:mix(P(kx-14,GY-108),P(kx-58,GY-185),hp>0?ss(0,30,hp):0),kB:Math.max(cold*(1-mv),hp>0?ss(0,30,hp):0)});
  return{umb:[{c,h:m.aF[2],R:142,o:op,beh:1}],cx:kx-52,z:1.62-.1*ss(4,7,t),sl:-.1,rain:ss(-.6,.6,t),splash:[[6.7,615],[8.7,820]]}}
// ---------- bingkai ----------
function sceneBack(o,t,L){const s=o.s,p=PAL[s].map((c,i)=>s==5?mc(c,SUN[i],o.sun):c);
  g.setTransform(1,0,0,1,0,0);g.fillStyle=vg(0,1300,p[0],p[1]);g.fillRect(0,0,W,H);
  if(s==5&&o.sun>0){glow(250,980,900,'#ffcf7a',o.sun*.7);dot(250,980,0,'#fff');al(o.sun,()=>dot(250,960,86,'#fff4cf'));
    const R=['#e76f6f','#f2a65a','#f7dc6f','#7bc67e','#5dade2','#8e7cc3'];R.forEach((c,i)=>al(.42*ss(.35,1,o.sun),()=>{g.strokeStyle=c;g.lineWidth=20;g.beginPath();g.arc(620,1330,760-i*20,Math.PI,Math.PI*2);g.stroke()}))}
  L(.06);for(let i=0;i<9;i++){const x=i*300-900+((t*9+i*40)%300),y=250+rnd(i)*330,c=mc(p[0],s==5?mc('#8f9bab','#ffffff',o.sun):p[1],.45);al(s==4?.35:.6-.25*o.sun,()=>{g.beginPath();for(const[a,b,r]of[[-90,14,56],[-30,-16,82],[50,-6,72],[110,18,52]]){g.moveTo(x+a+r,y+b);g.arc(x+a,y+b,r,0,7)}g.roundRect(x-146,y+10,308,60,30);g.fillStyle=c;g.fill()})}
  L(.15);if(s!=4){const pt=[P(-1500,2200)];for(let x=-1500;x<=1900;x+=30)pt.push(P(x,GY-190-90*Math.sin(x*.004+s*2)-40*Math.sin(x*.011+s)));pt.push(P(1900,2200));poly(pt,p[2])}
  L(.4);
  if(s==0||s==5){for(let i=0;i<9;i++)palm(-900+i*330+rnd(i+s)*120,GY-50,430+rnd(i)*170,rnd(i+4)>.5?1:-1,t,mc(p[3],p[2],.35),mc('#5f4636',p[2],.45))}
  if(s==1){school(260);flagc(870,t)}
  if(s==2)shops(-700,11,['#7d7391','#8f7f8c','#6b7492']);
  if(s==3)shops(-900,9,['#6f7690','#8b7a86','#5f6d88']);
  if(s==4)city(0,t);
  L(1);const gr=vg(GY-72,GY+560,mc(p[4],p[1],.28),mc(p[4],'#0b1020',s==4?.4:.3));
  if(s==0||s==5){poly([P(-3000,GY-66),P(4000,GY-66),P(4000,GY-10),P(-3000,GY-10)],p[3]);hut(s==0?-260:-560,s==0?.8:.35+.65*o.sun,s==0?0:.55);palm(s==0?-20-560:-180-90,GY-40,560,1,t,mc('#3f8468',p[3],.4));palm(s==0?700:640,GY-40,520,-1,t,mc('#3f8468',p[3],.4))}
  g.fillStyle=gr;g.fillRect(-3000,GY-34,9000,1200);
  rr(-3000,GY-40,9000,9,0,mc(p[4],'#ffffff',.22));
  if(s==1)for(let i=-8;i<26;i++){rr(i*74,GY-140,13,104,5,mc('#cfd8de',p[3],.45))}if(s==1)rr(-700,GY-118,2700,9,0,mc('#cfd8de',p[3],.45));
  if(s==2||s==4)for(let i=-2;i<5;i++)lamp(i*640+(s==4?250:90),s==4);
  if(s==3){line([P(-250,GY-30),P(-250,GY-440)],13,'#39445a');dot(-250,GY-470,48,'#f5b83d');dot(-250,GY-470,36,'#2a7f8c');rr(-275,GY-486,50,26,6,'#fff7e6');dot(-262,GY-458,5,'#fff7e6');dot(-238,GY-458,5,'#fff7e6')}
  // lopak
  for(let i=-6;i<18;i++){const x=i*340+rnd(i+s*9)*160,y=GY+44+rnd(i+30)*170;al(.3,()=>{g.beginPath();g.ellipse(x,y,110+rnd(i)*80,13+rnd(i+2)*9,0,0,7);g.fillStyle=mc(p[1],'#ffffff',.25);g.fill()})}
}
const hd=u=>dot(u.h.x,u.h.y,12.5,'#cf9268');
function people(o,t){for(const u of o.umb.concat(o.umbB||[]))if(u.beh||o.umbB)umb(u,t);for(const[f,j]of o.ppl)f(j,t);for(const u of o.umb)if(!u.beh)umb(u,t);
  // tangan di atas pemegang
  for(const u of o.umb)dot(u.h.x,u.h.y,12.5,'#cf9268')}
function draw(t){t=Math.min(t,DUR-.001);const o=story(t);const z=o.z,shk=(o.shake||0)*5,cx=o.cx+Math.sin(t*51)*shk,cy=GY-(o.line-960)/z+Math.cos(t*43)*shk;
  const L=q=>g.setTransform(z,0,0,z,540-cx*q*z,960-cy*z);
  g=main;g.globalAlpha=1;sceneBack(o,t,L);L(1);
  const vx0=cx-600/z,vx1=cx+600/z,vy0=cy-980/z,sh=(o.noShelter?[]:o.umb).concat(o.shel||[]).filter(u=>(u.o??1)>.5);
  const cov=(x,y)=>sh.some(u=>y>u.c.y-u.R*.35&&Math.abs(x-u.c.x-o.sl*(y-u.c.y)*-1)<u.R*.96);
  const rain=(n,a,sp,len,w,seed)=>{g.strokeStyle='#eaf5ff';g.lineCap='round';const HH=GY+40-vy0;for(let i=0;i<n;i++){const y=vy0+((rnd(i+seed)*HH+t*sp*(.8+rnd(i+5)*.4))%HH),n0=Math.floor((rnd(i+seed)*HH+t*sp*(.8+rnd(i+5)*.4))/HH);let x=vx0-200+rnd(i*3+seed+n0*17)*(vx1-vx0+400);x-=o.sl*(y-vy0)*-1*-1*-1;if(cov(x,y+len*.6))continue;al(a*(.5+rnd(i+1)*.5),()=>{g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(x-o.sl*-1*len*-1*-1,y+len);g.stroke()})}};
  rain(Math.floor(150*o.rain),.32,900,34,1.8,900);
  if(o.bus)bus(...o.bus);
  // ingatan
  if(o.ghost){g=off;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);const gt=3.9+(t-41)*1.16,A=[];const add=(f,p)=>{const j=J(p);A.push([f,j]);return j};const a=act1(gt,add),dx=-560+(t-41)*88-(150+Math.max(0,gt-3.7)*0);
    g.setTransform(z,0,0,z,540-(cx-dx)*z,960-(cy+26)*z);people({ppl:A,umb:a.umb},gt);
    for(let i=0;i<46;i++){const u=a.umb[0],mx=A[0][1].x,x=mx-70+rnd(i)*330,y=GY-560+((rnd(i+9)*560+gt*700)%560);if(y>u.c.y-50&&Math.abs(x-u.c.x)<u.R)continue;if(y>GY-430&&x>mx-34&&x<mx+30&&0)continue;al(.8,()=>line([P(x,y),P(x-2,y+30)],2.4,'#fff0c0'))}
    g=main;const gc=A[0][1].x+dx+70;L(1);glow(gc,GY-230,430,'#ffb84d',.55*o.ga);g.setTransform(1,0,0,1,0,0);al(o.ga*.9,()=>{g.filter='sepia(.55) brightness(1.18)';g.drawImage(off.canvas,0,0)});g.filter='none';L(1)}
  // pantulan basah
  g=off;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);L(1);people(o,t);const pc=off.canvas;g=main;
  g.setTransform(1,0,0,1,0,0);const gl=960+(GY-cy)*z;al(.2*(1-o.sun*.4),()=>{g.save();g.beginPath();g.rect(0,gl,W,H);g.clip();g.translate(0,2*gl);g.scale(1,-1);g.filter='blur(5px)';g.drawImage(pc,0,0);g.restore()});g.filter='none';
  L(1);for(const[,j]of o.ppl)al(.28,()=>{g.beginPath();g.ellipse(j.x,GY+3,j.b.leg*.42,9,0,0,7);g.fillStyle='#0a1020';g.fill()});
  g.setTransform(1,0,0,1,0,0);g.drawImage(pc,0,0);L(1);
  // percikan pada kanopi, kepala terdedah, tanah
  if(o.rain>.05){const tk=(x,y,i,r)=>{const k=(t*3.3+rnd(i))%1;al((1-k)*.85*Math.min(1,o.rain),()=>{for(const d of[-1,0,1])dot(x+d*(6+k*17),y-9*Math.sin(k*3)-(d?0:7*(1-k)),2.4*r,'#f2faff')})};
    for(const u of sh)for(let i=0;i<9;i++){const q=Math.floor(t*3.3+rnd(i)),a=-Math.PI*(.12+.76*rnd(i*7+q));tk(u.c.x+Math.cos(a)*u.R*.86,u.c.y+Math.sin(a)*u.R*.6,i,1)}
    for(const[f,j]of o.ppl){if(cov(j.head.x,j.head.y-j.b.hr))continue;for(let i=0;i<6;i++){const q=Math.floor(t*3.3+rnd(i+40)),k=rnd(i*5+q),a=-Math.PI*(.12+.76*k);i<4?tk(j.head.x+Math.cos(a)*j.b.hr,j.head.y+Math.sin(a)*j.b.hr,i+40,1.15):tk(j.sh.x-j.d*(10+k*22),j.sh.y-2,i+40,1.15)}}
    if(o.palm)for(let i=0;i<3;i++)tk(o.palm.x,o.palm.y-8,i+70,1.1);
    for(let i=0;i<34*o.rain;i++){const q=Math.floor(t*2.4+rnd(i)),k=(t*2.4+rnd(i))%1,x=lp(vx0,vx1,rnd(i*3+q*7)),y=GY+4+rnd(i+q*3)*230;if(cov(x,GY)&&y<GY+60)continue;al((1-k)*.5,()=>{g.beginPath();g.ellipse(x,y,5+k*26,2+k*6,0,0,7);g.strokeStyle='#e8f4ff';g.lineWidth=2;g.stroke()})}}
  for(const[t0,x]of o.splash||[]){const a=t-t0;if(a>=0&&a<.8)for(let i=0;i<34;i++){const vx=(rnd(i)-.5)*520,vy=-(120+rnd(i+9)*380),y=GY+vy*a+900*a*a;if(y<GY+22)al(1-a/.8,()=>dot(pos([[0,150],[3.7,150],[10,900]],t0)+vx*a,y,3+rnd(i+4)*6,'#dff2ff'))}}
  rain(Math.floor(120*o.rain),.6,1350,52,2.8,40);
  if(o.sun>0)for(let i=0;i<22;i++)al(o.sun*(.4+.4*Math.sin(t*2+i)),()=>dot(vx0+((rnd(i)*(vx1-vx0)+t*14)%(vx1-vx0)),GY-60-rnd(i+8)*620,2.5+rnd(i)*3,'#fff1b8'));
  // rumput hadapan
  L(1.5);if(o.s==0||o.s==5||o.s==1)for(let i=-30;i<230;i++){const x=i*21-300+rnd(i)*18,cl2=.5+.5*Math.sin(x*.011+rnd(o.s)*6),h=26+rnd(i+3)*60+cl2*70,by=cy+960/z+20,w=5+rnd(i+6)*4,bn=(rnd(i+2)-.45)*46+(o.wind*46+Math.sin(t*2.2+x*.02)*9)*h/90;g.fillStyle=mc(mc('#1b4543','#3f8260',o.sun),'#0d2a2f',rnd(i)*.75);g.beginPath();g.moveTo(x-w,by);g.quadraticCurveTo(x-w*.4,by-h*.6,x+bn,by-h);g.quadraticCurveTo(x+w*1.3,by-h*.5,x+w,by);g.fill()}
  g.setTransform(1,0,0,1,0,0);const q=g.createRadialGradient(540,1000,620,540,1000,1250);q.addColorStop(0,'#0000');q.addColorStop(1,`rgba(6,10,28,${.5-.32*o.sun})`);g.fillStyle=q;g.fillRect(0,0,W,H);
  if(o.sun>0)al(o.sun*.12,()=>{g.fillStyle='#ffc46b';g.fillRect(0,0,W,H)});
  if(o.s==1){const f=[13.15,17.6].reduce((m,x)=>{const d=t-x;return Math.max(m,d<0||d>.4?0:(1-d/.4)*(d>.07&&d<.12?.2:1))},0);al(f*.4,()=>{g.fillStyle='#e6eeff';g.fillRect(0,0,W,H)})}
  wipe(t);const e=ss(61.2,61.95,t);al(e,()=>{g.fillStyle='#fff3d6';g.fillRect(0,0,W,H)})}
window.ready=Promise.resolve();
window.frame=(t,q=.94)=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',q).slice(23)};
