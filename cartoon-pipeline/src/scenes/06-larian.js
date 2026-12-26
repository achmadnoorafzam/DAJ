'use strict';
// Babak 6: kemuncak — suami berlari berkaki ayam dalam hujan
const U = require('../util'), S = require('../stage'), T = require('../sets'), B = require('../body'), Q = require('../props'), H = require('../heads'), D = require('../direct'), K = require('../kit');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, line, circ, spline, rrect, cel, lin, rad, glow, Path2D } = U; const { at, W, H: HH, inCam, toScreen } = S; const { shot, WD, D: len, talk, said } = D; const { face, carry, road, finish, NIGHT } = K;

const RUN = { ...B.LOOK.rahim, wet: 1, shoe: 'bare', cut: 1, ho: { wet: 1 } }, WIFE = { ...B.WLOOK.aisyah, wet: 1 };
const AX = -205, HX = 160;
// packet + medicine hugged to the chest
const treasure = (o = {}) => (c, A) => { const x = (A.sho[0] + A.hip[0]) / 2 + 50 + (o.dx || 0), y = (A.sho[1] * .55 + A.hip[1] * .45) + (o.dy || 0); if (o.rice !== 0) Q.nasi(c, x - 6, y + 18, .72, { rot: .12 }); if (o.med !== 0) Q.medicine(c, x + 22, y - 2, .8, .1); };
const hug = { aN: { to: [70, -330], bend: 1, ang: -.5 }, aF: { to: [84, -352], bend: 1, ang: -.4 }, hN: 'hold', hF: 'hold' };
const splash = (c, x, u, k = 1, n = 16) => { if (u < 0 || u > .62) return; const f = 1 - u / .62; c.lineCap = 'round'; for (let i = 0; i < n * 1.6; i++) { const a = -Math.PI * (.1 + .8 * hash(i + 3)), v = (190 + 400 * hash(i * 2.3)) * k, g = 1500, vx = Math.cos(a) * v, vy = Math.sin(a) * v, px = x + vx * u, py = vy * u + g * u * u / 2; if (py > 4) continue; const wy = vy + g * u, q = .022 + .014 * hash(i); c.strokeStyle = `rgba(214,231,255,${f * (.35 + .5 * hash(i + 11))})`; c.lineWidth = (1.6 + 3 * hash(i + 7)) * Math.sqrt(k); const p = new Path2D(); p.moveTo(px - vx * q, py - wy * q); p.lineTo(px, py); c.stroke(p); }
  for (const [w, a] of [[1, .55], [.6, .4]]) { c.strokeStyle = `rgba(222,236,255,${f * a})`; c.lineWidth = 3 * f + .8; const e = new Path2D(); e.ellipse(x, 6, (18 + 190 * u) * k * w, (3 + 26 * u) * k * w, 0, 0, TAU); c.stroke(e); }
  if (u < .3) { const h = Math.sin(u / .3 * Math.PI) * 62 * k; for (const d of [-1, 1]) { const p = new Path2D(); p.moveTo(x + d * 6 * k, 4); p.quadraticCurveTo(x + d * (16 + 90 * u) * k, -h * .6, x + d * (30 + 190 * u) * k, -h); p.quadraticCurveTo(x + d * (34 + 150 * u) * k, -h * .4, x + d * (30 + 90 * u) * k, 4); p.closePath(); c.fillStyle = `rgba(206,225,255,${.5 * (1 - u / .3)})`; c.fill(p); } } };

