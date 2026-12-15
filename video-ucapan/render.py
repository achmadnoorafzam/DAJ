#!/usr/bin/env python3
"""Render video ucapan 9:16 (1080x1920, 30 fps) daripada storyboard JSON.

Latar : klip video (potong + crop) dan foto (gerakan Ken Burns sub-piksel), larut silang 0.6 s,
        gred warna lembut, vignette dan gradien gelap di bahagian bawah supaya teks mudah dibaca.
Privasi: kawasan 'blur' per syot (poligon tetap, keyframe atau dijejak) dikaburkan sebelum crop.
Teks  : kad beranimasi perkataan demi perkataan (fade + naik), bayang lembut, frasa {emas}.
Output: H.264 High 8-bit 4:2:0 BT.709 (dither dari 16-bit), AAC 192k, +faststart.

usage:
  render.py STORYBOARD.json SRC_DIR FONT_DIR MUSIC.wav OUT.mp4
  render.py STORYBOARD.json SRC_DIR FONT_DIR --preview 3,12.5,40 OUT_PREFIX   # PNG untuk semakan
  render.py STORYBOARD.json SRC_DIR FONT_DIR --preview 20,36 OUT_PREFIX --show-blur  # + sempadan kabur
"""
import argparse
import bisect
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
XF = 0.6                       # crossfade length (shots overlap by this much in the storyboard)
GOLD = np.array([242, 203, 122], np.float32) / 255
WHITE = np.array([255, 255, 255], np.float32) / 255
FONT_FILES = {
    "serif": "PlayfairDisplay[wght].ttf",
    "serif_italic": "PlayfairDisplay-Italic[wght].ttf",
    "sans": "Montserrat[wght].ttf",
    "script": "GreatVibes-Regular.ttf",
}


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease_in_out(x):
    return 0.5 - 0.5 * math.cos(math.pi * clamp01(x))


def ease_out_cubic(x):
    return 1 - (1 - clamp01(x)) ** 3


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ privacy blur
SHOW_BLUR = False                  # --show-blur: outline the blur polygons in previews


def gauss(a, sigma):
    """Gaussian blur (float32, axes 0 and 1) through the FFT, zero-padded so nothing wraps around."""
    pad = int(3 * sigma) + 2
    h, w = a.shape[:2]
    hp, wp = h + 2 * pad, w + 2 * pad
    big = np.zeros((hp, wp) + a.shape[2:], np.float32)
    big[pad:pad + h, pad:pad + w] = a
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (np.fft.fftfreq(hp)[:, None] ** 2 + np.fft.rfftfreq(wp)[None, :] ** 2))
    if a.ndim == 3:
        g = g[..., None]
    out = np.fft.irfft2(np.fft.rfft2(big, axes=(0, 1)) * g, s=(hp, wp), axes=(0, 1))
    return out[pad:pad + h, pad:pad + w].astype(np.float32)


def at_time(keys, t):
    """keys: [[t, value], ...] (value: number or nested number list) -> value at t, linear in between,
    held before the first and after the last key."""
    ts = [k[0] for k in keys]
    if t <= ts[0]:
        return np.asarray(keys[0][1], np.float64)
    if t >= ts[-1]:
        return np.asarray(keys[-1][1], np.float64)
    i = bisect.bisect_right(ts, t)
    u = (t - ts[i - 1]) / (ts[i] - ts[i - 1])
    return np.asarray(keys[i - 1][1], np.float64) * (1 - u) + np.asarray(keys[i][1], np.float64) * u


def region_poly(region, t):
    """Polygon of a blur region at source time t: fixed 'poly' or keyframed 'keys' ([[t, poly], ...], same
    vertex count), plus an optional camera-motion 'track' ([[t, dx, dy], ...]) added on top."""
    poly = np.asarray(region["poly"], np.float64) if "poly" in region else at_time(region["keys"], t)
    if "track" in region:
        poly = poly + at_time([[k[0], k[1:]] for k in region["track"]], t)
    return poly.tolist()


