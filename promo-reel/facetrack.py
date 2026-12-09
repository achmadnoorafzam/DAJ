#!/usr/bin/env python3
"""Jejak kepala seseorang dalam satu syot supaya mukanya dikaburkan (privasi).

usage: facetrack.py CONFIG.json WORKDIR SHOT_ID[:LABEL] T:CX,CY,RX,RY [T:CX,CY,RX,RY ...]

  LABEL   pilihan, untuk orang kedua dalam syot yang sama (cth. listen:2); tanpa label = jejak utama

  T       masa (saat) dalam video akhir, pada frame yang kepala jelas kelihatan (elakkan frame peralihan)
  CX,CY   pusat kepala dalam piksel video akhir (1080x1920), dibaca daripada gambar compose.py --stills
  RX,RY   separuh lebar / tinggi kepala (piksel). compose.py mengaburkan sepenuhnya hingga 1.12x saiz
          ini, kemudian pinggir lembut hingga 1.4x. Jika muka menghadap ke sisi, beri RX lebih besar.

Satu titik mula biasanya cukup. Tambah lagi jika kepala bergerak jauh atau terlindung; di antara dua
titik, jejakan ke hadapan dan ke belakang diadun supaya tidak hanyut. Penjejak: korelasi silang
ternormal (NCC) pada separuh resolusi syot perantaraan (WORKDIR/shots/SHOT_ID.mkv), templat menyesuai.
Hasil dipermudah (Ramer-Douglas-Peucker, toleransi 2 px) dan ditulis ke fail yang dinamakan oleh
cfg["face_blur"] (relatif kepada CONFIG.json), menggantikan jejak lama dengan kunci yang sama.
WAJIB disemak selepas itu: compose.py --stills pada beberapa saat dalam syot tersebut.
"""
import json, os, subprocess, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

if len(sys.argv) < 5:
    sys.exit(__doc__)
cfg_path, work, key = sys.argv[1:4]
sid = key.split(":")[0]
cfg = json.load(open(cfg_path))
if not cfg.get("face_blur"):
    sys.exit('tambah "face_blur": "<nama>.blur.json" dalam konfigurasi dahulu')
blur_path = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg["face_blur"])
FPS = cfg["fps"]
FPB = int(round(60.0 / cfg["bpm"] * FPS))
ids = [s["id"] for s in cfg["shots"]]
if sid not in ids:
    sys.exit(f"tiada syot '{sid}'; pilihan: {', '.join(ids)}")
k = ids.index(sid)
start = sum(s["beats"] * FPB for s in cfg["shots"][:k])
m = json.load(open(f"{work}/shots/{sid}.json"))
SW, SH, PRE, N = m["width"], m["height"], m["pre"], m["frames"]
SX, SY = cfg["width"] / SW, cfg["height"] / SH            # perantaraan -> video akhir

seeds = {}
for spec in sys.argv[4:]:
    t, v = spec.split(":")
    cx, cy, rx, ry = map(float, v.split(","))
    i = int(round(float(t) * FPS)) - start + PRE
    if not 0 <= i < N:
        sys.exit(f"{spec}: masa di luar syot {sid} "
                 f"({(start - PRE) / FPS:.2f}-{(start - PRE + N - 1) / FPS:.2f} s)")
    seeds[i] = (cx / SX, cy / SY, rx / SX, ry / SY)
kf = sorted(seeds)

raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{work}/shots/{sid}.mkv", "-vf", "format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW)[:N]
S, PAD, R = 2, 80, 10            # separuh resolusi; pad tepi; jejari carian setiap frame (piksel separuh res.)
g = fr[:, :SH // S * S, :SW // S * S].reshape(len(fr), SH // S, S, SW // S, S).mean(axis=(2, 4))
g = np.pad(g.astype(np.float32), ((0, 0), (PAD, PAD), (PAD, PAD)), mode="edge")


def patch(img, x, y, tw, th):
    x0, y0 = x - tw / 2, y - th / 2
    ix, iy = int(np.floor(x0)), int(np.floor(y0))
    fx, fy = x0 - ix, y0 - iy
    a = img[iy:iy + th + 1, ix:ix + tw + 1]
    return (1 - fy) * ((1 - fx) * a[:-1, :-1] + fx * a[:-1, 1:]) + fy * ((1 - fx) * a[1:, :-1] + fx * a[1:, 1:])


def search(img, tmpl, px, py):
    th, tw = tmpl.shape
    tx0, ty0 = int(round(px - tw / 2)) - R, int(round(py - th / 2)) - R
    tx0 = min(max(tx0, 0), img.shape[1] - tw - 2 * R)
    ty0 = min(max(ty0, 0), img.shape[0] - th - 2 * R)
    P = sliding_window_view(img[ty0:ty0 + th + 2 * R, tx0:tx0 + tw + 2 * R], (th, tw))
    t = tmpl - tmpl.mean()
    t = t / (np.sqrt((t * t).sum()) + 1e-6)
    D = P - P.mean(axis=(2, 3), keepdims=True)
    ncc = np.einsum("ijkl,kl->ij", D, t) / (np.sqrt(np.einsum("ijkl,ijkl->ij", D, D)) + 1e-6)
    by, bx = np.unravel_index(np.argmax(ncc), ncc.shape)

    def sub(a, b, c):                                       # puncak subpiksel (parabola)
        den = a - 2 * b + c
        return 0.0 if abs(den) < 1e-9 else float(np.clip(0.5 * (a - c) / den, -0.5, 0.5))
    dx = sub(ncc[by, bx - 1], ncc[by, bx], ncc[by, bx + 1]) if 0 < bx < 2 * R else 0.0
    dy = sub(ncc[by - 1, bx], ncc[by, bx], ncc[by + 1, bx]) if 0 < by < 2 * R else 0.0
    return tx0 + bx + dx + tw / 2, ty0 + by + dy + th / 2, float(ncc[by, bx])


def track(i0, i1):
    """Jejak dari kunci i0 hingga frame i1. Kembali {frame: (cx, cy, skor)} dalam koordinat perantaraan."""
    cx, cy, rx, ry = seeds[i0]
    tw, th = int(round(rx * 0.9 / S)) * 2, int(round(ry * 0.8 / S)) * 2      # bahagian dalam kepala
    x, y = cx / S + PAD, cy / S + PAD
    base = tmpl = patch(g[i0], x, y, tw, th)
    vx = vy = 0.0
    out = {i0: (cx, cy, 1.0)}
    step = 1 if i1 >= i0 else -1
    for i in range(i0 + step, i1 + step, step):
        nx, ny, sc = search(g[i], tmpl, x + vx, y + vy)
        vx, vy = 0.5 * (nx - x), 0.5 * (ny - y)
        x, y = nx, ny
        out[i] = ((x - PAD) * S, (y - PAD) * S, sc)
        tmpl = 0.85 * tmpl + 0.10 * patch(g[i], x, y, tw, th) + 0.05 * base   # menyesuai, berlabuh pada kunci
    return out


cx, cy = np.zeros(N), np.zeros(N)
score, fb = np.ones(N), np.zeros(N)
for a, b in ((kf[0], 0), (kf[-1], N - 1)):                 # sebelum kunci pertama, selepas kunci terakhir
    for i, (x, y, s) in track(a, b).items():
        cx[i], cy[i], score[i] = x, y, s
for a, b in zip(kf[:-1], kf[1:]):                           # antara kunci: dua hala, diadun linear
    F, B = track(a, b), track(b, a)
    for i in range(a, b + 1):
        w = (i - a) / (b - a)
        cx[i] = F[i][0] * (1 - w) + B[i][0] * w
        cy[i] = F[i][1] * (1 - w) + B[i][1] * w
        fb[i] = np.hypot(F[i][0] - B[i][0], F[i][1] - B[i][1])
        score[i] = min(F[i][2], B[i][2])
rx = np.interp(np.arange(N), kf, [seeds[i][2] for i in kf])
ry = np.interp(np.arange(N), kf, [seeds[i][3] for i in kf])

# koordinat video akhir, t relatif kepada potongan masuk syot
pts = np.stack([(np.arange(N) - PRE) / FPS, cx * SX, cy * SY, rx * SX, ry * SY], axis=1)


def rdp(p, eps):
    keep = np.zeros(len(p), bool)
    keep[[0, -1]] = True
    stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        w = ((p[a + 1:b, 0] - p[a, 0]) / (p[b, 0] - p[a, 0]))[:, None]
        err = np.abs(p[a + 1:b, 1:] - (p[a, 1:] + w * (p[b, 1:] - p[a, 1:]))).max(axis=1)
        j = int(np.argmax(err))
        if err[j] > eps:
            keep[a + 1 + j] = True
            stack += [(a, a + 1 + j), (a + 1 + j, b)]
    return np.flatnonzero(keep)


keep = rdp(pts, 2.0)
data = {"_nota": "Dijana oleh facetrack.py: kunci [t, cx, cy, rx, ry] dalam piksel video akhir, t = saat "
                 "dari potongan masuk syot. Jika src_in/speed/beats syot berubah, jalankan facetrack.py semula.",
        "tracks": {}}
if os.path.exists(blur_path):
    data["tracks"] = json.load(open(blur_path)).get("tracks", {})
data["tracks"][key] = {"seeds": sys.argv[4:], "keys": [[round(float(v), 3 if j == 0 else 1) for j, v in enumerate(pts[i])]
                                                       for i in keep]}
data["tracks"] = dict(sorted(data["tracks"].items(),                                # ikut susunan garis masa
                             key=lambda kv: (ids.index(kv[0].split(":")[0]), kv[0])))
with open(blur_path, "w") as fh:
    fh.write('{\n "_nota": ' + json.dumps(data["_nota"], ensure_ascii=False) + ',\n "tracks": {\n')
    fh.write(",\n".join(f'  "{s}": {{"seeds": {json.dumps(tr["seeds"])},\n   "keys": [\n    '
                        + ",\n    ".join(json.dumps(kk) for kk in tr["keys"]) + "]}"
                        for s, tr in data["tracks"].items()))
    fh.write("\n }\n}\n")
low = np.flatnonzero(score < 0.5)
print(f"{key}: {N} frame, {len(keep)} kunci disimpan -> {blur_path}\n"
      f"  skor NCC min {score.min():.2f}" + (f" (rendah pada frame perantaraan {low.tolist()} - semak / tambah titik)"
                                             if len(low) else "")
      + (f"; beza dua hala maks {fb.max():.1f} px" if len(kf) > 1 else ""))
