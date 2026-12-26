'use strict';
// Small maths / colour / drawing helpers shared by every scene.
const { createCanvas, Path2D, PathOp, GlobalFonts } = require('@napi-rs/canvas');
const path = require('path');

// Fon terbuka (OFL) terus dari pakej @fontsource - tiada fail fon disimpan dalam repo
for (const [pkg, w, n] of [['nunito', '800-normal', 'NunitoXB'], ['nunito', '900-normal', 'NunitoBlack'], ['nunito', '800-italic', 'NunitoXBI'], ['baloo-2', '700-normal', 'BalooB'], ['baloo-2', '800-normal', 'BalooXB'], ['patrick-hand', '400-normal', 'Hand'], ['caveat-brush', '400-normal', 'Brush']]) {
  const f = path.join(path.dirname(require.resolve(`@fontsource/${pkg}/package.json`)), 'files', `${pkg}-latin-${w}.woff2`); if (!GlobalFonts.registerFromPath(f, n)) throw new Error('fon gagal dimuat: ' + f);
}

const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, t) => a + (b - a) * t;
const inv = (a, b, x) => clamp((x - a) / (b - a));
const E = {
  lin: t => t,
  s: t => t * t * (3 - 2 * t),
  io: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  out: t => 1 - Math.pow(1 - t, 3),
  in: t => t * t * t,
  outQ: t => 1 - (1 - t) * (1 - t),
  inQ: t => t * t,
  back: t => 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2),
  elastic: t => (t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -9 * t) * Math.sin((t * 10 - .75) * TAU / 3) + 1),
};
// progress of t inside [a,b] with easing
const seg = (t, a, b, e = E.s) => e(inv(a, b, t));
// keyframes: kf(t, [t0,v0], [t1,v1], ...) — eased between neighbours
function kf(t, ...k) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    if (t <= k[i][0]) {
      const p = (k[i][2] || E.s)(inv(k[i - 1][0], k[i][0], t));
      return lerp(k[i - 1][1], k[i][1], p);
    }
  }
  return k[k.length - 1][1];
}
// rises over [a, a+fi], stays, falls over [b-fo, b]
const env = (t, a, b, fi = .3, fo = .3) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));

const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return s - Math.floor(s); };
function noise(x, seed = 0) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i + seed * 57.3), hash(i + 1 + seed * 57.3), u) * 2 - 1;
}
function rng(seed) {
  let a = (seed * 2654435761) >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0; let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---- colour ----
function hex(c) {
  if (Array.isArray(c)) return c;
  if (c[0] === '#') {
    let h = c.slice(1);
    if (h.length === 3) h = [...h].map(x => x + x).join('');
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16), h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1];
  }
  const m = c.match(/[\d.]+/g).map(Number);
  return [m[0], m[1], m[2], m[3] === undefined ? 1 : m[3]];
}
const css = a => `rgba(${Math.round(a[0])},${Math.round(a[1])},${Math.round(a[2])},${a[3] === undefined ? 1 : +a[3].toFixed(4)})`;
const mix = (a, b, t) => { a = hex(a); b = hex(b); return css([lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), lerp(a[3], b[3], t)]); };
const alpha = (c, a) => { c = hex(c); return css([c[0], c[1], c[2], c[3] * a]); };
const dark = (c, t) => mix(c, '#1b1026', t);
const light = (c, t) => mix(c, '#fff4e0', t);
// brighten while keeping the hue (for foliage, also in night palettes)
const lift = (c, k) => { c = hex(c); return css([Math.min(255, c[0] * k + 3), Math.min(255, c[1] * k + 3), Math.min(255, c[2] * k + 2), c[3]]); };

// ---- paths ----
const P = d => new Path2D(d);
const M = (a = 1, b = 0, c = 0, d = 1, e = 0, f = 0) => ({ a, b, c, d, e, f });
function xf(p, m) { const q = new Path2D(); q.addPath(p, m); return q; }
const shift = (p, x, y) => xf(p, M(1, 0, 0, 1, x, y));
const minus = (a, b) => new Path2D(a).op(b, PathOp.Difference);
const and = (a, b) => new Path2D(a).op(b, PathOp.Intersect);
const union = (a, b) => new Path2D(a).op(b, PathOp.Union);

