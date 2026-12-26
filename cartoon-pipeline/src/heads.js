'use strict';
// Heads in pure side profile (facing right). Origin = centre of the skull, ~140 units tall for adults.
// expr: {open, smile, eye, gx, gy, brow, sad, blush, tear(0..1 welling), drops:[p..] , wet, sweat}
const U = require('./util');
const { Path2D, TAU, clamp, lerp, mix, alpha, dark, light, shift, minus, and, spline, line, lin, rad, circ, cel, rrect, poly, INK } = U;

const FACE = {
  man: { fh: [46, -48], br: [56, -20], na: [54, -8], tip: [73, 13], ba: [60, 25], ul: [64, 34], mi: [57, 39], ll: [62, 46], cd: [56, 53], ch: [61, 63], cb: [44, 73], jw: [-15, 50], jaw: 15, nr: 6.5 },
  rich: { fh: [46, -50], br: [56, -22], na: [54, -10], tip: [74, 11], ba: [61, 23], ul: [64, 32], mi: [57, 37], ll: [62, 44], cd: [56, 51], ch: [63, 63], cb: [46, 74], jw: [-15, 51], jaw: 14, nr: 6 },
  woman: { fh: [45, -48], br: [54, -18], na: [51, -5], tip: [65, 12], ba: [57, 21], ul: [62, 31], mi: [56, 36], ll: [60, 43], cd: [53, 49], ch: [54, 59], cb: [40, 68], jw: [-10, 46], jaw: 13, nr: 5 },
  child: { fh: [46, -44], br: [56, -12], na: [54, 3], tip: [62, 15], ba: [56, 21], ul: [59, 29], mi: [53, 33.5], ll: [56, 39], cd: [50, 44], ch: [49, 53], cb: [32, 61], jw: [-18, 40], jaw: 13, nr: 4.6 },
};

function facePath(F, open) {
  const o = open * F.jaw, p = new Path2D(), { fh, br, na, tip, ba, ul, mi, ll, cd, ch, cb, jw } = F;
  p.moveTo(-40, -52);
  p.bezierCurveTo(-10, -78, 34, -72, ...fh);
  p.bezierCurveTo(fh[0] + 8, fh[1] + 11, br[0] + 1, br[1] - 11, ...br);
  p.bezierCurveTo(br[0] - .5, br[1] + 5, na[0] - 1, na[1] - 5, ...na);
  const r = F.nr;
  p.bezierCurveTo(na[0] + 2, na[1] + 8, tip[0] - r * 1.5, tip[1] - r * 1.5, tip[0] - r * .35, tip[1] - r * .75);
  p.bezierCurveTo(tip[0] + r * .75, tip[1] - r * .1, tip[0] + r * .7, tip[1] + r * 1.25, tip[0] - r * .5, tip[1] + r * 1.5);
  p.bezierCurveTo(tip[0] - r * 1.1, tip[1] + r * 1.7, ba[0] + 4, ba[1] - 1, ...ba);
  p.bezierCurveTo(ba[0] - 1, ba[1] + 4, ul[0] - 2, ul[1] - 5, ...ul);
  p.bezierCurveTo(ul[0] + 2, ul[1] + 3, mi[0] + 3, mi[1], ...mi);
  p.lineTo(mi[0] - 1, mi[1] + o);
  p.bezierCurveTo(mi[0] + 3, mi[1] + o, ll[0] + 2, ll[1] + o - 3, ll[0], ll[1] + o);
  p.bezierCurveTo(ll[0] - 2, ll[1] + o + 4, cd[0], cd[1] + o - 3, cd[0], cd[1] + o);
  p.bezierCurveTo(cd[0] + 1, cd[1] + o + 5, ch[0] + 2, ch[1] + o - 6, ch[0], ch[1] + o);
  p.bezierCurveTo(ch[0] - 2, ch[1] + o + 9, cb[0] + 9, cb[1] + o + 1, cb[0], cb[1] + o);
  p.bezierCurveTo(cb[0] - 20, cb[1] + o * .7, jw[0] + 17, jw[1] + 15, ...jw);
  p.bezierCurveTo(jw[0] - 8, jw[1] - 22, -44, 10, -56, -10);
  p.bezierCurveTo(-60, -30, -54, -44, -40, -52);
  p.closePath();
  return p;
}

