"""Motion-graphics engine for photo/clip highlight videos.

Every frame is a pure function of time t, rendered with NumPy + OpenCV (float32 RGB in [0,1])
and piped to FFmpeg.  Pieces:
  * photo grading + Ken Burns panels with sub-pixel motion (warpAffine, pre-scaled sources)
  * Layer: premultiplied RGBA sprites (text, cards, ornaments) drawn with sub-pixel position/scale/blur
  * scenes: full photo, split panels (2/3 portraits side by side), portrait card + text,
    clip panel over blurred copy, typographic cards with particles/bokeh
  * transitions: dissolve, light-leak dissolve, flash, push, zoom-through, panel reveal, cut
  * finishing: bloom, vignette, film grain, dithered 8-bit output
"""
import functools
import math
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

cv2.setNumThreads(2)
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


def ease_io(x):
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, f):
    return a + (b - a) * f


def hex_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


GOLD_STOPS = [(0.00, '#fff4cf'), (0.30, '#f1d58a'), (0.52, '#c99a42'), (0.70, '#a8792c'), (0.86, '#e6c36f'), (1.00, '#fff0be')]
CREAM = hex_rgb('#f5ecd9')
GOLD = hex_rgb('#d9b45f')
DEEP = hex_rgb('#120407')
CRIMSON = hex_rgb('#3d0b14')


def gold_gradient(h):
    ys = np.linspace(0, 1, h, dtype=np.float32)
    pos = [p for p, _ in GOLD_STOPS]
    cols = np.stack([hex_rgb(c) for _, c in GOLD_STOPS])
    out = np.stack([np.interp(ys, pos, cols[:, k]) for k in range(3)], -1)
    return out[:, None, :].astype(np.float32)


