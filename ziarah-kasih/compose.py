#!/usr/bin/env python3
"""Susun video menegak 9:16 daripada senarai suntingan (edit.json).

Setiap segmen video dinyahkod dengan FFmpeg (rotasi auto, 30 fps tetap), muka yang
dilabel dikaburkan (elips per frame daripada blur_faces.py), warna dilaras sedikit,
kemudian disambung dengan larut silang, ditindih teks, dan dikod ke H.264 + muzik.

Guna:
  python3 compose.py edit.json FOLDER_SUMBER FOLDER_KERJA keluaran.mp4 [--audio muzik.wav]
         [--preview N]   # hanya render setiap N frame ke JPEG (semakan pantas)

FOLDER_KERJA mesti mengandungi ell_<id>.json (daripada blur_faces.py --dump).
"""
import argparse
import json
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from blur_faces import apply_blur, box_to_ellipse

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/"
ACCENT = (61, 182, 242)  # biru muda (warna Warisan), RGB
DEC_VF = "fps=30,scale=in_color_matrix=bt709:in_range=full:out_range=full,format=bgr24"


# ---------------------------------------------------------------- rupa warna
def _vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
    return (1 - 0.30 * r ** 2.4)[..., None]


VIG = _vignette()


def grade(img, sat=0.90, con=1.05, gain=1.0):
    x = img.astype(np.float32) * (gain / 255.0)
    y = x[..., 0:1] * 0.0722 + x[..., 1:2] * 0.7152 + x[..., 2:3] * 0.2126
    x = y + sat * (x - y)
    x = 0.5 + (x - 0.5) * con
    x *= VIG
    return np.clip(x, 0, 1)


# ---------------------------------------------------------------- segmen
class VideoSeg:
    def __init__(self, d, srcdir, workdir):
        self.path = os.path.join(srcdir, d["src"])
        self.f_in, self.f_out = d["in"], d["out"]
        self.hold = d.get("hold", 0)
        self.n = self.f_out - self.f_in + self.hold
        self.ell = {}
        if d.get("blur"):
            self.ell = json.load(open(os.path.join(workdir, f"ell_{d['blur']}.json")))
        self.zoom = d.get("zoom", 1.0)
        self.center = d.get("center", [W / 2, H / 2])
        self.g = d.get("grade", {})

    def frames(self):
        # PENTING: nyahkod dengan rantaian yang SAMA seperti detect_faces.py (fps=30 -> paip
        # rawvideo) dan langkau frame di sini. Jangan guna trim/select: dengan output rawvideo,
        # FFmpeg mengulang frame pertama untuk mengisi masa sebelum titik trim, lalu nombor
        # frame tidak lagi sepadan dengan elips kaburan.
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", self.path, "-vf", DEC_VF, "-f", "rawvideo",
                              "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        try:
            yield from self._read(p)
        finally:
            p.kill()
            p.wait()

    def _read(self, p):
        fs = W * H * 3
        last = None
        for _ in range(self.f_in):
            if len(p.stdout.read(fs)) < fs:
                raise SystemExit(f"{self.path}: video tamat sebelum frame {self.f_in}")
        for k in range(self.f_out - self.f_in):
            buf = p.stdout.read(fs)
            if len(buf) < fs:
                break
            img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
            apply_blur(img, self.ell.get(str(self.f_in + k), []))
            if self.zoom != 1.0:
                cx, cy = self.center
                M = np.float32([[self.zoom, 0, W / 2 - self.zoom * cx], [0, self.zoom, H / 2 - self.zoom * cy]])
                img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            last = grade(img, **self.g)
            yield last
        for _ in range(self.hold):
            yield last


def smooth(t):
    return t * t * (3 - 2 * t)


class PhotoSeg:
    """Foto pegun dengan gerakan Ken Burns perlahan."""

    def __init__(self, d, srcdir, workdir):
        img = cv2.imread(os.path.join(srcdir, d["photo"]))
        for b in d.get("blur_boxes", []):
            apply_blur(img, [box_to_ellipse(b, d.get("blur_scale", 1.15))])
        self.n = d["frames"]
        (c0x, c0y, z0), (c1x, c1y, z1) = d["kb"]
        self.base_w = d["base_w"]  # lebar tingkap pada zum 1.0 (piksel foto)
        self.k = 0.72
        self.img = cv2.resize(img, None, fx=self.k, fy=self.k, interpolation=cv2.INTER_AREA)
        self.path = [(c0x, c0y, z0), (c1x, c1y, z1)]
        self.g = d.get("grade", {})

    def frames(self):
        (ax, ay, az), (bx, by, bz) = self.path
        ih, iw = self.img.shape[:2]
        for i in range(self.n):
            t = smooth(i / max(1, self.n - 1))
            cx, cy, z = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
            ww = self.base_w / z * self.k  # lebar tingkap (piksel imej kecil)
            s = W / ww
            hh = H / s
            x0 = min(max(cx * self.k - ww / 2, 0), iw - ww)
            y0 = min(max(cy * self.k - hh / 2, 0), ih - hh)
            M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
            yield grade(cv2.warpAffine(self.img, M, (W, H), flags=cv2.INTER_CUBIC,
                                       borderMode=cv2.BORDER_REFLECT), **self.g)


