'use strict';
// Side-view puppets. Local space: origin = ground point under the hips, facing right, y up is negative.
// pose = { hy (hip drop), lean, neck, tilt, fN:[x,y,ang], fF:[x,y,ang], aN:{to:[x,y],bend}|{a,b}, aF:…, hN, hF (hand types), … }
const U = require('./util');
const H = require('./heads');
const { Path2D, TAU, clamp, lerp, mix, alpha, dark, light, shift, minus, and, spline, limb, line, circ, cel, rrect, poly, rot, add, ik, M, xf, lin, rad } = U;

// ---- hands: wrist at 0,0; fingers along +x ----
function hand(ctx, x, y, ang, type, skin, s = 1, flip = 1) {
  const ink = mix(skin, '#3a1518', .78), sh = mix(skin, '#a03c2e', .26);
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s * flip);
  const L = (a, b, c, d, e, f) => { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(c, d, e, f); ctx.strokeStyle = alpha(ink, .7); ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.stroke(q); };
  if (type === 'fist' || type === 'hold') {
    const p = new Path2D(); p.moveTo(-3, -10); p.bezierCurveTo(6, -15, 22, -16, 28, -9); p.bezierCurveTo(33, -3, 32, 8, 27, 12); p.bezierCurveTo(20, 17, 6, 14, -3, 10); p.closePath();
    cel(ctx, p, skin, { sh, ink, lw: 2.6, dx: -2, dy: -4 });
    L(18, -13, 23, -9, 21, -5); L(20, -5, 26, -2, 22, 2); L(20, 3, 25, 6, 20, 9);
    const t = new Path2D(); t.moveTo(4, -9); t.bezierCurveTo(12, -13, 20, -6, 19, 0); t.bezierCurveTo(17, 5, 11, 2, 5, 0); t.closePath(); cel(ctx, t, skin, { sh: null, ink, lw: 2.2 });
  } else if (type === 'open') { // palm up, offering / receiving
    const t = new Path2D(); t.moveTo(6, -6); t.bezierCurveTo(10, -18, 17, -28, 23, -27); t.bezierCurveTo(29, -25, 25, -14, 20, -7); t.closePath(); cel(ctx, t, skin, { sh: null, ink, lw: 2.4 });
    const p = new Path2D(); p.moveTo(-3, -9); p.bezierCurveTo(8, -9, 16, -7, 24, -7); p.bezierCurveTo(34, -8, 44, -13, 50, -12); p.bezierCurveTo(56, -9, 51, -2, 43, 3); p.bezierCurveTo(32, 11, 14, 14, -3, 10); p.closePath();
    cel(ctx, p, skin, { sh, ink, lw: 2.6, dx: 0, dy: -5 });
    L(28, -3, 38, -4, 47, -9); L(24, 3, 34, 3, 42, 0);
  } else if (type === 'reach') { // fingers stretched forward
    const fs = [[-9, -.26, 25], [-3, -.08, 29], [4, .1, 27], [9, .3, 21]];
    for (const [fy, fa, fl] of fs) { const p = new Path2D(); p.roundRect(0, -4.4, fl + 6, 8.8, 4.4); const q = xf(p, M(Math.cos(fa), Math.sin(fa), -Math.sin(fa), Math.cos(fa), 17, fy * .8)); cel(ctx, q, skin, { sh, ink, lw: 2.3, dx: 0, dy: -3 }); }
    const p = new Path2D(); p.moveTo(-3, -9); p.bezierCurveTo(8, -13, 20, -13, 24, -8); p.bezierCurveTo(27, 0, 25, 9, 21, 12); p.bezierCurveTo(12, 14, 4, 12, -3, 10); p.closePath(); cel(ctx, p, skin, { sh, ink, lw: 0, dx: 0, dy: -4 });
    ctx.strokeStyle = ink; ctx.lineWidth = 2.6; const e1 = new Path2D(); e1.moveTo(-3, -9); e1.bezierCurveTo(6, -12, 14, -13, 20, -11); e1.moveTo(-3, 10); e1.bezierCurveTo(6, 12, 14, 14, 20, 12); ctx.stroke(e1);
    const t = new Path2D(); t.moveTo(4, -8); t.bezierCurveTo(8, -20, 18, -28, 24, -25); t.bezierCurveTo(28, -21, 20, -14, 15, -7); t.closePath(); cel(ctx, t, skin, { sh: null, ink, lw: 2.3 });
  } else if (type === 'point') {
    const f = new Path2D(); f.roundRect(16, -11, 34, 9, 4.5); cel(ctx, f, skin, { sh, ink, lw: 2.4, dx: 0, dy: -3 });
    const p = new Path2D(); p.moveTo(-3, -10); p.bezierCurveTo(6, -14, 18, -14, 24, -9); p.bezierCurveTo(30, -2, 28, 10, 22, 13); p.bezierCurveTo(14, 15, 4, 13, -3, 10); p.closePath(); cel(ctx, p, skin, { sh, ink, lw: 2.6, dx: -2, dy: -4 });
    L(16, -1, 23, 0, 21, 4); L(14, 6, 21, 8, 17, 11);
  } else { // relaxed
    const p = new Path2D(); p.moveTo(-3, -9); p.bezierCurveTo(8, -13, 22, -12, 32, -5); p.bezierCurveTo(39, 0, 41, 9, 37, 13); p.bezierCurveTo(32, 17, 26, 13, 20, 13); p.bezierCurveTo(12, 14, 4, 13, -3, 9); p.closePath();
    cel(ctx, p, skin, { sh, ink, lw: 2.6, dx: -1, dy: -4 }); L(22, 1, 30, 3, 34, 11); L(20, 6, 26, 8, 28, 13);
    const t = new Path2D(); t.moveTo(6, 4); t.bezierCurveTo(12, 6, 22, 12, 22, 18); t.bezierCurveTo(18, 22, 10, 18, 3, 11); t.closePath(); cel(ctx, t, skin, { sh: null, ink, lw: 2.2 });
  }
  ctx.restore();
}

