'use strict';
// Every location in the film. Each set exposes back(ctx, cam, t, o) and, when needed, front(ctx, cam, t, o).
// World units: 1 unit = 1 px at zoom 1; pavement/floor line is y = 0; up is negative.
const U = require('./util');
const Q = require('./paint');
const S = require('./stage');
const { Path2D, TAU, clamp, lerp, E, seg, mix, alpha, dark, light, shift, minus, spline, line, circ, cel, rrect, poly, lin, rad, glow, rng, noise, hash } = U;
const { W, H, layer, drawLayer, drawFront, wrap, inCam } = S;

// =============================================================== rainy road at night
const rainRoad = {
  LAMPS: [-1180, -260, 700, 1640],
  back(ctx, cam, t, o = {}) {
    const fl = o.flash || 0, sky = layer('rr-sky', [0, 0, W, H], 1, x => {
      x.fillStyle = lin(x, 0, 0, 0, 1400, [0, '#0a0d26'], [.35, '#141a42'], [.7, '#2c3466'], [1, '#5b5585']); x.fillRect(0, 0, W, H);
      for (const [a, b, c, d, e] of [[200, 330, 900, 5, .5], [860, 210, 800, 8, .45], [560, 520, 1100, 12, .42], [120, 700, 760, 15, .35], [980, 720, 700, 17, .35]]) Q.cloud(x, a, b, c, '#3c4678', '#161c44', d, e);
    });
    ctx.drawImage(sky.c, -((cam.x * .03) % 40), 0, W + 40, H);
    if (fl) { S.wash(ctx, c => lin(c, 0, 0, 0, 1300, [0, 'rgba(190,205,255,.95)'], [1, 'rgba(120,130,220,.25)']), fl * .75, 'screen'); }
    const far = layer('rr-far', [-900, -760, 900, 40], .8, x => {
      const r = rng(12); for (let k = 0; k < 2; k++) for (let i = 0; i < 26; i++) { const bw = 46 + r() * 74, bh = (k ? 120 : 190) + r() * (k ? 170 : 330), bx = -900 + i * 72 + r() * 20, c = k ? '#222a57' : '#2d3568'; x.fillStyle = lin(x, 0, -110 - bh, 0, -90, [0, c], [1, light(c, .1)]); x.fillRect(bx, -110 - bh, bw, bh + 60); if (!k && r() < .3) { x.fillRect(bx + bw * .45, -160 - bh, 5, 60); }
        x.fillStyle = '#ffcf86'; for (let a = 0; a < bw - 12; a += 13) for (let b = 10; b < bh - 20; b += 19) if (r() < (k ? .2 : .26)) { x.globalAlpha = .3 + r() * .6; x.fillRect(bx + 7 + a, -110 - bh + b, 6, 9); } x.globalAlpha = 1; }
      x.fillStyle = lin(x, 0, -330, 0, -90, [0, 'rgba(110,100,160,0)'], [1, 'rgba(126,112,168,.75)']); x.fillRect(-900, -330, 1800, 300);
    }, 1.6);
    drawLayer(ctx, far, { ...cam, x: cam.x }, .16, { tile: 1 });
    const midL = layer('rr-mid', [0, -900, 2400, 30], .8, x => {
      for (const k of [-2400, 0, 2400]) { x.save(); x.translate(k, 0); Q.wires(x, 200, -640, 1000, -640, 60, 'rgba(12,14,34,.9)', 3); Q.wires(x, 1000, -640, 1800, -640, 60, 'rgba(12,14,34,.9)', 3); Q.wires(x, 1800, -640, 2600, -640, 60, 'rgba(12,14,34,.9)', 3);
        for (const [a, s, c, d] of [[90, 1.5, '#1b2746', 3], [430, 1.9, '#18223f', 5], [760, 1.3, '#1f2c4e', 7], [1190, 1.8, '#18223f', 9], [1560, 1.4, '#1d2a4a', 2], [1980, 2, '#18223f', 6], [2290, 1.3, '#1f2c4e', 8]]) Q.tree(x, a, -92, s, c, d, '#141a30');
        for (const a of [200, 1000, 1800]) Q.pole(x, a, -90, 580, '#12162c');
        for (const [hx, w] of [[600, 210], [1380, 240], [2120, 200]]) { x.fillStyle = '#151b36'; x.fillRect(hx, -250, w, 170); x.fillStyle = '#1f2748'; x.fill(poly([hx - 30, -246], [hx + w + 30, -246], [hx + w - 30, -330], [hx + 30, -330])); x.fillStyle = '#ffc46b'; x.fillRect(hx + 34, -214, 42, 52); x.fillRect(hx + w - 76, -214, 42, 52); x.fillStyle = '#151b36'; x.fillRect(hx + 53, -214, 4, 52); x.fillRect(hx + w - 57, -214, 4, 52); glow(x, hx + 55, -190, 130, '#ff9c40', .5); glow(x, hx + w - 55, -190, 130, '#ff9c40', .5); }
        Q.bush(x, 330, -84, 1.3, '#16203c', 3); Q.bush(x, 1130, -84, 1.5, '#16203c', 4); Q.bush(x, 1850, -84, 1.2, '#16203c', 5); x.restore(); }
      x.fillStyle = lin(x, 0, -300, 0, -70, [0, 'rgba(90,94,150,0)'], [1, 'rgba(98,100,156,.42)']); x.fillRect(0, -300, 2400, 260);
    });
    drawLayer(ctx, midL, cam, .55, { tile: 1 });
    const road = layer('rr-road', [0, -130, 1880, 760], 1, x => {
      x.fillStyle = '#20263f'; x.fillRect(0, -122, 1880, 112); x.fillStyle = lin(x, 0, -122, 0, -10, [0, '#3a4266'], [.5, '#262d4b'], [1, '#1b2038']); x.fillRect(0, -122, 1880, 112);
      x.fillStyle = 'rgba(220,226,250,.45)'; for (let i = 0; i < 6; i++) x.fillRect(40 + i * 313, -72, 170, 7); x.fillStyle = '#4d557c'; x.fillRect(0, -128, 1880, 8);
      x.fillStyle = lin(x, 0, -16, 0, 14, [0, '#8d95ba'], [.4, '#6b739b'], [1, '#3b4166']); x.fillRect(0, -16, 1880, 30);
      x.fillStyle = lin(x, 0, 10, 0, 720, [0, '#4a5179'], [.3, '#343a5e'], [1, '#14172e']); x.fillRect(0, 12, 1880, 760);
      const r = rng(31); x.strokeStyle = 'rgba(12,14,36,.55)'; x.lineWidth = 4; for (const [y, y2] of [[62, 130], [130, 230], [230, 370], [370, 560], [560, 760]]) { x.beginPath(); x.moveTo(0, y); x.lineTo(1880, y); x.stroke(); const off = r() * 100, st = 188; for (let i = 0; i < 11; i++) { x.beginPath(); x.moveTo((i * st + off) % 1880, y); x.lineTo((i * st + off) % 1880, y2); x.stroke(); } } x.beginPath(); for (let i = 0; i < 10; i++) { x.moveTo(i * 188 + 40, 12); x.lineTo(i * 188 + 40, 62); } x.stroke();
      for (const [a, b, c, d] of [[260, 96, 420, 40], [940, 170, 560, 66], [1560, 88, 360, 34], [420, 330, 620, 90], [1420, 420, 700, 110]]) { Q.puddle(x, a, b, c, d, 'rgba(126,142,206,.24)'); }
      Q.texture(x, 0, -130, 1880, 890, .16);
    });
    drawLayer(ctx, road, cam, 1, { tile: 1 });
    inCam(ctx, cam, x => { for (const a of this.LAMPS) if (Math.abs(a - cam.x) < 1100) { const L = Q.lampPost(x, a, -126, 640, 1, '#1a1e36'); const f = .92 + .08 * noise(t * 9, a); x.save(); x.globalCompositeOperation = 'lighter'; x.fillStyle = lin(x, 0, L[1], 0, 40, [0, `rgba(255,206,130,${.34 * f})`], [1, 'rgba(255,190,110,.03)']); x.fill(poly([L[0] - 26, L[1]], [L[0] + 26, L[1]], [L[0] + 250, 40], [L[0] - 250, 40])); x.restore(); glow(x, L[0], L[1], 270, '#ffc879', .8 * f); glow(x, L[0], L[1], 70, '#fff3d0', .9 * f); } });
  },
  stop(ctx, cam, t) { // bus shelter, left of the action
    const L = layer('rr-stop', [-620, -720, 160, 40], 1.5, x => {
      x.fillStyle = '#1c2140'; x.fillRect(-520, -500, 520, 470); planksGlass(x);
      for (const a of [-530, -20]) { x.fillStyle = lin(x, a, 0, a + 24, 0, [0, '#5b678f'], [1, '#272d4c']); x.fillRect(a, -540, 24, 540); }
      x.fillStyle = lin(x, 0, -610, 0, -530, [0, '#a43f45'], [1, '#6d2632']); x.fill(poly([-600, -540], [70, -540], [44, -604], [-570, -604])); x.fillStyle = '#4b1a26'; x.fillRect(-600, -542, 670, 13); x.fillStyle = 'rgba(255,255,255,.16)'; x.fillRect(-572, -604, 616, 7);
      cel(x, rrect(-420, -688, 330, 62, 8), '#2f6fb0', { lw: 4, ink: '#12203d', sh: '#21528a', dx: 0, dy: -8 }); x.fillStyle = '#fff'; x.font = '34px NunitoBlack'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('PERHENTIAN BAS', -255, -656); x.fillStyle = '#5b678f'; x.fillRect(-380, -628, 8, 26); x.fillRect(-140, -628, 8, 26);
      x.fillStyle = lin(x, 0, -112, 0, -84, [0, '#a27350'], [1, '#6b4632']); x.fillRect(-490, -112, 430, 26); x.fillStyle = '#4d3428'; x.fillRect(-490, -86, 430, 8); for (const a of [-460, -110]) { x.fillStyle = '#3b425f'; x.fillRect(a, -82, 18, 84); }
    });
    drawLayer(ctx, L, cam, 1); inCam(ctx, cam, x => { const f = .9 + .1 * noise(t * 12, 3); x.fillStyle = '#fff6da'; x.fill(rrect(-330, -528, 150, 10, 4)); glow(x, -255, -515, 420, '#ffcf85', .62 * f); x.save(); x.globalCompositeOperation = 'lighter'; x.fillStyle = lin(x, 0, -520, 0, 30, [0, `rgba(255,214,140,${.3 * f})`], [1, 'rgba(255,200,120,.05)']); x.fill(poly([-340, -520], [-170, -520], [20, 24], [-540, 24])); x.restore(); });
  },
  front(ctx, cam) {
    const L = layer('rr-fg', [0, 0, 2160, 420], .6, x => wrap(x, 2160, x => { Q.grass(x, 0, 2160, 440, 210, '#0d1229', 240, 4, 40); for (const [a, k] of [[60, 1.5], [1230, 1.3], [2020, 1.6]]) Q.bush(x, a, 440, k, '#0b0f24', a); }), 6);
    drawFront(ctx, L, cam, 1.35, { dy: 60, a: .96 });
  },
};
function planksGlass(x) { // back panel with poster + rain-streaked glass
  x.fillStyle = lin(x, -520, 0, 0, 0, [0, '#2b3358'], [1, '#1d2342']); x.fillRect(-506, -500, 486, 380); x.strokeStyle = '#46507c'; x.lineWidth = 6; x.strokeRect(-506, -500, 486, 380); x.beginPath(); x.moveTo(-262, -500); x.lineTo(-262, -120); x.stroke();
  cel(x, rrect(-476, -470, 178, 250, 4), '#f0dcb0', { lw: 3, ink: '#5c4a2e', sh: null }); x.fillStyle = '#b8342e'; x.fillRect(-476, -470, 178, 56); x.fillStyle = '#fff6e2'; x.font = '27px NunitoBlack'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('RUMAH', -387, -454); x.fillText('IMPIAN', -387, -429); x.fillStyle = '#7fb2d8'; x.fillRect(-462, -404, 150, 104); x.fillStyle = '#e8eef6'; x.fillRect(-430, -368, 90, 68); x.fillStyle = '#c25a45'; x.fill(poly([-442, -368], [-385, -400], [-328, -368])); x.fillStyle = '#5a9150'; x.fillRect(-462, -304, 150, 12); x.fillStyle = '#5c4a2e'; x.font = '21px NunitoXB'; x.fillText('Dari RM1 juta', -387, -262); x.fillText('Hubungi kami', -387, -238);
  x.fillStyle = 'rgba(200,220,255,.09)'; x.fill(poly([-240, -500], [-170, -500], [-230, -120], [-262, -120], [-262, -340]));
}

