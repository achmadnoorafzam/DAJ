#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_news.py — render video berita 9:16 (1080x1920) daripada rakaman skrin siaran langsung.

  python3 build_news.py --timeline timeline_lahad_datu.json --src RAKAMAN.mp4 \
      --overlays overlays.json --out berita.mp4 [--vo-dir vo/] [--stills 3,20,40] [--audio-only]

Tanpa --vo-dir : video "sedia VO" — slot suara latar diisi muzik latar + sari kata.
Dengan --vo-dir: fail ElevenLabs bernama ikut id segmen (VO1.mp3, VO2.mp3, ...) dimasukkan;
                 panjang setiap slot dilaras AUTOMATIK ikut panjang fail suara, muzik di-"duck"
                 di bawah suara dan sempadan sari kata dilekatkan pada jeda dalam suara.
--stills       : PNG semakan pada masa timeline tertentu (tanpa render penuh).
--audio-only   : campuran audio sahaja (<out>.wav) + jadual + masa sari kata.

Perlindungan privasi:
  * Hanya bahagian dalam tile video dipangkas — status bar (ikon notifikasi), komen, nama penonton,
    butang & label TikTok tidak pernah masuk ke output.
  * Mana-mana kad notifikasi (dari overlays.json) yang bertindih dengan pangkasan dikaburkan
    secara automatik; segmen yang menyentuh anomali/senyap digital akan diberi amaran.