// ---- feet: ankle at 0,0; toe along +x ----
function shoe(ctx, x, y, ang, kind, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  const s = o.s || 1; ctx.scale(s, s);
  if (kind === 'bare') {
    const skin = o.skin, ink = mix(skin, '#3a1518', .78);
    const p = new Path2D(); p.moveTo(-12, -14); p.bezierCurveTo(-13, 0, -20, 10, -17, 18); p.bezierCurveTo(-12, 23, 0, 20, 12, 21); p.bezierCurveTo(26, 23, 44, 23, 48, 18); p.bezierCurveTo(50, 11, 40, 9, 32, 5); p.bezierCurveTo(20, -1, 13, -6, 12, -14); p.closePath();
    cel(ctx, p, skin, { sh: mix(skin, '#a03c2e', .28), ink, lw: 2.8, dx: 0, dy: -5 });
    for (const [a, b] of [[41, 12], [35, 10.5]]) { const q = new Path2D(); q.moveTo(a, b); q.quadraticCurveTo(a + 2, b + 4, a + 1, b + 8); ctx.strokeStyle = alpha(ink, .6); ctx.lineWidth = 1.8; ctx.stroke(q); }
    if (o.cut) { ctx.strokeStyle = 'rgba(176,32,38,.9)'; ctx.lineWidth = 3; ctx.lineCap = 'round'; const q = new Path2D(); q.moveTo(20, 6); q.lineTo(31, 13); q.moveTo(-8, 12); q.lineTo(2, 15); ctx.stroke(q); }
  } else if (kind === 'leather') {
    const p = new Path2D(); p.moveTo(-15, -16); p.bezierCurveTo(-16, -2, -22, 8, -20, 17); p.lineTo(52, 17); p.bezierCurveTo(58, 8, 44, 3, 32, 0); p.bezierCurveTo(22, -4, 15, -8, 15, -16); p.closePath();
    cel(ctx, p, '#2a1d1c', { sh: '#140c0c', ink: '#0a0606', lw: 2.6, dx: 0, dy: -5 });
    ctx.strokeStyle = 'rgba(255,225,200,.65)'; ctx.lineWidth = 3; ctx.lineCap = 'round'; const q = new Path2D(); q.moveTo(26, 3); q.quadraticCurveTo(38, 6, 46, 10); ctx.stroke(q);
    cel(ctx, poly([-21, 17], [54, 17], [54, 22], [0, 22], [-4, 22], [-6, 24], [-21, 24]), '#120a0a', { sh: null, lw: 2, ink: '#050303' });
  } else if (kind === 'school') {
    const p = new Path2D(); p.moveTo(-15, -14); p.bezierCurveTo(-17, 0, -21, 8, -19, 16); p.lineTo(44, 16); p.bezierCurveTo(50, 6, 38, 1, 28, -1); p.bezierCurveTo(18, -4, 14, -8, 14, -14); p.closePath();
    cel(ctx, p, '#fbfbfd', { sh: '#c3cbe0', ink: '#4a5170', lw: 2.6, dx: 0, dy: -5 });
    ctx.strokeStyle = '#8f9ab8'; ctx.lineWidth = 2.4; const q = new Path2D(); for (let i = 0; i < 3; i++) { q.moveTo(12 + i * 7, -9 + i * 4); q.lineTo(20 + i * 6, -3 + i * 3 - 6); } ctx.stroke(q);
    cel(ctx, rrect(-21, 15, 68, 8, 3), '#e6e9f4', { sh: '#aab3cf', lw: 2.2, ink: '#4a5170', dy: -3, dx: 0 });
  } else if (kind === 'flat') {
    const c = o.c || '#7c4a5a'; const p = new Path2D(); p.moveTo(-14, -2); p.bezierCurveTo(-18, 6, -18, 12, -15, 18); p.lineTo(40, 18); p.bezierCurveTo(46, 8, 34, 5, 24, 3); p.bezierCurveTo(14, 4, 4, 4, -14, -2); p.closePath();
    const skin = o.skin, k = new Path2D(); k.moveTo(-11, -16); k.lineTo(11, -16); k.bezierCurveTo(12, -4, 20, 2, 28, 6); k.lineTo(-13, 8); k.closePath(); cel(ctx, k, skin, { sh: mix(skin, '#a03c2e', .26), ink: mix(skin, '#3a1518', .78), lw: 2.4 });
    cel(ctx, p, c, { lw: 2.6, dx: 0, dy: -4 });
  } else { // work shoe, torn or not
    const c = o.c || '#6d6258'; const p = new Path2D(); p.moveTo(-16, -18); p.bezierCurveTo(-17, -2, -22, 6, -20, 16); p.lineTo(48, 16); p.bezierCurveTo(54, 6, 44, 0, 31, -2); p.bezierCurveTo(20, -5, 15, -10, 15, -18); p.closePath();
    cel(ctx, p, c, { lw: 2.8, dx: 0, dy: -5 });
    ctx.strokeStyle = '#d9cdb8'; ctx.lineWidth = 2.6; ctx.lineCap = 'round'; const q = new Path2D(); q.moveTo(14, -9); q.lineTo(22, -14); q.moveTo(20, -5); q.lineTo(28, -10); q.moveTo(26, -2); q.lineTo(33, -7); ctx.stroke(q);
    if (kind === 'torn') {
      const g = new Path2D(); g.moveTo(34, 4); g.lineTo(40, 1); g.lineTo(45, 5); g.lineTo(50, 6); g.lineTo(51, 14); g.lineTo(42, 13); g.lineTo(37, 11); g.closePath(); ctx.fillStyle = '#2a1714'; ctx.fill(g);
      cel(ctx, circ(45, 10, 6, 5), o.skin || '#c98a5b', { lw: 2, sh: null });
      ctx.save(); ctx.translate(20, 17); ctx.rotate(.16); cel(ctx, rrect(-2, 0, 36, 7, 3), '#c9b48f', { lw: 2.2, sh: null }); ctx.restore();
      cel(ctx, rrect(-22, 15, 44, 8, 3), '#c9b48f', { sh: '#957f5d', lw: 2.2, dy: -3, dx: 0 });
      ctx.strokeStyle = '#efe3c8'; ctx.lineWidth = 2.4; const st = new Path2D(); st.moveTo(4, -2); st.lineTo(9, 8); st.moveTo(9, -3); st.lineTo(3, 8); ctx.stroke(st);
      cel(ctx, rrect(-13, 0, 15, 11, 2), '#8a94a0', { lw: 1.8, sh: null });
    } else cel(ctx, rrect(-22, 15, 72, 8, 3), '#c9b48f', { sh: '#957f5d', lw: 2.2, dy: -3, dx: 0 });
  }
  ctx.restore();
}

