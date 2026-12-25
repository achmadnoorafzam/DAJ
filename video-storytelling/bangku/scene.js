// "Bangku" - 60 s, tanpa sebarang perkataan. draw(t) deterministik.
const DUR=60;
// ---------- garis masa ----------
const TX=850,HX=430,WX=612,TX2=84; // pokok, suami, isteri, anak pokok baharu
const age=t=>.5*ss(8,14,t)+.5*ss(21,24.6,t);
const grow=t=>t<7?.13*back(.7,1.5,t):.13+.55*ss(7.4,14,t)+.32*ss(20.5,24.5,t);
const bloom=t=>ss(13,15,t)*(1-ss(20.6,22,t))+ss(23.4,25,t)*(1-ss(31,34.6,t))+ss(49.6,52,t);
const leaf=t=>ss(6,9,t)*(1-ss(13,15,t)*.75)*(1-ss(30,34,t));
const cyc=t=>t>7.4&&t<14?(t-7.4)/2.2:t>20.6&&t<24.5?(t-20.6)/1.95:0; // hari berlalu pantas
const SKY=[[0,'#8fc7dc','#fde8c4','#8fb7a5','#7fae72'],[7.4,'#7fbfe0','#fdf0d2','#8fbcae','#7db370'],[14,'#f0a583','#ffe0a0','#b58f86','#a3a366'],[20.6,'#ee9f86','#ffdf9f','#b28d88','#a0a066'],[24.5,'#d9797a','#ffc78a','#a27583','#93905f'],[30,'#8a5a86','#f8a47c','#7b5b7d','#6f7358'],[33,'#131a42','#3c4478','#2b315c','#2d4350'],[35.4,'#1a2146','#4a4f7c','#343a62','#334652'],[38,'#7d8592','#b9bcc0','#8a9096','#788079'],[48.5,'#8a929d','#c6c6c4','#92989b','#7f887c'],[52,'#86c5e0','#ffe9c6','#93bfae','#86b873'],[60,'#f2b08f','#ffe6ae','#b6a08f','#a5b070']];
function sky(t){let p=key(SKY,t);const c=cyc(t);if(c>0){const n=Math.pow(.5-.5*Math.cos(c*2*Math.PI),2.2),e=win(t,7.4,14,.5)+win(t,20.6,24.5,.5),d=.5-.5*Math.cos(c*4*Math.PI);p=[mc(p[0],'#151d49',n*e),mc(mc(p[1],'#ffb27d',d*.6*e),'#3f4880',n*e),mc(p[2],'#2c3360',n*.85*e),mc(p[3],'#2c4653',n*.75*e)];p.n=n*e}else p.n=win(t,31.5,37,1.8);return p}
// ---------- pokok ----------
const BR=[],TIP=[];(function br(x,y,a,l,w,d,s){const x2=x+Math.cos(a)*l,y2=y+Math.sin(a)*l;BR.push([x,y,x2,y2,w,d,(rnd(s)-.5)*l*.3]);if(d>=6){TIP.push([x2,y2,s]);return}if(d>=4)TIP.push([x2,y2,s+.5]);
  const n=d<1?3:2;for(let i=0;i<n;i++){const sp=n==3?(i-1)*.62-.08:(i?.46:-.46);br(x2,y2,lp(a+sp+(rnd(s*3+i)-.5)*.35,-Math.PI/2,.1)-(d==1?.1:0),l*(d==0?.62:.79)*(.88+rnd(s*5+i)*.24),w*.66,d+1,s*2+i+1)}})(0,0,-Math.PI/2-.06,330,62,0,1);
