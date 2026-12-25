// [SCENE=payung/scene.html] node render.js <folder_bingkai> [masa,masa,...]   (tanpa senarai masa = semua bingkai)
const{chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out=process.argv[2],FPS=30,DUR=+(process.env.DUR||59.5),N=4;fs.mkdirSync(out,{recursive:true});
const list=process.argv[3]?process.argv[3].split(',').map((t,i)=>[i,+t]):Array.from({length:Math.round(DUR*FPS)},(_,i)=>[i,i/FPS]);
(async()=>{await Promise.all(Array.from({length:N},async(_,w)=>{const b=await chromium.launch(),p=await b.newPage();
  p.on('pageerror',e=>{console.error(e);process.exit(1)});
  await p.goto('file://'+path.join(__dirname,process.env.SCENE||'scene.html'));await p.evaluate(()=>window.ready);
  for(let i=w;i<list.length;i+=N){const s=await p.evaluate(t=>window.frame(t),list[i][1]);fs.writeFileSync(path.join(out,String(list[i][0]).padStart(5,'0')+'.jpg'),Buffer.from(s,'base64'))}
  await b.close()}))})();