// resolve one arm into joints (shoulder s in local space)
function armJoints(s, spec, l1, l2, dflt) {
  spec = spec || dflt;
  if (spec.to) { const r = ik(s, spec.to, l1, l2, spec.bend === undefined ? 1 : spec.bend); return { s, e: r.m, w: r.e, ang: spec.ang !== undefined ? spec.ang : Math.atan2(r.e[1] - r.m[1], r.e[0] - r.m[0]) }; }
  const a = spec.a, b = spec.b || 0; // a: 0 = hanging down, + = forward; b: elbow flex (forward)
  const e = add(s, rot([0, l1], -a)), w = add(e, rot([0, l2], -(a + b)));
  return { s, e, w, ang: spec.ang !== undefined ? spec.ang : Math.atan2(w[1] - e[1], w[0] - e[0]) };
}

// ---------------------------------------------------------------- grown man
const MAN = { hip: 268, th: 124, sh: 118, torso: 186, ua: 86, fa: 80 };
function man(ctx, pose, c) {
  const B = MAN, hy = pose.hy || 0, lean = pose.lean || 0, skin = c.skin;
  const hip = [pose.hx || 0, -B.hip + hy];
  const T = (x, y) => add(hip, rot([x, y], lean));
  const neck = T(2, -B.torso), sho = T(-2, -B.torso + 24), shF = T(8, -B.torso + 26);
  const fN = pose.fN || [-14, 0, 0], fF = pose.fF || [16, 0, 0];
  const legs = (f, z) => { const an = [f[0] - 6 * Math.cos(f[2] || 0), -23 + f[1]]; const h = add(hip, [z ? 4 : -2, 6]); return Object.assign(ik(h, an, B.th, B.sh, pose.kb === undefined ? -1 : pose.kb), { h, r: f[2] || 0 }); };
  let LN = legs(fN, 0), LF = legs(fF, 1);
  if (pose.cross) { // bersila: cross-legged on the floor
    LN = { h: add(hip, [-2, 8]), m: [hip[0] + 104, -30], e: [hip[0] + 30, -20], r: .5 }; LF = { h: add(hip, [6, 4]), m: [hip[0] + 92, -48], e: [hip[0] + 62, -18], r: .3 };
  }
  const AN = armJoints(sho, pose.aN, B.ua, B.fa, { a: .12, b: .25 }), AF = armJoints(shF, pose.aF, B.ua, B.fa, { a: -.05, b: .3 });
  const A = { hip, neck, sho, shF, hN: AN.w, hF: AF.w, hNa: AN.ang, hFa: AF.ang, eN: AN.e, eF: AF.e, head: null };

  const leg = (L, far) => {
    const k = far ? .22 : 0, pc = dark(c.pants, k);
    const cuff = c.rolled ? .72 : 1; const an = [lerp(L.m[0], L.e[0], cuff), lerp(L.m[1], L.e[1], cuff)];
    if (c.rolled || c.shoe === 'bare') { const sk = far ? dark(skin, .2) : skin; cel(ctx, limb(L.m, U.mid(L.m, L.e, .5), L.e, 15, 14, 10.5), sk, { sh: mix(sk, '#a03c2e', .26), ink: mix(sk, '#3a1518', .78), lw: 2.8, dx: -4, dy: 0 }); }
    shoe(ctx, L.e[0], L.e[1], L.r, c.shoe, { skin: far ? dark(skin, .2) : skin, cut: c.cut, c: c.shoeC });
    const p = limb(L.h, L.m, an, 33, c.slim ? 21 : 23, c.slim ? 16 : 19);
    cel(ctx, p, pc, { dx: -8, dy: -2, lw: 3 });
    if (c.crease && !far) line(ctx, [add(L.h, [6, 24]), add(L.m, [7, 0]), add(an, [4, -8])], light(c.pants, .16), 2);
    if (c.patch && !far) { ctx.save(); ctx.translate(...L.m); ctx.rotate(Math.atan2(an[1] - L.m[1], an[0] - L.m[0]) - Math.PI / 2 + .1); cel(ctx, rrect(-12, -16, 25, 27, 3), c.patch, { sh: null, lw: 2, ink: dark(c.pants, .5) }); ctx.strokeStyle = 'rgba(255,240,210,.8)'; ctx.lineWidth = 1.8; ctx.setLineDash([4, 3.4]); ctx.stroke(rrect(-9, -13, 19, 21, 2)); ctx.setLineDash([]); ctx.restore(); }
  };
  const arm = (Ar, far, type, flip) => {
    const sk = far ? dark(skin, .16) : skin, cl = far ? dark(c.top, .2) : c.top;
    if (c.long) {
      if (type !== 'none') hand(ctx, Ar.w[0], Ar.w[1], Ar.ang, type || 'relax', sk, 1, flip);
      const cu = U.mid(Ar.e, Ar.w, .93); cel(ctx, limb(U.mid(Ar.e, Ar.w, .72), cu, Ar.w, 14, 14, 13), '#f7f5f2', { lw: 2.4, sh: '#c9c6d2', dx: -3, dy: -3 });
      if (c.watch && !far) { cel(ctx, limb(U.mid(Ar.e, Ar.w, .96), Ar.w, add(Ar.w, rot([4, 0], Ar.ang)), 13, 13, 12.5), '#e2b13c', { lw: 2.2, sh: '#a87716', dx: -3, dy: -3 }); }
      cel(ctx, limb(Ar.s, Ar.e, U.mid(Ar.e, Ar.w, .84), 27, 20.5, 16.5), cl, { dx: -6, dy: -5, lw: 3, hi: c.hi && !far ? c.hi : null, hdx: 5, hdy: 4 });
    } else {
      cel(ctx, limb(Ar.s, Ar.e, Ar.w, 19, 15.5, 11.5), sk, { sh: mix(sk, '#a03c2e', .28), ink: mix(sk, '#3a1518', .78), lw: 2.8, dx: -5, dy: -4 });
      if (type !== 'none') hand(ctx, Ar.w[0], Ar.w[1], Ar.ang, type || 'relax', sk, 1, flip);
      const m = U.mid(Ar.s, Ar.e, .4), q = U.mid(Ar.s, Ar.e, .74); cel(ctx, limb(Ar.s, m, q, 27, 25, 24), cl, { dx: -6, dy: -5, lw: 3 });
    }
  };
  const flip = pose.flipN || 1, flF = pose.flipF || 1;
  if (pose.onlyArm) { arm(AN, false, pose.hN, flip); if (pose.propN) pose.propN(ctx, A); return A; }
  if (!pose.noFar) arm(AF, true, pose.hF, flF);
  if (pose.propF) pose.propF(ctx, A);
  if (!pose.noLegs) { leg(LF, true); leg(LN, false); }
  // neck
  const nb = T(0, -B.torso + 12), hd = add(neck, rot([9, -62], lean + (pose.neck || 0)));
  A.head = hd;
  cel(ctx, limb(nb, U.mid(nb, hd, .4), add(hd, rot([-12, 34], lean)), 25, 22, 24), dark(skin, .1), { sh: mix(dark(skin, .1), '#7d2c22', .4), ink: mix(skin, '#3a1518', .78), lw: 3, dx: -3, dy: 10 });
  // torso
  const bl = pose.breath || 0, belly = c.belly || 0;
  const t = spline([T(-33, 22), T(-31, -30), T(-40 - bl, -98), T(-37, -148), T(-20, -182), T(6, -190), T(26, -176), T(40 + bl, -138), T(42 + belly + bl, -92), T(38 + belly, -40), T(36, 24), T(2, 30)], true, .5);
  cel(ctx, t, c.top, { dx: 10, dy: -4, lw: 3, hi: c.hi, hdx: -5, hdy: 4 });
  ctx.save(); ctx.clip(t);
  if (c.kind === 'tee') {
    for (const [a, b, d, e, f, g] of [[30, -34, 6, -26, -20, -30], [34, -8, 8, 0, -22, -6], [-34, -120, -16, -112, 2, -118]]) line(ctx, [T(a, b), T(d, e), T(f, g)], alpha(dark(c.top, .5), .5), 3);
    if (c.stripe) { ctx.fillStyle = c.stripe; ctx.fill(poly(T(-60, -108), T(60, -112), T(60, -92), T(-60, -88))); }
    if (c.dirt) for (const [a, b, r] of [[-14, -50, 13], [18, -120, 9], [12, -14, 11], [-22, -96, 8]]) { ctx.fillStyle = c.dirt; ctx.fill(circ(...T(a, b), r, r * .7, .4)); }
    const nk = spline([T(-22, -188), T(4, -174), T(30, -180)], false); ctx.strokeStyle = dark(c.top, .4); ctx.lineWidth = 6; ctx.stroke(nk);
  } else if (c.kind === 'suit') {
    const sh = new Path2D(); sh.moveTo(...T(8, -192)); sh.lineTo(...T(34, -180)); sh.lineTo(...T(60, -100)); sh.lineTo(...T(42, -84)); sh.closePath(); cel(ctx, sh, '#fbfaf8', { sh: '#cfcbd8', lw: 2.4, dx: 5, dy: 0 });
    if (c.tie) { const ti = new Path2D(); ti.moveTo(...T(30, -178)); ti.lineTo(...T(44, -172)); ti.lineTo(...T(56, -96)); ti.lineTo(...T(43, -84)); ti.closePath(); cel(ctx, ti, c.tie, { lw: 2.2, dx: 3, dy: 0 }); }
    const lp = new Path2D(); lp.moveTo(...T(4, -190)); lp.bezierCurveTo(...T(18, -160), ...T(34, -120), ...T(41, -78)); lp.lineTo(...T(20, -112)); lp.lineTo(...T(23, -126)); lp.lineTo(...T(8, -132)); lp.closePath(); cel(ctx, lp, light(c.top, .1), { lw: 2.4, dx: 3, dy: -3 });
    line(ctx, [T(41, -78), T(40, -20), T(42, 30)], dark(c.top, .55), 3); ctx.fillStyle = '#d9b04a'; ctx.fill(circ(...T(35, -62), 4)); ctx.fill(circ(...T(35, -32), 4));
    cel(ctx, poly(T(2, -122), T(18, -126), T(17, -110), T(3, -106)), c.pocket || '#a8323c', { lw: 1.6, sh: null });
    line(ctx, [T(-30, -40), T(-12, -30), T(6, -34)], alpha('#000', .25), 3);
  } else if (c.kind === 'melayu') {
    for (let i = 0; i < 4; i++) { ctx.fillStyle = '#e8d9b0'; ctx.fill(circ(...T(33, -160 + i * 24), 3.4)); }
    line(ctx, [T(22, -186), T(25, -120), T(27, -70)], dark(c.top, .4), 2.6); line(ctx, [T(34, -34), T(6, -26), T(-20, -30)], alpha(dark(c.top, .5), .5), 3);
  }
  if (c.wet) { ctx.fillStyle = 'rgba(20,34,70,.22)'; ctx.fillRect(hip[0] - 200, hip[1] - 260, 400, 400); }
  ctx.restore();
  if (c.collar) { const co = new Path2D(); co.moveTo(...T(-14, -194)); co.quadraticCurveTo(...T(8, -178), ...T(36, -182)); co.lineTo(...T(32, -196)); co.quadraticCurveTo(...T(8, -200), ...T(-14, -208)); co.closePath(); cel(ctx, co, c.collar, { lw: 2.4, dx: 0, dy: -4 }); }
  if (pose.propB) pose.propB(ctx, A);
  // head
  ctx.save(); ctx.translate(...hd); ctx.rotate(lean * .35 + (pose.tilt || 0)); c.head(ctx, pose.e || {}, c.ho || {}); ctx.restore();
  // towel round the neck — the working man's signature
  if (c.towel) {
    const tw = pose.tw || 0, p = spline([T(-28, -178), T(-6, -198), T(20, -190), T(35, -164), T(45 + tw * .4, -124), T(44 + tw, -92), T(28 + tw, -92), T(24 + tw * .4, -128), T(10, -160), T(-10, -166)], true, .5);
    cel(ctx, p, '#f6f1e6', { sh: '#c9c0b4', lw: 2.6, dx: 4, dy: -4, ink: '#5b4a48' });
    ctx.save(); ctx.clip(p); for (const [y, col] of [[-106, '#3a6fb0'], [-100, '#c23b3b']]) { ctx.fillStyle = col; ctx.fill(poly(T(10, y), T(64, y - 2), T(64, y + 1.4), T(10, y + 3.4))); } ctx.restore();
  }
  if (pose.propM) pose.propM(ctx, A);
  if (!pose.noNear) arm(AN, false, pose.hN, flip);
  if (pose.propN) pose.propN(ctx, A);
  return A;
}

