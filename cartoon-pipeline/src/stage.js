'use strict';
// Frame compositor: camera, parallax layers, character lighting, rain, wet reflections, captions, grade.
const U = require('./util');
const Q = require('./paint');
const { createCanvas, Path2D, TAU, clamp, lerp, E, seg, mix, alpha, dark, light, lin, rad, glow, hash, noise, rng, circ, rrect, poly } = U;
const W = 1080, H = 1920, CX = W / 2, CY = H / 2;

const mk = (w = W, h = H) => { const c = createCanvas(w, h); return { c, x: c.getContext('2d') }; };
const POOL = {}; const buf = n => { const b = POOL[n] || (POOL[n] = mk()); b.x.setTransform(1, 0, 0, 1, 0, 0); b.x.globalAlpha = 1; b.x.globalCompositeOperation = 'source-over'; b.x.filter = 'none'; b.x.clearRect(0, 0, W, H); return b; };

// ---- cached layers -------------------------------------------------------
const CACHE = {};
// paint(ctx) works in world units; the bitmap covers [x0,x1]×[y0,y1] at `s` px/unit
function layer(key, [x0, y0, x1, y1], s, paint, blur = 0) {
  if (CACHE[key]) return CACHE[key];
  const w = Math.ceil((x1 - x0) * s), h = Math.ceil((y1 - y0) * s); let c = createCanvas(w, h); const x = c.getContext('2d'); x.scale(s, s); x.translate(-x0, -y0); paint(x);
  if (blur) { const d = createCanvas(w, h), y = d.getContext('2d'); y.filter = `blur(${blur * s}px)`; y.drawImage(c, 0, 0); c = d; }
  return (CACHE[key] = { c, x0, y0, x1, y1, w: x1 - x0, h: y1 - y0 });
}
const camZ = (cam, p) => 1 + (cam.z - 1) * (p >= 1 ? p : .55 + .45 * p);
function applyCam(ctx, cam, p = 1) { const z = camZ(cam, p); ctx.translate(CX + (cam.sx || 0) * p, CY + (cam.sy || 0) * p); if (cam.r) ctx.rotate(cam.r); ctx.scale(z, z); ctx.translate(-cam.x * p, -cam.y); }
function drawLayer(ctx, L, cam, p = 1, o = {}) {
  ctx.save(); applyCam(ctx, cam, p); if (o.a !== undefined) ctx.globalAlpha *= o.a; if (o.mode) ctx.globalCompositeOperation = o.mode;
  if (o.tile) { const z = camZ(cam, p), half = CX / z + 40, a = cam.x * p - half, b = cam.x * p + half; for (let k = Math.floor((a - L.x0) / L.w); L.x0 + k * L.w < b; k++) ctx.drawImage(L.c, L.x0 + k * L.w - .5, L.y0, L.w + 1, L.h); } else ctx.drawImage(L.c, L.x0, L.y0, L.w, L.h);
  ctx.restore();
}
// foreground silhouettes glued to the bottom edge of the frame
function drawFront(ctx, L, cam, p = 1.4, o = {}) { const k = o.k || 1, w = L.w * k, h = L.h * k; let x = -((cam.x * p * (cam.z || 1)) % w); if (x > 0) x -= w; ctx.save(); ctx.globalAlpha *= o.a === undefined ? 1 : o.a; for (; x < W; x += w) ctx.drawImage(L.c, x, H - h + (o.dy || 0), w + 1, h); ctx.restore(); }
const wrap = (x, w, f) => { for (const k of [-w, 0, w]) { x.save(); x.translate(k, 0); f(x); x.restore(); } };
const inCam = (ctx, cam, f, p = 1) => { ctx.save(); applyCam(ctx, cam, p); f(ctx); ctx.restore(); };
const toScreen = (cam, x, y, p = 1) => { const z = camZ(cam, p); return [CX + (cam.sx || 0) * p + (x - cam.x * p) * z, CY + (cam.sy || 0) * p + (y - cam.y) * z]; };
// put a puppet on the ground: at(ctx, x, y, face, fn, scale)
const at = (ctx, x, y, face, f, s = 1) => { ctx.save(); ctx.translate(x, y); ctx.scale(face * s, s); f(ctx); ctx.restore(); };

