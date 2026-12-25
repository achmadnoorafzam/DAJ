// "Balang Cahaya" - 60 s, tanpa sebarang perkataan. draw(t) deterministik.
const DUR=60,TY=GY-150,JX=545,EM=[]; // EM = benda bercahaya, dilukis selepas gelap
const NAVY='#111738';
function heart(x,y,r,a=1,c='#ffc35a'){al(a,()=>{glow(x,y,r*5,c,.55);g.beginPath();g.moveTo(x,y+r);g.bezierCurveTo(x-r*1.7,y-r*.3,x-r,y-r*1.5,x,y-r*.6);g.bezierCurveTo(x+r,y-r*1.5,x+r*1.7,y-r*.3,x,y+r);g.fillStyle=c;g.fill();dot(x-r*.42,y-r*.42,r*.24,'#fffbe6')})}
// balang: n = bilangan cahaya (boleh pecahan), cr = retak
function jar(x,y,s,n,t,cr=0,tilt=0,lid=0){g.save();g.translate(x,y);g.rotate(tilt);g.scale(s,s);g.beginPath();g.moveTo(-34,-118);g.quadraticCurveTo(-34,-106,-46,-98);g.lineTo(-46,-14);g.quadraticCurveTo(-46,0,-32,0);g.lineTo(32,0);g.quadraticCurveTo(46,0,46,-14);g.lineTo(46,-98);g.quadraticCurveTo(34,-106,34,-118);g.closePath();g.fillStyle='#cfe8f52e';g.fill();g.restore();
  EM.push(()=>{g.save();g.translate(x,y);g.rotate(tilt);g.scale(s,s);if(n>0)glow(0,-52,130+n*34,'#ffb84d',Math.min(.46,.14+n*.045));
    for(let i=0;i<Math.ceil(n);i++){const a=cl(n-i),k=i*2.4;heart(Math.sin(t*.9+k)*24,-22-(i%5)*17+Math.sin(t*1.3+k*2)*6,10,a)}
    g.beginPath();g.moveTo(-34,-118);g.quadraticCurveTo(-34,-106,-46,-98);g.lineTo(-46,-14);g.quadraticCurveTo(-46,0,-32,0);g.lineTo(32,0);g.quadraticCurveTo(46,0,46,-14);g.lineTo(46,-98);g.quadraticCurveTo(34,-106,34,-118);g.strokeStyle='#e3f3ffb8';g.lineWidth=4;g.stroke();rr(-37,-126,74,10,5,'#e3f3ffcc');line([P(-34,-84),P(-34,-34)],5,'#ffffff88');
    if(cr>0)al(cr,()=>{for(const c of[[-46,-70,-20,-62,-6,-88,18,-74,46,-90],[-6,-88,-14,-118],[-20,-62,-28,-30,-8,-14,-14,0],[18,-74,12,-44,30,-26,46,-34],[12,-44,-8,-14]]){const p=[];for(let i=0;i<c.length;i+=2)p.push(P(c[i],c[i+1]));line(p,3.4,'#f6fbff')}});g.restore()})}