const LOOK = {
  rahim: { kind: 'tee', skin: '#c98a5b', top: '#4f8f8b', pants: '#5a5148', patch: '#7f93a6', shoe: 'torn', rolled: 0, towel: 1, dirt: 'rgba(120,96,70,.28)', head: H.rahim },
  rahimClean: { kind: 'tee', skin: '#c98a5b', top: '#5b8f7a', pants: '#5a5148', patch: '#7f93a6', shoe: 'bare', towel: 0, head: H.rahim },
  rahimOld: { kind: 'melayu', skin: '#c08457', top: '#e9e2d0', pants: '#6a5f55', shoe: 'work', towel: 0, belly: 6, head: H.rahim, ho: { old: 1, kopiah: 1 } },
  haris: { kind: 'suit', skin: '#e3b48c', top: '#27314f', hi: '#44527c', pants: '#1f2742', crease: 1, slim: 1, shoe: 'leather', long: 1, watch: 1, tie: '#8f2230', collar: '#fbfaf8', head: H.rich },
};

// ---------------------------------------------------------------- woman in baju kurung + tudung
const WOM = { hip: 246, th: 112, sh: 112, torso: 166, ua: 78, fa: 76 };
function flowers(ctx, T, c, n, box, seed) {
  const r = U.rng(seed);
  for (let i = 0; i < n; i++) {
    const x = box[0] + r() * (box[2] - box[0]), y = box[1] + (i + r() * .8) / n * (box[3] - box[1]), s = 4.2 + r() * 2.4, a = r() * 6;
    const p = new Path2D(); for (let k = 0; k < 5; k++) { const q = T(x + Math.cos(a + k * TAU / 5) * s, y + Math.sin(a + k * TAU / 5) * s); p.moveTo(q[0] + s * .72, q[1]); p.arc(q[0], q[1], s * .72, 0, TAU); }
    ctx.fillStyle = c; ctx.fill(p); ctx.fillStyle = 'rgba(255,214,120,.95)'; ctx.fill(circ(...T(x, y), s * .55));
  }
}
function woman(ctx, pose, c) {
  const B = WOM, hy = pose.hy || 0, lean = pose.lean || 0, skin = c.skin;
  const hip = [pose.hx || 0, -B.hip + hy], T = (x, y) => add(hip, rot([x, y], lean));
  const neck = T(2, -B.torso), sho = T(-4, -B.torso + 26), shF = T(8, -B.torso + 28);
  const fN = pose.fN || [-10, 0, 0], fF = pose.fF || [14, 0, 0], sw = pose.sk || 0;
  const AN = armJoints(sho, pose.aN, B.ua, B.fa, { a: .15, b: .35 }), AF = armJoints(shF, pose.aF, B.ua, B.fa, { a: .1, b: .5 });
  const hd = add(neck, rot([8, -58], lean + (pose.neck || 0)));
  const A = { hip, neck, sho, shF, hN: AN.w, hF: AF.w, hNa: AN.ang, hFa: AF.ang, head: hd };
  const arm = (Ar, far, type, flip) => {
    const sk = far ? dark(skin, .16) : skin, ct = c.sleeve || c.top, cl = far ? dark(ct, .2) : ct;
    hand(ctx, Ar.w[0], Ar.w[1], Ar.ang, type || 'relax', sk, .86, flip);
    if (!far && c.ring) { const q = add(Ar.w, rot([24, 1], Ar.ang)); cel(ctx, circ(q[0], q[1], 3.4, 4.6, Ar.ang), '#e8c25a', { lw: 1.6, sh: null }); }
    const p = limb(Ar.s, Ar.e, U.mid(Ar.e, Ar.w, .9), 24, 20, 20.5); cel(ctx, p, cl, { dx: -6, dy: -6, lw: 3 });
    const q0 = U.mid(Ar.e, Ar.w, .84), q1 = U.mid(Ar.e, Ar.w, .98), n = rot([0, 1], Math.atan2(Ar.w[1] - Ar.e[1], Ar.w[0] - Ar.e[0]));
    line(ctx, [add(q0, [n[0] * 19, n[1] * 19]), add(q1, [0, 0]), add(q0, [-n[0] * 19, -n[1] * 19])], c.trim, 4);
  };
  const foot = (f, far) => shoe(ctx, f[0] - 4, -22 + f[1], f[2] || 0, c.shoe || 'flat', { skin: far ? dark(skin, .18) : skin, c: far ? dark(c.shoeC, .2) : c.shoeC, s: .92 });
  if (pose.onlyArm) { arm(AN, false, pose.hN, pose.flipN || 1); if (pose.propN) pose.propN(ctx, A); return A; }
  if (!pose.noFar) arm(AF, true, pose.hF, pose.flipF || 1);
  if (pose.propF) pose.propF(ctx, A);
  if (pose.sit === 'floor' || pose.sit === 'kneel') {
    const kn = pose.sit === 'kneel', y0 = hip[1];
    shoe(ctx, hip[0] - (kn ? 128 : 92), -16, kn ? 1.35 : .25, 'bare', { skin: dark(skin, .1), s: .8 });
    const s = kn ? spline([[hip[0] - 26, y0 + 2], [hip[0] + 28, y0 + 2], [hip[0] + 44, y0 + 56], [hip[0] + 58, -20], [hip[0] + 50, 2], [hip[0] - 40, 4], [hip[0] - 132, 2], [hip[0] - 128, -34], [hip[0] - 62, -58], [hip[0] - 44, y0 + 44]], true, .5)
      : spline([[hip[0] - 30, y0 - 4], [hip[0] + 24, y0 - 8], [hip[0] + 84, -66], [hip[0] + 126, -34], [hip[0] + 116, 0], [hip[0] + 20, 5], [hip[0] - 80, 3], [hip[0] - 88, -22], [hip[0] - 50, -40]], true, .5);
    cel(ctx, s, c.kain, { dx: -6, dy: -10, lw: 3 }); ctx.save(); ctx.clip(s);
    for (const q of kn ? [[[hip[0] - 10, y0], [hip[0] - 4, y0 + 60], [hip[0] - 30, 0]], [[hip[0] + 18, y0], [hip[0] + 28, y0 + 60], [hip[0] + 20, 0]]] : [[[hip[0] + 10, y0], [hip[0] + 60, -40], [hip[0] + 40, 4]], [[hip[0] - 20, y0 + 10], [hip[0] + 10, -20], [hip[0] - 30, 4]]]) line(ctx, q, alpha(dark(c.kain, .5), .45), 3.4);
    ctx.restore();
  }
  if (pose.sit === 'chair') {
    const y0 = hip[1], x0 = hip[0]; foot([x0 + 104, 0, 0], true); foot([x0 + 88, 0, 0], false);
    const s = spline([[x0 - 32, y0 - 4], [x0 + 24, y0 - 14], [x0 + 92, y0 - 8], [x0 + 122, y0 + 22], [x0 + 128, -60], [x0 + 122, -26], [x0 + 62, -24], [x0 + 56, y0 + 74], [x0 + 20, y0 + 44], [x0 - 34, y0 + 38]], true, .45);
    cel(ctx, s, c.kain, { dx: -6, dy: -9, lw: 3 }); ctx.save(); ctx.clip(s); for (const q of [[[x0 + 90, y0 + 6], [x0 + 86, y0 + 70], [x0 + 88, -24]], [[x0 + 112, y0 + 20], [x0 + 108, y0 + 80], [x0 + 110, -24]]]) line(ctx, q, alpha(dark(c.kain, .5), .45), 3.4); ctx.strokeStyle = c.trim; ctx.lineWidth = 4; const h = new Path2D(); h.moveTo(x0 + 50, -36); h.lineTo(x0 + 136, -36); ctx.stroke(h); ctx.restore();
  }
  if (!pose.sit) {
    foot(fF, true); foot(fN, false);
    // skirt (kain): hem follows both feet
    const lo = Math.min(fN[0], fF[0]), hi = Math.max(fN[0], fF[0]), hem = -26, kF = Math.min(0, Math.min(fN[1], fF[1]) * .55);
    const kn = [Math.max(28, hi * .72 + 20), -112 + hy * .3], bk = [Math.min(-30, lo * .7 - 18), -112 + hy * .3];
    const s = new Path2D(); s.moveTo(...T(-24, 4)); s.bezierCurveTo(bk[0] - 2, -190, bk[0] - 4, -140, ...bk); s.bezierCurveTo(bk[0] - 4 + sw * .4, -80, lo - 30 + sw, -56, lo - 30 + sw * 1.3, hem + (fN[0] < fF[0] ? fN[1] : fF[1]) * .5);
    s.quadraticCurveTo((lo + hi) / 2 + sw * .6, hem + 12, hi + 28 + sw * .3, hem + (fN[0] < fF[0] ? fF[1] : fN[1]) * .5);
    s.bezierCurveTo(hi + 26 + sw * .2, -60, kn[0] + 6, -88, ...kn); s.bezierCurveTo(kn[0] + 2, -150, kn[0] - 4, -190, ...T(24, 4)); s.closePath();
    cel(ctx, s, c.kain, { dx: 11, dy: -3, lw: 3 });
    ctx.save(); ctx.clip(s); for (const k of [.28, .55, .78]) line(ctx, [T(lerp(-26, 28, k), 0), [lerp(bk[0], kn[0], k), -110], [lerp(lo - 26, hi + 24, k) + sw * .8, hem + 6]], alpha(dark(c.kain, .5), .45), 3.4);
    ctx.strokeStyle = c.trim; ctx.lineWidth = 4; const hm = new Path2D(); hm.moveTo(lo - 34 + sw * 1.3, hem - 9 + (fN[0] < fF[0] ? fN[1] : fF[1]) * .5); hm.quadraticCurveTo((lo + hi) / 2 + sw * .6, hem + 2, hi + 34, hem - 9 + (fN[0] < fF[0] ? fF[1] : fN[1]) * .5); ctx.stroke(hm); ctx.restore();
  }
  // tunic
  const kx = clamp((Math.max(fN[0], fF[0]) + Math.min(fN[0], fF[0])) / 2, -20, 30), sp = clamp((Math.max(fN[0], fF[0]) - Math.min(fN[0], fF[0])) * .16, 0, 26);
  const ty = pose.sit === 'kneel' ? 62 : pose.sit ? 34 : 92;
  const p = spline([T(-29, 0), T(-26, -46), T(-34, -104), T(-32, -138), T(-14, -164), T(8, -168), T(26, -152), T(39, -112), T(35, -66), T(30, -30), T(36, 14), T(42 + sp + kx * .5, ty - 8), T(4 + kx * .6 + sw * .5, ty + 6), T(-40 - sp + kx * .4 + sw * .8, ty - 6), T(-36, 34)], true, .5);
  cel(ctx, p, c.top, { dx: 10, dy: -4, lw: 3 });
  ctx.save(); ctx.clip(p); flowers(ctx, T, c.flower, 26, [-44, -150, 46, ty], c.seed || 5);
  for (const [a, b, d, e, f, g] of [[28, -34, 8, -26, -16, -34], [30, 0, 22, 40, 30, ty], [-20, 4, -22, 40, -24 + sw * .5, ty]]) line(ctx, [T(a, b), T(d, e), T(f, g)], alpha(dark(c.top, .5), .42), 3.4);
  if (c.coat) { }
  if (c.wet) { ctx.fillStyle = 'rgba(20,34,70,.2)'; ctx.fillRect(hip[0] - 200, hip[1] - 260, 400, 420); }
  ctx.restore();
  ctx.save(); ctx.clip(p); ctx.strokeStyle = c.trim; ctx.lineWidth = 5; ctx.stroke(spline([T(60 + sp + kx * .5, ty - 14), T(4 + kx * .6 + sw * .5, ty - 2), T(-60 - sp + kx * .4 + sw * .8, ty - 13)], false)); ctx.restore();
  if (c.coat) { // doctor's coat for the grown-up daughter
    const k = spline([T(-34, 4), T(-31, -50), T(-39, -108), T(-35, -146), T(-12, -168), T(8, -168), T(20, -150), T(26, -110), T(20, -60), T(18, -10), T(22, 40), T(26, 74), T(-10, 80), T(-46 + sw * .5, 74), T(-42, 36)], true, .5);
    cel(ctx, k, '#fbfcff', { sh: '#c4cde4', dx: 10, dy: -4, lw: 3, ink: '#4a5475' });
    line(ctx, [T(20, -150), T(26, -104), T(18, -50), T(20, 30), T(25, 72)], '#8f9bbd', 3); cel(ctx, rrect(...T(-22, 0), 24, 28, 3), '#eef1fa', { lw: 2, sh: null, ink: '#8f9bbd' });
    line(ctx, [T(-10, 0), T(-10, -10)], '#2d6fb8', 4);
  }
  if (pose.propB) pose.propB(ctx, A);
  if (c.stet) { ctx.strokeStyle = '#39415c'; ctx.lineWidth = 5; ctx.lineCap = 'round'; }
  if (!pose.noNear && pose.armUnder !== false) arm(AN, false, pose.hN, pose.flipN || 1);
  if (pose.propM) pose.propM(ctx, A);
  ctx.save(); ctx.translate(...hd); ctx.rotate(lean * .35 + (pose.tilt || 0)); H.aisyah(ctx, pose.e || {}, Object.assign({ sway: pose.sway || 0, lift: pose.lift || 0, skin, scarf: c.scarf, inner: c.inner, wet: c.wet, old: c.old, pin: c.pin, len: c.len }, c.ho || {})); ctx.restore();
  if (c.stet) { const d = spline([T(26, -140), T(40, -112), T(34, -84)], false); ctx.strokeStyle = '#39415c'; ctx.lineWidth = 5; ctx.stroke(d); cel(ctx, circ(...T(33, -78), 9), '#cfd6e6', { lw: 2.4, ink: '#39415c' }); }
  if (pose.armOver) { arm(AN, false, pose.hN, pose.flipN || 1); }
  if (pose.propN) pose.propN(ctx, A);
  return A;
}
const WLOOK = {
  aisyah: { skin: '#e8b48a', scarf: '#c9697f', inner: '#7d3a52', top: '#8a5a86', kain: '#6b4270', trim: '#d9a36a', flower: 'rgba(240,190,200,.85)', shoeC: '#6d4a3c', ring: 1, pin: '#f0cf7a', seed: 5 },
  aisyahOld: { skin: '#deaa83', scarf: '#d59aa6', inner: '#8d5a68', top: '#7d8fb3', kain: '#5f7096', trim: '#efd7a1', flower: 'rgba(255,240,240,.85)', shoeC: '#6d4a3c', ring: 1, pin: '#f0cf7a', old: 1, seed: 9 },
  alyaDr: { skin: '#eab98f', scarf: '#6fa8b8', inner: '#3f6d80', top: '#d98b7a', kain: '#4a5f7d', trim: '#b9c4de', flower: 'rgba(255,240,230,.7)', shoeC: '#3c4560', coat: 1, sleeve: '#f4f6fc', stet: 1, pin: '#f7f0da', seed: 12 },
};

