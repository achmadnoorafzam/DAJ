"""Turn a still photo into a 9:16 clip that joins the corrected video clips (same format as process_clip.sh).

- EXIF orientation applied; brightened with the same curve as tonemap.py (gain only if darker than target)
- optional privacy blur of regions given in photo pixel coordinates (same shape format as privacy_regions.py)
- slow pan/zoom ("Ken Burns") between two windows, eased, sub-pixel smooth (no zoompan jitter)
- output: OUT.mkv (H.264 10-bit, 1080x1920, 30 fps, BT.709 limited) + OUT.wav (silence, same length)

usage: photo_clip.py CONFIG.json OUT_BASENAME
CONFIG = {"image": "photo.jpg", "duration": 4.5,
          "from": {"cx": x, "cy": y, "w": width}, "to": {"cx": x, "cy": y, "w": width},   # windows (9:16)
          "target": 105, "gmax": 2.0, "blur": [shape, ...]}
"""
import json, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageOps

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
FPS, OW, OH = 30, 1080, 1920
SHARPEN = "cas=strength=0.45:planes=1"
X0, CEXP = 0.12, 0.6

im = ImageOps.exif_transpose(Image.open(cfg["image"])).convert("RGB")
rgb = np.asarray(im).astype(np.float32) / 255.0
Y = rgb @ np.float32([0.2126, 0.7152, 0.0722])
Cb = (rgb[..., 2] - Y) / 1.8556
Cr = (rgb[..., 0] - Y) / 1.5748


def smoothstep(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def curve(x, G):
    R = G * x / (1 + (G - 1) * x); return x + (R - x) * smoothstep(x / X0)


# ---- exposure: gain so that the median luma reaches the target (never darken)
med = float(np.median(Y)); tgt = cfg.get("target", 105) / 255.0
G = 1.0
if med < tgt:
    lo, hi = 1.0, 8.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if curve(med, mid) < tgt else (lo, mid)
    G = min((lo + hi) / 2, cfg.get("gmax", 2.0))
if G > 1.001:
    Y2 = curve(Y, G)
    k = np.where(Y > 1 / 255, (Y2 / np.maximum(Y, 1 / 255)) ** CEXP, 1.0)
    Y, Cb, Cr = Y2, Cb * k, Cr * k
print(f"{cfg['image'].split('/')[-1]}: {im.size[0]}x{im.size[1]} median luma {med * 255:.0f} -> gain {G:.2f}",
      file=sys.stderr)
img = np.dstack([Y, Cb, Cr]).astype(np.float32)


# ---- privacy blur (same algorithm as privacy_blur.py, on float YCbCr)
def shape_mask(shape, x0, y0, w, h):
    SUB = 4
    m = np.zeros((h, w), np.float32)
    if shape["type"] == "poly":
        p = (np.array(shape["pts"]) - [x0, y0]) * (1 << SUB)
        cv2.fillPoly(m, [np.round(p).astype(np.int32)], 1.0, cv2.LINE_AA, SUB)
    else:
        c = (np.array(shape["c"]) - [x0, y0]) * (1 << SUB); ax = np.array(shape["ax"]) * (1 << SUB)
        cv2.ellipse(m, tuple(np.round(c).astype(int)), tuple(np.round(ax).astype(int)), 0, 0, 360, 1.0, -1,
                    cv2.LINE_AA, SUB)
    return m


for sh in cfg.get("blur", []):
    if sh["type"] == "poly":
        p = np.array(sh["pts"]); bx0, by0 = p.min(axis=0); bx1, by1 = p.max(axis=0)
    else:
        c, ax = np.array(sh["c"]), np.array(sh["ax"]); bx0, by0 = c - ax; bx1, by1 = c + ax
    pad = int(3 * sh["feather"] + 2 * sh["block"]) + 2
    x0, y0 = max(0, int(bx0) - pad), max(0, int(by0) - pad)
    x1, y1 = min(img.shape[1], int(bx1) + pad), min(img.shape[0], int(by1) + pad)
    crop = img[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    small = cv2.resize(crop, (max(1, round(w / sh["block"])), max(1, round(h / sh["block"]))),
                       interpolation=cv2.INTER_AREA)
    big = cv2.GaussianBlur(cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), sh["block"] * 0.6)
    m = cv2.GaussianBlur(shape_mask(sh, x0, y0, w, h), (0, 0), sh["feather"])[..., None]
    img[y0:y1, x0:x1] = crop + (big - crop) * m

# ---- pre-scale so the widest window is ~1.15x the output width (cubic warp then barely aliases)
wmax = max(cfg["from"]["w"], cfg["to"]["w"])
s0 = min(1.0, 1.15 * OW / wmax)
if s0 < 1.0:
    img = cv2.resize(img, None, fx=s0, fy=s0, interpolation=cv2.INTER_AREA)
n = int(round(cfg["duration"] * FPS))
enc = subprocess.Popen(
    ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p16le", "-s", f"{OW}x{OH}",
     "-r", str(FPS), "-i", "-", "-vf",
     f"{SHARPEN},zscale=rangein=full:range=limited:matrixin=709:matrix=709:transferin=709:transfer=709:"
     "primariesin=709:primaries=709:dither=error_diffusion,format=yuv420p10le",
     "-c:v", "libx264", "-preset", "faster", "-crf", "12", "-g", "60", "-color_range", "tv", "-colorspace", "bt709",
     "-color_primaries", "bt709", "-color_trc", "bt709", f"{out}.mkv"], stdin=subprocess.PIPE)
A, B = cfg["from"], cfg["to"]
for i in range(n):
    u = i / max(1, n - 1)
    e = 0.5 - 0.5 * np.cos(np.pi * u)                       # ease in-out
    cx = (A["cx"] + (B["cx"] - A["cx"]) * e) * s0
    cy = (A["cy"] + (B["cy"] - A["cy"]) * e) * s0
    w = np.exp(np.log(A["w"]) + (np.log(B["w"]) - np.log(A["w"])) * e) * s0
    k = w / OW
    Mx = np.float32([[k, 0, cx - (OW - 1) / 2 * k], [0, k, cy - (OH - 1) / 2 * k]])
    fr = cv2.warpAffine(img, Mx, (OW, OH), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                        borderMode=cv2.BORDER_REFLECT)
    Yp = np.clip(np.rint(fr[..., 0] * 65535), 0, 65535).astype(np.uint16)
    ch = fr[..., 1:].reshape(OH // 2, 2, OW // 2, 2, 2).mean(axis=(1, 3))
    Up = np.clip(np.rint((ch[..., 0] + 0.5) * 65535), 0, 65535).astype(np.uint16)
    Vp = np.clip(np.rint((ch[..., 1] + 0.5) * 65535), 0, 65535).astype(np.uint16)
    enc.stdin.write(Yp.tobytes()); enc.stdin.write(Up.tobytes()); enc.stdin.write(Vp.tobytes())
enc.stdin.close(); enc.wait()
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", f"{n / FPS:.6f}", "-c:a", "pcm_f32le", f"{out}.wav"], check=True)
print(f"{out}: {n} frames ({n / FPS:.2f} s)", file=sys.stderr)
