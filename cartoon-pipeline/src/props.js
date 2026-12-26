'use strict';
const U = require('./util');
const { Path2D, TAU, clamp, lerp, mix, alpha, dark, light, shift, minus, spline, limb, line, circ, cel, rrect, poly, rot, add, lin, rad, glow, xf, M } = U;

// brown-paper rice packet, wrapped (o.open 0..1 unfolds it)
function nasi(ctx, x, y, s = 1, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
  if (o.bag) { // thin red-striped plastic bag
    const h = new Path2D(); h.moveTo(-12, -44); h.quadraticCurveTo(-6, -78, 0, -86); h.quadraticCurveTo(8, -78, 13, -44); ctx.strokeStyle = 'rgba(240,248,255,.85)'; ctx.lineWidth = 5; ctx.stroke(h);
  }
  const b = '#c9995f', p = new Path2D();
  p.moveTo(-46, 0); p.bezierCurveTo(-50, -14, -34, -34, -14, -46); p.bezierCurveTo(-6, -52, 8, -52, 15, -45); p.bezierCurveTo(36, -32, 50, -14, 46, 0); p.bezierCurveTo(30, 6, -30, 6, -46, 0); p.closePath();
  cel(ctx, p, b, { sh: '#a5753f', dx: -7, dy: -5, lw: 3, ink: '#4f3218', hi: '#e2ba84', hdx: 6, hdy: 6 });
  line(ctx, [[-14, -45], [-20, -22], [-30, 2]], 'rgba(90,56,24,.5)', 2.4); line(ctx, [[12, -45], [6, -20], [12, 3]], 'rgba(90,56,24,.5)', 2.4); line(ctx, [[-6, -46], [16, -26], [40, -8]], 'rgba(90,56,24,.35)', 2.2);
  ctx.strokeStyle = '#c8302f'; ctx.lineWidth = 4; const r = new Path2D(); r.moveTo(-42, -17); r.quadraticCurveTo(0, -5, 43, -18); r.moveTo(-7, -48); r.quadraticCurveTo(4, -22, -4, 3); ctx.stroke(r);
  if (o.bag) {
    const q = new Path2D(); q.moveTo(-12, -46); q.bezierCurveTo(-44, -40, -62, -12, -56, 8); q.bezierCurveTo(-40, 16, 40, 16, 56, 8); q.bezierCurveTo(62, -12, 44, -40, 13, -46); q.closePath();
    ctx.fillStyle = 'rgba(235,246,255,.28)'; ctx.fill(q); ctx.strokeStyle = 'rgba(245,251,255,.8)'; ctx.lineWidth = 2.6; ctx.stroke(q);
    line(ctx, [[-40, -22], [-48, -6], [-46, 6]], 'rgba(255,255,255,.75)', 3.4); line(ctx, [[30, -32], [44, -14], [46, 2]], 'rgba(255,255,255,.55)', 2.6);
  }
  ctx.restore();
}
// opened packet with rice, egg, sambal, chicken; eat 0..1 removes food
function nasiOpen(ctx, x, y, s = 1, o = {}) {
  const eat = o.eat || 0; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const p = new Path2D(); p.moveTo(-104, -4); p.bezierCurveTo(-92, -18, -60, -16, -40, -14); p.lineTo(44, -14); p.bezierCurveTo(66, -16, 92, -20, 106, -6); p.bezierCurveTo(92, 8, 50, 14, 0, 14); p.bezierCurveTo(-50, 14, -92, 10, -104, -4); p.closePath();
  cel(ctx, p, '#c9995f', { sh: '#a5753f', dx: 0, dy: -6, lw: 3, ink: '#4f3218' });
  const g = new Path2D(); g.moveTo(-74, -6); g.bezierCurveTo(-50, -16, 50, -16, 76, -7); g.bezierCurveTo(50, 5, -50, 6, -74, -6); g.closePath(); cel(ctx, g, '#5f9a4a', { sh: '#3f7434', dx: 0, dy: -4, lw: 2.2 });
  const k = 1 - eat * .55, rr = new Path2D(); rr.moveTo(-54 * k, -7); rr.bezierCurveTo(-48 * k, -34 * k, -22, -50 * k, 2, -50 * k); rr.bezierCurveTo(26, -50 * k, 44 * k, -32 * k, 50 * k, -7); rr.closePath();
  cel(ctx, rr, '#fdf8ee', { sh: '#ddd0bf', dx: -6, dy: -5, lw: 2.6, ink: '#8b765f' });
  const r = U.rng(4); ctx.strokeStyle = 'rgba(160,140,115,.55)'; ctx.lineWidth = 2; for (let i = 0; i < 24 * k; i++) { const a = r() * 90 - 44, b = -9 - r() * 30 * k * (1 - Math.abs(a) / 60); const q = new Path2D(); q.moveTo(a * k, b); q.lineTo(a * k + 4, b - 2); ctx.stroke(q); }
  if (eat < .9) { cel(ctx, circ(32, -22, 19, 14, -.2), '#fffdf7', { sh: '#d9d6e2', dx: -3, dy: -3, lw: 2.4, ink: '#8b765f' }); cel(ctx, circ(33, -24, 8, 6.4, -.2), '#f6b52e', { sh: '#d98d16', lw: 1.8 }); }
  if (eat < .7) { const c = new Path2D(); c.moveTo(-52, -12); c.bezierCurveTo(-62, -34, -40, -50, -22, -42); c.bezierCurveTo(-8, -36, -10, -18, -22, -12); c.bezierCurveTo(-32, -7, -46, -6, -52, -12); c.closePath(); cel(ctx, c, '#c26a2c', { sh: '#8d4417', dx: -5, dy: -5, lw: 2.6, hi: '#e39a54', hdx: 4, hdy: 5 }); }
  const sb = new Path2D(); sb.moveTo(-10, -44 * k); sb.bezierCurveTo(-4, -56 * k, 14, -54 * k, 16, -44 * k); sb.bezierCurveTo(20, -36 * k, 6, -34 * k, 2, -36 * k); sb.bezierCurveTo(-4, -34 * k, -14, -38 * k, -10, -44 * k); sb.closePath(); cel(ctx, sb, '#b8261f', { sh: '#821512', lw: 2.2, dx: -2, dy: -3 });
  for (const [a, b, c] of [[62, -10, .3], [66, -14, -.3], [58, -13, .1]]) cel(ctx, circ(a, b, 9, 5, c), '#8fc36a', { sh: '#5d9444', lw: 1.8, dx: 0, dy: -2 });
  if (o.steam) { ctx.lineCap = 'round'; for (let i = 0; i < 3; i++) { const t = (o.steam * .35 + i / 3) % 1, a = Math.sin(t * Math.PI) * .38; ctx.strokeStyle = `rgba(255,250,240,${a})`; ctx.lineWidth = 7 + t * 8; const q = new Path2D(), sx = -26 + i * 26, y0 = -54 - t * 50; q.moveTo(sx, y0); q.bezierCurveTo(sx + 14 * Math.sin(o.steam + i), y0 - 16, sx - 14, y0 - 32, sx + 6, y0 - 50); ctx.stroke(q); } }
  ctx.restore();
}
function medicine(ctx, x, y, s = 1, r = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  const h = new Path2D(); h.moveTo(-10, -44); h.quadraticCurveTo(-4, -66, 1, -72); h.quadraticCurveTo(8, -66, 12, -44); ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = 5; ctx.stroke(h);
  const b = new Path2D(); b.moveTo(-16, -46); b.lineTo(18, -46); b.bezierCurveTo(30, -30, 36, -10, 32, 14); b.lineTo(-32, 14); b.bezierCurveTo(-36, -10, -28, -32, -16, -46); b.closePath();
  cel(ctx, b, '#ffffff', { sh: '#c9d6ea', dx: -5, dy: -4, lw: 3, ink: '#50627f' });
  ctx.fillStyle = '#2fa36b'; ctx.fill(rrect(-6, -30, 12, 34, 2)); ctx.fill(rrect(-17, -19, 34, 12, 2));
  ctx.restore();
}
// thick envelope stuffed with notes
function envelope(ctx, x, y, s = 1, r = 0, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  for (let i = 0; i < 4; i++) { const n = rrect(-40 + i * 3, -46 - i * 4, 74, 40, 3); cel(ctx, n, ['#7fb98b', '#8cc598', '#7fb98b', '#9ad0a4'][i], { lw: 2, ink: '#2f5b3d', sh: null }); }
  ctx.fillStyle = '#e9f5e8'; ctx.fill(circ(6, -46, 9, 8)); ctx.fillStyle = '#4f8f61'; ctx.fill(circ(6, -46, 4.6));
  cel(ctx, rrect(-50, -30, 100, 58, 5), '#e7cf9f', { sh: '#bf9d63', dx: -6, dy: -6, lw: 3, ink: '#5e4522' });
  line(ctx, [[-48, -28], [0, 4], [48, -28]], 'rgba(94,69,34,.75)', 2.8, .1);
  ctx.restore();
}
function note(ctx, x, y, r, s = 1, fl = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s * fl); cel(ctx, rrect(-24, -12, 48, 24, 2), '#8cc598', { lw: 2.2, ink: '#2f5b3d', sh: '#6aa679', dx: -3, dy: -3 }); ctx.fillStyle = '#e9f5e8'; ctx.fill(circ(0, 0, 7, 6.4)); ctx.fillStyle = '#4f8f61'; ctx.fill(circ(0, 0, 3.4)); ctx.restore(); }
function cash(ctx, x, y, s = 1, r = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s); for (let i = 5; i >= 0; i--) cel(ctx, xf(rrect(-4, -15, 62, 30, 3), M(Math.cos(-.5 + i * .17), Math.sin(-.5 + i * .17), -Math.sin(-.5 + i * .17), Math.cos(-.5 + i * .17), 0, 0)), i % 2 ? '#8cc598' : '#7fb98b', { lw: 2.2, ink: '#2f5b3d', sh: null }); ctx.restore(); }
function bouquet(ctx, x, y, s = 1, r = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  cel(ctx, poly([-8, 26], [8, 26], [46, -56], [-46, -56]), '#f3e6ee', { sh: '#cbb2c6', lw: 2.8, ink: '#6c4a62', dx: -7, dy: 0 });
  const R = U.rng(8); for (const [a, b] of [[-34, -60], [-12, -70], [12, -72], [34, -62], [-22, -84], [2, -92], [24, -84], [-2, -56]]) { cel(ctx, circ(a - 6, b + 10, 9, 5, .6), '#5a9150', { lw: 1.8, sh: null }); cel(ctx, circ(a, b, 15), '#d6304a', { sh: '#9c1a33', lw: 2.4, dx: -4, dy: -3 }); ctx.strokeStyle = '#ff8898'; ctx.lineWidth = 2.4; const q = new Path2D(); q.arc(a, b, 6, .4 + R() * 3, 4.4 + R()); ctx.stroke(q); }
  const w = new Path2D(); w.moveTo(-15, 4); w.bezierCurveTo(-34, -8, -34, 18, -13, 8); w.lineTo(13, 8); w.bezierCurveTo(34, 18, 34, -8, 15, 4); w.closePath(); cel(ctx, w, '#e2b13c', { lw: 2.2 });
  ctx.restore();
}
// velvet box with necklace / ring
function jewel(ctx, x, y, s = 1, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  cel(ctx, poly([-36, -4], [36, -4], [42, -54], [-30, -54]), '#4a1430', { lw: 2.8, sh: '#2e0a1d', dx: 0, dy: 8 }); cel(ctx, poly([-28, -10], [30, -10], [35, -48], [-24, -48]), '#f4ecf2', { lw: 1.6, sh: null, ink: '#6c4a62' });
  ctx.strokeStyle = '#e8b93f'; ctx.lineWidth = 4; const n = new Path2D(); n.moveTo(-14, -44); n.quadraticCurveTo(4, -12, 26, -44); ctx.stroke(n);
  cel(ctx, poly([-4, -30], [4, -36], [12, -30], [4, -16]), '#bfeaff', { lw: 1.8, ink: '#3d7fa8', sh: '#7cc4e8' });
  cel(ctx, rrect(-40, -6, 80, 24, 5), '#5c1a3c', { sh: '#3a0d25', lw: 2.8, dx: 0, dy: -5 }); cel(ctx, rrect(-6, 0, 12, 9, 2), '#e8b93f', { lw: 1.6, sh: null });
  const k = .5 + .5 * Math.sin(t * 5); sparkle(ctx, 4, -30, 18 + 12 * k, .6 + .4 * k); ctx.restore();
}
function sparkle(ctx, x, y, r, a = 1, c = '#ffffff') { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = c; const p = new Path2D(); for (let i = 0; i < 8; i++) { const an = i * TAU / 8, q = i % 2 ? r * .13 : r; p[i ? 'lineTo' : 'moveTo'](x + Math.cos(an) * q, y + Math.sin(an) * q); } p.closePath(); ctx.fill(p); ctx.restore(); }