function eye(ctx, x, y, rx, ry, e, o = {}) {
  const { iris = '#4a2c1d', lash = 0, lid = '#2b1a24', skinSh = '#b9794f', white = '#fffdf8' } = o;
  const op = clamp(e.eye === undefined ? 1 : e.eye, 0, 1.35), sq = e.squint || 0;
  const top = y - ry * op, bot = y + ry * (.86 - sq * .5) * (.35 + .65 * Math.min(1, op));
  const bc = [x - rx * 1.05, y + ry * .22], fc = [x + rx * .92, y + ry * .02];
  const shape = new Path2D();
  shape.moveTo(...bc);
  shape.bezierCurveTo(x - rx * .85, lerp(y, top, .9), x - rx * .2, top, x + rx * .22, top);
  shape.bezierCurveTo(x + rx * .72, top, fc[0], lerp(y, top, .62), ...fc);
  shape.bezierCurveTo(fc[0], lerp(y, bot, .75), x + rx * .5, bot, x + rx * .02, bot);
  shape.bezierCurveTo(x - rx * .55, bot, x - rx * .8, lerp(y, bot, .72), ...bc);
  shape.closePath();
  const lidLine = new Path2D();
  lidLine.moveTo(...bc);
  lidLine.bezierCurveTo(x - rx * .85, lerp(y, top, .9), x - rx * .2, top, x + rx * .22, top);
  lidLine.bezierCurveTo(x + rx * .72, top, fc[0], lerp(y, top, .62), ...fc);
  if (op > .14) {
    ctx.fillStyle = white; ctx.fill(shape);
    ctx.save(); ctx.clip(shape);
    const ix = x + rx * .2 + (e.gx || 0) * rx * .34, iy = y - ry * .02 + (e.gy || 0) * ry * .32, ir = ry * .72;
    const ip = circ(ix, iy, ir * .78, ir);
    ctx.fillStyle = lin(ctx, 0, iy - ir, 0, iy + ir, [0, dark(iris, .55)], [.55, iris], [1, light(iris, .32)]); ctx.fill(ip);
    ctx.fillStyle = '#160d12'; ctx.fill(circ(ix + 1, iy, ir * .4, ir * .52));
    // shadow of the upper lid on the eyeball
    ctx.fillStyle = 'rgba(60,30,50,.28)'; ctx.fill(minus(circ(x, y, rx * 2, ry * 2), shift(shape, 0, ry * .34)));
    const tw = e.tw || 0;
    ctx.fillStyle = 'rgba(255,255,255,.96)';
    ctx.fill(circ(ix + ir * .24, iy - ir * .42 + tw * .8, ir * .27, ir * .31));
    ctx.fill(circ(ix - ir * .26, iy + ir * .4 - tw, ir * .13, ir * .14));
    if (e.tear) { // water line
      const h = ry * (.2 + .5 * e.tear), wy = bot - h;
      ctx.fillStyle = `rgba(214,240,255,${.75 * clamp(e.tear * 1.4)})`;
      const w = new Path2D(); w.moveTo(x - rx * 1.3, wy + tw); w.quadraticCurveTo(x - rx * .3, wy - 2 - tw, x + rx * .3, wy + tw * .6); w.quadraticCurveTo(x + rx * .8, wy + 2 + tw, x + rx * 1.3, wy - tw); w.lineTo(x + rx * 1.3, bot + 4); w.lineTo(x - rx * 1.3, bot + 4); w.closePath(); ctx.fill(w);
      ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.fill(circ(ix - ir * .1, wy + h * .5, ir * .2, ir * .1));
    }
    ctx.restore();
    ctx.strokeStyle = alpha(lid, .55); ctx.lineWidth = 1.6; ctx.lineCap = 'round';
    const lo = new Path2D(); lo.moveTo(fc[0] - 1, lerp(y, bot, .6)); lo.bezierCurveTo(fc[0] - 2, bot, x + rx * .4, bot + .6, x - rx * .1, bot + .4); ctx.stroke(lo);
    ctx.strokeStyle = lid; ctx.lineWidth = lash ? 4.6 : 3.8; ctx.stroke(lidLine);
    if (op < .8) { ctx.strokeStyle = alpha(skinSh, .8); ctx.lineWidth = 2; const c = shift(lidLine, -1, -5); ctx.stroke(c); }
    if (lash) {
      const L = (ax, ay, bx, by, w) => { const q = new Path2D(); q.moveTo(ax, ay); q.quadraticCurveTo(lerp(ax, bx, .6), lerp(ay, by, .25), bx, by); ctx.lineWidth = w; ctx.stroke(q); };
      ctx.strokeStyle = lid;
      L(x + rx * .3, top + .5, x + rx * .75, top - 7 * lash, 2.6);
      L(x + rx * .68, lerp(top, y, .2), x + rx * 1.28, lerp(top, y, .08) - 5 * lash, 2.8);
      L(fc[0] - .5, lerp(top, y, .58), x + rx * 1.55, lerp(top, y, .42) - 2 * lash, 2.4);
      L(bc[0] + 1, bc[1], bc[0] - 5 * lash, bc[1] - 2, 2.6);
    }
  } else {
    const up = (e.smile || 0) > .45 && !e.tear && !(e.cry);
    const cy = y + ry * .3, q = new Path2D();
    q.moveTo(x - rx * 1.05, cy + (up ? 4 : -3)); q.quadraticCurveTo(x, cy + (up ? -ry * .72 : ry * .5), x + rx * .98, cy + (up ? 3 : -4));
    ctx.strokeStyle = lid; ctx.lineWidth = lash ? 4.4 : 3.8; ctx.lineCap = 'round'; ctx.stroke(q);
    if (lash) {
      ctx.lineWidth = 2.6;
      for (const [a, b, c, d] of up ? [[.98, 3, 1.4, -1], [.7, -1, 1.15, -7]] : [[.98, -4, 1.45, 1], [.72, 2, 1.2, 8], [.35, 5, .7, 12]]) {
        const l = new Path2D(); l.moveTo(x + rx * a, cy + b); l.lineTo(x + rx * c, cy + d); ctx.stroke(l);
      }
    }
  }
}

