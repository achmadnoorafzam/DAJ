'use strict';
// Background painters: soft, outline-free shapes so the inked characters pop.
const U = require('./util');
const { createCanvas, Path2D, TAU, clamp, lerp, mix, alpha, dark, light, lift, shift, minus, spline, line, circ, cel, rrect, poly, lin, rad, glow, rng, noise } = U;

function canvas(w, h, s = 1) { const c = createCanvas(Math.ceil(w * s), Math.ceil(h * s)), x = c.getContext('2d'); x.scale(s, s); return [c, x]; }

let GRAIN = null;
function grain() {
  if (GRAIN) return GRAIN; const c = createCanvas(540, 540), x = c.getContext('2d'), id = x.createImageData(540, 540), r = rng(77);
  for (let i = 0; i < id.data.length; i += 4) { const v = 118 + (r() + r() + r() - 1.5) * 90; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return (GRAIN = c);
}
function texture(ctx, x, y, w, h, a = .1, s = 1.6) { ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = a; for (let i = 0; i * 540 * s < w; i++) for (let j = 0; j * 540 * s < h; j++) ctx.drawImage(grain(), x + i * 540 * s, y + j * 540 * s, 540 * s, 540 * s); ctx.restore(); }

function cloud(ctx, x, y, w, c1, c2, seed = 1, a = 1) {
  const r = rng(seed), n = 9; ctx.save(); ctx.globalAlpha *= a; const p = new Path2D(), h = w * .2;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), rr = h * (.42 + .75 * Math.sin(t * Math.PI) * (.6 + r() * .5)); p.moveTo(x - w / 2 + t * w + rr, y - rr * .45); p.arc(x - w / 2 + t * w, y - rr * .45, rr, 0, TAU); }
  p.roundRect(x - w / 2 - h * .3, y - h * .34, w + h * .6, h * .42, h * .2);
  ctx.fillStyle = lin(ctx, 0, y - h * 1.3, 0, y + h * .2, [0, c1], [1, c2]); ctx.fill(p); ctx.restore();
}
function streak(ctx, x, y, w, h, c, a) { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = c; const p = new Path2D(); p.moveTo(x - w / 2, y); p.bezierCurveTo(x - w * .2, y - h, x + w * .1, y - h * .8, x + w / 2, y + h * .1); p.bezierCurveTo(x + w * .2, y + h * .5, x - w * .2, y + h * .5, x - w / 2, y); ctx.fill(p); ctx.restore(); }

function hills(ctx, x0, x1, y, h, c, seed, c2) { const p = new Path2D(); p.moveTo(x0, y + 900); for (let x = x0; x <= x1; x += 24) p.lineTo(x, y - h * (.5 + .5 * noise(x / 420, seed)) - h * .22 * noise(x / 130, seed + 3)); p.lineTo(x1, y + 900); p.closePath(); ctx.fillStyle = c2 ? lin(ctx, 0, y - h, 0, y + h * .7, [0, c], [1, c2]) : c; ctx.fill(p); }