// ---- characters: draw to an isolated layer, then light them -----------------
// lit: { mul: colour|gradient fn, rims:[{dx,dy,c,a,b}], keys:[{x,y,r,c,a}] (screen space) }
function actors(ctx, cam, lit, draw, o = {}) {
  const A = buf('actors'); A.x.save(); applyCam(A.x, cam, o.p || 1); draw(A.x); A.x.restore();
  const T = buf('tmp');
  if (lit && lit.mul) {
    T.x.drawImage(A.c, 0, 0); T.x.globalCompositeOperation = 'multiply'; T.x.fillStyle = typeof lit.mul === 'function' ? lit.mul(T.x) : lit.mul; T.x.fillRect(0, 0, W, H);
    for (const k of lit.keys || []) { T.x.globalCompositeOperation = 'soft-light'; T.x.globalAlpha = k.a === undefined ? 1 : k.a; T.x.fillStyle = rad(T.x, k.x, k.y, k.r, [0, k.c], [1, alpha(k.c, 0)]); T.x.fillRect(0, 0, W, H); T.x.globalAlpha = 1; }
    T.x.globalCompositeOperation = 'destination-in'; T.x.drawImage(A.c, 0, 0); T.x.globalCompositeOperation = 'source-over';
  } else T.x.drawImage(A.c, 0, 0);
  if (o.shadow) { ctx.save(); inCam(ctx, cam, c => o.shadow.forEach(([x, y, w, a, hh]) => { c.fillStyle = rad(c, 0, 0, 1, [0, `rgba(8,6,20,${a || .45})`], [.6, `rgba(8,6,20,${(a || .45) * .6})`], [1, 'rgba(8,6,20,0)']); c.save(); c.translate(x, y); c.scale(w, hh || w * .13); c.fillRect(-1, -1, 2, 2); c.restore(); })); ctx.restore(); }
  if (o.blur) { ctx.save(); ctx.filter = `blur(${o.blur}px)`; ctx.drawImage(T.c, 0, 0); ctx.restore(); } else ctx.drawImage(T.c, 0, 0);
  for (const r of (lit && lit.rims) || []) {
    const R = buf('rim'); R.x.drawImage(A.c, 0, 0); R.x.globalCompositeOperation = 'destination-out'; R.x.drawImage(A.c, r.dx, r.dy); if (r.b) { R.x.filter = `blur(${r.b}px)`; R.x.drawImage(A.c, r.dx, r.dy); R.x.filter = 'none'; }
    R.x.globalCompositeOperation = 'source-in'; R.x.fillStyle = r.fill ? r.fill(R.x) : r.c; R.x.fillRect(0, 0, W, H);
    ctx.save(); ctx.globalCompositeOperation = r.mode || 'screen'; ctx.globalAlpha = r.a === undefined ? .8 : r.a; ctx.drawImage(R.c, 0, 0); ctx.restore();
  }
  return T;
}