const ring=(x,y,s=1,a=1)=>EM.push(()=>al(a,()=>{glow(x,y,38*s,'#ffe08a',.6);g.strokeStyle='#ffd45e';g.lineWidth=4.5*s;circ(x,y,9*s);g.stroke();dot(x,y-10*s,4*s,'#fff')}));
const phoneP=(p,on,t)=>{g.save();g.translate(p.x,p.y-14);g.rotate(-.12);rr(-15,-27,30,54,6,'#1a1c2c');g.restore();if(on>0)EM.push(()=>al(on,()=>{glow(p.x,p.y-30,170,'#ff7ab8',.6);g.save();g.translate(p.x,p.y-14);g.rotate(-.12);rr(-12,-23,24,46,4,'#ffd3e8');g.restore();for(let i=0;i<4;i++){const k=(t*.7+i/4)%1;al(1-k,()=>heart(p.x+Math.sin(k*6+i)*16,p.y-40-k*110,8,1,'#ff5fa2'))}}))};
// ---------- set rumah ----------
// o:{L(terang 0..1), sky, wilt, clock, tiltP, n(cahaya balang), sc(tema dinding)}
function room(o,t){const w=o.w||'#f0cf9e',w2=mc(w,'#a8703f',.22);g.fillStyle=w;g.fillRect(-1200,GY-1700,3500,1700);for(let i=-12;i<26;i++)rr(i*92,GY-1700,40,1700,0,mc(w,'#ffffff',.10));
  rr(-1200,GY-190,3500,190,0,mc(w2,'#7d4b2c',.35));rr(-1200,GY-198,3500,12,4,mc(w2,'#fff',0).length?mc(w2,'#ffffff',.3):w);
  // tingkap
  const sx=775,sy=GY-800;rr(sx-14,sy-14,278,318,12,'#8a5a3a');const q=g.createLinearGradient(0,sy,0,sy+290);q.addColorStop(0,o.sky[0]);q.addColorStop(1,o.sky[1]);g.fillStyle=q;g.fillRect(sx,sy,250,290);
  if(o.sun)EM.push(()=>al(o.sun,()=>{glow(sx+125,sy+200-o.sun*60,230,'#ffd98a',.35);dot(sx+125,sy+200-o.sun*60,34,'#fff3c8')}));else{dot(sx+180,sy+70,24,'#f3f1e4');for(let i=0;i<14;i++)dot(sx+rnd(i)*250,sy+rnd(i+9)*200,2,'#fff')}
  rr(sx+120,sy,10,290,0,'#8a5a3a');rr(sx,sy+140,250,10,0,'#8a5a3a');for(const e of[0,1]){g.beginPath();const X=e?sx+270:sx-20,d=e?-1:1;g.moveTo(X,sy-22);g.lineTo(X+d*92,sy-22);g.quadraticCurveTo(X+d*70,sy+160,X+d*18,sy+322);g.lineTo(X,sy+322);g.fillStyle=o.cur||'#c8604f';g.fill()}rr(sx-40,sy-36,330,14,7,'#6b4229');
  // gambar keluarga
  if(!o.noPic){g.save();g.translate(300,GY-735);g.rotate(o.tiltP||0);rr(-108,-84,216,168,8,'#7b4a2c');rr(-94,-70,188,140,4,'#fdf3dc');line([P(-40,70),P(-40,26)],58,'#3d78b8');dot(-40,-14,25,'#bf8258');g.beginPath();g.arc(-40,-16,26,Math.PI,0);g.fillStyle='#1c1720';g.fill();line([P(36,70),P(36,30)],52,'#8b6fc0');dot(36,-8,28,'#ffd9c7');dot(36,-6,19,'#dca57c');dot(0,40,18,'#d39a6c');g.beginPath();g.arc(0,37,19,Math.PI,0);g.fillStyle='#241a22';g.fill();line([P(0,70),P(0,64)],26,'#f6b93b');g.restore()}
  // jam
  if(o.clock!==undefined){const x=560,y=GY-790;dot(x,y,62,'#7b4a2c');dot(x,y,52,'#fdf6e6');for(let i=0;i<12;i++)dot(x+Math.sin(i*.5236)*42,y-Math.cos(i*.5236)*42,3,'#7b4a2c');const a=o.clock;line([P(x,y),P(x+Math.sin(a)*38,y-Math.cos(a)*38)],5,'#2b1b20');line([P(x,y),P(x+Math.sin(a/12)*25,y-Math.cos(a/12)*25)],7,'#2b1b20')}
  // pokok pasu, layu bila cahaya hilang
  {const x=o.px||96,wl=o.wilt||0,gr=mc('#4f9a58','#8a7a52',wl);rr(x-44,GY-250,88,14,4,'#7b4a2c');line([P(x-30,GY-236),P(x-34,GY)],10,'#7b4a2c');line([P(x+30,GY-236),P(x+34,GY)],10,'#7b4a2c');for(let i=0;i<7;i++){const a=(i-3)*.36,l=150-Math.abs(i-3)*14,ex=x+Math.sin(a)*l*(.7+wl*.35),ey=GY-320-Math.cos(a)*l*(1-wl*1.05)+wl*60;g.strokeStyle=mc(gr,'#ffffff',(i%2)*.12);g.lineWidth=20-wl*8;g.lineCap='round';g.beginPath();g.moveTo(x,GY-310);g.quadraticCurveTo(x+Math.sin(a)*l*.6,GY-330-l*.9*(1-wl*.45),ex,ey);g.stroke()}g.beginPath();g.moveTo(x-40,GY-316);g.lineTo(x+40,GY-316);g.lineTo(x+28,GY-250);g.lineTo(x-28,GY-250);g.fillStyle='#c96f4a';g.fill()}
  g.fillStyle='#a86f43';g.fillRect(-1200,GY-34,3500,1400);for(let i=0;i<8;i++)rr(-1200,GY-34+i*i*13,3500,3,0,'#8c5833');g.beginPath();g.ellipse(540,GY+36,520,52,0,0,7);g.fillStyle='#c8604f55';g.fill();
  // lampu gantung
  line([P(540,GY-1700),P(540,GY-1010)],5,'#5a3a2a');g.beginPath();g.moveTo(460,GY-930);g.quadraticCurveTo(540,GY-1090,620,GY-930);g.fillStyle='#d98d3f';g.fill();const Lh=o.L;EM.push(()=>{dot(540,GY-930,20,mc('#5a5560','#fff1c0',Lh));glow(540,GY-900,520,'#ffb45a',.26*Lh)})}
