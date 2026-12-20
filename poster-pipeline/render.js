#!/usr/bin/env node
// Render setiap <section class="poster"> dalam posters.html kepada PNG.
//   guna: node render.js [FOLDER_OUTPUT] [--scale 2] [--only 1,3]
// Perlu Playwright + Chromium (npm i -D playwright && npx playwright install chromium).
const path = require('node:path');
const fs = require('node:fs');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(name);
  return i >= 0 ? args.splice(i, 2)[1] : def;
};
const scale = Number(opt('--scale', '2'));
const only = opt('--only', '');
const outDir = path.resolve(args[0] || path.join(__dirname, '..', 'output', 'posters'));
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.join(__dirname, 'posters.html'));
  await page.waitForLoadState('networkidle');
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map((im) => im.decode().catch(() => {})));
  });
  const missing = await page.evaluate(async () => {
    const faces = ['40px "Anton"', '500 40px "Poppins"', '600 40px "Poppins"', '700 40px "Poppins"'];
    await Promise.all(faces.map((f) => document.fonts.load(f).catch(() => [])));
    return faces.filter((f) => !document.fonts.check(f));
  });
  if (missing.length) throw new Error('Fon tidak dimuatkan: ' + missing.join(', ') + ' (jalankan npm install)');

  const want = only ? new Set(only.split(',').map(Number)) : null;
  const posters = await page.$$('section.poster');
  for (let i = 0; i < posters.length; i++) {
    if (want && !want.has(i + 1)) continue;
    const id = await posters[i].getAttribute('id');
    const file = path.join(outDir, `${String(i + 1).padStart(2, '0')}-${id}.png`);
    await posters[i].screenshot({ path: file });
    console.log(file);
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
