#!/usr/bin/env python3
"""Peringkat B: susun syot + peralihan + grafik -> video akhir 1080x1920 (atau gambar pratonton).

usage:
  compose.py CONFIG.json WORKDIR POSTER.jpg OUT.mp4 [--audio MIX.wav]
  compose.py CONFIG.json WORKDIR POSTER.jpg OUTDIR --stills 0.5,4.2,... [--safezones]

- setiap syot dibaca daripada WORKDIR/shots/<id>.mkv (hasil shots.py), dibesarkan ke 1080x1920
  dengan Lanczos + Contrast Adaptive Sharpening, kemudian diproses dalam float32 (16-bit)
- peralihan: flash, dissolve, whip (kabur gerakan), whiteout ke kad penutup
- grafik: tajuk pembuka, kapsyen 'lower third', kad penutup dengan poster
- privasi: muka yang dijejak (cfg["face_blur"], dijana oleh facetrack.py) dikaburkan pada setiap
  frame syot sebelum peralihan, jadi frame dissolve/whip juga terlindung
- encode akhir: H.264 High 8-bit 4:2:0 BT.709 (dither sekali sahaja di hujung), +faststart
"""
import json, os, subprocess, sys, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgops  # noqa: E402
import gfx  # noqa: E402

argv = sys.argv[1:]
flags = {}
pos = []
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--stills":
        flags["stills"] = [float(x) for x in argv[i + 1].split(",")]
        i += 2
    elif a == "--audio":
        flags["audio"] = argv[i + 1]
        i += 2
    elif a == "--safezones":
        flags["safezones"] = True
        i += 1
    else:
        pos.append(a)
        i += 1
cfg_path, work, poster, out = pos
cfg = json.load(open(cfg_path))
W, H, FPS = cfg["width"], cfg["height"], cfg["fps"]
BEAT = 60.0 / cfg["bpm"]
FPB = int(round(BEAT * FPS))
GR = cfg["grade"]
pal = {k: gfx.rgb(v) for k, v in cfg["palette"].items()}
fonts = gfx.Fonts(os.path.join(HERE, "fonts"))

shots = cfg["shots"]
ids = [s["id"] for s in shots]
K = len(shots)
metas = [json.load(open(f"{work}/shots/{sid}.json")) for sid in ids]
starts = [0]
for s in shots:
    starts.append(starts[-1] + s["beats"] * FPB)
END = starts[-1]
TOTAL = END + cfg["endcard_beats"] * FPB
trans = {t["after"]: t for t in cfg["transitions"]}

# jejak kabur muka: {indeks syot: [array [t, cx, cy, rx, ry], ...]} (t = saat dari potongan masuk syot);
# kunci fail "syot" atau "syot:label" (lebih daripada seorang dalam syot yang sama)
BLUR = {}
if cfg.get("face_blur"):
    with open(os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg["face_blur"])) as fh:
        for key, tr in json.load(fh)["tracks"].items():
            BLUR.setdefault(ids.index(key.split(":")[0]), []).append(np.array(tr["keys"], np.float64))

# ---------- grafik ----------
title = gfx.Title(cfg, fonts, pal, W, H)
captions = [gfx.Caption(c, fonts, pal, FPS, BEAT) for c in cfg["captions"]]
endcard = gfx.EndCard(cfg, fonts, pal, W, H, poster)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H * 0.55)) ** 2)
VIGNETTE = (1.0 - GR["vignette"] * np.clip(rr - 0.45, 0, None) ** 1.5)[..., None].astype(np.float32)
del yy, xx, rr
PAPER = pal["paper"]


