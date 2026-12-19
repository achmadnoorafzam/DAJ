"""Visual effects for the Christmas reel: grading, bloom, snow, bokeh, sparkles,
light leaks, vignette and gold text layers. Pure numpy / OpenCV / Pillow."""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
WORK_DIR = os.environ.get('XMAS_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work'))
FONT_DIR = os.environ.get('XMAS_FONT_DIR', os.path.join(WORK_DIR, 'fonts'))

FONTS = {
    'script': os.path.join(FONT_DIR, 'GreatVibes-Regular.ttf'),
    'cinzel': os.path.join(FONT_DIR, 'Cinzel-SemiBold.ttf'),
    'cinzel_bold': os.path.join(FONT_DIR, 'Cinzel-Bold.ttf'),
    'cinzel_black': os.path.join(FONT_DIR, 'Cinzel-Black.ttf'),
    'serif_italic': os.path.join(FONT_DIR, 'Cormorant-Italic.ttf'),
    'serif': os.path.join(FONT_DIR, 'Cormorant-SemiBold.ttf'),
    'sans': '/usr/share/fonts/truetype/montserrat/Montserrat-Medium.ttf',
    'sans_semibold': '/usr/share/fonts/truetype/montserrat/Montserrat-SemiBold.ttf',
    'sans_light': '/usr/share/fonts/truetype/montserrat/Montserrat-Light.ttf',
}


def _font_path(key):
    p = FONTS[key]
    if not os.path.exists(p):
        alt = p.replace('/truetype/montserrat/', '/opentype/montserrat/').replace('.ttf', '.otf')
        if os.path.exists(alt):
            return alt
    return p


# ------------------------------------------------------------------ easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def smoothstep(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_in_out(x):
    x = clamp01(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ grading
def make_lut(contrast=1.0, gamma=1.0, lift=0.0, gain=1.0, warmth=0.0):
    """Per-channel uint8 LUTs (R, G, B). contrast is an S-curve strength around 0.5."""
    x = np.arange(256, dtype=np.float32) / 255.0
    y = np.clip(x * gain + lift * (1 - x), 0, 1)
    y = np.power(y, 1.0 / gamma)
    if contrast != 1.0:
        k = contrast
        s = 1 / (1 + np.exp(-k * 4.0 * (y - 0.5)))
        s0 = 1 / (1 + np.exp(k * 2.0))
        s1 = 1 / (1 + np.exp(-k * 2.0))
        s = (s - s0) / (s1 - s0)
        y = 0.55 * y + 0.45 * s if k > 1 else y
    r = np.clip(y + warmth * 0.06 * np.sin(np.pi * y), 0, 1)
    g = np.clip(y + warmth * 0.015 * np.sin(np.pi * y), 0, 1)
    b = np.clip(y - warmth * 0.05 * np.sin(np.pi * y), 0, 1)
    return [(c * 255 + 0.5).astype(np.uint8) for c in (r, g, b)]


def apply_lut(img, luts):
    lut = np.stack([luts[0], luts[1], luts[2]], axis=1).reshape(256, 1, 3)
    return cv2.LUT(img, lut)


def saturate(f, amount):
    """f float32 RGB 0..1; amount 1.0 = unchanged."""
    if abs(amount - 1.0) < 1e-3:
        return f
    luma = (0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2])[..., None]
    return luma + (f - luma) * amount


def bloom(f, strength=0.35, threshold=0.62, radius=18):
    small = cv2.resize(f, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
    bright = np.clip(small - threshold, 0, None) / (1 - threshold)
    k = int(radius) | 1
    bright = cv2.GaussianBlur(bright, (k, k), 0)
    big = cv2.resize(bright, (W, H), interpolation=cv2.INTER_LINEAR)
    return f + big * strength


_VIG = None


def vignette(f, amount=0.28):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2) / (W / 2)
        ny = (yy - H / 2) / (H / 2)
        r = np.sqrt(nx ** 2 * 0.9 + ny ** 2 * 0.55)
        _VIG = np.clip(1 - np.clip(r - 0.45, 0, None) ** 1.6, 0, 1).astype(np.float32)[..., None]
    v = 1 - amount * (1 - _VIG)
    return f * v


