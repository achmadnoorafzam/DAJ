'use strict';
/*
 * Enjin animasi deterministik 1080x1920 @30fps.
 * window.ANIM.renderFrame(t) melukis keadaan pada masa t (saat) — bergantung pada t sahaja,
 * jadi bingkai boleh dirender dalam apa-apa susunan (render.cjs menangkap setiap bingkai).
 */
(function () {
  const FPS = 30;

  // ======================= KANDUNGAN =======================
  // Teks datang daripada assets/kandungan.json (tidak di-commit; lihat kandungan.contoh.json).
  const K = window.KANDUNGAN;
  if (!K) throw new Error('assets/build/kandungan.js tiada — jalankan prepare_assets.py');
  const C = {
    question: K.soalan, // 4 baris: baris 3-4 di atas jalur merah
    nama: K.nama_sasaran,
    mungkin: K.mungkin || 'MUNGKINKAH',
    // [teks, gaya]  gaya: y = teks kuning, Y = kotak kuning, g = kotak hijau, r = kotak merah
    cap1: K.kapsyen1,
    cap2: K.kapsyen2,
    cap3: K.kapsyen3,
  };
  const STEP = { cap1: 0.17, cap2: 0.2, cap3: 0.22 }; // sela antara perkataan

  // ======================= GARIS MASA (saat) =======================
  const T = {
    // babak 1: soalan
    utamaIn: 0.1, jalurIn: 0.25, p1In: 0.45, p2In: 0.6,
    q1: 0.75, q2: 1.2, band: 1.45, q3: 1.62, q4: 1.9,
    // babak 2: X pada sasaran
    focus: 3.9, tag1: 4.5, xa: 4.92, xb: 5.14, xHit: 5.36, out2: 6.65,
    // babak 3: MUNGKINKAH...
    m: 7.0, dots: [7.8, 8.05, 8.3], header: 8.85,
    // babak 4: empat gambar (masa mula setiap gambar)
    photos: [9.35, 10.6, 11.85, 13.1],
    // babak 5-7: kapsyen
    cap1: 14.85,
    s6: 18.9, panel: 19.2, cam: 19.75, camSlash: 19.98, cap2: 20.15,
    s7: 27.4, back: 27.65, cap3: 28.45,
    END: 35.5,
  };
  T.slam = T.cap3 + (C.cap3.length - 1) * STEP.cap3; // hentakan perkataan terakhir kapsyen 3

  // ======================= SUSUN ATUR =======================
  const L = {
    utama: { x: 330, y: 515 },
    p1: { x: 800, y: 362, d: 300 },
    p2: { x: 838, y: 672, d: 250 },
    q: { x: 540, y: 1140 },
    jalur: { x: 540, y: 1668 },
    p1Focus: { x: 540, y: 790, d: 540 },
    tag1: { x: 540, y: 1160 },
    mungkin: { x: 540, y: 900 },
    header: { x: 540, y: 205, w: 600 },
    slotW: 488, slotH: 420,
    slots: [[284, 510], [796, 510], [284, 954], [796, 954]],
    focus: K.fokus_grid || [[0.5, 0.3], [0.5, 0.3], [0.5, 0.3], [0.5, 0.5]], // titik fokus potongan grid
    solo: { x: 540, y: 930, maxW: 920, maxH: 1180 },
    capTop: 1204, bar: 1180,
    p1b: { x: 540, y: 420, d: 400 },
    cam: { x: 692, y: 572 },
    tag2: { x: 540, y: 700 },
    cap2Top: 836, bar2: 806,
  };
  const BORDER = 6;

  // ======================= ALAT BANTU =======================
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const ease = {
    lin: (x) => x,
    outCubic: (x) => 1 - Math.pow(1 - x, 3),
    inCubic: (x) => x * x * x,
    inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
    outBack: (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
    outBackBig: (x) => { const c1 = 2.8, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
  };
  const prog = (t, a, d, e = ease.lin) => e(clamp((t - a) / d));
  const rnd = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const bump = (x, d) => (x < 0 || x > d ? 0 : Math.sin((Math.PI * x) / d));
  const decay = (t, t0, tau) => (t < t0 ? 0 : Math.exp(-(t - t0) / tau));
  const f2 = (v) => v.toFixed(2);

  const E = {};
  const ids = ['world', 'stripes', 'lightR', 'lightB', 'lightBottom', 'sweep', 'jalur', 'utama', 'p1', 'p2', 'q',
    'q1', 'q2', 'q3', 'q4', 'bandClip', 'band', 'dimmer', 'spot', 'p1img', 'p1tint', 'xmark', 'xwa', 'xra',
    'xwb', 'xrb', 'tag1', 'mungkin', 'bar1', 'cap1', 'p1b', 'cam', 'camW', 'camR', 'tag2', 'bar2', 'cap2',
    'bar3', 'cap3', 'flashR', 'flashW', 'grain'];
  ids.forEach((id) => { E[id] = document.getElementById(id); });

  function size(el) {
    if (el.offsetWidth === undefined) { const r = el.getBoundingClientRect(); el._w = r.width; el._h = r.height; return; }
    el._w = el.offsetWidth; el._h = el.offsetHeight;
  }
  function put(el, cx, cy, s = 1, r = 0) {
    el.style.transform = `translate(${f2(cx - el._w / 2)}px, ${f2(cy - el._h / 2)}px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)})`;
  }
  function vis(el, o) {
    const v = clamp(o);
    el.style.opacity = v.toFixed(3);
    el.style.visibility = v <= 0.001 ? 'hidden' : 'visible';
  }
  function dash(el, len, p) {
    el.style.strokeDasharray = `${len} ${len}`;
    el.style.strokeDashoffset = f2(len * (1 - p));
    el.style.visibility = p <= 0 ? 'hidden' : 'inherit';
  }

  function buildCaption(el, tokens) {
    el.innerHTML = '';
    return tokens.map(([txt, cls], i) => {
      const s = document.createElement('span');
      s.className = 'tok' + (cls ? ' ' + cls : '');
      s.textContent = txt;
      s._cls = cls || '';
      if (i) el.appendChild(document.createTextNode(' '));
      el.appendChild(s);
      return s;
    });
  }
  function fitWidth(el, maxW, startPx, minPx = 24) {
    let fs = startPx;
    el.style.fontSize = fs + 'px';
    while (el.scrollWidth > maxW && fs > minPx) { fs -= 1; el.style.fontSize = fs + 'px'; }
    return fs;
  }
  function fitHeight(el, maxH, startPx, minPx = 40) {
    let fs = startPx;
    el.style.fontSize = fs + 'px';
    while (el.offsetHeight > maxH && fs > minPx) { fs -= 2; el.style.fontSize = fs + 'px'; }
    return fs;
  }
  function jagged(seed) { // tepi berus kasar untuk jalur merah
    const pts = [];
    const n = 26;
    for (let i = 0; i <= n; i++) pts.push([(i / n) * 100, 2 + rnd(seed + i) * 9]);
    for (let i = 1; i < 6; i++) pts.push([97 + rnd(seed + 50 + i) * 3, (i / 6) * 100]);
    for (let i = n; i >= 0; i--) pts.push([(i / n) * 100, 89 + rnd(seed + 100 + i) * 10]);
    for (let i = 5; i > 0; i--) pts.push([rnd(seed + 150 + i) * 3, (i / 6) * 100]);
    return 'polygon(' + pts.map(([x, y]) => `${x.toFixed(1)}% ${y.toFixed(1)}%`).join(',') + ')';
  }

  // ======================= KESAN GLOBAL =======================
  const IMPACTS = [
    { t: T.q4 + 0.08, a: 7 }, { t: T.xHit, a: 24 }, { t: T.m + 0.15, a: 8 },
    ...T.dots.map((d) => ({ t: d, a: 6 })),
    ...T.photos.map((p) => ({ t: p + 0.45, a: 6 })),
    { t: T.slam, a: 26 },
  ];
  const FLASH_W = [
    { t: 0, a: 0.55 }, { t: T.m + 0.12, a: 0.25 },
    ...T.photos.map((p) => ({ t: p + 0.45, a: 0.5 })),
    { t: T.slam, a: 0.3 },
  ];
  const FLASH_R = [{ t: T.xHit, a: 0.42 }, { t: T.slam, a: 0.35 }];
  const SWEEPS = [T.q1 - 0.05, T.m + 0.25, T.cap2 + 2.6, T.cap3 - 0.3];

  function shakeAt(t) {
    let x = 0, y = 0;
    for (const im of IMPACTS) {
      const d = t - im.t;
      if (d < 0 || d > 0.7) continue;
      const k = im.a * Math.exp(-d / 0.11);
      x += k * Math.sin(d * 2 * Math.PI * 21 + im.t * 7);
      y += k * Math.cos(d * 2 * Math.PI * 17 + im.t * 3);
    }
    return [x, y];
  }
  const sumPulse = (list, t, tau) => clamp(list.reduce((s, f) => s + f.a * decay(t, f.t, tau), 0));

  // ======================= KAD GAMBAR =======================
  const CARDS = [];
  function setupCards() {
    const sizes = window.ASSET_META.sizes;
    for (let i = 0; i < 4; i++) {
      const el = document.getElementById('c' + (i + 1));
      const [w, h] = sizes['photo' + (i + 1)];
      const s = Math.min(L.solo.maxW / w, L.solo.maxH / h);
      const solo = { cx: L.solo.x, cy: L.solo.y, w: w * s + 2 * BORDER, h: h * s + 2 * BORDER };
      const imgSolo = { x: 0, y: 0, w: w * s, h: h * s };
      const slot = { cx: L.slots[i][0], cy: L.slots[i][1], w: L.slotW, h: L.slotH };
      const cw = L.slotW - 2 * BORDER, ch = L.slotH - 2 * BORDER;
      const c = Math.max(cw / w, ch / h);
      const [fx, fy] = L.focus[i];
      const imgSlot = { x: -(w * c - cw) * fx, y: -(h * c - ch) * fy, w: w * c, h: h * c };
      CARDS.push({ el, img: el.querySelector('img'), badge: el.querySelector('.badge'), solo, imgSolo, slot, imgSlot });
    }
  }
  function soloness(j, t) {
    const p0 = T.photos[j];
    return prog(t, p0, 0.45, ease.outCubic) * (1 - prog(t, p0 + 1.0, 0.5, ease.inOutCubic));
  }
  function cardGlow(i, t) {
    let g = bump(t - (T.cap1 + 1.0 + i * 0.3), 0.5); // babak 5: berkelip satu persatu
    if (t >= T.slam) {
      g = Math.max(g, Math.exp(-(t - T.slam) / 0.5));
      const d = t - (T.slam + 0.6 + i * 0.4);
      if (d >= 0) g = Math.max(g, bump(d % 1.6, 0.6));
    }
    return clamp(g);
  }
  function cards(t) {
    CARDS.forEach((c, i) => {
      const p0 = T.photos[i];
      if (t < p0) { c.el.style.visibility = 'hidden'; return; }
      const dir = i % 2 === 0 ? -1 : 1;
      const pIn = prog(t, p0, 0.45, ease.outCubic);
      const pSlot = prog(t, p0 + 1.0, 0.5, ease.inOutCubic);
      let cx = lerp(c.solo.cx + dir * 1250, c.solo.cx, pIn);
      let cy = lerp(c.solo.cy + 80, c.solo.cy, pIn);
      let rot = lerp(dir * 12, 0, pIn);
      let s = 1 + 0.025 * prog(t, p0 + 0.45, 0.55, ease.inOutSine) * (1 - pSlot);
      cx = lerp(cx, c.slot.cx, pSlot);
      cy = lerp(cy, c.slot.cy, pSlot);
      const w = lerp(c.solo.w, c.slot.w, pSlot), h = lerp(c.solo.h, c.slot.h, pSlot);
      const ir = {
        x: lerp(c.imgSolo.x, c.imgSlot.x, pSlot), y: lerp(c.imgSolo.y, c.imgSlot.y, pSlot),
        w: lerp(c.imgSolo.w, c.imgSlot.w, pSlot), h: lerp(c.imgSolo.h, c.imgSlot.h, pSlot),
      };
      let o = 1;
      if (t >= T.s6 && t < T.back) { // keluar ke atas (babak 6)
        const pe = prog(t, T.s6 + i * 0.04, 0.42, ease.inCubic);
        cy -= 1700 * pe;
        rot += dir * 8 * pe;
        o = 1 - pe * 0.3;
      } else if (t >= T.back) { // kembali dari bawah (babak 7)
        const pr = prog(t, T.back + i * 0.08, 0.6, ease.outCubic);
        cy += (1 - pr) * 1500;
        rot += (1 - pr) * dir * 10;
      }
      const breathe = t > T.slam ? 1 + 0.012 * Math.sin((t - T.slam) * 2.4 + i) : 1;
      s *= breathe;
      const st = c.el.style;
      st.visibility = o > 0.01 && cy - h / 2 < 1920 && cy + h / 2 > 0 ? 'visible' : 'hidden';
      st.opacity = o.toFixed(3);
      st.width = f2(w) + 'px';
      st.height = f2(h) + 'px';
      st.transform = `translate(${f2(cx - w / 2)}px, ${f2(cy - h / 2)}px) rotate(${rot.toFixed(3)}deg) scale(${s.toFixed(4)})`;
      st.zIndex = String(20 + i);
      const is = c.img.style;
      is.left = f2(ir.x) + 'px'; is.top = f2(ir.y) + 'px';
      is.width = f2(ir.w) + 'px'; is.height = f2(ir.h) + 'px';
      const pb = prog(t, p0 + 0.45, 0.4);
      c.badge.style.transform = `scale(${(pb <= 0 ? 0 : ease.outBackBig(pb)).toFixed(4)})`;
      let dim = 0;
      for (let j = i + 1; j < 4; j++) dim = Math.max(dim, soloness(j, t));
      st.filter = dim > 0.001 ? `brightness(${(1 - 0.62 * dim).toFixed(3)})` : 'none';
      const g = cardGlow(i, t);
      const r = Math.round(lerp(255, 227, g)), gg = Math.round(lerp(255, 19, g)), b = Math.round(lerp(255, 43, g));
      st.borderColor = `rgb(${r},${gg},${b})`;
      st.boxShadow = `0 0 0 ${f2(5 * g)}px rgba(227,19,43,${g.toFixed(3)}), 0 0 ${f2(70 * g)}px rgba(227,19,43,${(0.85 * g).toFixed(3)}), 0 22px 50px rgba(0,0,0,.6)`;
    });
  }

  // ======================= BABAK 1 & 2 =======================
  function scene12(t) {
    const ex = prog(t, T.out2, 0.45, ease.inCubic);
    const exO = 1 - ex, exS = 1 + 0.08 * ex;
    const f = prog(t, T.focus, 0.7, ease.inOutCubic);
    const live = t < T.out2 + 0.5;

    // potret utama
    const pa = prog(t, T.utamaIn, 0.6, ease.outCubic);
    const kb = 1 + 0.045 * prog(t, 0.6, 3.3, ease.inOutSine);
    put(E.utama, lerp(-380, L.utama.x, pa) - 50 * f, L.utama.y, kb * exS);
    vis(E.utama, live ? Math.min(1, pa * 1.6) * exO : 0);

    // jalur bawah poster
    const pbst = prog(t, T.jalurIn, 0.7, ease.outCubic);
    put(E.jalur, L.jalur.x, L.jalur.y + (1 - pbst) * 260, (1.02 + 0.05 * prog(t, 0, 4.5)) * exS);
    vis(E.jalur, live ? pbst * 0.9 * exO : 0);

    // potret lelaki kedua (seperti poster asal)
    const p2 = prog(t, T.p2In, 0.45);
    put(E.p2, L.p2.x + 40 * f, L.p2.y, (p2 <= 0 ? 0 : lerp(0.2, 1, ease.outBack(p2))) * (L.p2.d / 300) * exS);
    vis(E.p2, live ? Math.min(1, p2 * 3) * exO : 0);

    // soalan
    const p1q = prog(t, T.q1, 0.5);
    E.q1.style.transform = `translateY(${f2((1 - ease.outCubic(p1q)) * 70)}px) scale(${lerp(0.7, 1, ease.outBack(p1q)).toFixed(4)})`;
    E.q1.style.opacity = Math.min(1, p1q * 3).toFixed(3);
    const p2q = prog(t, T.q2, 0.45);
    E.q2.style.clipPath = `inset(-20% ${f2(100 * (1 - p2q))}% -20% 0)`;
    E.q2.style.opacity = p2q > 0 ? '1' : '0';
    const pband = prog(t, T.band, 0.35, ease.outCubic);
    E.bandClip.style.clipPath = `inset(-10% ${f2(100 * (1 - pband))}% -10% 0)`;
    const p3q = prog(t, T.q3, 0.35, ease.outCubic);
    E.q3.style.transform = `translateX(${f2((1 - p3q) * -70)}px)`;
    E.q3.style.opacity = p3q.toFixed(3);
    const p4q = prog(t, T.q4, 0.45);
    E.q4.style.transform = `scale(${(p4q <= 0 ? 1.7 : lerp(1.7, 1, ease.outBack(p4q))).toFixed(4)})`;
    E.q4.style.opacity = Math.min(1, p4q * 3).toFixed(3);
    if (E.qm) {
      const d = t - (T.q4 + 0.35);
      const wig = d > 0 ? 16 * Math.sin(d * 2 * Math.PI * 3) * Math.exp(-d / 0.45) : 0;
      const wig2 = t > 3.0 ? 10 * Math.sin((t - 3.0) * 2 * Math.PI * 3) * Math.exp(-(t - 3.0) / 0.35) : 0;
      E.qm.style.transform = `rotate(${(wig + wig2).toFixed(2)}deg)`;
    }
    put(E.q, L.q.x, L.q.y + 30 * f, exS);
    vis(E.q, live ? exO : 0);

    // babak 2: sorotan pada sasaran
    vis(E.dimmer, live ? 0.8 * f * exO : 0);
    const pp = prog(t, T.p1In, 0.45);
    const d1 = lerp(L.p1.d, L.p1Focus.d, f);
    const px = lerp(L.p1.x, L.p1Focus.x, f), py = lerp(L.p1.y, L.p1Focus.y, f);
    const hit = decay(t, T.xHit, 0.09);
    put(E.p1, px, py, (pp <= 0 ? 0 : lerp(0.2, 1, ease.outBack(pp))) * (d1 / 300) * exS * (1 + 0.04 * hit));
    vis(E.p1, live ? Math.min(1, pp * 3) * exO : 0);
    put(E.spot, px, py, 1);
    vis(E.spot, live ? f * exO * (0.85 + 0.15 * Math.sin(t * 7)) : 0);

    // tanda X
    const LEN = 176;
    const pa1 = prog(t, T.xa, 0.2, ease.outCubic), pb1 = prog(t, T.xb, 0.2, ease.outCubic);
    dash(E.xwa, LEN, pa1); dash(E.xra, LEN, pa1); dash(E.xwb, LEN, pb1); dash(E.xrb, LEN, pb1);
    const xs = 1 + 0.22 * hit + 0.03 * (t > T.xHit + 0.4 ? Math.sin((t - T.xHit) * 5) : 0);
    E.xmark.style.transform = `scale(${xs.toFixed(4)})`;
    const gray = prog(t, T.xHit, 0.35, ease.outCubic);
    E.p1img.style.filter = gray > 0 ? `grayscale(${(0.5 * gray).toFixed(3)}) brightness(${(1 - 0.1 * gray).toFixed(3)})` : 'none';
    E.p1tint.style.background = `rgba(227,19,43,${(0.12 * gray).toFixed(3)})`;

    // label nama
    const pt = prog(t, T.tag1, 0.4);
    put(E.tag1, L.tag1.x, L.tag1.y + (1 - ease.outCubic(pt)) * 40, (pt <= 0 ? 0.5 : lerp(0.5, 1, ease.outBack(pt))) * exS);
    vis(E.tag1, live ? Math.min(1, pt * 3) * exO : 0);
  }

  // ======================= BABAK 3: MUNGKINKAH... =======================
  function scene3(t) {
    if (t < T.m - 0.05) { E.mungkin.style.visibility = 'hidden'; return; }
    const g = 1 - prog(t, T.m, 0.65);
    E.mLetters.forEach((el, i) => {
      const p = prog(t, T.m + i * 0.05, 0.32);
      el.style.opacity = (p <= 0 ? 0 : Math.min(1, p * 3)).toFixed(3);
      el.style.transform = `translateY(${f2((1 - ease.outCubic(p)) * -150)}px) scale(${lerp(1.9, 1, ease.outBack(p)).toFixed(4)})`;
      const sp = 12 * g;
      el.style.textShadow = sp > 0.3
        ? `${f2(-sp)}px 0 rgba(255,0,60,.85), ${f2(sp)}px 0 rgba(0,220,255,.85), 0 10px 0 rgba(0,0,0,.5)`
        : '';
    });
    E.mDots.forEach((el, i) => {
      const p = prog(t, T.dots[i], 0.3);
      el.style.opacity = p <= 0 ? '0' : '1';
      el.style.transform = `scale(${(p <= 0 ? 0 : ease.outBackBig(p)).toFixed(4)})`;
    });
    const jx = g > 0 ? (rnd(Math.floor(t * FPS)) - 0.5) * 30 * g : 0;
    const ph = prog(t, T.header, 0.5, ease.inOutCubic);
    const push = 1 + 0.05 * prog(t, T.m, T.header - T.m, ease.inOutSine);
    const hs = L.header.w / E.mungkin._w;
    let x = lerp(L.mungkin.x, L.header.x, ph) + jx;
    let y = lerp(L.mungkin.y, L.header.y, ph);
    const s = lerp(push, hs, ph);
    let o = 1;
    if (t >= T.s6 && t < T.back) {
      const pe = prog(t, T.s6, 0.4, ease.inCubic);
      o = 1 - pe; y -= 70 * pe;
    } else if (t >= T.back) {
      const pr = prog(t, T.back + 0.15, 0.5, ease.outCubic);
      o = pr; y -= 70 * (1 - pr);
    }
    put(E.mungkin, x, y, s);
    vis(E.mungkin, o);
  }

  // ======================= KAPSYEN =======================
  function caption(el, bar, toks, t, start, step, end, opts = {}) {
    if (t < start - 0.25 || t > end + 0.5) {
      el.style.visibility = 'hidden';
      bar.style.visibility = 'hidden';
      return;
    }
    const n = toks.length;
    const allIn = start + (n - 1) * step + 0.35;
    const hl = toks.filter((k) => k._cls);
    toks.forEach((k, i) => {
      const t0 = start + i * step;
      const big = opts.bigLast && i === n - 1;
      const p = prog(t, t0, big ? 0.45 : 0.32);
      let sc = p <= 0 ? 0 : lerp(big ? 1.8 : 0.35, 1, ease.outBack(p));
      const hIdx = hl.indexOf(k);
      if (hIdx >= 0) sc *= 1 + 0.1 * bump(t - (allIn + 0.3 + hIdx * 0.45), 0.4);
      if (big && t > t0 + 0.6) sc *= 1 + 0.035 * Math.sin((t - t0 - 0.6) * 5);
      k.style.opacity = (p <= 0 ? 0 : Math.min(1, p * 3)).toFixed(3);
      k.style.transform = `translateY(${f2((1 - ease.outCubic(p)) * 40)}px) scale(${sc.toFixed(4)})`;
    });
    const pe = prog(t, end, 0.35, ease.inCubic);
    put(el, el._cx, el._cy + 90 * pe, 1);
    vis(el, 1 - pe);
    const pb = prog(t, start - 0.2, 0.35, ease.outCubic);
    bar.style.transform = `translate(${f2(540 - bar._w / 2)}px, ${f2(bar._y - bar._h / 2 + 90 * pe)}px) scaleX(${pb.toFixed(4)})`;
    vis(bar, pb > 0 ? 1 - pe : 0);
  }

  // ======================= BABAK 6: sasaran + ikon kamera =======================
  function scene6(t) {
    if (t < T.panel || t > T.s7 + 0.6) {
      ['p1b', 'cam', 'tag2'].forEach((k) => vis(E[k], 0));
      return;
    }
    const pin = prog(t, T.panel, 0.6);
    const pout = prog(t, T.s7, 0.5, ease.inCubic);
    const dy = -760 * pout;
    put(E.p1b, L.p1b.x, L.p1b.y + dy, lerp(0.3, 1, ease.outBack(pin)) * (L.p1b.d / 420));
    vis(E.p1b, Math.min(1, pin * 3) * (1 - pout));
    const pt = prog(t, T.panel + 0.35, 0.4);
    put(E.tag2, L.tag2.x, L.tag2.y + dy + (1 - ease.outCubic(pt)) * 40, pt <= 0 ? 0.5 : lerp(0.5, 1, ease.outBack(pt)));
    vis(E.tag2, Math.min(1, pt * 3) * (1 - pout));
    const pc = prog(t, T.cam, 0.4);
    put(E.cam, L.cam.x, L.cam.y + dy, pc <= 0 ? 0 : ease.outBackBig(pc), lerp(-25, 0, ease.outCubic(pc)));
    vis(E.cam, (pc > 0 ? 1 : 0) * (1 - pout));
    const ps = prog(t, T.camSlash, 0.25, ease.outCubic);
    dash(E.camW, 94, ps); dash(E.camR, 94, ps);
  }

  // ======================= LATAR & LAPISAN =======================
  function background(t) {
    const ph = 2 * Math.PI * 1.25 * t;
    E.lightR.style.opacity = (0.3 + 0.22 * (0.5 + 0.5 * Math.sin(ph))).toFixed(3);
    E.lightB.style.opacity = (0.3 + 0.22 * (0.5 + 0.5 * Math.sin(ph + Math.PI))).toFixed(3);
    const boost = clamp(decay(t, T.xHit, 0.5) + decay(t, T.slam, 0.6));
    E.lightBottom.style.opacity = (0.45 + 0.55 * boost).toFixed(3);
    E.stripes.style.transform = `translateY(${f2((t * 18) % 36.77)}px)`;
    let sx = -9999;
    for (const s0 of SWEEPS) {
      const p = prog(t, s0, 0.75, ease.inOutSine);
      if (p > 0 && p < 1) sx = lerp(-600, 1500, p);
    }
    E.sweep.style.transform = `translateX(${f2(sx)}px) rotate(18deg)`;
    E.sweep.style.visibility = sx > -9000 ? 'visible' : 'hidden';
  }

  function renderFrame(t) {
    const frame = Math.round(t * FPS);
    background(t);
    scene12(t);
    scene3(t);
    cards(t);
    caption(E.cap1, E.bar1, E.t1, t, T.cap1, STEP.cap1, T.s6);
    scene6(t);
    caption(E.cap2, E.bar2, E.t2, t, T.cap2, STEP.cap2, T.s7);
    caption(E.cap3, E.bar3, E.t3, t, T.cap3, STEP.cap3, T.END + 1, { bigLast: true });
    const [sx, sy] = shakeAt(t);
    const endZoom = 1 + 0.03 * prog(t, T.END - 1.2, 1.2, ease.inOutSine);
    E.world.style.transform = `translate(${f2(sx)}px, ${f2(sy)}px) scale(${endZoom.toFixed(4)})`;
    E.flashW.style.opacity = sumPulse(FLASH_W, t, 0.07).toFixed(3);
    E.flashR.style.opacity = sumPulse(FLASH_R, t, 0.13).toFixed(3);
    const gf = Math.floor(frame / 2); // bijian berubah pada 15 fps (lebih mudah dimampatkan)
    E.grain.style.transform = `translate(${Math.floor(rnd(gf) * 256)}px, ${Math.floor(rnd(gf + 77) * 256)}px)`;
  }

  // ======================= KIU BUNYI (untuk sfx.py) =======================
  function buildCues() {
    const Q = [];
    const cue = (t, type, gain = 1, extra = {}) => Q.push(Object.assign({ t: +t.toFixed(3), type, gain }, extra));
    cue(0, 'bed', 1, { dur: T.END });
    cue(0, 'boom', 0.9);
    cue(T.utamaIn, 'whoosh', 0.55);
    cue(T.jalurIn + 0.05, 'whoosh_low', 0.4);
    cue(T.p1In + 0.08, 'pop', 0.55);
    cue(T.p2In + 0.08, 'pop', 0.5, { pitch: 0.85 });
    cue(T.q1, 'whoosh_short', 0.55);
    cue(T.q1 + 0.12, 'hit_small', 0.6);
    cue(T.q2, 'type', 0.35, { dur: 0.42 });
    cue(T.band, 'swish', 0.55);
    cue(T.q4 + 0.08, 'hit', 0.75);
    cue(T.focus, 'whoosh', 0.65);
    cue(T.tag1 + 0.05, 'pop', 0.6);
    cue(T.xa, 'slash', 0.8);
    cue(T.xb, 'slash', 0.8, { pitch: 1.15 });
    cue(T.xHit, 'buzzer', 0.85);
    cue(T.xHit, 'boom', 0.85);
    cue(T.out2, 'whoosh_rev', 0.55);
    cue(T.m - 0.55, 'riser', 0.5, { dur: 0.6 });
    cue(T.m + 0.12, 'hit', 0.75);
    C.mungkin.split('').forEach((_, i) => cue(T.m + i * 0.05 + 0.12, 'tick', 0.3));
    T.dots.forEach((d, i) => cue(d, 'dun', 0.8, { pitch: [1, 0.94, 0.89][i] }));
    cue(T.header, 'whoosh_up', 0.5);
    T.photos.forEach((p, i) => {
      cue(p, 'whoosh', 0.55, { pan: i % 2 === 0 ? -1 : 1 });
      cue(p + 0.45, 'shutter', 0.85);
      cue(p + 1.0, 'whoosh_soft', 0.35);
    });
    C.cap1.forEach((k, i) => cue(T.cap1 + i * STEP.cap1, k[1] ? 'hit_small' : 'pop', k[1] ? 0.7 : 0.4));
    [0, 1, 2, 3].forEach((i) => cue(T.cap1 + 1.0 + i * 0.3, 'blip', 0.3, { pitch: 1 + i * 0.12 }));
    cue(T.s6, 'whoosh_up', 0.6);
    cue(T.panel + 0.08, 'boom_soft', 0.65);
    cue(T.panel + 0.4, 'pop', 0.5);
    cue(T.cam + 0.05, 'pop', 0.55, { pitch: 1.2 });
    cue(T.camSlash, 'slash', 0.7);
    C.cap2.forEach((k, i) => cue(T.cap2 + i * STEP.cap2, k[1] ? 'hit_small' : 'pop', k[1] ? 0.6 : 0.38));
    cue(T.s7, 'whoosh_up', 0.6);
    [0, 1, 2, 3].forEach((i) => cue(T.back + i * 0.08, 'whoosh_soft', 0.3));
    C.cap3.forEach((k, i) => { if (i < C.cap3.length - 1) cue(T.cap3 + i * STEP.cap3, k[1] ? 'hit_small' : 'pop', k[1] ? 0.6 : 0.38); });
    cue(T.slam, 'boom', 1.0);
    cue(T.slam, 'hit', 0.9);
    return Q.sort((a, b) => a.t - b.t);
  }

  // ======================= PERMULAAN =======================
  async function init() {
    const [l1, l2, l3, l4] = C.question;
    E.q1.textContent = l1;
    E.q1.dataset.text = l1;
    E.q2.textContent = l2;
    E.q3.textContent = l3;
    E.q4.textContent = '';
    if (l4.endsWith('?')) {
      E.q4.append(document.createTextNode(l4.slice(0, -1)));
      E.qm = document.createElement('span');
      E.qm.className = 'qm';
      E.qm.textContent = '?';
      E.q4.append(E.qm);
    } else {
      E.q4.textContent = l4;
    }
    E.tag1.textContent = C.nama;
    E.tag2.textContent = C.nama;
    E.mungkin.innerHTML = '';
    E.mLetters = [...C.mungkin].map((ch) => {
      const s = document.createElement('span');
      s.textContent = ch;
      E.mungkin.append(s);
      return s;
    });
    E.mDots = [0, 1, 2].map(() => {
      const s = document.createElement('span');
      s.className = 'dot';
      E.mungkin.append(s);
      return s;
    });
    E.t1 = buildCaption(E.cap1, C.cap1);
    E.t2 = buildCaption(E.cap2, C.cap2);
    E.t3 = buildCaption(E.cap3, C.cap3);
    E.band.style.clipPath = jagged(11);

    await Promise.all([
      document.fonts.load('400 100px Anton'),
      document.fonts.load('800 100px Montserrat'),
      document.fonts.load('900 100px Montserrat'),
      document.fonts.load('italic 900 100px Montserrat'),
    ]);
    await document.fonts.ready;
    await Promise.all([...document.images].map((im) => im.decode().catch(() => null)));

    fitWidth(E.q1, 1000, 112);
    fitWidth(E.q3, 960, 66);
    fitWidth(E.q4, 960, 92);
    fitWidth(E.mungkin, 960, 190);
    fitHeight(E.cap1, 365, 112);
    fitHeight(E.cap2, 665, 108);
    fitHeight(E.cap3, 365, 108);

    ['utama', 'jalur', 'p1', 'p2', 'q', 'spot', 'tag1', 'mungkin', 'cap1', 'cap2', 'cap3', 'p1b', 'cam', 'tag2',
      'bar1', 'bar2', 'bar3'].forEach((k) => size(E[k]));
    E.cap1._cx = 540; E.cap1._cy = L.capTop + E.cap1._h / 2;
    E.cap3._cx = 540; E.cap3._cy = L.capTop + E.cap3._h / 2;
    E.cap2._cx = 540; E.cap2._cy = L.cap2Top + E.cap2._h / 2;
    E.bar1._y = L.bar; E.bar3._y = L.bar; E.bar2._y = L.bar2;
    setupCards();
    renderFrame(0);
    window.READY = true;
  }

  window.ANIM = { renderFrame, FPS, END: T.END, T, CUES: buildCues() };
  init().catch((e) => { window.INIT_ERROR = String(e && e.stack || e); });
})();