function tree(x,G,bl,lf,t,n){const S=G,w=(X,Y)=>P(x+X*S+Math.sin(t*1.1+Y*.004)*(-Y)*.008*S,GY-14+Y*S);
  const bk=mc('#6b4a3c','#2a2338',n*.65);for(const b of BR){if(b[5]>cl(G*14,0,9))continue;const a=w(b[0],b[1]),c=w(b[2],b[3]);g.strokeStyle=b[5]<2?bk:mc(bk,'#8a6552',.2);g.lineWidth=Math.max(1.5,b[4]*S);g.lineCap='round';g.beginPath();g.moveTo(a.x,a.y);g.quadraticCurveTo((a.x+c.x)/2+b[6]*S,(a.y+c.y)/2,c.x,c.y);g.stroke()}
  if(G>.3){g.fillStyle=bk;g.beginPath();g.moveTo(x-62*S,GY+4);g.quadraticCurveTo(x-28*S,GY-20*S,x-27*S,GY-110*S);g.lineTo(x+22*S,GY-110*S);g.quadraticCurveTo(x+28*S,GY-20*S,x+66*S,GY+4);g.fill()}
  const lay=(k,cs,am,rs,sd)=>{if(am<=0)return;for(let L=0;L<3;L++)TIP.forEach((q,i)=>{for(let j=0;j<k;j++){const s=i*7+j*31+sd,h=rnd(s+3),on=cl(am*1.6-h*.6);if(on<=0)continue;const p=w(q[0]+(rnd(s)-.5)*110,q[1]+(rnd(s+1)-.5)*84-L*13+14);dot(p.x-L*4,p.y,(rs+rnd(s+2)*rs*.7)*S*(1-L*.24)*back(0,1,on),mc(cs[L],'#1d2350',n*.6))}})};
  const e=Math.max(S,.24)/S;if(S<.3){for(let i=0;i<4;i++){const p=w((i%2?1:-1)*20,-200-i*70),r=ss(.03,.13,S);g.save();g.translate(p.x,p.y);g.rotate((i%2?-.5:.5)+Math.PI*(i%2?0:1));g.beginPath();g.ellipse(17*r,0,19*r,9*r,0,0,7);g.fillStyle=mc(i>1?'#8fd06a':'#6fb757','#1d2350',n*.5);g.fill();g.restore()}}
  lay(1,['#4d8a55','#69a862','#8cc474'],lf*ss(.16,.3,S),34,5);lay(3,['#c9568c','#ee84ae','#ffb9d0'],bl,20,99)}
// ---------- latar ----------
function bench(back,n){const c=mc('#a8744a','#2b2a4a',n*.6),d=mc(c,'#2a1510',.3);if(back){for(const x of[300,742])rr(x-9,GY-292,18,170,5,d);for(let i=0;i<3;i++)rr(276,GY-286+i*40,490,28,8,i%2?mc(c,'#ffffff',.06):c);return}
  rr(262,GY-140,518,22,8,mc(c,'#ffffff',.1));rr(262,GY-120,518,10,4,d);for(const x of[300,742]){rr(x-10,GY-118,20,120,4,d)}}