// umbrella: handle grip at 0,0, canopy above
function umbrella(ctx, x, y, r = 0, c = '#1c1f2e', s = 1, h = 250) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  ctx.strokeStyle = '#0c0d14'; ctx.lineWidth = 8; ctx.lineCap = 'round'; const st = new Path2D(); st.moveTo(0, 26); st.lineTo(0, -h); ctx.stroke(st); ctx.strokeStyle = '#8d93a8'; ctx.lineWidth = 3.4; ctx.stroke(st);
  ctx.strokeStyle = '#6b3f22'; ctx.lineWidth = 9; const hk = new Path2D(); hk.moveTo(0, 14); hk.lineTo(0, 34); hk.quadraticCurveTo(-1, 50, -14, 46); ctx.stroke(hk);
  const p = new Path2D(); p.moveTo(-190, -h + 34); p.bezierCurveTo(-176, -h - 58, -80, -h - 96, 0, -h - 98); p.bezierCurveTo(80, -h - 96, 176, -h - 58, 190, -h + 34);
  p.quadraticCurveTo(160, -h + 8, 126, -h + 24); p.quadraticCurveTo(96, -h + 2, 62, -h + 20); p.quadraticCurveTo(0, -h - 4, -62, -h + 20); p.quadraticCurveTo(-96, -h + 2, -126, -h + 24); p.quadraticCurveTo(-160, -h + 8, -190, -h + 34); p.closePath();
  cel(ctx, p, c, { sh: dark(c, .45), hi: light(c, .2), hdx: -4, hdy: 10, dx: 10, dy: -14, lw: 3.4, ink: '#06060c' });
  for (const [a, b] of [[62, 34], [126, 80]]) for (const k of [-1, 1]) line(ctx, [[0, -h - 96], [k * b * .9, -h - 60], [k * a, -h + 20]], alpha('#000', .45), 2.6);
  cel(ctx, rrect(-4, -h - 114, 8, 20, 3), '#8d93a8', { lw: 2 }); ctx.restore();
}
function bananaLeaf(ctx, x, y, r = 0, s = 1, sway = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  const p = new Path2D(); p.moveTo(-30, 4); p.bezierCurveTo(-10, -70, 110, -104, 240, -66 + sway); p.bezierCurveTo(330, -40 + sway, 392, 6 + sway * 2, 420, 58 + sway * 3); p.lineTo(386, 44 + sway * 2.6); p.lineTo(372, 62 + sway * 2.6); p.lineTo(344, 34 + sway * 2); p.lineTo(318, 52 + sway * 2); p.bezierCurveTo(240, 14 + sway, 160, 10, 96, 30); p.lineTo(80, 14); p.lineTo(62, 36); p.bezierCurveTo(30, 40, -10, 30, -30, 4); p.closePath();
  cel(ctx, p, '#5da047', { sh: '#3a7631', hi: '#8cc866', hdx: -2, hdy: 12, dx: 2, dy: -12, lw: 3.4, ink: '#1c3c1a' });
  ctx.save(); ctx.clip(p); for (let i = 0; i < 17; i++) { const t = i / 16, bx = lerp(-14, 400, t), by = -22 - 34 * Math.sin(t * 2.5) + t * t * 80 + sway * t * 2; line(ctx, [[bx, by], [bx + 14, by - 26], [bx + 34, by - 60]], 'rgba(28,60,26,.35)', 2.2); line(ctx, [[bx, by], [bx + 14, by + 22], [bx + 20, by + 58]], 'rgba(28,60,26,.35)', 2.2); } ctx.restore();
  line(ctx, [[-60, 10], [0, -10], [110, -52], [230, -50 + sway], [330, -10 + sway * 1.6], [414, 54 + sway * 3]], '#c4dd8a', 7); line(ctx, [[-66, 13], [-30, 2], [4, -11]], '#7da84f', 13); ctx.restore();
}
function cement(ctx, x, y, r = 0, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
  const p = spline([[-92, -22], [-70, -36], [0, -40], [70, -36], [94, -22], [96, 14], [72, 30], [0, 36], [-72, 30], [-94, 14]], true, .5);
  cel(ctx, p, '#cbbfae', { sh: '#9b8c7a', dx: -4, dy: -10, lw: 3.2, ink: '#4a3e34', hi: '#e8dfd2', hdx: 3, hdy: 8 });
  ctx.fillStyle = '#b5423a'; ctx.fill(rrect(-52, -14, 104, 26, 3)); ctx.fillStyle = '#fff3e2'; ctx.font = '22px BalooXB'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SIMEN', 0, 1);
  line(ctx, [[-88, -20], [-80, 0], [-88, 14]], 'rgba(74,62,52,.6)', 2.6); line(ctx, [[88, -20], [80, 0], [88, 14]], 'rgba(74,62,52,.6)', 2.6); ctx.restore();
}

