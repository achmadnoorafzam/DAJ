#!/usr/bin/env python3
"""Bina elips kaburan muka per frame daripada trek + label, dan kaburkan frame.

Label (JSON per klip):
  {
    "blur":   [[3, 9, 17], 5,    # trek yang dikaburkan; senarai dalam senarai = trek orang yang
               {"ids": [8], "extend": 50, "scale": 1.2}],  # sama; dict = tetapan khas per trek
    "extend": 12,                # frame tambahan sebelum/selepas setiap trek (muka masuk/keluar)
    "max_gap": 120,              # jurang maksimum (frame) yang diisi antara pengesanan
    "manual": [                  # elips manual: kotak muka pada frame kunci, diinterpolasi
      {"keys": [[f, x1, y1, x2, y2], ...], "pad": 6}   #   + diikut gerakan kamera
    ]
  }

Guna (semakan):
  python3 blur_faces.py trek.json label.json --dump elips.json
  python3 blur_faces.py trek.json label.json --sheets folder --video klip.mp4 --every 3 --from 200 --to 900
"""
import argparse
import json
import os
import subprocess

import cv2
import numpy as np

# Saiz elips relatif kepada kotak muka pengesan (kotak SCRFD: dahi -> dagu)
SX, SY, UP = 1.50, 1.62, 0.10
MIN_AX = 22


def _inv(M):
    M = np.vstack([np.asarray(M, np.float64), [0, 0, 1]])
    return np.linalg.inv(M)[:2]


def _move(M, box):
    M = np.asarray(M)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    w, h = box[2] - box[0], box[3] - box[1]
    s = float(np.sqrt(abs(np.linalg.det(M[:, :2]))))
    nx, ny = M @ np.array([cx, cy, 1.0])
    return np.array([nx - w * s / 2, ny - h * s / 2, nx + w * s / 2, ny + h * s / 2])


def propagate(motion, box, f_from, f_to):
    """Kotak pada f_from dipindah ke f_to mengikut gerakan kamera."""
    b = np.asarray(box, np.float64)
    if f_to > f_from:
        for t in range(f_from + 1, f_to + 1):
            b = _move(motion[t], b)
    else:
        for t in range(f_from, f_to, -1):
            b = _move(_inv(motion[t]), b)
    return b


def group_boxes(T, ids, n, motion, extend, max_gap):
    obs = {}
    for i in ids:
        tr = T["tracks"].get(str(i))
        if tr is None:
            raise SystemExit(f"trek {i} tiada")
        for f, b, s in zip(tr["f"], tr["b"], tr["s"]):
            if f not in obs or s > obs[f][1]:
                obs[f] = (b, s)
    fr = sorted(obs)
    out = {}
    if not fr:
        return out
    for f in fr:
        out[f] = np.asarray(obs[f][0], np.float64)
    for fa, fb in zip(fr[:-1], fr[1:]):
        if fb - fa <= 1:
            continue
        if fb - fa <= max_gap:
            for t in range(fa + 1, fb):
                w = (t - fa) / (fb - fa)
                out[t] = (1 - w) * propagate(motion, obs[fa][0], fa, t) + w * propagate(motion, obs[fb][0], fb, t)
        else:
            for t in range(fa + 1, min(fb, fa + extend + 1)):
                out.setdefault(t, propagate(motion, obs[fa][0], fa, t))
            for t in range(max(fa + 1, fb - extend), fb):
                out.setdefault(t, propagate(motion, obs[fb][0], fb, t))
    for t in range(max(0, fr[0] - extend), fr[0]):
        out[t] = propagate(motion, obs[fr[0]][0], fr[0], t)
    for t in range(fr[-1] + 1, min(n, fr[-1] + extend + 1)):
        out[t] = propagate(motion, obs[fr[-1]][0], fr[-1], t)
    # pelicinan ringan (tetingkap 5 frame) untuk elakkan kaburan bergegar
    keys = sorted(out)
    arr = np.array([out[k] for k in keys])
    sm = arr.copy()
    for j, k in enumerate(keys):
        lo, hi = j, j
        while lo > 0 and keys[lo - 1] == keys[lo] - 1 and j - lo < 2:
            lo -= 1
        while hi < len(keys) - 1 and keys[hi + 1] == keys[hi] + 1 and hi - j < 2:
            hi += 1
        sm[j] = arr[lo:hi + 1].mean(axis=0)
        # jangan biar pelicinan mengecilkan liputan: ambil kesatuan dengan kotak asal
        sm[j][:2] = np.minimum(sm[j][:2], arr[j][:2])
        sm[j][2:] = np.maximum(sm[j][2:], arr[j][2:])
    return {k: sm[j] for j, k in enumerate(keys)}


def manual_boxes(spec, n, motion):
    keys = sorted(spec["keys"], key=lambda k: k[0])
    pad = spec.get("pad", 0)
    out = {}
    for (fa, *ba), (fb, *bb) in zip(keys[:-1], keys[1:]):
        for t in range(fa, fb + 1):
            w = (t - fa) / (fb - fa) if fb > fa else 0
            out[t] = (1 - w) * propagate(motion, ba, fa, t) + w * propagate(motion, bb, fb, t)
    if len(keys) == 1:
        f, *b = keys[0]
        out[f] = np.asarray(b, np.float64)
    for t in range(keys[-1][0] + 1, min(n, keys[-1][0] + pad + 1)):
        out[t] = propagate(motion, keys[-1][1:], keys[-1][0], t)
    for t in range(max(0, keys[0][0] - pad), keys[0][0]):
        out[t] = propagate(motion, keys[0][1:], keys[0][0], t)
    return out