function water(x,y,a,p){g.save();g.translate(x,y);g.rotate(a);rr(-24,-26,50,48,8,'#4fa3a5');line([P(24,8),P(58,-20)],9,'#4fa3a5');dot(60,-22,9,'#3c8587');g.strokeStyle='#3c8587';g.lineWidth=7;g.beginPath();g.arc(-6,-26,22,Math.PI,0);g.stroke();g.restore()}
function drops(x,y,t,a){for(let i=0;i<12;i++){const k=(t*2.1+rnd(i))%1;al(a*(1-k*.4),()=>dot(x+(rnd(i+4)-.5)*20+k*18,y+k*k*(GY-y),3.6,'#bfe8ff'))}}
function umbre(x,y){line([P(x,y),P(x,y+210)],7,'#5b3f33');for(let i=0;i<4;i++){g.beginPath();g.moveTo(x,y-110);g.quadraticCurveTo(x-210+i*105,y-100,x-210+i*105,y);g.quadraticCurveTo(x-157+i*105,y-26,x-105+i*105,y);g.quadraticCurveTo(x-105+i*105,y-100,x,y-110);g.fillStyle=['#e8a13a','#f8c25c','#f2b144','#dc9430'][i];g.fill()}}
const CAM=[[0,850,1120,1.75],[2.9,850,1120,1.65],[5.6,560,1090,1.42],[7.6,600,990,1.12],[14,600,930,1.02],[15.4,560,1010,1.3],[20.4,545,1060,1.5],[21.4,590,950,1.05],[24.4,590,940,1.02],[26,545,1050,1.42],[30.8,530,1080,1.62],[33.4,560,1010,1.2],[36.2,560,1010,1.16],[38.2,500,1080,1.55],[41.8,470,1090,1.68],[43.4,390,1040,1.22],[46.6,430,1050,1.26],[49.4,510,1080,1.6],[51.9,570,960,1.05],[52.6,190,1100,1.4],[55.6,190,1100,1.46],[58.2,500,985,.93],[60,500,975,.91]];
// ---------- lakon ----------
function cast(t){const A=age(t),o={sit:[],fr:[],over:[],pr:[]},S=150,br=Math.sin(t*1.7)*1.6,hold=P(521,GY-168);
  if(t<52.4){
    const up=ss(2.9,3.7,t),wk=ss(3.7,5.2,t),sd=ss(5.2,5.9,t),st=win(t,3.5,5.4,.3)*1,hy=lp(lp(88,205,up),S,sd);
    const c=cyc(t),lk=Math.sin(c*Math.PI*2.3);
    const f1=win(t,15.4,18.9,.5),f2=win(t,25,28.3,.5),put1=ss(17,18,t),put2=ss(26.6,27.9,t);
    const gone=ss(31.4,34.6,t),alone=t>34.6,emp=win(t,35.4,38.6,.6),hd=ss(38.4,39.5,t)*(1-ss(42,42.5,t)),cry=win(t,39.6,43.8,.8),gs=ss(45.6,46.3,t),meet=ss(49,49.7,t),lookU=win(t,49.9,52.4,.5);
    const wHead=P(WX-44,GY-S-138-74);
    let aR=hold,kR=sd;const tr=Math.sin(t*31)*1.6*(A>.9?1:0);
    if(f1>0){const pal=P(505,GY-262);aR=mix(mix(hold,pal,ss(15.4,16.2,t)),mix(wHead,hold,ss(18.3,18.9,t)),put1)}
    if(f2>0){const pal=P(505,GY-255);aR=mix(mix(hold,P(pal.x+tr,pal.y+tr),ss(25,25.7,t)),mix(P(wHead.x+tr,wHead.y),hold,ss(27.8,28.5,t)),put2)}
    if(alone){aR=mix(P(500,GY-160),P(WX-60,GY-150),win(t,37.4,38.7,.45));aR=mix(aR,P(452,GY-205),hd);aR=mix(aR,P(530,GY-165),meet)}
    let aL=mix(P(395,GY-155),P(420,GY-205),hd);
    if(t<5.9){aL=mix(P(810-30*(1-up),GY-40),P(690,GY-140),up);aL=null}
    const hx=lp(735,HX,wk),wx=lp(975,WX,wk);
    const hk=J({k:'h',A,x:hx,hy,br,step:st?t*13:0,lean:t<3.5?.22*(1-up):cry*.06*Math.sin(t*9)*.4-win(t,28.6,33,.8)*.02,tilt:win(t,28.8,33.5,.9)*.2+cry*.05,
      turn:t<2.9?.8:t<5.4?.6:c>0?lk*.8:t<20.6?.75-.2*Math.sin(t):t<31?.7:alone?emp*1+(-1.1)*win(t,44.6,47.2,.6)+meet*.95+win(t,48,49.3,.4)*.9:.2,
      nod:cry*1.1+hd*.4-lookU*1.2+win(t,28.8,32,.8)*.2,brow:alone?(1-ss(48.8,49.5,t))*.95:0,smile:t<31.4||t>48.9,open:win(t,18.7,20,.3)>.5||win(t,10.2,11,.2)>.5||lookU>.5,closed:win(t,29.9,35.3,.3)>.5||win(t,40.4,42.2,.3)>.5||win(t,18.9,19.9,.2)>.5,tear:cry>.4?(t-40.1)*.75:0,
      aL:aL||P(hx-46,GY-lp(60,150,up)),aR:t<5.2?mix(P(812,GY-42),P(hx+78,GY-150),up):aR,kR:1,eR:Math.max(win(t,16.6,18.9,.7),win(t,26.2,28.5,.7)),pin:ss(48.6,48.8,t)}); 
    o.h=hk;o.cry=cry;
    if(!alone){const ln=ss(28.6,29.8,t);const wd=J({k:'w',A,x:wx-ln*8,hy:lp(lp(84,196,up),S,sd),br:br*.8,step:st?t*13+1:0,lean:t<3.5?-.2*(1-up):-ln*.2,tilt:-ln*.34-win(t,18.4,20.4,.5)*.16,
      turn:t<5.4?-.8:c>0?-lk*.8:-.7,smile:1,closed:win(t,17.4,18.6,.3)>.5||t>29.7||win(t,18.9,20,.2)>.5&&0,open:win(t,18.7,20,.3)>.5||win(t,10.2,11,.2)>.5,nod:win(t,26.8,28,.3)*.3,
      fl:t<20.8?ss(17.95,18.05,t)*(1-ss(20.4,20.8,t)):ss(27.85,27.95,t),shawl:ss(21.5,24.4,t),
      aL:t<5.2?mix(P(905,GY-150),P(hx+82,GY-152),up):P(528,GY-164),aR:t<3?P(918,GY-165):P(wx+36,GY-158)});o.w=wd;o.wa=1-gone;if(t<3.1)o.can=ss(2.7,3.1,t)}
    o.f=[f1,f2,put1,put2];
    if(t>42.8){ // budak kecil
      const kx=lp(lp(-120,150,ss(42.9,44,t)),WX,ss(44.9,46.7,t)),pk=win(t,43.9,44.8,.3),hop=ss(46.8,47.4,t),mv=(t<44||t>44.9&&t<46.7)?1:0,giv=ss(47.9,48.6,t)*(1-ss(48.8,49.4,t));
      o.g=J({k:'g',A:0,x:kx,hy:lp(92-pk*34,S,hop)+Math.sin(hop*Math.PI)*46,step:mv?t*14:0,dang:hop*70,dk:t,lean:pk*-.2-ss(49.6,50.3,t)*.1,tilt:-ss(49.6,50.3,t)*.12+win(t,44.9,46.8,.4)*.1,turn:t<44.8?.6:t<46.7?.8*(1-ss(46,46.7,t)):-.85*(1-lookU*.6),nod:-.5*win(t,45,49,.4)-lookU*.9,smile:t>47.4,open:lookU>.5,brow:win(t,44.9,47.6,.4)*.7,
        aL:mix(mix(P(kx-34,GY-105),P(HX+62,GY-242),giv),P(532,GY-168),ss(49.2,49.8,t)),kL:Math.max(hop,.2),aR:mix(P(kx+34,GY-75),mix(P(kx+30,GY-18),P(kx+16,GY-150),ss(44.4,44.9,t)),ss(43.9,44.3,t)*(1-hop)),});o.gf=t>44.35?1:0;o.giv=giv}
  }else{ // tanam semula
    const lb=ss(56.4,57.2,t);
    o.k1=J({k:'h',A:1,x:TX2+118,hy:88,br,lean:-.2+lb*.16,turn:-.8+lb*1.75,nod:.5-lb*.6,smile:1,closed:lb>.5&&t>58.6,pin:1,aL:P(TX2+42,GY-40),aR:mix(P(TX2+165,GY-80),P(TX2+190,GY-92),lb)});
    o.k2=J({k:'g',A:0,x:TX2-105,hy:66,lean:.16,turn:.8,nod:.3-win(t,54.6,56.4,.3)*.6,smile:1,open:t>54.4&&t<56.6,aL:P(TX2-125,GY-66),aR:P(TX2-50,GY-98),late:1});
    o.w=J({k:'w',A:0,x:WX-90,hy:S,br,turn:-.75,tilt:-.08,smile:1,closed:t>58.7,fl:1,aL:P(WX-120,GY-160),aR:P(WX-66,GY-158)});o.wa=ss(56.2,57.8,t)*.92}
  return o}