# ------------------------------------------------------------------ sprites
def _disc_sprite(r, softness=0.5):
    s = int(math.ceil(r * 2 + 4))
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    c = (s - 1) / 2
    d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / max(r, 0.5)
    a = np.clip(1 - d, 0, 1)
    a = a ** (1 + 3 * softness)
    return a.astype(np.float32)


def _bokeh_sprite(r):
    s = int(math.ceil(r * 2 + 6))
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    c = (s - 1) / 2
    d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / r
    body = np.clip((1.0 - d) * 8, 0, 1) * 0.55
    rim = np.exp(-((d - 0.92) / 0.07) ** 2) * 0.45
    a = np.clip(body + rim, 0, 1) * (d < 1.05)
    a = cv2.GaussianBlur(a, (0, 0), max(0.8, r * 0.04))
    return a.astype(np.float32)


def _star_sprite(r):
    s = int(r * 2 + 3) | 1
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    c = (s - 1) / 2
    dx = np.abs(xx - c) / r
    dy = np.abs(yy - c) / r
    ray = np.exp(-(dy / 0.045) ** 2) * np.clip(1 - dx, 0, 1) ** 2 + np.exp(-(dx / 0.045) ** 2) * np.clip(1 - dy, 0, 1) ** 2
    diag = (np.exp(-((dx - dy) / 0.05) ** 2) + np.exp(-((dx + dy - 0) / 0.05) ** 2) * 0) * np.clip(1 - np.sqrt(dx ** 2 + dy ** 2) * 1.6, 0, 1) ** 2 * 0.35
    core = np.exp(-(dx ** 2 + dy ** 2) / 0.01)
    glow = np.exp(-(dx ** 2 + dy ** 2) / 0.06) * 0.35
    a = np.clip(ray + core + glow + diag, 0, 1)
    return a.astype(np.float32)


def _add_sprite(f, spr, cx, cy, color, alpha, mode='screen'):
    h, w = spr.shape
    x0 = int(round(cx - w / 2))
    y0 = int(round(cy - h / 2))
    x1, y1 = x0 + w, y0 + h
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or alpha <= 0.003:
        return
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = w - max(0, x1 - W), h - max(0, y1 - H)
    a = spr[sy0:sy1, sx0:sx1, None] * alpha
    reg = f[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]
    col = np.asarray(color, dtype=np.float32)
    if mode == 'screen':
        reg += a * (col - reg * col)
    else:
        reg += a * col


# ------------------------------------------------------------------ snow
class Snow:
    def __init__(self, seed=3, n=(90, 55, 18)):
        rng = np.random.default_rng(seed)
        self.flakes = []
        layers = [  # (count, radius range, speed px/s, sway amp, alpha)
            (n[0], (1.2, 2.4), (45, 80), (6, 16), (0.35, 0.6)),
            (n[1], (2.4, 4.0), (85, 140), (10, 26), (0.45, 0.75)),
            (n[2], (4.5, 8.0), (150, 230), (16, 40), (0.30, 0.55)),
        ]
        self.sprites = {}
        for cnt, rr, sp, sw, al in layers:
            for _ in range(cnt):
                r = rng.uniform(*rr)
                key = round(r * 2) / 2
                if key not in self.sprites:
                    self.sprites[key] = _disc_sprite(key, softness=0.35 if key < 4 else 0.8)
                self.flakes.append(dict(
                    key=key, x=rng.uniform(0, W), y=rng.uniform(0, H + 40), v=rng.uniform(*sp),
                    amp=rng.uniform(*sw), w=rng.uniform(0.3, 1.1), ph=rng.uniform(0, 6.28),
                    a=rng.uniform(*al), drift=rng.uniform(-12, 12)))

    def draw(self, f, t, density=1.0, intensity=1.0):
        if density <= 0 or intensity <= 0:
            return
        n_use = int(len(self.flakes) * min(1.0, density))
        for fl in self.flakes[:n_use]:
            y = (fl['y'] + fl['v'] * t) % (H + 40) - 20
            x = (fl['x'] + fl['drift'] * t + fl['amp'] * math.sin(fl['w'] * t + fl['ph'])) % (W + 20) - 10
            _add_sprite(f, self.sprites[fl['key']], x, y, (1.0, 1.0, 1.0), fl['a'] * intensity)


