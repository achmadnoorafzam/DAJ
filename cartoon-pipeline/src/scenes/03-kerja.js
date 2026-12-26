'use strict';
// Babak 3: siang di tapak bina, malam di belakang kedai — kasut koyak, kasut baru
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), D = require('../direct'), K = require('../kit');
const { clamp, lerp, E, seg, kf, env, hash, noise, line, circ, lin, rad, glow, Path2D } = U; const { at, W, H: HH, inCam } = S; const { shot, WD, D: len } = D; const { face, finish } = K;
const cut2 = WD('L09', 4), cut3 = WD('L09', 8);

shot('s3a', { lines: [['L09', .3]], dur: () => .3 + cut2 - .07, sfx: T0 => [['hammer', 0, .5, { d: T0.dur }], ['stepHeavy', 0, .6, { d: T0.dur, k: 1.44, o: .583 }]], bed: 'site' }, (ctx, u, T0, t, cv) => {
  const x = -150 + u * 92, cam = D.hand({ x: x + 34, y: -378, z: lerp(1.42, 1.52, u / T0.dur) }, t, 1.3); T.site.back(ctx, cam, t); const w = B.walk(u * .72 + .1, 50, 16);
  S.actors(ctx, cam, { mul: '#ffe9cf', rims: [{ dx: -6, dy: 4, c: '#fff0c4', a: .8, b: 2 }] }, c => at(c, x, 0, 1, q => B.man(q, { ...w, hy: w.hy + 6, lean: .13, tilt: .13 + D.sway(t, 3), neck: -.05, breath: 2 * Math.sin(t * 6), aN: { to: [4, -532 + w.hy], bend: -1, ang: -1.6 }, hN: 'fist', aF: { a: -.25 - w.sw * .3, b: .5 }, hF: 'fist', tw: w.sw * 5, e: face(t, 21, { sweat: 1, sad: .45, smile: -.25, eye: .72, squint: .4, open: .12 + .1 * Math.sin(t * 6) }), propB: (y, A) => Q.cement(y, -50, A.sho[1] - 38, -.08 + w.sw * .015, 1.08) }, { ...B.LOOK.rahim, ho: { helmet: 1 } })), { shadow: [[x, 4, 130, .5]] });
  S.particles(ctx, t, 22, '#ffe2b0', { r: 3, v: 10, sd: 12 }); S.wash(ctx, '#ffdc9a', .16, 'soft-light'); finish(ctx, t, { v: .5 });
});

shot('s3b', { tr: { x: .22 }, dur: () => cut3 - cut2, sfx: T0 => [['scrub', 0, .55, { d: T0.dur }], ['plates', .25, .5]], bed: 'kitchen' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 20, y: -300, z: 1.5 }, { x: 14, y: -304, z: 1.64 }, u / T0.dur), t); T.wash.back(ctx, cam, t); const sc = Math.sin(t * 13), nod = Math.pow(Math.max(0, Math.sin(u * 1.9 - .3)), 3) * .16;
  S.actors(ctx, cam, { mul: '#c3c8ea', keys: [{ x: 640, y: 560, r: 900, c: '#ffe0a0', a: .6 }], rims: [{ dx: -5, dy: 4, c: '#ffe3ae', a: .7, b: 2 }] }, c => {
    at(c, -70, 0, 1, q => { q.fillStyle = '#7b4b35'; q.strokeStyle = '#3a2018'; q.lineWidth = 3; const b = new Path2D(); b.rect(-72, -66, 84, 14); q.fill(b); q.stroke(b); for (const a of [-64, -2]) { const l = new Path2D(); l.rect(a, -52, 12, 52); q.fill(l); q.stroke(l); }
      B.man(q, { hy: 268 - 108, hx: -30, fN: [72, 0, 0], fF: [92, 0, 0], lean: .4, neck: nod * .6, tilt: .1 + nod, aN: { to: [142 + sc * 9, -146], bend: 1, ang: .9 }, aF: { to: [156 - sc * 6, -140], bend: 1, ang: .8 }, hN: 'fist', hF: 'hold', tw: sc * 2, propF: (y, A) => { y.save(); y.translate(A.hF[0] + 12, A.hF[1] + 4); y.rotate(-.5 + sc * .05); T.plate(y, 0, 0, 46); y.restore(); }, e: face(t, 21, { sad: .6, smile: -.3, eye: lerp(.62, .22, clamp(nod * 8)), gy: .8, sweat: .5 }) }, { ...B.LOOK.rahim, ho: {} }); });
    at(c, 96, 0, 1, q => T.wash.tub(q, t)); }, { shadow: [[-90, 4, 140, .45], [96, 4, 120, .45]] });
  S.particles(ctx, t, 14, '#dff0ff', { r: 6, v: 34, y0: 700, y1: 1360, sd: 6 }); finish(ctx, t, { v: .7 });
});

shot('s3c', { tr: { x: .22 }, dur: () => len('L09') - cut3 + .07 + .5, sfx: T0 => [['hop', T0.dur * .52, .45], ['hop', T0.dur * .52 + .42, .45], ['hop', T0.dur * .52 + .84, .45], ['sparkle', T0.dur * .5, .5]], bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const pan = seg(D.said('L09', t, 10), -.25, .7, E.io), cam = D.hand({ x: lerp(-54, 62, pan), y: lerp(-74, -92, pan), z: lerp(4.1, 3.5, pan) }, t, .8); T.houseExt.back(ctx, cam, t, {});
  const hp = u > T0.dur * .42 ? Math.abs(Math.sin((u - T0.dur * .42) * 7.4)) * 26 : 0, tap = Math.max(0, Math.sin(t * 6)) * .1 * (1 - pan);
  S.actors(ctx, cam, { mul: '#ffdcc0', rims: [{ dx: -6, dy: 4, c: '#ffcf8e', a: .7, b: 2 }] }, c => {
    at(c, -56, 0, 1, q => B.man(q, { fN: [-20, 0, -tap], fF: [26, 0, 0], aN: { a: .1, b: .2 }, e: {} }, B.LOOK.rahim));
    c.save(); c.translate(0, -hp); at(c, 84, 0, 1, q => B.kid(q, { fN: [-9, 0, -.12 * (hp > 4)], fF: [12, 0, -.12 * (hp > 4)], aN: { a: -.9, b: -.2 }, aF: { a: .9, b: .2 }, sk: Math.sin(t * 14) * 5 * (hp > 2), sway: -hp * .4, e: face(t, 31, { smile: 1, gy: .8 }) }, { ...B.KLOOK.alya, shoe: 'school', sock: 1 })); c.restore(); }, { shadow: [[-56, 2, 90, .5, 9], [84, 2, 46 - hp * .5, .45, 6]] });
  if (pan > .3) { const q = S.toScreen(cam, 84, -30 - hp); for (let i = 0; i < 7; i++) { const a = hash(i) * 6.28, r = 110 + hash(i + 9) * 120, k = Math.max(0, Math.sin(t * 5 + i * 1.7)); Q.sparkle(ctx, q[0] + Math.cos(a) * r, q[1] - 10 + Math.sin(a) * r * .62, 26 + 22 * hash(i + 3), k * pan, '#fff3c0'); } }
  finish(ctx, t, { v: .55 });
});
