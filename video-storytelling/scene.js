// "Tali" - animasi 59.5 s, 1080x1920. draw(t) deterministik: masa -> satu bingkai.
const W=1080,H=1920,WL=770,DUR=59.5,BED=1560;
const g=document.getElementById('c').getContext('2d');
// ---------- teks (tukar di sini untuk versi lain) ----------
const TXT={
  wife:'ISTERI',husband:'SUAMI',
  cap1:['Dia menyelam demi','masa depan mereka.'],
  cap2:['Dia tak nampak ribut','yang isterinya tahan.'],
  s1:['Dah bertahun dia menyelam.','Tak ada apa-apa di bawah tu.'],
  s2:['Lepaskan tali tu.','Ikut saya, hidup senang.'],
  s3:['Tidak. Saya percaya dia.'],
  t1:'BERAT SAMA DIPIKUL,',t2:'RINGAN SAMA DIJINJING.',
  sub:['Suami menyelam demi impian.','Isteri menahan ribut','supaya dia dapat pulang.']};
const CLOUDS=[
  {l:'HUTANG',x:205,y:250,s:1,t:4.5,d:-1},{l:'SAKIT',x:545,y:235,s:1,t:6.5,d:1},
  {l:'GAGAL',x:880,y:255,s:1,t:8.5,d:1},{l:'SUNYI',x:300,y:392,s:1.02,t:10.5,d:-1},
  {l:'RAGU',x:735,y:398,s:1.4,t:24,d:1}];
// ---------- utiliti ----------
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lp=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,t)=>{const k=cl((t-a)/(b-a));return k*k*(3-2*k)};
const back=(a,b,t)=>{const k=cl((t-a)/(b-a))-1;return 1+2.2*k*k*k+1.2*k*k};
const win=(t,a,b,f=.3)=>ss(a,a+f,t)*(1-ss(b-f,b,t));
const P=(x,y)=>({x,y}),mix=(a,b,k)=>P(lp(a.x,b.x,k),lp(a.y,b.y,k));
const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const mc=(a,b,k)=>{const x=hex(a),y=hex(b);return '#'+x.map((v,i)=>Math.round(lp(v,y[i],k)).toString(16).padStart(2,'0')).join('')};
function key(ks,t){ // [t, ...nilai]
  if(t<=ks[0][0])return ks[0].slice(1);
  for(let i=1;i<ks.length;i++)if(t<=ks[i][0]){const k=ss(ks[i-1][0],ks[i][0],t);return ks[i].slice(1).map((v,j)=>lp(ks[i-1][j+1],v,k))}
  return ks[ks.length-1].slice(1)}
const circ=(x,y,r)=>{g.beginPath();g.arc(x,y,r,0,7);};
const glow=(x,y,r,c,a)=>{if(a<=0)return;g.save();g.globalAlpha*=a;g.globalCompositeOperation='lighter';const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(.35,c+'66');q.addColorStop(1,c+'00');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r);g.restore()};
const line=(pts,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();pts.forEach((p,i)=>i?g.lineTo(p.x,p.y):g.moveTo(p.x,p.y));g.stroke()};
const poly=(pts,c)=>{g.fillStyle=c;g.beginPath();pts.forEach((p,i)=>i?g.lineTo(p.x,p.y):g.moveTo(p.x,p.y));g.closePath();g.fill()};
const text=(s,x,y,size,c,al='center',wt=800)=>{g.font=`${wt} ${size}px J`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y)};
function ik(a,b,l1,l2,dir){const dx=b.x-a.x,dy=b.y-a.y,d=Math.min(Math.hypot(dx,dy)||1,l1+l2-.5),q=Math.atan2(dy,dx),c=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));
  const e=P(a.x+l1*Math.cos(q+dir*c),a.y+l1*Math.sin(q+dir*c)),f=P(a.x+d*Math.cos(q),a.y+d*Math.sin(q));return[a,e,f]}
// ---------- keadaan dunia ----------
const storm=t=>Math.min(1,.2*(ss(4.5,6,t)+ss(6.5,8,t)+ss(8.5,10,t)+ss(10.5,12,t))+.35*ss(24,25.5,t))*(1-ss(42,45,t));
const dawn=t=>ss(41.8,46.5,t);
const amp=t=>.7+2.1*storm(t);
const wy=(x,t)=>WL+amp(t)*(Math.sin(x*.0075+t*1.5)*9+Math.sin(x*.017-t*2.1)*4.5);
const FL=CLOUDS.map(c=>c.t+1).concat([25.6,28.2]);
const flash=t=>FL.reduce((m,f)=>{const d=t-f;return Math.max(m,d<0||d>.5?0:(d<.07?1:d<.13?.25:Math.max(0,.8-(d-.13)*2.2)))},0);
const BX=560;
function boatM(t){const y=(wy(BX-150,t)+wy(BX,t)+wy(BX+150,t))/3,r=Math.atan2(wy(BX+170,t)-wy(BX-170,t),340)*.8;return{y:y+4,r}}
const b2w=(p,t)=>{const m=boatM(t),c=Math.cos(m.r),s=Math.sin(m.r);return P(BX+p.x*c-p.y*s,m.y+p.x*s+p.y*c)};
// ---------- watak ----------
function limb(a,b,l1,l2,d,w,c1,c2){const q=ik(a,b,l1,l2,d);line(q,w,c2||c1);if(c2)line([q[0],mix(q[0],q[1],.85)],w+3,c1);return q[2]}
function face(h,r,dir,o){ // mata ringkas
  g.save();g.translate(h.x,h.y);g.rotate(o.tilt||0);g.scale(dir,1);
  g.fillStyle='#2a1a16';
  if(o.closed){g.strokeStyle='#2a1a16';g.lineWidth=3;g.lineCap='round';for(const x of[4,17]){g.beginPath();g.arc(x,1,4.5,.2,2.9);g.stroke()}}
  else for(const x of[5,18]){g.beginPath();g.ellipse(x,0,2.7,3.8,0,0,7);g.fill()}
  g.strokeStyle='#2a1a16';g.lineWidth=2.6;g.lineCap='round';
  const b=-(o.brow||0);if(!(o.closed&&o.smile)){g.beginPath();g.moveTo(0,-9+b*-3);g.lineTo(8,-9+b*3);g.moveTo(15,-9+b*3);g.lineTo(22,-9+b*-3);g.stroke()}
  g.beginPath();if(o.smile)g.arc(12,8,6,.3,2.8);else{g.moveTo(8,12);g.lineTo(16,12)}g.stroke();
  g.restore()}
