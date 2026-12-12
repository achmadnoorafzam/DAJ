#!/usr/bin/env python3
"""Penyusun video cerita 9:16 (1080x1920) daripada gambar + klip telefon.

Ciri:
  * Skrin penuh tanpa bingkai/border: 1 gambar potret, ATAU 2 gambar landskap
    disusun atas-bawah (setiap satu 1080x960), ATAU klip video 9:16.
  * Gerakan "Ken Burns" perlahan pada gambar (zoom/pan halus, sub-piksel).
  * Peralihan larut-silang (crossfade) di sempadan babak, jatuh tepat pada rentak muzik.
  * Teks elegan (fon OFL) dengan bayang lembut, muncul/hilang perlahan.
  * Audio: muzik latar + bunyi suasana klip (perlahan) + audio "live" pilihan
    (contohnya nyanyian), dinormalkan ke -14 LUFS.

Guna:
    python3 render.py storyboard.json keluaran.mp4                       # render penuh
    python3 render.py storyboard.json x.mp4 --preview sheet.jpg --stills dir/   # pratonton
    python3 render.py storyboard.json baru.mp4 --reuse-video lama.mp4    # tukar audio sahaja
    pilihan lain: --crf N, --no-audio, --from I --to J (julat babak)

Format storyboard: lihat contoh_storyboard.json.
"""
import argparse
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
SR = 48000


# ------------------------------------------------------------------ util

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_io(x):
    """Ease in-out yang lebih lembut (cosine) untuk gerakan kamera."""
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def load_upright(path, rotate=0):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im).convert("RGB")
    if rotate:
        im = im.rotate(rotate, expand=True)       # darjah, lawan arah jam
    return im


# ------------------------------------------------------------------ gambar (Ken Burns)

class PhotoSlot:
    """Satu gambar yang memenuhi kawasan (w x h) dengan zoom/pan perlahan."""

    def __init__(self, spec, w, h, cache):
        self.w, self.h = w, h
        key = (spec["src"], spec.get("rotate", 0))
        if key not in cache:
            cache[key] = load_upright(spec["src"], spec.get("rotate", 0))
        im = cache[key]
        iw, ih = im.size
        a_slot = w / h
        if iw / ih > a_slot:
            bw, bh = ih * a_slot, ih
        else:
            bw, bh = iw, iw / a_slot
        self.base = (bw, bh)
        self.iw, self.ih = iw, ih
        kb = spec.get("kb", {})
        self.z0 = kb.get("z0", 1.0)
        self.z1 = kb.get("z1", 1.06)
        self.c0 = (kb.get("cx0", kb.get("cx", 0.5)), kb.get("cy0", kb.get("cy", 0.5)))
        self.c1 = (kb.get("cx1", kb.get("cx", self.c0[0])), kb.get("cy1", kb.get("cy", self.c0[1])))
        # pra-skala supaya crop terbesar dipetakan ~1:1 ke output (tiada aliasing / shimmer)
        zmin = min(self.z0, self.z1)
        s = min(1.0, w / (bw / zmin))
        self.s = s
        small = im.resize((max(1, round(iw * s)), max(1, round(ih * s))), Image.LANCZOS)
        self.src = np.asarray(small, dtype=np.uint8)
        g = spec.get("grade")
        if g:
            self.src = grade(self.src, g)

    def rect(self, u):
        e = ease_io(u)
        z = self.z0 + (self.z1 - self.z0) * e
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * e
        cy = self.c0[1] + (self.c1[1] - self.c0[1]) * e
        cw, ch = self.base[0] / z, self.base[1] / z
        x0 = min(max(cx * self.iw - cw / 2, 0), self.iw - cw)
        y0 = min(max(cy * self.ih - ch / 2, 0), self.ih - ch)
        return x0, y0, cw, ch

    def frame(self, u):
        x0, y0, cw, ch = self.rect(u)
        s = self.s
        sx = self.w / (cw * s)
        sy = self.h / (ch * s)
        M = np.array([[sx, 0, -x0 * s * sx], [0, sy, -y0 * s * sy]], dtype=np.float64)
        interp = cv2.INTER_CUBIC if sx >= 1 else cv2.INTER_LINEAR
        return cv2.warpAffine(self.src, M, (self.w, self.h), flags=interp, borderMode=cv2.BORDER_REFLECT)