// =============================================================== kampung road / house exterior
function sunsetSky(key, st, sun) {
  return layer(key, [0, 0, W, H], 1, x => { x.fillStyle = lin(x, 0, 0, 0, 1330, ...st); x.fillRect(0, 0, W, H); if (sun) { glow(x, sun[0], sun[1], 640, sun[3] || '#ff9a4e', .8, 'screen'); glow(x, sun[0], sun[1], 260, '#ffc98a', .85, 'screen'); x.fillStyle = '#fff3cf'; x.fill(circ(sun[0], sun[1], sun[2])); } });
}
const SKY = {
  dusk: [[0, '#38336b'], [.3, '#7a4a86'], [.55, '#d6677a'], [.78, '#f99b68'], [1, '#ffd694']],
  night: [[0, '#0b1030'], [.45, '#1d2a5c'], [.8, '#3b4a85'], [1, '#6a6ea6']],
  day: [[0, '#4aa3df'], [.5, '#8fd0ef'], [.85, '#d8f1f4'], [1, '#fdf3d8']],
  day2: [[0, '#5b93d6'], [.5, '#a8c8ea'], [.85, '#f1dfe0'], [1, '#ffe3c4']],
  day3: [[0, '#4c6fb0'], [.45, '#b493bf'], [.8, '#f3b3a0'], [1, '#ffd9a6']],
};
const kampungRoad = { // tracking shot: father riding home
  back(ctx, cam, t) {
    const sky = sunsetSky('kr-sky', SKY.dusk, [640, 930, 92]); ctx.drawImage(sky.c, 0, 0);
    const cl = layer('kr-cl', [0, 0, 2200, 900], .7, X => wrap(X, 2200, x => { for (const [a, b, w, h, c, al] of [[300, 260, 900, 46, '#ffb58a', .5], [1100, 170, 1100, 40, '#e07a86', .5], [1700, 330, 900, 50, '#ffc48f', .55], [700, 470, 1000, 40, '#ffd7a0', .5], [1500, 560, 1200, 34, '#ffe2b0', .5], [200, 620, 760, 26, '#fff0c8', .45], [1950, 90, 700, 40, '#b5608a', .5]]) { Q.streak(x, a, b, w, h, c, al); Q.streak(x, a + 90, b + 30, w * .6, h * .5, c, al * .8); } }), 2);
    drawLayer(ctx, cl, { ...cam, z: 1, x: cam.x * 1 + t * 60, y: 960 }, .05, { tile: 1 });
    const hl = layer('kr-hill', [0, -620, 2400, 60], .6, x => { for (const [h, c, c2, s] of [[260, '#8d4f7d', '#d9786f', 2], [150, '#74406f', '#bd6168', 6]]) for (const k of [0]) { const p = new Path2D(); p.moveTo(0, 60); for (let i = 0; i <= 100; i++) { const a = i / 100 * TAU; p.lineTo(i * 24, -130 - h * (.55 + .28 * Math.sin(a + s) + .2 * Math.sin(2 * a + s * 2) + .1 * Math.sin(5 * a + s))); } p.lineTo(2400, 60); p.closePath(); x.fillStyle = lin(x, 0, -130 - h, 0, -60, [0, c], [1, c2]); x.fill(p); } });
    drawLayer(ctx, hl, cam, .12, { tile: 1 });
    const md = layer('kr-mid', [0, -760, 2400, 30], .8, x => { for (const k of [-2400, 0, 2400]) { x.save(); x.translate(k, 0); x.fillStyle = '#5a3458'; Q.bush(x, 200, -100, 2, '#5d375a', 3); Q.bush(x, 1500, -100, 2.2, '#5d375a', 8); for (const [a, h, l, s] of [[120, 380, .12, 3], [340, 300, -.1, 5], [980, 420, .08, 7], [1240, 330, -.14, 9], [1760, 390, .1, 4], [2180, 350, -.08, 6]]) Q.palm(x, a, -96, h, l, { seed: s, trunk: '#4a2b48', leaf: '#5a3a5c', nuts: false }); x.fillStyle = '#4c2c4b'; x.fillRect(620, -230, 170, 140); x.fill(poly([590, -226], [820, -226], [780, -300], [630, -300])); x.fillStyle = '#ffc56b'; x.fillRect(650, -190, 40, 44); x.fillRect(720, -190, 40, 44); glow(x, 705, -168, 150, '#ff9c40', .5); x.restore(); }
    }); drawLayer(ctx, md, cam, .4, { tile: 1 });
    const pd = layer('kr-padi', [0, -112, 2400, 30], 1, x => { x.fillStyle = lin(x, 0, -112, 0, 20, [0, '#b9884e'], [.4, '#8d8a45'], [1, '#4d6a37']); x.fillRect(0, -112, 2400, 140); const r = rng(3); for (let j = 0; j < 5; j++) { const y = -98 + j * 26; x.fillStyle = `rgba(255,214,140,${.28 - j * .04})`; x.fillRect(0, y, 2400, 5); } Q.grass(x, 8, 2392, -72, 26, '#a9a14e', 900, 2, 8); Q.grass(x, 8, 2392, -34, 38, '#88994a', 900, 3, 10); Q.grass(x, 8, 2392, 0, 46, '#64843c', 900, 4, 10); });
    drawLayer(ctx, pd, cam, .75, { tile: 1 });
    const rd = layer('kr-road', [0, -20, 1800, 760], .9, x => { x.fillStyle = lin(x, 0, -14, 0, 740, [0, '#c98d63'], [.2, '#a56a50'], [.6, '#714448'], [1, '#3a2439']); x.fillRect(0, -12, 1800, 772); const r = rng(5); for (let i = 0; i < 260; i++) { const y = -4 + Math.pow(r(), 1.5) * 730, s = .5 + y / 260; x.fillStyle = r() < .5 ? 'rgba(255,214,160,.2)' : 'rgba(50,20,40,.24)'; x.fill(circ(r() * 1800, y, (4 + r() * 11) * s, (1.5 + r() * 3) * s)); } x.fillStyle = 'rgba(60,26,44,.3)'; x.fillRect(0, 62, 1800, 34); x.fillRect(0, 210, 1800, 70); Q.texture(x, 0, -20, 1800, 780, .18); });
    drawLayer(ctx, rd, cam, 1, { tile: 1 });
  },
  front(ctx, cam) { const L = layer('kr-fg', [0, 0, 2160, 420], .6, x => wrap(x, 2160, x => Q.grass(x, 0, 2160, 440, 230, '#3a2340', 420, 6, 60)), 5); drawFront(ctx, L, cam, 1.6, { dy: 50 }); },
};