def apply_blur(img, regions, t=0.0):
    """Privacy blur. Each polygon is replaced by a Gaussian blur of what lies inside it (normalised
    convolution: pixels outside never smear in, so a face next to the polygon stays clean), blended
    in with a soft edge. img: HxWx3 uint8 in source pixels; returns a new array (the input is untouched)."""
    out = img.copy()
    for r in regions:
        pts = region_poly(r, t)
        sigma, feather = float(r.get("sigma", 20)), float(r.get("feather", 3))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        m = int(3 * max(sigma, feather)) + 2
        x0, y0 = max(int(min(xs)) - m, 0), max(int(min(ys)) - m, 0)
        x1, y1 = min(int(max(xs)) + m + 1, img.shape[1]), min(int(max(ys)) + m + 1, img.shape[0])
        if x0 >= x1 or y0 >= y1:
            continue
        s = 4                         # supersampled mask: smooth edges that move by fractions of a pixel
        mk = Image.new("L", ((x1 - x0) * s, (y1 - y0) * s), 0)
        ImageDraw.Draw(mk).polygon([((x - x0) * s, (y - y0) * s) for x, y in pts], fill=255)
        hard = np.asarray(mk.resize((x1 - x0, y1 - y0), Image.Resampling.BOX), np.float32) / 255
        patch = out[y0:y1, x0:x1].astype(np.float32)
        blurred = gauss(patch * hard[..., None], sigma) / np.maximum(gauss(hard, sigma), 1e-3)[..., None]
        alpha = (np.clip(gauss(hard, feather), 0, 1) if feather > 0 else hard)[..., None]
        res = patch + (blurred - patch) * alpha
        out[y0:y1, x0:x1] = np.clip(res + 0.5, 0, 255).astype(np.uint8)
        if SHOW_BLUR:
            dbg = Image.fromarray(out)
            ImageDraw.Draw(dbg).line([tuple(p) for p in pts] + [tuple(pts[0])], fill=(255, 0, 0), width=2)
            out = np.array(dbg)
    return out


# ------------------------------------------------------------------ background shots
class Shot:
    def __init__(self, spec, src_dir):
        self.spec = spec
        self.path = os.path.join(src_dir, spec["src"])
        self.start, self.end = float(spec["start"]), float(spec["end"])
        g = spec.get("grade", {})
        self.gain, self.gamma, self.sat = g.get("gain", 1.0), g.get("gamma", 1.0), g.get("sat", 1.0)
        self.kb = (spec["from"], spec["to"]) if "from" in spec else None
        self.blur = spec.get("blur", [])  # privacy regions, in source pixels (see apply_blur)

    def box(self, t):
        """Source rectangle (x0, y0, x1, y1) for the Ken Burns move at timeline time t."""
        u = ease_in_out((t - self.start) / (self.end - self.start))
        (ax, ay, aw), (bx, by, bw) = self.kb
        cx, cy, w = ax + (bx - ax) * u, ay + (by - ay) * u, aw + (bw - aw) * u
        sw, sh = self.src_size
        w = min(w, sw, sh * W / H)                       # never larger than the source frame
        h = w * H / W
        x0 = min(max(cx - w / 2, 0.0), sw - w)          # keep the window inside the source
        y0 = min(max(cy - h / 2, 0.0), sh - h)
        return (x0, y0, x0 + w, y0 + h)

    def graded(self, rgb):
        x = rgb
        if self.gain != 1.0:
            x = x * self.gain
        if self.gamma != 1.0:
            x = np.clip(x, 0, 1) ** self.gamma
        if self.sat != 1.0:
            y = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
            x = y[..., None] + (x - y[..., None]) * self.sat
        return x


class PhotoShot(Shot):
    def __init__(self, spec, src_dir):
        super().__init__(spec, src_dir)
        self.img = Image.open(self.path).convert("RGB")
        if self.blur:                     # a still: blur once, at full resolution
            self.img = Image.fromarray(apply_blur(np.asarray(self.img), self.blur))
        self.src_size = self.img.size

    def frame(self, t):
        im = self.img.resize((W, H), Image.Resampling.LANCZOS, box=self.box(t))
        return self.graded(np.asarray(im, np.float32) / 255)