// "Tapi di hujung jalan..." her eyes lift
const g20 = WD('L20', 4);
shot('s6a', { lines: [['L20', .35]], dur: () => .35 + g20 - .06, bed: 'hush' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: -128, y: -452, z: 2.75 }, { x: -120, y: -462, z: 3.0 }, E.s(u / T0.dur)), t, .7), up = seg(u, .55, .95, E.io);
  road(ctx, cv, cam, t, { shadow: [[AX, 4, 130, .5]], rainW: .6, night: { warm: 1, rim: .5 } }, c => { at(c, HX, 0, -1, q => B.man(q, { ...K.haris(t), aN: { to: [140, -322], bend: 1, ang: -.12 }, hN: 'hold', e: face(t, 3, { smile: .4, eye: .8 }), propN: (x, A) => Q.envelope(x, A.hN[0] + 20, A.hN[1] - 12, 1.05, -.12) }, B.LOOK.haris));
    at(c, AX, 0, 1, q => { const k = carry(t, { wet: 1 }); k.aN = { to: [lerp(126, 96, up), lerp(-318, -300, up)], bend: 1, ang: -.1 }; B.woman(q, { ...k, hN: 'reach', lean: lerp(.1, .02, up), tilt: lerp(.08, -.05, up), sway: Math.sin(t * 2) * 4 - 6, e: face(t, 1, { sad: 1, smile: lerp(-.5, -.1, up), gx: lerp(.5, .95, up), gy: lerp(.8, -.15, up), eye: lerp(.78, 1.22, up), tear: 1, open: .22 * up, noBlink: up > .2 }) }, WIFE); }); });
  S.wash(ctx, '#101538', .4 * (1 - up * .7), 'multiply'); finish(ctx, t, { v: .9 });
});