class CardSeg:
    """Kad imej pegun (contoh: branding di hujung video) di atas latar sewarna, dengan zum
    perlahan. Tepi imej dilembutkan supaya bercantum dengan latar. Tiada gred warna supaya
    warna jenama kekal tepat."""

    def __init__(self, d, srcdir):
        img = cv2.imread(os.path.join(srcdir, d["card"]))
        if img is None:
            raise SystemExit(f"tidak dapat membaca {d['card']}")
        self.n = d["frames"]
        self.bg = np.array(d.get("bg", [255, 255, 255])[::-1], np.float32) / 255  # RGB -> BGR
        self.z0, self.z1 = d.get("zoom", [1.0, 1.03])
        self.zmax = max(self.z0, self.z1)
        self.cy = d.get("cy", H / 2)
        # [mula, panjang]: imej muncul perlahan di atas latar selepas larut silang tamat,
        # supaya kad tidak bertindih dengan syot sebelumnya ("dip" ke warna latar)
        self.reveal = d.get("reveal", [0, 0])
        k = d.get("width", W) * self.zmax / img.shape[1]  # saiz terbesar yang diperlukan
        self.img = cv2.resize(img, None, fx=k, fy=k,
                              interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).astype(np.float32) / 255
        h, w = self.img.shape[:2]
        fe = max(1.0, d.get("feather", 36) * self.zmax)
        rx = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / fe, 0, 1)
        ry = np.clip(np.minimum(np.arange(h), h - 1 - np.arange(h)) / fe, 0, 1)
        self.mask = (smooth(ry)[:, None] * smooth(rx)[None, :]).astype(np.float32)

    def frames(self):
        h, w = self.img.shape[:2]
        bgv = tuple(float(v) for v in self.bg)
        r0, r1 = self.reveal
        for i in range(self.n):
            a = smooth(min(1.0, max(0.0, (i - r0) / r1))) if r1 > 0 else float(i >= r0)
            z = self.z0 + (self.z1 - self.z0) * smooth(i / max(1, self.n - 1))
            r = z / self.zmax
            M = np.float32([[r, 0, W / 2 - r * w / 2], [0, r, self.cy - r * h / 2]])
            im = cv2.warpAffine(self.img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT,
                                borderValue=bgv)
            m = cv2.warpAffine(self.mask, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                               borderValue=0)[..., None] * a
            yield np.clip(self.bg * (1 - m) + im * m, 0, 1)


# ---------------------------------------------------------------- teks
def font(name, size):
    return ImageFont.truetype(FONT + name, size)


def tracked_width(text, f, tr):
    return sum(f.getlength(c) for c in text) + tr * (len(text) - 1)


def draw_tracked(d, x, y, text, f, fill, tr):
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += f.getlength(c) + tr


def fit(name, size, text, maxw, tr=0):
    while size > 10:
        f = font(name, size)
        if tracked_width(text, f, tr) <= maxw:
            return f
        size -= 2
    return font(name, size)


class Layer:
    """Lapisan RGBA (dipotong ke kawasan tidak lutsinar) untuk ditindih."""

    def __init__(self, rgba, shadow=True):
        if shadow:
            a = rgba.split()[3]
            sh = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
            sh.putalpha(a.point(lambda v: int(v * 0.55)))
            sh = sh.filter(ImageFilter.GaussianBlur(7))
            base = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
            base.alpha_composite(sh, (0, 3))
            base.alpha_composite(rgba)
            rgba = base
        arr = np.asarray(rgba).astype(np.float32) / 255.0
        ys, xs = np.where(arr[..., 3] > 0.002)
        self.y0, self.y1 = ys.min(), ys.max() + 1
        self.x0, self.x1 = xs.min(), xs.max() + 1
        a = arr[self.y0:self.y1, self.x0:self.x1]
        self.rgb = a[..., [2, 1, 0]]  # RGB -> BGR
        self.a = a[..., 3:4]