const stool=x=>{rr(x-52,TY+14,104,18,8,'#7b4a2c');line([P(x-36,TY+30),P(x-42,GY)],11,'#6b3f25');line([P(x+36,TY+30),P(x+42,GY)],11,'#6b3f25')};
const table=()=>{rr(388,TY,310,22,9,'#b97a48');rr(388,TY+18,310,8,3,'#8c5833');line([P(424,TY+26),P(410,GY)],15,'#8c5833');line([P(662,TY+26),P(676,GY)],15,'#8c5833')};
const bowl=(x,st,t)=>{g.beginPath();g.arc(x,TY-22,26,0,Math.PI);g.fillStyle='#f4f0e6';g.fill();g.beginPath();g.ellipse(x,TY-22,26,7,0,0,7);g.fillStyle='#e8a04a';g.fill();for(let i=0;i<4;i++){const k=(t*.6+i/4)%1;al(st*.45*(1-k),()=>dot(x+Math.sin(k*6+i)*8,TY-34-k*70,6+k*7,'#fff'))}};
const dim=(L,c=NAVY,m=.74)=>{g.globalAlpha=1;const f=(1-L)*m;if(f>0)al(f,()=>{g.fillStyle=c;g.fillRect(-2500,-2500,6500,6500)});for(const e of EM)e();EM.length=0};
// ---------- set kafe ----------
function cafe(o,t){g.fillStyle='#4b2a55';g.fillRect(-1200,GY-1700,3500,1700);for(let r=0;r<18;r++)for(let i=-6;i<16;i++)rr(i*120+(r%2)*60,GY-1700+r*84,114,78,4,mc('#54305e','#643a6c',rnd(r*17+i)));
  const x=250,y=GY-880,w=580,h=560;rr(x-20,y-20,w+40,h+40,14,'#2c1836');g.save();g.beginPath();g.rect(x,y,w,h);g.clip();const q=g.createLinearGradient(0,y,0,y+h);q.addColorStop(0,'#141b45');q.addColorStop(1,'#3a4a80');g.fillStyle=q;g.fillRect(x,y,w,h);for(let i=0;i<7;i++){const bh=160+rnd(i)*250;rr(x-10+i*88,y+h-bh,80,bh,0,'#1a2150');for(let a=0;a<2;a++)for(let b=0;b<6;b++)if(rnd(i*7+a*3+b)>.45)rr(x+6+i*88+a*32,y+h-bh+18+b*42,16,22,2,'#ffd889')}
  if(o.out)o.out();for(let i=0;i<60;i++){const Y=y+((rnd(i)*h+t*760)%h);al(.45,()=>line([P(x+rnd(i+5)*w,Y),P(x+rnd(i+5)*w-3,Y+24)],2.2,'#cfe2ff'))}al(.09,()=>{g.beginPath();g.moveTo(x+70,y);g.lineTo(x+210,y);g.lineTo(x+60,y+h);g.lineTo(x-80,y+h);g.fillStyle='#fff';g.fill()});g.restore();rr(x+150,y,12,h,0,'#2c1836');
  g.fillStyle='#2f1a3a';g.fillRect(-1200,GY-34,3500,1400);for(let i=-8;i<20;i++)for(let r=0;r<6;r++)if((i+r)%2)rr(i*130,GY-34+r*60,130,60,0,'#3b2247');
  // tanda neon hati, tiada tulisan
  EM.push(()=>{for(let i=-3;i<22;i++){const X=i*70,Y=GY-960+Math.sin((i%6)/6*Math.PI)*46;dot(X,Y,8,['#ffd76e','#ff8fc0','#8fe3ff'][(i+30)%3]);glow(X,Y,60,['#ffd76e','#ff8fc0','#8fe3ff'][(i+30)%3],.5+.2*Math.sin(t*3+i))}glow(540,GY-500,700,'#ff6fb0',.13)})}
function ctable(){rr(420,TY,240,18,9,'#e6d3ea');line([P(540,TY+18),P(540,GY-6)],16,'#8d6f9a');rr(480,GY-14,120,12,6,'#8d6f9a')}
const cup=(x,c)=>{g.beginPath();g.moveTo(x-20,TY-62);g.lineTo(x+20,TY-62);g.lineTo(x+13,TY);g.lineTo(x-13,TY);g.fillStyle=c;g.fill();line([P(x+4,TY-60),P(x+14,TY-92)],5,'#fff')};
const HER={c:'#d63a5e',hair:'#4a2230'};
// ---------- jalanan ----------
function street(o,t){const q=g.createLinearGradient(0,GY-1400,0,GY-100);q.addColorStop(0,'#10163c');q.addColorStop(1,'#3a477a');g.fillStyle=q;g.fillRect(-1500,GY-1800,4500,1900);for(let i=-6;i<16;i++){const bh=520+rnd(i+20)*420;rr(i*170,GY-60-bh,160,bh,0,'#192049');for(let a=0;a<4;a++)for(let b=0;b<14;b++)if(rnd(i*31+a*7+b*3+60)>.66)rr(i*170+18+a*34,GY-40-bh+b*50,18,24,2,'#c9ab6a')}
  rr(-260,GY-800,560,770,6,'#5a3364');rr(-284,GY-830,608,44,8,'#7a4585');for(let i=0;i<9;i++){g.beginPath();g.moveTo(-284+i*67.5,GY-690);g.lineTo(-216.5+i*67.5,GY-690);g.lineTo(-222+i*69,GY-620);g.quadraticCurveTo(-256+i*69,GY-596,-291+i*69,GY-620);g.fillStyle=i%2?'#f7e6ee':'#e4577f';g.fill()}
  rr(-226,GY-580,330,400,8,'#ffb9a6');g.save();g.beginPath();g.rect(-214,GY-568,306,376);g.clip();g.fillStyle='#ffce9a';g.fillRect(-214,GY-568,306,376);if(o.in)o.in();g.restore();rr(150,GY-560,116,526,6,'#3a1f46');rr(164,GY-546,88,300,4,'#ffcf9f');
  g.fillStyle='#2b335f';g.fillRect(-1500,GY-36,4500,1500);rr(-1500,GY-42,4500,9,0,'#5a659a');for(let i=0;i<14;i++)al(.25,()=>{g.beginPath();g.ellipse(rnd(i+3)*2200-500,GY+50+rnd(i+40)*300,90+rnd(i)*90,12,0,0,7);g.fillStyle='#8fa0d8';g.fill()});
  line([P(900,GY-20),P(900,GY-640),P(820,GY-670)],14,'#141a3c');EM.push(()=>{glow(806,GY-655,420,'#ffd27a',.6);dot(806,GY-662,14,'#fff2c8');glow(-60,GY-380,420,'#ffb07a',.4)})}
