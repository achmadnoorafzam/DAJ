'use strict';
// Reusable staging: lighting presets, full weather scene, carried child, common poses.
const U = require('./util'), S = require('./stage'), T = require('./sets'), B = require('./body'), Q = require('./props'), H = require('./heads'), P = require('./paint'), D = require('./direct');
const { TAU, clamp, lerp, E, seg, kf, env, hash, noise, mix, alpha, dark, light, lin, rad, glow, line, spline, circ, poly, rrect, cel, Path2D } = U; const { W, H: HH, at, toScreen, inCam } = S;
const { blink, breath, sway } = D;

// face expression with natural blinks and tiny eye darts
const face = (t, sd, e) => { const k = e.noBlink ? 1 : blink(t, sd); const o = { ...e, wt: t }; o.eye = (e.eye === undefined ? 1 : e.eye) * k; o.gx = (e.gx || 0) + noise(t * .9, sd + 40) * .12; o.gy = (e.gy || 0) + noise(t * .8, sd + 50) * .08; return o; };

// child held in the arms: spreads into a woman pose
const carry = (t, o = {}) => { const dy = o.dy || 0, by = o.by === undefined ? 46 : o.by; return {
  aN: { to: [88, -256 + dy + breath(t, 1, .8)], bend: 1, ang: -.1 }, hN: 'hold', aF: { to: [76, -300 + dy] },
  propB: (c, A) => { c.save(); c.translate(A.hip[0] + 42, A.hip[1] - 104 + by + breath(t, 1, .8)); Q.bundle(c, { sw: o.sw || 0, wet: o.wet }); c.restore(); if (o.propB) o.propB(c, A); },
  propN: (c, A) => { c.save(); c.translate(A.hip[0] + 42, A.hip[1] - 104 + by + breath(t, 1, .8)); Q.bundleHead(c, H, { eye: 0, fever: 1, blush: .5, smile: -.4, cry: 1, sad: 1, wt: t, ...(o.e || {}) }, { sw: o.sw || 0, wet: o.wet, hr: (o.hr === undefined ? -.3 : o.hr) + Math.sin(t * 2.4) * .02 }); c.restore(); if (o.propN) o.propN(c, A); } }; };

// ---- rainy road, night ------------------------------------------------------------
const NIGHT = (cam, o = {}) => ({ mul: o.mul || '#8f9ed6', keys: [...(o.warm === undefined || o.warm ? [{ x: toScreen(cam, -330, -430)[0], y: toScreen(cam, -330, -430)[1], r: 520 * cam.z, c: '#ffcf8a', a: .8 }] : []), ...(o.keys || [])], rims: [{ dx: -5 * cam.z ** .6, dy: 2, c: o.rimC || '#cfe2ff', a: o.rim === undefined ? .75 : o.rim, b: 2 }, { dx: 4 * cam.z ** .6, dy: 2, c: o.rimL || '#ffc98a', a: o.rimLa === undefined ? .35 : o.rimLa, b: 2 }] });
/* road(ctx, cv, cam, t, o, draw) : o = {stop, car:{x,face,roll,lamp,brake}, lit, shadow, flash, rain, refl, front, far(ctx)} */
function road(ctx, cv, cam, t, o, draw) {
  const fl = o.flash || 0; T.rainRoad.back(ctx, cam, t, { flash: fl }); if (o.stop !== false) T.rainRoad.stop(ctx, cam, t); if (o.far) o.far(ctx);
  if (o.car) { S.actors(ctx, cam, { mul: '#8e9ac8', rims: [{ dx: 0, dy: 4, c: '#b9ccff', a: .5, b: 1 }] }, c => at(c, o.car.x, -4, o.car.face, q => Q.car(q, o.car.roll || 0, { cabin: o.car.cabin || 0, brake: o.car.brake || 0 }))); if (o.car.lamp) inCam(ctx, cam, c => at(c, o.car.x, -4, o.car.face, q => Q.carLight(q, o.car.lamp))); }
  if (draw) S.actors(ctx, cam, o.lit || NIGHT(cam, o.night), draw, { shadow: o.shadow, blur: o.blur });
  if (o.after) o.after(ctx);
  const gy = toScreen(cam, 0, 0)[1]; if (gy < HH - 30 && o.refl !== 0) S.reflect(ctx, cv, gy, t, { a: o.refl || .42, h: Math.min(620, HH - gy + 40) });
  if (gy < HH) S.splashes(ctx, t, gy + 8, HH, Math.round(46 / Math.sqrt(cam.z)), 1);
  if (o.rain !== 0) S.rain(ctx, t, { n: o.rain || 1, ang: o.ang || .16, w: o.rainW || 1 }); if (o.front) T.rainRoad.front(ctx, cam, t);
  if (fl) S.wash(ctx, '#dfe9ff', fl * .34, 'screen');
}
const finish = (ctx, t, o = {}) => { S.vignette(ctx, o.v === undefined ? .6 : o.v); S.grainPass(ctx, Math.round(t * 30), o.g === undefined ? .05 : o.g); };

// Haris' umbrella behind his body, envelope in the near hand
const haris = (t, o = {}) => ({ breath: breath(t, 3), lean: o.lean || 0, tilt: sway(t, 9) + (o.tilt || 0), aF: { to: [44, -338 + breath(t, 3, .6)], bend: 1 }, hF: 'fist', propF: o.umb === 0 ? null : (c, A) => Q.umbrella(c, A.hF[0], A.hF[1], (o.ur || -.05) + sway(t, 4, .5), '#1c1f2e', 1.04, 306), ...o.p });

module.exports = { face, carry, NIGHT, road, finish, haris };