class VideoShot(Shot):
    def __init__(self, spec, src_dir):
        super().__init__(spec, src_dir)
        self.src_in = float(spec.get("in", 0.0))
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height", "-of", "csv=p=0", self.path],
                             capture_output=True, text=True, check=True).stdout.strip().split(",")
        self.sw, self.sh = int(out[0]), int(out[1])
        self.src_size = (self.sw, self.sh)
        if not self.kb and (self.sw, self.sh) != (W, H):
            raise SystemExit(f"{spec['src']}: {self.sw}x{self.sh} perlukan 'from'/'to' (crop 9:16)")
        self.proc, self.next_idx, self.last = None, 0, None

    def _open(self, idx):
        self.close()
        t0 = self.src_in + idx / FPS
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t0:.4f}", "-i", self.path,
               "-t", f"{self.end - self.start - idx / FPS + 0.5:.4f}", "-an",
               "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.err = tempfile.TemporaryFile()          # decoder messages; shown only if decoding fails
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=self.err)
        self.next_idx = idx

    def frame(self, t):
        idx = int(round((t - self.start) * FPS))
        if self.proc is None or idx < self.next_idx or idx > self.next_idx + 45:
            self._open(idx)
        size = self.sw * self.sh * 3
        while self.next_idx <= idx:
            buf = self.proc.stdout.read(size)
            if len(buf) < size:            # past the end of the source: hold the last frame
                if self.last is None:
                    self.err.seek(0)
                    raise SystemExit(f"{self.spec['src']}: gagal nyahkod\n" + self.err.read().decode(errors="replace"))
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.sh, self.sw, 3)
            self.next_idx += 1
        fr = self.last
        if self.blur:                     # keyframes are in source time
            fr = apply_blur(fr, self.blur, self.src_in + idx / FPS)
        if self.kb:
            box = self.box(t)
            im = Image.fromarray(fr).resize((W, H), Image.Resampling.LANCZOS, box=box)
            if W / (box[2] - box[0]) > 1.3:  # upscaled crop: restore a little crispness
                im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=1))
            return self.graded(np.asarray(im, np.float32) / 255)
        return self.graded(fr.astype(np.float32) / 255)

    def close(self):
        if self.proc:
            self.proc.kill()                # killed on purpose: its 'broken pipe' message is discarded
            self.proc.wait()
            self.proc.stdout.close()
            self.err.close()
            self.proc = None


def make_shot(spec, src_dir):
    ext = os.path.splitext(spec["src"])[1].lower()
    return PhotoShot(spec, src_dir) if ext in (".jpg", ".jpeg", ".png") else VideoShot(spec, src_dir)


# ------------------------------------------------------------------ global look
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.55 + ((yy - H / 2) / (H / 2)) ** 2)
LOOK = ((1 - 0.30 * smoothstep(0.62, 1.25, _r))                 # vignette
        * (1 - 0.66 * smoothstep(0.40 * H, 0.97 * H, yy))       # dark gradient behind the text
        * (1 - 0.30 * (1 - smoothstep(0.0, 0.17 * H, yy))))     # soft top shade (status bar area)
LOOK = LOOK[..., None].astype(np.float32)
WARM = np.array([1.015, 1.0, 0.975], np.float32)
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
GLOBAL_SAT = 0.92
del yy, xx, _r


# ------------------------------------------------------------------ text
def parse_markup(text):
    """'a {b c} d' -> [('a', False), ('b', True), ('c', True), ('d', False)]"""
    words, gold, cur = [], False, ""
    for ch in text:
        if ch in "{}":
            if cur:
                words.append((cur, gold))
                cur = ""
            gold = ch == "{"
        elif ch == " ":
            if cur:
                words.append((cur, gold))
            cur = ""
        else:
            cur += ch
    if cur:
        words.append((cur, gold))
    return words


def balanced_wrap(widths, space, maxw):
    """Fewest lines that fit, then the most even line lengths (looks right for centred text)."""
    n = len(widths)
    lines, cur = 1, 0.0
    for w in widths:
        if cur and cur + space + w > maxw:
            lines, cur = lines + 1, w
        else:
            cur = cur + space + w if cur else w
    total = sum(widths) + space * (n - 1)
    target = total / lines

    def lw(a, b):
        return sum(widths[a:b]) + space * (b - a - 1)

    best = {(0, 0): (0.0, None)}
    for j in range(1, lines + 1):
        for i in range(j, n + 1):
            for a in range(j - 1, i):
                if (a, j - 1) not in best:
                    continue
                w = lw(a, i)
                if w > maxw and i - a > 1:
                    continue
                c = best[(a, j - 1)][0] + (w - target) ** 2
                if (i, j) not in best or c < best[(i, j)][0]:
                    best[(i, j)] = (c, a)
    cuts, i = [], n
    for j in range(lines, 0, -1):
        a = best[(i, j)][1]
        cuts.append((a, i))
        i = a
    return cuts[::-1]