const rain=(t,n,a)=>{for(let i=0;i<n;i++){const y=GY-1500+((rnd(i+7)*1750+t*1400)%1750),x=rnd(i)*2000-500;al(a*(.4+.6*rnd(i+2)),()=>line([P(x,y),P(x-6,y+40)],2.6,'#d5e4ff'))}for(let i=0;i<n*.2;i++){const q=Math.floor(t*2.3+rnd(i)),k=(t*2.3+rnd(i))%1;al((1-k)*a,()=>{g.beginPath();g.ellipse(rnd(i*3+q*7)*1500-250,GY+6+rnd(i+q)*260,5+k*24,2+k*5,0,0,7);g.strokeStyle='#d5e4ff';g.lineWidth=2;g.stroke()})}};
// titik cahaya dari dada -> sasaran
const flyH=(a,b,k,r=12,h=60)=>{if(k<=0||k>=1)return;EM.push(()=>heart(lp(a.x,b.x,k),lp(a.y,b.y,k)-Math.sin(k*Math.PI)*h,r,Math.min(1,k*8)))};
const TOP=P(JX,TY-140);
// ---------- babak ----------
const NIGHT=['#0f1640','#33407c'];
function A1(t){ // 0-13: rumah bahagia, kemudian telefon
  const k1=cl((t-.9)/.9),k2=cl((t-2.1)/.9),k3=cl((t-3.3)/.8),n=ss(1.7,1.9,t)*3+ss(2.9,3.1,t)*3+ss(4,4.2,t)*2,L=.38+n/8*.62,joy=win(t,4,7.4,.4),ph=ss(8.3,8.9,t),away=ss(9.2,9.9,t),of=win(t,9.6,12.6,.5);
  room({L,sky:NIGHT,wilt:.55*(1-ss(1.8,4.6,t)),clock:1.2+t*.05},t);stool(318);stool(735);
  const p1=win(t,.35,2.2,.4),p2=win(t,1.5,3.4,.4),p3=win(t,2.8,4.5,.4),ch=j=>P(j.nk.x,j.nk.y+44);
  const w=J({k:'w',x:735,hy:150,turn:-.7+.0,tilt:-joy*.12-of*.06,smile:t<11.2||0,open:joy>.6&&t<6.3,brow:ss(11,11.8,t)*.7,aL:mix(mix(P(660,TY-22),P(700,GY-268),p2*(1-ss(2,2.3,t))),mix(P(610,TY-120),P(545,TY-24),of),Math.max(p2*ss(2,2.4,t),of)),aR:P(772,GY-150)});
  const m=J({k:'h',x:318,hy:150,turn:lp(.7,-.75,away),nod:away*.4,tilt:joy*.1-away*.08,smile:1,open:joy>.6&&t<6.3,closed:win(t,5.2,6.2)>.5,aR:mix(mix(P(392,TY-22),P(345,GY-272),p1*(1-ss(.9,1.2,t))),P(480,TY-120),p1*ss(.9,1.3,t)),eR:1,aL:mix(P(276,GY-152),P(236,GY-236),ph)});
  const q=J({k:'g',x:446,hy:118+joy*Math.abs(Math.sin(t*7))*16+p3*10,turn:.5-away*.2-ss(11,12,t)*.9,nod:-.3*joy,smile:t<11.5,open:joy>.4,brow:ss(11.2,12,t)*.7,aR:mix(P(480,TY-14),P(505,TY-104),p3),aL:mix(P(414,TY-14),P(400,TY-120),joy*.9)});
  girl(q,t);man(m,t);lady(w,t);table();if(t>7)bowl(462,ss(7,7.6,t),t),bowl(642,ss(7,7.6,t),t);jar(JX,TY,1,n,t);flyH(ch(m),TOP,k1);flyH(ch(w),TOP,k2);flyH(ch(q),TOP,k3);
  if(ph>0)phoneP(m.aL[2],ph,t);else if(0)0;dim(L)}
