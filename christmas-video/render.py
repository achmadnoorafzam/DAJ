#!/usr/bin/env python3
"""Render the 9:16 Christmas reel from the EDL.

  python3 render.py stills 1.5 10 30          # JPG previews at given seconds
  python3 render.py video OUT.mp4 [--workers 4] [--music medley_mix.wav]
  python3 render.py mux OUT.mp4               # redo audio mix/master on the rendered video

Landscape photos and landscape videos are never cropped away: they are shown in a
band over a blurred copy of themselves and pan from one edge to the other, so every
part of the picture is on screen at some point of the shot.
"""
import glob
import json
import math
import os
import subprocess
import sys
import time
import wave
import zlib
from multiprocessing import Process

import cv2
import numpy as np
from PIL import Image, ImageOps

import edl
import fx

W, H, FPS = fx.W, fx.H, edl.FPS
SCRATCH = fx.WORK_DIR            # working folder (default: ./work, ignored by git)
SRC_DIR = os.environ.get('XMAS_SRC', os.path.join(SCRATCH, 'src'))
SRC2_DIR = os.environ.get('XMAS_SRC2', os.path.join(SCRATCH, 'src2'))   # second folder (Canon photos)
cv2.setNumThreads(1)


def sources():
    vids = sorted(glob.glob(os.path.join(SRC_DIR, '*.mp4')))
    imgs = sorted(glob.glob(os.path.join(SRC_DIR, '*.jpg')))
    m = {f'V{i:02d}': p for i, p in enumerate(vids)}
    m.update({f'I{i:02d}': p for i, p in enumerate(imgs)})
    imgs2 = sorted(glob.glob(os.path.join(SRC2_DIR, '*.JPG')) + glob.glob(os.path.join(SRC2_DIR, '*.jpg')))
    m.update({f'P{i:02d}': p for i, p in enumerate(imgs2)})
    return m


def is_video(src):
    return SRC[src].lower().endswith(('.mp4', '.mov'))


SRC = sources()


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height:format=duration', '-of', 'json', path])
    j = json.loads(out)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


# ------------------------------------------------------------------ media access
class VideoReader:
    def __init__(self, path, t_start):
        self.w, self.h, self.dur = probe(path)
        self.t_start = max(0.0, min(t_start, self.dur - 0.05))
        self.next_idx = 0
        self.last = None
        self.eof = False
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{self.t_start:.3f}', '-i', path, '-an', '-fps_mode', 'passthrough',
               '-vf', 'scale=in_color_matrix=bt709:in_range=tv:flags=bicubic,format=rgb24',
               '-f', 'rawvideo', '-']
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 2)
        self.fsize = self.w * self.h * 3

    def get(self, t_src):
        idx = int(round((t_src - self.t_start) * FPS))
        idx = max(idx, 0)
        while (self.next_idx <= idx or self.last is None) and not self.eof:
            buf = self.proc.stdout.read(self.fsize)
            if len(buf) < self.fsize:
                self.eof = True
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.next_idx += 1
        return self.last

    def close(self):
        try:
            self.proc.kill()
            self.proc.wait(timeout=2)
        except Exception:
            pass


_PHOTO_CACHE = {}


PHOTO_MAX = 3200   # longest side kept in memory (bands are at most ~1340 px tall)