function brow(ctx, x, y, w, th, e, c) {
  const r = (e.brow || 0) * -8, s = (e.sad || 0) * 9; // sad>0: inner (front) end up; sad<0: angry
  const a = [x - w * .55, y + r + s * .55], b = [x + w * .02, y - 6 + r - s * .05], d = [x + w * .5, y - 1 + r - s * .8];
  const p = new Path2D();
  p.moveTo(...a); p.quadraticCurveTo(b[0], b[1] - th * .5, d[0], d[1] - th * .55);
  p.quadraticCurveTo(d[0] + th * .55, d[1], d[0] - 1, d[1] + th * .5);
  p.quadraticCurveTo(b[0], b[1] + th * .75, a[0], a[1] + 1.4); p.closePath();
  ctx.fillStyle = c; ctx.fill(p);
}

function mouth(ctx, F, e, o = {}) {
  const { lip = '#a4503f', lipA = 0, inner = '#5b1420', ink = '#5a2a22', len = 22 } = o;
  const op = e.open || 0, d = op * F.jaw, sm = e.smile || 0;
  const cx = F.mi[0] - len * (1 - op * .18) - sm * 2, cy = F.mi[1] + 1.5 - sm * 7 + d * .42;
  if (op > .06) {
    const p = new Path2D();
    p.moveTo(F.mi[0] + 1.5, F.mi[1] - .5);
    p.quadraticCurveTo(lerp(F.mi[0], cx, .5), F.mi[1] - .5 + sm * 2, cx, cy);
    p.quadraticCurveTo(lerp(F.mi[0], cx, .72), F.mi[1] + d + 3.5, F.mi[0] - 1, F.mi[1] + d + .5);
    p.closePath();
    ctx.fillStyle = inner; ctx.fill(p);
    ctx.save(); ctx.clip(p);
    ctx.fillStyle = '#d5636b'; ctx.fill(circ(F.mi[0] - len * .42, F.mi[1] + d + 3, len * .4, 4 + d * .24));
    ctx.fillStyle = '#fffaf0'; const t = new Path2D(); t.moveTo(F.mi[0] + 4, F.mi[1] - 4); t.lineTo(cx, cy - 6); t.lineTo(cx + 5, cy + .5); t.quadraticCurveTo(lerp(F.mi[0], cx, .5), F.mi[1] + 3 + op * 2.2 + sm * 2, F.mi[0] + 2, F.mi[1] + 2.4 + op * 2); t.closePath(); ctx.fill(t);
    ctx.restore();
    ctx.strokeStyle = ink; ctx.lineWidth = 2.4; ctx.lineJoin = 'round'; ctx.stroke(p);
  } else {
    const p = new Path2D(); p.moveTo(F.mi[0] + 1, F.mi[1]); p.quadraticCurveTo(lerp(F.mi[0], cx, .55), F.mi[1] + 1.5 + sm * 3.5, cx, cy);
    ctx.strokeStyle = ink; ctx.lineWidth = 2.8; ctx.lineCap = 'round'; ctx.stroke(p);
  }
  // corner crease
  if (Math.abs(sm) > .25) { const c = new Path2D(); c.moveTo(cx - 3, cy - 4); c.quadraticCurveTo(cx - 5.5, cy, cx - 2.5, cy + 4); ctx.strokeStyle = alpha(ink, .5 * Math.min(1, Math.abs(sm))); ctx.lineWidth = 2; ctx.stroke(c); }
  if (lipA) {
    ctx.fillStyle = alpha(lip, lipA);
    const u = new Path2D(); u.moveTo(F.ul[0] - 1, F.ul[1] - 3.5); u.quadraticCurveTo(F.ul[0] + 2.8, F.ul[1] + 2.5, F.mi[0] + 1, F.mi[1] + .4); u.quadraticCurveTo(F.mi[0] - len * .45, F.mi[1] - .5 + sm * 2, cx + 5, cy - .5); u.quadraticCurveTo(F.ul[0] - len * .5, F.ul[1] - 1, F.ul[0] - 1, F.ul[1] - 3.5); ctx.fill(u);
    const l = new Path2D(); l.moveTo(F.mi[0] - 1, F.mi[1] + d); l.quadraticCurveTo(F.ll[0] + 3, F.ll[1] + d - 1, F.ll[0] - 1, F.ll[1] + d + 3); l.quadraticCurveTo(F.ll[0] - len * .5, F.ll[1] + d + 3.5, cx + 6, cy + d * .4 + 1.5); l.quadraticCurveTo(F.mi[0] - len * .4, F.mi[1] + d + 3, F.mi[0] - 1, F.mi[1] + d); ctx.fill(l);
  }
}

function blush(ctx, x, y, r, a, c = '#ff6f61') { if (a > 0) { ctx.fillStyle = rad(ctx, x, y, r, [0, alpha(c, .55 * a)], [.6, alpha(c, .25 * a)], [1, alpha(c, 0)]); ctx.fill(circ(x, y, r, r * .72)); } }

