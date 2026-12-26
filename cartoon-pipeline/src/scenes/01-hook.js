'use strict';
// Babak 1: cangkuk (hook) — hentian bas, malam ribut + kad tajuk
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), H = require('../heads'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, light, lin, rad, glow, line, spline, circ, poly, rrect, cel, Path2D } = U; const { at, W, H: HH } = S; const { shot, WD, D: len, talk } = D; const { face, carry, road, finish } = K;

const AX = -205, HX = 215; // where they stand
const both = (t, o) => c => {
  at(c, HX, 0, -1, q => B.man(q, { ...K.haris(t), aN: { to: [150, -318 + D.breath(t, 5, .6)], bend: 1, ang: -.12 }, hN: 'hold', fN: [-20, 0, 0], fF: [24, 0, 0], e: face(t, 3, { smile: .35, eye: .82, brow: -.15, open: talk('L01', t), ...o.eh }), propN: (x, A) => Q.envelope(x, A.hN[0] + 20, A.hN[1] - 12, 1.05, -.12) }, B.LOOK.haris));
  at(c, AX + noise(t * 9, 2) * .9, 0, 1, q => B.woman(q, { ...carry(t, { wet: 1 }), breath: 0, sway: Math.sin(t * 2.1) * 5 - 8, tilt: D.sway(t, 6), e: face(t, 1, { sad: 1, smile: -.45, tear: .75, eye: 1.02, gx: .3, ...o.ea }) }, { ...B.WLOOK.aisyah, wet: 1 }));
};
const SH = [[AX + 10, 4, 130, .5], [HX, 4, 130, .5]];
const CAR = (t, o = {}) => ({ x: 806, face: -1, lamp: .9 + noise(t * 6, 8) * .05, cabin: .5, ...o });

shot('s1a', { lines: [['L01', .55]], dur: () => .55 + WD('L01', 3) - .06, sfx: [['thunder', .02, 1], ['carIdle', 0, .5]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const k = E.outQ(clamp(u / T0.dur)), cam = D.hand(D.cam({ x: 5, y: -385, z: 1.36 }, { x: 5, y: -405, z: 1.5 }, k), t);
  road(ctx, cv, cam, t, { flash: S.flash(u, .0, .3), car: CAR(t), shadow: SH }, both(t, {})); finish(ctx, t);
});

shot('s1b', { dur: () => len('L01') - WD('L01', 3) + .06 + .3, bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 172, y: -462, z: 2.5 }, { x: 178, y: -468, z: 2.72 }, u / T0.dur), t);
  road(ctx, cv, cam, t, { car: CAR(t), shadow: SH, night: { warm: 1 } }, both(t, { eh: { smile: lerp(.3, .75, seg(u, 1.2, 2.6)), eye: .74 } })); finish(ctx, t);
});

shot('s1c', { lines: [['L02', .25]], tail: .45, sfx: T0 => [['heartbeat', 0, .8, { d: T0.dur + 3 }]], bed: 'stormDim' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -124, y: -372, z: 3.0 }, { x: -116, y: -374, z: 3.4 }, E.s(u / T0.dur)), t, .7);
  road(ctx, cv, cam, t, { shadow: SH, rainW: .7, night: { warm: 1 } }, both(t, { ea: { gx: 0, gy: .9, eye: .8 } }));
  // "saya" written by hand with an arrow to the sick child
  const s = D.said('L02', t, 4); if (s > -.05) { const p = seg(s, 0, .28, E.back), a = seg(s, -.05, .12), q = S.toScreen(cam, -92, -408); ctx.save(); ctx.translate(805, 640); ctx.rotate(-.1); ctx.scale(p, p); S.label(ctx, 'saya', 0, 0, 132, '#ffe9a6', a, { font: 'Brush', stroke: 20 }); ctx.restore();
    const g = seg(s, .14, .5), A = new Path2D(), pt = [[830, 720], [838, 790], [790, 832], [q[0] + 105, q[1] + 34]], n = 24; for (let i = 0; i <= n * g; i++) { const w = i / n, m = 1 - w, x = m * m * m * pt[0][0] + 3 * m * m * w * pt[1][0] + 3 * m * w * w * pt[2][0] + w * w * w * pt[3][0], y = m * m * m * pt[0][1] + 3 * m * m * w * pt[1][1] + 3 * m * w * w * pt[2][1] + w * w * w * pt[3][1]; A[i ? 'lineTo' : 'moveTo'](x, y); }
    if (g >= 1) { const [x, y] = pt[3]; A.moveTo(x + 34, y - 26); A.lineTo(x, y); A.lineTo(x + 38, y + 18); } ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(12,8,24,.85)'; ctx.lineWidth = 20; ctx.stroke(A); ctx.strokeStyle = '#ffe9a6'; ctx.lineWidth = 9; ctx.stroke(A); ctx.restore(); }
  finish(ctx, t, { v: .8 });
});

