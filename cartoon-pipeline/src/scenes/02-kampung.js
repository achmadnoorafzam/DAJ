'use strict';
// Babak 2: tiga minggu sebelumnya — ayah pulang membawa sebungkus nasi
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), H = require('../heads'), P = require('../paint'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, light, lin, rad, glow, line, spline, circ, poly, rrect, cel, Path2D } = U; const { at, W, H: HH, inCam } = S; const { shot, WD, D: len, talk } = D; const { face, finish } = K;

const DUSK = (cam, o = {}) => ({ mul: '#ffd9bd', keys: [{ x: 860, y: 640, r: 900, c: '#ffd08a', a: .55 }], rims: [{ dx: -5, dy: 3, c: '#ffcf8e', a: .7, b: 2 }], ...o });
const rahimHat = { ...B.LOOK.rahim, ho: { helmet: 1 } };
// steam / packet swinging on the handlebar
const packet = (c, x, y, s, r) => Q.nasi(c, x, y, s, { bag: 1, rot: r });
const stamp = (ctx, u, txt, a = .15, b = 2.5) => { const k = env(u, a, b, .35, .4); if (k > 0) { ctx.save(); ctx.globalAlpha = k; ctx.translate(540, 372); S.label(ctx, txt, 0, 0, 78, '#fff3d6', 1, { font: 'Brush', stroke: 16 }); ctx.restore(); } };

shot('s2a', { tr: { black: .5 }, lines: [['L04', .55]], dur: () => .55 + WD('L04', 11) - .05, sfx: T0 => [['kapcai', 0, .55, { d: T0.dur + 1.6 }]], bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const x = u * 330, near = seg(D.said('L04', t, 8), -.15, .75, E.io), c0 = { x: x + 10, y: -334, z: 1.32 }, c1 = { x: x + 96, y: -238, z: 2.5 }, cam = D.hand(D.cam(c0, c1, near), t, 1.4);
  T.kampungRoad.back(ctx, cam, t);
  const bob = Math.sin(t * 15) * 1.4 + noise(t * 3, 2) * 2, bx = x - 20, roll = x / 54;
  S.actors(ctx, cam, DUSK(cam), c => { c.save(); c.translate(bx, bob); Q.kapcai(c, roll, { lamp: .5 }); Q.rider(c, B, rahimHat, roll, face(t, 21, { smile: .55, eye: .95, gy: -.05 }), { t, tw: Math.sin(t * 9) * 9 - 12, tilt: D.sway(t, 3) }); const [hx, hy] = Q.BIKE.bar; packet(c, hx + 16, hy + 66, .82, Math.sin(t * 5.2) * .13 + .1); c.restore(); }, { shadow: [[bx, 2, 190, .5, 16]] });
  // dust behind the wheel
  inCam(ctx, cam, c => { for (let i = 0; i < 9; i++) { const p = (t * 1.5 + i / 9) % 1, dx = bx - 140 - p * 190, a = (1 - p) * .3; c.fillStyle = rad(c, dx, -12 - p * 34, 14 + 46 * p, [0, `rgba(255,214,170,${a})`], [1, 'rgba(255,214,170,0)']); c.fillRect(dx - 70, -90, 140, 110); } });
  T.kampungRoad.front(ctx, cam, t); stamp(ctx, u, '3 minggu sebelumnya', .1, 3.1); finish(ctx, t, { v: .55 });
});

// ---- arrival: Alya runs into his arms
const arrive = { hx: 0 };
shot('s2b', { dur: () => len('L04') - WD('L04', 11) + .05 + .12, sfx: T0 => [['kapcaiOff', 0, .5]], bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 60, y: -380, z: 1.34 }, { x: 110, y: -372, z: 1.42 }, E.s(u / T0.dur)), t); T.houseExt.back(ctx, cam, t, {});
  const p = clamp(u / (T0.dur * .9)), w = B.walk(u * 1.5, 46, 16), x = lerp(-250, -60, E.outQ(p)), mv = 1 - seg(u, T0.dur * .55, T0.dur * .9);
  S.actors(ctx, cam, DUSK(cam), c => { at(c, -330, 0, 1, q => Q.kapcai(q, 0, {}));
    at(c, x, 0, 1, q => B.man(q, { fN: w.fN.map((v, i) => v * (i ? mv : mv) + (i ? 0 : -14 * (1 - mv))), fF: w.fF.map((v, i) => v * mv + (i ? 0 : 16 * (1 - mv))), hy: w.hy * mv, lean: .04, tilt: D.sway(t, 3), tw: w.sw * 5, aN: { to: [84, -300 + Math.sin(t * 5) * 3], bend: 1, ang: .3 }, hN: 'fist', aF: { a: .1 + w.sw * .3 * mv, b: .3 }, e: face(t, 21, { smile: .8, eye: 1 }), propN: (y, A) => packet(y, A.hN[0] + 8, A.hN[1] + 66, .82, Math.sin(t * 4) * .08) }, rahimHat)); }, { shadow: [[-330, 2, 190, .4, 14], [x, 4, 120, .42]] });
  T.houseExt.front(ctx, cam, t, {}); finish(ctx, t, { v: .5 });
});