"""
import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_bed  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 48000
NAVY = (10, 28, 56)
NAVY2 = (6, 16, 34)
YELLOW = (255, 199, 44)
RED = (214, 36, 52)
WHITE = (255, 255, 255)
GREY = (205, 214, 228)
SYL_RATE = 5.3      # suku kata / saat (anggaran bacaan berita BM, diukur dari penutur)
VO_LEAD, VO_TAIL = 0.20, 0.40

FONT_FILES = {"xb": "BarlowCondensed-ExtraBold.ttf", "cb": "BarlowCondensed-Bold.ttf",
              "csb": "BarlowCondensed-SemiBold.ttf", "sb": "Barlow-SemiBold.ttf",
              "md": "Barlow-Medium.ttf", "b": "Barlow-Bold.ttf"}
_fonts = {}


def font(key, size):
    k = (key, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(HERE, "fonts", FONT_FILES[key]), size)
    return _fonts[k]


# ----------------------------------------------------------------------------- utiliti teks

def syllables(text):
    """Kiraan suku kata BM (anggaran): setiap vokal = 1, diftong ai/au/oi = 1."""
    n = 0
    for w in re.findall(r"[a-z]+|[0-9]+", text.lower()):
        if w.isdigit():
            n += 2 * len(w)                   # anggaran sebutan nombor
            continue
        w2 = re.sub(r"ai|au|oi", "A", w)
        v = len(re.findall(r"[aeiouA]", w2))
        n += v if v else len(w)               # akronim tanpa vokal dieja huruf demi huruf
    return n


def tw(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def wrap(f, text, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(f, t.replace("*", "")) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def wrap_balanced(f, text, max_w):
    """Seperti wrap(), tetapi 2 baris diseimbangkan (elak perkataan yatim di baris kedua)."""
    lines = wrap(f, text, max_w)
    if len(lines) != 2:
        return lines
    ws, best = text.split(), None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        wa, wb = tw(f, a), tw(f, b)
        if wa > max_w or wb > max_w:
            continue
        score = max(wa, wb)
        if ws[i - 1].endswith((",", ";", ":")):
            score -= 60
        if ws[i - 1].lower().strip(",") in WEAK_END:
            score += 60
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1] if best else lines


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def new_layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def to_np(img):
    return np.array(img, dtype=np.uint8)


def shadowed(img, radius=6, offset=(0, 3), alpha=150):
    """Tambah bayang lembut di belakang lapisan RGBA (untuk teks atas latar kabur)."""
    pad = radius * 3
    base = new_layer(img.width + 2 * pad, img.height + 2 * pad)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh.putalpha(a)
    base.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    base = base.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(img, (pad, pad))
    return base, pad


def draw_rich_line(d, x, y, line, f, color, hl):
    """Lukis satu baris; teks dalam *...* diwarnakan hl."""
    for p in re.split(r"(\*[^*]*\*)", line):
        if not p:
            continue
        c = hl if p.startswith("*") else color
        s = p.strip("*")
        d.text((x, y), s, font=f, fill=c)
        x += tw(f, s)
    return x


def balance_markers(lines):
    """Penanda *...* yang terpecah merentas baris ditutup/dibuka semula pada setiap baris."""
    out, on = [], False
    for ln in lines:
        s = ("*" if on else "") + ln
        on = s.count("*") % 2 == 1
        out.append(s + ("*" if on else ""))
    return out


# ----------------------------------------------------------------------------- grafik

class Element:
    """Lapisan grafik beranimasi: RGBA numpy + kedudukan + masa masuk/keluar (masa timeline)."""

    def __init__(self, img, x, y, t_in, t_out, anim="fade", dur_in=0.3, dur_out=0.25, dx=0, dy=0):
        if isinstance(img, Image.Image):
            img = to_np(img)
        self.rgb = img[..., :3].astype(np.float32)
        self.a = img[..., 3:4].astype(np.float32) / 255.0
        self.x, self.y, self.t_in, self.t_out = x, y, t_in, t_out
        self.anim, self.dur_in, self.dur_out, self.dx, self.dy = anim, dur_in, dur_out, dx, dy

    def state(self, t):
        if t < self.t_in or t >= self.t_out:
            return None
        p_in = min(1.0, (t - self.t_in) / self.dur_in) if self.dur_in > 0 else 1.0
        p_out = min(1.0, (self.t_out - t) / self.dur_out) if self.dur_out > 0 else 1.0
        e = 1 - (1 - p_in) ** 3          # easeOutCubic
        alpha = min(e if self.anim != "none" else 1.0, p_out)
        ox = oy = 0.0
        if self.anim == "slide_left":
            ox = -(1 - e) * (self.rgb.shape[1] + self.x + 20)
            alpha = min(1.0, p_out)
        elif self.anim == "slide_up":
            oy = (1 - e) * 40
        elif self.anim == "slide_right":
            ox = (1 - e) * 80
        return alpha, int(round(self.x + ox + self.dx)), int(round(self.y + oy + self.dy))

    def draw(self, canvas, t):
        st = self.state(t)
        if st is None:
            return
        alpha, x, y = st
        if alpha <= 0.003:
            return
        blend(canvas, self.rgb, self.a * alpha, x, y)


def blend(canvas, rgb, a, x, y):
    h, w = rgb.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(canvas.shape[1], x + w), min(canvas.shape[0], y + h)
    if x0 >= x1 or y0 >= y1:
        return
    sx, sy = x0 - x, y0 - y
    src = rgb[sy:sy + (y1 - y0), sx:sx + (x1 - x0)]
    al = a[sy:sy + (y1 - y0), sx:sx + (x1 - x0)]
    dst = canvas[y0:y1, x0:x1].astype(np.float32)
    canvas[y0:y1, x0:x1] = (src * al + dst * (1 - al)).astype(np.uint8)


def g_header(brand, tag, date):
    img = new_layer(W, 100)
    d = ImageDraw.Draw(img)
    fb = font("xb", 50)
    bw = tw(fb, brand) + 56
    d.rounded_rectangle((40, 14, 40 + bw, 82), 10, fill=rgba(NAVY, 235))
    d.rectangle((40, 14, 52, 82), fill=rgba(YELLOW))
    d.text((40 + 30, 15), brand, font=fb, fill=WHITE)
    ft = font("cb", 30)
    tx = 40 + bw + 14
    tws = tw(ft, tag) + 30
    d.rounded_rectangle((tx, 28, tx + tws, 68), 8, fill=rgba(RED))
    d.text((tx + 15, 30), tag, font=ft, fill=WHITE)
    fd = font("csb", 34)
    d.text((W - 40 - tw(fd, date), 28), date, font=fd, fill=GREY)
    return img


def g_headline(kicker, title):
    img = new_layer(W, 270)
    d = ImageDraw.Draw(img)
    fk = font("xb", 34)
    kw = tw(fk, kicker) + 34
    d.rounded_rectangle((40, 4, 40 + kw, 50), 6, fill=rgba(YELLOW))
    d.text((40 + 17, 4), kicker, font=fk, fill=NAVY)
    for size in (78, 72, 66, 60, 56):
        ft = font("xb", size)
        lines = wrap(ft, title, W - 80)
        if len(lines) <= 2:
            break
    lh = int(size * 1.02)
    y = 60
    txt = new_layer(W, 210)
    dt = ImageDraw.Draw(txt)
    for ln in balance_markers(lines[:3]):
        draw_rich_line(dt, 40, y - 60 + 6, ln, ft, WHITE, YELLOW)
        y += lh
    sh, pad = shadowed(txt, radius=7, alpha=190)
    img.alpha_composite(sh, (-pad, 56 - pad))
    return img


def g_strap(name, title):
    fn, ft = font("xb", 54), font("sb", 30)
    w1, w2 = tw(fn, name) + 60, tw(ft, title) + 46
    wd = max(w1, w2) + 10
    img = new_layer(wd + 10, 124)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w1, 70), fill=rgba(NAVY, 245))
    d.rectangle((0, 0, 10, 70), fill=rgba(YELLOW))
    d.text((28, 1), name, font=fn, fill=WHITE)
    d.rectangle((0, 70, w2, 118), fill=rgba(YELLOW))
    d.text((23, 74), title, font=ft, fill=NAVY)
    return img


def g_caption(text):
    f = font(*CAP_FONT)
    lines = wrap_balanced(f, text, CAP_W)
    lh = 60
    bw = max(tw(f, ln) for ln in lines) + 44
    bh = lh * len(lines) + 22
    img = new_layer(W, bh + 8)
    d = ImageDraw.Draw(img)
    x0 = (W - bw) // 2
    d.rounded_rectangle((x0, 0, x0 + bw, bh), 14, fill=(0, 0, 0, 150))
    y = 6
    for ln in lines:
        x = (W - tw(f, ln)) // 2
        d.text((x, y), ln, font=f, fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0))
        y += lh
    return img


CAP_FONT, CAP_W, CAP_MAX_LINES = ("sb", 48), 940, 2
WEAK_END = {"di", "dan", "yang", "untuk", "pada", "ke", "dari", "dengan", "kepada",
            "oleh", "bagi", "atau", "serta", "dalam", "sebagai", "para", "telah"}


def cap_fits(text):
    return len(wrap(font(*CAP_FONT), text, CAP_W)) <= CAP_MAX_LINES


def _split_fit(s):
    """Pecah ayat secara rekursif sehingga setiap kepingan muat <= 2 baris (ukuran piksel)."""
    if cap_fits(s):
        return [s]
    ws = s.split()
    best = None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        score = 0.5 * abs(len(a) - len(b))
        if cap_fits(a) and cap_fits(b):
            score -= 40                      # dua kepingan sahaja jika boleh
        if ws[i - 1].endswith((",", ";", ":")):
            score -= 30                      # utamakan sempadan klausa
        if ws[i - 1].lower().strip(",") in WEAK_END:
            score += 20                      # jangan tamatkan kepingan dengan kata sendi
        if best is None or score < best[0]:
            best = (score, i)
    i = best[1]
    return _split_fit(" ".join(ws[:i])) + _split_fit(" ".join(ws[i:]))


def split_caption(text):
    """Pecah teks VO kepada kepingan sari kata yang setiap satunya muat <= 2 baris."""
    chunks = []
    for sent in re.split(r"(?<=[.!?])\s+", text.strip()):
        if sent:
            chunks.extend(_split_fit(sent))
    merged = []
    for c in chunks:
        if merged and (len(c) < 24 or len(merged[-1]) < 18) and cap_fits(merged[-1] + " " + c):
            merged[-1] = merged[-1] + " " + c
        else:
            merged.append(c)
    return merged


def g_ticker_strip(items):
    f = font("csb", 38)
    sep = "   •   "
    text = sep.join(items) + sep
    wdt = tw(f, text) + 10
    img = new_layer(wdt, 62)
    d = ImageDraw.Draw(img)
    x = 0
    for i, it in enumerate(items):
        d.text((x, 8), it, font=f, fill=WHITE)
        x += tw(f, it)
        d.text((x, 8), sep, font=f, fill=YELLOW)
        x += tw(f, sep)
    return to_np(img), x


def g_ticker_frame():
    img = new_layer(W, 62)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 62), fill=rgba(NAVY2, 235))
    return img


def g_ticker_label(label):
    f = font("xb", 38)
    w = tw(f, label) + 44
    img = new_layer(w + 18, 62)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (w + 18, 0), (w, 62), (0, 62)], fill=rgba(RED))
    d.text((22, 6), label, font=f, fill=WHITE)
    return img


def g_text(text, key="md", size=26, color=GREY):
    f = font(key, size)
    img = new_layer(tw(f, text) + 8, size + 14)
    ImageDraw.Draw(img).text((2, 2), text, font=f, fill=color)
    return img


def g_panel(title, lines, width=440, big=None):
    ft = font("xb", 44)
    fl = font("sb", 33)
    fbig = font("xb", 92)
    wrapped = []
    for ln in lines:
        wrapped.append(wrap(fl, ln, width - 60))
    h = 76 + (100 if big else 0) + sum(len(w) * 42 + 14 for w in wrapped) + 16
    img = new_layer(width, h)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, width, h), 12, fill=rgba(NAVY, 232))
    d.rectangle((0, 0, width, 8), fill=rgba(YELLOW))
    d.text((24, 16), title, font=ft, fill=YELLOW)
    y = 76
    if big:
        d.text((24, y - 10), big, font=fbig, fill=WHITE)
        y += 100
    row_y = []
    for w in wrapped:
        row_y.append(y)
        d.ellipse((26, y + 15, 38, y + 27), fill=rgba(YELLOW))
        for ln in w:
            d.text((52, y), ln, font=fl, fill=WHITE)
            y += 42
        y += 14
    return img, row_y


def g_list_items(title, items, width=440):
    """Panel senarai yang 'tumbuh': kepala panel + baris (setiap baris berlatar sendiri) muncul satu demi satu."""
    ft = font("xb", 44)
    fl = font("sb", 33)
    wrapped = [wrap(fl, it, width - 60) for it in items]
    head = new_layer(width, 76)
    d = ImageDraw.Draw(head)
    d.rounded_rectangle((0, 0, width, 90), 12, fill=rgba(NAVY, 232))
    d.rectangle((0, 0, width, 8), fill=rgba(YELLOW))
    d.text((24, 16), title, font=ft, fill=YELLOW)
    head = head.crop((0, 0, width, 76))
    rows = []
    y = 76
    for j, w in enumerate(wrapped):
        last = j == len(wrapped) - 1
        rh = len(w) * 42 + 14 + (16 if last else 0)
        r = new_layer(width, rh)
        dr = ImageDraw.Draw(r)
        if last:
            dr.rounded_rectangle((0, -20, width, rh), 12, fill=rgba(NAVY, 232))
        else:
            dr.rectangle((0, 0, width, rh), fill=rgba(NAVY, 232))
        dr.ellipse((26, 15, 38, 27), fill=rgba(YELLOW))
        yy = 0
        for ln in w:
            dr.text((52, yy), ln, font=fl, fill=WHITE)
            yy += 42
        rows.append((r, y))
        y += rh
    return head, rows


def g_badge(label, text):
    fl = font("xb", 32)
    ft = font("sb", 31)
    lw = tw(fl, label) + 30
    lines = wrap(ft, text, 560)
    w = max(lw, max(tw(ft, ln) for ln in lines) + 40)
    h = 50 + 42 * len(lines) + 14
    img = new_layer(w, h)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, lw, 46), fill=rgba(RED))
    d.text((15, 3), label, font=fl, fill=WHITE)
    d.rectangle((0, 46, w, h), fill=rgba(NAVY, 235))
    y = 54
    for ln in lines:
        d.text((20, y), ln, font=ft, fill=WHITE)
        y += 42
    return img


def g_tile_label(text):
    f = font("cb", 26)
    w = tw(f, text) + 24
    img = new_layer(w, 38)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w, 38), 6, fill=rgba(NAVY2, 210))
    d.text((12, 2), text, font=f, fill=WHITE)
    return img


def g_endcard(brand, cta, lines):
    img = new_layer(W, H)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=rgba(NAVY2, 228))
    fb = font("xb", 116)
    bw = tw(fb, brand)
    y = 700
    d.text(((W - bw) // 2, y), brand, font=fb, fill=WHITE)
    d.rectangle(((W - 160) // 2, y + 150, (W + 160) // 2, y + 160), fill=rgba(YELLOW))
    yy = y + 200
    if cta:
        fc = font("cb", 50)
        d.text(((W - tw(fc, cta)) // 2, y + 190), cta, font=fc, fill=YELLOW)
        yy = y + 300
    fs = font("md", 30)
    for ln in lines:
        for sub in wrap(fs, ln, W - 120):
            d.text(((W - tw(fs, sub)) // 2, yy), sub, font=fs, fill=GREY)
            yy += 46
    return img


def g_speaker_band(name, title):
    """Jalur nama penutur semasa (bawah tetingkap)."""
    fn, ft = font("xb", 50), font("sb", 30)
    w = max(tw(fn, name), tw(ft, title)) + 64
    img = new_layer(w, 118)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 64), fill=rgba(NAVY, 238))
    d.rectangle((0, 0, 10, 64), fill=rgba(YELLOW))
    d.text((28, 2), name, font=fn, fill=WHITE)
    tw2 = tw(ft, title) + 46
    d.rectangle((0, 64, tw2, 108), fill=rgba(NAVY2, 228))
    d.text((28, 68), title, font=ft, fill=YELLOW)
    return img


QUOTE_FONT, QUOTE_W, QUOTE_LINES = ("sb", 40), 880, 2


def quote_fits(text):
    return len(wrap(font(*QUOTE_FONT), text, QUOTE_W)) <= QUOTE_LINES


def g_quote(text, who):
    """Kad petikan verbatim (dipapar serentak dengan ucapan)."""
    f, fw = font(*QUOTE_FONT), font("cb", 28)
    lines = wrap_balanced(f, text, QUOTE_W)
    h = 16 + 50 * len(lines) + 44
    img = new_layer(W, h + 4)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 0, W - 40, h), 12, fill=(0, 0, 0, 168))
    d.rectangle((40, 0, 50, h), fill=rgba(YELLOW))
    fq = font("xb", 84)
    d.text((66, -12), "\u201c", font=fq, fill=YELLOW)
    y = 12
    for ln in lines:
        d.text((112, y), ln, font=f, fill=WHITE)
        y += 50
    if who:
        lab = "\u2014 " + who
        d.text((W - 64 - tw(fw, lab), y + 4), lab, font=fw, fill=YELLOW)
    return img


def g_banner(label, text, h=104):
    """Banner legap di bahagian atas tetingkap (juga menutup kawasan notifikasi)."""
    fl, ft = font("xb", 40), font("cb", 42)
    lw = tw(fl, label) + 40
    img = new_layer(W, h)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, h), fill=rgba(NAVY, 250))
    d.rectangle((0, h - 6, W, h), fill=rgba(YELLOW))
    d.rectangle((0, 0, lw, h - 6), fill=rgba(RED))
    d.text((20, (h - 6) // 2 - 25), label, font=fl, fill=WHITE)
    lines = wrap(ft, text, W - lw - 50)
    y = (h - 6) // 2 - 24 * len(lines[:2])
    for ln in lines[:2]:
        d.text((lw + 24, y), ln, font=ft, fill=WHITE)
        y += 48
    return img


def g_titlecard(kicker, title, sub="", sub2=""):
    """Kad tajuk program (tengah skrin, atas latar kabur)."""
    fk, ft, fs, fs2 = font("xb", 40), font("xb", 104), font("sb", 36), font("cb", 38)
    lines = wrap(ft, title, W - 120)
    subs = wrap(fs, sub, W - 160) if sub else []
    h = 84 + 108 * len(lines) + 40 + 48 * len(subs) + (56 if sub2 else 0) + 20
    img = new_layer(W, h)
    d = ImageDraw.Draw(img)
    kw = tw(fk, kicker) + 40
    d.rounded_rectangle(((W - kw) // 2, 0, (W + kw) // 2, 56), 8, fill=rgba(RED))
    d.text(((W - kw) // 2 + 20, 4), kicker, font=fk, fill=WHITE)
    txt = new_layer(W, 108 * len(lines) + 20)
    dt = ImageDraw.Draw(txt)
    y = 0
    for ln in balance_markers(lines):
        draw_rich_line(dt, (W - tw(ft, ln.replace("*", ""))) // 2, y, ln, ft, WHITE, YELLOW)
        y += 108
    sh, pad = shadowed(txt, radius=8, alpha=200)
    img.alpha_composite(sh, (-pad, 76 - pad))
    y = 84 + 108 * len(lines)
    d.rectangle(((W - 160) // 2, y + 6, (W + 160) // 2, y + 14), fill=rgba(YELLOW))
    y += 40
    for ln in subs:
        d.text(((W - tw(fs, ln)) // 2, y), ln, font=fs, fill=WHITE)
        y += 48
    if sub2:
        d.text(((W - tw(fs2, sub2)) // 2, y + 8), sub2, font=fs2, fill=YELLOW)
    return img


# ----------------------------------------------------------------------------- audio

def decode_audio(path, ss=None, dur=None, af=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def loudnorm_measure(x, ch=1):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", str(ch),
                        "-i", "-", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True)
    txt = p.stderr.decode("utf-8", "replace")
    j = json.loads(txt[txt.rfind("{"):txt.rfind("}") + 1])
    return j


def lufs(x, ch=1):
    v = loudnorm_measure(x, ch)["input_i"]
    try:
        v = float(v)
    except ValueError:
        return -70.0
    return v if math.isfinite(v) else -70.0


def norm_to(x, target, ch=1):
    return x * (10 ** ((target - lufs(x, ch)) / 20))


def trim_silence(x, thr_db=-45):
    hop = SR // 100
    n = len(x) // hop
    if n < 3:
        return x
    rms = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    idx = np.where(rms > thr_db)[0]
    if not len(idx):
        return x
    a = max(0, (idx[0] - 2) * hop)
    b = min(len(x), (idx[-1] + 4) * hop)
    return x[a:b]


def fade(x, fi=0.015, fo=0.03):
    x = x.copy()
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def gain_curve(n, points, ramp=0.4):
    """points: senarai (t, dB). Lengkung gandaan linear berperingkat dengan tanjakan."""
    g = np.zeros(n, np.float32)
    pts = sorted(points)
    for i, (t, db) in enumerate(pts):
        a = int(t * SR)
        b = int(pts[i + 1][0] * SR) if i + 1 < len(pts) else n
        g[a:b] = db
    k = int(ramp * SR)
    if k > 1:                            # purata bergerak (jumlah kumulatif, O(n))
        c = np.concatenate([[0.0], np.cumsum(np.pad(g, (k // 2, k - k // 2 - 1), mode="edge"), dtype=np.float64)])
        g = ((c[k:] - c[:-k]) / k).astype(np.float32)
    return (10 ** (g / 20)).astype(np.float32)


# ----------------------------------------------------------------------------- video sumber

class SourceReader:
    def __init__(self, src, ss, dur, sw=576, sh=1280):
        self.sw, self.sh = sw, sh
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", src, "-t", f"{dur + 0.5:.3f}", "-an",
               "-vf", f"fps={FPS},format=rgb24", "-f", "rawvideo", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=sw * sh * 3 * 4)
        self.last = None
        self.ss = ss

    def read(self):
        n = self.sw * self.sh * 3
        b = self.p.stdout.read(n)
        if len(b) == n:
            self.last = np.frombuffer(b, np.uint8).reshape(self.sh, self.sw, 3)
        if self.last is None:
            raise RuntimeError(f"tiada frame dari sumber pada {self.ss:.2f}s (masa melebihi panjang video?)")
        return self.last

    def close(self):
        try:
            self.p.stdout.close()
            self.p.kill()
            self.p.wait()
        except Exception:
            pass


def src_size(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    w, h = out.strip().split(",")[:2]
    return int(w), int(h)


def warp_crop(frame, x, y, w, h, dw, dh):
    s = dw / w
    M = np.array([[s, 0, -x * s], [0, dh / h, -y * dh / h]], np.float32)
    out = cv2.warpAffine(frame, M, (dw, dh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    bl = cv2.GaussianBlur(out, (0, 0), 1.1)
    return cv2.addWeighted(out, 1.55, bl, -0.55, 0)     # tajamkan lepas upscale


# ----------------------------------------------------------------------------- timeline

def pause_points(x, sr, min_len=0.12, below_db=30.0):
    """Titik tengah jeda (>= min_len s) dalam audio VO — untuk menyelaras sari kata."""
    hop = int(sr * 0.01)
    n = len(x) // hop
    if n < 10:
        return []
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    quiet = db < np.percentile(db, 95) - below_db
    pts, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.01 >= min_len and i > 0 and j < n:
                pts.append((i + j) / 2 * 0.01)
            i = j
        else:
            i += 1
    return pts


def find_vo(vo_dir, sid):
    if not vo_dir:
        return None
    for ext in ("wav", "mp3", "m4a", "aac", "ogg", "flac"):
        c = glob.glob(os.path.join(vo_dir, f"{sid}.{ext}")) + glob.glob(os.path.join(vo_dir, f"{sid.lower()}.{ext}"))
        if c:
            return c[0]
    return None


def compile_timeline(tl, vo_dir):
    segs, t = [], 0.0
    for s0 in tl["segments"]:
        s = dict(s0)
        if s["type"] == "vo":
            s["planned"] = syllables(s.get("tts", s["text"])) / SYL_RATE + VO_LEAD + VO_TAIL
            f = find_vo(vo_dir, s["id"])
            if f:
                a = trim_silence(decode_audio(f))
                s["vo_audio"] = a
                s["vo_file"] = f
                dur = max(s.get("min_dur", 2.0), len(a) / SR + VO_LEAD + VO_TAIL)
            else:
                dur = s.get("dur_novo", s["planned"])     # tempoh slot jika tiada fail VO
        elif s["type"] == "sot":
            dur = s["out"] - s["in"]
            s["src"] = s["in"]
        else:
            dur = s["dur"]
        nfr = max(1, int(round(dur * FPS)))
        s["nfr"], s["dur"], s["start"] = nfr, nfr / FPS, t
        prev = segs[-1] if segs else None
        # potongan "lompat" = sumber tidak bersambung atau susun atur bertukar (untuk kilat & crossfade)
        s["jump"] = bool(prev) and (abs(prev["src"] + prev["dur"] - s["src"]) > 0.05
                                    or prev.get("layout") != s.get("layout") or prev["type"] != s["type"])
        t += nfr / FPS
        segs.append(s)
    return segs, t


def map_src(segs, t_src):
    """Masa sumber -> masa output (hanya segmen SOT yang boleh dipetakan)."""
    for s in segs:
        if s["type"] != "sot" or s.get("nomap"):
            continue
        if s["src"] - 1e-6 <= t_src < s["src"] + s["dur"]:
            return s["start"] + (t_src - s["src"])
    return None


def sot_spans(segs):
    """Selang output bagi segmen SOT yang boleh dipetakan."""
    return [(s["start"], s["start"] + s["dur"]) for s in segs if s["type"] == "sot" and not s.get("nomap")]


def clip_intervals(iv, spans, holes=(), margin=0.12, min_len=0.6):
    """Potong selang iv (a, b, data) kepada bahagian dalam `spans` dan di luar `holes`."""
    out = []
    for a, b, d in iv:
        parts = [(max(a, x), min(b, y)) for x, y in spans if max(a, x) < min(b, y)]
        for ha, hb in holes:
            nxt = []
            for pa, pb in parts:
                if hb + margin <= pa or ha - margin >= pb:
                    nxt.append((pa, pb))
                    continue
                if pa < ha - margin:
                    nxt.append((pa, ha - margin))
                if hb + margin < pb:
                    nxt.append((hb + margin, pb))
            parts = nxt
        out += [(pa, pb, d) for pa, pb in parts if pb - pa >= min_len]
    return out


def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


def validate(segs, ov, tl):
    msgs = []
    layouts = tl["layout"]["layouts"]
    for s in segs:
        a, b = s["src"], s["src"] + s["dur"]
        for an in ov.get("anomalies", []):
            if overlaps(a, b, an["start"], an["end"]):
                msgs.append(f"AMARAN {s['id']}: sumber {a:.1f}-{b:.1f}s bertindih anomali {an['kind']} {an['start']}-{an['end']}")
        if s["type"] == "sot":
            for si in ov.get("silence", []):
                if overlaps(a, b, si["start"], si["end"]):
                    msgs.append(f"AMARAN {s['id']}: audio SOT bertindih senyap digital {si['start']}-{si['end']}")
        # notifikasi dalam julat sumber: di luar crop = tidak kelihatan; dalam crop = dikaburkan automatik
        for c in ov.get("cards", []):
            if overlaps(a - 0.25, b + 0.25, c["start"], c["end"]):
                bx0, by0, bx1, by1 = c["bbox"]
                hit = False
                for tile in layouts[s["layout"]]["tiles"]:
                    ax, ay, aw, ah = tile.get("allow", tile["src"])
                    hit |= bx0 < ax + aw and bx1 > ax and by0 < ay + ah and by1 > ay
                where = "MASUK kawasan crop -> dikaburkan" if hit else "di luar crop (tidak kelihatan)"
                msgs.append(f"INFO {s['id']}: notifikasi {c['start']}-{c['end']}s {where}")
        # sari kata mesti muat <= 2 baris
        if s["type"] == "vo" and s.get("text"):
            chunks = s.get("captions") or split_caption(s["text"])
        else:
            chunks = [x[2] for x in s.get("subs", [])]
        for ch in chunks:
            if not cap_fits(ch):
                msgs.append(f"AMARAN {s['id']}: sari kata melebihi {CAP_MAX_LINES} baris: {ch!r}")
    return msgs


# ----------------------------------------------------------------------------- penyusun frame

class Composer:
    def __init__(self, tl, segs, total, ov):
        self.tl, self.segs, self.total, self.ov = tl, segs, total, ov
        L = tl["layout"]
        self.win_y, self.win_h = L["win_y"], L["win_h"]
        self.layouts = L["layouts"]
        st = tl["style"]
        self.static = []
        self.elems = []
        self.focus_ev, self.jump_cuts = [], []
        # pengepala jenama + tarikh
        self.static.append(Element(g_header(st["brand"], st["tag"], st["date"]), 0, L.get("header_y", 46), 0, total, anim="none"))
        # ticker
        self.tick_frame = Element(g_ticker_frame(), 0, L["ticker_y"], 0, total, anim="none")
        self.tick_rgb, self.tick_period = g_ticker_strip(tl["ticker"])
        self.tick_label = Element(g_ticker_label(st.get("ticker_label", "TERKINI")), 0, L["ticker_y"], 0, total, anim="none")
        self.tick_y = L["ticker_y"]
        self.static.append(Element(g_text(st["credit"]), 36, L["ticker_y"] + 72, 0, total, anim="none"))
        # label tile
        self.tile_labels = {}
        for name, lay in self.layouts.items():
            for i, tile in enumerate(lay["tiles"]):
                if tile.get("label"):
                    self.tile_labels[(name, i)] = Element(g_tile_label(tile["label"]), tile["dst"][0] + 16,
                                                          self.win_y + 16, 0, total, anim="none")
        # tajuk berita: dari segmen (pada permulaan segmen) + event 'headline' (masa sumber)
        heads = tl["headlines"]
        st_flash = tl["style"].get("flash_on_headline", True)
        marks = [(sg["start"], sg.get("headline")) for sg in segs if "headline" in sg]
        events = sorted(tl.get("events", []), key=lambda e: e["src"])
        self.event_warn = []
        people = tl.get("people", {})
        turns, quotes, straps_ev, banners = [], [], [], []
        for e in events:
            t = map_src(segs, e["src"])
            if t is None:
                self.event_warn.append(f"AMARAN event {e.get('type')} @ {e['src']}s tidak jatuh dalam mana-mana segmen SOT")
                continue
            if e["type"] == "headline":
                marks.append((t, e["id"]))
            elif e["type"] == "turn":
                turns.append((t, e["who"], e.get("strap", False)))
            elif e["type"] == "quote":
                quotes.append((t, map_src(segs, e["end"] - 1e-3) or t + 3.0, e["text"], e.get("who", "")))
            elif e["type"] == "strap":
                straps_ev.append((t, e["who"], e.get("dur", 6.0)))
            elif e["type"] == "banner":
                banners.append((t, map_src(segs, e["end"] - 1e-3) or t + 3.0, e["label"], e["text"], e.get("h", 104)))
        marks.sort(key=lambda m: m[0])
        runs, cur = [], None
        for t, hid in marks:
            if hid != cur:
                if runs:
                    runs[-1][2] = t
                runs.append([hid, t, total])
                cur = hid
        self.headline_changes = [r[1] for r in runs[1:]] if st_flash else []
        for hid, a, b in runs:
            if not hid:
                continue
            hd = heads[hid]
            img = g_headline(hd["kicker"], hd["title"])
            # tajuk pertama terus kelihatan pada frame 0 (frame pertama = muka depan lalai TikTok/Reels)
            self.elems.append(Element(img, 0, L["headline_y"], a, b, anim="slide_up",
                                      dur_in=0.0 if a <= 0 else 0.4, dur_out=0.18))
        # giliran penutur -> fokus jubin + jalur nama penutur
        spans = sot_spans(segs)
        self.focus_ev = sorted((t, people[w]["tile"]) for t, w, _ in turns if "tile" in people.get(w, {}))
        quote_iv = [(a, b) for a, b, _, _ in quotes]
        band_iv = []
        for j, (t, w, strap) in enumerate(turns):
            t_next = turns[j + 1][0] if j + 1 < len(turns) else total
            band_iv.append((t, t_next, w))
            if strap and w in people:
                straps_ev.append((t, w, 6.0))
        for a, b, w in clip_intervals(band_iv, spans, quote_iv):
            if w not in people:              # giliran tanpa nama (cth penutur tidak pasti) = tiada jalur
                continue
            pp = people[w]
            self.elems.append(Element(g_speaker_band(pp["name"], pp["title"]), 40, L["caption_y"], a, b,
                                      anim="slide_left", dur_in=0.35, dur_out=0.2))
        for a, b, txt, w in quotes:
            self.elems.append(Element(g_quote(txt, people.get(w, {}).get("short", w.upper())), 0, L["caption_y"],
                                      a, b, anim="fade", dur_in=0.12, dur_out=0.12))
        for t, w, dur in straps_ev:
            pp = people[w]
            self.elems.append(Element(g_strap(pp["name"], pp["title"]), 40, self.win_y + self.win_h - 150,
                                      t + 0.2, t + dur, anim="slide_left", dur_in=0.45, dur_out=0.25))
        for a, b, lab, txt, bh in banners:
            self.elems.append(Element(g_banner(lab, txt, bh), 0, self.win_y, a - 0.35, b + 0.35,
                                      anim="slide_left", dur_in=0.3, dur_out=0.2))
        # kilat ringkas pada potongan lompat (jump cut)
        self.jump_cuts = [sg["start"] for sg in segs[1:] if sg.get("jump") and tl["style"].get("flash_on_cut", False)]
        # elemen setiap segmen
        for s in segs:
            t0, t1 = s["start"], s["start"] + s["dur"]
            if s.get("strap"):
                sp = tl["straps"][s["strap"]]
                img = g_strap(sp["name"], sp["title"])
                self.elems.append(Element(img, 40, self.win_y + self.win_h - 150, t0 + 0.35, t1 - 0.15,
                                          anim="slide_left", dur_in=0.45, dur_out=0.25))
            # sari kata
            subs = []
            if s["type"] == "sot":
                subs = [(t0 + a, t0 + b, txt) for a, b, txt in s.get("subs", [])]
            elif s["type"] == "vo" and s.get("text") and ("vo_audio" in s or not s.get("captions_only_with_vo")):
                chunks = s.get("captions") or split_caption(s["text"])
                if "vo_audio" in s:
                    a0, a1 = VO_LEAD, VO_LEAD + len(s["vo_audio"]) / SR
                else:
                    a0, a1 = VO_LEAD, s["dur"] - VO_TAIL
                wts = [max(1, syllables(c)) for c in chunks]
                cum = np.cumsum([0] + wts) / sum(wts)
                bnd = [a0 + (a1 - a0) * f for f in cum]
                if "vo_audio" in s and len(chunks) > 1:
                    pts = [VO_LEAD + p for p in pause_points(s["vo_audio"], SR)]
                    for j in range(1, len(bnd) - 1):
                        near = [p for p in pts if abs(p - bnd[j]) <= 0.8 and bnd[j - 1] + 0.6 < p < bnd[j + 1] - 0.6]
                        if near:
                            bnd[j] = min(near, key=lambda p: abs(p - bnd[j]))
                for j, c in enumerate(chunks):
                    subs.append((t0 + bnd[j], t0 + bnd[j + 1], c))
            self.caption_log = getattr(self, "caption_log", {})
            self.caption_log[s["id"]] = subs
            for a, b, txt in subs:
                self.elems.append(Element(g_caption(txt), 0, L["caption_y"], a, b, anim="fade", dur_in=0.08, dur_out=0.08))
            # grafik khas
            for gph in s.get("graphics", []):
                ga = t0 + gph.get("at", 0.0) * (s["dur"] if gph.get("rel") else 1)
                gb = t0 + gph["until"] * (s["dur"] if gph.get("rel") else 1) if "until" in gph else t1 - 0.1
                if gph["type"] == "panel":
                    img, _ = g_panel(gph["title"], gph["lines"], gph.get("width", 440), gph.get("big"))
                    self.elems.append(Element(img, gph["x"], gph["y"], ga, gb, anim="slide_right", dur_in=0.35, dur_out=0.2))
                elif gph["type"] == "list":
                    base, rows = g_list_items(gph["title"], gph["items"], gph.get("width", 440))
                    self.elems.append(Element(base, gph["x"], gph["y"], ga, gb, anim="slide_right", dur_in=0.35, dur_out=0.2))
                    times = gph.get("item_at") or [0.3 + 0.6 * i for i in range(len(rows))]
                    for (r, ry), it in zip(rows, times):
                        ta = t0 + it * (s["dur"] if gph.get("rel") else 1)
                        self.elems.append(Element(r, gph["x"], gph["y"] + ry, ta, gb, anim="slide_right", dur_in=0.3, dur_out=0.2))
                elif gph["type"] == "title":
                    img = g_titlecard(gph["kicker"], gph["title"], gph.get("sub", ""), gph.get("sub2", ""))
                    self.elems.append(Element(img, 0, gph["y"], ga, gb, anim="slide_up", dur_in=0.5, dur_out=0.3))
                elif gph["type"] == "badge":
                    self.elems.append(Element(g_badge(gph["label"], gph["text"]), gph["x"], gph["y"], ga, gb,
                                              anim="slide_left", dur_in=0.4, dur_out=0.2))
            if s["type"] == "end":
                ec = tl["endcard"]
                self.endcard = Element(g_endcard(tl["style"]["brand"], ec["cta"], ec["lines"]), 0, 0, t0, t1 + 1,
                                       anim="fade", dur_in=0.45, dur_out=0.01)
        # kecerunan gelap atas/bawah (untuk bacaan teks)
        y = np.arange(H, dtype=np.float32)
        g = np.ones(H, np.float32)
        g = np.minimum(g, 0.55 + 0.45 * np.clip((y - 60) / 380, 0, 1))
        g = np.minimum(g, 0.55 + 0.45 * np.clip((1700 - y) / 500, 0, 1))
        self.grad = g[:, None, None]
        self.navy_tint = np.array(NAVY2, np.float32)[None, None, :]

    def tiles_for(self, s, tl_local):
        lay = self.layouts[s["layout"]]
        z0, z1 = s.get("zoom", [1.0, 1.0])
        p = tl_local / max(1e-3, s["dur"])
        z = z0 + (z1 - z0) * (p * p * (3 - 2 * p))        # smoothstep
        out = []
        for i, tile in enumerate(lay["tiles"]):
            x, y, w, h = tile["src"]
            zf = z if (s.get("zoom_tile") in (None, i)) else z0
            cx, cy = (s.get("center") or {}).get(str(i), (x + w / 2, y + h / 2))
            cw, ch = w / zf, h / zf
            ax, ay, aw, ah = tile.get("allow", tile["src"])
            x0 = min(max(cx - cw / 2, ax), ax + aw - cw)
            y0 = min(max(cy - ch / 2, ay), ay + ah - ch)
            out.append((i, tile, (x0, y0, cw, ch)))
        return out

    def compose(self, s, k, frame):
        t = s["start"] + k / FPS
        tl_local = k / FPS
        # masa sumber bingkai yang dipapar (v_from/v_until: bingkai ditahan di luar julat video yang sah)
        ts = min(max(s["src"] + tl_local, s.get("v_from", 0.0)), s.get("v_until", 1e9))
        tiles = self.tiles_for(s, tl_local)
        focus = s.get("focus")
        if focus is None and len(tiles) > 1 and self.focus_ev and s["type"] == "sot" and not s.get("nomap"):
            for ft, fi in self.focus_ev:
                if ft <= t + 1e-6:
                    focus = fi
                else:
                    break
        rendered = []
        for i, tile, (x0, y0, cw, ch) in tiles:
            dx, dy, dw, dh = tile["dst"]
            img = warp_crop(frame, x0, y0, cw, ch, dw, dh)
            # kaburkan kad notifikasi yang bertindih dengan pangkasan
            for c in self.ov.get("cards", []):
                if c["start"] - 0.25 <= ts <= c["end"] + 0.25:
                    bx0, by0, bx1, by1 = c["bbox"]
                    ix0, iy0 = max(bx0, x0), max(by0, y0)
                    ix1, iy1 = min(bx1 + 6, x0 + cw), min(by1 + 10, y0 + ch)
                    if ix0 < ix1 and iy0 < iy1:
                        sx, sy = dw / cw, dh / ch
                        px0, py0 = int((ix0 - x0) * sx), int((iy0 - y0) * sy)
                        px1, py1 = int(math.ceil((ix1 - x0) * sx)), int(math.ceil((iy1 - y0) * sy))
                        reg = img[py0:py1, px0:px1]
                        if reg.size:
                            small = cv2.resize(reg, (max(1, reg.shape[1] // 24), max(1, reg.shape[0] // 24)),
                                               interpolation=cv2.INTER_AREA)
                            img[py0:py1, px0:px1] = cv2.GaussianBlur(
                                cv2.resize(small, (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_LINEAR), (0, 0), 6)
                            self.blurred_frames = getattr(self, "blurred_frames", 0) + 1
            if s.get("blur_tiles"):
                img = cv2.GaussianBlur(img, (0, 0), s["blur_tiles"])
            if s.get("dim"):
                img = (img.astype(np.float32) * s["dim"]).astype(np.uint8)
            if focus is not None and focus != i:
                img = (img.astype(np.float32) * 0.80).astype(np.uint8)
            rendered.append((tile, img))
        # latar belakang kabur dari kandungan tetingkap
        win = np.zeros((self.win_h, W, 3), np.uint8)
        for tile, img in rendered:
            dx, dy, dw, dh = tile["dst"]
            win[:, dx:dx + dw] = img[:self.win_h]
        small = cv2.resize(win, (24, 20), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 1.2)
        bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        bg = (bg * 0.42 + self.navy_tint * 0.58) * self.grad
        canvas = np.clip(bg, 0, 255).astype(np.uint8)
        wy = self.win_y
        for tile, img in rendered:
            dx, dy, dw, dh = tile["dst"]
            canvas[wy:wy + dh, dx:dx + dw] = img
        # garis aksen & pemisah
        canvas[wy - 6:wy, :] = YELLOW
        canvas[wy + self.win_h:wy + self.win_h + 4, :] = NAVY
        lay = self.layouts[s["layout"]]
        if len(lay["tiles"]) > 1:
            for tile in lay["tiles"][1:]:
                gx = tile["dst"][0]
                canvas[wy:wy + self.win_h, gx - 6:gx] = NAVY2
        if focus is not None:
            tile = lay["tiles"][focus]
            dx, dy, dw, dh = tile["dst"]
            cv2.rectangle(canvas, (dx + 2, wy + 2), (dx + dw - 3, wy + dh - 3), YELLOW, 5)
        for i, _ in enumerate(lay["tiles"]):
            e = self.tile_labels.get((s["layout"], i))
            if e and not s.get("hide_labels"):
                e.draw(canvas, t)
        # grafik
        for e in self.static:
            e.draw(canvas, t)
        self.tick_frame.draw(canvas, t)
        off = int((t * self.tl["style"].get("ticker_speed", 115)) % self.tick_period)
        strip = self.tick_rgb
        need = W + off
        reps = int(math.ceil(need / self.tick_period)) + 1
        band = np.concatenate([strip[:, :self.tick_period]] * reps, axis=1)[:, off:off + W]
        blend(canvas, band[..., :3].astype(np.float32), band[..., 3:4].astype(np.float32) / 255.0, 0, self.tick_y)
        self.tick_label.draw(canvas, t)
        for e in self.elems:
            e.draw(canvas, t)
        # kilatan ringkas semasa tajuk bertukar / potongan lompat
        for hc, amp, ln in [(h, 0.35, 0.12) for h in self.headline_changes] + [(j, 0.22, 0.10) for j in self.jump_cuts]:
            if 0 <= t - hc < ln:
                a = amp * (1 - (t - hc) / ln)
                canvas[:] = (canvas.astype(np.float32) * (1 - a) + 255 * a).astype(np.uint8)
        if getattr(self, "endcard", None):
            self.endcard.draw(canvas, t)
        return canvas


# ----------------------------------------------------------------------------- audio campuran

def turn_gain(tl, segs, total, dia, n, target):
    """Gandaan per giliran penutur supaya setiap giliran ~target LUFS (hos & tetamu sama kuat)."""
    ev = sorted([e for e in tl.get("events", []) if e["type"] == "turn"], key=lambda e: e["src"])
    tt = [(map_src(segs, e["src"]), e["who"]) for e in ev]
    tt = [(t, w) for t, w in tt if t is not None]
    iv = [(t, tt[j + 1][0] if j + 1 < len(tt) else total, w) for j, (t, w) in enumerate(tt)]
    iv = clip_intervals(iv, sot_spans(segs), min_len=0.25)
    gains = []
    for a, b, w in iv:
        g = None
        if b - a >= 3.0:
            lv_ = lufs(dia[int(a * SR):int(b * SR)])
            if lv_ > -60:
                g = float(np.clip(target - lv_, -9.0, 9.0))
        gains.append(g)
    per = {}
    for (a, b, w), g in zip(iv, gains):
        if g is not None:
            per.setdefault(w, []).append(g)
    med = {w: float(np.median(v)) for w, v in per.items()}
    pts, last_b = [(0.0, 0.0)], None
    for (a, b, w), g in zip(iv, gains):
        if last_b is not None and a > last_b + 0.02:
            pts.append((last_b, 0.0))
        pts.append((a, g if g is not None else med.get(w, 0.0)))
        last_b = b
    if last_b is not None:
        pts.append((last_b, 0.0))
    dedup = {}
    for t, db in pts:
        dedup[round(t, 4)] = db          # titik terakhir pada masa sama menang
    rep = ", ".join(f"{w}: {v:+.1f} dB" for w, v in med.items())
    print(f"  normalisasi giliran ({len(iv)} giliran) median gandaan -> {rep}", flush=True)
    return gain_curve(n, sorted(dedup.items()), ramp=0.25)


def ffilter(x, af):
    """Jalankan penapis audio ffmpeg pada isyarat mono float32."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", af, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(p.stdout, np.float32)
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)].copy()