// tears rolling down the cheek: each drop p∈[0,1]
function tears(ctx, x, y, drops, len = 62) {
  for (const p of drops || []) {
    if (p <= 0 || p >= 1) continue;
    const a = p > .85 ? (1 - p) / .15 : 1, q = p < .15 ? p / .15 : 1;
    const ty = y + len * p * p * .55 + len * p * .45, tx = x - 7 * Math.sin(p * 2.2) + 1.5;
    ctx.strokeStyle = `rgba(226,244,255,${.5 * a})`; ctx.lineWidth = 3.4; ctx.lineCap = 'round';
    const t = new Path2D(); t.moveTo(x, y); t.quadraticCurveTo(x - 6 * Math.sin(p * 1.2), lerp(y, ty, .5), tx, ty); ctx.stroke(t);
    const d = new Path2D(); const r = 4.6 * q; d.moveTo(tx, ty - r * 1.9); d.quadraticCurveTo(tx + r * 1.15, ty, tx, ty + r); d.quadraticCurveTo(tx - r * 1.15, ty, tx, ty - r * 1.9); d.closePath();
    ctx.fillStyle = `rgba(235,249,255,${.95 * a})`; ctx.fill(d); ctx.strokeStyle = `rgba(90,140,190,${.55 * a})`; ctx.lineWidth = 1.2; ctx.stroke(d);
    ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fill(circ(tx - r * .25, ty - r * .1, r * .24, r * .3));
  }
}

function ear(ctx, x, y, s, skin, ink) {
  const p = new Path2D(); p.moveTo(x + 7 * s, y - 10 * s); p.bezierCurveTo(x + 2 * s, y - 20 * s, x - 14 * s, y - 16 * s, x - 11 * s, y - 1 * s); p.bezierCurveTo(x - 9 * s, y + 8 * s, x - 5 * s, y + 17 * s, x + 2 * s, y + 14 * s); p.bezierCurveTo(x + 7 * s, y + 11 * s, x + 5 * s, y + 5 * s, x + 7 * s, y - 10 * s); p.closePath();
  cel(ctx, p, skin, { lw: 2.4, ink, dx: 3, dy: -2 });
  const i = new Path2D(); i.moveTo(x + 1 * s, y - 9 * s); i.bezierCurveTo(x - 8 * s, y - 10 * s, x - 7 * s, y + 1 * s, x - 1 * s, y + 5 * s); ctx.strokeStyle = alpha(ink, .6); ctx.lineWidth = 2; ctx.stroke(i);
}

function skinFace(ctx, F, e, skin, o = {}) {
  const f = facePath(F, e.open || 0), sh = o.sh || mix(skin, '#a03c2e', .26), ink = o.ink || mix(skin, '#3a1518', .78);
  ctx.fillStyle = skin; ctx.fill(f);
  ctx.save(); ctx.clip(f);
  // soft form light: brighter forehead/cheek, darker jaw & back
  ctx.fillStyle = lin(ctx, 60, -50, -30, 60, [0, alpha('#fff2d8', .32)], [.45, alpha('#fff2d8', 0)], [1, alpha(sh, .55)]); ctx.fillRect(-80, -90, 170, 190);
  ctx.fillStyle = alpha(sh, .8); ctx.fill(minus(f, shift(f, 3, -11 - (o.jawSh || 0))));  // under-jaw shadow
  ctx.restore();
  return { f, sh, ink };
}

function noseDetail(ctx, F, ink) {
  const n = new Path2D(); n.moveTo(F.ba[0] + 5, F.ba[1] + .5); n.quadraticCurveTo(F.ba[0] - 2, F.ba[1] - 1, F.ba[0] - 2.5, F.ba[1] - 7); ctx.strokeStyle = alpha(ink, .75); ctx.lineWidth = 2.2; ctx.lineCap = 'round'; ctx.stroke(n);
}