class Bokeh:
    COLORS = [(1.0, 0.80, 0.45), (1.0, 0.65, 0.35), (1.0, 0.90, 0.70), (0.95, 0.45, 0.35), (0.6, 0.9, 0.6)]

    def __init__(self, seed=11, n=26):
        rng = np.random.default_rng(seed)
        self.items = []
        self.sprites = {}
        for _ in range(n):
            r = float(rng.choice([22, 30, 40, 52, 66]))
            if r not in self.sprites:
                self.sprites[r] = _bokeh_sprite(r)
            self.items.append(dict(r=r, x=rng.uniform(0, W), y=rng.uniform(0, H), vx=rng.uniform(-10, 10),
                                   vy=rng.uniform(-28, -8), a=rng.uniform(0.10, 0.28), ph=rng.uniform(0, 6.28),
                                   col=self.COLORS[int(rng.integers(0, len(self.COLORS)))]))

    def draw(self, f, t, intensity=1.0):
        if intensity <= 0:
            return
        for b in self.items:
            x = (b['x'] + b['vx'] * t) % (W + 160) - 80
            y = (b['y'] + b['vy'] * t) % (H + 160) - 80
            a = b['a'] * (0.75 + 0.25 * math.sin(1.3 * t + b['ph'])) * intensity
            _add_sprite(f, self.sprites[b['r']], x, y, b['col'], a, mode='add')


class Sparkles:
    def __init__(self, seed=5):
        self.rng = np.random.default_rng(seed)
        self.sprites = {r: _star_sprite(r) for r in (10, 16, 24, 34, 46)}

    def field(self, f, t, region, n=10, seed=0, intensity=1.0, color=(1.0, 0.92, 0.7)):
        """Twinkling stars inside region (x0, y0, x1, y1); deterministic in t."""
        rng = np.random.default_rng(seed)
        x0, y0, x1, y1 = region
        for i in range(n):
            px = rng.uniform(x0, x1)
            py = rng.uniform(y0, y1)
            r = int(rng.choice([10, 16, 24, 34]))
            period = rng.uniform(1.2, 2.6)
            ph = rng.uniform(0, period)
            u = ((t + ph) % period) / period
            a = math.sin(math.pi * u) ** 6 * intensity
            _add_sprite(f, self.sprites[r], px, py, color, a, mode='add')

    def burst(self, f, t, t0, cx, cy, n=40, seed=1, spread=520, dur=1.6, color=(1.0, 0.9, 0.65)):
        if t < t0 or t > t0 + dur:
            return
        rng = np.random.default_rng(seed)
        u = (t - t0) / dur
        for i in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            dist = rng.uniform(0.2, 1.0) * spread * ease_out(u * rng.uniform(0.8, 1.2))
            px = cx + math.cos(ang) * dist
            py = cy + math.sin(ang) * dist * 0.8 + 120 * u * u
            r = int(rng.choice([10, 16, 24]))
            a = (1 - u) ** 1.5 * (0.6 + 0.4 * math.sin(20 * t + i))
            _add_sprite(f, self.sprites[r], px, py, color, a, mode='add')