# ---------- pembaca syot (berurutan) ----------
class Reader:
    def __init__(self, k):
        self.k = k
        m = metas[k]
        vf = (f"zscale=w={W}:h={H}:filter=lanczos,{GR['sharpen']},"
              "zscale=matrixin=709:rangein=limited:range=full,format=rgb48le")
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{work}/shots/{m['id']}.mkv",
                                   "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                                  stdout=subprocess.PIPE)
        self.n = m["frames"]
        self.next = 0
        self.cache = {}

    def get(self, i):
        i = min(max(i, 0), self.n - 1)
        fb = W * H * 6
        while self.next <= i:
            buf = self.p.stdout.read(fb)
            if len(buf) < fb:
                self.cache[self.next] = self.cache[self.next - 1]
            else:
                self.cache[self.next] = np.frombuffer(buf, "<u2").reshape(H, W, 3)
            for old in [j for j in self.cache if j < self.next - 1]:
                del self.cache[old]
            self.next += 1
        if i not in self.cache:
            raise RuntimeError(f"bacaan ke belakang tidak disokong: syot {ids[self.k]} frame {i}")
        return self.cache[i].astype(np.float32) * np.float32(1.0 / 65535.0)

    def close(self):
        # hentikan dahulu, baru tutup paip: elak mesej 'Broken pipe' palsu daripada ffmpeg
        # (frame handle yang tidak diperlukan memang sengaja tidak dibaca)
        self.p.kill()
        self.p.wait()
        self.p.stdout.close()


readers = {}


def raw(k, f):
    if k not in readers:
        readers[k] = Reader(k)
    i = f - starts[k] + metas[k]["pre"]
    img = readers[k].get(i)
    if k in BLUR:
        # frame yang sama seperti Reader.get (dihadkan kepada fail); di luar julat kunci, kunci hujung dikekalkan
        t = (min(max(i, 0), metas[k]["frames"] - 1) - metas[k]["pre"]) / FPS
        for K in BLUR[k]:
            imgops.blur_ellipse(img, *(float(np.interp(t, K[:, 0], K[:, j])) for j in range(1, 5)))
    return img


def to_white(img, w):
    return img + (PAPER[None, None, :] - img) * np.float32(w)


def base_frame(f):
    """Frame video asas (sebelum grafik) untuk frame global f; kembali (img, is_footage)."""
    if f >= END:
        return endcard.render((f - END) / FPS, (TOTAL - END) / FPS), False
    k = max(i for i in range(K) if starts[i] <= f)
    for kk in (k - 1, k):
        if kk < 0 or kk >= K or ids[kk] not in trans:
            continue
        tr = trans[ids[kk]]
        b, d, typ = starts[kk + 1], tr["frames"], tr["type"]
        if typ in ("dissolve", "whip") and kk + 1 < K:
            a0 = b - d // 2
            if a0 <= f < a0 + d:
                u = (f - a0 + 0.5) / d
                if typ == "dissolve":
                    w = imgops.smoothstep(u)
                    return raw(kk, f) * (1 - w) + raw(kk + 1, f) * w, True
                # whip: A meluncur ke kiri (ease-in), B masuk dari kanan (ease-out), kabur gerakan
                def offA(v):
                    return -W * 0.55 * imgops.ease_in_cubic(min(v / 0.5, 1.0))

                def offB(v):
                    return W * 0.55 * (1 - imgops.ease_out_cubic(max((v - 0.5) / 0.5, 0.0)))
                du = 1.0 / d
                img = None
                w = imgops.smoothstep((u - 0.38) / 0.24)
                if w < 0.999:
                    oa = offA(u)
                    A = np.roll(raw(kk, f), int(round(oa)), axis=1)
                    A = imgops.hblur(A, min(abs(oa - offA(u - du)) * 0.8, 420))
                    img = A * (1 - w)
                if w > 0.001:
                    ob = offB(u)
                    B = np.roll(raw(kk + 1, f), int(round(ob)), axis=1)
                    B = imgops.hblur(B, min(abs(ob - offB(u - du)) * 0.8, 420))
                    img = B * w if img is None else img + B * w
                return img, True
        elif typ == "flash":
            if b - 3 <= f < b:
                return to_white(raw(kk, f), 0.22 * (f - (b - 3) + 1)), True
            if b <= f < b + d:
                p = (f - b + 0.5) / d
                img = raw(kk + 1, f)
                img = imgops.zoom(img, 1.0 + 0.06 * (1 - imgops.ease_out_cubic(p)))
                return to_white(img, 0.9 * (1 - imgops.ease_out_cubic(p))), True
        elif typ == "whiteout":
            if b - d <= f < b:
                p = (f - (b - d) + 1) / d
                img = imgops.zoom(raw(kk, f), 1.0 + 0.05 * imgops.ease_in_cubic(p))
                return to_white(img, imgops.ease_in_cubic(p)), True
    return raw(k, f), True


