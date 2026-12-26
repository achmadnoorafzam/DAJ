'use strict';
// Babak 5: malam ribut — anak demam panas, tawaran terakhir
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), H = require('../heads'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, line, circ, spline, rrect, cel, lin, rad, glow, Path2D } = U; const { at, W, H: HH, inCam, toScreen } = S; const { shot, WD, D: len, talk, said } = D; const { face, carry, road, finish, NIGHT } = K;

// oil lamp on the floor
const pelita = (c, x, y, t) => { const f = 1 + noise(t * 9, 2) * .12; cel(c, spline([[x - 20, y], [x - 24, y - 16], [x - 10, y - 30], [x + 10, y - 30], [x + 24, y - 16], [x + 20, y]], true, .4), '#8a6a3a', { lw: 2.6, ink: '#3a2816' }); c.fillStyle = '#ffd36b'; const q = new Path2D(); q.moveTo(x - 7, y - 32); q.quadraticCurveTo(x - 9, y - 50, x + noise(t * 6, 5) * 5, y - 66 * f); q.quadraticCurveTo(x + 10, y - 48, x + 7, y - 32); q.closePath(); c.fill(q); };
const bucket = (c, x, y) => { cel(c, U.poly([x - 34, y - 52], [x + 34, y - 52], [x + 26, y], [x - 26, y]), '#5b7ea8', { lw: 3, ink: '#24334d' }); c.fillStyle = '#a9c8e8'; c.fill(circ(x, y - 52, 33, 7)); };
const drip = (ctx, cam, x, y, t, sd) => inCam(ctx, cam, c => { const p = (t * .9 + sd) % 1, yy = lerp(-980, y, p * p); c.fillStyle = 'rgba(205,225,255,.9)'; c.fill(circ(x, yy, 4, 11)); const k = (t * .9 + sd + .02) % 1; if (k < .3) { c.strokeStyle = `rgba(215,232,255,${(1 - k / .3) * .8})`; c.lineWidth = 2.4; const e = new Path2D(); e.ellipse(x, y, 8 + k * 70, 2 + k * 15, 0, 0, TAU); c.stroke(e); } });
const clock = (c, x, y, r, h) => { cel(c, circ(x, y, r), '#f3ead8', { lw: 5, ink: '#4a2f22', sh: '#cbbca0' }); for (let i = 0; i < 12; i++) { const a = i * TAU / 12; line(c, [[x + Math.sin(a) * r * .74, y - Math.cos(a) * r * .74], [x + Math.sin(a) * r * .86, y - Math.cos(a) * r * .86]], '#5b4a48', 3.4); } const a = h * TAU / 12, b = h * TAU; line(c, [[x, y], [x + Math.sin(a) * r * .46, y - Math.cos(a) * r * .46]], '#33201a', 6); line(c, [[x, y], [x + Math.sin(b) * r * .7, y - Math.cos(b) * r * .7]], '#33201a', 3.6); c.fillStyle = '#b8342e'; c.fill(circ(x, y, 5)); };
const LAMP = [-246, 118];
const ROOM = (cam, t) => { const [x, y] = toScreen(cam, LAMP[0], LAMP[1] - 60); return { mul: '#99a0d6', keys: [{ x, y, r: 640 * cam.z, c: '#ffc070', a: .85 + noise(t * 8, 4) * .06 }], rims: [{ dx: 4, dy: 3, c: '#ffb866', a: .6, b: 2 }, { dx: -5, dy: 2, c: '#aebfff', a: .35, b: 2 }] }; };
function room(ctx, cam, t, o, draw, shadow) {
  T.houseInt.back(ctx, cam, t, { storm: 1, flash: o.flash || 0 }); if (o.wall) inCam(ctx, cam, o.wall); S.wash(ctx, '#2a3170', .62, 'multiply'); const [lx, ly] = toScreen(cam, LAMP[0], LAMP[1] - 60); const f = 1 + noise(t * 8, 4) * .08;
  glow(ctx, lx, ly, 900 * cam.z * f, '#ff9a3c', .42); S.actors(ctx, cam, ROOM(cam, t), draw, { shadow }); inCam(ctx, cam, c => pelita(c, LAMP[0], LAMP[1], t)); glow(ctx, lx, ly + 8 * cam.z, 150 * cam.z * f, '#ffd98a', .75);
  drip(ctx, cam, 372, 82, t, .1); inCam(ctx, cam, c => 0); if (o.flash) S.wash(ctx, '#cfdcff', o.flash * .3, 'screen');
}
const g1 = WD('L16', 5), g2 = WD('L16', 9);