const houseExt = { // front yard
  back(ctx, cam, t, o = {}) {
    const n = o.night ? 1 : 0, k = n ? 'n' : 'd';
    ctx.drawImage(sunsetSky('he-sky' + k, n ? SKY.night : SKY.dusk, n ? null : [180, 1010, 70]).c, 0, 0);
    if (n) { const st = layer('he-st', [0, 0, W, 900], 1, x => { Q.stars(x, 0, 0, W, 880, 150, 4); Q.moon(x, 800, 330, 62); }); ctx.drawImage(st.c, 0, 0); }
    if (o.storm) { const sc = layer('he-storm', [0, 0, W, 1300], 1, x => { x.fillStyle = lin(x, 0, 0, 0, 1300, [0, '#10153a'], [.6, '#2a3266'], [1, 'rgba(60,66,120,0)']); x.fillRect(0, 0, W, 1300); for (const [a, b2, c, d, e] of [[200, 330, 900, 5, .6], [860, 210, 800, 8, .55], [560, 520, 1100, 12, .5], [120, 700, 760, 15, .4], [980, 720, 700, 17, .4]]) Q.cloud(x, a, b2, c, '#4a5590', '#1a2150', d, e); }); ctx.drawImage(sc.c, 0, 0); }
    const cl = layer('he-cl' + k, [0, 0, 1700, 900], .7, X => wrap(X, 1700, x => { for (const [a, b, w, h, c, al] of [[300, 250, 900, 40, n ? '#5a6aa8' : '#ffb58a', .4], [1100, 420, 900, 44, n ? '#46558f' : '#ff9f86', .45], [700, 600, 1000, 34, n ? '#6d78b0' : '#ffd7a0', .45]]) { Q.streak(x, a, b, w, h, c, al); Q.streak(x, a + 90, b + 30, w * .6, h * .5, c, al * .8); } }), 3);
    drawLayer(ctx, cl, { ...cam, z: 1, x: cam.x + t * 90, y: 960 }, .05, { tile: 1 });
    const far = layer('he-far' + k, [-1500, -640, 1800, 60], .7, x => { Q.hills(x, -1500, 1800, -140, 190, n ? '#26346a' : '#8d4f7d', 4, n ? '#3c4a80' : '#d9786f'); Q.hills(x, -1500, 1800, -100, 110, n ? '#1f2b58' : '#74406f', 9, n ? '#2f3b6c' : '#b45f68'); });
    drawLayer(ctx, far, cam, .3);
    const L = layer('he-main' + k, [-1100, -900, 1500, 760], 1.15, x => {
      const g = (c, m = .62) => n ? mix(c, '#141c44', m) : mix(c, '#7a3f58', .2);
      Q.palm(x, -430, -20, 560, .12, { seed: 3, trunk: g('#7a5a3e'), leaf: g('#4f8a45') }); Q.palm(x, 760, -20, 640, -.1, { seed: 6, trunk: g('#7a5a3e'), leaf: g('#4f8a45') }); Q.palm(x, 980, -20, 480, .12, { seed: 9, trunk: g('#7a5a3e'), leaf: g('#5a8a45') });
      Q.tree(x, -760, -14, 2, g('#4c7a4a'), 3, g('#5e4636')); Q.tree(x, 1240, -14, 1.9, g('#4c7a4a'), 7, g('#5e4636')); Q.bush(x, -560, -10, 1.4, g('#4d7d42'), 5); Q.bush(x, 700, -10, 1.3, g('#4d7d42'), 6);
      x.fillStyle = lin(x, 0, -30, 0, 740, [0, g('#8a9a52')], [.1, g('#a08a5c')], [.4, g('#7e5c4a')], [1, g('#38263a', .4)]); x.fillRect(-1100, -26, 2600, 800); const r = rng(8); for (let i = 0; i < 240; i++) { const y = Math.pow(r(), 1.5) * 700, s = .5 + y / 260; x.fillStyle = r() < .5 ? `rgba(255,224,170,${n ? .05 : .16})` : 'rgba(40,16,34,.2)'; x.fill(circ(-1100 + r() * 2600, y, (4 + r() * 12) * s, (1.4 + r() * 3) * s)); }
      Q.grass(x, -1100, 1500, -14, 34, g('#7a9a48'), 1100, 3, 14);
      x.save(); x.translate(20, -6); const H0 = Q.kampungHouse(x, { wall: n ? '#5e4a5c' : '#b07c50', roof: n ? '#4d5880' : '#97929c', wood: n ? '#3a2f48' : '#6d4a32', night: n }); x.restore();
      Q.banana(x, 668, -4, 1.15, g('#69a64a')); Q.jar(x, -72, 6, .85, g('#8c5a3c')); 
      line(x, [[-330, -4], [-330, -210]], g('#6d4a32'), 11); line(x, [[-140, -4], [-140, -210]], g('#6d4a32'), 11); Q.wires(x, -330, -204, -140, -204, 26, g('#e8e2d6'), 3); for (const [a, w, h, c] of [[-306, 46, 74, '#c9697f'], [-250, 40, 60, '#f0b64c'], [-200, 46, 82, '#4f8f8b']]) { x.fillStyle = g(c); x.fill(poly([a, -196], [a + w, -194], [a + w + 4, -196 + h], [a - 4, -198 + h])); x.fillStyle = 'rgba(20,10,30,.18)'; x.fillRect(a + w * .55, -194, w * .45, h - 3); }
      Q.texture(x, -1100, -26, 2600, 800, .16);
    });
    drawLayer(ctx, L, cam, 1);
    inCam(ctx, cam, x => { const f = .92 + .08 * noise(t * 5, 2); glow(x, 20 + -20 + 167, -300, 330, '#ffb052', (n ? .85 : .5) * f); glow(x, 20 + 410, -250, 330, '#ff9a3e', (n ? .8 : .45) * f); x.save(); x.globalCompositeOperation = 'lighter'; x.fillStyle = lin(x, 0, -20, 0, 260, [0, `rgba(255,170,80,${(n ? .32 : .2) * f})`], [1, 'rgba(255,150,60,0)']); x.fill(poly([395, -20], [530, -20], [720, 260], [330, 260])); x.restore(); if (!o.storm && !n) Q.hen(x, -470, 34, 1.05, t, '#b8673a', 1); if (!o.storm && !n) Q.hen(x, -400, 58, .8, t + 1.7, '#e6d6b8', -1); });
  },
  front(ctx, cam, t, o = {}) { const n = o.night; const L = layer('he-fg' + (n ? 'n' : 'd'), [0, 0, 2160, 420], .6, x => wrap(x, 2160, x => Q.grass(x, 0, 2160, 440, 200, n ? '#0c1330' : '#33203a', 320, 6, 60)), 5); drawFront(ctx, L, cam, 1.4, { dy: 70 }); },
};