def render(f):
    t = f / FPS
    img, footage = base_frame(f)
    if footage:
        img = img * VIGNETTE
        title.draw(img, t)
        for c in captions:
            if c.active(t):
                c.draw(img, t)
    # tutup pembaca yang tidak diperlukan lagi
    for k in list(readers):
        if f > starts[k + 1] + 12:
            readers.pop(k).close()
    return img


def safezones(im):
    """Tanda zon selamat Reels (atas 14%, bawah 35%, tepi 6%) untuk semakan sahaja."""
    a = np.asarray(im).astype(np.float32)
    ov = np.zeros_like(a)
    ov[:int(H * 0.14)] = (255, 0, 0)
    ov[int(H * 0.65):] = (255, 0, 0)
    ov[:, :int(W * 0.06)] = (255, 0, 0)
    ov[:, int(W * 0.94):] = (255, 0, 0)
    m = ov.any(axis=2, keepdims=True)
    a = np.where(m, a * 0.75 + ov * 0.25, a)
    return Image.fromarray(a.astype(np.uint8))


if "stills" in flags:
    os.makedirs(out, exist_ok=True)
    for t in flags["stills"]:
        f = int(round(t * FPS))
        for k in list(readers):
            readers.pop(k).close()
        img = render(f)
        im = Image.fromarray(np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8))
        if flags.get("safezones"):
            im = safezones(im)
        im.save(f"{out}/still_{t:06.2f}.png")
        print("still", t, file=sys.stderr)
    for k in list(readers):
        readers.pop(k).close()
    sys.exit(0)

cmd = ["ffmpeg", "-nostdin", "-v", "error", "-stats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if flags.get("audio"):
    cmd += ["-i", flags["audio"]]
cmd += ["-vf", "zscale=rangein=full:range=limited:matrix=709:transferin=709:transfer=709:primariesin=709:"
               "primaries=709:dither=error_diffusion,format=yuv420p",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "16M", "-bufsize", "32M",
        "-profile:v", "high", "-level:v", "4.1", "-g", "60", "-x264-params", "aq-mode=3",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
if flags.get("audio"):
    cmd += ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
cmd += ["-movflags", "+faststart", "-metadata", f"title={cfg.get('meta_title', '')}",
        "-t", f"{TOTAL / FPS:.6f}", out]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
t0 = time.time()
try:
    for f in range(TOTAL):
        img = render(f)
        enc.stdin.write(np.clip(img * 65535.0 + 0.5, 0, 65535).astype("<u2").tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{TOTAL}  {time.time() - t0:.0f}s", file=sys.stderr)
except BaseException:
    # jangan tinggalkan MP4 separuh siap yang kelihatan lengkap (audio penuh, video terpotong)
    enc.kill()
    enc.wait()
    if os.path.exists(out):
        os.remove(out)
    raise
finally:
    for k in list(readers):
        readers.pop(k).close()
enc.stdin.close()
if enc.wait() != 0:
    sys.exit(f"ffmpeg gagal (kod {enc.returncode}): {out}")
print(f"siap: {out}  ({TOTAL} frame, {TOTAL / FPS:.2f} s, {time.time() - t0:.0f}s)", file=sys.stderr)
