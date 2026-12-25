// Kit kongsi: utiliti lukisan + rangka watak pandangan hadapan (dipakai oleh bangku/ dan balang/)
const W=1080,H=1920,GY=1330;
const main=document.getElementById('c').getContext('2d');let g=main;
const off=new OffscreenCanvas(W,H).getContext('2d');
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lp=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,t)=>{const k=cl((t-a)/(b-a));return k*k*(3-2*k)},win=(t,a,b,f=.4)=>ss(a,a+f,t)*(1-ss(b-f,b,t));
const back=(a,b,t)=>{const k=cl((t-a)/(b-a))-1;return 1+2.4*k*k*k+1.4*k*k};
const P=(x,y)=>({x,y}),mix=(a,b,k)=>P(lp(a.x,b.x,k),lp(a.y,b.y,k));
const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const mc=(a,b,k)=>{const x=hex(a),y=hex(b);return '#'+x.map((v,i)=>Math.round(lp(v,y[i],cl(k))).toString(16).padStart(2,'0')).join('')};
const key=(ks,t)=>{if(t<=ks[0][0])return ks[0].slice(1);for(let i=1;i<ks.length;i++)if(t<=ks[i][0]){const k=ss(ks[i-1][0],ks[i][0],t);return ks[i].slice(1).map((v,j)=>typeof v=='string'?mc(ks[i-1][j+1],v,k):lp(ks[i-1][j+1],v,k))}return ks[ks.length-1].slice(1)};
const circ=(x,y,r)=>{g.beginPath();g.arc(x,y,Math.max(0,r),0,7)},dot=(x,y,r,c)=>{circ(x,y,r);g.fillStyle=c;g.fill()};
const al=(a,f)=>{if(a<=.003)return;g.save();g.globalAlpha*=Math.min(1,a);f();g.restore()};
const glow=(x,y,r,c,a)=>al(a,()=>{g.globalCompositeOperation='lighter';const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(.35,c+'66');q.addColorStop(1,c+'00');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)});
const line=(p,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(q.x,q.y):g.moveTo(q.x,q.y));g.stroke()};
const rr=(x,y,w,h,r,c)=>{g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()};
function ik(a,b,l,dir){const dx=b.x-a.x,dy=b.y-a.y,d=Math.min(Math.hypot(dx,dy)||1,2*l-.5),q=Math.atan2(dy,dx),c=Math.acos(cl(d/(2*l),-1,1));return[a,P(a.x+l*Math.cos(q+dir*c),a.y+l*Math.sin(q+dir*c)),P(a.x+d*Math.cos(q),a.y+d*Math.sin(q))]}
function flower(x,y,r,a,s=1){g.save();g.translate(x,y);g.rotate(a);g.scale(1,s);for(let i=0;i<5;i++){g.rotate(Math.PI*.4);g.beginPath();g.ellipse(0,-r*.62,r*.46,r*.6,0,0,7);g.fillStyle=i%2?'#ff8fb8':'#ff78a9';g.fill()}dot(0,0,r*.3,'#ffd45e');g.restore()}
const petal=(x,y,r,a,c)=>{g.save();g.translate(x,y);g.rotate(a);g.beginPath();g.ellipse(0,0,r,r*.55,0,0,7);g.fillStyle=c;g.fill();g.restore()};
// ---------- watak (pandangan hadapan) ----------
// p:{k,x,hy(tinggi pinggul),lean,tilt,turn,nod,aL,aR(sasaran tangan),A(umur),mata,mulut}
const BD={h:{tor:150,r:50,sw:46},w:{tor:138,r:48,sw:40},g:{tor:82,r:45,sw:26}};
function J(p){const b=BD[p.k],hip=P(p.x,GY-p.hy),L=p.lean||0,c=Math.cos(L),s=Math.sin(L),q=(u,v)=>P(hip.x+u*c-v*s,hip.y+u*s+v*c),br=p.br||0;
  const nk=q(0,-b.tor-br),ti=L*.8+(p.tilt||0),head=P(nk.x+Math.sin(ti)*b.r*1.05,nk.y-Math.cos(ti)*b.r*1.02+(p.nod||0)*9);
  const sL=q(-b.sw,-b.tor+20-br),sR=q(b.sw,-b.tor+20-br),l=b.tor*.53,dL=q(-b.sw-14,-b.tor*.02),dR=q(b.sw+14,-b.tor*.02);
  const aL=ik(sL,p.aL?mix(dL,p.aL,p.kL??1):dL,l,1),aR=ik(sR,p.aR?mix(dR,p.aR,p.kR??1):dR,l,-1);if(p.eR){const o=ik(sR,p.aR,l,1);aR[1]=mix(aR[1],o[1],p.eR)}return{A:0,...p,b,hip,q,nk,head,ti,aL,aR}}
