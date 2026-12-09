// Render animasi index.html ke video menggunakan Playwright (Chromium) + FFmpeg.
//   node render.cjs stills 0.5,3,5.6         -> output/stills/t_<saat>.png (semakan pantas)
//   node render.cjs video output/x.mp4 [N]   -> video tanpa audio, N pekerja selari (lalai 3)
// Kiu bunyi ditulis ke output/cues.json untuk sfx.py.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const ROOT = __dirname;
const OUT = path.join(ROOT, 'output');

async function openPage(browser) {
  const ctx = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.error('[pageerror]', e.message));
  await page.goto('file://' + path.join(ROOT, 'index.html'));
  await page.waitForFunction(() => window.READY === true || window.INIT_ERROR, null, { timeout: 60000 });
  const err = await page.evaluate(() => window.INIT_ERROR || null);
  if (err) throw new Error('init gagal: ' + err);
  return page;
}

async function shoot(page, t) {
  await page.evaluate((tt) => window.ANIM.renderFrame(tt), t);
  return page.screenshot({ type: 'png', animations: 'allow', caret: 'initial' });
}

function encoder(file) {
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', process.env.CRF || '18', '-g', '60',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    file];
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  return { ff, done };
}

async function write(ff, buf) {
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
}

async function main() {
  const mode = process.argv[2] || 'video';
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const first = await openPage(browser);
  const info = await first.evaluate(() => ({ END: window.ANIM.END, FPS: window.ANIM.FPS, cues: window.ANIM.CUES }));
  fs.writeFileSync(path.join(OUT, 'cues.json'), JSON.stringify(info, null, 1));

  if (mode === 'stills') {
    const dir = path.join(OUT, 'stills');
    fs.mkdirSync(dir, { recursive: true });
    const times = (process.argv[3] || '0.5,3,5.6,8.4,10,15,18,22,26,30,34').split(',').map(Number);
    for (const t of times) {
      const buf = await shoot(first, t);
      fs.writeFileSync(path.join(dir, `t_${t.toFixed(2).padStart(6, '0')}.png`), buf);
    }
    console.log('stills:', times.join(', '));
  } else {
    const file = path.resolve(process.argv[3] || path.join(OUT, 'video_tanpa_audio.mp4'));
    const workers = Math.max(1, parseInt(process.argv[4] || '3', 10));
    const N = Math.round(info.END * info.FPS);
    const pages = [first];
    for (let i = 1; i < workers; i++) pages.push(await openPage(browser));
    const per = Math.ceil(N / workers);
    const segs = [];
    const t0 = Date.now();
    let doneFrames = 0;
    await Promise.all(pages.map(async (page, w) => {
      const a = w * per, b = Math.min(N, a + per);
      const seg = path.join(OUT, `seg_${w}.mp4`);
      segs[w] = seg;
      const { ff, done } = encoder(seg);
      for (let f = a; f < b; f++) {
        await write(ff, await shoot(page, f / info.FPS));
        doneFrames++;
        if (doneFrames % 150 === 0) {
          const s = (Date.now() - t0) / 1000;
          console.log(`${doneFrames}/${N} bingkai, ${s.toFixed(0)} s`);
        }
      }
      ff.stdin.end();
      await done;
    }));
    const list = path.join(OUT, 'segs.txt');
    fs.writeFileSync(list, segs.map((s) => `file '${s}'`).join('\n') + '\n');
    await new Promise((res, rej) => {
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy',
        '-movflags', '+faststart', file], { stdio: 'inherit' });
      ff.on('close', (c) => (c === 0 ? res() : rej(new Error('concat ' + c))));
    });
    segs.forEach((s) => fs.unlinkSync(s));
    fs.unlinkSync(list);
    console.log(`siap: ${file} (${N} bingkai, ${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  await browser.close();
}

main().catch((e) => { console.error(e); process.exit(1); });
