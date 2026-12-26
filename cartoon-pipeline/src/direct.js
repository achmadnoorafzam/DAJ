'use strict';
// Director: turns the voice timeline into shots, lip-sync, caption cues, transitions and an audio cue sheet.
const fs = require('fs'), path = require('path');
const U = require('./util'), S = require('./stage');
const { clamp, lerp, seg, hash, noise, E } = U;
const FPS = 30;
const SCRIPT = require('../voice/script.json');
const TF = path.join(__dirname, '..', 'voice', 'timeline.json');
const V = fs.existsSync(TF) ? JSON.parse(fs.readFileSync(TF, 'utf8')) : {};

// ---- lines: duration, word times and loudness envelope (60 Hz) -----------------
const LINES = {};
for (const L of SCRIPT.lines) {
  const v = V[L.id], toks = L.text.split(/\s+/); let dur = v ? v.dur : L.text.length / 13 + .2, words = v && v.words;
  if (!words) { const n = toks.reduce((a, w) => a + w.length + 1, 0); let p = 0; words = toks.map(w => { const s = p / n * dur; p += w.length + 1; return { w, s, e: p / n * dur - .03 }; }); }
  LINES[L.id] = { ...L, dur, words, env: v ? v.env : null, at: null };
}
const D = id => LINES[id].dur;                    // spoken length
const WD = (id, i) => LINES[id].words[i].s;       // start of word i inside the line
// mouth opening of a line at absolute time t
function talk(id, t) {
  const L = LINES[id]; if (L.at === null) return 0; const u = t - L.at; if (u < -.04 || u > L.dur + .08) return 0;
  if (!L.env) { const w = L.words.find(w => u >= w.s && u <= w.e); return w ? .35 + .5 * Math.abs(Math.sin(u * 17 + w.s * 5)) : 0; }
  const p = u * 60, i = Math.floor(p), a = L.env[i] || 0, b = L.env[i + 1] || 0; return clamp(lerp(a, b, p - i));
}
const said = (id, t, i) => { const L = LINES[id]; return L.at === null ? -1 : t - (L.at + (i === undefined ? 0 : L.words[i].s)); }; // seconds since a word started

// ---- shots -----------------------------------------------------------------
const SHOTS = []; let clock = 0;
/* shot(id, {lines:[[id, start]], dur|tail, tr:{x|black|white|slide: seconds}, sfx:[[name, at, gain, opt]]}, draw)
   draw(ctx, u, T, t, canvas)  u = seconds inside the shot, T = {id:{s,e}, dur}, t = absolute seconds */
function shot(id, o, draw) {
  const T = {}; let last = 0;
  for (const [lid, st] of o.lines || []) { const L = LINES[lid], s = typeof st === 'string' ? last + parseFloat(st) : st; T[lid] = { s, e: s + L.dur }; L.at = clock + s; last = s + L.dur; }
  T.dur = o.dur !== undefined ? (typeof o.dur === 'function' ? o.dur(T) : o.dur) : last + (o.tail === undefined ? .3 : o.tail);
  SHOTS.push({ id, t0: clock, t1: clock + T.dur, T, tr: o.tr || {}, sfx: (typeof o.sfx === 'function' ? o.sfx(T) : o.sfx) || [], bed: o.bed || null, draw, cap: o.cap || {} }); clock += T.dur;
}
const total = () => clock;

// ---- captions: split every line into short two-line cues ----------------------------
let CUES = null; const mctx = U.createCanvas(8, 8).getContext('2d');
function cues() {
  if (CUES) return CUES; CUES = []; mctx.font = '66px NunitoBlack'; const width = a => mctx.measureText(a.map(w => w.w).join(' ')).width;
  for (const id in LINES) {
    const L = LINES[id]; if (L.at === null) continue; const W = L.words.map(w => ({ w: w.w, s: w.s + L.at, e: w.e + L.at })); let cur = []; const out = [];
    W.forEach((w, i) => { cur.push(w); const nx = W[i + 1], end = /[.,?!]$/.test(w.w), full = /[.?!]$/.test(w.w); if (!nx || (full && cur.length > 1) || (end && width(cur) > 560) || width([...cur, nx]) > 1420) { out.push(cur); cur = []; } });
    for (let k = 1; k < out.length; k++) if (out[k].length === 1 && !/[.?!]$/.test(out[k - 1][out[k - 1].length - 1].w)) { out[k].unshift(out[k - 1].pop()); }
    out.forEach((c, k) => { const nx = out[k + 1]; CUES.push({ id, who: L.who, words: c, s: c[0].s - .04, e: nx ? nx[0].s - .05 : L.at + L.dur + .22 }); });
  }
  CUES.sort((a, b) => a.s - b.s); for (let i = 1; i < CUES.length; i++) if (CUES[i - 1].e > CUES[i].s - .02) CUES[i - 1].e = CUES[i].s - .02; return CUES;
}