function face(j,t){const r=j.b.r/48,A=j.A||0,h=j.head;g.save();g.translate(h.x,h.y);g.rotate(j.ti);g.scale(r,r);const ox=(j.turn||0)*15,oy=4+(j.nod||0)*8,ink='#2b1b20';g.lineCap='round';
  const cz=j.closed||((t*.29+(j.k=='w'?.4:j.k=='g'?.7:0))%1)<.03;
  for(const e of[-1,1]){const x=ox+e*16*(1-Math.abs(j.turn||0)*.14);g.strokeStyle=g.fillStyle=ink;g.lineWidth=3.4;
    if(cz){g.beginPath();g.arc(x,oy+(j.smile?3:-2),6,j.smile?3.45:.3,j.smile?5.97:2.84);g.stroke()}else{g.beginPath();g.ellipse(x+(j.turn||0)*2,oy,4,5.6,0,0,7);g.fill();dot(x+1.6+(j.turn||0)*2,oy-2,1.4,'#fff')}
    g.strokeStyle=mc(j.k=='h'?'#1c1720':ink,'#c9c6c6',A>.5?(A-.5)*2:0);g.lineWidth=4;const b=j.brow||0;g.beginPath();g.moveTo(x-e*7,oy-15-b*5);g.lineTo(x+e*7,oy-15+b*3);g.stroke();
    al(.4,()=>{g.beginPath();g.ellipse(ox+e*25,oy+13,7,4.6,0,0,7);g.fillStyle='#ff7a7a';g.fill()});
    if(A>.55)al((A-.55)*2,()=>{g.strokeStyle='#8a5a48';g.lineWidth=1.8;g.beginPath();g.moveTo(x+e*11,oy+1);g.lineTo(x+e*16,oy-2);g.moveTo(x+e*11,oy+5);g.lineTo(x+e*16,oy+6);g.moveTo(ox+e*13,oy+11);g.quadraticCurveTo(ox+e*18,oy+17,ox+e*14,oy+24);g.stroke()});
    if(j.tear>0&&e<0){const k=j.tear%1;al(1-k*k,()=>{g.beginPath();g.ellipse(x-2,oy+9+k*24,3,4.6,0,0,7);g.fillStyle='#dff5ff';g.fill()})}}
  if(A>.7&&j.k=='h')al((A-.7)*3.3,()=>{g.strokeStyle='#5d5560';g.lineWidth=2.4;for(const e of[-1,1]){circ(ox+e*16,oy,11);g.stroke()}g.beginPath();g.moveTo(ox-5,oy-1);g.lineTo(ox+5,oy-1);g.stroke()});
  g.strokeStyle=ink;g.lineWidth=3.4;g.beginPath();if(j.open){g.arc(ox,oy+16,8,0,Math.PI);g.closePath();g.fillStyle='#8c2f3e';g.fill()}else if(j.smile)g.arc(ox,oy+11,9,.35,2.8);else if((j.brow||0)>.4)g.arc(ox,oy+25,7,3.6,5.8);else{g.moveTo(ox-5,oy+18);g.lineTo(ox+5,oy+18)}g.stroke();
  if(j.k=='h'&&A>.35)al(cl((A-.35)*3),()=>{const c=mc('#3a3036','#e8e4e0',(A-.4)*2);g.strokeStyle=c;g.lineWidth=5.5;g.beginPath();g.moveTo(ox-11,oy+14);g.quadraticCurveTo(ox-5,oy+8,ox,oy+11);g.quadraticCurveTo(ox+5,oy+8,ox+11,oy+14);g.stroke()});
  g.restore()}