// =============================================================== inside the wooden house
const houseInt = {
  back(ctx, cam, t, o = {}) {
    const storm = o.storm || 0; const L = layer('hi-main' + (storm ? 's' : 'w'), [-1000, -1300, 1000, 760], 1.35, x => {
      const wc = '#9a6d48'; Q.planks(x, -1000, -1300, 2000, 1300, wc, 30, 3); for (const a of [-640, -20, 600]) { x.fillStyle = lin(x, a, 0, a + 34, 0, [0, '#8a5f3e'], [1, '#4a2f22']); x.fillRect(a, -1300, 34, 1300); }
      x.fillStyle = lin(x, 0, -40, 0, 0, [0, '#7a5236'], [1, '#54382a']); x.fillRect(-1000, -36, 2000, 38);
      // window
      const wx = -430, wy = -640, ww = 300, wh = 250; x.fillStyle = '#4a2f22'; x.fillRect(wx - 18, wy - 18, ww + 36, wh + 36); x.fillStyle = storm ? lin(x, 0, wy, 0, wy + wh, [0, '#141a42'], [1, '#39416f']) : lin(x, 0, wy, 0, wy + wh, [0, '#16204c'], [1, '#43508c']); x.fillRect(wx, wy, ww, wh); x.save(); x.beginPath(); x.rect(wx, wy, ww, wh); x.clip(); if (!storm) { Q.stars(x, wx, wy, ww, wh * .7, 26, 3); Q.moon(x, wx + 226, wy + 66, 24); } Q.palm(x, wx + 90, wy + wh + 60, 230, .1, { seed: 4, trunk: '#141a38', leaf: '#1b2548', s: .8, nuts: false }); x.restore();
      x.fillStyle = '#5d3d2a'; x.fillRect(wx + ww / 2 - 6, wy, 12, wh); x.fillRect(wx, wy + wh / 2 - 5, ww, 10); for (const s of [0, 1]) { const a = s ? wx + ww + 6 : wx - 6, k = s ? -1 : 1, p = new Path2D(); p.moveTo(a - k * 26, wy - 26); p.lineTo(a + k * 84, wy - 26); p.bezierCurveTo(a + k * 74, wy + 90, a + k * 40, wy + 150, a + k * 22, wy + wh + 30); p.lineTo(a - k * 26, wy + wh + 30); p.closePath(); x.fillStyle = lin(x, a - 30, 0, a + 90, 0, [0, '#d98d7a'], [1, '#b0604f']); x.fill(p); x.strokeStyle = 'rgba(90,30,30,.3)'; x.lineWidth = 4; for (const q of [8, 30, 52]) { const l = new Path2D(); l.moveTo(a + k * q, wy - 24); l.quadraticCurveTo(a + k * q * .9, wy + 100, a + k * q * .3, wy + wh + 26); x.stroke(l); } } line(x, [[wx - 50, wy - 28], [wx + ww + 50, wy - 28]], '#d8b98a', 8);
      // shelf, plates, jars, calendar, photo
      x.fillStyle = '#6d472f'; x.fillRect(120, -520, 330, 18); x.fillStyle = '#4a2f22'; x.fillRect(120, -502, 330, 7); for (const a of [150, 410]) { x.fillStyle = '#5d3d2a'; x.fill(poly([a, -502], [a + 16, -502], [a + 16, -440], [a + 8, -440])); }
      for (const [a, c] of [[150, '#d9e4ea'], [196, '#e9c9b0'], [242, '#d9e4ea']]) { cel(x, circ(a + 20, -560, 38), c, { lw: 3, ink: '#5b4a48', sh: dark(c, .2) }); x.strokeStyle = 'rgba(70,110,170,.6)'; x.lineWidth = 3; x.stroke(circ(a + 20, -560, 25)); } for (const [a, h, c] of [[320, 62, '#8fb7a6'], [366, 78, '#c98d5a'], [412, 54, '#a9b7cf']]) { cel(x, rrect(a - 18, -520 - h, 38, h, 7), c, { lw: 3, ink: '#4a3a36' }); cel(x, rrect(a - 14, -530 - h, 30, 13, 4), '#6b4a3c', { lw: 2.4, sh: null }); }
      cel(x, rrect(180, -800, 120, 160, 4), '#f6efe0', { lw: 3, ink: '#5b4a48', sh: null }); x.fillStyle = '#b8342e'; x.fillRect(180, -800, 120, 42); x.fillStyle = '#5b4a48'; for (let i = 0; i < 5; i++) for (let j = 0; j < 6; j++) x.fillRect(190 + j * 18, -744 + i * 19, 9, 9);
      cel(x, rrect(360, -790, 150, 120, 5), '#7a4e30', { lw: 3, ink: '#33201a' }); x.fillStyle = '#e9d7b8'; x.fillRect(374, -776, 122, 92); x.fillStyle = '#c9697f'; x.fill(circ(412, -742, 17)); x.fillStyle = '#e8b48a'; x.fill(circ(417, -738, 10)); x.fillStyle = '#231a20'; x.fill(circ(456, -746, 16)); x.fillStyle = '#c98a5b'; x.fill(circ(456, -738, 12)); x.fillStyle = '#f0b64c'; x.fill(circ(434, -700, 13)); x.fillStyle = '#4f8f8b'; x.fillRect(440, -722, 34, 38); x.fillStyle = '#8a5a86'; x.fillRect(396, -724, 32, 40);
      // low cupboard + rolled mattress
      cel(x, rrect(470, -230, 270, 200, 6), '#7f5538', { lw: 4, ink: '#33201a', dx: -8, dy: -6 }); line(x, [[605, -226], [605, -36]], '#3d281e', 5); x.fillStyle = '#d8b98a'; x.fill(circ(590, -130, 7)); x.fill(circ(620, -130, 7)); cel(x, spline([[490, -300], [540, -322], [660, -318], [716, -290], [712, -240], [500, -236]], true, .5), '#9fb4cf', { lw: 3 }); line(x, [[506, -272], [600, -286], [706, -268]], 'rgba(60,80,120,.5)', 4);
      line(x, [[-900, -760], [-660, -760]], '#4a2f22', 10); for (const [a, w, h, c] of [[-880, 90, 210, '#4f8f8b'], [-770, 80, 260, '#8a5a86']]) { const p = new Path2D(); p.moveTo(a, -752); p.lineTo(a + w, -752); p.bezierCurveTo(a + w + 14, -680, a + w - 6, -600, a + w + 6, -752 + h); p.lineTo(a - 6, -746 + h); p.bezierCurveTo(a + 8, -620, a - 12, -690, a, -752); p.closePath(); cel(x, p, c, { lw: 3 }); }
      // floor
      Q.planks(x, -1000, 0, 2000, 760, '#8a5c3d', 9, 11); x.fillStyle = lin(x, 0, 0, 0, 760, [0, 'rgba(30,12,20,.1)'], [1, 'rgba(24,8,20,.78)']); x.fillRect(-1000, 0, 2000, 760);
      // woven mat
      const m = poly([-470, 14], [450, 14], [590, 150], [-610, 150]); x.fillStyle = '#d2a861'; x.fill(m); x.save(); x.clip(m); for (let i = 0; i < 40; i++) for (let j = 0; j < 6; j++) { x.fillStyle = (i + j) % 2 ? 'rgba(150,84,40,.32)' : 'rgba(255,236,180,.2)'; const f0 = j / 6, f1 = (j + 1) / 6, xa = lerp(-470, -610, f0) + i * lerp(920, 1200, f0) / 40, xb = lerp(-470, -610, f1) + i * lerp(920, 1200, f1) / 40; x.fill(poly([xa, 14 + f0 * 136], [xa + lerp(23, 30, f0), 14 + f0 * 136], [xb + lerp(23, 30, f1), 14 + f1 * 136], [xb, 14 + f1 * 136])); } x.restore(); x.strokeStyle = '#a8483c'; x.lineWidth = 9; x.stroke(m);
      Q.texture(x, -1000, -1300, 2000, 2060, .14);
    });
    drawLayer(ctx, L, cam, 1);
    if (storm) inCam(ctx, cam, x => { x.save(); x.beginPath(); x.rect(-430, -640, 300, 250); x.clip(); const fl = o.flash || 0; if (fl) { x.fillStyle = `rgba(210,222,255,${fl * .85})`; x.fillRect(-430, -640, 300, 250); } const p = new Path2D(); for (let i = 0; i < 46; i++) { const y = ((hash(i) * 330 + t * 900 * (.8 + hash(i * 3) * .4)) % 330) - 40, a = hash(i * 7.1) * 340 - 10; p.moveTo(-430 + a, -640 + y); p.lineTo(-437 + a, -606 + y); } x.strokeStyle = 'rgba(200,216,255,.5)'; x.lineWidth = 2; x.stroke(p); x.restore(); });
  },
  bulb(ctx, cam, t, o = {}) { // hanging bulb: call after the actors
    const bx = o.x === undefined ? 40 : o.x, by = o.y || -700, sw = Math.sin(t * 1.3) * (o.sw || 5), f = (o.dim || 1) * (.95 + .05 * noise(t * 10, 1)); inCam(ctx, cam, x => { line(x, [[bx, -1300], [bx + sw * .5, by - 200], [bx + sw, by - 34]], '#2b1c18', 5); cel(x, rrect(bx + sw - 13, by - 40, 26, 30, 4), '#3a2a26', { lw: 2.6, sh: null }); x.fillStyle = '#fff6d2'; x.fill(circ(bx + sw, by + 8, 21, 25)); glow(x, bx + sw, by + 6, 520, '#ffbe62', .5 * f); glow(x, bx + sw, by + 6, 120, '#fff0c0', .85 * f); });
  },
};