shot('s5a', { tr: { black: .35 }, lines: [['L16', .45]], dur: () => .45 + g1 - .02, sfx: T0 => [['thunder', .05, .9]], bed: 'stormIn' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 70, y: -205, z: 1.26 }, { x: 36, y: -176, z: 1.44 }, E.s(u / T0.dur)), t), fl = S.flash(u, .1), wp = Math.sin(t * 3.4) * 7;
  room(ctx, cam, t, { flash: fl, wall: c => clock(c, 30, -690, 54, 9.1) }, c => { bucket(c, 372, 134);
    at(c, 322, 62, -1, q => B.man(q, { fN: [-95, 0, 1.2], fF: [84, 0, 0], hy: 268 - 150, lean: .24, tilt: .14, breath: D.breath(t, 2), aN: { to: [146, -196], bend: 1, ang: .6 }, aF: { to: [150, -186], bend: 1, ang: .6 }, hN: 'open', hF: 'open', e: face(t, 21, { sad: 1, smile: -.45, gy: .7, eye: .95 }) }, { ...B.LOOK.rahimClean, ho: {} }));
    at(c, 52, 60, -1, q => B.woman(q, { sit: 'kneel', hy: 246 - 126, lean: .3, tilt: .12, aN: { to: [132 + wp, -178], bend: 1, ang: .5 }, aF: { to: [96, -196], bend: 1 }, hN: 'open', hF: 'relax', sway: Math.sin(t * 2) * 3, e: face(t, 1, { sad: 1, smile: -.45, gy: .8, eye: .9, tear: .35 }) }, B.WLOOK.aisyah));
    at(c, -82, 104, 1, q => B.lying(q, { eye: 0, fever: 1, blush: 1, sad: 1, cry: 1, smile: -.4, open: .16 + .1 * Math.sin(t * 5), sweat: 1, wt: t }, { t, cloth: 1, nod: Math.sin(t * 2) * .03 })); }, [[322, 66, 130, .4], [30, 66, 130, .4], [110, 108, 300, .4, 24]]); finish(ctx, t, { v: .75 });
});

// he rides into the storm
shot('s5b', { dur: () => g2 - g1, sfx: T0 => [['kapcai', 0, .7, { d: T0.dur + .5 }], ['thunder', .5, .7]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const fl = S.flash(u, .55), cam = D.hand(D.cam({ x: 170, y: -352, z: 1.2 }, { x: 300, y: -352, z: 1.26 }, E.s(u / T0.dur)), t, 1.4), x = lerp(-60, 620, E.inQ(clamp(u / T0.dur)) * .7 + clamp(u / T0.dur) * .3), roll = x / 54;
  T.houseExt.back(ctx, cam, t, { night: true, storm: 1 }); S.wash(ctx, '#33407c', .55, 'multiply'); if (fl) S.wash(ctx, '#cfdcff', fl * .5, 'screen');
  inCam(ctx, cam, c => { c.save(); c.translate(x + 6, 40); Q.kapcai(c, roll, { lamp: 0 }); c.restore(); });
  S.actors(ctx, cam, { mul: '#8f9ed6', rims: [{ dx: -5, dy: 3, c: '#ffe2ae', a: .7, b: 2 }, { dx: 4, dy: 3, c: '#bcd0ff', a: .4, b: 2 }] }, c => { c.save(); c.translate(x, 40 + Math.sin(t * 16) * 1.6); Q.kapcai(c, roll, { lamp: 0 }); Q.rider(c, B, { ...B.LOOK.rahim, wet: 1, ho: { helmet: 1, wet: 1 } }, roll, face(t, 21, { sad: .8, brow: -.4, smile: -.4, eye: .8, squint: .3 }), { t, tw: Math.sin(t * 12) * 12 - 14, tilt: .1 }); c.restore(); }, { shadow: [[x, 44, 190, .5, 16]] });
  inCam(ctx, cam, c => { c.save(); c.globalCompositeOperation = 'lighter'; c.translate(x, 40); c.fillStyle = lin(c, 126, 0, 700, 0, [0, 'rgba(255,226,150,.5)'], [1, 'rgba(255,226,150,0)']); c.fill(U.poly([124, -198], [700, -330], [700, 20], [124, -182])); c.restore(); glow(c, x + 124, -150, 130, '#ffe9a8', .9); for (let i = 0; i < 10; i++) { const p = (t * 2.2 + i / 10) % 1; c.fillStyle = `rgba(214,230,255,${(1 - p) * .6})`; c.fill(circ(x - 130 - p * 120 + hash(i) * 30, 36 - Math.sin(p * Math.PI) * (40 + 50 * hash(i + 2)), 4 + 3 * hash(i))); } });
  S.rain(ctx, t, { n: 1.2, ang: .3 }); S.splashes(ctx, t, toScreen(cam, 0, 20)[1], HH, 36); T.houseExt.front(ctx, cam, t, { night: true }); finish(ctx, t, { v: .75 });
});

// hours pass; nobody comes home
shot('s5c', { dur: () => len('L16') - g2 + .02 + .45, sfx: T0 => [['clockFast', 0, .7, { d: T0.dur }]], bed: 'stormIn' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -20, y: -214, z: 1.3 }, { x: -40, y: -236, z: 1.42 }, E.s(u / T0.dur)), t), h = 9.1 + E.io(clamp(u / (T0.dur * .9))) * 4.1;
  room(ctx, cam, t, { flash: S.flash(u, T0.dur - .5) * .8, wall: c => clock(c, 30, -690, 58, h) }, c => { at(c, 20, 104, 1, q => B.lying(q, { eye: 0, fever: 1, blush: 1, sad: 1, cry: 1, smile: -.4, open: .16 + .1 * Math.sin(t * 5), wt: t }, { t, cloth: 1 }));
    at(c, -70, 26, -1, q => B.woman(q, { lean: .03, tilt: -.03 + D.sway(t, 6), aN: { to: [58, -330], bend: 1, ang: -.7 }, aF: { to: [66, -324], bend: 1, ang: -.7 }, hN: 'fist', hF: 'fist', sway: Math.sin(t * 1.6) * 4, e: face(t, 1, { sad: 1, smile: -.5, gx: .5, gy: -.35, eye: 1.02, tear: .5 }) }, B.WLOOK.aisyah)); }, [[-70, 30, 120, .4], [210, 108, 300, .4, 24]]); finish(ctx, t, { v: .8 });
});