function husband(p){const sk='#b8754a',sk2='#a36440';const d=p.dir;
  limb(p.sh,p.hB,38,38,-d*(p.eb||1),14,sk2);
  limb(p.hip,p.fB,46,46,d*(p.kb||-1),18,'#1d3557',sk2);
  line([p.hip,p.sh],40,'#f1ede4');line([p.hip,mix(p.hip,p.sh,.22)],42,'#e4572e');
  limb(p.hip,p.fF,46,46,d*(p.kb||-1),19,'#e4572e',sk);
  const h=p.head;line([p.sh,h],14,sk2);
  circ(h.x,h.y,29);g.fillStyle=sk;g.fill();
  g.save();g.translate(h.x,h.y);g.rotate(p.tilt||0);g.scale(d,1);g.beginPath();g.arc(-2,-4,30,Math.PI*.78,Math.PI*1.86);g.quadraticCurveTo(6,-16,-12,-8);g.quadraticCurveTo(-16,4,-22,14);g.closePath();g.fillStyle='#17131c';g.fill();
  if(p.gog){g.fillStyle='#ffc14d';g.fillRect(-28,-7,40,6);g.beginPath();g.roundRect(2,-12,27,19,8);g.fillStyle='#ffc14d';g.fill();g.beginPath();g.roundRect(6,-8,20,11,5);g.fillStyle='#bff1ff';g.fill()}
  g.restore();
  if(!p.gog)face(h,29,d,{closed:p.closed,smile:p.smile,brow:p.brow||0,tilt:p.tilt||0});
  return limb(p.sh,p.hF,38,38,-d*(p.eb||1),15,sk)}
function wife(p,t){const sk='#dca27a',c1='#d6455d',c2='#b23349',sc='#ffd08a',sc2='#eeb260',d=p.dir,wd=p.wind;
  limb(p.sh,p.hB,38,38,p.ebB||1,15,c2);{const q=ik(p.sh,p.hB,38,38,p.ebB||1)[2];circ(q.x,q.y,8);g.fillStyle=sk;g.fill()}
  // kaki & kain
  for(const f of[p.fB,p.fF]){g.beginPath();g.ellipse(f.x+6*d,f.y-4,15,6,0,0,7);g.fillStyle='#5b2333';g.fill()}
  const fl=Math.sin(t*7)*6*wd,h=p.hip;
  g.beginPath();g.moveTo(h.x-22,h.y-6);g.quadraticCurveTo(h.x-34,(h.y+p.fB.y)/2,p.fB.x-20-wd*16+fl,p.fB.y-10);g.lineTo(p.fF.x+20,p.fF.y-10);g.quadraticCurveTo(h.x+34,(h.y+p.fF.y)/2,h.x+22,h.y-6);g.closePath();g.fillStyle='#8f2740';g.fill();
  // baju kurung
  const ax=p.sh.x-h.x,ay=p.sh.y-h.y,L=Math.hypot(ax,ay),nx=-ay/L,ny=ax/L;
  g.beginPath();g.moveTo(p.sh.x-nx*19,p.sh.y-ny*19);g.lineTo(p.sh.x+nx*19,p.sh.y+ny*19);g.quadraticCurveTo(h.x+nx*22,h.y+ny*22,h.x+nx*32-ax*.42,h.y+ny*32-ay*.42);g.lineTo(h.x-nx*32-ax*.42-wd*10+fl,h.y-ny*32-ay*.42);g.quadraticCurveTo(h.x-nx*22,h.y-ny*22,p.sh.x-nx*19,p.sh.y-ny*19);g.fillStyle=c1;g.fill();
  g.fillStyle='#ff8a94';for(let i=0;i<5;i++){const k=i/5*1.25-.32;circ(h.x+ax*k+nx*(i%2?9:-9),h.y+ay*k+ny*(i%2?9:-9),3);g.fill()}
  // tudung
  const e=p.head;
  g.beginPath();g.moveTo(e.x-d*20,e.y-10);g.bezierCurveTo(e.x-d*(40+wd*20),e.y+10,e.x-d*(44+wd*50),e.y+34+fl,e.x-d*(40+wd*74),e.y+58-wd*34+fl*2);g.lineTo(e.x-d*2,e.y+40);g.closePath();g.fillStyle=sc2;g.fill();
  g.beginPath();g.moveTo(e.x-d*30,e.y);g.quadraticCurveTo(e.x-d*34,e.y+46,p.sh.x-d*24,p.sh.y+22);g.quadraticCurveTo(p.sh.x+d*4,p.sh.y+42,p.sh.x+d*24,p.sh.y+14);g.quadraticCurveTo(e.x+d*28,e.y+28,e.x+d*25,e.y+10);g.closePath();g.fillStyle=sc;g.fill();
  circ(e.x,e.y,31);g.fillStyle=sc;g.fill();
  g.beginPath();g.ellipse(e.x+d*9,e.y+2,20,23,0,0,7);g.fillStyle=sk;g.fill();
  face(P(e.x,e.y),29,d,{closed:p.closed,brow:p.brow,smile:p.smile});
  if(p.cheek){g.globalAlpha=.5;circ(e.x+d*21,e.y+9,5);g.fillStyle='#ff7d7d';g.fill();g.globalAlpha=1}
  limb(p.sh,p.hF,38,38,p.ebF||1,16,c1);const q=ik(p.sh,p.hF,38,38,p.ebF||1)[2];circ(q.x,q.y,9);g.fillStyle=sk;g.fill()}
// postur isteri (koordinat bot)
const FX=40,POST=P(212,-88);
function wifePose(t){
  const s=storm(t),slip=ss(25.5,25.85,t)*(1-ss(26.4,27,t)),kn=ss(26.2,26.9,t)*(1-ss(34.6,35.4,t));
  const pull=ss(35,35.3,t)*(1-ss(39,39.5,t)),free=ss(39.4,40.1,t),hug=ss(43.6,44.5,t);
  const ph=t*5.2,sh=Math.sin(t*23)*s*1.6;
  let lean=lp(-.1-.2*s,0,free)+slip*.75-kn*.12-pull*(.16+.12*Math.sin(ph));
  let hx=FX+slip*40+lp(0,30,hug)+sh*.6,hy=-98+kn*36+Math.sin(t*2)*1.5*(1-s);
  const hip=P(hx,hy),shd=P(hx+Math.sin(lean)*78,hy-Math.cos(lean)*78);
  const head=P(shd.x+Math.sin(lean*.6)*40+8,shd.y-40+(free?ss(41,42,t)*0:0)+hug*4);
  let hF=P(116+slip*62-pull*20*Math.sin(ph)+sh,-132+slip*20+kn*18),hB=P(92+slip*62+pull*20*Math.sin(ph)+sh,-128+slip*18+kn*20);
  const rF=hF,rB=hB;
  hF=mix(hF,P(hip.x+18,-88),free);hB=mix(hB,P(hip.x-14,-86),free);
  const rec=win(t,42.4,43.6,.4);hF=mix(hF,P(hx+30,-165),rec);hB=mix(hB,P(hx+18,-160),rec); // tangan ke dada
  hF=mix(hF,P(hx+66,-150),hug);hB=mix(hB,P(hx+64,-128),hug);
  return{hip,sh:shd,head,hF,hB,rF,rB,fB:P(FX-26-kn*22+hug*24,-2),fF:P(FX+30+slip*10+hug*18,-2),dir:1,wind:cl(.12+s*.95),
    ebF:1,ebB:1,brow:cl(s*1.1+slip)*(1-ss(33.8,34.4,t)),closed:(slip>.2||hug>.5||kn>.5&&t<28||win(t,21.9,22.9)>.5),smile:t>33.9,cheek:t>39.5}}