class Fonts:
    def __init__(self, font_dir):
        self.dir, self.cache = font_dir, {}

    def get(self, key, size, weight=None):
        k = (key, size, weight)
        if k not in self.cache:
            f = ImageFont.truetype(os.path.join(self.dir, FONT_FILES[key]), size)
            if weight is not None:
                f.set_variation_by_axes([weight])
            self.cache[k] = f
        return self.cache[k]


def word_sprite(word, font, color, tracking=0.0):
    """Premultiplied RGBA sprite of one word with a soft drop shadow.
    Returns (sprite, origin_x, baseline_y, advance, ink_top, ink_bottom)."""
    asc, desc = font.getmetrics()
    chars = list(word)
    adv = (sum(font.getlength(c) for c in chars) + tracking * (len(chars) - 1)) if tracking else font.getlength(word)
    pad = int(font.size * 0.5) + 18
    cw, ch = int(adv + 2 * pad), int(asc + desc + 2 * pad)
    mask = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(mask)
    if tracking:
        x = pad
        for c in chars:
            d.text((x, pad + asc), c, font=font, fill=255, anchor="ls")
            x += font.getlength(c) + tracking
    else:
        d.text((pad, pad + asc), word, font=font, fill=255, anchor="ls")
    m = np.asarray(mask, np.float32) / 255
    blur = max(3.0, font.size * 0.10)
    sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    off = max(2, int(font.size * 0.04))
    sh = np.roll(sh, off, axis=0) * 0.75
    wide = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur * 3.2)), np.float32) / 255 * 0.35
    shadow = np.clip(np.maximum(sh, wide), 0, 1)
    alpha = m + shadow * (1 - m)
    sprite = np.dstack([m[..., None] * color[None, None, :], alpha[..., None]]).astype(np.float32)
    rows = np.where(m.max(axis=1) > 0.5)[0]
    return sprite, pad, pad + asc, adv, rows.min(), rows.max()


def divider_sprite(width, color):
    """Thin gold rule with a small diamond in the middle (4x supersampled for clean edges)."""
    s = 4
    w, h = width + 40, 26
    im = Image.new("L", (w * s, h * s), 0)
    d = ImageDraw.Draw(im)
    cx, cy = w * s // 2, h * s // 2
    gap = 16 * s
    d.rectangle([20 * s, cy - s, cx - gap, cy + s], fill=200)
    d.rectangle([cx + gap, cy - s, (w - 20) * s, cy + s], fill=200)
    r = 7 * s
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=255)
    m = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS), np.float32) / 255
    sprite = np.dstack([m[..., None] * color[None, None, :], m[..., None]]).astype(np.float32)
    return sprite


