'use strict';
// Pratonton: node src/still.js out.png [w=360] s1a@.5 s2b@0.2 12.5 ...   (shot@fraction or absolute seconds)
const fs = require('fs'), S = require('./stage'), U = require('./util'); const D = require('./direct'); require('./film');
const a = process.argv.slice(2), out = a.shift(); let w = 360; if (/^w=/.test(a[0] || '')) w = +a.shift().slice(2);
let list = a; if (!list.length) list = D.SHOTS.map(s => s.id + '@.5'); if (list[0] === 'all') { const n = +list[1] || 3; list = D.SHOTS.flatMap(s => Array.from({ length: n }, (_, i) => `${s.id}@${((i + .5) / n).toFixed(2)}`)); }
const per = Math.min(list.length, Math.floor(2160 / w)), h = Math.round(w * S.H / S.W), C = U.createCanvas(per * w, Math.ceil(list.length / per) * h), x = C.getContext('2d'), M = S.mk(); x.imageSmoothingQuality = 'high'; let ms = 0;
list.forEach((q, i) => { let t; if (q.includes('@')) { const [id, k] = q.split('@'), s = D.SHOTS.find(s => s.id === id); if (!s) throw new Error('no shot ' + id); t = s.t0 + (s.t1 - s.t0) * +k; } else t = +q; const z = Date.now(); const r = D.frame(M.c, Math.round(t * D.FPS)); ms += Date.now() - z; const X = i % per * w, Y = Math.floor(i / per) * h; x.drawImage(M.c, X, Y, w, h); x.fillStyle = 'rgba(0,0,0,.6)'; x.fillRect(X, Y, 150, 22); x.fillStyle = '#fff'; x.font = '16px NunitoXB'; x.textAlign = 'left'; x.textBaseline = 'top'; x.fillText(`${r.id} ${t.toFixed(1)}s`, X + 5, Y + 2); });
fs.writeFileSync(out, C.toBuffer('image/png')); console.log('total', D.total().toFixed(2), 's |', Math.round(ms / list.length), 'ms/frame');