function wheel(ctx, x, y, r, a, o = {}) {
  cel(ctx, circ(x, y, r), o.tyre || '#1c1a20', { lw: 3, ink: '#08070a', sh: null });
  if (o.alloy) {
    cel(ctx, circ(x, y, r * .7), '#c7ccd8', { sh: '#8a90a4', lw: 2.4, ink: '#2b2d38', dx: -4, dy: -4 }); ctx.save(); ctx.translate(x, y); ctx.rotate(a);
    for (let i = 0; i < 5; i++) { ctx.rotate(TAU / 5); ctx.fillStyle = '#30323e'; ctx.fill(poly([r * .16, -r * .07], [r * .6, -r * .2], [r * .6, r * .2], [r * .16, r * .07])); } ctx.restore(); cel(ctx, circ(x, y, r * .15), '#e7ebf4', { lw: 2, sh: null, ink: '#2b2d38' });
  } else {
    ctx.strokeStyle = '#b9bcc6'; ctx.lineWidth = r * .12; ctx.stroke(circ(x, y, r * .74)); ctx.strokeStyle = 'rgba(200,205,215,.8)'; ctx.lineWidth = 1.8;
    const q = new Path2D(); for (let i = 0; i < 14; i++) { const an = a + i * TAU / 14; q.moveTo(x + Math.cos(an + .5) * r * .16, y + Math.sin(an + .5) * r * .16); q.lineTo(x + Math.cos(an) * r * .72, y + Math.sin(an) * r * .72); } ctx.stroke(q); cel(ctx, circ(x, y, r * .2), '#83868f', { lw: 2 });
  }
}
// old kapcai (underbone motorcycle), facing right, origin = ground midway between wheels
const BIKE = { seat: [-34, -148], bar: [84, -214], peg: [6, -52], rack: [-104, -158] };
function kapcai(ctx, roll = 0, o = {}) {
  const c = o.c || '#b43a34';
  wheel(ctx, -112, -54, 54, roll); wheel(ctx, 122, -54, 54, roll);
  line(ctx, [[-112, -54], [-60, -66], [-14, -74]], '#5b5e68', 11); // swingarm
  const ex = new Path2D(); ex.moveTo(0, -50); ex.lineTo(-54, -40); ex.lineTo(-156, -62); ctx.strokeStyle = '#2b2b33'; ctx.lineWidth = 17; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(ex); ctx.strokeStyle = '#aab0bc'; ctx.lineWidth = 10; ctx.stroke(ex);
  cel(ctx, spline([[-34, -92], [24, -98], [40, -74], [28, -46], [-20, -42], [-40, -62]], true, .5), '#70747f', { sh: '#474a55', lw: 3 }); cel(ctx, circ(2, -68, 15), '#9499a6', { lw: 2.4 });
  line(ctx, [[122, -54], [108, -120], [90, -186]], '#8b909c', 11); line(ctx, [[122, -54], [108, -120], [90, -186]], '#c8ccd6', 4);
  const fm = new Path2D(); fm.moveTo(72, -108); fm.bezierCurveTo(84, -122, 150, -124, 176, -84); fm.bezierCurveTo(150, -104, 112, -108, 92, -88); fm.closePath(); cel(ctx, fm, c, { lw: 3 });
  const b = new Path2D(); b.moveTo(94, -192); b.bezierCurveTo(78, -188, 66, -150, 44, -118); b.bezierCurveTo(26, -98, -6, -110, -28, -116); b.bezierCurveTo(-70, -116, -110, -128, -160, -148); b.bezierCurveTo(-150, -116, -110, -92, -62, -88); b.bezierCurveTo(-20, -84, 24, -74, 54, -78); b.bezierCurveTo(82, -84, 96, -120, 108, -168); b.closePath();
  cel(ctx, b, c, { sh: dark(c, .32), hi: light(c, .3), hdx: -3, hdy: 6, dx: -4, dy: -8, lw: 3.2 });
  const lg = new Path2D(); lg.moveTo(88, -178); lg.bezierCurveTo(74, -140, 62, -104, 50, -62); lg.lineTo(66, -58); lg.bezierCurveTo(84, -96, 100, -130, 106, -168); lg.closePath(); cel(ctx, lg, '#efe9df', { sh: '#c3b8a8', lw: 2.8 });
  ctx.fillStyle = 'rgba(70,40,24,.45)'; for (const [x, y, r] of [[-120, -122, 9], [-86, -104, 7], [70, -100, 6], [-134, -132, 5]]) ctx.fill(circ(x, y, r, r * .6, .5)); // rust
  const s = new Path2D(); s.moveTo(-142, -154); s.bezierCurveTo(-110, -168, -60, -152, -34, -152); s.bezierCurveTo(-12, -152, 8, -146, 12, -132); s.bezierCurveTo(0, -122, -40, -126, -70, -128); s.bezierCurveTo(-100, -130, -140, -138, -142, -154); s.closePath(); cel(ctx, s, '#2c2730', { sh: '#17131b', lw: 3, hi: '#554b5a', hdx: -2, hdy: 6 });
  ctx.strokeStyle = '#e9e2d6'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]); ctx.stroke(rrect(-92, -150, 26, 14, 3)); ctx.setLineDash([]); // taped seat
  line(ctx, [[-134, -152], [-158, -164], [-176, -166]], '#a7acb8', 6);
  cel(ctx, rrect(-172, -150, 18, 14, 4), '#ff5a45', { lw: 2.4, sh: '#b52a1c' });
  line(ctx, [[92, -186], [88, -212], [64, -220]], '#3a3c46', 8); line(ctx, [[72, -219], [54, -220]], '#16141a', 12); line(ctx, [[90, -210], [104, -244]], '#6b6f7c', 4); cel(ctx, circ(107, -252, 12, 9, -.3), '#54586a', { lw: 2.4 });
  const hl = new Path2D(); hl.moveTo(82, -204); hl.bezierCurveTo(96, -214, 122, -210, 126, -190); hl.bezierCurveTo(124, -176, 104, -172, 90, -178); hl.closePath(); cel(ctx, hl, c, { lw: 3 }); cel(ctx, circ(120, -190, 8, 13), '#fff3c4', { lw: 2.6, sh: '#e7c56a' });
  if (o.lamp) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = lin(ctx, 126, 0, 620, 0, [0, `rgba(255,226,150,${.5 * o.lamp})`], [1, 'rgba(255,226,150,0)']); ctx.fill(poly([124, -198], [620, -300], [620, -40], [124, -182])); ctx.restore(); glow(ctx, 124, -190, 90, '#ffe9a8', .9 * o.lamp); }
}
// rider sits on the bike: uses body.man with custom pose
function rider(ctx, B, look, roll, e, o = {}) {
  const w = o.t || 0, bob = Math.sin(w * 17) * 1.6;
  ctx.save(); ctx.translate(-44, 0);
  B.man(ctx, { hy: 268 - 158 + bob, lean: .12, noFar: false, fN: [70, -46, .05], fF: [76, -46, .05], kb: -1, aN: { to: [122, -216 + bob], bend: 1, ang: .1 }, aF: { to: [130, -218 + bob], bend: 1, ang: .1 }, hN: 'fist', hF: 'fist', e, tilt: o.tilt || 0, tw: o.tw || 0,
    propB: null }, look); ctx.restore();
}