class Card:
    def __init__(self, spec, fonts):
        self.start, self.end = float(spec["start"]), float(spec["end"])
        self.stagger = float(spec.get("stagger", 0.075))
        self.items = []                   # [sprite, x, y, order, kind]
        y, order = 0.0, 0
        ink_top, ink_bot, ink_l, ink_r = 1e9, -1e9, 1e9, -1e9
        for b in spec["blocks"]:
            if "divider" in b:
                sp = divider_sprite(int(b["divider"]), GOLD)
                yy = y + sp.shape[0] / 2
                self.items.append([sp, (W - sp.shape[1]) / 2, yy - sp.shape[0] / 2, order, "divider"])
                ink_top, ink_bot = min(ink_top, yy - 8), max(ink_bot, yy + 8)
                ink_l, ink_r = min(ink_l, (W - sp.shape[1]) / 2), max(ink_r, (W + sp.shape[1]) / 2)
                y += sp.shape[0] + b.get("gap_after", 0)
                order += 1
                continue
            size, key = int(b["size"]), b["font"]
            weight = b.get("weight")
            f_norm = fonts.get(key, size, weight)
            f_gold = fonts.get(key, size, b.get("gold_weight", weight))
            words = parse_markup(b["text"])
            tracking = float(b.get("tracking", 0))
            sprites = [word_sprite(w.replace("\u00a0", " "), f_gold if g else f_norm, GOLD if g else WHITE, tracking)
                       for w, g in words]
            space = f_norm.getlength(" ") + tracking
            maxw = float(b.get("max_width", 840))   # 120..960 px: clear of Reels/TikTok side buttons
            asc = f_norm.getmetrics()[0]
            line_h = size * float(b.get("line_height", 1.42))
            for li, (a, e) in enumerate(balanced_wrap([s[3] for s in sprites], space, maxw)):
                lw = sum(s[3] for s in sprites[a:e]) + space * (e - a - 1)
                x = (W - lw) / 2
                ink_l, ink_r = min(ink_l, x), max(ink_r, x + lw)
                base = y + asc
                for sp, ox, by, adv, it, ib in sprites[a:e]:
                    self.items.append([sp, x - ox, base - by, order, "word"])
                    ink_top, ink_bot = min(ink_top, base - by + it), max(ink_bot, base - by + ib)
                    x += adv + space
                    order += 1
                y += line_h
            y += b.get("gap_after", 0) - (line_h - size * 1.0)
        shift = float(spec["y"]) - (ink_top + ink_bot) / 2   # centre the visible ink on spec['y']
        for it in self.items:
            it[2] += shift
        self.n = order
        # soft dark "scrim" behind the whole block: keeps text readable over white shirts / bright walls
        left, right, top, bot = ink_l, ink_r, ink_top + shift, ink_bot + shift
        mx, my, blur = 40, 80, 60
        bw, bh = right - left + 2 * mx, bot - top + 2 * my
        m = Image.new("L", (int(bw + 4 * blur), int(bh + 4 * blur)), 0)
        ImageDraw.Draw(m).rounded_rectangle([2 * blur, 2 * blur, 2 * blur + bw, 2 * blur + bh],
                                            radius=int(min(bw, bh) / 2), fill=255)
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255 * float(spec.get("scrim", 0.34))
        self.scrim = (np.dstack([np.zeros(a.shape + (3,), np.float32), a[..., None]]),
                      left - mx - 2 * blur, top - my - 2 * blur)

    def draw(self, frame, t):
        if t < self.start or t > self.end:
            return
        out_dur = 0.5
        env = ease_in_out((t - self.start) / 0.7)
        if t > self.end - out_dur:
            env *= 1 - ease_in_out((t - (self.end - out_dur)) / out_dur)
        sp, x, y = self.scrim
        blend(frame, sp, int(round(x)), int(round(y)), env)
        for sp, x, y, order, kind in self.items:
            t_in = self.start + order * self.stagger
            if t < t_in:
                continue
            if kind == "divider":
                p = ease_in_out((t - t_in) / 0.9)
                a_in, dy = clamp01((t - t_in) / 0.3), 0.0
            else:
                p = 1.0
                k = ease_out_cubic((t - t_in) / 0.65)
                a_in, dy = k, (1 - k) * 26
            a_out = 1.0
            if t > self.end - out_dur:
                k = clamp01((t - (self.end - out_dur)) / out_dur)
                a_out, dy = 1 - k * k, dy - 12 * k
            alpha = a_in * a_out
            if alpha <= 0.002:
                continue
            spr = sp
            if p < 1.0:                    # divider grows from the centre
                cols = np.abs(np.arange(sp.shape[1]) - sp.shape[1] / 2) / (sp.shape[1] / 2)
                spr = sp * np.clip((p - cols) * 12 + 1, 0, 1)[None, :, None]
            blend(frame, spr, int(round(x)), int(round(y + dy)), alpha)


def blend(frame, sp, x, y, alpha):
    h, w = sp.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    s = sp[y0 - y:y1 - y, x0 - x:x1 - x]
    dst = frame[y0:y1, x0:x1]
    dst *= 1 - s[..., 3:4] * alpha
    dst += s[..., :3] * alpha