function A2(t){ // 13-19.2: tanggal cincin, curi cahaya
  const st=ss(14.9,15.4,t),go=ss(17.9,19.2,t),r1=win(t,13.5,15,.35),tk=[15.7,16.3,16.9,17.4],taken=tk.reduce((s,a)=>s+ss(a,a+.2,t),0),n=8-taken*1.25,L=.6-taken*.07,x=lp(lp(318,400,st),1300,Math.pow(go,1.4));
  room({L,sky:NIGHT,wilt:taken*.1,clock:4+t*.2},t);stool(318);stool(735);
  const w=J({k:'w',x:735,hy:150,br:Math.sin(t*1.5)*2,lean:-.06,tilt:-.3,nod:.7,closed:1,turn:-.4,aL:P(690,TY-10),aR:P(772,GY-150)}),q=J({k:'g',x:640,hy:118,tilt:.42,nod:.6,closed:1,turn:.3,aL:P(610,TY-12),aR:P(676,TY-12)});
  const rk=st*(1-ss(17.7,18,t)),sn=Math.sin((t-15.6)*10)*.5+.5;
  const m=J({k:'h',x,hy:lp(150,205,st),step:go>0?t*13:0,turn:r1>.3?.1:go>0?.9:.8-.9*win(t,14.95,15.6,.2),nod:r1*.9+st*.2*(1-go),brow:-.3,smile:go>.1||r1>.6&&0,aL:mix(P(x-46,GY-152),P(x-8,GY-222),r1),aR:mix(mix(P(x+62,GY-160-st*30),P(x+16,GY-224),r1),mix(P(500,TY-118+sn*16),P(x+8,GY-300),sn*.0),rk),eR:1});
  lady(w,t);girl(q,t);if(st<.5)man(m,t);table();if(st>=.5&&go<.02){}jar(JX,TY,1,n,t);if(st>=.5)man(m,t);
  tk.forEach(a=>flyH(TOP,P(x+10,GY-300),cl((t-a)/.55),11,50));if(taken>.5)EM.push(()=>glow(x+8,GY-300,150,'#ffb84d',.5));
  if(t>13.6&&t<15.4){const k=ss(14.1,14.8,t);ring(lp(m.aL[2].x+4,lp(402,425,1),k),lp(m.aL[2].y-4,TY-12,k)-Math.sin(k*Math.PI)*40,1)}else if(t>=15.4)ring(425,TY-12,.9);
  dim(L)}
const GV=[20.9,23.2,25.5,27.6]; // detik dia memberi
const given=t=>GV.reduce((s,a)=>s+ss(a+.5,a+.8,t),0);
function C1(t,o={}){ // kafe
  const laugh=win(t,21.6,22.8,.3)+win(t,24,25.1,.3)+win(t,26.3,27.3,.3)+win(t,28.4,31.8,.4),nx=GV.findLast?GV.findLast(a=>t>a-.6)||99:99,g1=win(t,nx-.5,nx+.9,.35),shock=ss(34.6,34.9,t),gv=given(t),up=ss(35.6,36.2,t);
  cafe(o,t);stool(384);stool(696);
  const m=J({k:'h',x:384,hy:lp(150,205,up),turn:.8*(1-shock)+shock*.35,nod:-shock*.5,smile:shock<.5,open:laugh>.5&&shock<.5||shock>.5&&t<36,brow:shock,closed:laugh>.6&&Math.sin(t*1.7)>.55&&shock<.1,tilt:laugh*.08,aR:mix(P(462,TY-18),mix(P(410,GY-268),P(536,GY-262),ss(nx-.1,nx+.4,t)),g1),aL:P(342,GY-152)});
  const w=J({k:'w',...HER,x:696,hy:150,turn:-.8*(1-shock)+shock*-.3,smile:shock<.5,brow:shock*.4,open:laugh>.5&&shock<.5,tilt:-laugh*.12,closed:laugh>.6&&Math.sin(t*1.7+1)>.6&&shock<.1,aL:mix(P(622,TY-16),P(556,GY-250),win(t,nx-.1,nx+1,.35)),aR:P(738,GY-152)});
  man(m,t);lady(w,t);ctable();cup(486,'#ffb86b');cup(600,'#ff8fc0');GV.forEach(a=>flyH(P(410,GY-290),P(w.nk.x,w.nk.y+60),cl((t-a)/.8),14,90));
  EM.push(()=>{for(let i=0;i<gv;i++)heart(w.nk.x+Math.sin(t*1.2+i*1.6)*(74+i*5),w.nk.y+88+Math.cos(t*1.1+i*1.6)*46,11,cl(gv-i));if(gv>0)glow(w.nk.x,w.nk.y+88,300,'#ffb84d',.06*gv)});dim(.78)}
