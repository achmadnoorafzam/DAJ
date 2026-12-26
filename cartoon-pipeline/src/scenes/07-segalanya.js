'use strict';
// Babak 7: "suami saya beri segalanya" — dan Haris tinggal seorang diri dalam hujan
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), H = require('../heads'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, line, circ, spline, rrect, cel, lin, rad, glow, Path2D } = U; const { at, W, H: HH, inCam, toScreen } = S; const { shot, WD, D: len, talk, said } = D; const { face, carry, road, finish } = K;
const RUN = { ...B.LOOK.rahim, wet: 1, shoe: 'bare', cut: 1, ho: { wet: 1 } }, WIFE = { ...B.WLOOK.aisyah, wet: 1 };
const lampKey = cam => { const [x, y] = toScreen(cam, 797, -330); return { warm: 0, rim: .8, mul: '#a6acd8', keys: [{ x, y, r: 640 * cam.z, c: '#ffcf8a', a: 1 }] }; };
// Haris comes from the left (bus stop side); the family stands under the lamp
const HXX = 470, WX = 748, RX = 900;
const three = (ctx, cv, cam, t, o) => road(ctx, cv, cam, t, { stop: false, rain: .7, rainW: .7, shadow: [[HXX, 4, 130, .5], [WX, 4, 130, .5], [RX, 4, 130, .5]], night: lampKey(cam), front: o.front }, c => {
  if (!o.noHim) at(c, RX, 0, -1, q => B.man(q, { lean: .05, breath: D.breath(t, 2), tilt: D.sway(t, 3), tw: 2, aN: { to: [70, -302], bend: 1, ang: -.3 }, aF: { to: [80, -320], bend: 1 }, hN: 'hold', hF: 'hold', propM: (y, A) => { Q.nasi(y, A.hN[0] + 14, A.hN[1] - 16, .8); Q.medicine(y, A.hN[0] + 44, A.hN[1] + 34, .84, .05); }, e: face(t, 21, { sad: .7, smile: .1, tear: .9, eye: .95, ...o.he }) }, RUN));
  at(c, WX, 0, -1, q => B.woman(q, { ...carry(t, { wet: 1, e: { smile: -.1, cry: 0 } }), sway: Math.sin(t * 2) * 4, tilt: D.sway(t, 6) + (o.wt || 0), lean: o.wl || 0, e: face(t, 1, { sad: .55, brow: -.35, smile: -.15, eye: 1, gx: .4, tear: 1, ...o.she }) }, WIFE));
  if (!o.noRich) at(c, HXX + (o.hx || 0), 0, 1, q => B.man(q, { ...K.haris(t, { ur: .05 + (o.droop || 0) * .12, lean: -.03 * (o.droop || 0), tilt: (o.droop || 0) * .1 }), aF: { to: [44, lerp(-338, -300, o.droop || 0)], bend: 1 }, aN: { a: .15, b: .35 }, hN: 'relax', e: face(t, 3, { smile: -.1, eye: .9, brow: 0, ...o.rich }) }, B.LOOK.haris)); });
const g24 = WD('L24', 4);
shot('s7a', { lines: [['L24', .5]], dur: () => .5 + g24 - .12, bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 640, y: -352, z: 1.36 }, { x: 640, y: -362, z: 1.46 }, E.s(u / T0.dur)), t); three(ctx, cv, cam, t, { front: 1, she: { open: talk('L24', t) } }); finish(ctx, t, { v: .7 });
});
shot('s7b', { dur: () => len('L24') - g24 + .12 + .5, sfx: T0 => [['lowHit', T0.dur - .5, .4]], bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 716, y: -446, z: 2.5 }, { x: 722, y: -454, z: 2.85 }, E.s(u / T0.dur)), t, .8), p = said('L24', t, 6); three(ctx, cv, cam, t, { wl: -.02, wt: -.04, he: { gx: .3, eye: 1 }, she: { open: talk('L24', t), smile: lerp(-.1, .3, seg(p, 0, .8)), brow: -.15, drops: [((u * .55) % 1)], eye: 1.02 } }); S.particles(ctx, t, 16, '#ffe2b0', { r: 3, v: 14, sd: 24 }); finish(ctx, t, { v: .7 });
});

// they walk home under one banana leaf; he is left with his big umbrella
shot('s7c', { dur: 3.9, tr: { x: .3 }, sfx: T0 => [['runWet', .2, .3, { d: 3.2, k: 1.9, o: .02 }], ['umbrella', 2.3, .5]], bed: 'hush' }, (ctx, u, T0, t, cv) => {
  const w = B.walk(u * .95, 40, 14), x = 720 + u * 74, cam = D.hand(D.cam({ x: 640, y: -360, z: 1.3 }, { x: 440, y: -360, z: 1.42 }, E.io(clamp((u - .5) / (T0.dur - .9)))), t), dr = seg(u, 1.9, 3.2, E.io);
  road(ctx, cv, cam, t, { stop: false, rain: .9, front: 1, shadow: [[430, 4, 130, .5], [x, 4, 130, .45], [x - 120, 4, 130, .45]], night: { ...lampKey(cam) } }, c => {
    at(c, x + 26, 0, 1, q => B.man(q, { fN: w.fN, fF: w.fF, hy: w.hy, lean: .05, tilt: -.02, tw: 3, aF: { to: [40, -584 + w.hy], bend: 1, ang: -1.5 }, hF: 'fist', aN: { to: [-58, -330], bend: -1, ang: 2.6 }, hN: 'relax', propF: (y, A) => 0, e: face(t, 21, { smile: .5, eye: .9, gx: -.5, sad: .3 }) }, RUN));
    at(c, x - 112, 0, 1, q => B.woman(q, { fN: w.fF, fF: w.fN, hy: w.hy * .8, lean: .03, tilt: .1, sway: w.sw * 5, sk: -w.sw * 7, ...carry(t, { wet: 1, sw: w.sw * 5, e: { smile: .3, cry: 0, sad: .2 } }), e: face(t, 1, { smile: .45, eye: .8, sad: .3, tear: .5 }) }, WIFE));
    c.save(); c.translate(x + 78, -604 + w.hy); c.scale(-1, 1); Q.bananaLeaf(c, 0, 0, .03, 1.02, Math.sin(t * 3 + 1) * 4); c.restore();
    at(c, 430, 0, 1, q => B.man(q, { ...K.haris(t, { umb: 0 }), lean: .03 + dr * .05, neck: dr * .06, tilt: dr * .2, aF: { to: [lerp(44, -30, dr), lerp(-338, -264, dr)], bend: 1, ang: lerp(.3, 1.8, dr) }, hF: 'fist', aN: { a: .1, b: .2 }, hN: 'relax', propF: (y, A) => Q.umbrella(y, A.hF[0], A.hF[1], lerp(.05, -1.98, dr), '#1c1f2e', 1.04, 306), e: face(t, 3, { smile: lerp(-.1, -.5, dr), sad: dr * .9, eye: lerp(.95, .55, dr), gy: dr * .8, tear: dr * .3, wet: dr }) }, { ...B.LOOK.haris, wet: dr > .5, ho: { wet: dr > .5 } })); });
  finish(ctx, t, { v: .75 });
});
