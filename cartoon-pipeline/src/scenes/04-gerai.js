'use strict';
// Babak 4: Haris datang ke gerai — hari pertama, esok, lusa
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, line, circ, lin, rad, glow, Path2D } = U; const { at, W, H: HH, inCam } = S; const { shot, WD, D: len, talk } = D; const { face, finish } = K;
const LD = { day: { mul: '#fff6ea', rims: [{ dx: -5, dy: 4, c: '#fffbe0', a: .6, b: 2 }] }, day2: { mul: '#fff0dc', rims: [{ dx: -5, dy: 4, c: '#fff2c8', a: .6, b: 2 }] }, day3: { mul: '#ffdcc4', rims: [{ dx: -6, dy: 3, c: '#ffcb8a', a: .75, b: 2 }], keys: [{ x: 900, y: 700, r: 900, c: '#ffc27a', a: .5 }] } };
const AX = -262, HX = 142;
// full stall scene; o = {day, empty, car, seller:pose, on(ctx) items on the table, buyer(ctx)}
function stall(ctx, cam, t, o) {
  T.stall.back(ctx, cam, t, { day: o.day, ct: t }); const lit = LD[o.day];
  if (o.car) S.actors(ctx, cam, lit, c => { c.save(); c.translate(o.car.x, 26); c.scale(-1, 1); Q.car(c, o.car.roll || 0, { lamp: 0 }); c.restore(); });
  T.stall.booth(ctx, cam); if (o.seller) S.actors(ctx, cam, lit, c => at(c, o.ax === undefined ? AX : o.ax, 0, 1, q => B.woman(q, { tilt: D.sway(t, 6), sway: Math.sin(t * 1.7) * 3, ...o.seller }, { ...B.WLOOK.aisyah })), { shadow: [[AX, 4, 120, .3]] });
  T.stall.table(ctx, cam, { empty: o.empty }); if (o.on) S.actors(ctx, cam, lit, o.on); if (o.buyer) S.actors(ctx, cam, lit, o.buyer, { shadow: [[HX, 6, 130, .45]] });
}
const rest = { aN: { to: [92, -262], bend: 1, ang: .15 }, aF: { to: [104, -256], bend: 1, ang: .1 }, hN: 'relax', hF: 'relax' };
const rich = (t, o = {}) => q => B.man(q, { breath: D.breath(t, 3), tilt: D.sway(t, 9) + (o.tilt || 0), lean: o.lean || 0, fN: [-20, 0, 0], fF: [24, 0, 0], ...o.p, e: face(t, 3, { smile: .5, eye: .85, brow: -.1, ...o.e }) }, { ...B.LOOK.haris, ho: { shades: o.shades } });

shot('s4a', { tr: { black: .28, out: .3 }, lines: [['L10', .5]], dur: () => .5 + WD('L10', 4) - .12, sfx: T0 => [['carArrive', 0, .8], ['sting', .05, .7]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const k = E.out(clamp(u / (T0.dur * .86))), cx = lerp(1500, 560, k), cam = D.hand(D.cam({ x: 30, y: -350, z: 1.12 }, { x: -20, y: -350, z: 1.18 }, u / T0.dur), t);
  stall(ctx, cam, t, { day: 'day', car: { x: cx, roll: cx / 60 }, seller: { ...rest, e: face(t, 1, { smile: .1, gx: .8, eye: lerp(.95, 1.15, k) }) } });
  inCam(ctx, cam, c => { for (let i = 0; i < 16; i++) { const p = (t * .9 + i / 16) % 1, a = (1 - p) * .34 * Math.min(1, k * 3) * (1 - seg(u, T0.dur * .8, T0.dur)); const x = cx + 420 + p * 220 - hash(i) * 500; c.fillStyle = rad(c, x, 10 - p * 60, 30 + 70 * p, [0, `rgba(226,204,170,${a})`], [1, 'rgba(226,204,170,0)']); c.fillRect(x - 110, -170, 220, 200); } }); finish(ctx, t, { v: .45 });
});

shot('s4b', { dur: () => len('L10') - WD('L10', 4) + .12 + .3, sfx: [['stepLeather', 0, .7, { d: 1.6, k: 1.7 }], ['glint', 1.25, .5]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 196, y: -424, z: 1.9 }, { x: 150, y: -492, z: 2.7 }, E.s(clamp(u / T0.dur))), t, .8), mv = 1 - seg(u, 1.0, 1.55), w = B.walk(u * .85, 48, 14), x = lerp(262, HX, E.outQ(clamp(u / 1.55)));
  stall(ctx, cam, t, { day: 'day', car: { x: 560 } , buyer: c => at(c, x, 0, -1, rich(t, { shades: 1, tilt: lerp(-.03, -.07, u / T0.dur), p: { fN: w.fN.map((v, i) => v * mv + (i ? 0 : -20 * (1 - mv))), fF: w.fF.map((v, i) => v * mv + (i ? 0 : 24 * (1 - mv))), hy: w.hy * mv, aN: { a: .12 - w.sw * .35 * mv, b: .3 }, aF: { a: .1 + w.sw * .35 * mv, b: .3 } }, e: { smile: lerp(.2, .75, seg(u, 1.2, 2)) } })) });
  const g = env(u, 1.22, 1.9, .16, .4); if (g > 0) { const q = S.toScreen(cam, x - 48, -536); Q.sparkle(ctx, q[0], q[1], 120 * g, g); glow(ctx, q[0], q[1], 130, '#ffffff', g * .8); } finish(ctx, t, { v: .6 });
});