// ------------------------------------------------------------------ characters
function rahim(ctx, e = {}, o = {}) {
  const old = o.old || 0, skin = o.skin || '#c98a5b', F = FACE.man;
  const hair = old ? '#c9c6c4' : '#231a20', hsh = old ? '#9c989b' : '#120c12', hhi = old ? '#ece9e6' : '#4a3a44';
  const { f, sh, ink } = skinFace(ctx, F, e, skin);
  // stubble / moustache
  ctx.save(); ctx.clip(f);
  const od = (e.open || 0) * F.jaw;
  const st = new Path2D(); st.moveTo(62, 28); st.bezierCurveTo(50, 27, 38, 34, 32, 42); st.bezierCurveTo(20, 40, 6, 30, -6, 18); st.lineTo(-22, 44); st.lineTo(20, 90); st.lineTo(80, 90); st.lineTo(70, 40); st.closePath();
  ctx.fillStyle = old ? 'rgba(240,238,236,.55)' : 'rgba(52,34,36,.26)'; ctx.fill(st);
  ctx.restore();
  if (o.wet) wetFace(ctx, f, e);
  ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.stroke(f);
  blush(ctx, 30, 22, 17, (e.blush || 0) + .12);
  if (old) { ctx.strokeStyle = alpha(ink, .45); ctx.lineWidth = 2; for (const [a, b, c, d, g, h] of [[8, -8, 2, -11, -2, -14], [8, -2, 1, -2, -4, -3], [9, 5, 3, 7, -1, 10], [46, -40, 34, -44, 20, -43], [50, -33, 38, -36, 24, -35]]) { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(c, d, g, h); ctx.stroke(q); } }
  mouth(ctx, F, e, { ink: mix(skin, '#3a1518', .8), lip: '#9a4c3d', lipA: .35 });
  // moustache
  const mu = new Path2D(); mu.moveTo(66, 31); mu.quadraticCurveTo(60, 25, 50, 29); mu.quadraticCurveTo(40, 32 - (e.smile || 0) * 3, 36, 39 - (e.smile || 0) * 5); mu.quadraticCurveTo(48, 35, 64, 35.5); mu.closePath(); ctx.fillStyle = old ? hair : alpha(hair, .82); ctx.fill(mu);
  noseDetail(ctx, F, ink);
  if (e.eye !== undefined && e.eye < .5) { }
  // bags under the eyes (tired)
  ctx.strokeStyle = alpha(sh, .95); ctx.lineWidth = 2.4; const bg = new Path2D(); bg.moveTo(24, 16); bg.quadraticCurveTo(33, 21, 43, 15); ctx.stroke(bg);
  eye(ctx, 35, -2, 11, 14.5, e, { iris: '#54311d', skinSh: sh });
  brow(ctx, 36, -25, 34, 8.5, e, old ? '#b9b5b4' : hair);
  ear(ctx, -13, 5, 1.08, skin, ink);
  // hair
  ctx.save(); if (o.kopiah) ctx.clip(poly([-100, -60], [8, -60], [12, 60], [-100, 60])); if (o.helmet) ctx.clip(poly([-100, -44], [22, -44], [22, 60], [-100, 60]));
  const h = new Path2D();
  h.moveTo(42, -46); h.bezierCurveTo(52, -52, 60, -50, 63, -43); h.bezierCurveTo(63, -60, 52, -70, 44, -72);
  h.bezierCurveTo(48, -78, 44, -84, 38, -86); h.bezierCurveTo(32, -82, 26, -84, 18, -86); h.bezierCurveTo(2, -92, -30, -90, -48, -72);
  h.bezierCurveTo(-68, -54, -72, -24, -64, 0); h.bezierCurveTo(-62, 16, -54, 28, -44, 34); h.bezierCurveTo(-36, 30, -30, 22, -27, 12);
  h.bezierCurveTo(-27, 0, -24, -12, -12, -14); h.bezierCurveTo(-4, -15, 0, -8, 2, 6); h.bezierCurveTo(8, -2, 10, -14, 10, -26);
  h.bezierCurveTo(20, -30, 26, -38, 28, -46); h.bezierCurveTo(32, -42, 37, -42, 42, -46); h.closePath();
  cel(ctx, h, hair, { sh: hsh, dx: 5, dy: -6, lw: 3, ink: old ? '#6f6a70' : '#0d080c' });
  ctx.strokeStyle = alpha(hhi, .9); ctx.lineWidth = 3.2; ctx.lineCap = 'round';
  for (const [a, b, c, d, g, i] of [[-40, -66, -20, -80, 6, -79], [-54, -44, -46, -62, -32, -68], [18, -76, 30, -76, 40, -68]]) { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(c, d, g, i); ctx.stroke(q); }
  ctx.restore();
  if (o.wet) wetHair(ctx, [[46, -46, 52, -28], [30, -46, 30, -30], [58, -46, 62, -32]], hair);
  if (o.helmet) helmet(ctx);
  if (o.kopiah) kopiah(ctx);
  tears(ctx, 34, 13, e.drops, 60); sweat(ctx, e, o);
}

function helmet(ctx) {
  const h = new Path2D(); h.moveTo(-66, -28); h.bezierCurveTo(-72, -96, 46, -112, 58, -36); h.lineTo(58, -30); h.closePath();
  cel(ctx, h, '#f2b632', { sh: '#c9861f', dx: 8, dy: -4, lw: 3, ink: '#5e3a10', hi: '#ffd76a', hdx: -6, hdy: 8 });
  const b = new Path2D(); b.moveTo(-72, -34); b.bezierCurveTo(-30, -26, 40, -28, 60, -38); b.bezierCurveTo(74, -40, 88, -32, 86, -26); b.bezierCurveTo(60, -20, -30, -14, -72, -22); b.closePath();
  cel(ctx, b, '#e9a728', { sh: '#b8761a', dx: 0, dy: -4, lw: 3, ink: '#5e3a10' });
  ctx.strokeStyle = 'rgba(94,58,16,.5)'; ctx.lineWidth = 3; const r = new Path2D(); r.moveTo(-14, -92); r.bezierCurveTo(-6, -70, -6, -50, -8, -30); ctx.stroke(r);
}
function kopiah(ctx) {
  const k = new Path2D(); k.moveTo(-68, -26); k.bezierCurveTo(-74, -60, -66, -84, -58, -92); k.bezierCurveTo(-30, -104, 24, -106, 44, -96); k.bezierCurveTo(52, -80, 58, -60, 58, -42); k.bezierCurveTo(20, -34, -30, -26, -68, -26); k.closePath();
  cel(ctx, k, '#2a2438', { sh: '#181326', dx: 6, dy: -5, lw: 3, ink: '#0c0814', hi: '#453c5c', hdx: -4, hdy: 5 });
}