def new_canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def scrim(y_top=960, strength=0.78):
    g = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H, dtype=np.float32)
    a = np.clip((yy - y_top) / (H - y_top), 0, 1)
    a = smooth(a) * strength
    g[..., 3] = (a[:, None] * 255).astype(np.uint8)
    return Layer(Image.fromarray(g, "RGBA"), shadow=False)


ML = 84  # margin kiri
BOTTOM = 1490  # had bawah teks (zon selamat UI Reels/TikTok)


def title_layer(t):
    im = new_canvas()
    d = ImageDraw.Draw(im)
    f_k = font("Inter-SemiBold.otf", 30)
    f_t = fit("InterDisplay-Black.otf", 124, t["title"], W - 2 * ML, 2)
    f_s = fit("Inter-SemiBold.otf", 46, t["subtitle"], W - 2 * ML)
    hk, ht, hs = 30, f_t.size, 46
    y_s = BOTTOM - hs - 6
    y_t = y_s - 26 - ht
    y_k = y_t - 34 - hk
    draw_tracked(d, ML, y_k, t["kicker"], f_k, ACCENT + (255,), 6)
    draw_tracked(d, ML - 4, y_t, t["title"], f_t, (255, 255, 255, 255), 2)
    d.rectangle([ML, y_s - 14, ML + 120, y_s - 9], fill=ACCENT + (255,))
    d.text((ML, y_s + 4), t["subtitle"], font=f_s, fill=(255, 255, 255, 240))
    return Layer(im)


def lower_layer(t):
    im = new_canvas()
    d = ImageDraw.Draw(im)
    f1 = fit("Inter-Bold.otf", 52, t["name"], W - ML - 140)
    f2 = font("Inter-Regular.otf", 37)
    lines = t["lines"]
    bottom = t.get("bottom", BOTTOM)
    h = f1.size + 18 + len(lines) * 50
    y = bottom - h
    x = ML + 30
    d.rectangle([ML, y + 6, ML + 6, bottom - 4], fill=ACCENT + (255,))
    d.text((x, y), t["name"], font=f1, fill=(255, 255, 255, 255))
    y += f1.size + 22
    for ln in lines:
        d.text((x, y), ln, font=f2, fill=(255, 255, 255, 235))
        y += 50
    return Layer(im)


def caption_layer(t):
    im = new_canvas()
    d = ImageDraw.Draw(im)
    f = font("Inter-Medium.otf", 44)
    lines = t["lines"]
    bottom = t.get("bottom", BOTTOM)
    h = len(lines) * 60
    y = bottom - h
    d.rectangle([ML, y + 8, ML + 6, bottom - 10], fill=ACCENT + (255,))
    for ln in lines:
        d.text((ML + 30, y), ln, font=f, fill=(255, 255, 255, 250))
        y += 60
    return Layer(im)


def closing_layer(t):
    im = new_canvas()
    d = ImageDraw.Draw(im)
    f_h = font("InterDisplay-SemiBold.otf", 92)
    f_b = font("Inter-Regular.otf", 42)
    f_n = font("Inter-SemiBold.otf", 36)
    f_r = font("Inter-Regular.otf", 30)
    y = t.get("y", 700)

    def center(text, f, y, fill, tr=0):
        w = tracked_width(text, f, tr)
        if tr:
            draw_tracked(d, (W - w) / 2, y, text, f, fill, tr)
        else:
            d.text(((W - w) / 2, y), text, font=f, fill=fill)

    center(t["head"], f_h, y, (255, 255, 255, 255))
    y += f_h.size + 34
    d.rectangle([W / 2 - 50, y, W / 2 + 50, y + 4], fill=ACCENT + (255,))
    y += 40
    for ln in t["lines"]:
        center(ln, f_b, y, (255, 255, 255, 240))
        y += 58
    y += 44
    if t.get("sign"):
        # baris tandatangan ("Ikhlas daripada,") supaya jelas mesej ini DARIPADA
        # beliau, bukan label kepada gambar mendiang di latar
        center(t["sign"], font("Inter-Italic.otf", 30), y, (255, 255, 255, 200))
        y += 44
    center(t["name"], f_n, y, ACCENT + (255,))
    y += 50
    for ln in t.get("roles", []):
        center(ln, f_r, y, (255, 255, 255, 215))
        y += 42
    return Layer(im)


BUILDERS = {"title": title_layer, "lower": lower_layer, "caption": caption_layer, "closing": closing_layer}


def composite(frame, layer, alpha, dy=0):
    if alpha <= 0:
        return
    y0, y1 = layer.y0 + dy, layer.y1 + dy
    x0, x1 = layer.x0, layer.x1
    ys, ye = max(0, y0), min(H, y1)
    if ye <= ys:
        return
    a = layer.a[ys - y0:ye - y0] * alpha
    roi = frame[ys:ye, x0:x1]
    roi *= 1 - a
    roi += layer.rgb[ys - y0:ye - y0] * a