def build_audio(tl, segs, total, src, workdir):
    n = int(round(total * SR)) + SR // 10
    dia = np.zeros(n, np.float32)
    vo = np.zeros(n, np.float32)
    lv = tl.get("audio", {})
    for s in segs:
        a = int(round(s["start"] * SR))
        if s["type"] == "sot":
            x = decode_audio(src, s["in"], s["dur"], af="highpass=f=80")
            if "sot_gain_db" in lv:          # gandaan tetap: elak lonjakan aras pada kepingan pendek
                x = x * 10 ** (lv["sot_gain_db"] / 20)
            else:
                x = norm_to(x, -16.0)
            x = fade(x, s.get("fade_in", 0.012), s.get("fade_out", 0.04))
            ln = min(len(x), n - a)
            dia[a:a + ln] += x[:ln]
        elif s["type"] == "vo" and "vo_audio" in s:
            x = fade(norm_to(s["vo_audio"], -16.0), 0.01, 0.05)
            b = a + int(VO_LEAD * SR)
            ln = min(len(x), n - b)
            vo[b:b + ln] += x[:ln]
    if lv.get("normalize_turns"):
        dia *= turn_gain(tl, segs, total, dia, n, lv.get("turn_lufs", -16.0))
    if lv.get("dia_filter"):
        dia = ffilter(dia, lv["dia_filter"])
    pts = []
    for s in segs:
        if "bed_db" in s:
            db = s["bed_db"]
        elif s["type"] == "sot":
            db = lv.get("bed_under_sot_db", -16)
        elif s["type"] == "end":
            db = lv.get("bed_end_db", -2)
        else:
            db = lv.get("bed_under_vo_db", -9) if "vo_audio" in s else lv.get("bed_vo_slot_db", -6)
        pts.append((s["start"], db))
    gc = gain_curve(n, pts)
    # muzik latar hanya disintesis pada kawasan yang boleh didengar (> -50 dB): jimat masa & memori
    act = np.concatenate([[0], (gc > 10 ** (-50 / 20)).astype(np.int8), [0]])
    edges = np.flatnonzero(np.diff(act))
    bed = np.zeros((n, 2), np.float32)
    for k, (a0, a1) in enumerate(zip(edges[::2], edges[1::2])):
        bb = norm_to(make_bed.synth_bed((a1 - a0) / SR + 0.1, seed=7 + k), -20.0, ch=2)
        ln = min(len(bb), a1 - a0)
        bed[a0:a0 + ln] = bb[:ln]
    bed *= gc[:, None]
    del gc
    mix = bed + (dia + vo)[:, None]
    # SFX
    hit = make_bed.synth_hit() * 10 ** (lv.get("hit_db", -14) / 20)
    whoosh = make_bed.synth_whoosh() * 10 ** (lv.get("whoosh_db", -20) / 20)

    def add(x, t):
        a = max(0, int(t * SR))
        ln = min(len(x), n - a)
        mix[a:a + ln] += x[:ln]
    if lv.get("hit_at", 0.0) is not None:
        add(hit, lv.get("hit_at", 0.0))
    cur = None
    for s in segs:
        if s.get("hit"):
            add(hit, s["start"])
        if s.get("whoosh"):
            add(whoosh, s["start"] - 0.30)
        elif lv.get("whoosh_on_headline", True) and s.get("headline") != cur and cur is not None:
            add(whoosh, s["start"] - 0.30)
        cur = s.get("headline", cur)
    # normalisasi akhir EBU R128: -14 LUFS, puncak -1.5 dBTP (dua laluan)
    raw = os.path.join(workdir, "mix_raw.f32")
    mix.astype(np.float32).tofile(raw)
    j = loudnorm_measure(mix, ch=2)
    out = os.path.join(workdir, "mix.wav")
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
          f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-af", af, "-c:a", "pcm_s16le", out], check=True)
    return out