// =============================================================== building site
const site = {
  back(ctx, cam, t) {
    ctx.drawImage(layer('cs-sky', [0, 0, W, H], 1, x => { x.fillStyle = lin(x, 0, 0, 0, 1330, [0, '#e9a24e'], [.45, '#f8c878'], [1, '#fff0c4']); x.fillRect(0, 0, W, H); glow(x, 800, 360, 820, '#ffd79a', .95, 'screen'); x.fillStyle = '#fffdf0'; x.fill(circ(800, 360, 84)); for (const [a, b, w, s] of [[200, 520, 420, 3], [760, 700, 380, 6]]) Q.cloud(x, a, b, w, '#fff6dd', '#f6cf90', s, .55); }).c, 0, 0);
    const far = layer('cs-far', [-1400, -1000, 1400, 40], .7, x => { const r = rng(4); for (let i = 0; i < 24; i++) { const h = 200 + r() * 420, w = 70 + r() * 90; x.fillStyle = alpha('#d08f52', .55); x.fillRect(-1400 + i * 118, -80 - h, w, h + 90); } // crane
      const c = '#b8662f'; x.strokeStyle = c; x.lineWidth = 7; x.beginPath(); x.moveTo(300, 0); x.lineTo(300, -900); x.moveTo(340, 0); x.lineTo(340, -900); for (let y = 0; y > -900; y -= 44) { x.moveTo(300, y); x.lineTo(340, y - 44); x.moveTo(340, y); x.lineTo(300, y - 44); } x.moveTo(-260, -870); x.lineTo(560, -870); x.moveTo(-260, -900); x.lineTo(560, -900); for (let a = -260; a < 540; a += 40) { x.moveTo(a, -870); x.lineTo(a + 20, -900); x.lineTo(a + 40, -870); } x.moveTo(320, -980); x.lineTo(-200, -900); x.moveTo(320, -980); x.lineTo(540, -900); x.stroke(); x.fillStyle = c; x.fillRect(480, -872, 70, 60); }, 1);
    drawLayer(ctx, far, cam, .3); inCam(ctx, cam, x => { const s = Math.sin(t * .8) * 16; line(x, [[-190, -872], [-190 + s, -560]], 'rgba(140,76,36,.8)', 4); x.fillStyle = '#a65a2c'; x.fillRect(-240 + s, -560, 100, 34); }, .3);
    const L = layer('cs-main', [-1100, -1560, 1200, 760], 1.1, x => {
      const con = '#b9a893'; for (let f = 0; f < 3; f++) { const y = -40 - f * 330; x.fillStyle = lin(x, 0, y - 330, 0, y, [0, 'rgba(96,66,50,.55)'], [1, 'rgba(120,84,60,.35)']); x.fillRect(-620, y - 330, 1500, 330); for (const a of [-620, -260, 120, 500, 840]) { x.fillStyle = lin(x, a, 0, a + 46, 0, [0, light(con, .2)], [1, dark(con, .32)]); x.fillRect(a, y - 330, 46, 330); } x.fillStyle = lin(x, 0, y - 372, 0, y - 326, [0, light(con, .22)], [1, dark(con, .25)]); x.fillRect(-660, y - 366, 1580, 40); }
      x.strokeStyle = '#8a4b2b'; x.lineWidth = 5; for (const a of [-600, -240, 140, 520, 860]) for (const d of [-10, 4, 18]) { x.beginPath(); x.moveTo(a + d, -1064); x.lineTo(a + d + 3, -1150 - (d * 13 % 30)); x.stroke(); }
      x.strokeStyle = '#6f7d8c'; x.lineWidth = 9; x.beginPath(); for (const a of [-960, -760]) { x.moveTo(a, 0); x.lineTo(a, -1000); } for (let y = -170; y > -1000; y -= 190) { x.moveTo(-990, y); x.lineTo(-640, y); } x.stroke(); x.lineWidth = 6; x.beginPath(); for (let y = 0; y > -900; y -= 190) { x.moveTo(-960, y); x.lineTo(-760, y - 190); } x.stroke(); x.fillStyle = '#a8794f'; for (let y = -176; y > -1000; y -= 190) x.fillRect(-1000, y - 8, 380, 14);
      const g = '#c99a63'; x.fillStyle = lin(x, 0, -30, 0, 760, [0, light(g, .15)], [.25, g], [1, '#5c3a2c']); x.fillRect(-1100, -24, 2300, 790); const r = rng(9); for (let i = 0; i < 300; i++) { const y = Math.pow(r(), 1.4) * 700, s = .5 + y / 260; x.fillStyle = r() < .5 ? 'rgba(255,236,190,.22)' : 'rgba(80,40,24,.2)'; x.fill(circ(-1100 + r() * 2300, y, (4 + r() * 12) * s, (1.6 + r() * 3.4) * s)); }
      const sp = spline([[600, 4], [690, -70], [780, -120], [870, -76], [990, 6]], true, .5); cel(x, sp, '#dcb377', { lw: 0, dx: -14, dy: -8 }); for (let i = 0; i < 5; i++) for (let j = 0; j < 5 - i; j++) { x.save(); x.translate(-560 + j * 96 + i * 48, -18 - i * 40); x.scale(.52, .56); require('./props').cement(x, 0, 0, 0); x.restore(); }
      Q.texture(x, -1100, -1000, 2300, 1760, .15);
    });
    drawLayer(ctx, L, cam, 1);
  },
};

// =============================================================== wash-up yard behind a restaurant
const plate = (x, a, b, r = 60, c = '#e8edf2') => { cel(x, circ(a, b, r, r * .24), c, { sh: dark(c, .22), dx: 0, dy: -4, lw: 2.6, ink: '#59627a' }); };
const wash = {
  back(ctx, cam, t) {
    const L = layer('dw-main', [-900, -1300, 900, 760], 1.2, x => {
      const c = '#4d4568'; x.fillStyle = c; x.fillRect(-900, -1300, 1800, 1310); const r = rng(6); for (let j = 0; j < 44; j++) for (let i = 0; i < 24; i++) { const a = -900 + i * 80 + (j % 2) * 40 - 40, b = -1300 + j * 30; x.fillStyle = mix(c, r() < .5 ? '#2f2a4a' : '#7a5f78', r() * .4); x.fill(rrect(a + 2, b + 2, 76, 26, 3)); }
      x.fillStyle = lin(x, 0, -1300, 0, 0, [0, 'rgba(8,8,30,.72)'], [.5, 'rgba(14,12,40,.35)'], [1, 'rgba(14,12,40,.3)']); x.fillRect(-900, -1300, 1800, 1310);
      // back door with light, sign, vent, clock
      x.fillStyle = '#2b2440'; x.fillRect(-690, -590, 270, 592); x.fillStyle = lin(x, 0, -570, 0, 0, [0, '#ffd894'], [1, '#e9984a']); x.fillRect(-670, -570, 230, 572); x.fillStyle = 'rgba(110,50,30,.45)'; x.fillRect(-670, -570, 230, 60); x.fillStyle = 'rgba(80,36,30,.5)'; x.fill(circ(-560, -300, 42)); x.fill(rrect(-606, -262, 96, 264, 30));
      cel(x, rrect(-720, -730, 330, 96, 10), '#7c2333', { lw: 5, ink: '#1c0c1c' }); x.fillStyle = '#ffe3a6'; x.font = '40px BalooXB'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('RESTORAN', -555, -680);
      cel(x, circ(120, -760, 62), '#efe9df', { lw: 6, ink: '#1f1a30', sh: '#c8bfc4' }); line(x, [[120, -760], [108, -800]], '#1f1a30', 8); line(x, [[120, -760], [116, -716]], '#1f1a30', 5); x.fillStyle = '#1f1a30'; for (let i = 0; i < 12; i++) x.fill(circ(120 + Math.cos(i * TAU / 12) * 50, -760 + Math.sin(i * TAU / 12) * 50, 3));
      cel(x, rrect(420, -900, 260, 150, 6), '#5b6078', { lw: 4, ink: '#1c1a30' }); for (let i = 0; i < 6; i++) { x.fillStyle = '#34384f'; x.fillRect(434, -886 + i * 22, 232, 11); } line(x, [[800, -1300], [800, 0]], '#6b7088', 24); line(x, [[794, -1300], [794, 0]], '#9298b0', 6);
      // floor
      x.fillStyle = lin(x, 0, -8, 0, 760, [0, '#5c5678'], [.25, '#403b5c'], [1, '#141127']); x.fillRect(-900, -8, 1800, 770); x.strokeStyle = 'rgba(12,10,32,.4)'; x.lineWidth = 4; for (const y of [60, 150, 280, 450]) { x.beginPath(); x.moveTo(-900, y); x.lineTo(900, y); x.stroke(); } Q.puddle(x, 120, 90, 620, 70, 'rgba(255,200,130,.16)'); Q.puddle(x, -420, 220, 560, 90, 'rgba(255,180,110,.14)');
      // crates + towers of plates
      cel(x, rrect(330, -130, 300, 130, 5), '#8a4a3a', { lw: 4, ink: '#2a1420' }); for (let i = 1; i < 5; i++) line(x, [[330 + i * 60, -128], [330 + i * 60, -2]], '#4d2530', 5); for (let i = 0; i < 15; i++) plate(x, 410 + Math.sin(i * 1.7) * 5, -136 - i * 15, 66); for (let i = 0; i < 11; i++) plate(x, 548 + Math.sin(i * 2.1) * 5, -136 - i * 15, 58, '#f1e2cf'); cel(x, rrect(500, -340, 96, 44, 8), '#dfe6ee', { lw: 3, ink: '#59627a' });
      Q.texture(x, -900, -1300, 1800, 2060, .15);
    });
    drawLayer(ctx, L, cam, 1); inCam(ctx, cam, x => { glow(x, -555, -290, 460, '#ffb055', .42 + .04 * noise(t * 6, 2)); line(x, [[-60, -1300], [-60 + Math.sin(t) * 3, -760]], '#15101f', 5); x.fillStyle = '#fff2cc'; x.fill(circ(-60 + Math.sin(t) * 3, -742, 18, 22)); glow(x, -60, -742, 520, '#ffc878', .6); });
  },
  tub(ctx, t) { // foamy basin, origin = ground centre
    cel(ctx, poly([-150, -120], [150, -120], [122, 0], [-122, 0]), '#5f8fae', { lw: 4, ink: '#1c2a40', sh: '#3e6787', dx: -12, dy: 0, hi: '#9cc6de', hdx: 8, hdy: 3 }); for (const [a, b, r] of [[-120, -124, 30], [-80, -134, 38], [-32, -138, 40], [22, -140, 42], [74, -134, 38], [118, -124, 30], [-56, -118, 34], [48, -118, 34]]) { const k = 1 + .05 * Math.sin(t * 3 + a); ctx.fillStyle = rad(ctx, a - 8, b - 12, r * 1.3, [0, '#ffffff'], [.7, '#e6f1fb'], [1, '#b9d0e6']); ctx.fill(circ(a, b, r * k)); }
    for (let i = 0; i < 9; i++) { const u = (t * (.22 + hash(i) * .2) + hash(i * 3)) % 1, x = -110 + hash(i * 5) * 220 + Math.sin(t * 2 + i) * 14, y = -150 - u * 230, r = 7 + hash(i * 9) * 12; ctx.strokeStyle = `rgba(230,244,255,${.75 * (1 - u)})`; ctx.lineWidth = 2; ctx.stroke(circ(x, y, r)); ctx.fillStyle = `rgba(255,255,255,${.55 * (1 - u)})`; ctx.fill(circ(x - r * .35, y - r * .35, r * .22)); }
  },
};