# ---------------------------------------------------------------- utama
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit")
    ap.add_argument("srcdir")
    ap.add_argument("workdir")
    ap.add_argument("out")
    ap.add_argument("--audio")
    ap.add_argument("--preview", type=int, default=0)
    ap.add_argument("--crf", type=int, default=17)
    a = ap.parse_args()
    E = json.load(open(a.edit))
    xf = E.get("xfade", 15)
    segs = [PhotoSeg(d, a.srcdir, a.workdir) if "photo" in d else CardSeg(d, a.srcdir) if "card" in d
            else VideoSeg(d, a.srcdir, a.workdir) for d in E["segments"]]
    # panjang larut silang KE DALAM segmen i ("xfade" pada segmen itu, lalai: global)
    xfs = [0] + [E["segments"][i].get("xfade", xf) for i in range(1, len(segs))]
    starts, t = [], 0
    for i, s in enumerate(segs):
        starts.append(t)
        t += s.n - (xfs[i + 1] if i < len(segs) - 1 else 0)
    total = t
    print(f"jumlah {total} frame = {total / FPS:.2f} s")
    for i, s in enumerate(segs):
        print(f"  segmen {i}: mula {starts[i] / FPS:6.2f} s, {s.n} frame")

    texts = []
    for td in E["texts"]:
        s0 = starts[td["seg"]] + td.get("from", 0)
        s1 = starts[td.get("seg_end", td["seg"])] + td["to"]
        layer = BUILDERS[td["type"]](td)
        texts.append((s0, s1, layer, td))
    sc = scrim()
    fade_in = E.get("fade_in", 12)
    fade_out = E.get("fade_out", 36)

    if a.preview:
        os.makedirs(a.out, exist_ok=True)
        enc = None
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-"]
        if a.audio:
            cmd += ["-i", a.audio]
        cmd += ["-map", "0:v"] + (["-map", "1:a"] if a.audio else [])
        cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-profile:v", "high",
                "-tune", "film", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-color_range", "tv"]
        if a.audio:
            # apad: audio yang lebih pendek sedikit tidak boleh memotong frame video terakhir
            cmd += ["-af", "apad", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
        cmd += ["-movflags", "+faststart", "-metadata", f"title={E.get('title', '')}", a.out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    gens, last = {}, {}
    for f in range(total):
        layers = []
        for i, s in enumerate(segs):
            if starts[i] <= f < starts[i] + s.n:
                if i not in gens:
                    gens[i] = s.frames()
                try:
                    last[i] = next(gens[i])
                except StopIteration:  # sumber lebih pendek: ulang frame terakhir
                    print(f"amaran: segmen {i} kehabisan frame pada {f}")
                layers.append((i, last[i]))
            elif i in gens and f >= starts[i] + s.n:
                gens.pop(i).close()
                last.pop(i, None)
        if len(layers) == 1:
            frame = layers[0][1].copy()
        else:
            (i0, A), (i1, B) = layers[0], layers[1]
            w = smooth((f - starts[i1] + 1) / (xfs[i1] + 1))
            frame = A * (1 - w) + B * w
        # teks
        for s0, s1, layer, td in texts:
            if s0 <= f < s1:
                fi, fo = td.get("fade", 14), td.get("fade", 14)
                al = min(1.0, (f - s0 + 1) / fi, (s1 - f) / fo)
                al = smooth(max(0.0, min(1.0, al)))
                if td["type"] == "closing":
                    frame *= 1 - 0.58 * al
                else:
                    composite(frame, sc, al)
                rise = int(round((1 - smooth(min(1.0, (f - s0 + 1) / fi))) * 26))
                composite(frame, layer, al, dy=rise)
        # pudar masuk/keluar
        if f < fade_in:
            frame *= smooth((f + 1) / (fade_in + 1))
        if f >= total - fade_out:
            frame *= smooth((total - f) / (fade_out + 1))
        out8 = (np.clip(frame, 0, 1) * 255 + np.random.uniform(0, 1, frame.shape[:2])[..., None]).astype(np.uint8)
        if a.preview:
            if f % a.preview == 0:
                cv2.imwrite(os.path.join(a.out, f"f{f:05d}.jpg"), out8, [cv2.IMWRITE_JPEG_QUALITY, 90])
        else:
            enc.stdin.write(out8.tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{total}", flush=True)
    if enc:
        enc.stdin.close()
        enc.wait()


if __name__ == "__main__":
    main()