const hand=(p,c,r=12)=>dot(p.x,p.y,r,c);
function legs(j,c,sh,sk){const b=j.b,w=j.k=='g'?19:30,st=j.step||0;for(const e of[-1,1]){const u=st?Math.sin(st+(e>0?0:Math.PI)):0,fy=GY-9-(j.dang||0)-Math.max(0,u)*16,x=j.hip.x+e*(j.k=='g'?14:23);const kn=j.k=='h'?1-ss(95,150,j.hy):0;if(kn>.5){line([P(x,j.hip.y),P(x+e*24,GY-22)],36,c);continue}const f=P(x+e*3+(j.dang?Math.sin(j.dk*3+e)*7:0),fy);line([P(x,j.hip.y),P(f.x,f.y-8)],w,c);if(sk)line([P(lp(x,f.x,.45),lp(j.hip.y,f.y-8,.45)),P(f.x,f.y-8)],w-2,sk);g.beginPath();g.ellipse(f.x+e*3,f.y,w*.68,9,0,0,7);g.fillStyle=sh;g.fill()}}
function arm(a,w,c,sk){line(a,w,c);hand(a[2],sk,w*.52)}
function man(j,t,noR){const A=j.A,sk=mc('#bf8258','#b98562',A),sh=j.c||mc('#3d78b8','#5b7fa0',A),sh2=mc(sh,'#12243c',.25),b=j.b;
  legs(j,mc('#3a3f58','#5a4a4a',A),'#3a2a26');
  g.save();g.translate(j.hip.x,j.hip.y);g.rotate(j.lean||0);const T=b.tor+(j.br||0);g.beginPath();g.moveTo(-42,8);g.lineTo(-52,-T+34);g.quadraticCurveTo(-46,-T+4,-14,-T);g.lineTo(14,-T);g.quadraticCurveTo(46,-T+4,52,-T+34);g.lineTo(42,8);g.closePath();g.fillStyle=sh;g.fill();
  line([P(0,-T+22),P(0,2)],3,sh2);for(let i=0;i<4;i++)dot(0,-T+38+i*28,3.2,'#f3ead8');g.beginPath();g.moveTo(-17,-T-3);g.lineTo(0,-T+24);g.lineTo(17,-T-3);g.closePath();g.fillStyle=sk;g.fill();line([P(-18,-T),P(-2,-T+22)],7,mc(sh,'#ffffff',.25));line([P(18,-T),P(2,-T+22)],7,mc(sh,'#ffffff',.25));
  if(j.pin)flower(27,-T+46,17*j.pin,.3);g.restore();
  arm(j.aL,27,sh2,sk);if(!noR)arm(j.aR,27,mc(sh,'#ffffff',.08),sk);
  const h=j.head,r=b.r;line([j.nk,h],26,mc(sk,'#6b3f2a',.2));dot(h.x,h.y,r,sk);g.save();g.translate(h.x,h.y);g.rotate(j.ti);for(const e of[-1,1])dot(e*r*.98-(j.turn||0)*5,6,9,sk);
  const hc=mc('#1c1720','#d9d6d4',A>.3?(A-.3)*1.5:0);g.beginPath();g.arc(0,0,r+2,Math.PI*1.02,Math.PI*1.98);g.quadraticCurveTo(r*.8,-r*.5,r*.2+(j.turn||0)*8,-r*.52);g.quadraticCurveTo(-r*.5,-r*.55,-r*.99,0);g.fillStyle=hc;g.fill();
  if(A>.72){const k=ss(.72,.95,A);al(k,()=>{g.beginPath();g.moveTo(-r*.92,-r*.36);g.quadraticCurveTo(-r*.9,-r*1.22,0,-r*1.24);g.quadraticCurveTo(r*.9,-r*1.22,r*.92,-r*.36);g.quadraticCurveTo(0,-r*.62,-r*.92,-r*.36);g.fillStyle='#f7f4ec';g.fill();g.strokeStyle='#d8d0c0';g.lineWidth=3;g.beginPath();g.moveTo(-r*.9,-r*.5);g.quadraticCurveTo(0,-r*.76,r*.9,-r*.5);g.stroke()})}
  g.restore();face(j,t)}