function H1(t){ // rumah menunggu
  const gv=given(t),n=3-gv*.55,L=.44-gv*.095,see=ss(28.3,28.8,t);room({L,sky:NIGHT,wilt:.25+gv*.18,clock:5+(t-19)*1.6,tiltP:gv*.02},t);stool(318);stool(735);
  const w=J({k:'w',x:735,hy:150,turn:t<21.5?.6*Math.sin(t*1.2):-.7,nod:gv*.14+see*.5,tilt:-.05-gv*.03,brow:.35+gv*.16,tear:see>.5?(t-28.6)*.8:0,aL:mix(P(664,TY-16),P(604,TY-26),win(t,28,32,.4)),aR:P(772,GY-150)});
  const q=J({k:'g',x:640,hy:118-gv*3,turn:t<22?-.8:.2,tilt:gv*.09,nod:gv*.14,closed:t>25.8,brow:.6,aL:P(610,TY-12),aR:P(674,TY-12)});
  lady(w,t);girl(q,t);table();bowl(462,1-ss(19.5,23,t),t);jar(JX,TY,1,n,t);if(see<1||t<40)ring(lp(425,w.aL[2].x-2,see),lp(TY-12,w.aL[2].y-14,see),.95+see*.35);dim(L)}
function C2(t){ // isteri di luar tingkap
  const ax=lp(980,540,ss(31.4,32.9,t)),dr=ss(34,34.5,t),sh=t>34.5;
  C1(t,{out:()=>{if(t<31.3)return;g.save();g.translate(0,-205);
    const hold=P(ax-6,GY-232);const w=J({k:'w',x:ax,hy:196,step:t<32.8?t*12:0,turn:t<32.9?-.7:0,brow:1,nod:sh?.3:0,tear:t>33?(t-33)*.8:0,aL:mix(P(ax-26,GY-250),P(ax-34,GY-330),dr),aR:mix(P(ax+24,GY-250),P(ax+34,GY-330),dr)});const q=J({k:'g',x:ax+98,hy:92,step:t<32.8?t*14:0,turn:-.6,brow:1,aL:P(ax+62,GY-150)});girl(q,t);lady(w,t);
    al(.25,()=>{g.fillStyle='#1a2558';g.fillRect(-500,GY-1500,2500,1700)});g.restore();
    if(!sh){jar(ax,GY-428+dr*dr*230,.8,.8,t,0,dr*1.1);const f=EM.pop();EM.push(()=>{g.save();g.beginPath();g.rect(250,GY-880,580,560);g.clip();f();g.restore()});}}});
}
function shards(x,y,t0,t){for(let i=0;i<26;i++){const a=Math.max(0,t-t0),vx=(rnd(i)-.5)*620,vy=-(120+rnd(i+5)*520),te=cl(a,0,.9+rnd(i)*.3),Y=Math.min(y+rnd(i+8)*96,y-20+vy*te+900*te*te),X=x+vx*Math.min(te,.7),r=10+rnd(i+3)*17,q=rnd(i)*6+te*7*(rnd(i+2)-.5);EM.push(()=>al(.85,()=>{g.save();g.translate(X,Y);g.rotate(q);g.beginPath();g.moveTo(-r,r*.4);g.lineTo(r*.2,-r*.8);g.lineTo(r,r*.5);g.closePath();g.fillStyle='#cfe8f566';g.fill();g.strokeStyle='#eef8ff';g.lineWidth=2.4;g.stroke();g.restore()}))}}
function S1(t){ // jalanan: cincin dipulangkan
  const hx=lp(210,452,ss(37.2,38.3,t)),kn=ss(43.6,44.3,t),go=ss(42.1,45.6,t),wx=lp(690,1330,go),g1=win(t,39.6,41.9,.5),rel=ss(41,41.3,t),ct=ss(39,40.2,t),lk=win(t,41.6,42.4,.25);
  street({in:()=>{const k=ss(43,45.7,t),x=lp(-140,170,k);const a=J({k:'h',c:'#4a4e5e',x:x+100,hy:205,step:k>0&&k<1?t*12:0,turn:-.3,smile:1}),b=J({k:'w',...HER,x,hy:196,step:k>0&&k<1?t*12:0,turn:.8,smile:1,aR:P(x+62,GY-240)});g.save();g.translate(0,-60);man(a,t);lady(b,t);g.restore();EM.push(()=>{if(x<130)for(let i=0;i<4;i++){const X=x+Math.sin(t+i*1.6)*62;if(X>-214&&X<92)heart(X,GY-335+Math.cos(t+i*1.6)*40,9)}})}},t);
  const w=J({k:'w',x:wx,hy:196,step:go>0&&go<1?t*12:0,turn:go>.02?.8:-.75,brow:.9-.4*go,closed:t>38.8&&t<39.5,tear:t<42?(t-37)*.7:0,aL:mix(P(wx-52,GY-196),mix(P(wx-10,GY-232),P(560,GY-262),ss(40.1,40.9,t)),g1),aR:mix(P(wx+44,GY-196),P(wx+12,GY-236),g1*(1-ss(40.1,40.6,t)))});
  const gx=wx+118;const q=J({k:'g',x:gx,hy:92-win(t,38.4,40,.4)*22,step:go>0&&go<1?t*14:0,turn:go>.02?.8:-.5,brow:.8,nod:ct*.3,aL:P(gx-16,GY-150),aR:P(gx+18,GY-150)});
  const m=J({k:'h',x:hx,hy:lp(205,88,kn),step:t<38.3?t*15:0,turn:.8,nod:kn*.9,brow:1,open:t<39&&t>37.3,tear:t>41.5?(t-41.5)*.7:0,aR:mix(P(hx+118,GY-250),P(hx+50,GY-40),kn),aL:mix(P(hx-58,GY-190),P(hx-30,GY-40),kn),eR:1});
  shards(630,GY+34,36.2-1.6,t);girl(q,t);lady(w,t);man(m,t);const pal=m.aR[2];if(t>40.1){const k=rel;ring(lp(w.aL[2].x-4,pal.x+2,k),lp(w.aL[2].y-8,pal.y-14,k),1.1)}
  EM.push(()=>{const a=P(630,GY-10),b=P(gx+1,GY-168);heart(lp(a.x,b.x,ct),lp(a.y,b.y,ct)-Math.sin(ct*Math.PI)*120,12);});rain(t,150,.55);dim(.62)}