def photo(path):
    if path not in _PHOTO_CACHE:
        im = Image.open(path)
        if max(im.size) >= 2 * PHOTO_MAX:
            im.draft('RGB', (im.width // 2, im.height // 2))     # fast JPEG decode at half size
        im = ImageOps.exif_transpose(im).convert('RGB')
        if max(im.size) > PHOTO_MAX:
            s = PHOTO_MAX / max(im.size)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        _PHOTO_CACHE[path] = np.asarray(im)
    return _PHOTO_CACHE[path]


def resize_to_height(img, h):
    w = int(round(img.shape[1] * h / img.shape[0]))
    interp = cv2.INTER_AREA if h < img.shape[0] else cv2.INTER_CUBIC
    return cv2.resize(img, (w, h), interpolation=interp)


def blurred_cover(img, sigma=26, dark=0.42, sat=1.15):
    """Blurred, darkened copy that fills the 1080x1920 frame (background for band shots)."""
    sh, sw = img.shape[:2]
    s = max(W / sw, H / sh)
    small_w, small_h = max(1, int(sw * s / 8)), max(1, int(sh * s / 8))
    small = cv2.resize(img, (small_w, small_h), interpolation=cv2.INTER_AREA)
    x0 = (small_w - W // 8) // 2
    y0 = (small_h - H // 8) // 2
    small = small[max(0, y0):max(0, y0) + H // 8, max(0, x0):max(0, x0) + W // 8]
    small = cv2.GaussianBlur(small.astype(np.float32) / 255.0, (0, 0), sigma / 8)
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    big = fx.saturate(big, sat) * dark
    return np.clip(big, 0, 1)


# ------------------------------------------------------------------ helpers
def kf(keys, t):
    """Piecewise ease-in-out interpolation of [(t, v), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta) if tb > ta else 1.0
            return va + (vb - va) * fx.ease_in_out(u)
    return keys[-1][1]


def kf_lin(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta) if tb > ta else 1.0
            return va + (vb - va) * u
    return keys[-1][1]


def tdur(shot):
    kind, d = shot.get('tin', ('cut', 0))
    return d if kind in ('dissolve',) else 0.0


SHOTS = edl.SHOTS
for i, s in enumerate(SHOTS):
    s['idx'] = i
    nxt = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
    s['pre'] = tdur(s) / 2
    s['post'] = tdur(nxt) / 2 if nxt else 0.0
    s['w0'] = s['t0'] - s['pre']
    s['w1'] = s['t1'] + s['post']


# ------------------------------------------------------------------ grading
GLOBAL_LOOK = dict(contrast=1.25, warmth=0.55)
_GRADE_CACHE = {}
_MEDIANS = {}


def _sample_frames(shot):
    """Small RGB frames at 25/50/75 % of the shot, read independently of the render order
    so that every worker computes exactly the same exposure for a shot."""
    path = SRC[shot['src']]
    if not is_video(shot['src']):
        return [cv2.resize(photo(path), (192, 192), interpolation=cv2.INTER_AREA)]
    out = []
    dur = shot['t1'] - shot['t0']
    for q in (0.25, 0.5, 0.75):
        ts = shot.get('inp', 0.0) + q * dur
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ts:.3f}', '-i', path, '-frames:v', '1',
                              '-vf', 'scale=192:192:in_color_matrix=bt709:in_range=tv,format=rgb24',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(raw) == 192 * 192 * 3:
            out.append(np.frombuffer(raw, np.uint8).reshape(192, 192, 3))
    return out


def precompute_medians():
    cache = os.path.join(SCRATCH, 'grade_medians.json')
    sig = {str(s['idx']): f"{s['src']}@{s.get('inp', 0)}:{s['t1'] - s['t0']:.3f}" for s in SHOTS}
    if os.path.exists(cache):
        j = json.load(open(cache))
        if j.get('sig') == sig:
            _MEDIANS.update({int(k): v for k, v in j['med'].items()})
            return
    for s in SHOTS:
        fr = _sample_frames(s)
        lum = [0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2] for f in fr]
        _MEDIANS[s['idx']] = float(np.median(np.concatenate([l.ravel() for l in lum])) / 255.0)
    json.dump(dict(sig=sig, med={str(k): v for k, v in _MEDIANS.items()}), open(cache, 'w'), indent=1)


def shot_grade(shot):
    """Automatic exposure per shot + global warm look. Returns (luts, sat, bloom_strength)."""
    key = shot['idx']
    if key in _GRADE_CACHE:
        return _GRADE_CACHE[key]
    if not _MEDIANS:
        precompute_medians()
    m = float(np.clip(_MEDIANS[key], 0.03, 0.95))
    target = 0.40 if m < 0.33 else 0.47
    g = math.log(target) / math.log(m)          # y = x ** g moves median to target
    g = min(1.12, max(0.72, g))
    gamma = 1.0 / g
    night = m < 0.33
    luts = fx.make_lut(contrast=GLOBAL_LOOK['contrast'], gamma=gamma, warmth=GLOBAL_LOOK['warmth'])
    res = (luts, 1.12 if night else 1.08, 0.30 if night else 0.14)
    _GRADE_CACHE[key] = res
    return res


# ------------------------------------------------------------------ shot rendering
class ShotRenderer:
    def __init__(self):
        self.readers = {}
        self.band_cache = {}
        self.bg_cache = {}
        self.full_cache = {}

    def reader(self, shot, t_src):
        r = self.readers.get(shot['idx'])
        if r is None:
            r = VideoReader(SRC[shot['src']], t_src)
            self.readers[shot['idx']] = r
        return r

    def release_before(self, t):
        for idx in list(self.readers):
            if SHOTS[idx]['w1'] < t - 0.2:
                self.readers[idx].close()
                del self.readers[idx]

    def source_frame(self, shot, t):
        if is_video(shot['src']):
            t_src = shot.get('inp', 0.0) + (t - shot['t0'])
            return self.reader(shot, max(0.0, shot.get('inp', 0.0) - shot['pre'])).get(t_src)
        return photo(SRC[shot['src']])

    def norm_u(self, shot, t):
        return fx.clamp01((t - shot['w0']) / max(1e-6, shot['w1'] - shot['w0']))

    def render(self, shot, t):
        frame = self.source_frame(shot, t)
        u = self.norm_u(shot, t)
        punch = 1.0
        if shot.get('punch') and t >= shot['t0']:
            punch = 1.0 + 0.07 * math.exp(-(t - shot['t0']) / 0.16)
        if shot['layout'] == 'full':
            img = self._full(shot, frame, u, punch)
        else:
            img = self._band(shot, frame, t, u, punch)
        luts, sat, bl = shot_grade(shot)
        img = fx.apply_lut(img, luts)
        f = img.astype(np.float32) * (1.0 / 255.0)
        f = fx.saturate(f, sat)
        f = fx.bloom(f, strength=bl)
        if shot.get('blur'):
            sigma = kf(shot['blur'], t)
            if sigma > 0.3:
                small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                small = cv2.GaussianBlur(small, (0, 0), sigma / 4)
                bl_img = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
                mix = fx.clamp01(sigma / 4.0)
                f = f * (1 - mix) + bl_img * mix
        if shot.get('dark'):
            f = f * kf(shot['dark'], t)
        return f

    def _full(self, shot, frame, u, punch):
        if not is_video(shot['src']):
            key = ('full', shot['src'])
            if key not in self.full_cache:
                img = photo(SRC[shot['src']])
                cover = max(W / img.shape[1], H / img.shape[0])
                zmax = max(shot.get('zoom', (1, 1))) * 1.1
                tw = int(img.shape[1] * cover * zmax)
                th = int(img.shape[0] * cover * zmax)
                self.full_cache[key] = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
            frame = self.full_cache[key]
        sh, sw = frame.shape[:2]
        cover = max(W / sw, H / sh)
        z0, z1 = shot.get('zoom', (1.0, 1.0))
        z = z0 + (z1 - z0) * fx.ease_in_out(u) if not is_video(shot['src']) else z0 + (z1 - z0) * u
        s = cover * z * punch
        (cx0, cy0), (cx1, cy1) = shot.get('center', ((0.5, 0.5), (0.5, 0.5)))
        e = fx.ease_in_out(u)
        cx = (cx0 + (cx1 - cx0) * e) * sw
        cy = (cy0 + (cy1 - cy0) * e) * sh
        hw, hh = W / (2 * s), H / (2 * s)
        cx = min(max(cx, hw), sw - hw)
        cy = min(max(cy, hh), sh - hh)
        M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
        interp = cv2.INTER_AREA if s < 0.7 else cv2.INTER_LINEAR
        return cv2.warpAffine(frame, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

    def _band(self, shot, frame, t, u, punch):
        bh = shot.get('band_h', 1300)
        is_photo = not is_video(shot['src'])
        if is_photo:
            key = ('band', shot['src'], bh)
            if key not in self.band_cache:
                self.band_cache[key] = resize_to_height(frame, bh)
                self.bg_cache[key] = blurred_cover(frame)
            fg = self.band_cache[key]
            bg = self.bg_cache[key]
            s = 1.0
            sw = fg.shape[1]
        else:
            fg = frame
            s = bh / frame.shape[0]
            sw = frame.shape[1] * s
            bg = blurred_cover(frame)
        # pan position p in [0, 1]: 0 = left edge visible, 1 = right edge visible
        if shot.get('pan_abs'):
            p = kf(shot['pan'], t - shot['t0'])
        else:
            p = kf(shot['pan'], u)
        overflow = max(0.0, sw - W)
        x_off = -p * overflow
        y0 = (H - bh) / 2
        if punch != 1.0:
            s2 = s * punch
            x_off = x_off * punch - (punch - 1) * W / 2
            y0 = y0 - (punch - 1) * bh / 2
            s = s2
        M = np.float32([[s, 0, x_off], [0, s, y0]])
        interp = cv2.INTER_LINEAR
        fgw = cv2.warpAffine(fg, M, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT)
        out = (bg * 255).astype(np.uint8)
        top = int(round(max(0, y0)))
        bot = int(round(min(H, y0 + fg.shape[0] * s)))
        out[top:bot] = fgw[top:bot]
        # shadow + gold hairlines around the band
        out_f = out.astype(np.float32)
        for k in range(26):
            a = 0.45 * (1 - k / 26) ** 2
            if top - 1 - k >= 0:
                out_f[top - 1 - k] *= (1 - a)
            if bot + k < H:
                out_f[bot + k] *= (1 - a)
        gold = np.array([226, 190, 110], np.float32)
        for yy in (top, bot - 1):
            if 0 <= yy < H:
                out_f[yy] = out_f[yy] * 0.25 + gold * 0.75
        return np.clip(out_f, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ text
_RADIAL = {}


def radial_dark_cached(f, cx, cy, rx, ry, strength=0.5):
    key = (cx, cy, rx, ry)
    if key not in _RADIAL:
        yy, xx = np.ogrid[0:H, 0:W]
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        _RADIAL[key] = np.exp(-d).astype(np.float32)[..., None]
    f *= (1 - _RADIAL[key] * strength)


class Texts:
    def __init__(self):
        self.layers = {}
        self.bbox = {}
        for tx in edl.TEXTS:
            layer = fx.render_block([dict(l) for l in tx['lines']])
            ys, xs = np.nonzero(layer.mask > 0.2)
            self.layers[tx['id']] = layer
            # ink extent relative to the layer centre
            self.bbox[tx['id']] = (xs.min() - layer.w / 2, ys.min() - layer.h / 2,
                                   xs.max() - layer.w / 2, ys.max() - layer.h / 2)

    def draw(self, f, t, sparkles):
        for tx in edl.TEXTS:
            if not (tx['t0'] - 0.05 <= t <= tx['t1'] + 0.05):
                continue
            anim = tx.get('anim', 'rise')
            fin, fout = {'rise': (0.7, 0.5), 'caption': (0.5, 0.45), 'sub': (0.15, 0.2)}.get(anim, (0.5, 0.5))
            a_in = fx.ease_out((t - tx['t0']) / fin)
            a_out = fx.ease_in_out((tx['t1'] - t) / fout)
            alpha = max(0.0, min(a_in, a_out))
            if alpha <= 0.004:
                continue
            dy = 0.0
            scale = 1.0
            if anim == 'rise':
                dy = 46 * (1 - a_in)
                scale = 1.0 + 0.035 * (1 - a_in)
            elif anim == 'caption':
                dy = 26 * (1 - a_in)
            layer = self.layers[tx['id']]
            cy = tx['cy'] + dy
            if tx.get('backdrop'):
                by, rx, ry = tx['backdrop']
                radial_dark_cached(f, W / 2, by, rx, ry, strength=0.55 * alpha)
            if anim in ('caption', 'sub'):
                fx.gradient_panel(f, cy - layer.h / 2 + 40, cy + layer.h / 2 - 40, strength=0.5 * alpha, feather=140)
            shine = None
            if tx.get('shine'):
                s0, s1 = tx['shine']
                if s0 <= t <= s1:
                    shine = (t - s0) / (s1 - s0)
            fx.composite_text(f, layer, W / 2, cy, alpha=alpha, scale=scale, shine=shine)
            if anim == 'rise':
                bx0, by0, bx1, by1 = self.bbox[tx['id']]
                region = (W / 2 + bx0, cy + by0, W / 2 + bx1, cy + by1)
                sparkles.field(f, t, region, n=7, seed=zlib.crc32(tx['id'].encode()) % 1000, intensity=0.75 * alpha)


# ------------------------------------------------------------------ frame compositor
class Compositor:
    def __init__(self):
        self.sr = ShotRenderer()
        self.snow = fx.Snow()
        self.bokeh = fx.Bokeh()
        self.sparkles = fx.Sparkles()
        self.texts = Texts()

    def frame(self, t):
        active = [s for s in SHOTS if s['w0'] <= t < s['w1'] or (s is SHOTS[-1] and t >= s['w0'])]
        self.sr.release_before(t)
        if not active:
            f = np.zeros((H, W, 3), np.float32)
        elif len(active) == 1:
            s = active[0]
            f = self.sr.render(s, t)
            kind, d = s.get('tin', ('cut', 0))
            if kind == 'fade' and t < s['t0'] + d:
                f *= fx.ease_in_out((t - s['t0']) / d)
        else:
            a, b = active[0], active[-1]
            fa = self.sr.render(a, t)
            fb = self.sr.render(b, t)
            d = tdur(b)
            alpha = fx.smoothstep((t - (b['t0'] - d / 2)) / d) if d > 0 else (1.0 if t >= b['t0'] else 0.0)
            f = fa * (1 - alpha) + fb * alpha
        # flash cuts / accents
        flash_times = [s['t0'] for s in SHOTS if s.get('tin', ('cut', 0))[0] == 'flash'] + edl.FLASHES
        for tf in flash_times:
            if tf - 0.08 <= t <= tf + 0.6:
                if t < tf:
                    a = 0.5 * (t - (tf - 0.08)) / 0.08
                else:
                    a = 0.85 * math.exp(-(t - tf) / 0.16)
                f += a * (np.array([1.0, 0.95, 0.85], np.float32) - f)
        for (t0, dur, direc) in edl.LEAKS:
            fx.light_leak(f, t, t0, dur, strength=0.5, direction=direc)
        dens, inten = kf_lin([(k[0], k[1]) for k in edl.SNOW], t), kf_lin([(k[0], k[2]) for k in edl.SNOW], t)
        self.snow.draw(f, t, density=dens, intensity=inten)
        self.bokeh.draw(f, t, intensity=kf_lin(edl.BOKEH, t))
        for (tb, bx, by) in edl.BURSTS:
            self.sparkles.burst(f, t, tb, bx, by, n=46, seed=int(tb))
        for ts in edl.SWEEPS:
            fx.sweep_sparkles(f, t, ts, dur=0.9, sparkles=self.sparkles, seed=int(ts * 10))
        self.texts.draw(f, t, self.sparkles)
        f = fx.vignette(f, 0.30)
        # final fade to black
        if t > edl.DURATION - 1.2:
            f *= fx.clamp01((edl.DURATION - t) / 1.2)
        return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ outputs
def stills(times, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    precompute_medians()
    comp = Compositor()
    paths = []
    for t in sorted(times):
        img = comp.frame(t)
        p = os.path.join(out_dir, f'still_{t:07.2f}.jpg')
        Image.fromarray(img).save(p, quality=90)
        paths.append(p)
        print(p)
    return paths


def encode_cmd(out_path):
    return ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
            '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=bicubic,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-level', '4.2',
            '-x264-params', 'keyint=60:min-keyint=30:threads=2', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-colorspace', 'bt709', '-color_range', 'tv', out_path]


def render_range(f0, f1, out_path, log_every=60):
    comp = Compositor()
    enc = subprocess.Popen(encode_cmd(out_path), stdin=subprocess.PIPE)
    t_start = time.time()
    for k in range(f0, f1):
        t = k / FPS
        img = comp.frame(t)
        enc.stdin.write(img.tobytes())
        if (k - f0) % log_every == 0:
            el = time.time() - t_start
            print(f'[{os.getpid()}] frame {k}/{f1} t={t:6.2f}s  {(k - f0 + 1) / max(el, 1e-6):.1f} fps', flush=True)
    enc.stdin.close()
    enc.wait()
    for r in comp.sr.readers.values():
        r.close()


def render_video(out_path, workers=4):
    precompute_medians()
    nframes = int(round(edl.DURATION * FPS))
    seg_dir = os.path.join(SCRATCH, 'segments')
    os.makedirs(seg_dir, exist_ok=True)
    bounds = [round(nframes * i / workers) for i in range(workers + 1)]
    procs, segs = [], []
    for i in range(workers):
        seg = os.path.join(seg_dir, f'seg_{i:02d}.mp4')
        segs.append(seg)
        p = Process(target=render_range, args=(bounds[i], bounds[i + 1], seg))
        p.start()
        procs.append(p)
    for p in procs:
        p.join()
        if p.exitcode != 0:
            raise SystemExit(f'worker failed: {p.exitcode}')
    lst = os.path.join(seg_dir, 'list.txt')
    with open(lst, 'w') as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out_path], check=True)
    return out_path


# ------------------------------------------------------------------ audio
def read_wav(path):
    with wave.open(path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, w.getnchannels())
    x = x.astype(np.float32) / 32768.0
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    return sr, x


def extract_audio(src, t0, t1, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', SRC[src],
                    '-vn', '-ac', '2', '-ar', '48000', '-af', 'highpass=f=90,lowpass=f=12000',
                    '-c:a', 'pcm_s16le', out], check=True)


def build_audio(music_wav, out_wav):
    sr, music = read_wav(music_wav)
    n = int(edl.DURATION * sr) + sr
    mix = np.zeros((n, 2), np.float32)
    m = min(n, len(music))
    gain = np.ones(n, np.float32)
    tt = np.arange(n) / sr
    for (t0, t1, depth) in edl.DUCK:
        g = 10 ** (depth / 20)
        ramp = 0.18
        env = np.clip(np.minimum((tt - (t0 - ramp)) / ramp, ((t1 + ramp) - tt) / ramp), 0, 1)
        gain *= 1 - (1 - g) * env
    mix[:m] += music[:m] * gain[:m, None]
    tmp = os.path.join(SCRATCH, 'nat')
    os.makedirs(tmp, exist_ok=True)
    nat = np.zeros((n, 2), np.float32)          # location sound bus
    for i, (src, a, b, out_t, gdb) in enumerate(edl.NAT):
        p = os.path.join(tmp, f'nat_{i}.wav')
        extract_audio(src, a, b, p)
        _, x = read_wav(p)
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x = x * (10 ** (-20 / 20) / rms) * (10 ** (gdb / 20))   # speech at about -20 dBFS RMS
        fade = int(0.06 * sr)
        x[:fade] *= np.linspace(0, 1, fade)[:, None]
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        s0 = int(out_t * sr)
        e = min(n, s0 + len(x))
        nat[s0:e] += x[:e - s0]
    mute_from = getattr(edl, 'NAT_MUTE_FROM', None)
    if mute_from is not None:                   # hard mute of all location sound from this time on
        cut = int(mute_from * sr)
        fade = int(0.05 * sr)
        nat[cut - fade:cut] *= np.linspace(1, 0, fade)[:, None]
        nat[cut:] = 0
    mix += nat
    # end fade
    fade = int(1.4 * sr)
    end = int(edl.DURATION * sr)
    mix[end - fade:end] *= np.linspace(1, 0, fade)[:, None]
    mix[end:] = 0
    mix = mix[:end]
    peak = float(np.max(np.abs(mix)) + 1e-9)
    if peak > 0.98:
        mix *= 0.98 / peak
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out_wav


def master_and_mux(video_path, audio_wav, out_path):
    """Peak-limit, then two-pass linear loudness normalisation to -14 LUFS / -1.5 dBTP
    (the Facebook / Instagram Reels target), AAC encode and mux with the video."""
    limited = os.path.splitext(audio_wav)[0] + '_lim.wav'
    # a light limiter (-4 dBFS ceiling) leaves enough headroom for loudnorm to stay linear
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', audio_wav, '-af',
                    'alimiter=limit=0.63:attack=5:release=80:level=disabled', '-c:a', 'pcm_s24le', limited], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', limited, '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1]
    j = json.loads(txt)
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:"
          f"linear=true:print_format=summary,aresample=48000")
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', video_path, '-i', limited, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-movflags', '+faststart', '-metadata', 'title=Sambutan Krismas - Universal Christmas Bazaar 2026',
                        '-shortest', out_path], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit('mux failed')
    norm = [l.strip() for l in r.stderr.splitlines() if 'Normalization Type' in l or 'Output Integrated' in l
            or 'Output True Peak' in l]
    print('loudnorm:', '; '.join(norm))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == 'stills':
        times = [float(x) for x in sys.argv[2:]]
        stills(times, os.path.join(SCRATCH, 'stills'))
    elif cmd == 'video':
        out = sys.argv[2]
        workers = 4
        music = os.path.join(SCRATCH, 'music', 'medley_mix.wav')
        args = sys.argv[3:]
        if '--workers' in args:
            workers = int(args[args.index('--workers') + 1])
        if '--music' in args:
            music = args[args.index('--music') + 1]
        t0 = time.time()
        silent = os.path.join(SCRATCH, 'video_silent.mp4')
        render_video(silent, workers)
        print(f'video rendered in {time.time() - t0:.0f}s')
        aud = build_audio(music, os.path.join(SCRATCH, 'final_mix.wav'))
        master_and_mux(silent, aud, out)
        print('done:', out)
    elif cmd == 'audio':
        music = os.path.join(SCRATCH, 'music', 'medley_mix.wav')
        print(build_audio(music, os.path.join(SCRATCH, 'final_mix.wav')))
    elif cmd == 'mux':                      # re-master audio onto an already rendered silent video
        out = sys.argv[2]
        music = os.path.join(SCRATCH, 'music', 'medley_mix.wav')
        aud = build_audio(music, os.path.join(SCRATCH, 'final_mix_remux.wav'))
        master_and_mux(os.path.join(SCRATCH, 'video_silent.mp4'), aud, out)
        print('done:', out)


if __name__ == '__main__':
    main()