// "Saya beli semua."
shot('s4c', { lines: [['L11', .3]], tail: .42, sfx: [['cash', .12, .8]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -52, y: -372, z: 1.55 }, { x: -58, y: -382, z: 1.68 }, u / T0.dur), t), g = seg(u, 0, .32, E.out);
  stall(ctx, cam, t, { day: 'day', car: { x: 560 }, seller: { ...rest, lean: -.03, aN: { to: [70, -330], bend: 1, ang: -1.1 }, hN: 'open', e: face(t, 1, { eye: 1.18, brow: .5, smile: -.05, open: .22 * (1 - seg(u, .6, 1)), gy: .4, noBlink: 1 }) }, on: c => Q.cash(c, -64, -250 - (1 - g) * 40, 1.15, -.1), buyer: c => at(c, HX, 0, -1, rich(t, { shades: 1, lean: .05, p: { aN: { to: [lerp(110, 158, g) - seg(u, .5, .9) * 40, lerp(-330, -276, g) - seg(u, .5, .9) * 30], bend: 1, ang: .15 }, hN: 'open' }, e: { smile: .8, open: talk('L11', t) } })) }); finish(ctx, t, { v: .5 });
});

// next day flowers, the day after jewellery
const g12 = WD('L12', 4);
shot('s4d', { tr: { slide: .3 }, lines: [['L12', .22]], dur: () => .22 + g12 - .12, sfx: [['whoosh', 0, .5]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand({ x: -56, y: -378, z: 1.6 }, t), g = seg(u, .1, .55, E.back);
  stall(ctx, cam, t, { day: 'day2', car: { x: 560 }, seller: { ...rest, lean: -.05, tilt: -.05, aN: { to: [96, -322], bend: 1, ang: -1.35 }, hN: 'open', aF: { to: [88, -300], bend: 1, ang: -1.2 }, hF: 'open', e: face(t, 1, { sad: .6, smile: -.25, gx: .4, gy: .35, eye: .95 }) }, buyer: c => at(c, HX, 0, -1, rich(t, { lean: .06, p: { aN: { to: [lerp(90, 146, g), -338], bend: 1, ang: -.2 }, hN: 'hold', aF: { a: -.3, b: .8 }, propM: (y, A) => Q.bouquet(y, 158 - (1 - g) * 50, -352, 1.05, .12) }, e: { smile: .85 } })) }); finish(ctx, t, { v: .5 });
});
shot('s4e', { tr: { slide: .3 }, dur: () => len('L12') - g12 + .12 + .3, sfx: [['whoosh', 0, .5], ['sparkle', .35, .5]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand({ x: -56, y: -378, z: 1.6 }, t), g = seg(u, .1, .55, E.back);
  stall(ctx, cam, t, { day: 'day3', car: { x: 560 }, seller: { ...rest, tilt: .06, aN: { to: [84, -268], bend: 1, ang: .3 }, e: face(t, 1, { sad: .8, smile: -.35, gx: -.2, gy: .7, eye: .8 }) }, buyer: c => at(c, HX, 0, -1, rich(t, { lean: .07, p: { aN: { to: [lerp(100, 150, g), -330], bend: 1, ang: -.1 }, hN: 'open', aF: { a: -.3, b: .8 }, propN: (y, A) => Q.jewel(y, A.hN[0] + 26, A.hN[1] - 16, 1.05, t) }, e: { smile: .85 } })) }); finish(ctx, t, { v: .5 });
});

// "Perempuan secantik awak..." : his face, then hers
const g13 = WD('L13', 3);
shot('s4f', { lines: [['L13', .16]], dur: () => .16 + g13 - .05, bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 96, y: -470, z: 2.35 }, { x: 88, y: -480, z: 2.55 }, u / T0.dur), t, .8);
  stall(ctx, cam, t, { day: 'day3', car: { x: 560 }, buyer: c => at(c, HX, 0, -1, rich(t, { lean: .07, tilt: .03, p: { aN: { to: [146, -352], bend: 1, ang: -.1 }, hN: 'open', aF: { a: -.3, b: .8 }, propN: (y, A) => Q.jewel(y, A.hN[0] + 26, A.hN[1] - 16, 1.05, t) }, e: { smile: .7, eye: .72, open: talk('L13', t) } })) }); finish(ctx, t, { v: .6 });
});
shot('s4g', { dur: () => len('L13') - g13 + .05 + .25, bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -226, y: -428, z: 2.5 }, { x: -230, y: -440, z: 2.75 }, u / T0.dur), t, .8);
  stall(ctx, cam, t, { day: 'day3', seller: { ...rest, tilt: .09, aN: { to: [58, -318], bend: 1, ang: -.6 }, hN: 'fist', e: face(t, 1, { sad: .9, smile: -.3, gx: -.1, gy: .85, eye: .72, tear: .25 }) }, on: c => 0 }); finish(ctx, t, { v: .6 });
});