def sweep_sparkles(f, t, t0, dur=1.0, n=60, seed=9, sparkles=None):
    """Diagonal band of glitter sweeping across the frame (transition accent)."""
    if t < t0 or t > t0 + dur or sparkles is None:
        return
    u = (t - t0) / dur
    rng = np.random.default_rng(seed)
    band_c = -0.3 + 1.6 * ease_in_out(u)
    for i in range(n):
        s = rng.uniform(-0.12, 0.12)
        along = rng.uniform(0, 1)
        px = (band_c + s) * W + along * 0.0
        py = along * H
        px += (py / H - 0.5) * 300
        r = int(rng.choice([10, 16, 24, 34]))
        a = math.sin(math.pi * u) * rng.uniform(0.4, 1.0)
        _add_sprite(f, sparkles.sprites[r], px, py, (1.0, 0.9, 0.6), a, mode='add')


# ------------------------------------------------------------------ light leak
_LEAK = None


def light_leak(f, t, t0, dur=1.2, strength=0.55, direction=1):
    global _LEAK
    if t < t0 or t > t0 + dur:
        return
    if _LEAK is None:
        lw, lh = 1400, 2400
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        leak = np.zeros((lh, lw, 3), np.float32)
        for (cx, cy, rx, ry, col) in [(0.45, 0.4, 0.35, 0.45, (1.0, 0.55, 0.15)),
                                      (0.6, 0.6, 0.25, 0.3, (1.0, 0.8, 0.4)),
                                      (0.35, 0.7, 0.2, 0.25, (0.95, 0.35, 0.25))]:
            g = np.exp(-(((xx / lw - cx) / rx) ** 2 + ((yy / lh - cy) / ry) ** 2))
            leak += g[..., None] * np.asarray(col, np.float32)
        _LEAK = np.clip(leak, 0, 1)
    u = (t - t0) / dur
    a = math.sin(math.pi * u) * strength
    off = int((-0.6 + 1.2 * ease_in_out(u)) * W * direction)
    lw = _LEAK.shape[1]
    x0 = (lw - W) // 2 - off
    x0 = max(0, min(lw - W, x0))
    y0 = (_LEAK.shape[0] - H) // 2
    L = _LEAK[y0:y0 + H, x0:x0 + W] * a
    f += L * (1 - f)


# ------------------------------------------------------------------ text layers
GOLD_STOPS = [(0.0, (255, 246, 214)), (0.35, (247, 222, 150)), (0.6, (226, 182, 86)), (1.0, (178, 128, 46))]