// suami
const C1=770,C2=510,GC=165;
const hPath=[[1.25,885,800],[2.3,870,1080],[4,830,1440],[6.3,830,1440],[8,572,1440],[10.4,572,1440],[26,330,1440],[27.6,292,1440],[34.9,292,1440],[37.2,520,1100],[39.4,850,790]];
function husPose(t){const n=husPose0(t);if(t<39.4||t>39.9)return n;const o=husPose0(39.39),k=ss(39.4,39.9,t),dx=n.hip.x-o.hip.x,dy=n.hip.y-o.hip.y;
  for(const j of['sh','head','hF','hB','fF','fB'])n[j]=mix(P(o[j].x+dx,o[j].y+dy),n[j],k);return n}
function husPose0(t){
  if(t<1.25){ // lompat
    const a=b2w(P(150,-84),t),k=cl((t-.45)/.8),x=lp(a.x,885,k),y=lp(a.y,800,k)-Math.sin(k*Math.PI)*170,r=k*2.7-.0,cr=win(t,.05,.6,.25)*24*(k<=0?1:0);
    const c=Math.cos(r),s=Math.sin(r),q=(u,v)=>P(x+u*c-v*s,y+cr+u*s+v*c);
    const f=ss(0,.2,k);const foot=(o)=>mix(P(a.x+o,a.y+82),q(o*.4,88),f);
    return{hip:q(0,0),sh:q(6+cr*.6,-70),head:q(10+cr*.9,-112),hF:q(lp(24,14,f),lp(-10,-176,f)),hB:q(lp(-20,4,f),lp(-8,-176,f)),fF:foot(16),fB:foot(-14),dir:1,gog:1,tilt:r}}
  if(t>=39.4){ // naik bot, serah mutiara, peluk
    const e=P(850,790),k=ss(39.4,40.7,t),hug=ss(43.4,44.4,t),b=b2w(P(148-hug*26,-86),t);
    const x=lp(e.x,b.x,k),y=lp(e.y,b.y,k)-Math.sin(k*Math.PI)*115;
    const o=(u,v)=>P(x+u,y+v);
    const up=ss(41.9,42.5,t)*(1-hug),off=ss(41,41.7,t)*(1-up)*(1-hug),st=ss(.6,1,k);
    let hF=mix(o(-20,8),o(-48,-55),off);hF=mix(hF,o(-24,-172),up);hF=mix(hF,o(-62,-46),hug);
    let hB=mix(o(18,6),o(-40,-45),off*.4);hB=mix(hB,o(-60,-72),hug);
    return{hip:o(0,0),sh:o(-4-hug*8,-72),head:o(-6-hug*12,-113+hug*4),hF,hB,fF:o(lp(-34,-14,st),lp(56,85,st)),fB:o(lp(26,18,st),lp(70,85,st)),dir:-1,gog:t<40.9,smile:t>41.6,closed:hug>.5,kb:-1,brow:win(t,40.9,41.7)}}
  const[x0,y0]=key(hPath,t),dt=.05,[x1,y1]=key(hPath,t+dt),v=P((x1-x0)/dt,(y1-y0)/dt);
  const swim=Math.max(1-ss(3.3,4.2,t),ss(34.6,35.3,t)),bob=Math.sin(t*2.2)*4;
  const goUp=t>30;let x=x0,y=y0+bob*(1-swim*.5);
  // menyelam/berenang
  let r=goUp?Math.atan2(570,650)*0+.75:lp(2.75,3.3,ss(1.25,3,t));if(goUp)r=lp(.55,.8,ss(35,37,t));
  const c=Math.cos(r),s=Math.sin(r),q=(u,w)=>P(x+u*c-w*s,y+u*s+w*c),kf=Math.sin(t*9)*22;
  const ar=Math.sin(t*4.5);
  const S={hip:P(x,y),sh:q(0,-72),head:q(0,-112),hF:goUp?q(16,-172):q(30+ar*26,-110+ar*40),hB:goUp?q(-22,-20):q(-26-ar*26,-110+ar*40),fF:q(kf,86),fB:q(-kf,86)};
  // berdiri di dasar
  const w1=win(t,4.1,6.3,.4),w2=win(t,8,10.4,.4),pr=win(t,27.7,31.8,.4),got=ss(32,32.7,t),tug=t>33.8&&t<35.2?Math.max(0,Math.sin((t-33.8)*Math.PI*3/1.05)):0;
  const wk=cl(Math.abs(v.x)/16)*(1-swim),ph=x*.075,work=Math.max(w1,w2),bend=.12+work*.6+wk*.18+pr*.35-got*.15;
  const eff=pr*Math.sin(t*6)*.5;
  const sh=P(x-Math.sin(bend+eff*.18)*72,y-Math.cos(bend+eff*.18)*72),hd=P(sh.x-Math.sin(bend*.7)*40-4,sh.y-Math.cos(bend*.7)*40);
  const tgt=w1>w2?P(C1+18,BED-28):P(C2+18,BED-28);
  const F={hip:P(x,y+work*14),sh,head:hd,
    hF:P(sh.x-22+Math.sin(ph)*18*wk,sh.y+58),hB:P(sh.x-8-Math.sin(ph)*18*wk,sh.y+60),
    fF:P(x-16+Math.sin(ph)*30*wk-pr*14,BED-24-Math.max(0,Math.cos(ph))*14*wk),fB:P(x+20-Math.sin(ph)*30*wk+pr*18,BED-24-Math.max(0,-Math.cos(ph))*14*wk)};
  F.hF=mix(F.hF,tgt,work);F.hB=mix(F.hB,P(tgt.x+8,tgt.y-12),work);
  const bar=P(GC+72+eff*8,1462+eff*26);F.hF=mix(F.hF,bar,pr);F.hB=mix(F.hB,P(bar.x+18,bar.y-14),pr);
  const reach=win(t,31.8,32.7,.4);F.hF=mix(F.hF,P(GC+50,1500),reach);F.hF=mix(F.hF,P(sh.x-42,sh.y-50),got);
  F.hB=mix(F.hB,P(x+38,y-62+tug*26),ss(33.2,33.7,t));
  const R={};for(const k in F)R[k]=mix(F[k],S[k],swim);
  R.dir=goUp&&swim>.4?1:(t<3.3?1:-1);R.gog=1;R.kb=swim>.5?R.dir*1:-1;R.tilt=swim>.5?(goUp?r*.6:r*1):-bend*.4;return R}