// ---- weather ----------------------------------------------------------------
function rain(ctx, t, o = {}) {
  const { n = 1, ang = .16, c = '205,222,255', y1 = H, w = 1 } = o;
  for (const [cnt, len, spd, lw, a, sd] of [[170 * n, 46, 1900, 1.4, .26, 1], [100 * n, 84, 2600, 2.2, .3, 2], [26 * n, 170, 3500, 3.6, .2, 3]]) {
    const p = new Path2D(), rr = y1 + 300; for (let i = 0; i < cnt; i++) { const h1 = hash(i + sd * 991), h2 = hash(i * 3.1 + sd * 77), y = ((h2 * rr + t * spd * (.85 + h1 * .3)) % rr) - 200, k = Math.floor((h2 * rr + t * spd * (.85 + h1 * .3)) / rr), x = hash(i + sd * 31 + k * 7.7) * (W + 500) - 100 - (y / rr) * y1 * ang; p.moveTo(x, y); p.lineTo(x - len * ang, y + len); }
    ctx.strokeStyle = `rgba(${c},${a * w})`; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.stroke(p);
  }
}
// splashes on the pavement (screen space band)
function splashes(ctx, t, y0, y1, n = 46, a = 1) {
  for (let i = 0; i < n; i++) {
    const rt = 2.6 + hash(i) * 1.6, ph = hash(i * 7.3), k = Math.floor(t * rt + ph), u = (t * rt + ph) % 1, x = hash(i * 13.7 + k * 3.1) * W, yy = hash(i * 5.9 + k * 1.7), y = lerp(y0, y1, yy), s = .5 + yy * 1.1;
    ctx.strokeStyle = `rgba(214,230,255,${(1 - u) * .5 * a})`; ctx.lineWidth = 1.6 * s; const e = new Path2D(); e.ellipse(x, y, (5 + 24 * u) * s, (1.6 + 6 * u) * s, 0, 0, TAU); ctx.stroke(e);
    if (u < .55) { const q = new Path2D(), h = 24 * s * Math.sin(u / .55 * Math.PI); q.moveTo(x - 7 * s * u * 2, y - h * .6); q.lineTo(x - 9 * s * u * 2, y - h); q.moveTo(x + 6 * s * u * 2, y - h * .5); q.lineTo(x + 10 * s * u * 2, y - h * .85); q.moveTo(x, y - h * .8); q.lineTo(x, y - h * 1.25); ctx.strokeStyle = `rgba(228,240,255,${.62 * a})`; ctx.lineWidth = 2 * s; ctx.stroke(q); }
  }
}
// mirror everything above gy into the wet ground below it
function reflect(ctx, main, gy, t, o = {}) {
  const { a = .42, h = 620, sq = .9, amp = 5, tint = null } = o; const B = buf('refl'), src = Math.min(gy, h / sq); B.x.save(); B.x.filter = 'blur(3px)'; B.x.translate(0, gy); B.x.scale(1, -sq); B.x.drawImage(main, 0, gy - src, W, src, 0, 0 - src + 0, W, src); B.x.restore();
  B.x.globalCompositeOperation = 'destination-in'; B.x.fillStyle = lin(B.x, 0, gy, 0, gy + h, [0, `rgba(0,0,0,${a})`], [.5, `rgba(0,0,0,${a * .55})`], [1, 'rgba(0,0,0,0)']); B.x.fillRect(0, 0, W, H); B.x.globalCompositeOperation = 'source-over';
  const st = 14; for (let y = 0; y < h; y += st) { const k = y / h, dx = Math.sin(y * .06 + t * 3.1) * amp * (.3 + k * 1.6) + noise(y * .05 + t * 2.4, 4) * amp * k * 2; ctx.drawImage(B.c, 0, gy + y, W, st + 1, dx, gy + y, W, st + 1); }
}
const flash = (t, ...at0) => { let v = 0; for (const a of at0) { const d = t - a; if (d >= 0 && d < .75) v = Math.max(v, d < .05 ? d / .05 : d < .12 ? 1 - (d - .05) / .07 * .75 : d < .17 ? .25 + (d - .12) / .05 * .6 : .85 * Math.pow(1 - (d - .17) / .58, 2)); } return v; };
function particles(ctx, t, n, c, o = {}) { const { y0 = 0, y1 = H, r = 3, v = 14, sd = 1, tw = 1, mode = 'lighter', drift = 16 } = o; ctx.save(); ctx.globalCompositeOperation = mode; for (let i = 0; i < n; i++) { const a = hash(i + sd * 13), b = hash(i * 2.3 + sd), z = .4 + hash(i * 5.1 + sd) * .9, x = (a * (W + 200) + t * drift * z + Math.sin(t * .6 + i) * 26) % (W + 200) - 100, y = y1 - ((b * (y1 - y0) + t * v * z) % (y1 - y0)), al = (.35 + .65 * Math.abs(Math.sin(t * tw * (.6 + a) + i))) * .8; ctx.fillStyle = rad(ctx, x, y, r * z * 3, [0, alpha(c, al)], [.35, alpha(c, al * .5)], [1, alpha(c, 0)]); ctx.fillRect(x - r * 3 * z, y - r * 3 * z, r * 6 * z, r * 6 * z); } ctx.restore(); }

// ---- finishing -----------------------------------------------------------------
let VIG = null;
function vignette(ctx, a = .55) { if (!VIG) { VIG = createCanvas(W, H); const x = VIG.getContext('2d'); x.save(); x.translate(CX, CY); x.scale(1, 1.5); x.fillStyle = rad(x, 0, 0, 800, [0, 'rgba(0,0,0,0)'], [.58, 'rgba(0,0,0,0)'], [.82, 'rgba(6,3,16,.45)'], [1, 'rgba(6,3,16,.95)']); x.fillRect(-CX, -CY, W, H); x.restore(); } ctx.save(); ctx.globalAlpha = a; ctx.drawImage(VIG, 0, 0); ctx.restore(); }
function grainPass(ctx, f, a = .045) { const g = Q.grain(), ox = Math.floor(hash(f) * 540), oy = Math.floor(hash(f + .5) * 540); ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = a; for (let x = -ox; x < W; x += 540) for (let y = -oy; y < H; y += 540) ctx.drawImage(g, x, y); ctx.restore(); }
function wash(ctx, c, a = 1, mode = 'soft-light') { ctx.save(); ctx.globalCompositeOperation = mode; ctx.globalAlpha = a; ctx.fillStyle = typeof c === 'function' ? c(ctx) : c; ctx.fillRect(0, 0, W, H); ctx.restore(); }
function fade(ctx, a, c = '#05030c') { if (a <= 0) return; ctx.save(); ctx.globalAlpha = clamp(a); ctx.fillStyle = c; ctx.fillRect(0, 0, W, H); ctx.restore(); }