// ---------------------------------------------------------------- little girl
const KID = { hip: 112, th: 48, sh: 46, torso: 84, ua: 42, fa: 38 };
function kid(ctx, pose, c) {
  const B = KID, hy = pose.hy || 0, lean = pose.lean || 0, skin = c.skin, hip = [pose.hx || 0, -B.hip + hy], T = (x, y) => add(hip, rot([x, y], lean));
  const neck = T(1, -B.torso), sho = T(-3, -B.torso + 16), shF = T(6, -B.torso + 17), fN = pose.fN || [-8, 0, 0], fF = pose.fF || [10, 0, 0], sw = pose.sk || 0;
  const AN = armJoints(sho, pose.aN, B.ua, B.fa, { a: .2, b: .3 }), AF = armJoints(shF, pose.aF, B.ua, B.fa, { a: .05, b: .3 }), hd = add(neck, rot([5, -46], lean + (pose.neck || 0)));
  const A = { hip, neck, sho, hN: AN.w, hF: AF.w, hNa: AN.ang, head: hd };
  const leg = (f, far) => { const sk = far ? dark(skin, .16) : skin, h = add(hip, [far ? 4 : -4, 2]), r = ik(h, [f[0] - 2, -16 + f[1]], B.th, B.sh, -1); cel(ctx, limb(h, r.m, r.e, 13, 10.5, 8.5), sk, { sh: mix(sk, '#a03c2e', .26), ink: mix(sk, '#3a1518', .78), lw: 2.6, dx: -3, dy: 0 });
    if (c.sock) cel(ctx, limb(U.mid(r.m, r.e, .45), U.mid(r.m, r.e, .7), r.e, 10.5, 10, 9.5), '#ffffff', { sh: '#c8cfe2', lw: 2.4, ink: '#4a5170', dx: -3, dy: 0 }); shoe(ctx, r.e[0], r.e[1], f[2] || 0, c.shoe || 'bare', { skin: sk, s: .72, c: '#c9584f' }); };
  const arm = (Ar, far, type, flip) => { const sk = far ? dark(skin, .16) : skin, cl = far ? dark(c.top, .18) : c.top; cel(ctx, limb(Ar.s, Ar.e, Ar.w, 11, 9.5, 7.5), sk, { sh: mix(sk, '#a03c2e', .26), ink: mix(sk, '#3a1518', .78), lw: 2.6, dx: -3, dy: -3 }); hand(ctx, Ar.w[0], Ar.w[1], Ar.ang, type || 'relax', sk, .62, flip); cel(ctx, limb(Ar.s, U.mid(Ar.s, Ar.e, .3), U.mid(Ar.s, Ar.e, .55), 17, 17.5, 15), cl, { lw: 2.8, dx: -4, dy: -4 }); };
  if (!pose.noFar) arm(AF, true, pose.hF, 1);
  if (!pose.noLegs) { leg(fF, true); leg(fN, false); }
  if (pose.propF) pose.propF(ctx, A);
  cel(ctx, limb(T(0, -B.torso + 8), T(2, -B.torso - 2), add(hd, [-6, 26]), 13, 11.5, 13), dark(skin, .08), { sh: mix(skin, '#a03c2e', .4), ink: mix(skin, '#3a1518', .78), lw: 2.6, dx: -2, dy: 6 });
  const d = spline([T(-17, -6), T(-19, -40), T(-19, -66), T(-8, -80), T(6, -81), T(17, -68), T(22, -42), T(19, -10), T(34 + sw * .3, 26), T(38 + sw * .5, 42), T(2 + sw, 48), T(-36 + sw * 1.4, 42), T(-31 + sw, 24)], true, .5);
  cel(ctx, d, c.top, { dx: 7, dy: -3, lw: 2.8 });
  ctx.save(); ctx.clip(d); if (c.dots) { const r = U.rng(3); ctx.fillStyle = c.dots; for (let i = 0; i < 24; i++) ctx.fill(circ(...T(-38 + r() * 80, -78 + i * 5.2), 3)); }
  line(ctx, [T(-24, -10), T(2, -6), T(26, -12)], c.sash, 7); line(ctx, [T(-6, 0), T(-10 + sw * .7, 46)], alpha(dark(c.top, .5), .4), 2.6); line(ctx, [T(12, 0), T(20 + sw * .5, 46)], alpha(dark(c.top, .5), .4), 2.6); ctx.restore();
  const co = new Path2D(); co.moveTo(...T(-9, -83)); co.quadraticCurveTo(...T(6, -62), ...T(20, -72)); co.quadraticCurveTo(...T(14, -84), ...T(2, -86)); co.closePath(); cel(ctx, co, '#fff6ea', { lw: 2.2, sh: null });
  if (pose.propM) pose.propM(ctx, A);
  ctx.save(); ctx.translate(...hd); ctx.rotate(lean * .3 + (pose.tilt || 0)); ctx.scale(.78, .78); H.alya(ctx, pose.e || {}, { sway: pose.sway || 0, wet: c.wet, skin }); ctx.restore();
  if (!pose.noNear) arm(AN, false, pose.hN, pose.flipN || 1);
  if (pose.propN) pose.propN(ctx, A);
  return A;
}
const KLOOK = { alya: { skin: '#eab98f', top: '#f0b64c', sash: '#e06a4f', dots: 'rgba(255,250,235,.9)', shoe: 'bare' } };