// =============================================================== roadside kuih stall
const kuihTray = (x, a, y, w, kind) => {
  const r = rng(a + 7); if (kind === 'onde') for (let j = 0; j < 2; j++) for (let i = 0; i < 6 - j; i++) { cel(x, circ(a + 18 + i * (w - 30) / 5 + j * 12, y - 16 - j * 19, 13), '#7fb85a', { lw: 2.2, sh: '#568a3c', dx: -3, dy: -3 }); x.fillStyle = 'rgba(255,255,255,.85)'; for (let k = 0; k < 5; k++) x.fillRect(a + 10 + i * (w - 30) / 5 + j * 12 + r() * 14, y - 25 - j * 19 + r() * 14, 3, 1.6); }
  if (kind === 'lapis') for (let i = 0; i < 4; i++) { const b = a + 8 + i * (w - 16) / 4; for (let k = 0; k < 5; k++) { x.fillStyle = ['#f07f9d', '#fff1ee', '#f07f9d', '#fff1ee', '#7fc06a'][k]; x.fillRect(b, y - 40 + k * 7.4, (w - 34) / 4, 7.6); } x.strokeStyle = '#7a3a4c'; x.lineWidth = 2.2; x.strokeRect(b, y - 40, (w - 34) / 4, 37); }
  if (kind === 'karipap') for (let j = 0; j < 2; j++) for (let i = 0; i < 4 - j; i++) { const b = a + 26 + i * (w - 44) / 3 + j * 18, c = y - 8 - j * 21, p = new Path2D(); p.moveTo(b - 24, c); p.bezierCurveTo(b - 22, c - 28, b + 22, c - 28, b + 24, c); p.closePath(); cel(x, p, '#dfa14e', { lw: 2.4, sh: '#b1742c', dx: -3, dy: -3 }); for (let k = -2; k < 3; k++) line(x, [[b + k * 8, c - 3], [b + k * 8 + 2, c - 8]], '#8d5a22', 1.8); }
  if (kind === 'seri') for (let i = 0; i < 4; i++) { const b = a + 8 + i * (w - 16) / 4; cel(x, rrect(b, y - 20, (w - 34) / 4, 18, 2), '#fbf6ea', { lw: 2.2, sh: null, ink: '#557043' }); cel(x, rrect(b, y - 38, (w - 34) / 4, 19, 2), '#8dc56b', { lw: 2.2, sh: null, ink: '#557043' }); }
  cel(x, rrect(a - 4, y - 6, w + 8, 12, 5), '#c7cdd8', { lw: 2.6, sh: '#8f97a8', ink: '#3f4558', dy: -4, dx: 0 });
};
const stall = {
  back(ctx, cam, t, o = {}) {
    const d = o.day || 'day'; ctx.drawImage(sunsetSky('st-sky' + d, SKY[d], d === 'day' ? [860, 300, 60, '#fff3c4'] : d === 'day3' ? [840, 820, 70] : null).c, 0, 0);
    const cl = layer('st-cl', [0, 0, 1900, 900], .7, X => wrap(X, 1900, x => { for (const [a, b, w, s] of [[240, 300, 460, 3], [900, 480, 380, 5], [1450, 260, 520, 8]]) Q.cloud(x, a, b, w, '#ffffff', '#dbeaf5', s, .85); }), 2); drawLayer(ctx, cl, { ...cam, z: 1, x: cam.x + (o.ct === undefined ? t : o.ct) * 220, y: 960 }, .08, { tile: 1, a: d === 'day3' ? .5 : .9 });
    const far = layer('st-far', [-1400, -640, 1400, 40], .7, x => { Q.hills(x, -1400, 1400, -130, 210, '#7fb0b8', 4, '#a9cfc4'); Q.hills(x, -1400, 1400, -90, 130, '#6fa386', 8, '#8cbb86'); }); drawLayer(ctx, far, cam, .22);
    const mid = layer('st-mid', [-1300, -900, 1500, 20], .8, x => { Q.tree(x, -1020, -100, 1.9, '#5a944e', 3); Q.palm(x, -700, -96, 520, .1, { seed: 5 }); Q.tree(x, 140, -100, 1.6, '#5f9a50', 5); Q.palm(x, 420, -96, 600, -.1, { seed: 8 }); Q.palm(x, 560, -96, 470, .12, { seed: 2 }); Q.tree(x, 900, -100, 2.1, '#548d4b', 7); Q.bush(x, -350, -90, 1.6, '#4f8a45', 6); Q.bush(x, 700, -90, 1.7, '#4f8a45', 9); Q.banana(x, -180, -92, 1.1); Q.pole(x, 300, -92, 640, '#6d5a4c'); Q.pole(x, -560, -92, 640, '#6d5a4c'); Q.wires(x, -560, -700, 300, -700, 70, 'rgba(60,50,50,.7)'); Q.wires(x, 300, -700, 1500, -700, 90, 'rgba(60,50,50,.7)'); Q.wires(x, -1500, -700, -560, -700, 70, 'rgba(60,50,50,.7)'); }); drawLayer(ctx, mid, cam, .7);
    const rd = layer('st-road', [-1300, -130, 1500, 760], 1, x => { Q.grass(x, -1300, 1500, -110, 30, '#7fae52', 900, 5, 8); x.fillStyle = lin(x, 0, -118, 0, -8, [0, '#8a8794'], [1, '#6a6777']); x.fillRect(-1300, -118, 2800, 112); x.fillStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < 10; i++) x.fillRect(-1270 + i * 290, -68, 160, 7); x.fillStyle = '#d8cdb2'; x.fillRect(-1300, -14, 2800, 14);
      x.fillStyle = lin(x, 0, -4, 0, 740, [0, '#e2c08a'], [.3, '#c79a68'], [1, '#7d5444']); x.fillRect(-1300, -2, 2800, 770); const r = rng(4); for (let i = 0; i < 340; i++) { const y = Math.pow(r(), 1.4) * 700, s = .5 + y / 260; x.fillStyle = r() < .5 ? 'rgba(255,244,210,.3)' : 'rgba(110,64,40,.18)'; x.fill(circ(-1300 + r() * 2800, y, (4 + r() * 12) * s, (1.6 + r() * 3.4) * s)); } Q.grass(x, -1300, -620, 14, 34, '#82ad4e', 260, 6, 14); Q.grass(x, 820, 1500, 14, 34, '#82ad4e', 260, 7, 14); Q.texture(x, -1300, -130, 2800, 890, .14); }); drawLayer(ctx, rd, cam, 1);
  },
  booth(ctx, cam) { // canopy + posts go behind the seller
    const L = layer('st-booth', [-600, -760, 80, 40], 1.5, x => { for (const a of [-540, -30]) { x.fillStyle = lin(x, a, 0, a + 16, 0, [0, '#b98a5c'], [1, '#6d4a32']); x.fillRect(a, -640, 16, 640); }
      for (let i = 0; i < 10; i++) { x.fillStyle = i % 2 ? '#f7efe2' : '#d8524a'; x.fill(poly([-560 + i * 58 + 14, -700], [-560 + (i + 1) * 58 + 14 - 4, -700], [-590 + (i + 1) * 64, -600], [-590 + i * 64, -600])); const p = new Path2D(); p.moveTo(-590 + i * 64, -602); p.lineTo(-590 + (i + 1) * 64, -602); p.arc(-590 + i * 64 + 32, -602, 32, 0, Math.PI); p.closePath(); x.fill(p); } x.fillStyle = 'rgba(60,20,30,.2)'; x.fillRect(-592, -606, 644, 7); });
    drawLayer(ctx, L, cam, 1);
  },
  table(ctx, cam, o = {}) { // drawn over the seller's skirt
    const L = layer('st-table' + (o.empty ? 'e' : ''), [-600, -420, 120, 60], 1.7, x => { x.fillStyle = 'rgba(60,30,30,.25)'; x.fill(circ(-290, 8, 300, 22)); for (const a of [-546, -52]) { x.fillStyle = '#6d4a32'; x.fillRect(a, -210, 18, 214); } const cl = new Path2D(); cl.moveTo(-572, -222); cl.lineTo(-10, -222); cl.lineTo(-6, -84); for (let i = 0; i < 9; i++) cl.quadraticCurveTo(-38 - i * 63, -58, -69 - i * 63, -84); cl.lineTo(-576, -84); cl.closePath(); cel(x, cl, '#f3e8d2', { lw: 3.4, ink: '#6b4a3a', sh: '#cdb999', dx: 0, dy: -12 }); x.save(); x.clip(cl); x.strokeStyle = 'rgba(206,82,74,.5)'; x.lineWidth = 9; for (let i = 0; i < 20; i++) { x.beginPath(); x.moveTo(-580 + i * 32, -222); x.lineTo(-580 + i * 32, -50); x.stroke(); } for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(-580, -206 + i * 32); x.lineTo(0, -206 + i * 32); x.stroke(); } x.restore(); cel(x, rrect(-580, -234, 580, 18, 4), '#a5744a', { lw: 3.2, sh: '#7a5133', ink: '#3d281e', dy: -6, dx: 0 });
      if (!o.empty) { kuihTray(x, -566, -238, 124, 'karipap'); kuihTray(x, -430, -238, 124, 'lapis'); kuihTray(x, -294, -238, 124, 'onde'); kuihTray(x, -158, -238, 124, 'seri'); } else for (const a of [-566, -430, -294, -158]) kuihTray(x, a, -238, 124, '');
      cel(x, rrect(-440, -180, 290, 78, 6), '#7a5133', { lw: 3.4, ink: '#33201a', sh: '#5b3a26' }); x.fillStyle = '#fff2d2'; x.font = '37px BalooXB'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('KUIH RM1', -295, -139); });
    drawLayer(ctx, L, cam, 1);
  },
};