function palm(ctx, x, y, h, lean = .1, o = {}) {
  const { trunk = '#7a5a3e', leaf = '#4f8a45', s = 1, seed = 1, nuts = true } = o, r = rng(seed), top = [x + h * lean * 1.4, y - h];
  const c = [x - h * lean * .2, y - h * .5], pt = t => [(1 - t) * (1 - t) * x + 2 * t * (1 - t) * c[0] + t * t * top[0], (1 - t) * (1 - t) * y + 2 * t * (1 - t) * c[1] + t * t * top[1]], w = t => lerp(17, 8, t) * s + (t < .06 ? (0.06 - t) * 170 * s : 0);
  const L = [], R = []; for (let i = 0; i <= 26; i++) { const t = i / 26, q = pt(t); L.push([q[0] - w(t), q[1]]); R.unshift([q[0] + w(t), q[1]]); }
  const p = new Path2D(); [...L, ...R].forEach((q, i) => p[i ? 'lineTo' : 'moveTo'](...q)); p.closePath(); ctx.fillStyle = lin(ctx, x - 20 * s, 0, x + 24 * s, 0, [0, light(trunk, .18)], [1, dark(trunk, .4)]); ctx.fill(p);
  ctx.strokeStyle = alpha(dark(trunk, .6), .5); ctx.lineWidth = 2 * s; for (let i = 1; i < 26; i++) { const t = i / 26, q = pt(t), k = new Path2D(); k.moveTo(q[0] - w(t), q[1] + 3 * s); k.quadraticCurveTo(q[0], q[1] - 4 * s, q[0] + w(t), q[1] + 3 * s); ctx.stroke(k); }
  const fr = (a, len, col, droop) => { const e = [top[0] + Math.cos(a) * len, top[1] + Math.sin(a) * len * .62 + droop], m = [top[0] + Math.cos(a) * len * .55, top[1] + Math.sin(a) * len * .85 - len * .2]; const q = t => [(1 - t) * (1 - t) * top[0] + 2 * t * (1 - t) * m[0] + t * t * e[0], (1 - t) * (1 - t) * top[1] + 2 * t * (1 - t) * m[1] + t * t * e[1]];
    const p2 = new Path2D(); for (let i = 1; i <= 24; i++) { const t = i / 24, b = q(t), b2 = q(Math.min(1, t + .03)), an = Math.atan2(b2[1] - b[1], b2[0] - b[0]) || a, ll = len * .27 * Math.sin(Math.min(1, t * 1.08 + .08) * Math.PI) + 7 * s; for (const sd of [-1, 1]) { const aa = an + sd * (1.0 - t * .3) + (sd > 0 ? 0 : 0), g = ll * (sd * Math.cos(an) > 0 ? 1.1 : .8); p2.moveTo(b[0], b[1]); p2.lineTo(b[0] + Math.cos(aa) * g, b[1] + Math.sin(aa) * g + g * .24); p2.lineTo(b2[0] + Math.cos(an) * 5 * s, b2[1] + Math.sin(an) * 5 * s); p2.closePath(); } } ctx.fillStyle = col; ctx.fill(p2);
    const sp = new Path2D(); sp.moveTo(...top); sp.quadraticCurveTo(...m, ...e); ctx.strokeStyle = lift(col, 1.45); ctx.lineWidth = 2.6 * s; ctx.stroke(sp); };
  const F = []; const n = 11; for (let i = 0; i < n; i++) F.push([-Math.PI * 1.13 + (i / (n - 1)) * Math.PI * 1.26 + (r() - .5) * .16, (150 + r() * 46) * s, i]);
  F.sort((a, b) => (a[2] % 3) - (b[2] % 3)); F.forEach(([a, len, i]) => fr(a, len, i % 3 === 0 ? dark(leaf, .32) : i % 3 === 1 ? leaf : lift(leaf, 1.2), Math.abs(Math.cos(a)) * 62 * s));
  if (nuts) for (const [a, b] of [[-9, 9], [8, 12], [0, 17]]) { ctx.fillStyle = rad(ctx, top[0] + a * s - 3, top[1] + b * s - 3, 13 * s, [0, light('#8a9a4a', .2)], [1, dark('#6b7a35', .3)]); ctx.fill(circ(top[0] + a * s, top[1] + b * s, 10 * s)); }
}
function tree(ctx, x, y, s, c = '#4c7a4a', seed = 1, trunk = '#5e4636') {
  const r = rng(seed), p = new Path2D(); p.moveTo(x - 16 * s, y); p.bezierCurveTo(x - 9 * s, y - 60 * s, x - 14 * s, y - 100 * s, x - 34 * s, y - 150 * s); p.lineTo(x + 32 * s, y - 150 * s); p.bezierCurveTo(x + 10 * s, y - 100 * s, x + 10 * s, y - 60 * s, x + 18 * s, y); p.closePath(); ctx.fillStyle = lin(ctx, x - 18 * s, 0, x + 20 * s, 0, [0, light(trunk, .1)], [1, dark(trunk, .4)]); ctx.fill(p);
  const B = []; for (let i = 0; i < 26; i++) { const a = r() * TAU, d = Math.sqrt(r()); B.push([x + Math.cos(a) * 108 * d * s, y - 210 * s + Math.sin(a) * 74 * d * s, (30 + r() * 26) * s]); }
  const lay = (dx, dy, k, col, keep = () => true) => { const q = new Path2D(); B.forEach(([a, b, d], i) => { if (!keep(i, b)) return; q.moveTo(a + dx + d * k, b + dy); q.arc(a + dx, b + dy, d * k, 0, TAU); }); ctx.fillStyle = col; ctx.fill(q); };
  lay(7 * s, 13 * s, 1.05, dark(c, .4)); lay(0, 0, 1, c); lay(-7 * s, -11 * s, .74, lift(c, 1.13), (i, b) => b < y - 178 * s); lay(-12 * s, -19 * s, .5, lift(c, 1.28), (i, b) => b < y - 212 * s);
  const lf = new Path2D(); for (let i = 0; i < 90; i++) { const a = r() * TAU, d = .75 + r() * .38, xx = x + Math.cos(a) * 128 * d * s, yy = y - 212 * s + Math.sin(a) * 94 * d * s, q = (4 + r() * 5) * s; lf.moveTo(xx + q, yy); lf.ellipse(xx, yy, q, q * .6, r() * 3, 0, TAU); } ctx.fillStyle = dark(c, .12); ctx.fill(lf);
}
function banana(ctx, x, y, s, c = '#69a64a', seed = 2) {
  const r = rng(seed), st = new Path2D(); st.moveTo(x - 15 * s, y); st.bezierCurveTo(x - 10 * s, y - 80 * s, x - 10 * s, y - 120 * s, x - 5 * s, y - 175 * s); st.lineTo(x + 9 * s, y - 175 * s); st.bezierCurveTo(x + 13 * s, y - 120 * s, x + 14 * s, y - 60 * s, x + 18 * s, y); st.closePath(); ctx.fillStyle = lin(ctx, x - 15 * s, 0, x + 18 * s, 0, [0, mix(lift(c, 1.35), '#c9b27a', .3)], [1, dark(c, .25)]); ctx.fill(st);
  const leaf = (a, len, col) => { ctx.save(); ctx.translate(x + 2 * s, y - 168 * s); const ex = Math.cos(a) * len, ey = Math.sin(a) * len, dr = Math.abs(Math.cos(a)) * len * .52, w = len * .2; const c1 = [ex * .45, ey * .95 - 10 * s], e = [ex, ey + dr]; const nx = -(e[1] - 0), ny = e[0], l = Math.hypot(nx, ny) || 1, n = [nx / l * w, ny / l * w]; const p = new Path2D(); p.moveTo(0, 0); p.bezierCurveTo(c1[0] * .4 + n[0], c1[1] * .5 + n[1], c1[0] * 1.3 + n[0] * 1.1, c1[1] + n[1] * 1.1, ...e); p.bezierCurveTo(c1[0] * 1.3 - n[0] * 1.1, c1[1] - n[1] * 1.1, c1[0] * .4 - n[0], c1[1] * .5 - n[1], 0, 0); p.closePath(); ctx.fillStyle = col; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = 'rgba(255,255,200,.13)'; ctx.fill(shift(p, n[0] * .9, n[1] * .9)); ctx.strokeStyle = alpha(dark(col, .5), .32); ctx.lineWidth = 1.6 * s; for (let i = 1; i < 13; i++) { const t = i / 13, b = [2 * t * (1 - t) * c1[0] + t * t * e[0], 2 * t * (1 - t) * c1[1] + t * t * e[1]]; const k = new Path2D(); k.moveTo(b[0] - n[0] * 1.5, b[1] - n[1] * 1.5 + 9 * s); k.lineTo(...b); k.lineTo(b[0] + n[0] * 1.5, b[1] + n[1] * 1.5 + 9 * s); ctx.stroke(k); } ctx.restore(); const m = new Path2D(); m.moveTo(0, 0); m.quadraticCurveTo(...c1, ...e); ctx.strokeStyle = lift(col, 1.5); ctx.lineWidth = 3.4 * s; ctx.stroke(m); ctx.restore(); };
  const A = [[-2.75, 150], [-.36, 158], [-2.35, 176], [-.82, 180], [-1.95, 190], [-1.2, 184], [-1.57, 170]]; A.forEach(([a, l], i) => leaf(a + (r() - .5) * .15, l * s, i % 2 ? dark(c, .22) : i > 3 ? lift(c, 1.16) : c));
}
function grass(ctx, x0, x1, y, h, c, n, seed = 3, spread = 10) { const r = rng(seed); for (let k = 0; k < 3; k++) { const p = new Path2D(); for (let i = 0; i < n / 3; i++) { const x = lerp(x0, x1, r()), hh = h * (.45 + r() * .65), b = (r() - .5) * h * .8, w = 2.4 + r() * 2.6, yy = y + r() * spread; p.moveTo(x - w, yy); p.quadraticCurveTo(x - w * .3 + b * .2, yy - hh * .6, x + b, yy - hh); p.quadraticCurveTo(x + w * .8 + b * .2, yy - hh * .5, x + w, yy); p.closePath(); } ctx.fillStyle = [dark(c, .24), c, lift(c, 1.22)][k]; ctx.fill(p); } }
function bush(ctx, x, y, s, c, seed = 4) { const r = rng(seed), B = []; for (let i = 0; i < 9; i++) B.push([x + (r() - .5) * 150 * s, y - r() * 44 * s, (26 + r() * 24) * s]); const L = (dx, dy, k, col) => { const p = new Path2D(); B.forEach(([a, b, d]) => { p.moveTo(a + dx + d * k, b + dy); p.arc(a + dx, b + dy, d * k, 0, TAU); }); ctx.fillStyle = col; ctx.fill(p); }; L(4, 7, 1.04, dark(c, .35)); L(0, 0, 1, c); L(-6 * s, -9 * s, .62, lift(c, 1.16)); }
function planks(ctx, x, y, w, h, c, n, seed = 5, vert = false) {
  const r = rng(seed); ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  for (let i = 0; i < n; i++) { const a = vert ? x + i * w / n : y + i * h / n, d = (vert ? w : h) / n, col = mix(c, i % 2 ? dark(c, .16) : light(c, .1), .3 + r() * .6); ctx.fillStyle = col; vert ? ctx.fillRect(a, y, d + 1, h) : ctx.fillRect(x, a, w, d + 1); ctx.fillStyle = alpha(dark(c, .75), .55); vert ? ctx.fillRect(a, y, 2.6, h) : ctx.fillRect(x, a, w, 2.6); ctx.fillStyle = 'rgba(255,235,200,.13)'; vert ? ctx.fillRect(a + 2.6, y, 2, h) : ctx.fillRect(x, a + 2.6, w, 2);
    ctx.strokeStyle = alpha(dark(c, .6), .2); ctx.lineWidth = 1.5; for (let k = 0; k < 4; k++) { const q = new Path2D(), o = a + d * (.2 + r() * .7), s0 = r(), l = .16 + r() * .4; if (vert) { q.moveTo(o, y + h * s0); q.bezierCurveTo(o + 5, y + h * (s0 + l * .3), o - 5, y + h * (s0 + l * .6), o, y + h * (s0 + l)); } else { q.moveTo(x + w * s0, o); q.bezierCurveTo(x + w * (s0 + l * .3), o + 4, x + w * (s0 + l * .6), o - 4, x + w * (s0 + l), o); } ctx.stroke(q); }
    if (r() < .5) { ctx.fillStyle = alpha(dark(c, .7), .35); const kx = vert ? a + d * .5 : x + w * r(), ky = vert ? y + h * r() : a + d * .5; ctx.fill(circ(kx, ky, 5, 3.4)); } }
  ctx.restore();
}
function zinc(ctx, pts, c, seed = 6, step = 17) { // corrugated roof on a quad [tl,tr,br,bl]
  const [a, b, d, e] = pts, r = rng(seed), p = poly(...pts); ctx.fillStyle = lin(ctx, 0, Math.min(a[1], b[1]), 0, d[1], [0, light(c, .2)], [1, dark(c, .2)]); ctx.fill(p); ctx.save(); ctx.clip(p); const n = Math.round((d[0] - e[0]) / step);
  for (let i = 0; i <= n; i++) { const t = i / n, q = new Path2D(); q.moveTo(lerp(a[0], b[0], t), a[1]); q.lineTo(lerp(e[0], d[0], t), e[1]); ctx.strokeStyle = alpha(dark(c, .55), .5); ctx.lineWidth = 4; ctx.stroke(q); ctx.save(); ctx.translate(4, 0); ctx.strokeStyle = 'rgba(255,255,255,.17)'; ctx.lineWidth = 2.6; ctx.stroke(q); ctx.restore(); }
  for (let i = 0; i < 13; i++) { const x = lerp(e[0], d[0], r()), y = lerp(a[1], e[1], r()), R = 18 + r() * 60; ctx.fillStyle = rad(ctx, x, y, R, [0, `rgba(150,72,34,${.3 + r() * .4})`], [1, 'rgba(150,72,34,0)']); ctx.fillRect(x - R, y - R, 2 * R, 2 * R); } ctx.restore();
}
function lampPost(ctx, x, y, h, dir = 1, c = '#30323f') { line(ctx, [[x, y], [x, y - h]], c, 13); line(ctx, [[x, y], [x, y - h]], light(c, .25), 3); line(ctx, [[x, y - h + 6], [x + 22 * dir, y - h - 28], [x + 86 * dir, y - h - 34]], c, 10); cel(ctx, poly([x + 62 * dir, y - h - 46], [x + 132 * dir, y - h - 40], [x + 128 * dir, y - h - 22], [x + 60 * dir, y - h - 26]), c, { lw: 0 }); ctx.fillStyle = '#fff1c2'; ctx.fill(poly([x + 68 * dir, y - h - 27], [x + 124 * dir, y - h - 24], [x + 118 * dir, y - h - 16], [x + 74 * dir, y - h - 18])); cel(ctx, rrect(x - 15, y - 34, 30, 36, 4), c, { lw: 0 }); return [x + 96 * dir, y - h - 20]; }
function pole(ctx, x, y, h, c = '#3a3442') { line(ctx, [[x, y], [x + 3, y - h]], c, 12); line(ctx, [[x - 48, y - h + 34], [x + 52, y - h + 30]], c, 8); line(ctx, [[x - 34, y - h + 66], [x + 38, y - h + 63]], c, 7); for (const a of [-42, 0, 46]) { ctx.fillStyle = light(c, .3); ctx.fill(rrect(x + a - 3, y - h + 18, 7, 14, 2)); } }
function wires(ctx, x0, y0, x1, y1, sag, c = 'rgba(30,26,38,.8)', w = 2.4) { const p = new Path2D(); p.moveTo(x0, y0); p.quadraticCurveTo((x0 + x1) / 2, (y0 + y1) / 2 + sag, x1, y1); ctx.strokeStyle = c; ctx.lineWidth = w; ctx.stroke(p); }
function stars(ctx, x0, y0, w, h, n, seed = 9) { const r = rng(seed); for (let i = 0; i < n; i++) { const s = r(); ctx.fillStyle = `rgba(255,250,235,${.25 + r() * .7})`; ctx.fill(circ(x0 + r() * w, y0 + r() * h, .8 + s * s * 2.2)); } }
function moon(ctx, x, y, r) { glow(ctx, x, y, r * 5, '#cfe0ff', .55); ctx.fillStyle = rad(ctx, x - r * .3, y - r * .3, r * 1.6, [0, '#fffdf0'], [1, '#dfe4f5']); ctx.fill(circ(x, y, r)); ctx.fillStyle = 'rgba(180,190,220,.35)'; for (const [a, b, d] of [[.3, -.2, .2], [-.25, .3, .26], [.15, .45, .13]]) ctx.fill(circ(x + a * r, y + b * r, d * r)); }

