"""Grafik gerak (motion graphics) untuk compose.py: teks, kotak, sapuan berus, kad penutup.

Semua lapisan disimpan sebagai RGBA *premultiplied* float32 dan dibina daripada topeng alfa
(supaya tiada pinggir gelap/cerah apabila diputar atau diskala).
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from imgops import (clamp01, ease_in_cubic, ease_out_back, ease_out_cubic, ease_out_expo,
                    ease_in_out_cubic)


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


class Fonts:
    def __init__(self, folder):
        self.folder = folder
        self.cache = {}

    def get(self, name, size):
        key = (name, size)
        if key not in self.cache:
            self.cache[key] = ImageFont.truetype(os.path.join(self.folder, name), size)
        return self.cache[key]


# ---------------- topeng (mask) ----------------
def text_masks(text, font, tracking=0.0, stroke=0, pad=None):
    """Kembalikan (fill, outline) sebagai float32 0..1 bagi teks; outline = fill + garis luar."""
    pad = max(stroke * 2 + 4, 8) if pad is None else pad
    asc, desc = font.getmetrics()
    if tracking:
        adv = [font.getlength(c) for c in text]
        width = sum(adv) + tracking * (len(text) - 1)
    else:
        width = font.getlength(text)
    W, H = int(math.ceil(width)) + 2 * pad, asc + desc + 2 * pad
    out = []
    for sw in (0, stroke):
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        if tracking:
            x = pad
            for c, a in zip(text, adv):
                d.text((x, pad), c, font=font, fill=255, stroke_width=sw, stroke_fill=255)
                x += a + tracking
        else:
            d.text((pad, pad), text, font=font, fill=255, stroke_width=sw, stroke_fill=255)
        out.append(im)
    return out[0], out[1]


def crop_to_content(*ims, margin=6):
    bbox = None
    for im in ims:
        b = im.getbbox()
        if b:
            bbox = b if bbox is None else (min(bbox[0], b[0]), min(bbox[1], b[1]), max(bbox[2], b[2]),
                                           max(bbox[3], b[3]))
    W, H = ims[0].size
    x0, y0 = max(bbox[0] - margin, 0), max(bbox[1] - margin, 0)
    x1, y1 = min(bbox[2] + margin, W), min(bbox[3] + margin, H)
    return [im.crop((x0, y0, x1, y1)) for im in ims], (x0, y0)


def to_np(im):
    return np.asarray(im, dtype=np.float32) / 255.0


def premult(mask, color, opacity=1.0):
    a = (mask * opacity).astype(np.float32)
    return np.dstack([a * color[0], a * color[1], a * color[2], a])


def over(top, bottom):
    return top + bottom * (1.0 - top[..., 3:4])


def pad_layer(rgba, l=0, t=0, r=0, b=0):
    return np.pad(rgba, ((t, b), (l, r), (0, 0)))


def rounded_rect_mask(w, h, radius, ss=4):
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=radius * ss, fill=255)
    return to_np(im.resize((w, h), Image.LANCZOS))


def polygon_mask(w, h, pts, ss=4):
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return to_np(im.resize((w, h), Image.LANCZOS))


def blur_mask(mask, radius):
    im = Image.fromarray(np.clip(mask * 255, 0, 255).astype(np.uint8))
    return to_np(im.filter(ImageFilter.GaussianBlur(radius)))


def brush_mask(w, h, seed=1, tail=0.35, curve=0.10):
    """Sapuan berus prosedural: kepala tebal di kiri, ekor 'berus kering' berjalur di kanan."""
    rng = np.random.default_rng(seed)
    ss = 2
    W2, H2 = w * ss, h * ss
    x = np.linspace(0.0, 1.0, W2, dtype=np.float32)
    prof = np.clip(np.minimum(x / 0.05, 1.0) * np.minimum((1.0 - x) / tail, 1.0), 0, 1) ** 0.55
    yc = H2 * 0.5 - H2 * curve * np.sin(np.pi * x)            # lengkung sedikit ke atas
    # kekasaran tepi (hingar frekuensi rendah sepanjang x)
    def lf_noise(n, scale):
        k = max(int(n / scale), 2)
        pts = rng.standard_normal(k + 3)
        return np.interp(np.linspace(0, k, n), np.arange(k + 3), pts).astype(np.float32)
    half_top = prof * H2 * 0.46 * (1 + 0.10 * lf_noise(W2, 60))
    half_bot = prof * H2 * 0.46 * (1 + 0.10 * lf_noise(W2, 60))
    yy = np.arange(H2, dtype=np.float32)[:, None]
    dy = yy - yc[None, :]
    edge = np.where(dy < 0, half_top[None, :] + dy, half_bot[None, :] - dy)
    a = np.clip(edge / 2.0, 0.0, 1.0)
    # jalur bulu berus: hingar panjang mendatar, makin jarang ke arah ekor
    streak = rng.random((H2, W2 // 24 + 2)).astype(np.float32)
    streak = np.repeat(streak, 24, axis=1)[:, :W2]
    cs = np.cumsum(np.pad(streak, ((0, 0), (16, 16)), mode="edge"), axis=1)
    streak = (cs[:, 32:32 + W2] - cs[:, :W2]) / 32.0
    rowvar = rng.random((H2, 1)).astype(np.float32)
    thr = np.clip((x - 0.55) / 0.45, 0, 1) ** 1.5 * 0.75
    dry = np.clip((0.35 * streak + 0.65 * rowvar - thr[None, :]) * 6.0 + 0.5, 0, 1)
    a = a * np.where(x[None, :] < 0.55, 1.0, dry)
    a = a.reshape(h, ss, w, ss).mean(axis=(1, 3))
    return a.astype(np.float32)


# ---------------- tampal (composite) ----------------
def blit(frame, layer, x, y, opacity=1.0, colmask=None, clip=None):
    """Tampal lapisan premultiplied pada frame (float32 HxWx3) di (x, y) integer.

    colmask: pendarab per-lajur (panjang = lebar lapisan) untuk kesan 'wipe'.
    clip: (x0, y0, x1, y1) dalam koordinat frame.
    """
    if opacity <= 0.001:
        return
    H, W = frame.shape[:2]
    h, w = layer.shape[:2]
    x, y = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = 0, 0, W, H
    if clip:
        X0, Y0, X1, Y1 = max(clip[0], 0), max(clip[1], 0), min(clip[2], W), min(clip[3], H)
    fx0, fy0 = max(x, X0), max(y, Y0)
    fx1, fy1 = min(x + w, X1), min(y + h, Y1)
    if fx0 >= fx1 or fy0 >= fy1:
        return
    L = layer[fy0 - y:fy1 - y, fx0 - x:fx1 - x]
    a = L[..., 3:4]
    rgbp = L[..., :3]
    if colmask is not None:
        cm = colmask[fx0 - x:fx1 - x][None, :, None]
        a = a * cm
        rgbp = rgbp * cm
    if opacity < 0.999:
        a = a * opacity
        rgbp = rgbp * opacity
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= (1.0 - a)
    reg += rgbp


def wipe_in(w, p, feather=40):
    """Topeng lajur: didedahkan dari kiri ke kanan, p 0..1."""
    edge = p * (w + feather)
    return np.clip((edge - np.arange(w)) / feather, 0.0, 1.0).astype(np.float32)


def wipe_out(w, q, feather=40):
    """Topeng lajur: hilang dari kiri ke kanan, q 0..1."""
    edge = q * (w + feather) - feather
    return np.clip((np.arange(w) - edge) / feather, 0.0, 1.0).astype(np.float32)


# ================= tajuk pembuka =================
class Title:
    def __init__(self, cfg, fonts, pal, W, H):
        tc = cfg["title"]
        self.t0, self.t1 = tc["start"], tc["end"]
        self.W, self.H = W, H
        navy, red, blue, white = pal["navy"], pal["red"], pal["blue"], pal["white"]
        # skrip "Ambil Peduli": putih, garis luar navy, bayang lembut, condong -6 darjah
        f = fonts.get("KaushanScript-Regular.ttf", 172)
        fill, outline = text_masks(tc["script"], f, stroke=7, pad=40)
        fill = fill.rotate(6, resample=Image.BICUBIC, expand=True)
        outline = outline.rotate(6, resample=Image.BICUBIC, expand=True)
        (fill, outline), _ = crop_to_content(fill, outline, margin=36)
        fm, om = to_np(fill), to_np(outline)
        sh = blur_mask(om, 14)
        sh = np.roll(sh, 10, axis=0)
        lay = premult(sh, np.zeros(3, np.float32), 0.55)
        lay = over(premult(om, navy), lay)
        lay = over(premult(fm, white), lay)
        self.script = lay
        # sapuan berus merah + biru (gaya poster)
        bw = 780
        self.brush_red = premult(brush_mask(bw, 58, seed=7, tail=0.42), red)
        self.brush_blue = premult(brush_mask(int(bw * 0.80), 34, seed=11, tail=0.5), blue)
        # pil "SEPANGGAR"
        pf = fonts.get("Montserrat-ExtraBold.ttf", 46)
        tfill, _ = text_masks(tc["pill"], pf, tracking=14, pad=10)
        (tfill,), _ = crop_to_content(tfill, margin=0)
        tm = to_np(tfill)
        pw, ph = tm.shape[1] + 2 * 44, 86
        box = premult(rounded_rect_mask(pw, ph, ph // 2), navy)
        ty, tx = (ph - tm.shape[0]) // 2, (pw - tm.shape[1]) // 2
        txt = np.zeros_like(box)
        txt[ty:ty + tm.shape[0], tx:tx + tm.shape[1]] = premult(tm, white)
        self.pill = over(txt, box)
        # 'scrim' gelap di belakang tajuk supaya teks putih jelas di atas baju putih
        yy = np.arange(H, dtype=np.float32)
        s = np.interp(yy, [700, 900, 1350, 1560], [0.0, 0.58, 0.58, 0.0]).astype(np.float32)
        self.scrim = s[:, None, None]
        # kedudukan
        self.cx, self.script_cy = W // 2, 1000
        self.brush_y = 1078
        self.pill_cy = 1210

    def draw(self, frame, t):
        lt, rt = t - self.t0, self.t1 - t
        if lt < -0.3 or rt < -0.2:
            return
        # scrim masuk/keluar
        sa = clamp01((lt + 0.3) / 0.5) * clamp01((rt + 0.2) / 0.35)
        if sa > 0:
            frame *= (1.0 - self.scrim * sa)
        out_p = ease_in_cubic(clamp01((0.30 - rt) / 0.30))       # 0 -> 1 semasa keluar
        # skrip: 'pop' dengan ease-out-back
        p = clamp01(lt / 0.55)
        if p > 0:
            sc = 1.22 - 0.22 * ease_out_back(p, 1.6) + 0.10 * out_p
            op = clamp01(lt / 0.25) * (1 - out_p)
            lay = self.script
            if abs(sc - 1.0) > 0.003:
                h, w = lay.shape[:2]
                nh, nw = max(int(h * sc), 2), max(int(w * sc), 2)
                lay = np.dstack([np.asarray(Image.fromarray(lay[..., c]).resize((nw, nh), Image.BICUBIC))
                                 for c in range(4)])
                lay = np.clip(lay, 0, None)
                lay[..., :3] = np.minimum(lay[..., :3], lay[..., 3:4])
            h, w = lay.shape[:2]
            blit(frame, lay, self.cx - w / 2, self.script_cy - h / 2, op)
        # berus: didedahkan dari kiri
        pb = ease_in_out_cubic(clamp01((lt - 0.38) / 0.55))
        if pb > 0:
            op = 1 - out_p
            for lay, dy, dx, delay in ((self.brush_red, 0, 0, 0.0), (self.brush_blue, 40, 80, 0.12)):
                pbb = ease_in_out_cubic(clamp01((lt - 0.38 - delay) / 0.55))
                h, w = lay.shape[:2]
                blit(frame, lay, self.cx - 390 + dx, self.brush_y + dy, op,
                     colmask=wipe_in(w, pbb, feather=120))
        # pil: naik + pudar masuk
        pp = ease_out_cubic(clamp01((lt - 0.75) / 0.45))
        if pp > 0:
            h, w = self.pill.shape[:2]
            blit(frame, self.pill, self.cx - w / 2, self.pill_cy - h / 2 + 36 * (1 - pp) - 20 * out_p,
                 pp * (1 - out_p))


# ================= kapsyen 'lower third' =================
class Caption:
    PAD_X, LINE_H, KICK_H = 30, 88, 54

    def __init__(self, c, fonts, pal, fps, beat, x=64, bottom=1236):
        self.t0, self.t1 = c["start_beat"] * beat, c["end_beat"] * beat
        navy, red, sky, white = pal["navy"], pal["red"], pal["sky"], pal["white"]
        kf = fonts.get("Montserrat-ExtraBold.ttf", 29)
        mf = fonts.get("Montserrat-ExtraBold.ttf", 54)
        km, _ = text_masks(c["kicker"], kf, tracking=5, pad=6)
        (km,), _ = crop_to_content(km, margin=0)
        self.kick_txt = premult(to_np(km), white)
        kw = self.kick_txt.shape[1] + 2 * 20
        self.kick_box = premult(rounded_rect_mask(kw, self.KICK_H, 6), red)
        lines = []
        for s in c["lines"]:
            # ukur garis asas: guna teks penuh (dengan 'kerning'), potong ikut kotak ascender/descender
            fill, _ = text_masks(s, mf, pad=8)
            lines.append(to_np(fill))
        mw = max(l.shape[1] for l in lines) + 2 * self.PAD_X - 16
        mh = self.LINE_H * len(lines) + 14
        self.main_box = premult(rounded_rect_mask(mw, mh, 8), navy, 0.94)
        self.lines = [premult(l, white) for l in lines]
        self.line_line = premult(np.ones((5, mw), np.float32), sky)
        self.x = x
        self.main_y = bottom - mh
        self.kick_y = self.main_y - self.KICK_H + 2
        self.mw, self.mh, self.kw = mw, mh, kw

    def active(self, t):
        return self.t0 - 0.05 <= t <= self.t1 + 0.05

    def draw(self, frame, t):
        lt, rt = t - self.t0, self.t1 - t
        if lt < 0 or rt < 0:
            return
        q = clamp01((0.38 - rt) / 0.38)       # kemajuan keluar
        q_k = ease_in_cubic(clamp01((0.38 - rt - 0.06) / 0.32))
        q_m = ease_in_cubic(q)
        # kotak kicker merah
        pk = ease_out_cubic(clamp01(lt / 0.30))
        cm = wipe_in(self.kw, pk, 30) * wipe_out(self.kw, q_k, 30)
        blit(frame, self.kick_box, self.x, self.kick_y, 1.0, colmask=cm)
        ptk = ease_out_cubic(clamp01((lt - 0.12) / 0.32))
        clipk = (self.x, self.kick_y, self.x + self.kw, self.kick_y + self.KICK_H)
        kh = self.kick_txt.shape[0]
        ky = self.kick_y + (self.KICK_H - kh) / 2
        if q_k < 0.001:
            blit(frame, self.kick_txt, self.x + 20, ky + 20 * (1 - ptk), ptk, clip=clipk)
        else:
            blit(frame, self.kick_txt, self.x + 20, ky, 1.0,
                 colmask=wipe_out(self.kick_txt.shape[1], q_k, 30), clip=clipk)
        # kotak utama navy
        pm = ease_out_cubic(clamp01((lt - 0.08) / 0.38))
        cm = wipe_in(self.mw, pm, 40) * wipe_out(self.mw, q_m, 40)
        blit(frame, self.main_box, self.x, self.main_y, 1.0, colmask=cm)
        clipm = (self.x, self.main_y, self.x + self.mw, self.main_y + self.mh)
        for i, ln in enumerate(self.lines):
            ptm = ease_out_cubic(clamp01((lt - 0.20 - 0.08 * i) / 0.38))
            lh = ln.shape[0]
            ly = self.main_y + 7 + i * self.LINE_H + (self.LINE_H - lh) / 2
            if q_m < 0.001:
                blit(frame, ln, self.x + self.PAD_X - 8, ly + 34 * (1 - ptm), ptm, clip=clipm)
            else:
                blit(frame, ln, self.x + self.PAD_X - 8, ly, 1.0,
                     colmask=wipe_out(ln.shape[1], clamp01((q_m * (self.mw + 40) - (self.PAD_X - 8)) /
                                                           (ln.shape[1] + 40)), 40), clip=clipm)
        # garis biru muda di bawah
        pl = ease_out_cubic(clamp01((lt - 0.38) / 0.40))
        blit(frame, self.line_line, self.x, self.main_y + self.mh - 5, 1.0,
             colmask=wipe_in(self.mw, pl, 60) * wipe_out(self.mw, q_m, 40))


# ================= kad penutup =================
class EndCard:
    def __init__(self, cfg, fonts, pal, W, H, poster_path):
        ec = cfg["endcard"]
        self.W, self.H = W, H
        navy, red, sky, white, paper = pal["navy"], pal["red"], pal["sky"], pal["white"], pal["paper"]
        # latar: kertas putih dengan gradien jejari biru muda yang sangat lembut di tepi
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.40) / (H * 0.62)) ** 2)
        g = np.clip(r - 0.55, 0, 1) ** 1.6 * 0.35
        self.bg = (paper[None, None, :] * (1 - g[..., None]) + sky[None, None, :] * g[..., None]).astype(np.float32)
        # poster
        P = Image.open(poster_path).convert("RGB")
        pad = 12
        canvas = Image.new("RGB", (P.width + 2 * pad, P.height + 2 * pad), tuple(int(v * 255) for v in paper))
        canvas.paste(P, (pad, pad))
        self.poster = canvas
        self.ppad = pad
        self.pw = 1000                                    # lebar paparan poster
        self.pcx, self.pcy = W / 2, 262 + 500             # pusat poster
        # jalur navy pepenjuru + jalur merah (menutup potongan seluar di tepi bawah poster)
        y_left, y_right = 1300, 1236
        band_h = H - min(y_left, y_right) + 80
        top = min(y_left, y_right) - 20
        pts = [(0, y_left - top), (W, y_right - top), (W, band_h + 40), (0, band_h + 40)]
        bm = polygon_mask(W, band_h, pts)
        rm = polygon_mask(W, band_h, [(0, y_left - top - 16), (W, y_right - top - 16),
                                       (W, y_right - top + 1), (0, y_left - top + 1)])
        sm = polygon_mask(W, band_h, [(0, y_left - top - 22), (W, y_right - top - 22),
                                       (W, y_right - top - 17), (0, y_left - top - 17)])
        # gradien menegak: biru diraja di tepi atas jalur -> navy pekat di bawah (memberi kedalaman)
        u = np.clip((np.arange(band_h, dtype=np.float32) - (y_right - top)) / 520.0, 0, 1)[:, None, None]
        grad = pal["blue"][None, None, :] * (1 - u) + navy[None, None, :] * u
        band = np.dstack([bm[..., None] * grad, bm[..., None]]).astype(np.float32)
        band = over(premult(rm, red), band)
        band = over(premult(sm, sky), band)
        self.band, self.band_y = band, top
        # hashtag
        hf = fonts.get("Montserrat-Black.ttf", 76)
        hm, _ = text_masks(ec["hashtag"], hf, pad=8)
        (hm,), _ = crop_to_content(hm, margin=2)
        self.hash = premult(to_np(hm), white)
        sf = fonts.get("Montserrat-SemiBold.ttf", 36)
        sm2, _ = text_masks(ec["sub"], sf, tracking=2, pad=6)
        (sm2,), _ = crop_to_content(sm2, margin=2)
        self.sub = premult(to_np(sm2), sky)
        self.hash_cy, self.sub_cy = 1420, 1500

    def poster_region(self, z):
        """Lukis poster pada skala z (1 = lebar 1000 px) dengan kedudukan subpiksel; kembali (img, x0, y0)."""
        P = self.poster
        s = self.pw * z / (P.width - 2 * self.ppad)       # skala sumber -> paparan
        half_w, half_h = P.width * s / 2, P.height * s / 2
        # bulatkan ke dalam supaya kotak sumber kekal di dalam imej (tepi = pad warna kertas sahaja)
        X0, Y0 = int(math.ceil(self.pcx - half_w)), int(math.ceil(self.pcy - half_h))
        X1, Y1 = int(math.floor(self.pcx + half_w)), int(math.floor(self.pcy + half_h))
        box = (max((X0 - self.pcx) / s + P.width / 2, 0.0), max((Y0 - self.pcy) / s + P.height / 2, 0.0),
               min((X1 - self.pcx) / s + P.width / 2, P.width), min((Y1 - self.pcy) / s + P.height / 2, P.height))
        im = P.resize((X1 - X0, Y1 - Y0), Image.LANCZOS, box=box)
        return np.asarray(im, dtype=np.float32) / 255.0, X0, Y0

    def render(self, t, total):
        """t = saat sejak kad bermula. Kembalikan frame float32 HxWx3."""
        frame = self.bg.copy()
        # poster: zum masuk dari 1.08 -> 1.0, kemudian 'push' perlahan hingga 1.03
        pin = ease_out_cubic(clamp01(t / 0.8))
        z = 1.08 - 0.08 * pin + 0.03 * clamp01((t - 0.8) / max(total - 0.8, 0.1))
        op = ease_out_cubic(clamp01((t - 0.05) / 0.45))
        img, x0, y0 = self.poster_region(z)
        # kilauan cahaya menyerong melintasi bahagian berwarna poster
        st = (t - 1.35) / 0.9
        if 0.0 < st < 1.0:
            h, w = img.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = (xx + 0.45 * yy) / (w + 0.45 * h)
            pos = -0.15 + 1.3 * ease_in_out_cubic(st)
            band = np.exp(-0.5 * ((d - pos) / 0.045) ** 2)
            col = 1.0 - np.clip((img.min(axis=2) - 0.80) / 0.15, 0, 1)   # hanya kawasan berwarna
            img = img + (1 - img) * (0.55 * band * col)[..., None]
        h, w = img.shape[:2]
        fe = 48.0                                         # pinggir lembut: tepi putih poster lebur ke latar
        my = np.clip((np.minimum(np.arange(h), h - 1 - np.arange(h)) + 0.5) / fe, 0, 1)
        mx = np.clip((np.minimum(np.arange(w), w - 1 - np.arange(w)) + 0.5) / fe, 0, 1)
        a = (np.minimum(my[:, None], mx[None, :]) ** 1.5 * op)[..., None].astype(np.float32)
        # pada zum 1.08 poster lebih lebar daripada frame (x0 < 0): potong kepada sempadan frame
        fx0, fy0 = max(x0, 0), max(y0, 0)
        fx1, fy1 = min(x0 + w, self.W), min(y0 + h, self.H)
        if fx0 < fx1 and fy0 < fy1:
            sl = (slice(fy0 - y0, fy1 - y0), slice(fx0 - x0, fx1 - x0))
            reg = frame[fy0:fy1, fx0:fx1]
            reg[...] = reg * (1 - a[sl]) + img[sl] * a[sl]
        # jalur navy naik dari bawah
        pb = ease_out_expo(clamp01((t - 0.15) / 0.65))
        blit(frame, self.band, 0, self.band_y + (1 - pb) * 700, 1.0)
        # hashtag
        for lay, cy, t0 in ((self.hash, self.hash_cy, 0.55), (self.sub, self.sub_cy, 0.72)):
            p = ease_out_cubic(clamp01((t - t0) / 0.5))
            h, w = lay.shape[:2]
            blit(frame, lay, self.W / 2 - w / 2, cy - h / 2 + 30 * (1 - p) + (1 - pb) * 700, p)
        return frame