// ---------- objek ----------
function pearl(p,r,a){glow(p.x,p.y,r*7,'#fff1c9',a*.75);const q=g.createRadialGradient(p.x-r*.35,p.y-r*.4,1,p.x,p.y,r);q.addColorStop(0,'#fff');q.addColorStop(.6,'#fff3df');q.addColorStop(1,'#d9c3d8');circ(p.x,p.y,r);g.fillStyle=q;g.fill()}
function clam(x,y,s,op,big,t){g.save();g.translate(x,y);g.scale(s,s);
  const sh=(up,c1,c2)=>{g.beginPath();g.moveTo(-60,0);const n=5;for(let i=0;i<n;i++){const a=-60+i*24,m=a+12,h=up*(34+22*Math.sin((i+.5)/n*Math.PI));g.quadraticCurveTo(m,h*1.32,a+24,i==n-1?0:up*(30+20*Math.sin((i+1)/n*Math.PI)))}g.closePath();const q=g.createLinearGradient(0,0,0,up*60);q.addColorStop(0,c1);q.addColorStop(1,c2);g.fillStyle=q;g.fill();g.strokeStyle='#00000033';g.lineWidth=3;for(let i=1;i<5;i++){g.beginPath();g.moveTo(0,0);g.lineTo(-60+i*24,up*(28+18*Math.sin(i/n*Math.PI)));g.stroke()}};
  if(op>.02){g.beginPath();g.ellipse(0,-4,54,8+op*16,0,0,7);g.fillStyle=big?'#ffe9c2':'#1b1430';g.fill()}
  g.save();g.translate(-52,0);g.rotate(-op*.62);g.translate(52,0);sh(-1,big?'#c89bd0':'#8f86ad',big?'#7d5ba6':'#5f5a86');g.restore();
  g.translate(0,-2);g.scale(1,.55);sh(1,big?'#a77bbd':'#77709a',big?'#5c4388':'#454168');g.restore()}
function cloud(c,t){const k=back(c.t,c.t+1.3,t),out=ss(42,44.4,t);if(t<c.t||out>=1)return;
  const x=lp(c.d>0?W+320:-320,c.x,k)+Math.sin(t*.7+c.x)*7+c.d*out*420,y=c.y+Math.sin(t*.9+c.y)*4-out*60,fl=flash(t);
  g.save();g.globalAlpha=1-out;g.translate(x,y);g.scale(c.s,c.s);
  const B=[[-95,14,48],[-48,-18,60],[14,-34,66],[70,-8,56],[108,18,42],[0,22,58],[-55,26,48],[55,28,50]];
  const big=c.s>1.2,a=big?'#4a4260':'#566080',b=big?'#1d1830':'#262c47';
  g.fillStyle=mc(b,'#0b0f20',.35);for(const q of B){circ(q[0]+4,q[1]+10,q[2]);g.fill()}
  const G=g.createLinearGradient(0,-95,0,75);G.addColorStop(0,mc(a,'#dfe6ff',fl*.6));G.addColorStop(1,mc(b,'#8d98c8',fl*.4));g.fillStyle=G;for(const q of B){circ(q[0],q[1],q[2]);g.fill()}
  g.shadowColor='#000a';g.shadowBlur=12;text(c.l,4,10,44,big?'#ffd2d2':'#f2f5ff');g.restore()}
function bolt(t){FL.forEach((f,i)=>{const d=t-f;if(d<0||d>.22)return;let x=i<5?CLOUDS[i].x+(rnd(i)-.5)*120:[180,930][i-5],y=i<5?CLOUDS[i].y+70:300;const pts=[P(x,y)];while(y<WL-30){y+=38+rnd(y)*22;x+=(rnd(x+y)-.5)*76;pts.push(P(x,y))}g.save();g.globalAlpha=1-d/.22;g.shadowColor='#bcd0ff';g.shadowBlur=30;line(pts,6,'#fff');g.restore()})}
function bubble(lines,x,y,tx,a,b,t){const k=back(a,a+.35,t)*(1-ss(b-.18,b,t));if(t<a||t>b||k<=0)return;g.save();g.translate(tx,y+60);g.scale(k,k);g.translate(-tx,-y-60);
  g.font='700 29px J';const w=Math.max(...lines.map(l=>g.measureText(l).width))+52,h=lines.length*40+30;
  g.shadowColor='#0007';g.shadowBlur=18;g.shadowOffsetY=6;g.fillStyle='#fffdf7';g.beginPath();g.roundRect(x-w/2,y-h/2,w,h,20);g.fill();g.shadowColor='transparent';
  poly([P(tx-13,y+h/2-2),P(tx+13,y+h/2-2),P(tx,y+h/2+20)],'#fffdf7');lines.forEach((l,i)=>text(l,x,y+(i-(lines.length-1)/2)*40+1,29,'#1b2040','center',700));g.restore()}