// far away under the last lamp: somebody is running
shot('s6b', { dur: () => len('L20') - g20 + .06 + .55, sfx: [['swell', 0, .6], ['thunder', .55, .5]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const p = u / T0.dur, cam = D.hand(D.cam({ x: 470, y: -300, z: 1.1 }, { x: 640, y: -270, z: 1.42 }, E.s(p)), t), fx = lerp(1060, 720, p), r = B.run(u * 1.75, 84, 60), fl = S.flash(u, .6);
  road(ctx, cv, cam, t, { stop: false, flash: fl, front: 1, far: () => { const [lx, ly] = toScreen(cam, 797, -420); glow(ctx, lx, ly, 640, '#ffcf8c', .5); S.actors(ctx, cam, { mul: '#2b3158', rims: [{ dx: -3, dy: 3, c: '#ffe0a8', a: .95, b: 2 }, { dx: 3, dy: 3, c: '#ffe0a8', a: .6, b: 2 }] }, c => at(c, fx, -46, -1, q => B.man(q, { ...r, hy: r.hy, lean: .28, neck: -.1, ...hug, tw: r.sw * 10 - 12, propM: treasure(), e: { eye: 1, open: .4, sad: .8 } }, RUN), .56), { shadow: [[fx, -46, 90, .5, 9]] }); } }, null);
  finish(ctx, t, { v: .8 });
});

// ---- tracking shots: barefoot, soaked, hugging what he bought
const runner = (c, x, u, t, o = {}) => { const ph = u * (o.f || 1.5) + (o.p || 0), r = B.run(ph, 94, 78); at(c, x, 0, -1, q => B.man(q, { ...r, lean: .26, neck: -.1, tilt: .04 + r.sw * .02, ...hug, tw: r.sw * 14 - 16, propM: treasure({ dy: r.hy * .2 }), e: face(t, 21, { sad: 1, smile: -.35, open: .38 + .22 * Math.sin(ph * 2 * TAU), eye: 1.02, tear: .85, gx: .8, wet: 1 }) }, RUN)); return ph; };
const steps = (c, u, f, x0, v, k) => { for (let i = 0; i < 40; i++) { const ts = (i * .5 + .02) / f; splash(c, x0 - v * ts - 62, u - ts, k, 14); } };
shot('s6c', { dur: 2.35, sfx: T0 => [['runWet', 0, 1, { d: 2.35, k: 3, o: .013 }], ['pant', 0, .8, { d: 4.4 }], ['musicPeak', 0, 1]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const f = 1.5, v = 620, x = 1500 - v * u, cam = D.hand({ x: x - 62, y: -352, z: lerp(1.3, 1.5, E.s(u / T0.dur)) }, t, 2.6);
  road(ctx, cv, cam, t, { stop: false, flash: S.flash(u, .5), shadow: [[x, 4, 130, .5]], ang: -.2, front: 1, night: { warm: 0, rim: .8 }, after: () => inCam(ctx, cam, c => steps(c, u, f, 1500, v, 1)) }, c => runner(c, x, u, t, { f })); finish(ctx, t, { v: .7 });
});
shot('s6d', { dur: 1.1, sfx: [['runWet', 0, 1, { d: 1.1, k: 2.7, o: .015 }]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const f = 1.35, v = 560, x = 900 - v * u, cam = D.hand({ x: x + 6, y: -64, z: 3.3 }, t, 2); road(ctx, cv, cam, t, { stop: false, shadow: [[x, 4, 130, .5]], ang: -.2, night: { warm: 0, rim: .9 }, after: () => inCam(ctx, cam, c => steps(c, u, f, 900, v, .85)) }, c => runner(c, x, u, t, { f })); finish(ctx, t, { v: .75 });
});
shot('s6e', { dur: 1.35, sfx: [['runWet', 0, .7, { d: 1.35, k: 2.8, o: .157 }], ['thunder', .35, .8]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const f = 1.4, v = 600, x = 1300 - v * u, cam = D.hand({ x: x - 34, y: -446, z: lerp(2.35, 2.6, u / T0.dur) }, t, 3); road(ctx, cv, cam, t, { stop: false, flash: S.flash(u, .4), ang: -.24, night: { warm: 0, rim: .9 } }, c => runner(c, x, u, t, { f, p: .3 })); finish(ctx, t, { v: .75 });
});

// ---- he falls, but keeps the medicine and the rice above the water (slow motion)
const K0 = { hy: 14, lean: .5, neck: -.2, tilt: -.05, fN: [-120, -70, 1], fF: [40, 0, .1], aN: { to: [96, -330], bend: 1, ang: -.5 }, aF: { to: [110, -345], bend: 1, ang: -.5 } };
const K1 = { hy: 70, lean: .95, neck: -.5, tilt: -.35, fN: [-190, -96, 1.2], fF: [-110, -40, .9], aN: { to: [214, -330], bend: 1, ang: -.7 }, aF: { to: [222, -322], bend: 1, ang: -.7 } };
const K2 = { hy: 208, lean: 1.24, neck: -.74, tilt: -.78, fN: [-216, 0, .9], fF: [-190, 0, .7], aN: { to: [236, -226], bend: -1, ang: -1.0 }, aF: { to: [250, -214], bend: -1, ang: -1.0 } };
const saved = (c, A) => { Q.nasi(c, A.hN[0] + 12, A.hN[1] - 26, .8, { rot: -.06 }); Q.medicine(c, A.hF[0] + 44, A.hF[1] - 16, .85, .12); };
shot('s6f', { dur: 2.5, sfx: [['slip', .1, .8], ['bodySplash', .98, 1], ['duck', .0, 1, { d: 1.6 }]], bed: 'hush' }, (ctx, u, T0, t, cv) => {
  const m = u < .5 ? B.mixPose(K0, K1, seg(u, 0, .5, E.outQ)) : B.mixPose(K1, K2, seg(u, .5, 1.0, E.in)), x = 905 - 150 * E.outQ(clamp(u / 1.05)), hit = u - 1.0, jolt = hit > 0 ? Math.exp(-hit * 7) * Math.sin(hit * 34) * 9 : 0, cam = D.hand(D.cam({ x: 800, y: -300, z: 1.5 }, { x: 706, y: -190, z: 1.85 }, E.s(clamp(u / 1.6))), t, 1.2); cam.y += jolt; const br = hit > .2 ? Math.sin(t * 5) * 3 : 0;
  road(ctx, cv, cam, t, { stop: false, rain: .8, rainW: .8, shadow: [[x - 40, 4, 190, .45]], night: { warm: 0, rim: .85, keys: [{ x: toScreen(cam, 797, -300)[0], y: toScreen(cam, 797, -300)[1], r: 520 * cam.z, c: '#ffcf8a', a: .8 }] }, after: () => inCam(ctx, cam, c => { splash(c, x - 30, (u - 1.0) * .62, 1.7, 40); splash(c, x - 130, (u - 1.03) * .62, 1.4, 30); splash(c, x + 90, (u - 1.02) * .62, 1.3, 26); }) }, c => at(c, x, 0, -1, q => B.man(q, { ...m, breath: br, hN: 'open', hF: 'open', propN: saved, tw: 6, e: face(t, 21, { sad: 1, smile: -.5, open: hit > 0 && hit < .35 ? .1 : .5, eye: hit > 0 && hit < .4 ? .06 : 1.15, gx: .8, gy: -.7, tear: 1, wet: 1, squint: hit > 0 && hit < .4 ? 1 : 0, noBlink: 1 }) }, RUN))); finish(ctx, t, { v: .85 });
});

// ---- "Abang!" : she throws the money aside
const bill = (c, i, u, x0, y0) => { const h = k => hash(i * 7.3 + k), vx = 40 + 330 * h(1), vy = -190 - 260 * h(2), tt = Math.max(0, u - h(3) * .12), g = 330, land = 1.6 + h(5) * .5; const q = Math.min(tt, land), x = x0 + vx * q * .8 + Math.sin(q * 5 + i) * 22, y = Math.min(8 + h(6) * 46, y0 + vy * q + g * q * q * .8 + Math.cos(q * 6 + i) * 10); Q.note(c, x, y, Math.sin(q * 4 + i * 2) * 1.4 + i, 1.15, y >= 8 ? .5 : .35 + .65 * Math.abs(Math.cos(q * 7 + i))); };
shot('s6g', { lines: [['L31', .12]], dur: 2.3, sfx: [['duck', 0, .6, { d: 1.35 }], ['paper', .1, .75], ['runWet', .3, .9, { d: 2, k: 3.4, o: .1 }]], bed: 'storm' }, (ctx, u, T0, t, cv) => {
  const go = clamp((u - .28) / 2.02), x = AX + 900 * Math.pow(go, 1.55), w = B.run(u * 1.7, 62, 34), mv = seg(u, .2, .5), cam = D.hand(D.cam({ x: -10, y: -384, z: 1.42 }, { x: 210, y: -372, z: 1.36 }, E.io(clamp((u - .35) / 1.8))), t, 1.8), turn = seg(u, .75, .95) > .5, hitp = seg(u, .1, .3, E.out);
  road(ctx, cv, cam, t, { car: { x: 940, face: -1, lamp: .9, cabin: .5 }, flash: S.flash(u, .2) * .6, shadow: [[x + 10, 4, 130, .5], [HX + 40 * hitp, 4, 130, .5]], front: 1, night: { warm: 1 }, after: () => inCam(ctx, cam, c => { for (let i = 0; i < 26; i++) bill(c, i, u - .16, 25, -320); }) }, c => {
    at(c, HX + 40 * hitp, 0, turn ? 1 : -1, q => B.man(q, { ...K.haris(t, { lean: turn ? 0 : -.1 * hitp, ur: turn ? .05 : -.05 }), aN: turn ? { a: .3, b: .5 } : { to: [lerp(140, 96, hitp), lerp(-322, -430, hitp)], bend: 1, ang: -.6 }, hN: 'open', e: face(t, 3, { smile: -.4, eye: 1.2, brow: .5, open: .35, noBlink: 1 }), propN: u < .2 ? (z, A) => Q.envelope(z, A.hN[0] + 20, A.hN[1] - 12, 1.05, -.12) : null }, B.LOOK.haris));
    at(c, x, 0, 1, q => { const k = carry(t, { wet: 1, sw: w.sw * 9 * mv }); if (u < .32) k.aN = { to: [lerp(96, 142, hitp), lerp(-300, -350, hitp)], bend: 1, ang: lerp(-.1, -.8, hitp) }; B.woman(q, { ...k, hN: u < .32 ? 'open' : 'hold', fN: w.fN.map(v => v * mv - (1 - mv) * 0), fF: w.fF.map((v, i) => v * mv + (i ? 0 : 14 * (1 - mv))), hy: w.hy * .5 * mv, lean: .2 * mv, sway: -20 * mv - 6, lift: .45 * mv, sk: w.sw * -10 * mv, e: face(t, 1, { sad: 1, smile: -.5, open: Math.max(talk('L31', t), .28 * mv), eye: 1.2, gx: .9, tear: 1, noBlink: 1 }) }, WIFE); }); });
  finish(ctx, t, { v: .65 });
});

// ---- reunion on the wet road
const RX = 938, WX = 640; // he / she
const kneelM = { hy: 268 - 122, fN: [-96, 0, 1.25], fF: [-70, 0, 1.15], lean: .1 };
const lampKey = cam => { const [x, y] = toScreen(cam, 797, -330); return { warm: 0, rim: .8, mul: '#a3a9d4', keys: [{ x, y, r: 620 * cam.z, c: '#ffcf8a', a: 1 }] }; };
const reunion = (ctx, cv, cam, t, o) => road(ctx, cv, cam, t, { stop: false, rain: .75, rainW: o.rw || .75, shadow: [[RX, 4, 150, .5], [WX, 4, 150, .5]], night: lampKey(cam) }, c => {
  at(c, o.rx || RX, 0, -1, q => B.man(q, { ...kneelM, breath: Math.sin(t * 5) * 3, tw: 3, tilt: D.sway(t, 3), ...o.him, e: face(t, 21, { sad: 1, smile: .2, eye: .95, tear: .8, wet: 1, gy: -.05, ...o.he }) }, RUN));
  at(c, o.wx || WX, 0, 1, q => B.woman(q, { ...carry(t, { wet: 1, dy: 126, e: o.kidE, propN: o.wProp }), sit: 'kneel', hy: 246 - 126, sway: Math.sin(t * 2) * 3 - 3, tilt: D.sway(t, 6), ...o.her, e: face(t, 1, { sad: 1, smile: -.4, eye: 1, gy: .1, tear: 1, ...o.she }) }, WIFE)); if (o.over) o.over(c); });
const g21 = WD('L21', 3), g21b = WD('L21', 7);
shot('s6h', { lines: [['L21', .4]], dur: () => .4 + g21 - .05, sfx: [['pant', 0, .5, { d: 1.4 }]], bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const cam = D.hand(D.cam({ x: 792, y: -236, z: 1.52 }, { x: 792, y: -250, z: 1.66 }, E.s(u / T0.dur)), t);
  reunion(ctx, cv, cam, t, { him: { ...hug, aN: { to: [66, -196], bend: 1, ang: -.4 }, aF: { to: [80, -214], bend: 1, ang: -.4 }, lean: .16, propM: treasure({ dy: 0 }) }, he: { open: talk('L21', t), smile: -.05, squint: .2 }, she: { open: .15 } }); finish(ctx, t, { v: .75 });
});
shot('s6i', { dur: () => g21b - g21, bed: 'tender' }, (ctx, u, T0, t, cv) => { // bare, bleeding feet
  const cam = D.hand(D.cam({ x: 1014, y: -76, z: 3.5 }, { x: 1002, y: -74, z: 3.8 }, u / T0.dur), t, .8); reunion(ctx, cv, cam, t, { him: { ...hug, aN: { to: [66, -196] }, aF: { to: [80, -214] } } }); finish(ctx, t, { v: .85 });
});
shot('s6j', { dur: () => len('L21') - g21b + .05 + .35, sfx: [['rustle', .05, .6]], bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const g = seg(u, 0, .45, E.back), cam = D.hand(D.cam({ x: 806, y: -286, z: 1.95 }, { x: 806, y: -294, z: 2.1 }, E.s(u / T0.dur)), t, .8);
  reunion(ctx, cv, cam, t, { him: { lean: .12, noNear: true, aF: { to: [66, -196], bend: 1 }, hF: 'hold', propM: treasure({ med: 0 }) }, he: { open: talk('L21', t), smile: .35 }, she: { gy: .3, smile: -.2, eye: 1.1 },
    over: c => at(c, RX, 0, -1, q => B.man(q, { ...kneelM, lean: .12, aN: { to: [lerp(60, 112, g), lerp(-200, -292, g)], bend: 1, ang: -.45 }, hN: 'hold', onlyArm: 1, propN: (y, A) => { Q.medicine(y, A.hN[0] + 20, A.hN[1] + 24, 1.12, Math.sin(t * 9) * .05); glow(y, A.hN[0] + 20, A.hN[1], 90, '#ffffff', .22 * g); } }, RUN)) }); finish(ctx, t, { v: .75 });
});
// "Nasi pun ada... Abang dah makan."
const g22 = WD('L22', 5);
shot('s6k', { lines: [['L22', .25]], tail: 1.55, sfx: T0 => [['rustle', .1, .6], ['growl', T0.L22.e + .12, 1.25]], bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const e = T0.L22.e, g = seg(u, .05, .55, E.io), lie = seg(u, T0.L22.s + g22 - .1, T0.L22.s + g22 + .25), after = seg(u, e + .15, e + .5), cam = D.hand(D.cam({ x: 858, y: -308, z: 2.2 }, { x: 866, y: -314, z: 2.6 }, E.s(u / T0.dur)), t, .8), q = u - e - .12, him = { lean: .12, tilt: lerp(0, .06, lie) + after * .05 };
  reunion(ctx, cv, cam, t, { him: { ...him, noNear: true, noFar: true }, he: { open: talk('L22', t), smile: lerp(.45, .85, lie) - after * .35, eye: lerp(.95, .7, lie), gx: lerp(.4, -.3, after), gy: lerp(-.05, .55, Math.max(lie * .4, after)), tear: 1, squint: lie * .3, drops: [clamp((u - 1.4) / 1.8)].filter(d => d > 0 && d < 1) },
    over: c => at(c, RX, 0, -1, y => { const w = noise(t * 12, 2) * 1.2, A = [lerp(56, 100, g), lerp(-200, -266, g)]; B.man(y, { ...kneelM, ...him, aN: { to: [A[0] + 10, A[1] + 6], bend: 1, ang: -.05 }, hN: 'open', onlyArm: 1, propN: (z, B2) => { Q.nasi(z, B2.hN[0] + 18, B2.hN[1] - 20 + w, .98); glow(z, B2.hN[0] + 18, B2.hN[1] - 24, 120, '#ffd38a', .3 * g); } }, RUN); }) });
  if (q > 0 && q < 1.5) { const p = toScreen(cam, RX - 20, -150), al = env(q, 0, 1.5, .12, .4); ctx.save(); ctx.globalAlpha = al; ctx.translate(p[0] + 20, p[1] - 20); ctx.rotate(-.08 + Math.sin(q * 34) * .025); S.label(ctx, 'krukkk…', 0, 0, 92, '#ffe9a6', 1, { font: 'Brush', stroke: 18 }); ctx.restore(); } finish(ctx, t, { v: .8 });
});
// "Abang tipu..." : she breaks down and they hold each other
shot('s6l', { lines: [['L23', .55]], tail: 2.1, sfx: T0 => [['sob', .1, .5], ['sob', T0.L23.e + .5, .45]], bed: 'tender' }, (ctx, u, T0, t, cv) => {
  const h = seg(u, T0.L23.e - .1, T0.L23.e + .75, E.io), cam = D.hand(D.cam({ x: 792, y: -288, z: 1.98 }, { x: 782, y: -306, z: 2.42 }, seg(u, .3, T0.dur + .2, E.io)), t, .8), sob = Math.sin(t * 9) * (1.4 - .5 * h);
  reunion(ctx, cv, cam, t, { rx: lerp(RX, 862, h), wx: lerp(WX, 702, h), him: { lean: lerp(.1, .2, h), tilt: lerp(0, .2, h), aN: { to: [84, -214], bend: 1, ang: .2 }, hN: 'relax', noNear: h > .02, aF: { to: [lerp(90, 146, h), lerp(-206, -230, h)], bend: 1 }, hF: 'relax', breath: sob }, he: { eye: lerp(.9, .06, h), smile: .1, tear: 1, noBlink: 1, drops: [((u * .7) % 1)] },
    her: { lean: lerp(.02, .12, h), tilt: lerp(.02, .16, h) + sob * .004, aN: h > .02 ? undefined : undefined }, she: { open: Math.max(talk('L23', t), h * .12), smile: -.75, eye: lerp(.72, .05, h), tear: 1, noBlink: h > .3, drops: [((u * .62) % 1), ((u * .62 + .5) % 1)] }, kidE: { eye: 0, smile: lerp(-.4, .2, h) },
    over: c => { if (h > .02) at(c, lerp(RX, 862, h), 0, -1, q => B.man(q, { ...kneelM, lean: lerp(.1, .2, h), aN: { to: [lerp(84, 176, h), lerp(-214, -210, h)], bend: 1, ang: lerp(.2, -.12, h) }, hN: 'relax', onlyArm: 1 }, RUN)); } }); S.particles(ctx, t, 18, '#ffe2b0', { r: 3, v: 16, sd: 21 }); finish(ctx, t, { v: .7 });
});