function H2(t){ // rumah kosong, balang dicantum
  const mend=ss(46.6,48.6,t),p=win(t,48.7,50.4,.4),k=cl((t-49.2)/.8),inn=ss(49.9,50.1,t),leak=ss(50.4,52.4,t),n=inn*(1-leak)*1.1,L=.02+n*.12,cry=ss(50.8,51.6,t);
  room({L,sky:NIGHT,wilt:1,clock:9+t*.05,tiltP:.16},t);stool(318);stool(735);
  const m=J({k:'h',x:318,hy:150,turn:.7*(1-cry),nod:.3+cry*.7,brow:1,closed:cry>.6,tear:cry>.3?(t-51)*.7:0,lean:cry*.04*Math.sin(t*8)*.4,aR:mix(mix(P(488,TY-60),P(345,GY-272),p*(1-ss(49.2,49.6,t))),P(440,TY-16),cry),aL:mix(P(392,TY-20),P(400,TY-16),cry)});
  man(m,t);table();ring(446,TY-12,.8,.8);
  if(mend<1)for(let i=0;i<14;i++){const u=ss(i/14*.75,i/14*.75+.25,mend),a=P(410+rnd(i)*270,TY-8),b=P(JX+(rnd(i+4)-.5)*70,TY-14-rnd(i+6)*92),x=lp(a.x,b.x,u),y=lp(a.y,b.y,u)-Math.sin(u*Math.PI)*50;EM.push(()=>al(1-ss(.9,1,mend),()=>{g.save();g.translate(x,y);g.rotate(rnd(i)*6*(1-u));g.beginPath();g.moveTo(-13,7);g.lineTo(3,-13);g.lineTo(13,8);g.closePath();g.fillStyle='#cfe8f566';g.fill();g.strokeStyle='#eef8ff';g.lineWidth=2.4;g.stroke();g.restore()}))}
  al(ss(.8,1,mend),()=>{});if(mend>.85)jar(JX,TY,1,n,t,ss(.85,1,mend));flyH(P(m.nk.x,m.nk.y+44),TOP,k,11);
  if(leak>0)EM.push(()=>{for(let i=0;i<34;i++){const a=(t-50.4-rnd(i)*1.5)/1.3;if(a<0||a>1)continue;const sd=i%2?1:-1;dot(JX+sd*(44+a*70*rnd(i+2)),TY-40-rnd(i+4)*50+a*a*120,4*(1-a),'#ffd98a');glow(JX+sd*(44+a*70*rnd(i+2)),TY-40-rnd(i+4)*50+a*a*120,22*(1-a),'#ffc35a',.6)}});
  EM.push(()=>al(.10,()=>{g.beginPath();g.moveTo(790,GY-790);g.lineTo(1010,GY-790);g.lineTo(640,GY);g.lineTo(240,GY);g.fillStyle='#9fb4ff';g.fill()}));dim(L,'#0c1130',.8)}
function N1(t){ // permulaan baharu
  const k1=cl((t-53.9)/.8),k2=cl((t-54.8)/.8),n=.9*ss(52,52.1,t)+ss(54.6,54.8,t)*2+ss(55.5,55.7,t)*2+ss(56.4,58.6,t)*3,L=.55+n/8*.45,hug=ss(56.6,57.4,t),p1=win(t,53.5,55,.35),p2=win(t,54.4,55.9,.35);
  room({L,w:'#cfe3d2',cur:'#f2b65a',sky:[mc('#6b86c4','#9fd4ea',ss(52,56,t)),mc('#ffc9a0','#ffeec2',ss(52,56,t))],sun:ss(51.5,57,t),noPic:1,wilt:.35*(1-ss(54,58,t))},t);stool(708);
  const w=J({k:'w',x:708,hy:150,turn:-.7,tilt:-hug*.2,smile:1,closed:hug>.8,aL:mix(mix(P(640,TY-20),P(672,GY-268),p1*(1-ss(53.9,54.2,t))),P(560,GY-190),hug),aR:P(746,GY-150)});
  const q=J({k:'g',x:lp(440,592,ss(55.8,56.6,t)),hy:118+win(t,55.5,56.6,.3)*Math.abs(Math.sin(t*7))*14,turn:.4,tilt:hug*.26,smile:1,open:t>54.8&&t<57,closed:hug>.9,aR:mix(P(480,TY-14),P(505,TY-104),p2),kR:1-ss(55.8,56,t)});
  if(t<55.8){girl(q,t);lady(w,t)}else{lady(w,t);girl(q,t)}table();jar(lp(JX,470,ss(55.6,56.6,t)),TY,1,n,t);flyH(P(w.nk.x,w.nk.y+44),TOP,k1);flyH(P(q.nk.x,q.nk.y+34),TOP,k2);dim(L)}