function tag(s,x,y,c,a){if(a<=0)return;g.save();g.globalAlpha=a;g.font='800 27px J';const w=g.measureText(s).width+34;g.fillStyle='#0a1230cc';g.beginPath();g.roundRect(x-w/2,y-22,w,44,22);g.fill();text(s,x,y+1,27,c);g.restore()}
function yacht(t){if(t<11.8||t>25.6)return;const x=lp(-420,62,ss(11.8,14,t))-ss(22.7,25.4,t)*560,y=wy(x,t)+2,r=Math.sin(t*1.4)*.015;
  g.save();g.translate(x,y);g.rotate(r);
  g.beginPath();g.moveTo(-290,-78);g.lineTo(278,-92);g.quadraticCurveTo(230,-10,170,34);g.lineTo(-280,34);g.closePath();const q=g.createLinearGradient(0,-90,0,34);q.addColorStop(0,'#eef1f7');q.addColorStop(1,'#8d95ab');g.fillStyle=q;g.fill();
  line([P(-290,-52),P(258,-64)],7,'#c9a24a');
  g.beginPath();g.moveTo(-290,-79);g.lineTo(60,-86);g.lineTo(10,-168);g.lineTo(-290,-176);g.closePath();g.fillStyle='#d5dae6';g.fill();
  g.beginPath();g.moveTo(-290,-108);g.lineTo(26,-112);g.lineTo(2,-150);g.lineTo(-290,-156);g.closePath();g.fillStyle='#1c2338';g.fill();
  line([P(80,-118),P(262,-122)],5,'#f4f6fb');for(const u of[90,170,255])line([P(u,-88),P(u,-120)],4,'#f4f6fb');
  // lelaki sut kelabu
  const of=win(t,17.2,20.4,.4),ge=win(t,14.2,17,.35),hp=P(142,-174),sh=P(146+of*8,-248),hd=P(149+of*11,-290);
  limb(sh,P(168+of*40,-178-of*42),38,38,-1,15,'#4b5266');
  limb(hp,P(130,-92),43,43,-1,19,'#3a4054');limb(hp,P(160,-92),43,43,-1,19,'#3a4054');
  line([hp,sh],42,'#5a6278');line([P(sh.x+6,sh.y),P(hp.x+8,hp.y+-22)],9,'#f0f0f0');line([P(sh.x+7,sh.y+4),P(hp.x+9,hp.y-28)],4,'#8a1c2c');
  circ(hd.x,hd.y,28);g.fillStyle='#c9a68c';g.fill();g.beginPath();g.arc(hd.x-2,hd.y-4,29,Math.PI*.85,Math.PI*1.9);g.closePath();g.fillStyle='#2b2d38';g.fill();
  g.fillStyle='#10131f';g.beginPath();g.roundRect(hd.x+1,hd.y-7,13,10,4);g.roundRect(hd.x+16,hd.y-7,12,10,4);g.fill();g.strokeStyle='#5b3b30';g.lineWidth=2.6;g.beginPath();g.moveTo(hd.x+9,hd.y+13);g.quadraticCurveTo(hd.x+17,hd.y+15,hd.x+21,hd.y+9);g.stroke();
  const bg=limb(sh,P(120+of*92+ge*62,-172-of*50-ge*24+of*0),38,38,-1,16,'#5a6278');
  circ(bg.x,bg.y,8);g.fillStyle='#c9a68c';g.fill();
  if(ge<.5||of>.3){g.save();g.globalAlpha=Math.max(1-ge*2,of);g.translate(bg.x,bg.y+30);g.beginPath();g.moveTo(-8,-26);g.lineTo(8,-26);g.quadraticCurveTo(32,8,20,22);g.lineTo(-20,22);g.quadraticCurveTo(-32,8,-8,-26);g.fillStyle='#c9a24a';g.fill();text('RM',0,6,18,'#3b2c08');g.restore()}
  g.restore()}
function boat(t,hp){const m=boatM(t),p=wifePose(t),s=storm(t);g.save();g.translate(BX,m.y);g.rotate(m.r);
  // tiang & pelita
  line([P(-150,-20),P(-150,-190)],9,'#5a3a26');line([P(-150,-188),P(-112,-188)],7,'#5a3a26');const sw=Math.sin(t*2.6)*(.08+s*.35);g.save();g.translate(-114,-186);g.rotate(sw);
  const fk=.85+.15*Math.sin(t*17)*Math.sin(t*11);glow(0,32,190,'#ffb347',.8*fk);line([P(0,0),P(0,14)],3,'#caa');g.fillStyle='#3b2a22';g.fillRect(-12,12,24,7);g.fillRect(-13,46,26,7);g.fillStyle='#ffd98a';g.beginPath();g.roundRect(-11,19,22,27,5);g.fill();g.restore();
  line([P(POST.x-6,-30),P(POST.x,POST.y)],12,'#6b452c');circ(POST.x,POST.y,11);g.fillStyle='#c9a24a';g.fill();
  if(t>=39.4)g.restore(),husband(hp),g.save(),g.translate(BX,m.y),g.rotate(m.r);
  // tali dalam bot
  if(t<39.6){const tens=s*2*Math.sin(t*40);line([p.rF,P((p.rF.x+POST.x)/2,(p.rF.y+POST.y)/2+tens),P(POST.x,POST.y-9)],6,'#e8cf9c');line([p.rB,p.rF],6,'#e8cf9c');g.strokeStyle='#cdb27c';g.lineWidth=5;g.beginPath();g.moveTo(p.rB.x,p.rB.y);g.quadraticCurveTo(p.rB.x-10,-40,10,-22);g.stroke()}
  wife(p,t);
  if(t>=43.4){g.restore();const sk='#b8754a';limb(hp.sh,hp.hF,38,38,1,15,sk);g.save();g.translate(BX,m.y);g.rotate(m.r)}
  // badan bot
  g.beginPath();g.moveTo(-246,-66);g.quadraticCurveTo(-190,-24,-90,-20);g.lineTo(110,-22);g.quadraticCurveTo(200,-30,258,-84);g.quadraticCurveTo(230,20,150,46);g.lineTo(-150,46);g.quadraticCurveTo(-222,20,-246,-66);const q=g.createLinearGradient(0,-60,0,46);q.addColorStop(0,'#1f8a8c');q.addColorStop(1,'#0f4a5a');g.fillStyle=q;g.fill();
  g.save();g.clip();g.lineWidth=13;g.strokeStyle='#f4e3c1';g.beginPath();g.moveTo(-250,-58);g.quadraticCurveTo(-190,-14,-90,-10);g.lineTo(110,-12);g.quadraticCurveTo(200,-20,262,-76);g.stroke();
  g.lineWidth=9;g.strokeStyle='#e4572e';g.beginPath();g.moveTo(-246,-40);g.quadraticCurveTo(-190,4,-90,8);g.lineTo(110,6);g.quadraticCurveTo(200,-2,262,-58);g.stroke();
  for(let i=0;i<9;i++){g.save();g.translate(-108+i*28,24);g.rotate(.785);g.fillStyle=i%2?'#ffc14d':'#f4e3c1';g.fillRect(-5,-5,10,10);g.restore()}g.restore();
  g.restore()}