// "Maaf, tuan. Saya isteri orang."
shot('s4h', { lines: [['L14', .22]], tail: .4, sfx: T0 => [['glint', .22 + WD('L14', 3), .5]], bed: 'market' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -196, y: -424, z: 2.2 }, { x: -198, y: -432, z: 2.4 }, u / T0.dur), t, .8), up = seg(D.said('L14', t, 2), -.1, .35, E.io); let ring = null;
  stall(ctx, cam, t, { day: 'day3', seller: { ...rest, lean: -.02, tilt: lerp(.02, -.04, up), aN: { to: [lerp(70, 92, up), lerp(-290, -352, up)], bend: 1, ang: lerp(-.2, -1.3, up) }, hN: 'open', propN: (y, A) => { ring = A.hN; }, e: face(t, 1, { sad: .15, brow: -.2, smile: .05, gx: .55, gy: -.1, eye: 1, open: talk('L14', t) }) } });
  const g = env(D.said('L14', t, 3), 0, .8, .16, .45); if (g > 0 && ring) { const q = S.toScreen(cam, AX + ring[0] + 4, ring[1] - 24); Q.sparkle(ctx, q[0], q[1], 95 * g, g, '#fff2b8'); glow(ctx, q[0], q[1], 120, '#ffe08a', g * .8); } finish(ctx, t, { v: .6 });
});

// "Suami awak bagi apa? Sebungkus nasi? Saya boleh bagi segalanya."
const g15 = WD('L15', 6);
shot('s4i', { lines: [['L15', .12]], dur: () => .12 + g15 - .05, bed: 'marketDark' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 92, y: -474, z: 2.45 }, { x: 78, y: -484, z: 2.75 }, u / T0.dur), t, .8), pin = seg(D.said('L15', t, 4), -.1, .25);
  stall(ctx, cam, t, { day: 'day3', car: { x: 560 }, buyer: c => at(c, HX, 0, -1, rich(t, { lean: lerp(.04, .12, u / T0.dur), tilt: -.05, p: { aN: { to: [lerp(70, 118, pin), lerp(-300, -424, pin)], bend: 1, ang: lerp(-.3, -.9, pin) }, hN: pin > .5 ? 'hold' : 'relax', aF: { a: -.3, b: .8 } }, e: { smile: .55, brow: -.55, eye: .66, squint: .3, open: talk('L15', t) } })) }); S.wash(ctx, '#3a1c50', .16, 'multiply'); finish(ctx, t, { v: .75 });
});
shot('s4j', { dur: () => len('L15') - g15 + .05 + .5, sfx: T0 => [['lowHit', T0.dur - .55, .7]], bed: 'marketDark' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -30, y: -356, z: 1.28 }, { x: -30, y: -364, z: 1.36 }, u / T0.dur), t), op = seg(u, 0, .6, E.back);
  stall(ctx, cam, t, { day: 'day3', car: { x: 560 }, seller: { ...rest, tilt: .05, aN: { to: [60, -310], bend: 1, ang: -.5 }, hN: 'fist', e: face(t, 1, { sad: .7, smile: -.5, gx: .5, eye: .95, tear: .3 }) }, on: c => { Q.jewel(c, -70, -262, 1, t); Q.cash(c, -134, -248, 1, -.1); Q.bouquet(c, -196, -256, .8, 1.25); }, buyer: c => at(c, HX, 0, -1, rich(t, { lean: -.05, tilt: -.06, p: { aN: { to: [lerp(90, 152, op), lerp(-300, -398, op)], bend: 1, ang: -.5 }, hN: 'open', aF: { to: [lerp(-60, -136, op), lerp(-300, -392, op)], bend: -1, ang: Math.PI + .5 }, hF: 'open', flipF: -1 }, e: { smile: .9, brow: -.3, eye: .85, open: talk('L15', t) } })) }); S.wash(ctx, '#3a1c50', .16, 'multiply'); finish(ctx, t, { v: .7 }); S.fade(ctx, seg(u, T0.dur - .3, T0.dur));
});