# ------------------------------------------------------------------ timeline
class Timeline:
    def __init__(self, sb, src_dir, font_dir):
        self.sb = sb
        self.dur = float(sb["duration"])
        self.shots = [make_shot(s, src_dir) for s in sb["shots"]]
        fonts = Fonts(font_dir)
        self.cards = [Card(c, fonts) for c in sb["cards"]]
        self.fade_in = sb.get("fade_in", [0.6, 0.9])     # [start brightness, seconds]
        self.fade_out = float(sb.get("fade_out", 1.5))

    def frame(self, t):
        active = [s for s in self.shots if s.start - 1e-6 <= t < s.end + 1e-6]
        img = None
        for s in active:
            fr = s.frame(t)
            if img is None:
                img = fr
            else:                           # the later shot fades in over the overlap
                w = float(smoothstep(0.0, 1.0, (t - s.start) / max(XF, 1e-3)))
                img = img * (1 - w) + fr * w
        for s in self.shots:                # free decoders of finished shots
            if isinstance(s, VideoShot) and t > s.end + 0.1:
                s.close()
        img = np.clip(img, 0, 1)
        y = (img @ LUMA)[..., None]
        img = (y + (img - y) * GLOBAL_SAT) * WARM * LOOK          # unify the mixed footage a little
        for c in self.cards:
            c.draw(img, t)
        b0, fi = self.fade_in
        k = b0 + (1 - b0) * ease_in_out(t / fi) if t < fi else 1.0
        if t > self.dur - self.fade_out:
            k *= 1 - ease_in_out((t - (self.dur - self.fade_out)) / self.fade_out)
        return np.clip(img * k, 0, 1)


def master_audio(music, work, dur):
    """Gentle compression + two-pass EBU R128 loudness normalisation (-15 LUFS, -1.5 dBTP)."""
    pre = "acompressor=threshold=-26dB:ratio=2:attack=30:release=350:makeup=2,alimiter=limit=0.8:attack=4:release=80:level=false"
    meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", music, "-af",
                           pre + ",loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True, check=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_LRA={m['input_lra']}:"
          f"measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = os.path.join(work, "music_master.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", music, "-af",
                    f"{pre},{ln},aresample=48000,apad,atrim=end={dur:.6f}", "-c:a", "pcm_s24le", out], check=True)
    print("audio:", {k: m[k] for k in ("input_i", "input_tp", "input_lra")}, "->", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("src_dir")
    ap.add_argument("font_dir")
    ap.add_argument("music", nargs="?")
    ap.add_argument("out")
    ap.add_argument("--preview", help="comma-separated times (s): write PNGs OUT_PREFIX_<t>.png instead of a video")
    ap.add_argument("--crf", default="18")
    ap.add_argument("--show-blur", action="store_true", help="outline blur regions in red (previews only)")
    a = ap.parse_args()
    global SHOW_BLUR
    if a.show_blur:
        if not a.preview:
            raise SystemExit("--show-blur hanya untuk --preview")
        SHOW_BLUR = True
    sb = json.load(open(a.storyboard, encoding="utf-8"))
    tl = Timeline(sb, a.src_dir, a.font_dir)

    if a.preview:
        for ts in a.preview.split(","):
            t = float(ts)
            fr = tl.frame(t)
            Image.fromarray((fr * 255 + 0.5).astype(np.uint8)).save(f"{a.out}_{t:06.2f}.png")
            print("preview", t)
        return

    audio = master_audio(a.music, os.path.dirname(os.path.abspath(a.music)), tl.dur)
    nfr = int(round(tl.dur * FPS))
    enc = subprocess.Popen(
        ["ffmpeg", "-nostdin", "-v", "error", "-stats", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", audio,
         "-vf", "zscale=min=gbr:rin=full:tin=709:pin=709:m=709:r=limited:t=709:p=709:d=error_diffusion,format=yuv420p",
         "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", a.crf, "-maxrate", "14M", "-bufsize", "28M",
         "-profile:v", "high", "-level:v", "4.1", "-g", "60", "-pix_fmt", "yuv420p",
         "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-metadata", "title=" + sb.get("title", "Video ucapan"),
         "-t", f"{tl.dur:.6f}", a.out], stdin=subprocess.PIPE)
    for i in range(nfr):
        fr = tl.frame(i / FPS)
        # 16-bit hand-off; zscale dithers (error diffusion) once, down to 8-bit -> no banding in the gradients
        enc.stdin.write((fr * 65535 + 0.5).astype("<u2").tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{nfr}", file=sys.stderr)
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("encoder failed")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