// ---- captions: speaker-tinted, words light up as they are spoken -----------------------
const SPK = { narr: '#ffffff', haris: '#ffd27a', aisyah: '#ffb7c6', rahim: '#a8ecdc', alya: '#ffe27a', rahim_old: '#a8ecdc', aisyah_old: '#ffb7c6' };
function wrapWords(ctx, words, maxW) { const L = [[]]; let w = 0; const sp = ctx.measureText(' ').width; words.forEach((o, i) => { const ww = ctx.measureText(o.w).width; if (w + ww > maxW && L[L.length - 1].length) { L.push([]); w = 0; } L[L.length - 1].push({ ...o, ww, x: w, i }); w += ww + sp; }); // balance two-line captions
  if (L.length === 2) { const tot = words.reduce((a, o) => a + ctx.measureText(o.w).width + sp, -sp); let best = null; for (let k = 1; k < words.length; k++) { const a = words.slice(0, k).reduce((s, o) => s + ctx.measureText(o.w).width + sp, -sp), b = tot - a - sp; if (a <= maxW && b <= maxW) { const m = Math.max(a, b); if (!best || m < best[0]) best = [m, k]; } } if (best) { const R = [[], []]; let x = 0; words.forEach((o, i) => { const g = i < best[1] ? 0 : 1; if (i === best[1]) x = 0; const ww = ctx.measureText(o.w).width; R[g].push({ ...o, ww, x, i }); x += ww + sp; }); return R; } }
  return L; }
// cue: {who, words:[{w,s,e}], s, e}
function caption(ctx, t, cue, o = {}) {
  if (!cue || t < cue.s - .08 || t > cue.e + .02) return; const y = o.y || 1466, size = o.size || 66, a = Math.min(seg(t, cue.s - .08, cue.s + .1), 1 - seg(t, cue.e - .1, cue.e + .02));
  ctx.save(); ctx.globalAlpha = a; ctx.font = `${size}px NunitoBlack`; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; const L = wrapWords(ctx, cue.words, 860), lh = size * 1.16, col = SPK[cue.who] || '#fff'; const top = y - (L.length - 1) * lh / 2 + (1 - a) * 10;
  L.forEach((ln, j) => { const wd = ln[ln.length - 1].x + ln[ln.length - 1].ww, x0 = CX - wd / 2, yy = top + j * lh + size * .34; ln.forEach(o2 => { const on = seg(t, o2.s - .05, o2.s + .1), now = on * (1 - seg(t, o2.e + .02, o2.e + .22)); ctx.save(); ctx.translate(x0 + o2.x + o2.ww / 2, yy); ctx.scale(1 + now * .055, 1 + now * .055); ctx.translate(-o2.ww / 2, -now * 3); ctx.lineJoin = 'round'; ctx.shadowColor = 'rgba(0,0,0,.75)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 5; ctx.strokeStyle = 'rgba(12,8,24,.92)'; ctx.lineWidth = size * .2; ctx.strokeText(o2.w, 0, 0); ctx.shadowColor = 'transparent'; ctx.globalAlpha = a * lerp(.5, 1, on); ctx.fillStyle = col; ctx.fillText(o2.w, 0, 0); ctx.restore(); }); });
  ctx.restore();
}
function label(ctx, txt, x, y, size, c, a = 1, o = {}) { ctx.save(); ctx.globalAlpha *= a; ctx.font = `${size}px ${o.font || 'NunitoBlack'}`; ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle'; if (o.ls) ctx.letterSpacing = o.ls + 'px'; ctx.lineJoin = 'round'; if (o.stroke !== 0) { ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 18; ctx.strokeStyle = o.sc || 'rgba(12,8,24,.9)'; ctx.lineWidth = o.stroke || size * .16; ctx.strokeText(txt, x, y); ctx.shadowColor = 'transparent'; } ctx.fillStyle = typeof c === 'function' ? c(ctx) : c; ctx.fillText(txt, x, y); ctx.restore(); }

module.exports = { W, H, CX, CY, buf, layer, drawLayer, drawFront, wrap, applyCam, inCam, toScreen, at, actors, rain, splashes, reflect, flash, particles, vignette, grainPass, wash, fade, caption, label, SPK, mk };