// =============================================================== lonely dining hall
const mansion = {
  back(ctx, cam, t, o = {}) {
    const L = layer('mn-main', [-1100, -1500, 1100, 760], 1.1, x => {
      x.fillStyle = lin(x, 0, -1500, 0, 0, [0, '#1a2142'], [1, '#36406a']); x.fillRect(-1100, -1500, 2200, 1510);
      for (let i = 0; i < 9; i++) { const a = -1080 + i * 250; x.strokeStyle = 'rgba(214,190,130,.35)'; x.lineWidth = 5; x.strokeRect(a, -400, 210, 340); x.strokeStyle = 'rgba(214,190,130,.2)'; x.strokeRect(a + 16, -384, 178, 308); } x.fillStyle = '#c9ab66'; x.fillRect(-1100, -430, 2200, 10); x.fillStyle = '#20284a'; x.fillRect(-1100, -46, 2200, 46);
      for (const a of [-620, 0, 620]) { const w = 250; const p = new Path2D(); p.moveTo(a - w / 2, -470); p.lineTo(a - w / 2, -1060); p.quadraticCurveTo(a, -1290, a + w / 2, -1060); p.lineTo(a + w / 2, -470); p.closePath(); x.fillStyle = lin(x, 0, -1280, 0, -470, [0, '#0c1230'], [1, '#3d4a86']); x.fill(p); x.save(); x.clip(p); glow(x, a + 40, -1000, 260, '#9fb6ff', .35); x.restore(); x.strokeStyle = '#c9ab66'; x.lineWidth = 12; x.stroke(p); x.lineWidth = 7; x.beginPath(); x.moveTo(a, -1170); x.lineTo(a, -470); x.moveTo(a - w / 2, -860); x.lineTo(a + w / 2, -860); x.stroke(); for (const s of [-1, 1]) { const c = new Path2D(), e = a + s * (w / 2 + 44); c.moveTo(e, -1210); c.lineTo(e - s * 100, -1210); c.bezierCurveTo(e - s * 96, -900, e - s * 34, -760, e - s * 52, -440); c.lineTo(e + s * 6, -440); c.closePath(); x.fillStyle = lin(x, e - 60, 0, e + 60, 0, [0, '#6a2036'], [.5, '#8f2f48'], [1, '#521528']); x.fill(c); } }
      x.fillStyle = lin(x, 0, 0, 0, 760, [0, '#3c456f'], [.4, '#262d50'], [1, '#0d1024']); x.fillRect(-1100, 0, 2200, 760); for (let i = 0; i < 12; i++) { x.fillStyle = 'rgba(180,195,240,.05)'; if (i % 2) x.fill(poly([-1100 + i * 190, 0], [-910 + i * 190, 0], [-1100 + i * 260, 760], [-1360 + i * 260, 760])); } Q.texture(x, -1100, -1500, 2200, 2260, .12);
    });
    drawLayer(ctx, L, cam, 1); inCam(ctx, cam, x => { const p = new Path2D(); for (const a of [-620, 0, 620]) for (let i = 0; i < 26; i++) { const y = ((hash(i + a) * 700 + t * 1000 * (.8 + hash(i * 3) * .4)) % 700); p.moveTo(a - 118 + hash(i * 7.1 + a) * 236, -1130 + y); p.lineTo(a - 124 + hash(i * 7.1 + a) * 236, -1098 + y); } x.strokeStyle = 'rgba(190,206,255,.28)'; x.lineWidth = 2; x.stroke(p);
      // chandelier
      const cx = 0, cy = -930; line(x, [[cx, -1500], [cx, cy]], '#c9ab66', 7); x.strokeStyle = '#d9bd78'; x.lineWidth = 8; for (const k of [-190, -110, 110, 190]) { const q = new Path2D(); q.moveTo(cx, cy); q.quadraticCurveTo(cx + k * .6, cy + 96, cx + k, cy + 30); x.stroke(q); x.fillStyle = '#fff6dd'; x.fillRect(cx + k - 6, cy - 4, 12, 34); glow(x, cx + k, cy - 14, 110, '#ffd994', .75 + .15 * noise(t * 7, k)); x.fillStyle = '#ffefbe'; x.fill(circ(cx + k, cy - 14, 6, 11)); } glow(x, cx, cy, 620, '#ffd38a', .26); });
  },
  chair(x, a, face, c = '#6a2036') { x.save(); x.translate(a, 0); x.scale(face, 1); cel(x, rrect(-74, -420, 40, 300, 14), '#8a6a35', { lw: 4, ink: '#2a1c12' }); cel(x, rrect(-62, -396, 34, 200, 12), c, { lw: 3 }); cel(x, rrect(-70, -176, 150, 32, 10), c, { lw: 4 }); for (const b of [-60, 58]) { x.fillStyle = '#6f5428'; x.fillRect(b, -146, 15, 146); } x.restore(); },
  table(ctx, cam, t) { // very long table with a feast
    const L = layer('mn-table', [-560, -560, 560, 60], 1.4, x => { const c = new Path2D(); c.moveTo(-470, -236); c.lineTo(470, -236); c.lineTo(482, -66); for (let i = 0; i < 12; i++) c.quadraticCurveTo(442 - i * 80.3, -36, 401.7 - i * 80.3, -66); c.lineTo(-482, -66); c.closePath(); x.fillStyle = 'rgba(0,0,0,.35)'; x.fill(circ(0, 4, 520, 26)); for (const a of [-420, 0, 400]) { x.fillStyle = '#4b3520'; x.fillRect(a, -90, 26, 94); } cel(x, c, '#e9ecf8', { lw: 4, ink: '#3b4266', sh: '#aeb7d8', dx: 0, dy: -16 }); cel(x, rrect(-484, -248, 968, 20, 8), '#f7f8ff', { lw: 4, ink: '#3b4266', sh: '#c3cae6', dx: 0, dy: -7 }); x.fillStyle = '#c9ab66'; x.fillRect(-470, -86, 940, 6);
      const Y = -248; for (const [a, w] of [[-330, 60], [-150, 74], [40, 84], [220, 64], [360, 50]]) cel(x, circ(a, Y - 3, w, 10), '#e4c878', { lw: 3, ink: '#6b4f1e', sh: '#a88336', dx: 0, dy: -4 });
      const ch = spline([[-206, Y - 8], [-196, Y - 54], [-150, Y - 78], [-104, Y - 58], [-92, Y - 8]], true, .5); cel(x, ch, '#c9742e', { lw: 3.4, sh: '#8f4a18', dx: -8, dy: -8, hi: '#eaa455' }); cel(x, limb2([-108, Y - 26], [-74, Y - 54]), '#c9742e', { lw: 3 }); cel(x, circ(-70, Y - 58, 8), '#fff4e0', { lw: 2.4, sh: null });
      for (const [a, b] of [[14, -20], [34, -22], [54, -20], [74, -14], [24, -40], [44, -42], [64, -36], [36, -60], [54, -58], [2, -14]]) cel(x, circ(a, Y + b, 13), '#6b3f8f', { lw: 2.2, sh: '#46265f', dx: -3, dy: -3 }); cel(x, circ(96, Y - 24, 21), '#e25b3c', { lw: 2.8 });
      cel(x, rrect(172, Y - 40, 96, 38, 5), '#f6dfe6', { lw: 3, sh: '#d6a9b8' }); cel(x, rrect(186, Y - 74, 68, 36, 5), '#f6dfe6', { lw: 3, sh: '#d6a9b8' }); for (const a of [196, 220, 244]) cel(x, circ(a, Y - 80, 7), '#d6304a', { lw: 2, sh: null });
      cel(x, circ(360, Y - 18, 36, 17), '#e98a4a', { lw: 3 }); for (const a of [340, 356, 372]) line(x, [[a, Y - 32], [a + 6, Y - 8]], '#a5521f', 3);
      for (const a of [-250, 130, 300]) { x.fillStyle = '#d9bd78'; x.fillRect(a - 5, Y - 106, 10, 104); cel(x, circ(a, Y - 4, 22, 6), '#d9bd78', { lw: 2.4 }); for (const k of [-26, 0, 26]) { line(x, [[a, Y - 74], [a + k, Y - 78], [a + k, Y - 104]], '#d9bd78', 5); x.fillStyle = '#fffaf0'; x.fillRect(a + k - 5, Y - 142, 10, 40); } } for (const a of [-392, 412]) { cel(x, circ(a, Y - 3, 40, 8), '#ffffff', { lw: 2.6, ink: '#59627a' }); } cel(x, poly([-352, Y - 78], [-316, Y - 78], [-324, Y - 44], [-344, Y - 44]), 'rgba(150,30,50,.85)', { lw: 2.6, sh: null }); line(x, [[-334, Y - 44], [-334, Y - 6]], '#b9c2da', 4); });
    drawLayer(ctx, L, cam, 1); inCam(ctx, cam, x => { for (const a of [-250, 130, 300]) for (const k of [-26, 0, 26]) { const f = noise(t * 8 + k, a) * 2; x.fillStyle = '#ffd76a'; x.fill(circ(a + k + f * .5, -248 - 154, 5, 12 + f)); glow(x, a + k, -404, 80, '#ffc066', .5); } });
  },
};
function limb2(a, b) { return U.limb(a, U.mid(a, b), b, 13, 10, 8); }