// "Ibu... sejuk..."
shot('s5d', { lines: [['L17', .3]], tail: .5, sfx: [['heartbeat', 0, .5, { d: 2.4 }]], bed: 'stormIn' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -56, y: -32, z: 2.75 }, { x: -62, y: -40, z: 3.1 }, E.s(u / T0.dur)), t, .7), sh = noise(t * 22, 3) * 1.3;
  room(ctx, cam, t, {}, c => { at(c, 44, 60, -1, q => B.woman(q, { sit: 'kneel', hy: 246 - 126, lean: .42, tilt: .2, aN: { to: [142, -136], bend: 1, ang: .7 }, aF: { to: [100, -150], bend: 1 }, hN: 'open', e: face(t, 1, { sad: 1, smile: -.6, gy: .9, eye: .85, tear: 1, drops: [clamp((u - .8) / 1.4)] }) }, B.WLOOK.aisyah));
    c.save(); c.translate(sh, 0); at(c, -82, 104, 1, q => B.lying(q, { eye: .42 * D.blink(t, 5), gx: .6, gy: -.8, fever: 1, blush: 1, sad: 1, smile: -.45, tear: .6, open: talk('L17', t) * .7, wt: t }, { t, nod: .1 + Math.sin(t * 2) * .02 })); c.restore(); }, [[30, 66, 130, .4], [110, 108, 300, .4, 24]]); finish(ctx, t, { v: .85 });
});

