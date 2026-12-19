"""Render the gala timeline: full/chunked video encode, or still previews.

  render.py video  --layout 169 --out x.mp4 [--from F] [--to F]
  render.py stills --layout 169 --times 1.5,12,30 --dir previews/ [--scale 0.5]
"""
import argparse, os, subprocess, sys, time
import numpy as np
import cv2
from engine import Finisher, to_u8
import gala

FPS = 30


def build(layout):
    if layout == '916v2':
        import gala_v2
        return gala_v2.build()
    return gala.build_169() if layout == '169' else gala.build_916()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['video', 'stills'])
    ap.add_argument('--layout', default='169')
    ap.add_argument('--out')
    ap.add_argument('--from', dest='f0', type=int, default=0)
    ap.add_argument('--to', dest='f1', type=int, default=None)
    ap.add_argument('--times', default='')
    ap.add_argument('--dir', default='previews')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--crf', default='17')
    a = ap.parse_args()
    tl = build(a.layout)
    W, H = tl.W, tl.H
    fin = Finisher(W, H)
    rng = np.random.default_rng(5)
    if a.mode == 'stills':
        os.makedirs(a.dir, exist_ok=True)
        for ts in a.times.split(','):
            t = float(ts)
            t0 = time.time()
            f = fin(tl.frame(t), int(t * FPS))
            img = to_u8(f, rng)
            if a.scale != 1:
                img = cv2.resize(img, (int(W * a.scale), int(H * a.scale)), interpolation=cv2.INTER_AREA)
            cv2.imwrite(os.path.join(a.dir, f'{a.layout}_{t:07.2f}.png'), img[..., ::-1])
            print(f't={t:.2f} {time.time() - t0:.2f}s', flush=True)
        return
    total = int(round(tl.end * FPS))
    f1 = total if a.f1 is None else min(a.f1, total)
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-profile:v', 'high', '-level:v', '4.2', '-g', '60',
           '-bf', '3', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(a.f0, f1):
        if i % 30 == 0:  # drop decoded clip frames, cards and backdrops once their scene is behind us
            for sc in tl.scenes:
                if sc.v1 < i / FPS - 0.1 and not getattr(sc, '_released', False):
                    sc.release()
                    sc._released = True
        f = fin(tl.frame(i / FPS), i)
        p.stdin.write(to_u8(f, rng).tobytes())
        if (i - a.f0) % 150 == 0:
            el = time.time() - t0
            print(f'[{a.f0}-{f1}] frame {i} ({(i - a.f0 + 1) / max(el, 1e-3):.1f} fps)', flush=True)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()