// feverish child asleep on her back (origin = floor under the pillow)
function lying(ctx, e, o = {}) {
  const br = Math.sin((o.t || 0) * 2.6) * 2.4;
  cel(ctx, spline([[-74, -4], [-70, -38], [-10, -48], [58, -40], [66, -6], [0, 3]], true, .5), '#e8eef6', { sh: '#aebbd2', lw: 3, dx: 0, dy: -9 });
  ctx.save(); ctx.translate(2, -74); ctx.rotate(-1.42 + (o.nod || 0)); ctx.scale(.82, .82); H.alya(ctx, e, { noTail: true }); ctx.restore();
  cel(ctx, limb([84, -46], [128, -36 + br], [170, -30 + br], 13, 10, 8), '#eab98f', { sh: '#c98a63', lw: 2.6, ink: '#6b3a2a' });
  const b = spline([[66, -54], [120, -72 + br], [190, -70 + br * 1.4], [270, -58], [360, -48], [392, -52], [414, -24], [410, 3], [240, 5], [70, 4], [58, -24]], true, .5), c = '#8b4a2b';
  cel(ctx, b, c, { sh: '#5d2d1a', dx: -4, dy: -14, lw: 3.2, ink: '#2e140c', hi: '#b87343', hdx: 2, hdy: 8 }); ctx.save(); ctx.clip(b);
  for (let i = 0; i < 13; i++) for (let j = 0; j < 3; j++) { const x = 72 + i * 28 + (j % 2) * 14, y = -58 + j * 25 + br * .6; ctx.strokeStyle = 'rgba(240,205,140,.85)'; ctx.lineWidth = 2.2; const q = new Path2D(); for (let k = 0; k < 4; k++) { const a = k * TAU / 4 + .4; q.moveTo(x, y); q.quadraticCurveTo(x + Math.cos(a - .5) * 10, y + Math.sin(a - .5) * 10, x + Math.cos(a) * 11, y + Math.sin(a) * 11); q.quadraticCurveTo(x + Math.cos(a + .5) * 10, y + Math.sin(a + .5) * 10, x, y); } ctx.stroke(q); ctx.fillStyle = '#f0cd8c'; ctx.fill(circ(x, y, 2.4)); }
  ctx.restore();
  if (o.cloth) { ctx.save(); ctx.translate(-14, -126); ctx.rotate(-.1); cel(ctx, rrect(-6, -5, 58, 14, 6), '#f4f8fb', { sh: '#b9cbe0', lw: 2.6, dx: 0, dy: -5, ink: '#5b6b88' }); ctx.restore(); }
}