function rich(ctx, e = {}, o = {}) {
  const skin = o.skin || '#e3b48c', F = FACE.rich, hair = '#17141d', hhi = '#4d4a63';
  const { f, sh, ink } = skinFace(ctx, F, e, skin);
  if (o.wet) wetFace(ctx, f, e);
  const od = (e.open || 0) * F.jaw;
  // trimmed beard
  ctx.save(); ctx.clip(f);
  const b = new Path2D(); b.moveTo(0, 6); b.bezierCurveTo(4, 26, 14, 40, 28, 48 + od * .4); b.bezierCurveTo(38, 52 + od, 48, 50 + od, 56, 50 + od); b.lineTo(80, 60 + od); b.lineTo(60, 96); b.lineTo(-30, 80); b.lineTo(-24, 6); b.closePath();
  ctx.fillStyle = 'rgba(28,20,28,.88)'; ctx.fill(b); ctx.restore();
  ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.stroke(f);
  blush(ctx, 32, 18, 14, (e.blush || 0));
  mouth(ctx, F, e, { ink: '#4a1c1c', lip: '#a65a4a', lipA: .4, len: 23 });
  const mu = new Path2D(); mu.moveTo(66, 28); mu.quadraticCurveTo(60, 23, 50, 27); mu.quadraticCurveTo(39, 31 - (e.smile || 0) * 3, 33, 44 - (e.smile || 0) * 4 + od * .4); mu.quadraticCurveTo(44, 35, 64, 33); mu.closePath(); ctx.fillStyle = '#1c141c'; ctx.fill(mu);
  noseDetail(ctx, F, ink);
  if (!o.shades) { eye(ctx, 35, -4, 10.5, 11.5, e, { iris: '#3b3a3f', skinSh: sh }); }
  brow(ctx, 36, -24, 36, 9, e, hair);
  ear(ctx, -12, 4, 1.02, skin, ink);
  const h = new Path2D();
  h.moveTo(38, -46); h.bezierCurveTo(46, -56, 60, -62, 64, -74); h.bezierCurveTo(58, -92, 30, -102, 4, -98); h.bezierCurveTo(-28, -96, -60, -80, -70, -46);
  h.bezierCurveTo(-78, -20, -70, 14, -52, 34); h.bezierCurveTo(-42, 34, -30, 26, -26, 10); h.bezierCurveTo(-26, -4, -22, -13, -10, -13); h.bezierCurveTo(-2, -13, 0, -2, 2, 14);
  h.bezierCurveTo(8, 4, 12, -12, 12, -26); h.bezierCurveTo(20, -30, 32, -38, 38, -46); h.closePath();
  cel(ctx, h, hair, { sh: '#0a080e', dx: 5, dy: -7, lw: 3, ink: '#07050a' });
  ctx.lineCap = 'round';
  for (const [a, b2, c, d, g, i, w, al] of [[54, -72, 20, -92, -36, -70, 4, .9], [46, -62, 14, -78, -48, -48, 3, .55], [52, -80, 26, -96, -14, -88, 2.6, .6], [36, -52, 6, -62, -52, -26, 2.4, .4]]) { ctx.strokeStyle = alpha(hhi, al); ctx.lineWidth = w; const q = new Path2D(); q.moveTo(a, b2); q.quadraticCurveTo(c, d, g, i); ctx.stroke(q); }
  if (o.shades) {
    const g = new Path2D(); g.moveTo(20, -16); g.bezierCurveTo(30, -20, 48, -20, 60, -15); g.bezierCurveTo(62, -2, 56, 10, 42, 11); g.bezierCurveTo(28, 11, 21, 0, 20, -16); g.closePath();
    ctx.strokeStyle = '#c9a24b'; ctx.lineWidth = 4; const t = new Path2D(); t.moveTo(22, -14); t.lineTo(-10, -8); ctx.stroke(t);
    cel(ctx, g, '#14141c', { sh: '#050509', lw: 3, ink: '#c9a24b' });
    ctx.save(); ctx.clip(g); ctx.fillStyle = lin(ctx, 20, -20, 55, 14, [0, 'rgba(255,220,170,.75)'], [.35, 'rgba(255,170,120,.18)'], [1, 'rgba(120,150,220,.25)']); ctx.fillRect(15, -24, 60, 40);
    ctx.fillStyle = 'rgba(255,255,255,.65)'; ctx.fill(poly([28, -20], [35, -20], [27, 12], [21, 12])); ctx.restore();
  }
  if (o.wet) wetHair(ctx, [[48, -60, 58, -36], [36, -48, 40, -28]], hair);
  tears(ctx, 34, 10, e.drops, 60);
}