def grade(rgb, g):
    """Gred warna ringan: g = {"warm":0.03,"contrast":0.05,"sat":0.05,"lift":0.0,"gain":1.0}"""
    x = rgb.astype(np.float32) / 255.0
    gain = g.get("gain", 1.0)
    x = x * gain
    c = g.get("contrast", 0.0)
    if c:
        x = (x - 0.5) * (1 + c) + 0.5
    sat = g.get("sat", 0.0)
    if sat:
        lum = (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
        x = lum + (x - lum) * (1 + sat)
    warm = g.get("warm", 0.0)
    if warm:
        x = x * np.array([1 + warm, 1 + warm * 0.3, 1 - warm], np.float32)
    lift = g.get("lift", 0.0)
    if lift:
        x = x * (1 - lift) + lift
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ klip video

class ClipReader:
    """Baca bingkai klip secara berurutan melalui FFmpeg (RGB, BT.709 -> sRGB)."""

    def __init__(self, spec, t_start, n_frames, fps):
        self.spec = spec
        self.fps = fps
        self.n = n_frames
        self.t_start = max(0.0, t_start)
        self.pad_front = int(round(max(0.0, -t_start) * fps))
        vf = []
        if spec.get("crop"):
            x, y, w, h = spec["crop"]
            vf.append(f"crop={w}:{h}:{x}:{y}")
        vf.append(f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709:in_range=tv")
        if spec.get("sharpen"):
            vf.append(f"unsharp=5:5:{spec['sharpen']}:5:5:0")
        vf.append(f"fps={fps}")
        vf.append("format=rgb24")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.t_start:.3f}", "-i", spec["src"],
               "-t", f"{n_frames / fps + 1.0:.3f}", "-vf", ",".join(vf), "-f", "rawvideo", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 4)
        self.idx = 0
        self.last = None
        self.g = spec.get("grade")

    def _pull(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            if self.g:
                fr = grade(fr, self.g)
            self.last = fr
        elif self.last is None:
            self.last = np.zeros((H, W, 3), np.uint8)

    def read(self):
        # bingkai sebelum t=0 klip: ulang bingkai pertama (tanpa menggunakannya)
        if self.idx < self.pad_front:
            if self.last is None:
                self._pull()
                self._held = True
            self.idx += 1
            return self.last
        if getattr(self, "_held", False):
            self._held = False
        else:
            self._pull()
        self.idx += 1
        return self.last

    def close(self):
        try:
            self.p.stdout.close()
            self.p.kill()
            self.p.wait()
        except Exception:
            pass


# ------------------------------------------------------------------ teks

class Typo:
    def __init__(self, fonts):
        self.fonts = fonts
        self.cache = {}

    def font(self, name, size):
        k = (name, size)
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(self.fonts[name], size)
        return self.cache[k]


STYLES = {
    # nama fon, saiz, warna, jarak huruf (em), huruf besar, tinggi baris (x saiz)
    "label":  ("serif_semibold", 34, (238, 222, 192), 0.24, True, 1.5),
    "title":  ("serif_semibold", 66, (255, 250, 242), 0.02, False, 1.25),
    "story":  ("serif_italic", 64, (255, 250, 242), 0.0, False, 1.22),
    "script": ("script", 132, (247, 228, 186), 0.0, False, 1.05),
    "small":  ("serif_medium", 36, (242, 234, 222), 0.08, False, 1.45),
}


def draw_tracked(draw, xy, text, font, fill, tracking_px):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking_px


def text_width(text, font, tracking_px):
    if tracking_px == 0:
        return font.getlength(text)
    return sum(font.getlength(c) for c in text) + tracking_px * (len(text) - 1)


def render_caption(typo, cap):
    """Kembalikan senarai lapisan baris: (RGBA np.array, y_atas, x_kiri)."""
    layers = []
    lines = cap["lines"]
    heights = []
    rendered = []
    for ln in lines:
        style = STYLES[ln.get("style", "story")]
        fname, size, color, track, upper, lh = style
        size = ln.get("size", size)
        font = typo.font(fname, size)
        text = ln["text"].upper() if upper else ln["text"]
        tpx = track * size
        tw = text_width(text, font, tpx)
        asc, desc = font.getmetrics()
        pad = int(size * 0.9) + 24
        img = Image.new("RGBA", (int(tw) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        col = tuple(ln.get("color", color))
        if tpx:
            draw_tracked(d, (pad, pad), text, font, col + (255,), tpx)
        else:
            d.text((pad, pad), text, font=font, fill=col + (255,))
        # bayang lembut: lapisan hitam kabur (tanpa kotak/bingkai)
        a = img.split()[3]
        cloud = cap.get("cloud", 0.42)
        c0 = np.asarray(a.filter(ImageFilter.GaussianBlur(size * 0.35)), np.float32)
        c0 = Image.fromarray(np.clip(c0 * 4.0, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * 0.35))
        sh1 = a.filter(ImageFilter.GaussianBlur(max(6, size * 0.16)))
        sh2 = a.filter(ImageFilter.GaussianBlur(max(2, size * 0.05)))
        sh = np.asarray(c0, np.float32) * cloud
        sh = 255 - (255 - sh) * (1 - np.asarray(sh1, np.float32) * 0.85 / 255)
        sh = 255 - (255 - sh) * (1 - np.asarray(sh2, np.float32) * 0.6 / 255)
        sh = Image.fromarray(np.clip(sh, 0, 255).astype(np.uint8))
        shadow = Image.new("RGBA", img.size, (12, 8, 4, 0))
        shadow.putalpha(sh)
        out = Image.alpha_composite(shadow, img)
        rendered.append((np.asarray(out, np.float32) / 255.0, pad))
        heights.append(size * lh)
    total = sum(heights)
    y = cap.get("y", 1300) - total / 2
    # 'scrim': gelap lembut berbentuk elips Gaussian di belakang teks (tiada tepi/kotak)
    scrim = None
    sa = cap.get("scrim", 0.25)
    if sa > 0:
        bw = max(a.shape[1] - 2 * p for a, p in rendered)
        sx, sy = 0.62 * bw, 0.85 * total + 30
        yc = cap.get("y", 1300)
        y0 = int(max(0, yc - 3 * sy))
        y1 = int(min(H, yc + 3 * sy))
        yy = np.arange(y0, y1, dtype=np.float32)[:, None]
        xx = np.arange(W, dtype=np.float32)[None, :]
        m = np.exp(-0.5 * (((xx - W / 2) / sx) ** 2 + ((yy - yc) / sy) ** 2))
        scrim = (y0, (m * sa)[..., None].astype(np.float32))
    for (arr, pad), hgt, ln in zip(rendered, heights, lines):
        h_img, w_img = arr.shape[:2]
        x = (W - w_img) / 2 + ln.get("dx", 0)
        yy = y + (hgt - (h_img - 2 * pad)) / 2 - pad + ln.get("dy", 0)
        layers.append((arr, int(round(yy)), int(round(x))))
        y += hgt
    return layers, scrim


def blend_layer(frame_f, arr, y, x, alpha_mul, dy=0):
    h, w = arr.shape[:2]
    y += dy
    y0, x0 = max(0, y), max(0, x)
    y1, x1 = min(H, y + h), min(W, x + w)
    if y1 <= y0 or x1 <= x0:
        return
    a = arr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = a[..., 3:4] * alpha_mul
    frame_f[y0:y1, x0:x1] = frame_f[y0:y1, x0:x1] * (1 - al) + a[..., :3] * 255.0 * al


# ------------------------------------------------------------------ babak

class Scene:
    def __init__(self, spec, start, dur, fps, cache, typo):
        self.spec = spec
        self.start = start
        self.dur = dur
        self.fps = fps
        self.kind = spec["type"]
        self.tin = spec.get("_tin", 0.5)     # tempoh peralihan masuk
        self.tout = spec.get("_tout", 0.5)   # tempoh peralihan keluar
        self.vis0 = start - self.tin / 2
        self.vis1 = start + dur + self.tout / 2
        self.reader = None
        self.cache = cache
        self.slots = None
        self.caps = []
        for cap in spec.get("captions", []):
            self.caps.append((cap, render_caption(typo, cap)))

    def _ensure(self):
        if self.kind in ("photo", "stack") and self.slots is None:
            if self.kind == "photo":
                self.slots = [(PhotoSlot(self.spec, W, H, self.cache), 0)]
            else:
                self.slots = [(PhotoSlot(self.spec["top"], W, H // 2, self.cache), 0),
                              (PhotoSlot(self.spec["bottom"], W, H // 2, self.cache), H // 2)]
        if self.kind in ("clip", "freeze") and self.reader is None:
            n = int(math.ceil((self.vis1 - self.vis0) * self.fps)) + 2
            sp = dict(self.spec)
            if self.kind == "freeze":
                t0 = sp["at"]
                self.reader = ClipReader(sp, t0, 1, self.fps)
                self.freeze_frame = self.reader.read().copy()
                self.reader.close()
                k = sp.get("blur", 0)
                fr = self.freeze_frame
                if k:
                    fr = cv2.GaussianBlur(fr, (0, 0), k)
                if sp.get("grade"):
                    fr = grade(fr, sp["grade"])
                self.freeze_frame = fr
            else:
                t0 = sp["in"] - self.tin / 2
                self.reader = ClipReader(sp, t0, n, self.fps)

    def frame(self, t):
        self._ensure()
        u = (t - self.vis0) / max(1e-6, self.vis1 - self.vis0)
        if self.kind in ("photo", "stack"):
            out = np.empty((H, W, 3), np.uint8)
            for slot, y in self.slots:
                out[y:y + slot.h] = slot.frame(u)
            return out
        if self.kind == "freeze":
            z = 1.0 + self.spec.get("zoom", 0.06) * ease_io(u)
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            return cv2.warpAffine(self.freeze_frame, M, (W, H), flags=cv2.INTER_LINEAR,
                                  borderMode=cv2.BORDER_REFLECT)
        return self.reader.read()

    def overlay_captions(self, frame_f, t):
        lt = t - self.start
        for cap, (layers, scrim) in self.caps:
            t0 = cap.get("t0", 0.5)
            t1 = cap.get("t1", self.dur - 0.3)
            fin, fout = cap.get("fade_in", 0.7), cap.get("fade_out", 0.6)
            stagger = cap.get("stagger", 0.28)
            if scrim is not None and t0 - 0.2 <= lt <= t1 + fout + 0.3:
                k = ease((lt - (t0 - 0.2)) / (fin + 0.3)) * (1 - ease((lt - t1) / (fout + 0.3)) if lt > t1 else 1.0)
                if k > 0.003:
                    y0, m = scrim
                    frame_f[y0:y0 + m.shape[0]] *= 1 - m * k
            for i, (arr, y, x) in enumerate(layers):
                s0 = t0 + i * stagger
                if lt < s0 or lt > t1 + fout:
                    continue
                a_in = ease((lt - s0) / fin)
                a_out = 1 - ease((lt - t1) / fout) if lt > t1 else 1.0
                al = a_in * a_out
                if al <= 0.003:
                    continue
                dy = int(round((1 - a_in) * 16))
                blend_layer(frame_f, arr, y, x, al, dy)

    def close(self):
        if self.reader is not None and self.kind == "clip":
            self.reader.close()
        self.reader = None
        self.slots = None


# ------------------------------------------------------------------ garis masa

def build_timeline(sb):
    bpm = sb.get("bpm", 72)
    beat = 60.0 / bpm
    t = 0.0
    scenes = sb["scenes"]
    default_tr = sb.get("transition", 0.5)
    for i, sc in enumerate(scenes):
        dur = sc["dur"] if "dur" in sc else sc["beats"] * beat
        sc["_start"] = t
        sc["_dur"] = dur
        sc["_tin"] = 0.0 if i == 0 else scenes[i - 1].get("trans", default_tr)
        sc["_tout"] = 0.0 if i == len(scenes) - 1 else sc.get("trans", default_tr)
        t += dur
    return t


# ------------------------------------------------------------------ audio

def ff_audio(src, t0, dur, filters=None):
    """Ambil segmen audio sebagai float32 stereo 48 kHz."""
    af = ["aresample=48000"]
    if filters:
        af = filters + af
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.3f}", "-t", f"{dur:.3f}", "-i", src,
           "-af", ",".join(af), "-ac", "2", "-f", "f32le", "-"]
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy()
    if t0 < 0:
        x = np.concatenate([np.zeros((2, int(-t0 * SR)), np.float32), x], axis=1)
    return x


def lufs(x):
    try:
        import pyloudnorm as pyln
        m = pyln.Meter(SR)
        v = m.integrated_loudness(x.T.astype(np.float64))
        return v if np.isfinite(v) else -70.0
    except ImportError:
        r = np.sqrt(np.mean(x ** 2) + 1e-12)
        return 20 * np.log10(r) - 0.7


def place(mix, x, t, gain=1.0, fade_in=0.0, fade_out=0.0):
    x = x.copy()
    n = x.shape[1]
    if fade_in > 0:
        k = min(n, int(fade_in * SR))
        x[:, :k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    if fade_out > 0:
        k = min(n, int(fade_out * SR))
        x[:, n - k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    i = int(round(t * SR))
    if i < 0:
        x = x[:, -i:]
        i = 0
    m = min(x.shape[1], mix.shape[1] - i)
    if m > 0:
        mix[:, i:i + m] += x[:, :m] * gain


def read_wav(path):
    import wave
    with wave.open(path) as w:
        assert w.getframerate() == SR
        n = w.getnframes()
        ch = w.getnchannels()
        d = np.frombuffer(w.readframes(n), "<i2").astype(np.float32) / 32768
    return d.reshape(-1, ch).T


def build_audio(sb, total, out_wav):
    A = sb.get("audio", {})
    mix = np.zeros((2, int((total + 1) * SR)), np.float32)
    # 1) muzik
    for m in A.get("music", []):
        x = read_wav(m["file"])
        if "end" in m:                       # potong muzik pada masa 'end' (saat garis masa)
            x = x[:, :max(1, int((m["end"] - m["start"]) * SR))]
        L = lufs(x)
        g = 10 ** ((m.get("lufs", -17) - L) / 20)
        place(mix, x, m["start"], g, m.get("fade_in", 0), m.get("fade_out", 0))
    # 2) bunyi suasana / live daripada klip
    amb_lufs = A.get("ambient_lufs", -36)
    for sc in sb["scenes"]:
        if sc["type"] != "clip":
            continue
        mode = sc.get("audio", "ambient")
        if mode == "none":
            continue
        tin, tout = sc["_tin"], sc["_tout"]
        t0 = sc["in"] - tin / 2
        dur = sc["_dur"] + tin / 2 + tout / 2
        lead = sc.get("audio_lead", 0.0) if mode == "live" else 0.0   # J-cut: audio mendahului gambar
        t0 -= lead
        dur += lead
        if mode == "live":
            flt = A.get("live_filters", ["highpass=f=110", "equalizer=f=250:t=q:w=1:g=-4",
                                          "equalizer=f=3200:t=q:w=1.2:g=3",
                                          "acompressor=threshold=-20dB:ratio=3:attack=8:release=180:makeup=2"])
            x = ff_audio(sc["src"], t0, dur, flt)
            g = 10 ** ((sc.get("lufs", -16.5) - lufs(x)) / 20)
            place(mix, x, sc["_start"] - tin / 2 - lead, g, max(0.3, tin + lead), max(0.6, tout + 0.3))
        else:
            x = ff_audio(sc["src"], t0, dur, ["highpass=f=140", "lowpass=f=9000"])
            g = 10 ** ((sc.get("lufs", amb_lufs) - lufs(x)) / 20)
            place(mix, x, sc["_start"] - tin / 2, g, max(0.3, tin), max(0.3, tout))
    mix = mix[:, :int(total * SR)]
    fo = A.get("fade_out", 1.5)
    k = int(fo * SR)
    mix[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    raw = os.path.splitext(out_wav)[0] + "_raw.wav"
    write_wav(raw, mix)
    # loudness akhir: EBU R128 dua laluan -> -14 LUFS, puncak -1.5 dBTP
    target = A.get("target_lufs", -14)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af",
                        f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       stderr=subprocess.PIPE, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={js['input_i']}:"
                    f"measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
                    f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
                    "aresample=48000", "-c:a", "pcm_s16le", out_wav], check=True)
    return out_wav


def write_wav(path, x):
    import wave
    y = np.clip(x.T, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ utama

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("out")
    ap.add_argument("--preview", help="hanya buat lembaran pratonton (bingkai tengah setiap babak)")
    ap.add_argument("--stills", help="folder: simpan bingkai pratonton saiz penuh setiap babak")
    ap.add_argument("--at", type=float, default=0.6, help="kedudukan bingkai pratonton dalam babak (0-1)")
    ap.add_argument("--from", dest="s_from", type=int, default=0)
    ap.add_argument("--to", dest="s_to", type=int, default=None)
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--reuse-video", help="guna semula aliran video MP4 sedia ada; bina audio baharu sahaja")
    args = ap.parse_args()

    with open(args.storyboard) as f:
        sb = json.load(f)
    fps = sb.get("fps", 30)
    total = build_timeline(sb)
    typo = Typo(sb["fonts"])
    cache = {}
    scenes = [Scene(sc, sc["_start"], sc["_dur"], fps, cache, typo) for sc in sb["scenes"]]
    print(f"{len(scenes)} babak, jumlah {total:.2f} s", file=sys.stderr)
    for i, s in enumerate(scenes):
        print(f"  S{i + 1:02d} {s.kind:6s} {s.start:7.2f} -> {s.start + s.dur:7.2f}  ({s.dur:.2f}s)", file=sys.stderr)

    if args.preview:
        tiles = []
        for i, s in enumerate(scenes):
            t = s.start + min(s.dur * args.at, max(1.6, s.dur - 1.0))
            if s.kind == "clip":
                s._ensure()
                for _ in range(int((t - s.vis0) * fps)):
                    s.reader.read()
            fr = s.frame(t).astype(np.float32)
            s.overlay_captions(fr, t)
            full = Image.fromarray((fr + 0.5).clip(0, 255).astype(np.uint8))
            if args.stills:
                os.makedirs(args.stills, exist_ok=True)
                full.save(os.path.join(args.stills, f"S{i + 1:02d}.jpg"), quality=90)
            tiles.append(full.resize((270, 480), Image.LANCZOS))
            s.close()
        cols = 7
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 270, rows * 480), "black")
        d = ImageDraw.Draw(sheet)
        for i, tl in enumerate(tiles):
            sheet.paste(tl, ((i % cols) * 270, (i // cols) * 480))
            d.text(((i % cols) * 270 + 6, (i // cols) * 480 + 4), f"S{i + 1}", fill=(255, 255, 0))
        sheet.save(args.preview, quality=88)
        print("pratonton:", args.preview, file=sys.stderr)
        return

    i0 = args.s_from
    i1 = len(scenes) if args.s_to is None else args.s_to
    t_begin = scenes[i0].start if i0 > 0 else 0.0
    t_end = scenes[i1 - 1].start + scenes[i1 - 1].dur
    n_frames = int(round((t_end - t_begin) * fps))

    audio = None
    if not args.no_audio:
        tmpd = os.path.dirname(os.path.abspath(args.out))
        audio = build_audio(sb, total, os.path.join(tmpd, os.path.splitext(os.path.basename(args.out))[0] + "_audio.wav"))

    if args.reuse_video:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.reuse_video, "-i", audio,
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart",
                        "-metadata", f"title={sb.get('title', 'Video cerita')}", args.out], check=True)
        print("siap (audio baharu):", args.out, file=sys.stderr)
        return

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-ss", f"{t_begin:.3f}", "-t", f"{t_end - t_begin:.3f}", "-i", audio]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf), "-profile:v", "high",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-g", str(fps * 2), "-bf", "2"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-movflags", "+faststart", "-metadata", f"title={sb.get('title', 'Video cerita')}", args.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    fade_end = sb.get("fade_to_black", 1.2)
    active = set()
    for fi in range(n_frames):
        t = t_begin + (fi + 0.5) / fps
        vis = [s for s in scenes[i0:i1] if s.vis0 <= t < s.vis1]
        for s in list(active):
            if s not in vis and t >= s.vis1:
                s.close()
                active.discard(s)
        for s in vis:
            active.add(s)
        if len(vis) == 1:
            frame = vis[0].frame(t).astype(np.float32)
            vis[0].overlay_captions(frame, t)
        else:
            a, b = vis[0], vis[1]
            fa = a.frame(t).astype(np.float32)
            fb = b.frame(t).astype(np.float32)
            a.overlay_captions(fa, t)
            b.overlay_captions(fb, t)
            w = ease((t - b.vis0) / max(1e-6, a.vis1 - b.vis0))
            frame = fa * (1 - w) + fb * w
        if fade_end and t > total - fade_end:
            frame *= max(0.0, (total - t) / fade_end) ** 1.2
        if sb.get("fade_from_black", 0.6) and t < sb.get("fade_from_black", 0.6):
            frame *= ease(t / sb.get("fade_from_black", 0.6))
        enc.stdin.write(np.clip(frame + 0.5, 0, 255).astype(np.uint8).tobytes())
        if fi % 150 == 0:
            print(f"  bingkai {fi}/{n_frames}  t={t:6.2f}s", file=sys.stderr)
    enc.stdin.close()
    enc.wait()
    for s in active:
        s.close()
    print("siap:", args.out, file=sys.stderr)


if __name__ == "__main__":
    main()