shot('s2c', { lines: [['L05', .12]], tail: .5, sfx: [['runKid', 0, .6], ['hug', .95, .5]], bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 150, y: -300, z: 1.42 }, { x: 40, y: -300, z: 1.85 }, E.io(clamp((u - .1) / 1.2))), t); T.houseExt.back(ctx, cam, t, {});
  const hit = .98, k = clamp(u / hit), x = lerp(400, 62, E.inQ(k) * .35 + k * .65), r = B.run(u * 3.1, 40, 30), g = seg(u, hit - .06, hit + .3, E.back), kn = seg(u, .2, .85, E.io), sq = Math.sin(clamp((u - hit) / .35) * Math.PI) * 7;
  const stand = { fN: [-14, 0, 0], fF: [16, 0, 0], hy: 0, lean: .05 }, kneel = { fN: [-92, 0, 1.2], fF: [72, 0, 0], hy: 268 - 150, lean: .16 }; const m = B.mixPose(stand, kneel, kn);
  S.actors(ctx, cam, DUSK(cam), c => { at(c, -330, 0, 1, q => Q.kapcai(q, 0, {}));
    const girl = () => at(c, x, 0, -1, q => B.kid(q, u < hit ? { ...r, hy: r.hy * .5, lean: .22, aN: { to: [80, -206], bend: -1 }, aF: { to: [84, -198], bend: -1 }, sway: 14 + Math.sin(t * 20) * 6, e: face(t, 31, { smile: 1, open: Math.max(.35, talk('L05', t)), eye: 1.05 }), sk: -10 } : { hy: -2 - sq, lean: .2, fN: [-12, -4, .3], fF: [4, -2, .2], aN: { to: [70, -196], bend: -1 }, aF: { to: [72, -186], bend: -1 }, sway: 6 * (1 - g), tilt: -.05, e: face(t, 31, { smile: 1, open: talk('L05', t), eye: lerp(1, .12, g), squint: g, blush: .7 }) }, B.KLOOK.alya));
    at(c, -46, 0, 1, q => B.man(q, { ...m, lean: m.lean + sq * .004, tilt: lerp(0, .1, g), neck: .05 * kn, tw: 4, aN: { to: [lerp(60, 118, g), lerp(-250, -196, kn)], bend: 1, ang: lerp(-.4, .3, g) }, aF: { to: [lerp(74, 122, kn), lerp(-230, -170, kn)], bend: 1 }, hN: 'open', hF: 'open', noNear: true, e: face(t, 21, { smile: 1, eye: lerp(1, .25, g), squint: g, open: .12 }) }, { ...rahimHat })); girl();
    at(c, -46, 0, 1, q => { const A = {}; B.man(q, { ...m, lean: m.lean + sq * .004, aN: { to: [lerp(60, 112, g), lerp(-250, -200, kn)], bend: 1, ang: lerp(-.4, .5, g) }, hN: 'open', onlyArm: true }, rahimHat); }); packet(c, -150, -8, .82, 0); }, { shadow: [[-330, 2, 190, .4, 14], [-46, 4, 130, .45], [x, 4, 60, .35]] });
  T.houseExt.front(ctx, cam, t, {}); finish(ctx, t, { v: .5 });
});