function house(t){const k=back(45.6,47.2,t),a=ss(45.6,46.2,t);if(a<=0)return;const L=ss(47,47.9,t);
  g.save();g.globalAlpha=a;g.translate(0,(1-k)*120);
  poly([P(-20,800),P(-20,716),P(120,704),P(300,728),P(360,800)],'#2e5d4b');
  // nyiur
  const palm=(x,y,h,q)=>{g.strokeStyle='#5a3a2b';g.lineWidth=11;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+q*8,y-h*.5,x+q*30,y-h);g.stroke();for(let i=0;i<7;i++){const an=-Math.PI*(.02+i/6*.96)+Math.sin(t*1.3+i)*.05,ex=x+q*30+Math.cos(an)*76,ey=y-h+Math.sin(an)*42+26;g.strokeStyle=i%2?'#2f7a57':'#3f9468';g.lineWidth=12;g.beginPath();g.moveTo(x+q*30,y-h);g.quadraticCurveTo((x+q*30+ex)/2,y-h+Math.sin(an)*60,ex,ey);g.stroke()}};
  palm(262,728,190,1);
  for(const x of[44,96,148,200])line([P(x,640),P(x,722)],9,'#5b3a29');
  g.fillStyle='#f3dcb4';g.fillRect(30,540,186,104);g.fillStyle='#d9b985';for(let i=0;i<5;i++)g.fillRect(30,558+i*19,186,3);
  poly([P(4,546),P(60,462),P(186,462),P(242,546)],'#b5472f');poly([P(60,462),P(186,462),P(180,448),P(66,448)],'#8f3524');
  for(const x of[52,156]){g.fillStyle=mc('#39405e','#ffd76e',L);g.fillRect(x,572,40,42);line([P(x+20,572),P(x+20,614)],3,'#7a4a30');glow(x+20,592,90,'#ffc860',L*.5)}
  g.fillStyle='#7a4a30';g.fillRect(106,574,36,68);g.fillStyle='#7a4a30';g.fillRect(20,640,212,10);
  for(let i=0;i<4;i++)g.fillRect(108-i*3,656+i*17,34+i*6,6);
  palm(-4,730,230,1);
  g.restore()}