// headlight beam + glare (drawn unlit, over the night grade)
let BEAM = null;
function carLight(ctx, L) {
  if (!BEAM) { BEAM = U.createCanvas(900, 460); const x = BEAM.getContext('2d'); x.filter = 'blur(9px)'; for (let i = 0; i < 16; i++) { const k = i / 15, a = .12 * (1 - k * .55); x.fillStyle = lin(x, 20, 0, 880, 0, [0, `rgba(226,238,255,${a})`], [.35, `rgba(214,230,255,${a * .4})`], [1, 'rgba(200,220,255,0)']); x.fill(poly([20, 206 - k * 6], [880, 206 - 40 - k * 160], [880, 206 + 30 + k * 180], [20, 214 + k * 6])); } }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, L); ctx.drawImage(BEAM, 410, -352); ctx.restore(); glow(ctx, 424, -144, 230, '#e8f2ff', L * .9); glow(ctx, 424, -144, 70, '#ffffff', L);
}
// long black luxury sedan, facing right, origin = ground centre. ~900 units long
function car(ctx, roll = 0, o = {}) {
  const c = o.c || '#15161f', L = o.lamp || 0;
  if (o.light) return carLight(ctx, o.light);
  ctx.fillStyle = 'rgba(0,0,0,.38)'; ctx.fill(circ(0, 0, 430, 20));
  const b = new Path2D(); b.moveTo(-438, -74); b.bezierCurveTo(-448, -120, -440, -168, -418, -186); b.bezierCurveTo(-370, -200, -310, -204, -262, -208);
  b.bezierCurveTo(-190, -272, -120, -296, -20, -298); b.bezierCurveTo(84, -298, 140, -264, 204, -206); b.bezierCurveTo(300, -198, 392, -184, 428, -158); b.bezierCurveTo(446, -136, 448, -96, 444, -66); b.lineTo(-430, -58); b.closePath();
  cel(ctx, b, c, { sh: '#08080d', dx: -4, dy: -34, lw: 4, ink: '#030306', hi: '#4b5068', hdx: 0, hdy: 9 });
  // windows
  const w = new Path2D(); w.moveTo(-226, -208); w.bezierCurveTo(-166, -258, -110, -278, -24, -280); w.bezierCurveTo(70, -280, 116, -252, 166, -208); w.closePath();
  ctx.fillStyle = lin(ctx, -200, -290, 120, -200, [0, '#3c4c68'], [.5, '#1b2336'], [1, '#55698c']); ctx.fill(w); ctx.strokeStyle = '#aeb6c8'; ctx.lineWidth = 4; ctx.stroke(w);
  ctx.save(); ctx.clip(w); if (o.cabin) { ctx.fillStyle = `rgba(255,190,110,${.55 * o.cabin})`; ctx.fillRect(-260, -300, 460, 120); } ctx.fillStyle = 'rgba(255,255,255,.16)'; ctx.fill(poly([-120, -300], [-70, -300], [-140, -200], [-190, -200])); ctx.fill(poly([60, -300], [84, -300], [14, -200], [-10, -200])); ctx.restore();
  ctx.strokeStyle = '#030306'; ctx.lineWidth = 12; line(ctx, [[-40, -282], [-44, -206]], '#0b0c12', 13); line(ctx, [[-150, -250], [-138, -206]], '#0b0c12', 8);
  // body lines
  line(ctx, [[-416, -166], [-200, -176], [100, -176], [410, -150]], 'rgba(150,165,205,.6)', 3.4); line(ctx, [[-300, -92], [0, -90], [270, -92]], 'rgba(150,165,205,.35)', 3);
  line(ctx, [[-44, -204], [-48, -88]], 'rgba(0,0,0,.8)', 3); line(ctx, [[130, -200], [138, -92]], 'rgba(0,0,0,.8)', 3); line(ctx, [[-214, -204], [-196, -130]], 'rgba(0,0,0,.8)', 3);
  for (const x of [-92, 72]) cel(ctx, rrect(x, -164, 40, 9, 4), '#c9cfdd', { lw: 1.8, sh: null, ink: '#30323e' });
  cel(ctx, spline([[136, -216], [168, -226], [176, -206], [142, -200]], true, .5), c, { lw: 2.6, hi: '#4b5068', hdy: 5 });
  // lamps + chrome
  const hl = new Path2D(); hl.moveTo(372, -160); hl.bezierCurveTo(398, -162, 424, -154, 434, -140); hl.bezierCurveTo(428, -130, 402, -130, 380, -136); hl.closePath(); cel(ctx, hl, '#eef6ff', { sh: '#a9c2e0', lw: 3, ink: '#1b1e2a' });
  cel(ctx, rrect(-440, -166, 40, 22, 6), '#e23b34', { lw: 3, sh: '#8f1712' }); cel(ctx, rrect(424, -116, 24, 34, 4), '#d5dbe8', { lw: 2.6, ink: '#1b1e2a' }); line(ctx, [[-430, -76], [440, -72]], '#aeb6c8', 5);
  for (const x of [-272, 286]) { ctx.fillStyle = '#050508'; ctx.fill(circ(x, -64, 74)); wheel(ctx, x, -60, 60, roll, { alloy: 1 }); }
  if (L) carLight(ctx, L);
  if (o.brake) glow(ctx, -424, -154, 110, '#ff3b2c', o.brake);
}