// blend two poses (numbers and numeric arrays)
function mixPose(a, b, t) {
  const o = { ...a }; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[k], y = b[k]; if (y === undefined) continue; if (x === undefined) { o[k] = y; continue; }
    if (typeof x === 'number' && typeof y === 'number') o[k] = lerp(x, y, t); else if (Array.isArray(x) && Array.isArray(y)) o[k] = x.map((v, i) => lerp(v, y[i] === undefined ? v : y[i], t));
    else if (x && y && typeof x === 'object' && typeof y === 'object') o[k] = mixPose(x, y, t); else o[k] = t < .5 ? x : y; } return o;
}

// ---- locomotion ----
// phase in cycles; returns foot offsets [x,y,ang] for near/far feet plus hip bob
function walk(ph, st = 58, li = 20) {
  const f = p => { p = ((p % 1) + 1) % 1; if (p < .6) { const u = p / .6; return [lerp(st, -st, u), 0, u < .12 ? lerp(-.3, 0, u / .12) : u > .72 ? lerp(0, .55, (u - .72) / .28) : 0]; } const u = (p - .6) / .4; return [lerp(-st, st, U.E.s(u)), -li * Math.sin(u * Math.PI), u < .5 ? lerp(.55, .1, u * 2) : lerp(.1, -.3, u * 2 - 1)]; };
  return { fN: f(ph), fF: f(ph + .5), hy: 5 + 5 * Math.cos(ph * 2 * TAU), sw: Math.sin(ph * TAU) };
}
function run(ph, st = 92, li = 74) {
  const f = p => { p = ((p % 1) + 1) % 1; if (p < .38) { const u = p / .38; return [lerp(st * .72, -st, u), 0, u < .2 ? lerp(-.35, 0, u / .2) : u > .6 ? lerp(0, .9, (u - .6) / .4) : 0]; } const u = (p - .38) / .62; return [lerp(-st, st * .72, U.E.s(u)) + 14 * Math.sin(u * Math.PI), -li * Math.pow(Math.sin(u * Math.PI), .8) * (u < .5 ? 1 : .86), u < .55 ? lerp(.9, 1.1, u / .55) : lerp(1.1, -.35, (u - .55) / .45)]; };
  return { fN: f(ph), fF: f(ph + .5), hy: 12 + 13 * Math.cos((ph * 2 + .18) * TAU), sw: Math.sin(ph * TAU) };
}

module.exports = { hand, shoe, man, woman, kid, lying, mixPose, armJoints, LOOK, WLOOK, KLOOK, walk, run, MAN, WOM, KID, flowers };