const CAM=[[0,560,700,1.3],[1,600,730,1.24],[4.2,540,960,1],[12.4,540,960,1],[14,390,700,1.42],[20,390,700,1.42],[20.8,480,700,1.42],[22.6,480,700,1.42],[24,540,960,1],[24.9,540,960,1],[25.8,640,660,1.5],[27.6,640,660,1.5],[28.4,300,1400,1.62],[33.4,300,1400,1.7],[34.6,540,960,1],[39.6,560,900,1.06],[41,640,660,1.6],[45,640,650,1.68],[46.8,540,960,1],[59.5,540,940,1.03]];
// ---------- bingkai ----------
function draw(t){
  const s=storm(t),d=dawn(t),fl=flash(t),hp=husPose(t);
  let[cx,cy,z]=key(CAM,t);cx=cl(cx,540/z,W-540/z);cy=cl(cy,960/z,H-960/z);
  const shk=fl*7+win(t,25.5,26.5,.2)*4;cx+=Math.sin(t*61)*shk;cy+=Math.cos(t*53)*shk;const zz=z*(1+shk*.003);
  g.setTransform(zz,0,0,zz,540-cx*zz,960-cy*zz);g.globalAlpha=1;
  // langit
  const sky=(n,st,dw)=>mc(mc(n,st,cl(s)),dw,d);
  let q=g.createLinearGradient(0,0,0,WL);q.addColorStop(0,mc(sky('#101a45','#0c0f22','#2b4a86'),'#a9b8ee',fl*.45));q.addColorStop(.6,mc(sky('#27387a','#1a2140','#e58f7b'),'#a9b8ee',fl*.4));q.addColorStop(1,mc(sky('#4d5fa5','#2b3558','#ffd592'),'#a9b8ee',fl*.35));g.fillStyle=q;g.fillRect(-60,-60,W+120,WL+140);
  for(let i=0;i<70;i++){g.globalAlpha=(1-s)*(1-d)*(.35+.5*Math.sin(t*2+i)**2);circ(rnd(i)*W,rnd(i+99)*560,1+rnd(i+7)*1.8);g.fillStyle='#fff';g.fill()}g.globalAlpha=1;
  const mo=(1-cl(s*1.6))*(1-d);glow(850,250,260,'#cfdcff',mo*.6);g.globalAlpha=1-cl(d*2.2);circ(850,250,46);g.fillStyle='#f3f1e4';g.fill();g.globalAlpha=1;
  const sy=lp(WL+90,WL-110,ss(43,49,t));glow(800,sy,620,'#ffb868',d*.8);glow(800,sy,240,'#fff0c4',d*.8);if(d>0){g.globalAlpha=d;circ(800,sy,62);g.fillStyle='#fff3cf';g.fill();g.globalAlpha=1}
  for(let i=0;i<4;i++){g.globalAlpha=d*.45;g.fillStyle='#ffe0c4';const x=(rnd(i+3)*W+t*6)%W;for(const o of[-60,-15,40,85]){g.beginPath();g.ellipse(x+o,300+i*78,64,13,0,0,7);g.fill()}}g.globalAlpha=1;
  const hill=(b,h,f,c)=>{const p=[P(-60,WL+80)];for(let x=-60;x<=W+60;x+=20)p.push(P(x,b-h*(.55+.45*Math.sin(x*f+b))));p.push(P(W+60,WL+80));poly(p,c)};
  hill(WL-8,110,.006,mc(sky('#33437f','#222a49','#c98587'),'#8d9bd0',fl*.3));hill(WL+6,66,.0098,mc(sky('#26346a','#1a213c','#8d6680'),'#8d9bd0',fl*.3));
  house(t);
  // mutiara -> cahaya
  const bur=win(t,42.2,44.2,.7);
  CLOUDS.forEach(c=>cloud(c,t));bolt(t);
  // air
  const surf=(o,yo)=>{g.beginPath();g.moveTo(-60,H+60);for(let x=-60;x<=W+60;x+=12)g.lineTo(x,wy(x,t+o)+yo);g.lineTo(W+60,H+60);g.closePath()};
  surf(2.3,-16);g.fillStyle=mc(sky('#31559b','#27375f','#e29a86'),'#8d9bd0',fl*.3);g.fill();
  yacht(t);
  surf(0,0);const ud=d*.85;q=g.createLinearGradient(0,WL,0,H);q.addColorStop(0,mc(mc('#1f6f9c','#1f4c70',cl(s)),'#3bb5b5',ud));q.addColorStop(.35,mc('#12406f','#1f7f98',ud));q.addColorStop(.8,mc('#0a2148','#12506f',ud));q.addColorStop(1,mc('#071530','#0c3850',ud));g.fillStyle=q;g.fill();
  g.save();surf(0,0);g.clip();
  // sinar bawah air
  g.globalCompositeOperation='lighter';for(let i=0;i<7;i++){const x=80+i*165+Math.sin(t*.35+i*2)*40,w=40+rnd(i)*50;const G=g.createLinearGradient(0,WL,0,1500);const a=(.10*(1-s*.6)+.12*d)*(.6+.4*Math.sin(t*.8+i*1.7));G.addColorStop(0,`rgba(170,230,255,${a})`);G.addColorStop(1,'rgba(170,230,255,0)');g.fillStyle=G;g.beginPath();g.moveTo(x,WL-40);g.lineTo(x+w,WL-40);g.lineTo(x+w*2.4-130,1500);g.lineTo(x-w-130,1500);g.fill()}g.globalCompositeOperation='source-over';
  const uh=(b,h,f,c)=>{const p=[P(-60,H+60)];for(let x=-60;x<=W+60;x+=20)p.push(P(x,b-h*(Math.sin(x*f+b)+.4*Math.sin(x*f*2.7))));p.push(P(W+60,H+60));poly(p,c)};
  uh(1390,54,.007,mc('#0e2f5c','#1a6680',ud));uh(1480,34,.011,mc('#0b2750','#165a75',ud));
  // ikan
  for(let i=0;i<11;i++){const x=((rnd(i)*220+t*34)%1500)-200,y=1215+rnd(i+20)*110+Math.sin(t*2+i)*7;g.save();g.translate(x,y);g.globalAlpha=.7;g.fillStyle=i%3?'#6fb3d6':'#ffc37a';g.beginPath();g.ellipse(0,0,13,6,0,0,7);g.fill();poly([P(-10,0),P(-22,-7+Math.sin(t*14+i)*3),P(-22,7)],i%3?'#6fb3d6':'#ffc37a');g.restore()}
  // rumpai
  const weed=(x,h,c,n)=>{for(let j=0;j<n;j++){g.strokeStyle=c;g.lineWidth=9;g.lineCap='round';g.beginPath();const bx=x+j*17;g.moveTo(bx,BED+30);const w=Math.sin(t*1.3+bx*.03)*18;g.bezierCurveTo(bx-14,BED-h*.3,bx+16+w*.5,BED-h*.6,bx+w,BED-h*(.7+.3*rnd(bx)));g.stroke()}};
  weed(955,190,'#1d6a6b',5);weed(395,90,'#1a5c66',3);weed(20,150,'#1d6a6b',3);
  // dasar
  const p=[P(-60,H+60)];for(let x=-60;x<=W+60;x+=20)p.push(P(x,BED-6+Math.sin(x*.012)*8+Math.sin(x*.031)*4));p.push(P(W+60,H+60));q=g.createLinearGradient(0,BED,0,H);q.addColorStop(0,mc('#3f5b86','#7fa59b',ud));q.addColorStop(1,mc('#142445','#2a5a68',ud));poly(p,q);
  for(let i=0;i<60;i++){g.globalAlpha=.25;g.beginPath();g.ellipse(rnd(i+40)*W,BED+18+rnd(i+80)*320,4+rnd(i)*16,2.5+rnd(i)*3,0,0,7);g.fillStyle=i%2?'#0d1c3a':'#8fb0cf';g.fill()}g.globalAlpha=1;
  // karang
  const cor=(x,c,k)=>{for(let i=0;i<6;i++){const a=-Math.PI/2+(i-2.5)*.3;line([P(x,BED+14),P(x+Math.cos(a)*36*k,BED+10+Math.sin(a)*44*k),P(x+Math.cos(a*.98)*52*k,BED+10+Math.sin(a)*(76+rnd(i+x)*20)*k)],11*k,c)}};cor(900,'#b04a6a',1);cor(650,'#c2734f',.62);
  // batu & kima
  for(const[x,r]of[[52,64],[118,38],[272,26]]){g.beginPath();g.ellipse(x,BED+14,r*1.25,r,0,Math.PI,0);g.fillStyle=mc('#22355f','#2f6472',ud);g.fill()}
  const o3=ss(31.3,31.9,t),taken=ss(32.2,32.5,t);
  clam(C1-35,BED-4,.62,ss(5,5.3,t)*.9,0);clam(C2-35,BED-4,.62,ss(9,9.3,t)*.9,0);
  const pul=.55+.2*Math.sin(t*2.4);glow(GC,BED-40,210+o3*160,'#ffe2a0',(pul+o3*.5)*(1-taken*.75));clam(GC,BED-2,1.18,.09+o3*.95,1);
  if(o3>.1&&taken<.5)pearl(P(GC+10,BED-22),19*o3,1);
  // besi umpil
  if(t>27.7&&t<32.3){const a=win(t,27.7,32.3,.3);g.globalAlpha=a;const h=hp.hF;const e=P(GC+38,BED-10),dx=h.x-e.x,dy=h.y-e.y,l=Math.hypot(dx,dy);line([e,P(h.x+dx/l*46,h.y+dy/l*46)],9,'#c2c9d8');g.globalAlpha=1}
  // gelembung
  for(let i=0;i<26;i++){const per=2.6,b=i*.31,n=Math.floor((t-b)/per),t0=n*per+b,a=t-t0;if(t0<1.3||t0>39)continue;const o=husPose(t0).head,y=o.y-20-a*150;if(y<WL+20)continue;circ(o.x+Math.sin(a*4+i)*10+(rnd(i)-.5)*24,y,3+rnd(i+n)*6);g.strokeStyle='#d8f4ff';g.lineWidth=2;g.globalAlpha=.65*(1-a/per);g.stroke();g.globalAlpha=1}
  for(let i=0;i<40;i++){g.globalAlpha=.28;circ((rnd(i)*W+Math.sin(t*.3+i)*30),WL+60+((rnd(i+5)*760-t*7+4000)%760),1.8);g.fillStyle='#bfe6ff';g.fill()}g.globalAlpha=1;
  g.restore();
  // tali di air
  const post=b2w(P(POST.x+9,POST.y+2),t);
  if(t<39.4){const w=P(hp.hip.x,hp.hip.y-10),sl=win(t,25.5,26.7,.35),sag=(1-ss(1.3,4,t))*120*ss(0,.6,t)+sl*70+14,m=P((post.x+w.x)/2+sag*.7,(post.y+w.y)/2+sag*.55);g.strokeStyle='#e8cf9c';g.lineWidth=5;g.beginPath();g.moveTo(post.x,post.y);g.quadraticCurveTo(m.x,m.y,w.x,w.y);g.stroke()}
  const hand=()=>ik(hp.sh,hp.hF,38,38,1)[2];
  if(t>=1.25&&t<39.4){husband(hp);if(taken>.4)pearl(hand(),19,1)}
  boat(t,hp);
  if(t<1.25)husband(hp);
  // buih & permukaan hadapan
  g.save();surf(0,0);g.clip();q=g.createLinearGradient(0,WL-20,0,WL+110);const wc=mc(mc('#1f6f9c','#1f4c70',cl(s)),'#3bb5b5',ud);q.addColorStop(0,wc+'cc');q.addColorStop(1,wc+'00');g.fillStyle=q;g.fillRect(-60,WL-80,W+120,200);g.restore();
  g.beginPath();for(let x=-60;x<=W+60;x+=12)g.lineTo(x,wy(x,t));g.strokeStyle=mc('#bfe4ff','#fff3d6',d);g.globalAlpha=.75;g.lineWidth=4;g.stroke();g.globalAlpha=1;
  if(d>0){g.save();surf(0,0);g.clip();for(let i=0;i<14;i++){g.globalAlpha=d*.5*(.5+.5*Math.sin(t*3+i*2));g.fillStyle='#ffe6a8';g.fillRect(800-(90-i*4)*(.6+rnd(i)),WL+16+i*9,(180-i*8)*(.6+rnd(i+4)*.5),3)}g.restore()}
  if(t>=39.4&&t<44.3){const h=hand();const a=1-ss(43.5,44.2,t);g.globalAlpha=a;pearl(h,17,1);g.globalAlpha=1;glow(h.x,h.y,520,'#ffe9b0',bur*.42);
    g.save();g.translate(h.x,h.y);g.rotate(t*.25);g.globalCompositeOperation='lighter';for(let i=0;i<12;i++){g.rotate(Math.PI/6);const G=g.createLinearGradient(0,0,620,0);G.addColorStop(0,`rgba(255,238,190,${.34*bur})`);G.addColorStop(1,'rgba(255,238,190,0)');g.fillStyle=G;g.beginPath();g.moveTo(0,0);g.lineTo(620,-44);g.lineTo(620,44);g.fill()}g.restore()}
  // percikan
  const spl=(t0,x,n,pw)=>{const a=t-t0;if(a<0||a>1)return;for(let i=0;i<n;i++){const vx=(rnd(i+t0)-.5)*420*pw,vy=-(260+rnd(i+31)*420)*pw,y=WL+vy*a+780*a*a;if(y>WL+10)continue;circ(x+vx*a,y,3+rnd(i+3)*6*(1-a*.5));g.fillStyle='#d9f1ff';g.globalAlpha=.9*(1-a);g.fill()}g.globalAlpha=1};
  spl(1.22,885,46,1);spl(39.4,850,40,.9);if(s>.35)for(let k=0;k<40;k++){const T=7+k*.9+rnd(k)*.4;if(T<42)spl(T,BX+(k%2?250:-240),14,.45+s*.3)}
  // hujan
  if(s>.05){const n=Math.floor(330*s);g.strokeStyle='#cfe0ff';g.lineCap='round';for(let i=0;i<n;i++){const sp=1250+rnd(i)*500,y=(rnd(i+300)*820+t*sp)%820+20,x=(rnd(i+600)*1300-((y)*.22)+80);if(y+34>wy(x,t))continue;g.globalAlpha=.2+rnd(i+9)*.32;g.lineWidth=2+rnd(i)*1.2;g.beginPath();g.moveTo(x,y);g.lineTo(x-8,y+34);g.stroke()}g.globalAlpha=1}
  // hati
  if(t>44.6&&t<48.8){const k=back(44.6,45.2,t)*(1-ss(48.2,48.7,t)),b=b2w(P(95,-300-Math.sin(t*2)*6),t);g.save();g.translate(b.x,b.y);g.scale(k*(1+.06*Math.sin(t*5)),k*(1+.06*Math.sin(t*5)));g.beginPath();g.moveTo(0,20);g.bezierCurveTo(-34,-6,-20,-32,0,-14);g.bezierCurveTo(20,-32,34,-6,0,20);g.fillStyle='#ff6b81';g.fill();g.restore()}
  // label & dialog
  const wp=wifePose(t),wh=b2w(wp.head,t);
  tag(TXT.wife,wh.x-10,wh.y-62,'#ffd08a',win(t,.1,7,.3));tag(TXT.husband,hp.head.x+(t<1.6?0:4),(t<1.3?hp.head.y-58:Math.min(hp.head.y,hp.hip.y)-74),'#9be7ff',t<.6?win(t,.1,.6,.15):win(t,2.4,7,.4));
  const mx=62+149;bubble(TXT.s1,268,338,mx,14.2,17,t);bubble(TXT.s2,250,338,mx+8,17.2,20.4,t);bubble(TXT.s3,wh.x+20,wh.y-92,wh.x,20.7,22.9,t);
  // ---------- lapisan skrin ----------
  g.setTransform(1,0,0,1,0,0);
  q=g.createRadialGradient(540,960,620,540,960,1180);q.addColorStop(0,'#0000');q.addColorStop(1,`rgba(3,6,20,${.5-.25*d})`);g.fillStyle=q;g.fillRect(0,0,W,H);
  if(fl>0){g.globalAlpha=fl*.16;g.fillStyle='#dfe8ff';g.fillRect(0,0,W,H);g.globalAlpha=1}
  const cap=(L,a,b)=>{const k=win(t,a,b,.45);if(k<=0)return;g.save();g.globalAlpha=k;g.shadowColor='#04102a';g.shadowBlur=22;L.forEach((l,i)=>text(l,78,1010+i*62+(1-ss(a,a+.45,t))*22,48,'#fff','left',800));g.restore()};
  cap(TXT.cap1,1.9,5.3);cap(TXT.cap2,7.2,12);
  const e=ss(48,49,t);if(e>0){q=g.createLinearGradient(0,0,0,600);q.addColorStop(0,`rgba(20,26,66,${.8*e})`);q.addColorStop(.6,`rgba(34,28,70,${.62*e})`);q.addColorStop(.84,`rgba(60,32,72,${.42*e})`);q.addColorStop(1,'rgba(60,32,72,0)');g.fillStyle=q;g.fillRect(0,0,W,600);g.shadowColor='#1a1236';g.shadowBlur=14;
    const L=(s,y,a,z,c,w)=>{const k=ss(a,a+.7,t);g.globalAlpha=k;text(s,540,y+(1-k)*26,z,c,'center',w)};
    L(TXT.t1,228,48.6,70,'#fff',800);L(TXT.t2,312,49.3,70,'#ffd98a',800);TXT.sub.forEach((l,i)=>L(l,392+i*48,51+i*.7,38,'#fff',700));g.shadowColor='transparent';g.globalAlpha=1}
  const f=Math.max(1-ss(0,.25,t)*1-.0,ss(58.9,59.5,t));if(t>58&&f>0){g.globalAlpha=f;g.fillStyle='#0a1026';g.fillRect(0,0,W,H);g.globalAlpha=1}
}
window.ready=Promise.all([document.fonts.load('700 30px J'),document.fonts.load('800 30px J')]);
window.frame=(t,q=.94)=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',q).slice(23)};
