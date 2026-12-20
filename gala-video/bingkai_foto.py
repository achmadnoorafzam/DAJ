"""bingkai_foto.py: baiki gambar majlis dan letakkan dalam bingkai bertema video (maroon + emas).

Pembaikan klasik sahaja (tiada AI generatif, wajah tidak diubah): kurangkan hingar/artifak JPEG,
imbangan putih separa (kekalkan suasana hangat dewan), dedahan dan bayang, kontras setempat, warna,
penajaman pada saiz akhir.

usage:
  python -I bingkai_foto.py OUTDIR FOTO1.jpg [FOTO2.jpg ...]   satu bingkai setiap gambar (potret: 4:5
                                                                2160x2700; landskap: 5:4 2700x2160), tanpa crop
  python -I bingkai_foto.py OUTDIR --templat                    templat kosong 4:5 (PNG, tingkap lutsinar)
  python -I bingkai_foto.py OUTDIR --sebelum-selepas FOTO.jpg   gambar dibaiki sahaja (tanpa bingkai)
"""
import argparse
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cv2
import numpy as np
from PIL import Image, ImageCms, ImageOps

from engine import LUMA, GOLD, DEEP, CRIMSON, add_sprite, blob, bokeh_disc, hex_rgb, text_layer
import gala

F, CJK = gala.F, gala.CJK_SC

# ------------------------------------------------------------------ teks bingkai (nama majlis & tarikh)
LABEL = 'MAJLIS MAKAN MALAM AMAL'
TITLE_ZH = gala.T_ZH                       # 慈善有爱 · 荣耀绽放
TITLE_V = '2.0'
SUBTITLE = 'Charity with Love · Glory in Bloom'
DEDIC = 'SEMPENA SAMBUTAN HARI LAHIR'           # sama seperti kad tajuk video dan kain rentang pentas
HONOREE = 'YM Tengku Puteri Rosmawini'
AWARDS = '& MAJLIS ANUGERAH KEHORMATAN ANTARABANGSA'
DATE_SHORT = '19 DISEMBER 2026'
VENUE = 'HXC GRAND BALLROOM  ·  UNITED POINT KL'


# ------------------------------------------------------------------ pembaikan gambar
def denoise(rgb8, strength):
    """Luma: NLM lembut (sedikit tekstur dikekalkan). Kroma: NLM lebih kuat pada separuh resolusi.
    strength 0..1 ikut berapa banyak bayang akan diangkat (gambar gelap -> hingar lebih ketara)."""
    y, cr, cb = cv2.split(cv2.cvtColor(rgb8, cv2.COLOR_RGB2YCrCb))
    hy = 2.4 + 1.2 * strength
    yd = cv2.fastNlMeansDenoising(y, None, h=hy, templateWindowSize=7, searchWindowSize=21)
    y = cv2.addWeighted(yd, 0.8, y, 0.2, 0)
    out = []
    for ch in (cr, cb):
        sm = cv2.resize(ch, (ch.shape[1] // 2, ch.shape[0] // 2), interpolation=cv2.INTER_AREA)
        sm = cv2.fastNlMeansDenoising(sm, None, h=1.6 * hy, templateWindowSize=7, searchWindowSize=21)
        out.append(cv2.resize(sm, (ch.shape[1], ch.shape[0]), interpolation=cv2.INTER_CUBIC))
    return cv2.cvtColor(cv2.merge([y, out[0], out[1]]), cv2.COLOR_YCrCb2RGB)


def _wmedian(v, w):
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return float(v[o][np.searchsorted(c, c[-1] / 2)])


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, np.power((np.clip(a, 0, None) + 0.055) / 1.055, 2.4)).astype(np.float32)


def to_srgb(l):
    l = np.clip(l, 0, None)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055).astype(np.float32)


