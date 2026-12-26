'use strict';
// Render semua babak ke segmen video (selari), kemudian gabung + audio -> MP4 akhir.
// guna: node src/render.js work/seg [--only s1a,s2b] [--jobs 4]      (segmen, satu fail setiap babak)
//       node src/render.js work/seg --mux work/mix.wav output/video.mp4
const { fork, spawn } = require('child_process'), fs = require('fs'), path = require('path');
const FF = ['-hide_banner', '-loglevel', 'error', '-y'], arg = (k, d) => { const i = process.argv.indexOf(k); return i < 0 ? d : process.argv[i + 1]; };
const run = (bin, a) => new Promise((ok, no) => { const p = spawn(bin, a, { stdio: ['ignore', 'inherit', 'inherit'] }); p.on('exit', c => c ? no(new Error(`${bin} ${c}`)) : ok()); });

if (process.env.RENDER_WORKER) { // ---- worker: draw frames, pipe raw RGBA into ffmpeg
  const { createCanvas } = require('@napi-rs/canvas'); require('./film'); const D = require('./direct'), { W, H } = require('./stage'); const cv = createCanvas(W, H);
  process.on('message', async j => {
    if (!j) process.exit(0);
    const tmp = j.out + '.part.mkv', p = spawn('ffmpeg', [...FF, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(D.FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '10', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((ok, no) => p.on('exit', c => c ? no(new Error('ffmpeg ' + c)) : ok())); const t0 = Date.now();
    for (let f = j.f0; f < j.f1; f++) { D.frame(cv, f); const b = Buffer.from(cv.data()); if (!p.stdin.write(b)) await new Promise(r => p.stdin.once('drain', r)); }
    p.stdin.end(); await done; fs.renameSync(tmp, j.out); process.send({ id: j.id, n: j.f1 - j.f0, ms: Date.now() - t0 });
  }); process.send({ ready: 1 });
} else (async () => {
  const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true }); require('./film'); const D = require('./direct'), cue = D.cueSheet(), F = t => Math.round(t * D.FPS), total = Math.ceil(cue.dur * D.FPS - 1e-6);
  const jobs = cue.shots.map((s, i) => ({ id: s.id, f0: F(s.t0), f1: i + 1 < cue.shots.length ? F(cue.shots[i + 1].t0) : total, out: path.join(dir, `${s.id}.mkv`) }));
  if (process.argv.includes('--mux')) {
    const i = process.argv.indexOf('--mux'), wav = process.argv[i + 1], out = process.argv[i + 2], list = path.join(dir, 'list.txt'); fs.mkdirSync(path.dirname(out), { recursive: true }); for (const j of jobs) if (!fs.existsSync(j.out)) throw new Error('tiada segmen ' + j.id); fs.writeFileSync(list, jobs.map(j => `file '${path.resolve(j.out)}'`).join('\n'));
    await run('ffmpeg', [...FF, '-stats', '-f', 'concat', '-safe', '0', '-i', list, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', arg('--preset', 'slow'), '-crf', arg('--crf', '25'), '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-g', '120', '-x264-params', 'aq-mode=3:aq-strength=0.7:deblock=1,1:bframes=5:psy-rd=0.4,0', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-r', String(D.FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-metadata', 'title=Abang Dah Makan', '-metadata', 'comment=Animasi, muzik dan suara dijana komputer (AI)', out]); console.log('JADI', out); return;
  }
  const only = arg('--only', '').split(',').filter(Boolean), q = jobs.filter(j => !only.length || only.includes(j.id)).sort((a, b) => (b.f1 - b.f0) - (a.f1 - a.f0)), N = Math.min(+arg('--jobs', 4), q.length), all = q.reduce((s, j) => s + j.f1 - j.f0, 0); let n = 0, live = N; const t0 = Date.now();
  await new Promise((ok, no) => { for (let w = 0; w < N; w++) { const c = fork(__filename, [], { env: { ...process.env, RENDER_WORKER: '1' }, execArgv: ['--max-old-space-size=3000'] }); c.on('message', m => { if (m.id) { n += m.n; console.log(`${m.id} ${m.n}f ${(m.ms / m.n).toFixed(0)}ms/f  ${n}/${all}  ${((Date.now() - t0) / 1000).toFixed(0)}s`); } const j = q.shift(); c.send(j || null); if (!j) live--; if (!live && n === all) ok(); }); c.on('exit', code => { if (code) no(new Error('worker ' + code)); else if (n === all) ok(); }); } }); console.log(`SIAP ${all} bingkai, ${((Date.now() - t0) / 1000).toFixed(0)}s`); process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