function hairF(j,sk,r){const e=j.head;line([j.nk,e],22,mc(sk,'#6b3f2a',.2));g.save();g.translate(e.x,e.y);g.rotate(j.ti);dot(0,0,r,sk);g.beginPath();g.arc(0,0,r+3,Math.PI*.93,Math.PI*2.07);g.quadraticCurveTo(r*.95,-r*.55,r*.1,-r*.62);g.quadraticCurveTo(-r*.7,-r*.5,-r*1.05,r*.22);g.fillStyle=j.hair;g.fill();for(const s of[-1,1])dot(s*r*.98,r*.42,5,'#ffd76e');g.restore()}
function lady(j,t){const A=j.A,sk=mc('#dca57c','#d3a07e',A),c=j.c||mc('#8b6fc0','#8d84ad',A),c2=mc(c,'#2a2048',.25),tu=j.tu||mc('#ffd9c7','#efe3e6',A),tu2=mc(tu,'#a8706c',.25),b=j.b,h=j.hip,T=b.tor+(j.br||0),r=b.r;
  for(const e of[-1,1]){g.beginPath();g.ellipse(h.x+e*20,GY-8-Math.max(0,Math.sin((j.step||0)+(e>0?0:3.14))*(j.step?14:0)),17,9,0,0,7);g.fillStyle='#6b4250';g.fill()}
  g.beginPath();g.moveTo(h.x-38,h.y-14);const kw=50+34*(1-ss(95,150,j.hy));g.quadraticCurveTo(h.x-54,h.y+30,h.x-kw,GY-16);g.quadraticCurveTo(h.x,GY-4,h.x+kw,GY-16);g.quadraticCurveTo(h.x+54,h.y+30,h.x+38,h.y-14);g.fillStyle=c2;g.fill();
  g.save();g.translate(h.x,h.y);g.rotate(j.lean||0);g.beginPath();g.moveTo(-54,34);g.quadraticCurveTo(-36,-40,-45,-T+34);g.quadraticCurveTo(-40,-T+6,0,-T+2);g.quadraticCurveTo(40,-T+6,45,-T+34);g.quadraticCurveTo(36,-40,54,34);g.quadraticCurveTo(0,48,-54,34);g.fillStyle=c;g.fill();g.save();g.clip();for(let i=0;i<20;i++)for(let q=0;q<4;q++)dot(-44+(i%5)*22+(Math.floor(i/5)%2)*11+Math.cos(q*1.57)*4,-88+Math.floor(i/5)*32+Math.sin(q*1.57)*4,2.8,mc('#f6d7ff',c,.3));g.restore();g.restore();
  if(j.hair){const q=j.head;g.save();g.translate(q.x,q.y);g.rotate(j.ti);g.beginPath();g.moveTo(-r*1.1,-r*.1);g.quadraticCurveTo(-r*1.5,r*1.4,-r*1.05,r*2.1);g.quadraticCurveTo(0,r*2.4,r*1.05,r*2.1);g.quadraticCurveTo(r*1.5,r*1.4,r*1.1,-r*.1);g.fillStyle=mc(j.hair,'#000000',.2);g.fill();g.restore()}
  arm(j.aL,24,mc(c,'#ffffff',.07),sk);arm(j.aR,24,c2,sk);
  if(j.shawl)al(j.shawl,()=>{g.save();g.translate(h.x,h.y);g.rotate(j.lean||0);g.beginPath();g.moveTo(-54,-T+36);g.quadraticCurveTo(0,-T-14,54,-T+36);g.quadraticCurveTo(62,-40,48,-22);g.quadraticCurveTo(20,-60,0,-52);g.quadraticCurveTo(-20,-60,-48,-22);g.quadraticCurveTo(-62,-40,-54,-T+36);g.fillStyle='#c97b63';g.fill();g.restore()});
  const e=j.head;if(j.hair){hairF(j,sk,r);face(j,t);return}g.save();g.translate(e.x,e.y);g.rotate(j.ti);g.beginPath();g.moveTo(-r*1.02,0);g.quadraticCurveTo(-r*1.2,r*1.2,-r*.78,r*1.72);g.quadraticCurveTo(0,r*2.25,r*.78,r*1.72);g.quadraticCurveTo(r*1.2,r*1.2,r*1.02,0);g.fillStyle=tu;g.fill();dot(0,0,r*1.09,tu);const o=(j.turn||0)*7;g.beginPath();g.ellipse(o,r*.08,r*.77,r*.83,0,0,7);g.fillStyle=sk;g.fill();
  g.strokeStyle=tu2;g.lineWidth=3;g.beginPath();g.moveTo(-r*.5,r*.88);g.quadraticCurveTo(0,r*1.3,r*.62,r*1.5);g.stroke();if(j.fl)flower(-r*.86,-r*.5,19*j.fl,.2);g.restore();face(j,t)}
function girl(j,t){const sk='#d39a6c',c='#f6b93b',b=j.b,r=b.r;legs(j,sk,'#e4576b',0);const h=j.head;
  g.save();g.translate(h.x,h.y);g.rotate(j.ti);for(const e of[-1,1]){g.beginPath();g.ellipse(e*r*1.08,r*.25+Math.sin(t*7+e)*3*(j.step?1:.2),15,25,-e*.35,0,7);g.fillStyle='#241a22';g.fill();dot(e*r*.95,-r*.1,7,'#e4576b')}g.restore();
  g.save();g.translate(j.hip.x,j.hip.y);g.rotate(j.lean||0);const T=b.tor;g.beginPath();g.moveTo(-24,-T+8);g.quadraticCurveTo(0,-T-6,24,-T+8);g.lineTo(43,24);g.quadraticCurveTo(0,36,-43,24);g.closePath();g.fillStyle=c;g.fill();dot(-9,-T+34,3,'#fff');dot(9,-T+34,3,'#fff');rr(-34,2,68,7,3,'#fff3d0');g.restore();
  arm(j.aL,18,mc(c,'#7a4a00',.12),sk);if(!j.late)arm(j.aR,18,mc(c,'#fff',.1).length?mc(c,'#ffffff',.12):c,sk);
  dot(h.x,h.y,r,sk);g.save();g.translate(h.x,h.y);g.rotate(j.ti);g.beginPath();g.arc(0,0,r+2,Math.PI*.98,Math.PI*2.02);g.quadraticCurveTo(r*.7,-r*.42,0,-r*.38);g.quadraticCurveTo(-r*.7,-r*.42,-r*1.02,0);g.fillStyle='#241a22';g.fill();g.restore();face(j,t);if(j.late)arm(j.aR,18,mc(c,'#ffffff',.12),sk)}