// ---- "Sebungkus saja, bang?"
shot('s2d', { lines: [['L06', .5]], tail: .22, bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 104, y: -372, z: 1.62 }, { x: 112, y: -384, z: 1.74 }, E.s(u / T0.dur)), t); T.houseExt.back(ctx, cam, t, {});
  const g = seg(u, .1, .55, E.io), look = seg(u, .55, .8) * (1 - seg(u, 1.15, 1.5));
  S.actors(ctx, cam, DUSK(cam), c => {
    at(c, -28, 0, 1, q => B.man(q, { lean: .05, tilt: .04 + D.sway(t, 3), breath: D.breath(t, 2), aN: { to: [lerp(150, 58, seg(u, .5, .9)), lerp(-322, -250, seg(u, .5, .9))], bend: 1, ang: .1 }, aF: { to: [62, -300], bend: 1 }, hN: seg(u, .5, .7) > .5 ? 'relax' : 'open', hF: 'relax', tw: 2, e: face(t, 21, { smile: .55, eye: .92, gy: .12 }) }, rahimHat));
    at(c, 66, 0, 1, q => B.kid(q, { lean: -.06, hy: -1.5 * Math.abs(Math.sin(t * 5)), aN: { to: [-46, -160], bend: 1 }, aF: { to: [30, -170] }, tilt: -.16, sway: Math.sin(t * 5) * 4, e: face(t, 31, { smile: .95, gy: -.7, eye: 1.05, open: .15 }) }, B.KLOOK.alya));
    at(c, 262, 0, -1, q => B.woman(q, { lean: .04, breath: 0, tilt: lerp(.02, .16, look) + D.sway(t, 6), sway: Math.sin(t * 1.6) * 3, aN: { to: [96, -300 - 6 * g], bend: 1, ang: -.1 }, aF: { to: [104, -290 - 6 * g], bend: 1, ang: -.05 }, hN: 'hold', hF: 'hold', propN: (y, A) => packet(y, A.hN[0] + 18, A.hN[1] - 2 + 44, .86, Math.sin(t * 2.4) * .05), e: face(t, 1, { sad: .7, smile: .12, eye: 1, gy: lerp(-.25, .8, look), open: talk('L06', t) }) }, B.WLOOK.aisyah)); }, { shadow: [[-28, 4, 120, .42], [66, 4, 60, .35], [262, 4, 120, .42]] });
  T.houseExt.front(ctx, cam, t, {}); finish(ctx, t, { v: .5 });
});

// ---- the first "Abang dah makan"
shot('s2e', { lines: [['L07', .18]], tail: .45, sfx: T0 => [['growlSmall', T0.L07.e + .02, .35]], bed: 'dusk' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 14, y: -522, z: 2.4 }, { x: 20, y: -532, z: 2.66 }, E.s(u / T0.dur)), t, .8); T.houseExt.back(ctx, cam, t, {});
  const lie = seg(D.said('L07', t, 1), 0, .3) * (1 - seg(D.said('L07', t, 4), -.1, .3));
  S.actors(ctx, cam, DUSK(cam), c => {
    at(c, -28, 0, 1, q => B.man(q, { lean: .05, tilt: lerp(.05, -.06, lie) + D.sway(t, 3), neck: .03 * lie, breath: D.breath(t, 2), aN: { to: [-20, -500], bend: -1, ang: -1.9 }, hN: 'none', noNear: true, aF: { to: [60, -290], bend: 1 }, tw: 2, e: face(t, 21, { smile: .75, sad: .45 * lie, eye: lerp(.95, .78, lie), gx: lerp(.4, -.7, lie), gy: lerp(.1, .3, lie), open: talk('L07', t), sweat: .6, squint: .2 }) }, rahimHat));
    at(c, 70, 0, 1, q => B.kid(q, { lean: -.06, aN: { to: [-46, -160], bend: 1 }, tilt: -.2, sway: Math.sin(t * 4) * 3, e: face(t, 31, { smile: .9, gy: -.8, eye: 1.05 }) }, B.KLOOK.alya)); });
  finish(ctx, t, { v: .6 });
});