// sick child wrapped in batik in her mother's arms. origin = mother's chest. Body first, head later (over the scarf)
function bundle(ctx, o = {}) {
  const wet = o.wet, sk = '#eab98f', sw = o.sw || 0;
  for (const [d, k] of [[0, .16], [8, 0]]) cel(ctx, limb([58 + d, 62], [92 + d, 92 + d], [88 + d + sw * .3, 134 + sw * .4], 13, 10, 8), dark(sk, k), { sh: mix(sk, '#a03c2e', .3), ink: mix(sk, '#3a1518', .78), lw: 2.6, dx: -3, dy: 0 });
  const p = new Path2D(); p.moveTo(-6, -30); p.bezierCurveTo(20, -44, 54, -34, 66, -14); p.bezierCurveTo(88, 14, 100, 54, 94, 86); p.bezierCurveTo(74, 108, 20, 100, -14, 78); p.bezierCurveTo(-34, 50, -30, -10, -6, -30); p.closePath();
  const c = '#8b4a2b'; cel(ctx, p, c, { sh: '#5d2d1a', dx: -8, dy: -9, lw: 3.2, ink: '#2e140c', hi: '#b87343', hdx: 5, hdy: 6 });
  ctx.save(); ctx.clip(p);
  for (let i = 0; i < 5; i++) for (let j = 0; j < 6; j++) { const x = -30 + i * 30 + (j % 2) * 15, y = -40 + j * 27; ctx.strokeStyle = 'rgba(240,205,140,.85)'; ctx.lineWidth = 2.2; const q = new Path2D(); for (let k = 0; k < 4; k++) { const a = k * TAU / 4 + .4; q.moveTo(x, y); q.quadraticCurveTo(x + Math.cos(a - .5) * 10, y + Math.sin(a - .5) * 10, x + Math.cos(a) * 12, y + Math.sin(a) * 12); q.quadraticCurveTo(x + Math.cos(a + .5) * 10, y + Math.sin(a + .5) * 10, x, y); } ctx.stroke(q); ctx.fillStyle = '#f0cd8c'; ctx.fill(circ(x, y, 2.6)); ctx.fillStyle = 'rgba(240,205,140,.7)'; ctx.fill(circ(x + 15, y, 1.8)); }
  line(ctx, [[0, -20], [40, 10], [70, 70]], 'rgba(46,20,12,.45)', 4); line(ctx, [[-20, 20], [20, 50], [50, 96]], 'rgba(46,20,12,.4)', 4); if (wet) { ctx.fillStyle = 'rgba(20,30,70,.18)'; ctx.fillRect(-60, -60, 200, 200); } ctx.restore();
}
function bundleHead(ctx, H, e = {}, o = {}) {
  ctx.save(); ctx.translate(48, -66); ctx.rotate((o.hr === undefined ? -.3 : o.hr)); ctx.scale(.74, .74); H.alya(ctx, e, { sway: o.sw || 0, noTail: true, wet: o.wet }); ctx.restore();
  // batik hood tucked under her chin
  const p = spline([[8, -34], [30, -26], [58, -20], [84, -26], [86, -8], [60, 6], [26, 2], [4, -14]], true, .5); cel(ctx, p, '#a05a35', { sh: '#6d361f', lw: 3, ink: '#2e140c', dx: -2, dy: -7, hi: '#c98550', hdx: 2, hdy: 4 });
}
function heart(x, y, s) { const p = new Path2D(); p.moveTo(x, y + s * .9); p.bezierCurveTo(x - s * 1.5, y - s * .1, x - s * .9, y - s * 1.1, x, y - s * .35); p.bezierCurveTo(x + s * .9, y - s * 1.1, x + s * 1.5, y - s * .1, x, y + s * .9); p.closePath(); return p; }

module.exports = { nasi, nasiOpen, medicine, envelope, note, cash, bouquet, jewel, sparkle, umbrella, bananaLeaf, cement, wheel, kapcai, rider, car, carLight, bundle, bundleHead, heart, BIKE };