// ---------- bingkai ----------
function draw(t){const p=sky(t),n=cl(p.n||0),o=cast(t),B=bloom(t),LF=leaf(t),[cx,cy,z]=key(CAM,t),L=q=>g.setTransform(z,0,0,z,540-lp(560,cx,q)*z,960-cy*z);
  g=main;g.filter='none';g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
  L(.12);const hz=GY-230;let q=g.createLinearGradient(0,hz-1100,0,hz);q.addColorStop(0,p[0]);q.addColorStop(1,p[1]);g.fillStyle=q;g.fillRect(-2000,-2000,5000,4400);
  for(let i=0;i<60;i++)al(n*(.4+.5*Math.sin(t*2+i)**2),()=>dot(rnd(i)*1500-200,rnd(i+99)*900+100,1.5+rnd(i+7)*2,'#fff'));
  const c=cyc(t),ca=Math.max(win(t,7.4,14,.5),win(t,20.6,24.5,.5));if(c>0)al(ca,()=>{const day=((c+.25)%1),X=k=>lp(-60,1160,k),Y=k=>hz-40-Math.sin(k*Math.PI)*760;if(day<.5){const k=day*2;glow(X(k),Y(k),330,'#ffe2a0',.45);dot(X(k),Y(k),54,'#fff6d6')}else{const k=day*2-1;glow(X(k),Y(k),240,'#cfdcff',.5);dot(X(k),Y(k),40,'#f3f1e4')}});
  {const s=key([[0,250,hz-520,1],[7.4,560,hz-800,1],[14,330,hz-250,1],[20.6,300,hz-150,1],[24.5,290,hz-120,1],[31,270,hz+40,1],[33,260,hz+140,0],[48.6,250,hz+60,0],[52,260,hz-330,1],[60,280,hz-130,1]],t);al(s[2]*(1-ca),()=>{glow(s[0],s[1],430,'#ffcf86',.42);dot(s[0],s[1],62,'#fff4cf')});al(win(t,32.5,37,1),()=>{glow(300,hz-600,260,'#cfdcff',.5);dot(300,hz-600,42,'#f3f1e4')})}
  for(let i=0;i<6;i++)al(.5*(1-n*.7),()=>{const x=((i*290+t*(8+cl(c)*60))%1900)-400,y=hz-930+rnd(i)*560;g.beginPath();for(const[a,b,r]of[[-90,14,46],[-30,-10,66],[50,-2,56],[108,18,40]]){g.moveTo(x+a+r,y+b);g.arc(x+a,y+b,r,0,7)}g.roundRect(x-136,y+10,284,48,24);g.fillStyle=mc(p[1],'#ffffff',.45*(1-n));g.fill()});
  const hill=(y,h,f,s,co)=>{g.beginPath();g.moveTo(-1500,GY);for(let x=-1500;x<=2600;x+=24)g.lineTo(x,y-h*(.6+.4*Math.sin(x*f+s))-h*.2*Math.sin(x*f*2.7+s));g.lineTo(2600,GY);g.fillStyle=co;g.fill()};
  L(.22);hill(hz+6,170,.0042,1,mc(p[2],p[1],.45));hill(hz+8,96,.0068,3,mc(p[2],p[1],.15));
  // tasik
  L(.35);q=g.createLinearGradient(0,hz,0,GY-70);q.addColorStop(0,mc(p[1],p[2],.25));q.addColorStop(1,mc(p[0],p[2],.35));g.fillStyle=q;g.fillRect(-2000,hz,5000,300);for(let i=0;i<46;i++)al(.2+.3*Math.sin(t*1.6+i*2)**2,()=>{const y=hz+8+Math.pow(rnd(i),1.4)*150,w=30+rnd(i+5)*110*(y-hz)/90;rr(rnd(i+9)*1700-300+Math.sin(t*.5+i)*12,y,w,3,2,mc(p[1],'#ffffff',.5))});
  // padang
  L(1);const gc=p[3];g.beginPath();g.moveTo(-1500,2600);for(let x=-1500;x<=2600;x+=30)g.lineTo(x,GY-66+Math.sin(x*.005)*10);g.lineTo(2600,2600);q=g.createLinearGradient(0,GY-70,0,GY+500);q.addColorStop(0,mc(gc,p[1],.22));q.addColorStop(.25,gc);q.addColorStop(1,mc(gc,'#14283a',.45));g.fillStyle=q;g.fill();
  for(let i=0;i<150;i++){const x=rnd(i)*2300-600,y=GY-46+Math.pow(rnd(i+40),1.3)*330;line([P(x-4,y),P(x-7+Math.sin(t*1.5+x)*2,y-11)],3,mc(gc,'#1d4a3a',.22));line([P(x+3,y),P(x+7+Math.sin(t*1.5+x)*2,y-13)],3,mc(gc,'#ffffff',.12))}
  // bayang pokok & kelopak di tanah
  const G=grow(t);al(.2*(1-n*.5),()=>{g.beginPath();g.ellipse(TX-90,GY+30,440*G,46*G+6,0,0,7);g.fillStyle='#152238';g.fill()});al(.22,()=>{g.beginPath();g.ellipse(521,GY+4,290,15,0,0,7);g.fillStyle='#152238';g.fill()});
  const car=win(t,15,21.6,2)*.6+ss(25,34,t)*(1-ss(44,49,t)*.6)+0*B+ss(50.5,53,t)*.6;for(let i=0;i<230;i++){const on=cl(car*1.3-rnd(i+800)*.9);if(on>0)petal(rnd(i+500)*1500-280,GY-28+rnd(i+600)*230,9*Math.min(1,on*3),rnd(i)*6,mc(mc('#f58bb2','#ffc3d6',rnd(i+2)),'#3a3a68',n*.6))}
  tree(TX,G,B,LF,t,n);
  if(t>=52.4){const s2=.14*back(53.9,54.8,t);if(s2>.01)tree(TX2,s2,0,0,t,0);g.beginPath();g.ellipse(TX2,GY-6,46,17,0,Math.PI,0);g.fillStyle='#7a553c';g.fill()}
  if(t<8){al(1-ss(6.5,8,t),()=>{g.beginPath();g.ellipse(TX,GY-6,46,17,0,Math.PI,0);g.fillStyle='#7a553c';g.fill()})}
  bench(1,n);
  // isteri sebagai cahaya
  const ghost=(j,a,gl)=>{if(a<=.003)return;g=off;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);L(1);lady(j,t);g=main;L(1);glow(j.x,GY-250,330,'#ffc766',gl*.4*Math.min(1,a*3));g.setTransform(1,0,0,1,0,0);al(a,()=>{g.filter=gl>.02?`sepia(${.45*gl}) brightness(${1+.07*gl})`:'none';g.drawImage(off.canvas,0,0)});g.filter='none';L(1)};
  bench(0,n);
  const F=(x)=>Math.sin(x);
  if(t<52.4){man(o.h,t,t>=5.9&&t<34.6);if(o.w){if(o.wa<1)ghost(o.w,o.wa,1-o.wa+.2);else lady(o.w,t)}
    if(t>=5.9&&t<34.6){const A=age(t);arm(o.h.aR,27,mc(mc('#3d78b8','#5b7fa0',A),'#ffffff',.08),mc('#bf8258','#b98562',A));if(o.w&&t<33){const h=o.w.aL[2];al(o.wa,()=>hand(h,'#dca57c',10))}}
    // secawan teh, payung semasa hari berlalu
    const cup=win(t,7.7,9.6,.4);al(cup,()=>{for(const x of[352,690]){rr(x-14,GY-166,28,26,5,'#fff6e6');line([P(x-14,GY-154),P(x+14,GY-154)],5,'#e4576b');for(let i=0;i<3;i++){const k=(t*.8+i/3)%1;al(.5*(1-k),()=>dot(x+Math.sin(k*6+i)*6,GY-172-k*46,5+k*5,'#fff'))}}});
    const rn=win(t,10.4,12.7,.35);if(rn>0){al(rn,()=>umbre(521,GY-478-(1-rn)*40));al(rn*.6,()=>{for(let i=0;i<150;i++){const x=rnd(i)*1500-250,y=GY-1100+((rnd(i+7)*1100+t*1500)%1100);if(Math.abs(x-521)<212&&y>GY-520)continue;line([P(x,y),P(x-5,y+34)],2.4,'#e8f4ff')}})}
    // bunga jatuh ke tapak tangan -> tudung isteri
    const fall=(t0,t1,t2,h)=>{if(t<t0||t>t2)return;const k=cl((t-t0)/(t1-t0)),e=P(h.x,h.y-13);const s=P(610,GY-900);const x=lp(s.x,e.x,k)+Math.sin(k*9)*46*(1-k),y=lp(s.y,e.y,k*k*.35+k*.65);flower(x,y,19,(1-k)*7+.2)};fall(15,16.8,17.95,o.h.aR[2]);fall(24.6,26.4,27.85,o.h.aR[2]);
    // bunga tertinggal di tempat kosong
    if(t>31.6&&t<43.95+.45){const hw=o.w&&t<34?P(o.w.head.x-42,o.w.head.y-22):P(WX-50,GY-370),rest=P(WX-46,GY-150);let f=mix(hw,rest,ss(32.6,34.3,t));const hp=o.h.aR[2];f=mix(f,P(hp.x+4,hp.y-14),ss(38.1,38.5,t));const w=ss(42.1,43.9,t),end=P(172,GY-14);if(w>0){f=P(lp(456,end.x,w)+Math.sin(w*8)*30*(1-w),lp(GY-220,end.y,w*w)-Math.sin(w*Math.PI)*150)}if(!(o.g&&o.gf))flower(f.x,f.y,19,.2+w*9)}
    if(o.g){const j=o.g;girl(j,t);if(o.gf&&t<48.75){const h=t>47.7?j.aL[2]:j.aR[2];const h2=mix(j.aR[2],j.aL[2],ss(47.6,47.9,t));flower(h2.x,h2.y-12,18,.2)}if(t>49.2)arm(o.h.aR,27,'#6489a8','#b98562'),hand(j.aL[2],'#d39a6c',9)}
    if(o.can!==undefined){const a=win(t,.15,2.5,.35);const h=P(918,GY-165);al(1-o.can,()=>{g.save();g.translate(h.x-10,h.y);g.scale(-1,1);water(0,0,.15+a*.55);g.restore();drops(h.x-74,h.y+16,t,a);hand(P(h.x+2,h.y-22),'#dca57c',11)})}
  }else{ghost(o.w,o.wa,1);man(o.k1,t);girl(o.k2,t);const h=o.k2.aR[2],a=win(t,53.1,55.9,.35);water(h.x+8,h.y+18,.1+a*.5);drops(h.x+72,h.y+36,t,a);hand(P(h.x+2,h.y-4),'#d39a6c',9)}
  // kelopak melayang
  const fl=Math.min(1,B)*.55+win(t,29.5,36.5,1.5)*1+win(t,51.2,54.2,.7)*.4;for(let i=0;i<150;i++){const a=cl(fl*1.4-rnd(i+70));if(a<=0)continue;const sp=95+rnd(i)*90,y=GY-1050+((rnd(i+1)*1100+t*sp)%1100),x=rnd(i+2)*1250-150+Math.sin(t*1.3+i)*38-((t*18)%1);al(Math.min(1,a*2),()=>petal(x,y,8+rnd(i)*5,t*2+i,mc(mc('#f58bb2','#ffd0df',rnd(i+3)),'#6a6aa0',n*.45)))}
  // isteri lebur jadi kelopak cahaya
  if(t>31.4&&t<37)for(let i=0;i<150;i++){const t0=31.4+rnd(i)*2.6,a=(t-t0)/2.6;if(a<0||a>1)continue;const x=WX-20+(rnd(i+5)-.5)*110+Math.sin(a*5+i)*46+a*70,y=GY-30-rnd(i+8)*360-a*a*620;al((1-a)*Math.min(1,a*8),()=>{glow(x,y,26,'#ffd98a',.32);petal(x,y,8,a*7+i,'#fff0c2')})}
  if(t>56)for(let i=0;i<60;i++){const k=(t*.35+rnd(i))%1,x=WX-90+(rnd(i+5)-.5)*170+Math.sin(k*5+i)*24,y=GY-20-k*480;al(o.wa*Math.sin(k*Math.PI)*.9,()=>{glow(x,y,20,'#ffd98a',.28);petal(x,y,6,t+i,'#fff0c2')})}
  for(let i=0;i<26;i++)al(n*(.3+.7*Math.sin(t*2.4+i*1.9)**2)*.9,()=>{const x=rnd(i)*1300-120+Math.sin(t*.7+i)*46,y=GY-40-rnd(i+3)*330+Math.sin(t*.9+i*2)*26;glow(x,y,30,'#ffe98a',.9);dot(x,y,3,'#fff7c0')});
  // hujung padang
  L(1.35);for(let i=-20;i<150;i++){const x=i*22-560+rnd(i)*16,by=cy+960/z+16,h=34+rnd(i+3)*70+45*(.5+.5*Math.sin(x*.012)),w=6,b=(rnd(i+2)-.45)*40+Math.sin(t*1.8+x*.02)*9;g.fillStyle=mc(mc('#2f6b4f',gc,.25),'#101a36',.25+n*.45+rnd(i)*.2);g.beginPath();g.moveTo(x-w,by);g.quadraticCurveTo(x,by-h*.6,x+b,by-h);g.quadraticCurveTo(x+w*1.3,by-h*.5,x+w,by);g.fill();if(rnd(i+77)>.86&&n<.6)dot(x+b,by-h,8,mc('#fff3c4','#f59ab8',rnd(i)))}
  // peralihan: ribut kelopak
  g.setTransform(1,0,0,1,0,0);const wp=t-52.4;if(Math.abs(wp)<.95)for(let i=0;i<620;i++){const k=(wp+.95)/1.9,x=lp(W+500,-500,cl(k*1.5-rnd(i)*.5)),y=rnd(i+3)*2060-70+Math.sin(k*5+i)*60;petal(x,y,90+rnd(i+8)*90,i+k*3,['#f58bb2','#ffb9d0','#ee7aa6','#ffd3e0'][i%4])}
  const sat=1-.82*ss(34.8,37,t)*(1-ss(48.7,51,t));if(sat<.99){g.filter=`saturate(${sat})`;g.drawImage(main.canvas,0,0);g.filter='none'}
  q=g.createRadialGradient(540,1000,620,540,1000,1280);q.addColorStop(0,'#0000');q.addColorStop(1,`rgba(14,10,34,${.34+.22*n})`);g.fillStyle=q;g.fillRect(0,0,W,H);
  const e=ss(59.2,59.97,t);al(e,()=>{g.fillStyle='#fff1dc';g.fillRect(0,0,W,H)})}
window.ready=Promise.resolve();window.frame=(t,q=.94)=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',q).slice(23)};