// ---- night: he drinks water behind the house so his stomach feels full
const MOON = (cam, o = {}) => ({ mul: '#93a5e2', keys: [{ x: S.toScreen(cam, 187, -300)[0], y: S.toScreen(cam, 187, -300)[1], r: 560 * cam.z, c: '#ffc878', a: .75 }], rims: [{ dx: -5, dy: 3, c: '#ffcf8a', a: .7, b: 2 }, { dx: 5, dy: 3, c: '#a9c2ff', a: .5, b: 2 }], ...o });
const mug = (c, x, y, r) => { c.save(); c.translate(x, y); c.rotate(r); line(c, [[14, 4], [34, 2], [34, 24], [15, 24]], '#5f7fae', 6); cel(c, rrect(-20, -6, 38, 40, 6), '#d9e6f5', { sh: '#9fb4d3', lw: 3, ink: '#39486a', dx: -5, dy: -3 }); c.fillStyle = '#4f79b8'; c.fillRect(-20, -4, 38, 5); c.restore(); };
const winFamily = (ctx, cam, t) => inCam(ctx, cam, c => { c.save(); c.beginPath(); c.rect(142, -346, 92, 92); c.clip(); c.fillStyle = 'rgba(120,56,30,.82)'; const nod = Math.sin(t * 2.2) * 2.4; // mother feeding the girl, seen as warm silhouettes
  c.fill(spline([[150, -250], [148, -290], [156, -322 + nod * .3], [172, -330 + nod * .3], [186, -316 + nod * .3], [188, -296], [196, -270], [198, -250]], true, .5)); c.fill(circ(216, -278 + nod, 13, 12)); c.fill(spline([[206, -268 + nod], [226, -268 + nod], [234, -250], [200, -250]], true, .4)); line(c, [[186, -284], [198, -286 + nod], [205, -277 + nod]], 'rgba(120,56,30,.9)', 6); c.restore(); });
shot('s2f', { tr: { x: .5 }, lines: [['L08', .55]], tail: .75, sfx: T0 => [['gulp', .35, .7], ['gulp', .95, .6], ['growl', T0.L08.s + WD('L08', 7) - .1, .95]], bed: 'night' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 34, y: -346, z: 1.5 }, { x: 10, y: -352, z: 1.72 }, E.s(u / T0.dur)), t, .8); T.houseExt.back(ctx, cam, t, { night: true }); winFamily(ctx, cam, t);
  const a = WD('L08', 6) + .55, dn = seg(u, a - .5, a + .15, E.io), turn = u > a + .55, drink = 1 - dn, sip = Math.sin(u * 5.2) * drink;
  S.actors(ctx, cam, MOON(cam), c => at(c, -128, 0, turn ? 1 : -1, q => {
    const x = turn ? 1 : 0; q.save(); if (Math.abs(u - a - .55) < .09) q.scale(lerp(.35, 1, Math.abs(u - a - .55) / .09), 1);
    B.man(q, { hy: 2, lean: lerp(-.07, .1, dn), tilt: lerp(-.3 + sip * .03, x ? -.02 : .12, dn) + D.sway(t, 3), breath: D.breath(t, 2), aN: { to: [lerp(70, 50, dn), lerp(-492 + sip * 3, -282, dn)], bend: 1, ang: lerp(-.5, 2.6, dn) }, hN: dn > .5 ? 'open' : 'hold', aF: { to: [lerp(40, 96, dn), lerp(-300, -262, dn)], bend: 1, ang: .2 }, hF: dn > .5 ? 'hold' : 'relax',
      propF: dn > .55 ? (y, A) => mug(y, A.hF[0] + 16, A.hF[1] - 12, .06) : null, propB: null, propN: dn <= .55 ? (y, A) => mug(y, A.hN[0] + 18, A.hN[1] - 10, lerp(-1.25 + sip * .04, 0, dn)) : null, tw: 0,
      e: face(t, 21, { smile: x ? .35 : -.15, sad: .9, eye: drink > .5 ? .12 : .82, gx: x ? .9 : .1, gy: x ? -.35 : .5, tear: x ? .45 : .2, open: 0 }) }, { ...B.LOOK.rahim, ho: {} }); q.restore(); }), { shadow: [[-128, 4, 130, .5]] });
  // empty stomach
  const g = u - (T0.L08.s + WD('L08', 7) - .1); if (g > 0 && g < 1.5) { const q = S.toScreen(cam, -128 + (turn ? 70 : -70), -300), al = env(g, 0, 1.5, .12, .4); ctx.save(); ctx.globalAlpha = al; ctx.translate(q[0] + (turn ? 120 : -20), q[1] - 20); ctx.rotate((turn ? 1 : -1) * -.12 + Math.sin(g * 34) * .03); S.label(ctx, 'krukkk…', 0, 0, 62, '#ffe9a6', 1, { font: 'Brush', stroke: 14 }); ctx.restore(); }
  T.houseExt.front(ctx, cam, t, { night: true }); S.particles(ctx, t, 16, '#d8ff9a', { y0: 700, y1: 1500, r: 4, v: 9, sd: 7 }); finish(ctx, t, { v: .75 });
});