def _gradient(h, stops):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    for c in range(3):
        out[:, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    return out


class TextLayer:
    """Pre-rendered RGBA text block (float32, premultiplied), with alpha mask for shine."""

    def __init__(self, rgba, mask):
        self.rgba = rgba
        self.mask = mask
        self.h, self.w = mask.shape


def render_block(lines, width=W, line_gap=10, pad=60):
    """lines: list of dict(text, font, size, style('gold'|'white'|'cream'), tracking, gap_before).
    Returns TextLayer sized to content (+ padding for glow)."""
    rendered = []
    total_h = 0
    maxw = 0
    for ln in lines:
        if ln.get('divider'):
            dh = 34
            rendered.append((ln, None, ln.get('width', 380), dh, 0))
            total_h += dh + ln.get('gap_before', 0)
            maxw = max(maxw, ln.get('width', 380))
            continue
        font = ImageFont.truetype(_font_path(ln['font']), ln['size'])
        text = ln['text']
        tracking = ln.get('tracking', 0)
        # measure with tracking
        if tracking:
            widths = [font.getlength(ch) for ch in text]
            tw = int(sum(widths) + tracking * (len(text) - 1))
        else:
            tw = int(font.getlength(text))
        asc, desc = font.getmetrics()
        th = asc + desc
        rendered.append((ln, font, tw, th, asc))
        total_h += th + ln.get('gap_before', 0)
        maxw = max(maxw, tw)
    total_h += line_gap * (len(lines) - 1)
    cw = max(width, maxw + 2 * pad)
    ch = total_h + 2 * pad
    mask_all = Image.new('L', (cw, ch), 0)
    color_img = np.zeros((ch, cw, 3), np.float32)
    y = pad
    for (ln, font, tw, th, asc) in rendered:
        y += ln.get('gap_before', 0)
        m = Image.new('L', (cw, ch), 0)
        d = ImageDraw.Draw(m)
        x = (cw - tw) // 2
        if ln.get('divider'):
            cyy = y + th // 2
            cxx = cw // 2
            half = tw // 2
            d.line([(cxx - half, cyy), (cxx - 30, cyy)], fill=235, width=2)
            d.line([(cxx + 30, cyy), (cxx + half, cyy)], fill=235, width=2)
            d.polygon([(cxx, cyy - 10), (cxx + 10, cyy), (cxx, cyy + 10), (cxx - 10, cyy)], fill=255)
            for sx in (-1, 1):
                ex = cxx + sx * half
                d.polygon([(ex, cyy - 4), (ex + 4 * sx, cyy), (ex, cyy + 4), (ex - 4 * sx, cyy)], fill=220)
            grad = _gradient(th, GOLD_STOPS)
            col = np.zeros((ch, cw, 3), np.float32)
            col[y:y + th] = grad[:, None, :]
            mm = np.asarray(m, np.float32)[..., None] / 255.0
            color_img = color_img * (1 - mm) + col * mm
            mask_all = Image.fromarray(np.maximum(np.asarray(mask_all), np.asarray(m)))
            y += th + line_gap
            continue
        if ln.get('tracking', 0):
            cx = x
            for chh in ln['text']:
                d.text((cx, y), chh, font=font, fill=255)
                cx += font.getlength(chh) + ln['tracking']
        else:
            d.text((x, y), ln['text'], font=font, fill=255)
        style = ln.get('style', 'gold')
        if style == 'gold':
            grad = _gradient(th, GOLD_STOPS)
            col = np.zeros((ch, cw, 3), np.float32)
            col[y:y + th] = grad[:, None, :]
        elif style == 'cream':
            col = np.full((ch, cw, 3), (250, 240, 220), np.float32)
        elif style == 'red':
            col = np.full((ch, cw, 3), (236, 70, 70), np.float32)
        else:
            col = np.full((ch, cw, 3), (255, 255, 255), np.float32)
        mm = np.asarray(m, np.float32)[..., None] / 255.0
        color_img = color_img * (1 - mm) + col * mm
        mask_all = Image.fromarray(np.maximum(np.asarray(mask_all), np.asarray(m)))
        y += th + line_gap
    mask = np.asarray(mask_all, np.float32) / 255.0
    # shadow + glow
    shadow = np.asarray(mask_all.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255.0
    shadow = np.roll(np.roll(shadow, 5, axis=0), 3, axis=1)
    glow = np.asarray(mask_all.filter(ImageFilter.GaussianBlur(16)), np.float32) / 255.0
    color = color_img / 255.0
    # premultiplied composite: shadow (dark), glow (warm), text
    out_rgb = np.zeros((ch, cw, 3), np.float32)
    out_a = np.zeros((ch, cw), np.float32)
    sa = np.clip(shadow * 0.75, 0, 1)
    out_rgb = out_rgb * (1 - sa[..., None]) + np.array([0.05, 0.02, 0.0], np.float32) * sa[..., None]
    out_a = out_a + sa * (1 - out_a)
    ga = np.clip(glow * 0.55, 0, 1)
    out_rgb = out_rgb * (1 - ga[..., None]) + np.array([1.0, 0.78, 0.35], np.float32) * ga[..., None] * 0.9
    out_a = out_a + ga * (1 - out_a)
    out_rgb = out_rgb * (1 - mask[..., None]) + color * mask[..., None]
    out_a = out_a + mask * (1 - out_a)
    rgba = np.dstack([out_rgb, out_a]).astype(np.float32)
    return TextLayer(rgba, mask.astype(np.float32))


def composite_text(f, layer, cx, cy, alpha=1.0, scale=1.0, shine=None):
    """Alpha-composite a TextLayer centered at (cx, cy). shine in [0,1] moves a highlight band."""
    if alpha <= 0.004:
        return
    rgba = layer.rgba
    mask = layer.mask
    if abs(scale - 1.0) > 1e-3:
        nh, nw = int(layer.h * scale), int(layer.w * scale)
        rgba = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_LINEAR)
        mask = cv2.resize(mask, (nw, nh), interpolation=cv2.INTER_LINEAR)
    h, w = mask.shape
    x0 = int(round(cx - w / 2))
    y0 = int(round(cy - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = w - max(0, x0 + w - W), h - max(0, y0 + h - H)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    sub = rgba[sy0:sy1, sx0:sx1]
    a = sub[..., 3:4] * alpha
    rgb = sub[..., :3] * alpha
    reg = f[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1]
    reg *= (1 - a)
    reg += rgb
    if shine is not None and 0 < shine < 1:
        m = mask[sy0:sy1, sx0:sx1]
        xs = np.arange(sx0, sx1, dtype=np.float32)[None, :]
        ys = np.arange(sy0, sy1, dtype=np.float32)[:, None]
        pos = (-0.2 + 1.4 * shine) * w
        band = np.exp(-(((xs + (ys - h / 2) * 0.35) - pos) / (0.06 * w + 10)) ** 2)
        reg += (band * m * alpha * 0.55)[..., None] * np.array([1.0, 0.95, 0.85], np.float32)


def gradient_panel(f, y0, y1, strength=0.55, feather=160):
    """Darken a horizontal band (for text legibility), feathered top and bottom."""
    ys = np.arange(H, dtype=np.float32)
    a = np.clip((ys - (y0 - feather)) / feather, 0, 1) * np.clip(((y1 + feather) - ys) / feather, 0, 1)
    a = (a * strength)[:, None, None]
    f *= (1 - a)


def radial_dark(f, cx, cy, rx, ry, strength=0.5):
    yy, xx = np.ogrid[0:H, 0:W]
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    a = (np.exp(-d) * strength).astype(np.float32)[..., None]
    f *= (1 - a)


def gold_divider(width=420, thickness=2):
    """Thin gold line with a central diamond, as a TextLayer-like RGBA."""
    hgt = 40
    img = Image.new('L', (width + 40, hgt), 0)
    d = ImageDraw.Draw(img)
    cy = hgt // 2
    d.line([(20, cy), (width // 2 - 18, cy)], fill=230, width=thickness)
    d.line([(width // 2 + 58, cy), (width + 20, cy)], fill=230, width=thickness)
    cx = (width + 40) // 2
    d.polygon([(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)], fill=255)
    d.polygon([(cx - 26, cy - 5), (cx - 21, cy), (cx - 26, cy + 5), (cx - 31, cy)], fill=200)
    d.polygon([(cx + 26, cy - 5), (cx + 31, cy), (cx + 26, cy + 5), (cx + 21, cy)], fill=200)
    m = np.asarray(img, np.float32) / 255.0
    grad = _gradient(hgt, GOLD_STOPS) / 255.0
    rgb = np.repeat(grad[:, None, :], m.shape[1], axis=1) * m[..., None]
    glow = cv2.GaussianBlur(m, (0, 0), 4) * 0.5
    a = np.clip(m + glow * (1 - m), 0, 1)
    rgb = rgb + (np.array([1.0, 0.8, 0.4], np.float32) * glow[..., None] * 0.6) * (1 - m[..., None])
    return TextLayer(np.dstack([rgb, a]).astype(np.float32), m.astype(np.float32))