function wetFace(ctx, f, e) {
  ctx.save(); ctx.clip(f); ctx.fillStyle = 'rgba(150,190,235,.07)'; ctx.fillRect(-90, -100, 200, 220);
  ctx.strokeStyle = 'rgba(235,247,255,.6)'; ctx.lineWidth = 2.6; ctx.lineCap = 'round';
  const w = e.wt || 0;
  for (let i = 0; i < 5; i++) { const x = [50, 22, 12, 42, 2][i], y0 = -46 + ((i * 37 + w * 40) % 100); const q = new Path2D(); q.moveTo(x, y0); q.quadraticCurveTo(x - 2, y0 + 8, x + 1, y0 + 15); ctx.stroke(q); }
  ctx.restore();
}
function wetHair(ctx, ls, c) { ctx.fillStyle = c; for (const [a, b, d, f] of ls) { const q = new Path2D(); q.moveTo(a - 5, b - 4); q.quadraticCurveTo(a, (b + f) / 2, d, f); q.quadraticCurveTo(a + 8, (b + f) / 2 - 2, a + 6, b - 5); q.closePath(); ctx.fill(q); } }
function sweat(ctx, e) { if (!e.sweat) return; for (const [x, y, k] of [[14, -20, 0], [22, 18, .5], [4, 14, .8]]) { const p = ((e.wt || 0) * .7 + k) % 1; ctx.fillStyle = `rgba(225,243,255,${.9 * e.sweat * Math.sin(p * Math.PI)})`; const d = new Path2D(), yy = y + p * 20; d.moveTo(x, yy - 8); d.quadraticCurveTo(x + 5, yy, x, yy + 4); d.quadraticCurveTo(x - 5, yy, x, yy - 8); ctx.fill(d); } }

// headscarf (tudung) — the drape onto the chest is part of the head group so it follows the nod
function tudung(ctx, f, c, o = {}) {
  const sw = o.sway || 0, lift = o.lift || 0, len = o.len || 1;
  const p = new Path2D();
  // face opening (inner edge), then outer silhouette
  p.moveTo(51, -44);
  p.bezierCurveTo(34, -52, 16, -44, 10, -22); p.bezierCurveTo(4, 4, 8, 34, 22, 52); p.bezierCurveTo(28, 60, 36, 68, 47, 71 + (o.jaw || 0) * .8);
  p.bezierCurveTo(54, 80, 60, 96 * len, 62 + sw * .5, 122 * len);
  p.bezierCurveTo(56 + sw * .6, 150 * len, 20 + sw, 166 * len + lift * -6, -12 + sw * 1.2, 160 * len - lift * 12);
  p.bezierCurveTo(-54 + sw * 1.6, 152 * len - lift * 24, -84 + sw * 2, 122 * len - lift * 34, -82 + sw * 1.8, 92 * len - lift * 26);
  p.bezierCurveTo(-78 + sw, 60, -66, 44, -70, 14); p.bezierCurveTo(-78, -24, -70, -66, -34, -84); p.bezierCurveTo(-2, -98, 42, -90, 53, -58); p.bezierCurveTo(55, -53, 55, -47, 51, -44); p.closePath();
  const sh = o.sh || dark(c, .24), ink = o.ink || dark(c, .68);
  cel(ctx, p, c, { sh, dx: 9, dy: -7, lw: 3, ink, hi: light(c, .22), hdx: -5, hdy: 8 });
  ctx.save(); ctx.clip(p);
  ctx.lineCap = 'round';
  const fold = (pts, w, a, col = sh) => { ctx.strokeStyle = alpha(col, a); ctx.lineWidth = w; ctx.stroke(spline(pts, false)); };
  fold([[48, 72], [20, 84], [-20, 80], [-62, 56]], 7, .75); fold([[50, 80], [26, 104], [-14, 112], [-66 + sw, 92]], 6, .65); fold([[54, 92], [38, 124], [6 + sw, 140], [-40 + sw, 140]], 5, .6);
  fold([[14, -36], [-14, -46], [-44, -34], [-64, -6]], 5, .45); fold([[8, -8], [-16, -8], [-42, 8], [-62, 34]], 5, .45); fold([[14, 34], [-8, 40], [-34, 44], [-64, 48]], 5, .5);
  fold([[40, -78], [10, -86], [-26, -76]], 6, .5, light(c, .4));
  // under-scarf band
  ctx.restore();
  const b = new Path2D(); b.moveTo(52, -46); b.bezierCurveTo(36, -54, 18, -46, 11, -24); b.bezierCurveTo(5, 2, 9, 32, 21, 50); b.bezierCurveTo(16, 30, 14, 4, 19, -18); b.bezierCurveTo(24, -36, 38, -42, 53, -37); b.closePath();
  ctx.fillStyle = o.inner || dark(c, .42); ctx.fill(b);
  // pin
  if (o.pin) { ctx.fillStyle = o.pin; ctx.fill(circ(30, 76, 4)); ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fill(circ(29, 75, 1.4)); }
}

function aisyah(ctx, e = {}, o = {}) {
  const skin = o.skin || '#e8b48a', F = FACE.woman;
  const { f, sh, ink } = skinFace(ctx, F, e, skin, { jawSh: 0 });
  if (o.wet) wetFace(ctx, f, e);
  ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.stroke(f);
  blush(ctx, 34, 22, 16, .45 + (e.blush || 0));
  if (o.old) { ctx.strokeStyle = alpha(ink, .4); ctx.lineWidth = 2; for (const [a, b, c, d, g, h] of [[20, -2, 17, -4, 15, -7], [20, 4, 17, 5, 15, 6], [44, 24, 36, 28, 32, 36]]) { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(c, d, g, h); ctx.stroke(q); } }
  mouth(ctx, F, e, { ink: '#6d2a2a', lip: '#c4574f', lipA: .8, len: 19 });
  noseDetail(ctx, F, ink);
  eye(ctx, 36, -1, 11.5, 15.5, e, { iris: '#5a3420', lash: 1, skinSh: sh });
  brow(ctx, 37, -25, 29, 5.6, e, o.old ? '#8d8587' : '#3a2320');
  tudung(ctx, f, o.scarf || '#c9697f', { sway: o.sway, lift: o.lift, jaw: (e.open || 0) * F.jaw, len: o.len, pin: o.pin, inner: o.inner });
  if (o.old) { ctx.strokeStyle = '#7c5a3a'; ctx.lineWidth = 3; ctx.stroke(circ(37, 1, 17, 17)); const t = new Path2D(); t.moveTo(20, -1); t.lineTo(9, -2); ctx.stroke(t); ctx.fillStyle = 'rgba(255,255,255,.14)'; ctx.fill(circ(37, 1, 16)); }
  tears(ctx, 35, 14, e.drops, 58);
}