// smooth closed / open spline through points (Catmull-Rom → Bézier)
function spline(pts, closed = true, k = .5, into = null) {
  const p = into || new Path2D(), n = pts.length, g = i => (closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]);
  p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), s = k / 3 * 2 * .75;
    p.bezierCurveTo(b[0] + (c[0] - a[0]) * s, b[1] + (c[1] - a[1]) * s, c[0] - (d[0] - b[0]) * s, c[1] - (d[1] - b[1]) * s, c[0], c[1]);
  }
  if (closed) p.closePath();
  return p;
}
// tapered limb a→b→c with radii ra,rb,rc (rounded joints)
function limb(a, b, c, ra, rb, rc) {
  const p = new Path2D();
  const n1 = norm(b, a), n2 = norm(c, b);
  const s = (pt, n, r) => [pt[0] - n[1] * r, pt[1] + n[0] * r];
  const nb = [(n1[0] + n2[0]), (n1[1] + n2[1])], l = Math.hypot(nb[0], nb[1]) || 1; nb[0] /= l; nb[1] /= l;
  const a1 = s(a, n1, ra), a2 = s(a, n1, -ra), b1 = s(b, nb, rb), b2 = s(b, nb, -rb), c1 = s(c, n2, rc), c2 = s(c, n2, -rc);
  const h = (u, v, t) => [lerp(u[0], v[0], t), lerp(u[1], v[1], t)];
  const L1 = Math.hypot(b[0] - a[0], b[1] - a[1]), L2 = Math.hypot(c[0] - b[0], c[1] - b[1]);
  const t1 = L1 * .36, t2 = L2 * .36;
  p.moveTo(...a1);
  p.bezierCurveTo(...h(a1, b1, .4), b1[0] - nb[0] * t1, b1[1] - nb[1] * t1, ...b1);
  p.bezierCurveTo(b1[0] + nb[0] * t2, b1[1] + nb[1] * t2, ...h(b1, c1, .6), ...c1);
  p.arc(c[0], c[1], rc, Math.atan2(c1[1] - c[1], c1[0] - c[0]), Math.atan2(c2[1] - c[1], c2[0] - c[0]), true);
  p.bezierCurveTo(...h(c2, b2, .4), b2[0] + nb[0] * t2, b2[1] + nb[1] * t2, ...b2);
  p.bezierCurveTo(b2[0] - nb[0] * t1, b2[1] - nb[1] * t1, ...h(b2, a2, .6), ...a2);
  p.arc(a[0], a[1], ra, Math.atan2(a2[1] - a[1], a2[0] - a[0]), Math.atan2(a1[1] - a[1], a1[0] - a[0]), true);
  p.closePath();
  return p;
}
function norm(a, b) { const x = a[0] - b[0], y = a[1] - b[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; }
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const rot = (v, r) => [v[0] * Math.cos(r) - v[1] * Math.sin(r), v[0] * Math.sin(r) + v[1] * Math.cos(r)];
const mid = (a, b, t = .5) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
// two-bone IK: returns the middle joint. bend=+1/-1 chooses the side
function ik(a, c, l1, l2, bend) {
  let dx = c[0] - a[0], dy = c[1] - a[1], d = Math.hypot(dx, dy);
  const mx = (l1 + l2) * .999; if (d > mx) { c = [a[0] + dx / d * mx, a[1] + dy / d * mx]; dx = c[0] - a[0]; dy = c[1] - a[1]; d = mx; }
  d = Math.max(d, Math.abs(l1 - l2) + .01);
  const ang = Math.atan2(dy, dx), co = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), an = Math.acos(co) * bend;
  return { m: [a[0] + Math.cos(ang + an) * l1, a[1] + Math.sin(ang + an) * l1], e: c };
}

// ---- painting ----
const INK = '#2b1a24';
// cel shading: base colour + shadow on the side away from the light + ink outline
function cel(ctx, p, base, o = {}) {
  const { sh = dark(base, .28), dx = -6, dy = -5, lw = 3, ink = dark(base, .72), hi = null, hdx = 4, hdy = 4 } = o;
  ctx.fillStyle = base; ctx.fill(p);
  if (sh) { ctx.fillStyle = sh; ctx.fill(minus(p, shift(p, dx, dy))); }
  if (hi) { ctx.fillStyle = hi; ctx.fill(minus(p, shift(p, hdx, hdy))); }
  if (lw) { ctx.strokeStyle = ink; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke(p); }
}
function line(ctx, pts, c, w, k = .5) {
  ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.stroke(pts.length > 2 ? spline(pts, false, k) : (() => { const p = new Path2D(); p.moveTo(...pts[0]); p.lineTo(...pts[1]); return p; })());
}
function lin(ctx, x0, y0, x1, y1, ...st) { const g = ctx.createLinearGradient(x0, y0, x1, y1); st.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
function rad(ctx, x, y, r, ...st) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); st.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
function glow(ctx, x, y, r, c, a = 1, mode = 'lighter') {
  ctx.save(); ctx.globalCompositeOperation = mode; ctx.globalAlpha *= a;
  ctx.fillStyle = rad(ctx, x, y, r, [0, c], [.25, alpha(c, .5)], [.55, alpha(c, .16)], [1, alpha(c, 0)]);
  ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore();
}
const circ = (x, y, r, r2 = r, a = 0) => { const p = new Path2D(); p.ellipse(x, y, r, r2, a, 0, TAU); return p; };
const rrect = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
const poly = (...pts) => { const p = new Path2D(); p.moveTo(...pts[0]); pts.slice(1).forEach(q => p.lineTo(...q)); p.closePath(); return p; };

module.exports = { createCanvas, Path2D, PathOp, TAU, clamp, lerp, inv, E, seg, kf, env, hash, noise, rng, hex, css, mix, alpha, dark, light, lift,
  P, M, xf, shift, minus, and, union, spline, limb, norm, add, rot, mid, ik, INK, cel, line, lin, rad, glow, circ, rrect, poly };