def analyse(a, target=0.40, wb=0.30, max_ev=0.5):
    """Parameter nada daripada gambar asal (disampel), dikira dalam cahaya linear.
    Dedahan diperbetul secara teredam (separuh jarak ke sasaran, maks. +0.5 EV) supaya suasana dewan yang
    gelap kekal gelap dan hanya subjek menjadi lebih terang."""
    s = a[::6, ::6]
    h6, w6 = s.shape[:2]
    s = s.reshape(-1, 3)
    lo = min(float(np.percentile(s @ LUMA, 0.3)), 0.06) * 0.85
    s = np.clip((s - lo) / (1 - lo), 0, 1)
    lin = to_lin(s)
    gain = np.ones(3, np.float32)
    ls = s @ LUMA
    sat = s.max(-1) - s.min(-1)
    m = (ls > 0.18) & (ls < 0.85) & (sat < 0.22)
    if m.sum() > 500:                     # purata kelabu (linear) pada piksel neutral nada tengah, separa sahaja
        mean = lin[m].mean(0)
        gain = np.clip(1 + wb * (mean.mean() / np.maximum(mean, 1e-5) - 1), 0.88, 1.12).astype(np.float32)
        gain /= float(gain @ LUMA)
    llum = (lin * gain) @ LUMA
    hi = float(np.percentile(llum, 99.6))
    yy, xx = np.mgrid[0:h6, 0:w6]
    wgt = np.exp(-(((xx / w6 - 0.5) / 0.30) ** 2 + ((yy / h6 - 0.55) / 0.28) ** 2)).ravel()
    med = max(_wmedian(llum, wgt), 1e-4)
    k_mid = math.sqrt(float(to_lin(np.float32(target))) / med)        # separuh jarak (dalam log) ke sasaran
    k_white = float(to_lin(np.float32(0.96))) / max(hi, 1e-4)         # paras: sorotan sebenar ke hampir putih
    k = float(np.clip(max(k_mid, min(k_white, 2 ** max_ev)), 1.0, 2 ** max_ev))
    return dict(lo=lo, gain=gain, k=k, ev=math.log2(k), median=float(to_srgb(np.float32(med))))