def box_to_ellipse(b, scale=1.0):
    x1, y1, x2, y2 = b
    w, h = x2 - x1, y2 - y1
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2 - UP * h
    ax = max(MIN_AX, w * SX * scale / 2)
    ay = max(MIN_AX * 1.1, h * SY * scale / 2)
    return [round(float(cx), 1), round(float(cy), 1), round(float(ax), 1), round(float(ay), 1)]


def build(tracks_path, labels_path):
    T = json.load(open(tracks_path))
    L = json.load(open(labels_path))
    n, motion = T["n"], T["motion"]
    ext, gap = L.get("extend", 12), L.get("max_gap", 120)
    per = {}
    for g in L.get("blur", []):
        if isinstance(g, dict):  # {"ids": [..], "extend": N, "scale": s}
            ids, e, sc = g["ids"], g.get("extend", ext), g.get("scale", L.get("scale", 1.0))
        else:
            ids, e, sc = (g if isinstance(g, list) else [g]), ext, L.get("scale", 1.0)
        for f, b in group_boxes(T, ids, n, motion, e, gap).items():
            per.setdefault(f, []).append(box_to_ellipse(b, sc))
    for m in L.get("manual", []):
        for f, b in manual_boxes(m, n, motion).items():
            if 0 <= f < n:
                per.setdefault(f, []).append(box_to_ellipse(b, m.get("scale", 1.0)))
    return per


def apply_blur(img, ellipses):
    """Kaburkan kawasan elips: piksel kasar (buang butiran) + Gaussian + tepi lembut."""
    H, W = img.shape[:2]
    for cx, cy, ax, ay in ellipses:
        feather = max(6.0, 0.22 * ax)
        x1 = int(max(0, cx - ax - 2 * feather))
        x2 = int(min(W, cx + ax + 2 * feather))
        y1 = int(max(0, cy - ay - 2 * feather))
        y2 = int(min(H, cy + ay + 2 * feather))
        if x2 - x1 < 4 or y2 - y1 < 4:
            continue
        roi = img[y1:y2, x1:x2]
        blk = max(4, int(ax / 3.2))  # ~6-7 blok merentasi muka
        small = cv2.resize(roi, (max(1, (x2 - x1) // blk), max(1, (y2 - y1) // blk)),
                           interpolation=cv2.INTER_AREA)
        coarse = cv2.resize(small, (x2 - x1, y2 - y1), interpolation=cv2.INTER_LINEAR)
        bl = cv2.GaussianBlur(coarse, (0, 0), sigmaX=blk * 0.9)
        mask = np.zeros((y2 - y1, x2 - x1), np.float32)
        cv2.ellipse(mask, (int(round(cx - x1)), int(round(cy - y1))),
                    (int(round(ax)), int(round(ay))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        mask = cv2.GaussianBlur(mask, (0, 0), sigmaX=feather / 2)
        # pastikan teras elips 100% kabur (tepi sahaja yang lembut)
        core = np.zeros_like(mask)
        cv2.ellipse(core, (int(round(cx - x1)), int(round(cy - y1))),
                    (int(round(ax * 0.92)), int(round(ay * 0.92))), 0, 0, 360, 1.0, -1)
        mask = np.maximum(mask, core)[..., None]
        img[y1:y2, x1:x2] = (roi * (1 - mask) + bl * mask).astype(np.uint8)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tracks")
    ap.add_argument("labels")
    ap.add_argument("--dump")
    ap.add_argument("--sheets")
    ap.add_argument("--video")
    ap.add_argument("--every", type=int, default=3)
    ap.add_argument("--from", dest="f0", type=int, default=0)
    ap.add_argument("--to", dest="f1", type=int, default=10 ** 9)
    ap.add_argument("--tw", type=int, default=180)
    a = ap.parse_args()
    per = build(a.tracks, a.labels)
    if a.dump:
        json.dump({str(k): v for k, v in sorted(per.items())}, open(a.dump, "w"))
    if a.sheets:
        os.makedirs(a.sheets, exist_ok=True)
        T = json.load(open(a.tracks))
        W, H = T["width"], T["height"]
        cols, rows, tw = 10, 4, a.tw
        th = int(round(H * tw / W))
        cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vf", "fps=30", "-f", "rawvideo",
               "-pix_fmt", "bgr24", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        fs = W * H * 3
        thumbs, no, t = [], 0, 0

        def flush():
            nonlocal thumbs, no
            if not thumbs:
                return
            while len(thumbs) < cols * rows:
                thumbs.append(np.zeros_like(thumbs[0]))
            cv2.imwrite(os.path.join(a.sheets, f"blur_{no:02d}.jpg"),
                        np.vstack([np.hstack(thumbs[r * cols:(r + 1) * cols]) for r in range(rows)]),
                        [cv2.IMWRITE_JPEG_QUALITY, 85])
            no += 1
            thumbs = []

        while True:
            buf = p.stdout.read(fs)
            if len(buf) < fs:
                break
            if a.f0 <= t <= a.f1 and (t - a.f0) % a.every == 0:
                img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
                apply_blur(img, per.get(t, []))
                sm = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
                cv2.rectangle(sm, (0, 0), (40, 12), (0, 0, 0), -1)
                cv2.putText(sm, str(t), (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (255, 255, 255), 1,
                            cv2.LINE_AA)
                thumbs.append(cv2.copyMakeBorder(sm, 1, 1, 1, 1, cv2.BORDER_CONSTANT,
                                                 value=(40, 40, 40)))
                if len(thumbs) == cols * rows:
                    flush()
            elif t > a.f1:
                break
            t += 1
        flush()
        p.terminate()


if __name__ == "__main__":
    main()