# ---------------------------------------------------------------- photos
def grade(a):
    """Consistent 'gala' look applied once per source: exposure normalisation, local contrast,
    gentle S-curve, warm shadows, slightly lifted blacks."""
    small = cv2.resize(a, (max(16, a.shape[1] // 8), max(16, a.shape[0] // 8)), interpolation=cv2.INTER_AREA)
    lum = small @ LUMA
    p1, p50, p995 = np.percentile(lum, [1, 50, 99.5])
    lo = min(p1, 0.05) * 0.7
    hi = max(p995, 0.80)
    a = np.clip((a - lo) / (hi - lo), 0, 1)
    m = clamp((p50 - lo) / (hi - lo), 0.02, 0.98)
    g = clamp(math.log(0.38) / math.log(m), 0.80, 1.22)
    if abs(g - 1) > 0.02:
        a = np.power(a, g, dtype=np.float32)
    blur = cv2.GaussianBlur(a, (0, 0), sigmaX=max(a.shape[:2]) / 90)
    a = a + 0.16 * (a - blur)
    a = a + 0.30 * a * (1 - a) * (2 * a - 1)            # S-curve
    l = (a @ LUMA)[..., None]
    a = l + 1.07 * (a - l)                               # saturation
    a = a + np.array([0.012, 0.004, -0.004], np.float32) * (1 - np.clip(l, 0, 1)) ** 3
    a = 0.018 + 0.982 * a
    return np.clip(a, 0, 1).astype(np.float32)


def unsharp(a, sigma, amount):
    if amount <= 0:
        return a
    b = cv2.GaussianBlur(a, (0, 0), sigma)
    return np.clip(cv2.addWeighted(a, 1 + amount, b, -amount, 0), 0, 1)


class Assets:
    def __init__(self, photo_path_fn):
        self.path = photo_path_fn

    @functools.lru_cache(maxsize=2)
    def photo(self, key):
        im = ImageOps.exif_transpose(Image.open(self.path(key))).convert('RGB')
        return grade(np.asarray(im).astype(np.float32) / 255.0)

    @functools.lru_cache(maxsize=None)
    def size(self, key):
        im = Image.open(self.path(key))
        w, h = im.size
        if im.getexif().get(274, 1) in (5, 6, 7, 8):
            w, h = h, w
        return w, h

    @functools.lru_cache(maxsize=12)
    def panel_src(self, key, pw, ph, zmax):
        """Source rescaled so that zoom==zmax maps 1:1 onto a pw x ph panel."""
        img = self.photo(key)
        ih, iw = img.shape[:2]
        s = max(pw / iw, ph / ih) * zmax
        size = (max(2, round(iw * s)), max(2, round(ih * s)))
        if s < 1:
            return cv2.resize(img, size, interpolation=cv2.INTER_AREA)
        out = cv2.resize(img, size, interpolation=cv2.INTER_LANCZOS4)
        return unsharp(out, 1.2, min(0.6, (s - 1) * 0.8))

    @functools.lru_cache(maxsize=4)
    def blurred_cover(self, key, W, H, sigma=28, dark=0.38, desat=0.25, tint=(1.0, 0.84, 0.70), haze=0.32):
        img = self.photo(key)
        ih, iw = img.shape[:2]
        s = max(W / iw, H / ih) / 4
        small = cv2.resize(img, (max(2, round(iw * s)), max(2, round(ih * s))), interpolation=cv2.INTER_AREA)
        sh, sw = small.shape[:2]
        x0, y0 = (sw - W // 4) // 2, (sh - H // 4) // 2
        small = small[y0:y0 + H // 4, x0:x0 + W // 4]
        small = cv2.GaussianBlur(small, (0, 0), sigma / 4)
        l = (small @ LUMA)[..., None]
        small = l + (1 - desat) * (small - l)
        big = cv2.resize(small, (W * 5 // 4, H * 5 // 4), interpolation=cv2.INTER_CUBIC)
        big = big * dark * np.array(tint, np.float32) + CRIMSON * haze
        return np.clip(big, 0, 1).astype(np.float32)


class KB:
    """Ken Burns move: focus (fx,fy) in source fractions, zoom z0->z1, pan (dx,dy) in source fractions."""

    def __init__(self, fx=0.5, fy=0.5, z0=1.0, z1=1.10, dx=0.0, dy=0.0):
        self.fx, self.fy, self.z0, self.z1, self.dx, self.dy = fx, fy, z0, z1, dx, dy

    @property
    def zmax(self):
        return max(self.z0, self.z1, 1.0)

    def at(self, u):
        e = 0.6 * u + 0.4 * ease_io(u)
        return lerp(self.z0, self.z1, e), self.fx + self.dx * (e - 0.5), self.fy + self.dy * (e - 0.5)


def kb_render(src, pw, ph, zmax, zoom, fx, fy, interp=cv2.INTER_CUBIC):
    sh, sw = src.shape[:2]
    s = zoom / zmax
    hw, hh = pw / (2 * s), ph / (2 * s)
    cx = fx * sw if sw <= 2 * hw else clamp(fx * sw, hw, sw - hw)
    cy = fy * sh if sh <= 2 * hh else clamp(fy * sh, hh, sh - hh)
    if sw <= 2 * hw:
        cx = sw / 2
    if sh <= 2 * hh:
        cy = sh / 2
    M = np.float32([[1 / s, 0, cx - hw - 0.5 + 0.5 / s], [0, 1 / s, cy - hh - 0.5 + 0.5 / s]])
    return cv2.warpAffine(src, M, (pw, ph), flags=interp | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT101)


# ---------------------------------------------------------------- layers (text, cards, ornaments)
FONT_CACHE = {}


def font(path, size, wght=None, index=0):
    key = (path, size, wght, index)
    if key not in FONT_CACHE:
        f = ImageFont.truetype(path, size, index=index)
        if wght is not None:
            f.set_variation_by_axes([wght])
        FONT_CACHE[key] = f
    return FONT_CACHE[key]


class Layer:
    """Premultiplied RGBA sprite.  draw() supports sub-pixel position, scale, blur, opacity."""

    def __init__(self, rgb, a):
        self.rgb = np.ascontiguousarray(rgb, np.float32)
        self.a = np.ascontiguousarray(a, np.float32)
        self.h, self.w = self.a.shape[:2]
        self._blur = {}

    @staticmethod
    def from_image(img, alpha=None):
        a = np.ones(img.shape[:2] + (1,), np.float32) if alpha is None else alpha
        return Layer(img * a, a)

    def blurred(self, sigma):
        k = round(sigma * 2) / 2
        if k <= 0:
            return self
        if k not in self._blur:
            pad = int(k * 3) + 2
            rgb = cv2.copyMakeBorder(self.rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            a = cv2.copyMakeBorder(self.a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            rgb = cv2.GaussianBlur(rgb, (0, 0), k)
            a = cv2.GaussianBlur(a, (0, 0), k)[..., None]
            L = Layer(rgb, a)
            L.pad = pad
            self._blur[k] = L
        return self._blur[k]

    def draw(self, frame, cx, cy, opacity=1.0, scale=1.0, blur=0.0, sweep=None, tint=None):
        """Draw centred at (cx, cy)."""
        if opacity <= 0.003:
            return
        L = self.blurred(blur) if blur > 0.25 else self
        rgb, a = L.rgb, L.a
        if sweep is not None:                       # moving diagonal highlight across the glyphs
            yy, xx = np.mgrid[0:L.h, 0:L.w].astype(np.float32)
            pos = (xx + 0.45 * yy) / (L.w + 0.45 * L.h)
            band = np.exp(-((pos - sweep) / 0.06) ** 2)[..., None]
            rgb = rgb + band * a * 0.85 * np.array([1.0, 0.97, 0.88], np.float32)
        H, W = frame.shape[:2]
        h, w = a.shape[:2]
        sw, sh = w * scale, h * scale
        x0f, y0f = cx - sw / 2, cy - sh / 2
        ix, iy = math.floor(x0f) - 1, math.floor(y0f) - 1
        bw, bh = int(math.ceil(sw)) + 3, int(math.ceil(sh)) + 3
        fx, fy = x0f - ix, y0f - iy
        if abs(scale - 1) > 1e-4 or abs(fx - round(fx)) > 0.02 or abs(fy - round(fy)) > 0.02:
            M = np.float32([[scale, 0, fx], [0, scale, fy]])
            rgb = cv2.warpAffine(rgb, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            a = cv2.warpAffine(a, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            if a.ndim == 2:
                a = a[..., None]
            if rgb.ndim == 2:
                rgb = rgb[..., None]
        else:
            ix, iy = int(round(x0f)), int(round(y0f))
        hh, ww = a.shape[:2]
        x0, y0, x1, y1 = max(0, ix), max(0, iy), min(W, ix + ww), min(H, iy + hh)
        if x1 <= x0 or y1 <= y0:
            return
        sa = a[y0 - iy:y1 - iy, x0 - ix:x1 - ix] * opacity
        src = rgb[y0 - iy:y1 - iy, x0 - ix:x1 - ix] * opacity
        if tint is not None:
            src = src * tint
        reg = frame[y0:y1, x0:x1]
        reg *= (1 - sa)
        reg += src


def _mask_text(text, f, tracking, pad):
    asc, desc = f.getmetrics()
    if tracking:
        widths = [f.getlength(c) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
    else:
        total = f.getlength(text)
    W, H = int(math.ceil(total)) + 2 * pad, asc + desc + 2 * pad
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    if tracking:
        x = pad
        for c, wd in zip(text, widths):
            d.text((x, pad), c, font=f, fill=255)
            x += wd + tracking
    else:
        d.text((pad, pad), text, font=f, fill=255)
    m = np.asarray(img).astype(np.float32) / 255.0
    ys = np.where(m.max(1) > 0)[0]
    return m, (ys.min() if len(ys) else 0, ys.max() if len(ys) else H - 1)


def text_layer(text, fontpath, size, wght=None, index=0, tracking=0, fill='gold', shadow=0.55, glow=0.0,
               shadow_dy=None, gradient_box=None):
    f = font(fontpath, size, wght, index)
    pad = int(size * 0.6) + 8
    m, (gy0, gy1) = _mask_text(text, f, tracking, pad)
    h, w = m.shape
    a = m[..., None]
    if fill == 'gold':
        g0, g1 = gradient_box if gradient_box else (gy0, gy1)
        grad = gold_gradient(max(2, g1 - g0 + 1))
        col = np.empty((h, 1, 3), np.float32)
        col[:g0] = grad[0]
        col[g0:g1 + 1] = grad[:g1 - g0 + 1]
        col[g1 + 1:] = grad[-1]
        rgb = a * col
    else:
        rgb = a * (hex_rgb(fill) if isinstance(fill, str) else np.asarray(fill, np.float32))
    out_rgb = np.zeros((h, w, 3), np.float32)
    out_a = np.zeros((h, w, 1), np.float32)
    if shadow:
        dy = int(round(shadow_dy if shadow_dy is not None else size * 0.05))
        sh = cv2.GaussianBlur(m, (0, 0), max(1.0, size * 0.07))
        sh = np.roll(sh, dy, axis=0)[..., None] * shadow
        out_a = sh
    if glow:
        gl = cv2.GaussianBlur(m, (0, 0), max(2.0, size * 0.28))[..., None] * glow
        out_rgb = out_rgb + gl * GOLD * 0.9
        out_a = out_a + gl * 0.35 * (1 - out_a)
    out_rgb = rgb + out_rgb * (1 - a)
    out_a = a + out_a * (1 - a)
    L = Layer(out_rgb, out_a)
    L.ink = (gy0, gy1)
    L.padx = pad
    return L


def ornament(width, color=GOLD, thick=2.0, diamond=9):
    """Thin gold rule fading at both ends with a small diamond in the centre."""
    h = diamond * 2 + 8
    W = width + 8
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)
    cx, cy = W / 2, h / 2
    line = np.clip(thick / 2 + 0.5 - np.abs(yy - cy), 0, 1)
    fade = np.clip(1 - np.abs(xx - cx) / (width / 2), 0, 1) ** 0.6
    a = line * fade
    d = np.clip(diamond + 0.5 - (np.abs(xx - cx) + np.abs(yy - cy)), 0, 1)
    d_in = np.clip(diamond - 3.5 - (np.abs(xx - cx) + np.abs(yy - cy)), 0, 1)
    a = np.maximum(a, d - d_in * 0.75)
    a = a[..., None]
    L = Layer(a * color, a)
    return L


def card_layer(img, border=2, border_col=GOLD, shadow=0.65, shadow_r=26, shadow_dy=14):
    """Photo/poster card with gold hairline frame and soft drop shadow."""
    h, w = img.shape[:2]
    pad = shadow_r * 2 + shadow_dy + 4
    H, W = h + 2 * pad, w + 2 * pad
    a = np.zeros((H, W), np.float32)
    a[pad:pad + h, pad:pad + w] = 1
    sh = cv2.GaussianBlur(a, (0, 0), shadow_r)
    sh = np.roll(sh, shadow_dy, axis=0) * shadow
    rgb = np.zeros((H, W, 3), np.float32)
    rgb[pad:pad + h, pad:pad + w] = img
    if border:
        b = border
        rgb[pad - b:pad, pad - b:pad + w + b] = border_col
        rgb[pad + h:pad + h + b, pad - b:pad + w + b] = border_col
        rgb[pad - b:pad + h + b, pad - b:pad] = border_col
        rgb[pad - b:pad + h + b, pad + w:pad + w + b] = border_col
        a[pad - b:pad + h + b, pad - b:pad + w + b] = 1
    A = np.maximum(a, sh)[..., None]
    rgb = rgb * a[..., None]                                   # premultiplied (shadow is black)
    return Layer(rgb, A)


# ---------------------------------------------------------------- particles / bokeh / light
@functools.lru_cache(maxsize=None)
def blob(r):
    R = int(math.ceil(r * 2.2)) + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    d2 = (xx * xx + yy * yy) / (r * r)
    return np.exp(-2.2 * d2)[..., None].astype(np.float32)


@functools.lru_cache(maxsize=None)
def bokeh_disc(r):
    R = int(math.ceil(r * 1.15)) + 2
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    d = np.sqrt(xx * xx + yy * yy)
    disc = np.clip((r - d) / (r * 0.12), 0, 1)
    rim = np.exp(-((d - r * 0.9) / (r * 0.08)) ** 2) * 0.35
    return ((disc * 0.75 + rim) * (d < r * 1.05))[..., None].astype(np.float32)


def add_sprite(frame, spr, cx, cy, col):
    H, W = frame.shape[:2]
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx)) - w // 2, int(round(cy)) - h // 2
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    frame[ya:yb, xa:xb] += spr[ya - y0:yb - y0, xa - x0:xb - x0] * col


class Particles:
    """Drifting gold dust with twinkle; optional burst from a point."""

    def __init__(self, W, H, n=110, seed=1, rmin=1.2, rmax=4.5, speed=22, bright=0.55):
        rng = np.random.default_rng(seed)
        self.W, self.H = W, H
        self.x0 = rng.uniform(0, W, n)
        self.y0 = rng.uniform(0, H, n)
        self.vx = rng.normal(0, speed * 0.35, n)
        self.vy = -rng.uniform(0.35, 1.0, n) * speed
        self.r = rng.uniform(0, 1, n) ** 2.2 * (rmax - rmin) + rmin
        self.f = rng.uniform(0.4, 1.6, n)
        self.ph = rng.uniform(0, 2 * math.pi, n)
        self.b = rng.uniform(0.35, 1.0, n) * bright
        warm = np.stack([hex_rgb('#ffe2a0'), hex_rgb('#ffd27a'), hex_rgb('#fff3d6'), hex_rgb('#f7b860')])
        self.col = warm[rng.integers(0, len(warm), n)]

    def draw(self, frame, t, intensity=1.0):
        if intensity <= 0.01:
            return
        W, H = self.W, self.H
        xs = (self.x0 + self.vx * t) % (W + 40) - 20
        ys = (self.y0 + self.vy * t) % (H + 40) - 20
        tw = 0.55 + 0.45 * np.sin(2 * math.pi * self.f * t + self.ph)
        for x, y, r, b, c, k in zip(xs, ys, self.r, self.b, self.col, tw):
            add_sprite(frame, blob(round(r * 2) / 2), x, y, c * (b * k * intensity))


class Bokeh:
    def __init__(self, W, H, n=16, seed=3, rmin=40, rmax=140, alpha=0.10):
        rng = np.random.default_rng(seed)
        self.W, self.H = W, H
        self.x0 = rng.uniform(0, W, n)
        self.y0 = rng.uniform(0, H, n)
        self.vx = rng.normal(0, 6, n)
        self.vy = rng.normal(-4, 4, n)
        self.r = rng.uniform(rmin, rmax, n)
        self.a = rng.uniform(0.4, 1.0, n) * alpha
        pal = np.stack([hex_rgb('#ffb347'), hex_rgb('#ffd98a'), hex_rgb('#ff6b5a'), hex_rgb('#f7c873')])
        self.col = pal[rng.integers(0, len(pal), n)]
        self.ph = rng.uniform(0, 6.28, n)

    def draw(self, frame, t, intensity=1.0):
        for x, y, vx, vy, r, a, c, ph in zip(self.x0, self.y0, self.vx, self.vy, self.r, self.a, self.col, self.ph):
            xx = (x + vx * t) % (self.W + 2 * r) - r
            yy = (y + vy * t) % (self.H + 2 * r) - r
            k = 0.7 + 0.3 * math.sin(0.5 * t + ph)
            add_sprite(frame, bokeh_disc(int(r)), xx, yy, c * (a * k * intensity))


def light_leak(W, H, t, seed=0, strength=1.0):
    """Warm moving light-leak (screen-blended later)."""
    w, h = W // 10, H // 10
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros((h, w, 3), np.float32)
    cols = [hex_rgb('#ff9a3c'), hex_rgb('#ffcf7a'), hex_rgb('#ff4d5e')]
    for k in range(3):
        sx, sy = rng.uniform(-0.3, 1.3), rng.uniform(0, 1)
        vx, vy = rng.uniform(0.35, 0.8) * (1 if k % 2 == 0 else -1), rng.uniform(-0.2, 0.2)
        cx, cy = (sx + vx * t) * w, (sy + vy * t) * h
        r = rng.uniform(0.35, 0.6) * w
        out += np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))[..., None] * cols[k] * rng.uniform(0.5, 0.9)
    out = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(out * strength, 0, 1)


def screen(frame, layer):
    return frame + layer - frame * layer


# ---------------------------------------------------------------- finishing
class Finisher:
    def __init__(self, W, H, vignette=0.32, grain=0.016, bloom=0.22, seed=11):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        r = np.sqrt(nx * nx * (W / max(W, H)) ** 2 * 1.6 + ny * ny * (H / max(W, H)) ** 2 * 1.6)
        self.vig = (1 - vignette * np.clip((r - 0.45) / 0.9, 0, 1) ** 1.6)[..., None].astype(np.float32)
        rng = np.random.default_rng(seed)
        self.grain = [(rng.standard_normal((H, W, 1)) * grain).astype(np.float32) for _ in range(6)]
        self.bloom = bloom
        self.W, self.H = W, H

    def __call__(self, frame, idx):
        if self.bloom:
            sm = cv2.resize(frame, (self.W // 6, self.H // 6), interpolation=cv2.INTER_AREA)
            hl = np.clip(sm - 0.72, 0, None) * 2.2
            hl = cv2.GaussianBlur(hl, (0, 0), 7)
            frame = frame + cv2.resize(hl, (self.W, self.H), interpolation=cv2.INTER_LINEAR) * self.bloom
        frame = frame * self.vig
        frame = frame + self.grain[idx % len(self.grain)]
        return frame


def to_u8(frame, rng):
    f = frame * 255.0 + rng.uniform(-0.5, 0.5, frame.shape[:2] + (1,)).astype(np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- clip decoding
def decode_clip(path, start, dur, w, h, fps=30, vf_extra=''):
    vf = f"fps={fps},scale={w}:{h}:flags=lanczos,format=rgb24"
    if vf_extra:
        vf = vf_extra + ',' + vf
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{dur + 0.2:.3f}', '-i', path,
                          '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3)


# ---------------------------------------------------------------- paragraphs (speech cards)
def _para_tokens(text):
    """'*...*' marks highlighted (gold) words; '\\n' forces a line break.  Returns paragraphs of (word, hl)."""
    paras = []
    for para in text.split('\n'):
        toks, hl = [], False
        for raw in para.split(' '):
            if not raw:
                continue
            w = raw
            if w.startswith('*'):
                hl, w = True, w[1:]
            end = w.endswith('*')
            if end:
                w = w[:-1]
            toks.append((w, hl))
            if end:
                hl = False
        paras.append(toks)
    return paras


def _balanced_breaks(widths, space, max_w):
    """Minimum-raggedness line breaking (all lines count, single-word last line discouraged)."""
    n = len(widths)
    best = [0.0] * (n + 1)
    nxt = [n] * (n + 1)
    for i in range(n - 1, -1, -1):
        best[i] = float('inf')
        w = 0.0
        for j in range(i, n):
            w += widths[j] + (space if j > i else 0)
            if w > max_w and j > i:
                break
            cost = (max_w - w) ** 2
            if j == n - 1 and j == i and n > 1:
                cost += max_w ** 2
            c = cost + best[j + 1]
            if c < best[i]:
                best[i], nxt[i] = c, j + 1
    out, i = [], 0
    while i < n:
        out.append((i, nxt[i]))
        i = nxt[i]
    return out


def paragraph_layers(text, fontpath, size, max_w, wght=None, index=0, fill='#f5ecd9', shadow=0.6):
    """Centre-aligned paragraph as one Layer per line; highlighted words get the gold gradient."""
    f = font(fontpath, size, wght, index)
    pad = int(size * 0.6) + 8
    asc, desc = f.getmetrics()
    space = f.getlength(' ')
    hb = f.getbbox('Hg')
    g0, g1 = pad + hb[1], pad + hb[3]
    lines = []
    for toks in _para_tokens(text):
        widths = [f.getlength(w) for w, _ in toks]
        for i, j in _balanced_breaks(widths, space, max_w):
            lines.append(toks[i:j])
    base = hex_rgb(fill)
    grad = gold_gradient(max(2, g1 - g0 + 1))
    out = []
    for toks in lines:
        words = [w for w, _ in toks]
        total = f.getlength(' '.join(words))
        W, H = int(math.ceil(total)) + 2 * pad, asc + desc + 2 * pad
        mn, mh = Image.new('L', (W, H), 0), Image.new('L', (W, H), 0)
        dn, dh = ImageDraw.Draw(mn), ImageDraw.Draw(mh)
        for k, (w, hl) in enumerate(toks):
            x = f.getlength(' '.join(words[:k]) + (' ' if k else ''))
            (dh if hl else dn).text((pad + round(x), pad), w, font=f, fill=255)
        an = np.asarray(mn, np.float32)[..., None] / 255.0
        ah = np.asarray(mh, np.float32)[..., None] / 255.0
        col = np.empty((H, 1, 3), np.float32)
        col[:g0] = grad[0]
        col[g0:g1 + 1] = grad[:g1 - g0 + 1]
        col[g1 + 1:] = grad[-1]
        a = np.clip(an + ah, 0, 1)
        rgb = an * base + ah * col
        if shadow:
            m = a[..., 0]
            sh = cv2.GaussianBlur(m, (0, 0), max(1.0, size * 0.08))
            sh = np.roll(sh, int(round(size * 0.05)), axis=0)[..., None] * shadow
            out_a = a + sh * (1 - a)
        else:
            out_a = a
        L = Layer(rgb, out_a)
        L.padx = pad
        out.append(L)
    return out