# ----------------------------------------------------------------------------- utama

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--out", default="berita.mp4")
    ap.add_argument("--vo-dir", default=None)
    ap.add_argument("--stills", default=None, help="senarai masa timeline (s) untuk PNG semakan, cth 3,20,40")
    ap.add_argument("--audio-only", action="store_true", help="hanya campuran audio -> <out>.wav (untuk semakan/CapCut)")
    ap.add_argument("--range", default=None, help="render sebahagian sahaja: mula,akhir (saat timeline), cth 0,90")
    ap.add_argument("--audio-wav", default=None, help="guna campuran audio sedia ada (cth dari --audio-only)")
    ap.add_argument("--no-audio", action="store_true", help="video sahaja (untuk render selari, dicantum kemudian)")
    ap.add_argument("--crf", default="20")
    ap.add_argument("--preset", default="medium")
    a = ap.parse_args()

    tl = json.load(open(a.timeline, encoding="utf-8"))
    ov = json.load(open(a.overlays)) if a.overlays and os.path.exists(a.overlays) else {"cards": []}
    segs, total = compile_timeline(tl, a.vo_dir)
    for m in validate(segs, ov, tl):
        print(m)

    # jadual masa (untuk CapCut / semakan)
    rep = [f"{'ID':<6}{'jenis':<6}{'mula':>9}{'tempoh':>8}  sumber"]
    for s in segs:
        mm, ss = divmod(s["start"], 60)
        extra = f"  VO={os.path.basename(s['vo_file'])}" if s.get("vo_file") else ""
        rep.append(f"{s['id']:<6}{s['type']:<6}{int(mm):>3}:{ss:05.2f}{s['dur']:>8.2f}  {s['src']:.2f}s{extra}")
    mm, ss = divmod(total, 60)
    rep.append(f"JUMLAH {int(mm)}:{ss:05.2f}")
    print("\n".join(rep))

    comp = Composer(tl, segs, total, ov)
    for m in comp.event_warn:
        print(m)

    if a.stills:
        base = os.path.splitext(a.out)[0]
        for tq in [float(v) for v in a.stills.split(",")]:
            s = next(x for x in segs if x["start"] <= tq < x["start"] + x["dur"]) if tq < total else segs[-1]
            k = int(round((tq - s["start"]) * FPS))
            rd = SourceReader(a.src, min(max(s["src"] + k / FPS, s.get("v_from", 0.0)), s.get("v_until", 1e9)), 0.2)
            fr = rd.read()
            rd.close()
            img = comp.compose(s, k, fr)
            p = f"{base}_still_{tq:06.2f}.png"
            cv2.imwrite(p, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
            print("still:", p)
        return

    if a.audio_only:
        with tempfile.TemporaryDirectory() as wd:
            wav = build_audio(tl, segs, total, a.src, wd)
            dst = os.path.splitext(a.out)[0] + ".wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "pcm_s16le", dst], check=True)
        for s in segs:
            for t_in, t_out, txt in getattr(comp, "caption_log", {}).get(s["id"], []):
                print(f"  {s['id']:<5} {t_in:7.2f}-{t_out:7.2f}  {txt}")
        print("audio:", dst)
        with open(os.path.splitext(a.out)[0] + "_jadual.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(rep) + "\n")
        return

    r0, r1 = [float(v) for v in a.range.split(",")] if a.range else (0.0, total)
    r1 = min(r1, total)
    with tempfile.TemporaryDirectory() as wd:
        wav = None
        if not a.no_audio:
            if a.audio_wav:
                wav = a.audio_wav
            else:
                print("menyediakan audio ...", flush=True)
                wav = build_audio(tl, segs, total, a.src, wd)
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-"]
        if wav:
            cmd += ["-ss", f"{r0:.3f}", "-t", f"{r1 - r0:.3f}", "-i", wav, "-map", "0:v", "-map", "1:a"]
        cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-preset", a.preset, "-crf", a.crf, "-profile:v", "high", "-level", "4.1",
                "-g", str(FPS * 2), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-color_range", "tv"]
        if wav:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
        cmd += ["-metadata", f"title={tl['style'].get('title', 'Berita')}", "-movflags", "+faststart", a.out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        done = 0
        spans = []
        for s in segs:
            k0 = max(0, int(math.ceil((r0 - s["start"]) * FPS - 1e-6)))
            k1 = min(s["nfr"], int(math.ceil((r1 - s["start"]) * FPS - 1e-6)))
            if k0 < k1:
                spans.append((s, k0, k1))
        totfr = sum(k1 - k0 for _, k0, k1 in spans)
        for s, k0, k1 in spans:
            t_first, vf, vu = s["src"] + k0 / FPS, s.get("v_from"), s.get("v_until")
            hold = int(math.ceil((vf - t_first) * FPS)) if vf and t_first < vf else 0
            t_read = vf if hold else t_first
            if vu and t_read > vu:
                t_read = vu
            rd = SourceReader(a.src, t_read, (k1 - k0) / FPS)
            for i, k in enumerate(range(k0, k1)):
                # v_from: tahan bingkai sah pertama; v_until: tahan bingkai sah terakhir
                if i == 0 or (i > hold and not (vu and s["src"] + k / FPS > vu)):
                    fr = rd.read()
                enc.stdin.write(comp.compose(s, k, fr).tobytes())
                done += 1
                if done % 150 == 0:
                    print(f"  frame {done}/{totfr}", flush=True)
            rd.close()
        enc.stdin.close()
        enc.wait()
    print("siap:", a.out, f"| frame dikaburkan (notifikasi): {getattr(comp, 'blurred_frames', 0)}")
    with open(os.path.splitext(a.out)[0] + "_jadual.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")


if __name__ == "__main__":
    main()