shot('s1d', { lines: [['L03', .2]], tail: .35, sfx: T0 => [['thunder', T0.dur - .28, .9]], bed: 'stormDim' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -176, y: -486, z: 3.1 }, { x: -178, y: -480, z: 3.7 }, E.s(u / T0.dur)), t, .7), dr = clamp((u - .5) / 1.7);
  road(ctx, cv, cam, t, { shadow: SH, rainW: .7, flash: S.flash(u, T0.dur - .22) * .9 }, both(t, { ea: { gx: lerp(.8, .5, seg(u, .8, 1.6)), gy: lerp(-.1, .75, seg(u, .9, 1.7)), eye: lerp(1.05, .55, seg(u, .9, 2.4)), tear: 1, drops: u > .5 ? [dr, clamp((u - 1.9) / 1.7)] : [], smile: -.6, open: .06 + .05 * Math.max(0, noise(t * 7, 3)) } })); finish(ctx, t, { v: .85 });
});

// ---- title card: one wrapped packet of rice under a warm light
shot('title', { dur: 2.75, tr: { white: .3 }, sfx: [['titleHit', .05, 1]], bed: 'title' }, (ctx, u, T0, t) => {
  ctx.fillStyle = rad(ctx, 540, 900, 1150, [0, '#5b2f1d'], [.45, '#2a1420'], [1, '#0b0714']); ctx.fillRect(0, 0, W, HH); glow(ctx, 540, 860, 640, '#ffb457', .5 + .04 * Math.sin(t * 5)); const z = 1 + u * .02; ctx.save(); ctx.translate(540, 900); ctx.scale(z, z); ctx.translate(-540, -900);
  ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fill(circ(540, 1165, 350, 40)); ctx.save(); ctx.translate(540, 1030); const p = seg(u, .02, .4, E.back); ctx.scale(p, p); Q.nasi(ctx, 0, 0, 4.7); ctx.restore();
  for (let i = 0; i < 3; i++) { const q = new Path2D(), x0 = 455 + i * 85; for (let y = 0; y <= 160; y += 10) { const x = x0 + Math.sin(y * .03 + t * 2.2 + i * 2) * (8 + y * .08); q[y ? 'lineTo' : 'moveTo'](x, 850 - y); } ctx.strokeStyle = lin(ctx, 0, 850, 0, 690, [0, 'rgba(255,240,215,0)'], [.3, 'rgba(255,240,215,.34)'], [1, 'rgba(255,240,215,0)']); ctx.lineWidth = 17; ctx.lineCap = 'round'; ctx.stroke(q); }
  const a1 = seg(u, .12, .42), a2 = seg(u, .28, .58), a3 = seg(u, .75, 1.1); S.label(ctx, '“Abang', 540, 400 + (1 - a1) * 30, 176, '#ffe7b0', a1, { font: 'Brush', stroke: 24 }); S.label(ctx, 'dah makan”', 540, 562 + (1 - a2) * 30, 176, '#ffe7b0', a2, { font: 'Brush', stroke: 24 });
  S.label(ctx, 'Kisah seorang isteri yang diuji', 540, 1310, 56, '#ffffff', a3, { font: 'NunitoXBI', stroke: 8 }); ctx.restore(); S.particles(ctx, t, 26, '#ffd89a', { r: 3, v: 26, sd: 4 }); finish(ctx, t, { v: .7 }); S.fade(ctx, seg(u, T0.dur - .28, T0.dur));
});