// =============================================================== twenty years later: a warm new home
const newHome = {
  back(ctx, cam, t) {
    const L = layer('nh-main', [-1000, -1400, 1000, 760], 1.35, x => {
      x.fillStyle = lin(x, 0, -1400, 0, 0, [0, '#f3d7a8'], [1, '#fbeacb']); x.fillRect(-1000, -1400, 2000, 1410); x.fillStyle = 'rgba(214,160,110,.16)'; for (let i = 0; i < 26; i++) x.fillRect(-1000 + i * 80, -1400, 34, 1400); x.fillStyle = '#c98d5e'; x.fillRect(-1000, -40, 2000, 42); x.fillStyle = '#e8b98a'; x.fillRect(-1000, -46, 2000, 7);
      const wx = -470, wy = -960, ww = 360, wh = 420; x.fillStyle = '#fffaf0'; x.fillRect(wx - 22, wy - 22, ww + 44, wh + 44); x.fillStyle = lin(x, 0, wy, 0, wy + wh, [0, '#8fd0f0'], [1, '#e6f6ee']); x.fillRect(wx, wy, ww, wh); x.save(); x.beginPath(); x.rect(wx, wy, ww, wh); x.clip(); Q.cloud(x, wx + 120, wy + 90, 180, '#fff', '#e6f3fb', 3, .9); Q.hills(x, wx, wx + ww, wy + wh - 90, 60, '#8cc48c', 4); Q.palm(x, wx + 280, wy + wh + 20, 260, -.1, { seed: 3, s: .8 }); Q.bush(x, wx + 80, wy + wh + 10, 1.1, '#6bab58', 3); x.restore(); x.fillStyle = '#fffaf0'; x.fillRect(wx + ww / 2 - 8, wy, 16, wh); x.fillRect(wx, wy + wh * .42, ww, 14); for (const s of [0, 1]) { const a = s ? wx + ww + 26 : wx - 26, k = s ? -1 : 1, p = new Path2D(); p.moveTo(a - k * 30, wy - 44); p.lineTo(a + k * 88, wy - 44); p.bezierCurveTo(a + k * 80, wy + 170, a + k * 44, wy + 280, a + k * 34, wy + wh + 60); p.lineTo(a - k * 30, wy + wh + 60); p.closePath(); x.fillStyle = lin(x, a - 40, 0, a + 90, 0, [0, '#ffffff'], [1, '#f1d6c2']); x.fill(p); } line(x, [[wx - 70, wy - 46], [wx + ww + 70, wy - 46]], '#a5744a', 11);
      // graduation portrait + the old wooden house
      cel(x, rrect(70, -930, 210, 260, 6), '#a5744a', { lw: 4, ink: '#4a2f22' }); x.fillStyle = '#dcebf2'; x.fillRect(88, -912, 174, 224); cel(x, spline([[110, -690], [118, -770], [160, -790], [205, -770], [236, -690]], true, .4), '#22325c', { lw: 3 }); cel(x, circ(172, -806, 40, 46), '#6fa8b8', { lw: 3 }); cel(x, circ(180, -802, 24, 29), '#eab98f', { lw: 2.6 }); x.strokeStyle = '#3a2320'; x.lineWidth = 3; x.beginPath(); x.arc(176, -808, 5, Math.PI, 0); x.moveTo(196, -808); x.arc(191, -808, 5, Math.PI * 2, Math.PI, true); x.stroke(); x.strokeStyle = '#b1493f'; x.beginPath(); x.arc(184, -796, 8, .2, Math.PI - .2); x.stroke(); cel(x, poly([118, -846], [176, -872], [234, -846], [176, -824]), '#1b2747', { lw: 3 }); line(x, [[228, -846], [232, -806]], '#e8b93f', 5); cel(x, rrect(128, -716, 90, 20, 8), '#fff6dc', { lw: 2.6 }); x.fillStyle = '#c23b3b'; x.fillRect(166, -717, 10, 22);
      cel(x, rrect(340, -890, 190, 150, 6), '#a5744a', { lw: 4, ink: '#4a2f22' }); x.save(); x.beginPath(); x.rect(354, -876, 162, 122); x.clip(); x.fillStyle = lin(x, 0, -876, 0, -754, [0, '#d6677a'], [1, '#ffd694']); x.fillRect(354, -876, 162, 122); x.fillStyle = '#7a9a48'; x.fillRect(354, -776, 162, 24); x.translate(384, -776); x.scale(.19, .19); Q.kampungHouse(x, {}); x.restore();
      cel(x, rrect(360, -600, 300, 20, 5), '#a5744a', { lw: 3 }); for (const [a, c] of [[400, '#e98a4a'], [440, '#6fa8b8'], [470, '#d6677a'], [498, '#7fb85a']]) cel(x, rrect(a, -690 + (a % 3) * 6, 26, 90 - (a % 3) * 6, 3), c, { lw: 2.6 }); cel(x, poly([570, -650], [630, -650], [622, -600], [578, -600]), '#d98d5e', { lw: 3 }); Q.grass(x, 575, 625, -648, 90, '#5fa050', 40, 5, 4);
      x.fillStyle = lin(x, 0, 0, 0, 760, [0, '#e0b487'], [.3, '#c08a62'], [1, '#6b4438']); x.fillRect(-1000, 0, 2000, 760); for (let i = 0; i < 6; i++) { x.fillStyle = 'rgba(110,60,40,.18)'; x.fillRect(-1000, 40 + i * i * 22, 2000, 4); } Q.texture(x, -1000, -1400, 2000, 2160, .1);
    });
    drawLayer(ctx, L, cam, 1); inCam(ctx, cam, x => { x.save(); x.globalCompositeOperation = 'soft-light'; x.fillStyle = lin(x, -470, -960, 200, 0, [0, 'rgba(255,240,190,.75)'], [1, 'rgba(255,230,160,0)']); x.fill(poly([-470, -960], [-110, -960], [560, 40], [-60, 40])); x.restore(); });
  },
  table(ctx, cam, t) {
    const L = layer('nh-table', [-420, -460, 420, 60], 1.8, x => { x.fillStyle = 'rgba(70,30,20,.3)'; x.fill(circ(0, 6, 300, 20)); for (const a of [-226, 196]) { x.fillStyle = lin(x, a, 0, a + 30, 0, [0, '#c08a5c'], [1, '#7d5234']); x.fillRect(a, -210, 30, 214); } cel(x, rrect(-252, -240, 504, 32, 10), '#c98d5e', { lw: 4, ink: '#4a2f22', sh: '#96623e', dx: 0, dy: -10 }); cel(x, poly([-122, -242], [122, -242], [134, -156], [-134, -156]), '#f7efe2', { lw: 3, ink: '#8b6a55', sh: '#d9c8b4', dx: 0, dy: -9 }); x.fillStyle = '#d8524a'; x.fillRect(-132, -173, 264, 7);
      const Y = -242, bowl = (a, w, h, c, f) => { x.fillStyle = f; x.fill(circ(a, Y - h + 2, w * .92, 11)); const p = new Path2D(); p.moveTo(a - w, Y - h); p.quadraticCurveTo(a - w * .8, Y, a - w * .4, Y); p.lineTo(a + w * .4, Y); p.quadraticCurveTo(a + w * .8, Y, a + w, Y - h); p.closePath(); cel(x, p, c, { lw: 3 }); };
      for (const a of [-138, 138]) cel(x, poly([a - 13, Y - 54], [a + 13, Y - 54], [a + 10, Y - 2], [a - 10, Y - 2]), 'rgba(226,120,110,.85)', { lw: 2.6, sh: null, ink: '#8b4a55' });
      bowl(-94, 41, 32, '#6fa8b8', '#e39a3a'); for (const [a, b] of [[-114, -38], [-92, -43], [-72, -38]]) cel(x, circ(a, Y + b, 14, 10, .3), '#c26a2c', { lw: 2.4 }); bowl(94, 39, 30, '#f3e8d2', '#5fa050'); for (const [a, b, k] of [[77, -35, .4], [95, -40, -.3], [113, -35, .2]]) cel(x, circ(a, Y + b, 15, 6.5, k), '#6bb04e', { lw: 2.2 });
      x.save(); x.translate(0, Y); x.scale(.6, .74); cel(x, circ(0, -3, 92, 11), '#fff', { lw: 3.6, ink: '#59627a' }); const fs = spline([[-78, -14], [-40, -42], [20, -42], [58, -18], [84, -36], [80, -4], [52, -10], [0, -4]], true, .5); cel(x, fs, '#d9823a', { lw: 3.6, hi: '#f3b56a', sh: '#a55a1f' }); x.fillStyle = '#2a1a18'; x.fill(circ(-54, -22, 4)); for (const a of [-20, 4, 28]) line(x, [[a, -36], [a + 8, -12]], '#a55a1f', 3.4); cel(x, circ(6, -40, 11, 5, .3), '#d8302f', { lw: 2.4 }); x.restore();
      for (const a of [-190, 190]) { cel(x, circ(a, Y - 3, 52, 9), '#ffffff', { lw: 2.8, ink: '#59627a' }); cel(x, spline([[a - 32, Y - 8], [a - 23, Y - 29], [a, Y - 37], [a + 23, Y - 29], [a + 32, Y - 8]], true, .5), '#fdf8ee', { lw: 2.6, ink: '#8b765f', sh: '#ddd0bf' }); } });
    drawLayer(ctx, L, cam, 1);
  },
};

module.exports = { rainRoad, kampungRoad, houseExt, houseInt, site, wash, stall, mansion, newHome, SKY, sunsetSky, plate };