// stilted kampung house. x = left of the body, ground y = 0. returns anchors
function kampungHouse(ctx, o = {}) {
  const { wall = '#a8794f', roof = '#8d959c', lit = 1, night = 0, wood = '#6d4a32' } = o, X = -20, W = 560, F = -150, Hh = 262; // floor at -150
  const sh = night ? .35 : .12;
  // stilts + shade below
  ctx.fillStyle = alpha('#1a1016', .5 + night * .2); ctx.fillRect(X + 14, F + 10, W - 30, -F - 12);
  for (let i = 0; i < 5; i++) { const x = X + 18 + i * (W - 60) / 4; ctx.fillStyle = lin(ctx, x, 0, x + 26, 0, [0, light(wood, .14)], [1, dark(wood, .45)]); ctx.fillRect(x, F, 26, -F); ctx.fillStyle = '#8f8a86'; ctx.fill(poly([x - 7, 2], [x + 33, 2], [x + 28, -18], [x - 2, -18])); }
  // wall
  planks(ctx, X, F - Hh, W, Hh, wall, 11, 21); ctx.fillStyle = lin(ctx, 0, F - Hh, 0, F, [0, 'rgba(20,10,20,.55)'], [.3, 'rgba(20,10,20,.08)'], [1, 'rgba(20,10,20,.2)']); ctx.fillRect(X, F - Hh, W, Hh);
  for (const x of [X, X + W - 18, X + 330]) { ctx.fillStyle = lin(ctx, x, 0, x + 18, 0, [0, light(wood, .2)], [1, dark(wood, .3)]); ctx.fillRect(x, F - Hh, 18, Hh); }
  ctx.fillStyle = lin(ctx, 0, F - 4, 0, F + 20, [0, light(wood, .18)], [1, dark(wood, .4)]); ctx.fillRect(X - 26, F - 6, W + 60, 24);
  // window
  const wx = X + 92, wy = F - 208, ww = 150, wh = 118; ctx.fillStyle = dark(wood, .35); ctx.fillRect(wx - 10, wy - 10, ww + 20, wh + 20); ctx.fillStyle = lit ? lin(ctx, 0, wy, 0, wy + wh, [0, '#ffd88a'], [1, '#ff9f4a']) : '#2a2433'; ctx.fillRect(wx, wy, ww, wh);
  if (lit) { ctx.fillStyle = 'rgba(120,50,20,.35)'; ctx.fillRect(wx, wy, 30, wh); ctx.fillStyle = 'rgba(255,240,210,.75)'; const cu = new Path2D(); cu.moveTo(wx, wy); cu.lineTo(wx + 46, wy); cu.quadraticCurveTo(wx + 34, wy + 60, wx + 12, wy + wh); cu.lineTo(wx, wy + wh); cu.closePath(); ctx.fill(cu); const cv = new Path2D(); cv.moveTo(wx + ww, wy); cv.lineTo(wx + ww - 46, wy); cv.quadraticCurveTo(wx + ww - 34, wy + 60, wx + ww - 12, wy + wh); cv.lineTo(wx + ww, wy + wh); cv.closePath(); ctx.fill(cv); }
  ctx.fillStyle = dark(wood, .2); ctx.fillRect(wx + ww / 2 - 4, wy, 8, wh); for (const [a, k] of [[wx - 58, 1], [wx + ww + 12, -1]]) { planks(ctx, a, wy - 6, 46, wh + 12, '#5c8579', 5, 33); ctx.fillStyle = `rgba(10,16,30,${.1 + (k < 0 ? .18 : 0)})`; ctx.fillRect(a, wy - 6, 46, wh + 12); }
  // door
  const dx = X + 372, dy = F - 226; ctx.fillStyle = dark(wood, .3); ctx.fillRect(dx - 11, dy - 11, 138, 238); ctx.fillStyle = lit ? lin(ctx, 0, dy, 0, F, [0, '#ffcf7d'], [1, '#f08c3c']) : '#231c28'; ctx.fillRect(dx, dy, 116, 227); if (lit) { ctx.fillStyle = 'rgba(110,46,20,.35)'; ctx.fillRect(dx + 60, dy + 90, 56, 137); }
  // roof
  const rt = F - Hh - 176, ry = F - Hh + 22; zinc(ctx, [[X + 96, rt], [X + W - 96, rt], [X + W + 74, ry], [X - 74, ry]], roof, 8); ctx.fillStyle = dark(roof, .55); ctx.fill(poly([X - 74, ry], [X + W + 74, ry], [X + W + 70, ry + 12], [X - 70, ry + 12])); ctx.fillStyle = light(roof, .12); ctx.fillRect(X + 90, rt - 7, W - 180, 12);
  ctx.fillStyle = '#b0653f'; ctx.fill(poly([X + 330, rt + 70], [X + 420, rt + 70], [X + 436, rt + 126], [X + 334, rt + 126])); ctx.fillStyle = 'rgba(40,20,20,.35)'; for (let i = 0; i < 6; i++) ctx.fillRect(X + 336 + i * 16, rt + 70, 4, 56);
  // stairs to the door
  const sx = dx + 24; for (let i = 0; i < 6; i++) { const y = F + 8 + i * 25, k = i * 11; ctx.fillStyle = light(wood, .24 - i * .02); ctx.fillRect(sx - 20 + k, y, 96, 12); ctx.fillStyle = dark(wood, .5); ctx.fillRect(sx - 20 + k, y + 12, 96, 5); } line(ctx, [[sx - 22, F + 4], [sx + 40, 2]], dark(wood, .2), 9); line(ctx, [[sx + 74, F + 4], [sx + 136, 2]], wood, 9);
  return { window: [wx + ww / 2, wy + wh / 2], door: [dx + 58, F - 110], stair: [sx + 90, 0], floor: F };
}
function jar(ctx, x, y, s = 1, c = '#8c5a3c') { const p = new Path2D(); p.moveTo(x - 26 * s, y - 96 * s); p.bezierCurveTo(x - 62 * s, y - 80 * s, x - 58 * s, y - 14 * s, x - 28 * s, y); p.lineTo(x + 28 * s, y); p.bezierCurveTo(x + 58 * s, y - 14 * s, x + 62 * s, y - 80 * s, x + 26 * s, y - 96 * s); p.closePath(); cel(ctx, p, c, { sh: dark(c, .34), dx: -9 * s, dy: -5 * s, lw: 2.6, hi: light(c, .22), hdx: 7 * s, hdy: 5 * s }); cel(ctx, circ(x, y - 97 * s, 29 * s, 7 * s), dark(c, .5), { lw: 2.6, sh: null }); }
function hen(ctx, x, y, s, t, c = '#b8673a', face = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(s * face, s); const pk = Math.max(0, Math.sin(t * 2.2)) > .6 ? 1 : 0, hy = pk * 22; line(ctx, [[-3, -16], [-5, 0], [4, 0]], '#d99a3a', 3); line(ctx, [[6, -16], [6, 0], [14, 0]], '#d99a3a', 3); const b = spline([[-34, -46], [-18, -30], [2, -30], [18, -28], [26, -38], [14, -12], [-10, -10], [-26, -22]], true, .5); cel(ctx, b, c, { lw: 2.6 }); cel(ctx, spline([[12, -34], [22, -52 + hy], [32, -52 + hy], [30, -36 + hy * .6], [22, -20]], true, .5), light(c, .12), { lw: 2.6 }); ctx.fillStyle = '#d8382f'; ctx.fill(circ(26, -56 + hy, 5, 4)); ctx.fillStyle = '#f0b23c'; ctx.fill(poly([32, -50 + hy], [42, -46 + hy], [32, -43 + hy])); ctx.fillStyle = '#1a1014'; ctx.fill(circ(28, -48 + hy, 1.8)); ctx.restore(); }
function puddle(ctx, x, y, w, h, c) { const p = spline([[x - w / 2, y], [x - w * .3, y - h * .5], [x + w * .1, y - h * .55], [x + w / 2, y - h * .05], [x + w * .28, y + h * .5], [x - w * .2, y + h * .45]], true, .5); ctx.fillStyle = c; ctx.fill(p); return p; }

module.exports = { canvas, grain, texture, cloud, streak, hills, palm, tree, banana, grass, bush, planks, zinc, lampPost, pole, wires, stars, moon, kampungHouse, jar, hen, puddle };