def tone(a, P):
    """Imbangan putih + dedahan (linear), bahu sorotan, kontras setempat, kejelasan, warna."""
    H, W = a.shape[:2]
    lin = to_lin(np.clip((a - P['lo']) / (1 - P['lo']), 0, 1)) * P['gain'] * P['k']
    k0 = 0.62                                  # bahu sorotan lembut (linear): lampu & skrin tidak terbakar
    over = np.clip(lin - k0, 0, None)
    lin = np.where(lin > k0, k0 + (1 - k0) * (1 - np.exp(-over / (1 - k0))), lin)
    a = to_srgb(lin)
    # kontras setempat: CLAHE lembut pada L (LAB), dicampur separa
    lab = cv2.cvtColor(np.clip(a, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    L = lab[..., 0]
    L8 = np.clip(L * 2.55, 0, 255).astype(np.uint8)
    cl = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(6, 8)).apply(L8).astype(np.float32) / 2.55
    lab[..., 0] = L + 0.30 * (cl - L)
    a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    # kejelasan (radius besar)
    blur = cv2.GaussianBlur(a, (0, 0), max(H, W) / 80)
    a = a + 0.12 * (a - blur)
    # lengkung S ringan untuk 'punch'
    a = np.clip(a, 0, 1)
    a = a + 0.10 * a * (1 - a) * (2 * a - 1)
    # vibrance (warna kurang tepu dinaikkan lebih), kulit dilindungi
    a = np.clip(a, 0, 1).astype(np.float32)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    hue, S = hsv[..., 0], hsv[..., 1]
    skin = np.exp(-(((hue + 180) % 360 - 180 - 22) / 16) ** 2)
    hsv[..., 1] = np.clip(S * (1 + 0.14 * (1 - S) * (1 - 0.75 * skin)), 0, 1)
    a = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    # rupa 'gala' video: bayang sedikit hangat, hitam sedikit diangkat
    l = (a @ LUMA)[..., None]
    a = a + np.array([0.010, 0.003, -0.004], np.float32) * (1 - np.clip(l, 0, 1)) ** 3
    a = 0.010 + 0.990 * a
    return np.clip(a, 0, 1).astype(np.float32)


def sharpen(a, sigma=0.85, amount=0.65, thresh=0.012):
    """Penajaman luma dengan ambang (hingar halus tidak ditajamkan)."""
    l = a @ LUMA
    d = l - cv2.GaussianBlur(l, (0, 0), sigma)
    mask = np.clip((np.abs(d) - thresh) / thresh, 0, 1)
    return np.clip(a + (amount * d * mask)[..., None], 0, 1).astype(np.float32)


def load_rgb8(path):
    return np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB'))


def baiki(path):
    """Pulangkan (gambar dibaiki float RGB 0..1 pada resolusi asal, belum ditajamkan; parameter)."""
    rgb8 = load_rgb8(path)
    P = analyse(rgb8.astype(np.float32) / 255.0)
    strength = float(np.clip(P['ev'] / 0.5, 0, 1))
    return tone(denoise(rgb8, strength).astype(np.float32) / 255.0, P), P


# ------------------------------------------------------------------ bingkai
W4, H4 = 2160, 2700                  # 4:5, 2x saiz suapan Facebook/Instagram (1080x1350)
WIN = (360, 390, 1440, 1920)         # tingkap gambar 3:4: x, y, lebar, tinggi
WIN_L = (430, 390, 1840, 1380)       # gambar landskap: tingkap 4:3 pada kanvas 5:4 (2700x2160)
INSET = 60                           # garis bingkai dalam


def layout(iw, ih):
    """Kanvas & tingkap ikut orientasi gambar (potret 4:5, landskap 5:4). Gambar dimuatkan penuh, tanpa crop."""
    W, H, (x0, y0, mw, mh) = (H4, W4, WIN_L) if iw > ih else (W4, H4, WIN)
    s = min(mw / iw, mh / ih)
    w, h = int(round(iw * s)) // 2 * 2, int(round(ih * s)) // 2 * 2
    return W, H, ((W - w) // 2, y0 + (mh - h) // 2, w, h)


def T(text, key, size, **kw):
    return text_layer(text, F[key], size, index=CJK if key == 'cjk' else 0, **kw)


def fit(text, key, size, max_w, **kw):
    """Saiz fon terbesar (<= size) yang muat dalam max_w."""
    while size > 10:
        L = T(text, key, size, **kw)
        if L.w - 2 * L.padx <= max_w:
            return L
        size -= 2
    return L


def place(frame, L, cx, ink_cy):
    """Lukis lapisan teks supaya pusat dakwatnya (bukan kotaknya) di (cx, ink_cy)."""
    g0, g1 = L.ink
    L.draw(frame, cx, ink_cy - ((g0 + g1) / 2 - L.h / 2))


def background(W, H, seed=5, avoid=()):
    """Latar maroon bertema video: jejari CRIMSON -> DEEP, bokeh lembut, debu emas, sedikit kilauan atas.

    avoid: segi empat (x0, y0, x1, y1) tanpa debu emas, supaya tiada titik yang
    kelihatan seperti tanda baca di celah teks."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R = 0.75 * max(W, H)
    r = np.sqrt(((xx - W / 2) / R) ** 2 + ((yy - H * 0.45) / R) ** 2)
    f = np.clip(r / 0.85, 0, 1) ** 1.3
    bg = (CRIMSON * (1 - f[..., None]) + DEEP * f[..., None]).astype(np.float32)
    rng = np.random.default_rng(seed)
    pal = [hex_rgb('#ffb347'), hex_rgb('#ffd98a'), hex_rgb('#ff6b5a'), hex_rgb('#f7c873')]
    for _ in range(26):                                  # bokeh besar & malap, kebanyakan di tepi
        side = rng.integers(4)
        u = rng.uniform(0, 1)
        x, y = [(u * W, rng.uniform(0, 0.16) * H), (u * W, rng.uniform(0.84, 1) * H),
                (rng.uniform(0, 0.16) * W, u * H), (rng.uniform(0.84, 1) * W, u * H)][side]
        add_sprite(bg, bokeh_disc(int(rng.uniform(50, 150))), x, y, pal[rng.integers(4)] * rng.uniform(0.025, 0.07))
    warm = [hex_rgb('#ffe2a0'), hex_rgb('#ffd27a'), hex_rgb('#fff3d6'), hex_rgb('#f7b860')]
    for _ in range(170):                                 # debu emas halus
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r, col = round(rng.uniform(1.0, 3.2) * 2) / 2, warm[rng.integers(4)] * rng.uniform(0.10, 0.45)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in avoid):
            continue                                     # nombor rawak tetap sama, cuma tidak dilukis
        add_sprite(bg, blob(r), x, y, col)
    sheen = np.exp(-((yy - H * 0.02) / (H * 0.22)) ** 2) * np.exp(-((xx - W * 0.5) / (W * 0.55)) ** 2)
    bg += sheen[..., None] * hex_rgb('#ff9a5a') * 0.05   # cahaya hangat lembut dari atas
    return bg


def hline(frame, x0, x1, y, col, alpha, th=2.0):
    yy = np.arange(frame.shape[0], dtype=np.float32)
    a = np.clip(th / 2 + 0.5 - np.abs(yy - y), 0, 1)[:, None, None] * alpha
    sl = frame[:, int(x0):int(x1)]
    sl *= (1 - a)
    sl += a * col


def vline(frame, y0, y1, x, col, alpha, th=2.0):
    xx = np.arange(frame.shape[1], dtype=np.float32)
    a = np.clip(th / 2 + 0.5 - np.abs(xx - x), 0, 1)[None, :, None] * alpha
    sl = frame[int(y0):int(y1)]
    sl *= (1 - a)
    sl += a * col


def rect(frame, x0, y0, x1, y1, col, alpha, th=2.0):
    hline(frame, x0 - th, x1 + th + 1, y0, col, alpha, th)
    hline(frame, x0 - th, x1 + th + 1, y1, col, alpha, th)
    vline(frame, y0 + th, y1 - th + 1, x0, col, alpha, th)
    vline(frame, y0 + th, y1 - th + 1, x1, col, alpha, th)


def diamond(frame, cx, cy, r, col, alpha, hollow=False):
    x0, y0 = int(cx - r - 2), int(cy - r - 2)
    yy, xx = np.mgrid[y0:int(cy + r + 3), x0:int(cx + r + 3)].astype(np.float32)
    d = np.abs(xx - cx) + np.abs(yy - cy)
    a = np.clip(r + 0.5 - d, 0, 1)
    if hollow:
        a = a - np.clip(r - 2.5 - d, 0, 1)
    a = (a * alpha)[..., None]
    sl = frame[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
    sl *= (1 - a)
    sl += a * col


def frame_decor(fr, W, H, win):
    """Garis bingkai dalam berhias berlian di sudut, dan bingkai berganda emas di sekeliling gambar."""
    x, y, w, h = win
    gold_hi = hex_rgb('#e9c979')
    rect(fr, INSET, INSET, W - 1 - INSET, H - 1 - INSET, GOLD, 0.55, 2.0)
    rect(fr, INSET + 12, INSET + 12, W - 1 - INSET - 12, H - 1 - INSET - 12, GOLD, 0.22, 1.2)
    for cx, cy in [(INSET, INSET), (W - 1 - INSET, INSET), (INSET, H - 1 - INSET), (W - 1 - INSET, H - 1 - INSET)]:
        diamond(fr, cx, cy, 13, gold_hi, 0.95)
        diamond(fr, cx, cy, 22, GOLD, 0.6, hollow=True)
    d = 18                                               # garis luar di sekeliling gambar
    rect(fr, x - d, y - d, x + w - 1 + d, y + h - 1 + d, GOLD, 0.50, 1.5)
    for cx, cy in [(x - d, y - d), (x + w - 1 + d, y - d), (x - d, y + h - 1 + d), (x + w - 1 + d, y + h - 1 + d)]:
        diamond(fr, cx, cy, 8, gold_hi, 0.95)


def photo_shadow(fr, win, strength=0.70, r=34, dy=18):
    x, y, w, h = win
    m = np.zeros(fr.shape[:2], np.float32)
    m[y + dy:y + h + dy, x:x + w] = 1
    m = cv2.GaussianBlur(m, (0, 0), r)[..., None] * strength
    fr *= (1 - m)


def ink_h(L):
    return L.ink[1] - L.ink[0]


def stack(rows, top, bottom):
    """rows: [(lapisan, jarak sebelum)]. Pusat dakwat setiap baris, blok berpusat menegak antara top & bottom."""
    total = sum(g + ink_h(L) for L, g in rows) - rows[0][1]
    yy = (top + bottom) / 2 - total / 2 - rows[0][1]
    out = []
    for L, g in rows:
        out.append(yy + g + ink_h(L) / 2)
        yy += g + ink_h(L)
    return out


def header_rows(w):
    """Nama majlis dalam BM, 中文 dan English (tagline rasmi pada kain rentang), seperti kad tajuk video."""
    return [(T(LABEL, 'sans_semibold', 40, tracking=14, fill='gold', shadow=0.6), 0),
            (T(TITLE_ZH, 'cjk', 104, fill='gold', glow=0.22, shadow=0.6), 24),
            (fit(SUBTITLE, 'serif_italic', 54, w - 40, wght=500, fill='#f5ecd9', shadow=0.6), 22)]


def footer_rows(w):
    """Sempena hari lahir YM Tengku Puteri Rosmawini & majlis anugerah, kemudian tarikh dan tempat."""
    return [(fit(DEDIC, 'sans_semibold', 30, w - 80, tracking=9, fill='#f5ecd9', shadow=0.6), 0),
            (fit(HONOREE, 'cinzel', 62, w - 80, wght=700, tracking=2, fill='gold', glow=0.18, shadow=0.6), 20),
            (fit(AWARDS, 'sans_semibold', 28, w - 80, tracking=8, fill='#f5ecd9', shadow=0.6), 18),
            (T(DATE_SHORT, 'cinzel', 44, wght=600, tracking=5, fill='gold', shadow=0.6), 30),
            (fit(VENUE, 'sans_semibold', 32, w - 60, tracking=7, fill='#f5ecd9', shadow=0.6), 22)]


def texts(fr, W, H, win):
    x, y, w, h = win
    cx = W / 2
    # kepala: antara garis dalam & garis halus gambar
    rows = header_rows(w)
    (kick, _), (zh, _), (sub, _) = rows
    yk, yz, ys = stack(rows, INSET + 12, y - 18)
    place(fr, kick, cx, yk)
    zx = cx - 22
    place(fr, zh, zx, yz)
    v2 = T(TITLE_V, 'cinzel', 40, wght=700, fill='gold', glow=0.15, shadow=0.5)
    place(fr, v2, zx + (zh.w - 2 * zh.padx) / 2 + 36, yz - ink_h(zh) * 0.32)
    place(fr, sub, cx, ys)
    # kaki
    rows = footer_rows(w)
    centres = stack(rows, y + h + 18, H - INSET - 12)
    for (L, _), c in zip(rows, centres):
        place(fr, L, cx, c)
    date, yd = rows[3][0], centres[3]
    dw = (date.w - 2 * date.padx) / 2 + 30              # garis emas pudar di kiri & kanan tarikh
    for sgn in (-1, 1):
        a, b = sorted((cx + sgn * (dw + 16), cx + sgn * (dw + 210)))
        hline_fade(fr, a, b, yd, GOLD, 0.85, 2.0, fade_to='right' if sgn > 0 else 'left')
        diamond(fr, cx + sgn * dw, yd, 7, hex_rgb('#e9c979'), 0.95)


def hline_fade(frame, x0, x1, y, col, alpha, th=2.0, fade_to='right'):
    x0, x1 = int(x0), int(x1)
    n = x1 - x0
    t = np.linspace(0, 1, n, dtype=np.float32)
    f = (1 - t) if fade_to == 'right' else t
    f = f ** 0.7
    yy = np.arange(frame.shape[0], dtype=np.float32)
    a = np.clip(th / 2 + 0.5 - np.abs(yy - y), 0, 1)[:, None] * f[None, :] * alpha
    sl = frame[:, x0:x1]
    sl *= (1 - a[..., None])
    sl += a[..., None] * col


def grain(fr, amount=0.010, seed=9):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(fr.shape[:2]).astype(np.float32), (0, 0), 0.7)
    return fr + (n * amount / n.std())[..., None]


def compose(photo=None, W=W4, H=H4, win=WIN, seed=5):
    """photo: float RGB (h, w, 3) tepat saiz tingkap, atau None untuk templat. Pulangkan (RGB, alpha tingkap)."""
    x, y, w, h = win
    fr = background(W, H, seed, avoid=[(x - 40, INSET, x + w + 40, y), (x - 40, y + h, x + w + 40, H - INSET)])
    photo_shadow(fr, win)
    frame_decor(fr, W, H, win)
    texts(fr, W, H, win)
    fr = grain(fr)
    alpha = np.ones((H, W), np.float32)
    if photo is not None:
        fr[y:y + h, x:x + w] = photo
    else:
        alpha[y:y + h, x:x + w] = 0
    b = 3                                                # garis rambut emas pada tepi gambar
    gold = hex_rgb('#d9b45f')
    fr[y - b:y, x - b:x + w + b] = gold
    fr[y + h:y + h + b, x - b:x + w + b] = gold
    fr[y:y + h, x - b:x] = gold
    fr[y:y + h, x + w:x + w + b] = gold
    return np.clip(fr, 0, 1), alpha


# ------------------------------------------------------------------ simpan
def srgb_icc():
    """Profil sRGB dengan tarikh tetap (LittleCMS menulis masa semasa), supaya output boleh
    dihasilkan semula bait demi bait."""
    icc = bytearray(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
    icc[24:36] = struct.pack('>6H', 2026, 12, 19, 0, 0, 0)
    icc[84:100] = bytes(16)                              # ID profil: sifar = tidak dikira (sah ikut spesifikasi ICC)
    return bytes(icc)


def save_jpg(a, path, q=95):
    rng = np.random.default_rng(7)
    u8 = np.clip(a * 255 + rng.uniform(-0.5, 0.5, a.shape[:2] + (1,)), 0, 255).astype(np.uint8)
    Image.fromarray(u8).save(path, quality=q, subsampling=0, optimize=True, icc_profile=srgb_icc())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('outdir')
    ap.add_argument('photos', nargs='*')
    ap.add_argument('--templat', action='store_true', help='templat kosong PNG (tingkap lutsinar)')
    ap.add_argument('--sebelum-selepas', dest='ba', action='store_true', help='gambar dibaiki sahaja')
    o = ap.parse_args()
    os.makedirs(o.outdir, exist_ok=True)
    if o.templat:
        fr, alpha = compose(None)
        u8 = np.clip(fr * 255 + 0.5, 0, 255).astype(np.uint8)
        rgba = np.dstack([u8, (alpha * 255).astype(np.uint8)])
        out = os.path.join(o.outdir, 'Templat_Bingkai_4x5_2160x2700.png')
        Image.fromarray(rgba, 'RGBA').save(out, optimize=True)
        x, y, w, h = WIN
        print(f'{out}  tingkap gambar: x={x} y={y} {w}x{h} (3:4)')
    for i, p in enumerate(o.photos, 1):
        name = os.path.splitext(os.path.basename(p))[0]
        a, P = baiki(p)
        print(name, 'EV +%.2f  median %.2f  gandaan WB %s' % (P['ev'], P['median'], np.round(P['gain'], 3)), flush=True)
        save_jpg(sharpen(a, sigma=1.0, amount=0.55), os.path.join(o.outdir, f'Foto_Dibaiki_{name}.jpg'))
        if o.ba:
            continue
        W, H, win = layout(a.shape[1], a.shape[0])
        ph = sharpen(cv2.resize(a, win[2:], interpolation=cv2.INTER_AREA))
        fr, _ = compose(ph, W=W, H=H, win=win, seed=4 + i)
        save_jpg(fr, os.path.join(o.outdir, f'Bingkai_{i:02d}_{name}.jpg'))


if __name__ == '__main__':
    main()