// ---- small acting helpers -----------------------------------------------------
const blink = (t, sd = 1) => { const p = 2.7 + hash(sd) * 1.1, k = Math.floor(t / p), b = (k + .25 + hash(k * 3.7 + sd) * .6) * p, d = Math.abs(t - b); return d < .085 ? d / .085 * .9 + .05 : 1; };
const breath = (t, sd = 0, k = 1) => Math.sin(t * 1.9 + sd) * 1.6 * k;
const sway = (t, sd = 0, k = 1) => noise(t * .5, sd) * .03 * k;
const mix3 = (a, b, k) => { const o = {}; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) o[q] = lerp(a[q] || 0, b[q] || 0, k); return o; };
const cam = (a, b, k) => ({ x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: a.z * Math.pow(b.z / a.z, k), r: lerp(a.r || 0, b.r || 0, k), sx: lerp(a.sx || 0, b.sx || 0, k), sy: lerp(a.sy || 0, b.sy || 0, k) });
const hand = (c, t, k = 1) => ({ ...c, x: c.x + noise(t * .55, 11) * 5 * k / c.z, y: c.y + noise(t * .47, 23) * 5 * k / c.z, r: (c.r || 0) + noise(t * .4, 31) * .0035 * k }); // hand-held drift
const shake = (c, a, t) => ({ ...c, x: c.x + noise(t * 27, 3) * a, y: c.y + noise(t * 25, 5) * a });

// ---- frame -----------------------------------------------------------------------
const TMP = S.mk();
function frame(cv, f) {
  const ctx = cv.getContext('2d'), t = f / FPS; let i = SHOTS.findIndex(s => t < s.t1 - 1e-6); if (i < 0) i = SHOTS.length - 1; const s = SHOTS[i], u = t - s.t0, tr = s.tr, p = SHOTS[i - 1];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; ctx.fillStyle = '#05030c'; ctx.fillRect(0, 0, S.W, S.H);
  const run = (sh, c, uu) => { const x = c.getContext('2d'); x.save(); sh.draw(x, uu, sh.T, sh.t0 + uu, c); x.restore(); };
  if (tr.x && p && u < tr.x) { run(p, cv, p.T.dur + u); TMP.x.setTransform(1, 0, 0, 1, 0, 0); TMP.x.globalAlpha = 1; TMP.x.fillStyle = '#05030c'; TMP.x.fillRect(0, 0, S.W, S.H); run(s, TMP.c, u); ctx.save(); ctx.globalAlpha = E.s(u / tr.x); ctx.drawImage(TMP.c, 0, 0); ctx.restore(); }
  else if (tr.slide && p && u < Math.abs(tr.slide)) { const k = E.io(u / Math.abs(tr.slide)), d = Math.sign(tr.slide) * S.W; run(p, TMP.c, p.T.dur + u); const A = TMP.c; const B = S.buf('slide'); run(s, B.c, u); ctx.save(); const m = Math.sin(k * Math.PI) * 26; if (m > 1) ctx.filter = `blur(${m * .35}px)`; ctx.drawImage(A, -d * k, 0); ctx.drawImage(B.c, d * (1 - k), 0); ctx.restore(); }
  else run(s, cv, u);
  if (tr.black && u < tr.black) S.fade(ctx, 1 - E.s(u / tr.black)); if (tr.white && u < tr.white) S.fade(ctx, Math.pow(1 - u / tr.white, 1.6), '#ffffff');
  const n = SHOTS[i + 1]; if (n && n.tr.out && t > s.t1 - n.tr.out) S.fade(ctx, E.s((t - s.t1 + n.tr.out) / n.tr.out));
  for (const c of cues()) if (t >= c.s - .1 && t <= c.e + .05) S.caption(ctx, t, c, s.cap);
  return { t, id: s.id };
}
const cueSheet = () => ({ fps: FPS, dur: clock, lines: Object.values(LINES).filter(l => l.at !== null).map(l => ({ id: l.id, who: l.who, at: l.at, dur: l.dur })), shots: SHOTS.map(s => ({ id: s.id, t0: s.t0, t1: s.t1 })), sfx: SHOTS.flatMap(s => s.sfx.map(([n, a, g, o]) => ({ n, t: s.t0 + a, g: g === undefined ? 1 : g, ...(o || {}) }))), beds: SHOTS.filter(s => s.bed).map(s => ({ t0: s.t0, t1: s.t1, bed: s.bed })) });

module.exports = { FPS, LINES, D, WD, talk, said, shot, SHOTS, total, cues, blink, breath, sway, mix3, cam, hand, shake, frame, cueSheet };