// ---------- bingkai ----------
function panel(y0,h,cam,fn,t){g.save();g.setTransform(1,0,0,1,0,0);g.beginPath();g.rect(0,y0,W,h);g.clip();const[cx,cy,z]=cam;g.setTransform(z,0,0,z,540-cx*z,y0+h/2-cy*z);fn(t);g.restore();EM.length=0}
const CUTS=[[0,13,A1,[[0,440,GY-250,1.75],[1.9,470,GY-270,1.7],[4,530,GY-330,1.42],[7,530,GY-360,1.3],[8.2,470,GY-330,1.45],[10,430,GY-310,1.62],[13,480,GY-330,1.42]]],[13,19.2,A2,[[13,390,GY-270,1.7],[14,360,GY-230,2.1],[14.9,390,GY-250,1.9],[15.7,470,GY-320,1.6],[17.8,500,GY-330,1.5],[19.2,560,GY-350,1.32]]],[19.2,30.4],[30.4,36.8,C2,[[30.4,540,GY-430,1.2],[32.6,540,GY-450,1.3],[34,545,GY-440,1.5],[34.5,545,GY-420,1.5],[35.2,500,GY-420,1.42],[36.8,480,GY-420,1.4]]],[36.8,45.6,S1,[[36.8,560,GY-300,1.25],[39.4,590,GY-290,1.5],[41.4,585,GY-290,1.6],[42.6,585,GY-300,1.4],[44.2,330,GY-310,1.25],[45.6,300,GY-310,1.25]]],[45.6,53,H2,[[45.6,520,GY-420,1.12],[48.4,460,GY-300,1.5],[50.6,470,GY-280,1.65],[53,470,GY-330,1.4]]],[53,57.4,N1,[[53,560,GY-330,1.45],[55.4,560,GY-300,1.55],[57.4,570,GY-330,1.4]]],[57.4,60]];
function draw(t){g=main;g.globalAlpha=1;g.setTransform(1,0,0,1,0,0);g.fillStyle='#0b0f28';g.fillRect(0,0,W,H);const c=CUTS.find(c=>t<c[1])||CUTS[CUTS.length-1];
  const shake=win(t,34.5,35.1,.1)*9,sx=Math.sin(t*70)*shake,sy=Math.cos(t*61)*shake;
  if(c[2]){const k=key(c[3],t);panel(0,H,[k[0]+sx,k[1]+sy,k[2]],c[2],t)}
  else{const s=c[0]==19.2?ss(19.2,19.9,t)*(1-ss(29.7,30.4,t)*0):ss(57.4,58,t),h=957,o=(1-s)*980; // skrin terbelah
    if(c[0]==19.2){const e=ss(29.6,30.38,t);if(s<1)panel(0,H,[560,GY-350,1.32],A2,19.19);panel(-o,lp(h,H,e),[540,GY-lp(300,430,e),1.24-.04*e],C1,t);panel(963+o+e*980,h,[560,GY-300,1.24+.12*ss(27.8,29,t)],H1,t)}
    else{panel(0,lp(H,h,s),[570,GY-lp(330,300,s),1.4-.1*s],N1,t);panel(963+o,h,[480,GY-300,1.24],q=>H2(52.6+(q-57)*.12),t)}
    g.setTransform(1,0,0,1,0,0);al(c[0]==19.2?s*(1-ss(29.6,29.7,t)):s,()=>{g.fillStyle='#0b0f28';g.fillRect(0,957,W,7)})}
  g.setTransform(1,0,0,1,0,0);const v=g.createRadialGradient(540,960,640,540,960,1220);v.addColorStop(0,'#0000');v.addColorStop(1,'rgba(6,6,24,.42)');g.fillStyle=v;g.fillRect(0,0,W,H);
  const d=t-34.5;if(d>=0&&d<.35)al((1-d/.35)*.75,()=>{g.fillStyle='#fff';g.fillRect(0,0,W,H)});
  let b=0;for(const q of[13,36.8,45.6,53])b=Math.max(b,1-Math.abs(t-q)/.28);b=Math.max(b,ss(59.1,59.95,t));al(b,()=>{g.fillStyle='#0a0d24';g.fillRect(0,0,W,H)})}
window.ready=Promise.resolve();window.frame=(t,q=.94)=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',q).slice(23)};