// she carries her child out into the rain; headlights find them
const AX = -205, HX = 215;
const CARX = 806;
shot('s5e', { dur: 2.45, sfx: [['runWet', 0, .7, { d: 1.9, k: 3.5, o: .011 }], ['carArrive', .7, .7], ['thunder', .1, .6]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const k = clamp(u / 1.95), x = lerp(-1080, AX, E.outQ(k) * .5 + k * .5), mv = 1 - seg(u, 1.6, 2.05), w = B.walk(u * 1.75, 54, 22), car = E.out(seg(u, .9, 2.35, E.lin)), cx = lerp(2100, CARX, car), cam = D.hand({ x: lerp(-960, 5, E.s(clamp(u / 2.35))), y: -376, z: 1.32 }, t, 2);
  road(ctx, cv, cam, t, { flash: S.flash(u, .12), car: { x: cx, face: -1, roll: -cx / 60, lamp: .95, cabin: .5 }, shadow: [[x + 10, 4, 130, .5]], ang: .28, front: 1, night: { rim: .4 + .5 * car } }, c => at(c, x, 0, 1, q => B.woman(q, { fN: w.fN.map(v => v * mv + 0), fF: w.fF.map((v, i) => v * mv + (i ? 0 : 14 * (1 - mv))), hy: w.hy * mv, lean: .13 * mv, ...carry(t, { wet: 1, sw: w.sw * 8 * mv }), sway: -16 * mv - 5 + w.sw * 4, lift: .3 * mv, sk: w.sw * -8 * mv, e: face(t, 1, { sad: 1, smile: -.4, open: .25 * mv, eye: lerp(.95, .5, seg(u, 1.9, 2.1) * (1 - seg(u, 2.4, 2.7))), tear: .7 }) }, { ...B.WLOOK.aisyah, wet: 1 })));
  finish(ctx, t, { v: .65 });
});

const SH = [[AX + 10, 4, 130, .5], [HX, 4, 130, .5]], CAR = t => ({ x: CARX, face: -1, lamp: .9 + noise(t * 6, 8) * .05, cabin: .5 });
const pair = (t, o) => c => {
  const hx = o.hx || HX;
  at(c, hx, 0, -1, q => B.man(q, { ...K.haris(t, { lean: o.lean || 0 }), aN: { to: o.to || [150, -318], bend: 1, ang: o.ang === undefined ? -.12 : o.ang }, hN: 'hold', fN: [-20, 0, 0], fF: [24, 0, 0], e: face(t, 3, { smile: .3, eye: .8, brow: -.25, ...o.eh }), propN: (x, A) => Q.envelope(x, A.hN[0] + 20, A.hN[1] - 12, 1.05, -.12) }, B.LOOK.haris));
  if (!o.solo) at(c, AX + noise(t * 9, 2) * .9, 0, 1, q => { const k = carry(t, { wet: 1 }); if (o.reach) k.aN = o.reach; B.woman(q, { ...k, lean: o.wl || 0, hN: o.reach ? 'reach' : 'hold', sway: Math.sin(t * 2.1) * 5 - 8, tilt: D.sway(t, 6) + (o.wt || 0), e: face(t, 1, { sad: 1, smile: -.45, tear: .8, eye: 1.02, gx: .3, ...o.ea }) }, { ...B.WLOOK.aisyah, wet: 1 }); });
};
const g18 = WD('L18', 3);
shot('s5f', { lines: [['L18', .3]], dur: () => .3 + g18 - .05, bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 5, y: -404, z: 1.5 }, { x: 5, y: -414, z: 1.6 }, u / T0.dur), t); road(ctx, cv, cam, t, { car: CAR(t), shadow: SH }, pair(t, { to: [70, -300], eh: { open: talk('L18', t), smile: .15 }, ea: { gx: .5, gy: -.1 } })); finish(ctx, t);
});
shot('s5g', { dur: () => len('L18') - g18 + .05 + .3, sfx: [['paper', .1, .6], ['thunder', 1.2, .5]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 128, y: -424, z: 2.15 }, { x: 118, y: -434, z: 2.45 }, E.s(u / T0.dur)), t, .8), g = seg(u, 0, .55, E.io); road(ctx, cv, cam, t, { car: CAR(t), shadow: SH, flash: S.flash(u, 1.25) * .7 }, pair(t, { solo: 1, lean: .06 * g, to: [lerp(84, 158, g), lerp(-300, -338, g)], eh: { open: talk('L18', t), smile: lerp(.2, .6, g), eye: .7, brow: -.45 } })); finish(ctx, t, { v: .7 });
});

// her hand trembles toward the envelope
shot('s5h', { lines: [['L19', .35]], tail: .7, sfx: T0 => [['heartbeat', 0, 1.1, { d: T0.dur }]], bed: 'hush' }, (ctx, u, T0, t, cv) => {
  const p = u / T0.dur, cam = D.hand(D.cam({ x: -78, y: -372, z: 2.35 }, { x: -52, y: -356, z: 2.85 }, E.s(p)), t, .7), r = seg(u, .5, T0.dur * .9, E.s), tr = noise(t * 17, 3) * 2.4;
  road(ctx, cv, cam, t, { shadow: SH, rainW: .55, night: { warm: 1 } }, pair(t, { hx: 160, to: [140, -322], wl: .05 + .05 * r, wt: .08, reach: { to: [lerp(74, 126, r) + tr, lerp(-268, -318, r) + tr * .7], bend: 1, ang: lerp(.1, -.12, r) }, ea: { gx: .5, gy: .75, eye: .82, tear: 1, drops: [clamp((u - .7) / 1.6), clamp((u - 2.1) / 1.5)].filter(d => d > 0), smile: -.55 } }));
  S.wash(ctx, '#101538', .38 + .1 * Math.pow(Math.max(0, Math.sin(u * TAU * .95)), 6), 'multiply'); finish(ctx, t, { v: 1 });
});