function alya(ctx, e = {}, o = {}) {
  const skin = o.skin || '#eab98f', F = FACE.child, hair = '#2a1c22', sw = o.sway || 0;
  // far pigtail
  const tail = (x, y, s, k) => {
    const p = new Path2D(); p.moveTo(x, y); p.bezierCurveTo(x - 22, y - 8, x - 44 + sw * k, y + 12, x - 40 + sw * 1.4 * k, y + 44); p.bezierCurveTo(x - 38 + sw * 1.6 * k, y + 60, x - 26 + sw * 1.7 * k, y + 66, x - 20 + sw * 1.8 * k, y + 72); p.bezierCurveTo(x - 14 + sw * k, y + 56, x - 6 + sw * .6 * k, y + 30, x + 6, y + 8); p.closePath();
    cel(ctx, p, hair, { sh: '#160e13', dx: 4, dy: -4, lw: 3, ink: '#0d080b' });
    ctx.strokeStyle = alpha('#5b4450', .9); ctx.lineWidth = 2.6; const q = new Path2D(); q.moveTo(x - 12, y + 4); q.bezierCurveTo(x - 28, y + 10, x - 32 + sw * k, y + 28, x - 30 + sw * 1.4 * k, y + 46); ctx.stroke(q);
  };
  const { f, sh, ink } = skinFace(ctx, F, e, skin);
  if (o.wet) wetFace(ctx, f, e);
  ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.stroke(f);
  blush(ctx, 32, 26, 18, .6 + (e.blush || 0));
  if (e.fever) { blush(ctx, 34, 8, 34, e.fever * .7, '#ff4a3d'); }
  mouth(ctx, F, e, { ink: '#6d2a2a', lip: '#cc6258', lipA: .55, len: 16 });
  noseDetail(ctx, F, ink);
  eye(ctx, 35, 4, 13, 17.5, e, { iris: '#4d2d1c', lash: .8, skinSh: sh });
  brow(ctx, 37, -22, 25, 5.4, e, '#3a2422');
  ear(ctx, -16, 12, .95, skin, ink);
  const h = new Path2D();
  h.moveTo(58, -34); h.bezierCurveTo(56, -64, 40, -84, 0, -86); h.bezierCurveTo(-46, -86, -76, -54, -72, -12); h.bezierCurveTo(-70, 10, -58, 26, -40, 34); h.bezierCurveTo(-34, 28, -30, 18, -29, 8); h.bezierCurveTo(-28, -4, -20, -8, -12, -8); h.bezierCurveTo(-4, -8, 0, 0, 0, 12); h.bezierCurveTo(8, 2, 10, -12, 12, -20);
  h.bezierCurveTo(16, -24, 18, -26, 20, -32); h.bezierCurveTo(24, -26, 28, -24, 32, -23); h.bezierCurveTo(34, -28, 36, -30, 38, -34); h.bezierCurveTo(44, -28, 52, -26, 60, -25); h.closePath();
  cel(ctx, h, hair, { sh: '#160e13', dx: 5, dy: -6, lw: 3, ink: '#0d080b' });
  ctx.strokeStyle = alpha('#6b5060', .95); ctx.lineWidth = 3.4; ctx.lineCap = 'round'; for (const [a, b, c, d, g, i] of [[-52, -44, -34, -72, 4, -74], [-42, -36, -28, -56, -4, -60]]) { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(c, d, g, i); ctx.stroke(q); }
  if (!o.noTail) {
    tail(-56, -20, 1, 1);
    const r = o.ribbon || '#ef5d60'; ctx.save(); ctx.translate(-56, -18); ctx.rotate(-.5);
    for (const s of [-1, 1]) { const b = new Path2D(); b.moveTo(0, 0); b.bezierCurveTo(6, 12 * s, 22, 16 * s, 20, 4 * s); b.bezierCurveTo(20, 0, 8, -1 * s, 0, 0); ctx.save(); ctx.rotate(s * .9 + .4); cel(ctx, b, r, { lw: 2.4, dx: 2, dy: -2 }); ctx.restore(); }
    cel(ctx, circ(0, 0, 5.5), light(r, .15), { lw: 2.2, dx: 1, dy: -1 }); ctx.restore();
  }
  tears(ctx, 34, 20, e.drops, 46);
}

module.exports = { rahim, rich, aisyah, alya, tudung, facePath, FACE, eye, brow, mouth, skinFace, blush, tears };
