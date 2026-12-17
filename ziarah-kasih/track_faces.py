#!/usr/bin/env python3
"""Anggar gerakan kamera (global) dan rangkaikan pengesanan muka kepada trek.

Guna:
  python3 track_faces.py klip.mp4 det.json keluaran_trek.json

Keluaran JSON:
  motion: senarai matriks affine 2x3 (frame t-1 -> frame t), 1080x1920
  tracks: {id: {"f": [frame...], "b": [[x1,y1,x2,y2]...], "s": [skor...]}}

Gerakan kamera dianggar dengan aliran optik Lucas-Kanade + RANSAC (separa
affine: anjakan, putaran, skala). Ia digunakan untuk meramal kedudukan muka
apabila pengesan terlepas beberapa frame (cth. kabur gerakan) supaya kaburan
muka tidak "terlepas" sekejap.
"""
import json
import subprocess
import sys

import cv2
import numpy as np


def global_motion(video, W, H, small_w=360):
    sw = small_w
    sh = int(round(H * sw / W / 2)) * 2
    k = W / sw
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=30,scale={sw}:{sh}:flags=area",
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = sw * sh
    prev = None
    mats = []
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        g = np.frombuffer(buf, np.uint8).reshape(sh, sw)
        M = np.array([[1, 0, 0], [0, 1, 0]], np.float64)
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, 400, 0.01, 6)
            if pts is not None and len(pts) >= 12:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(21, 21), maxLevel=3)
                ok = st[:, 0] == 1
                if ok.sum() >= 10:
                    A, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC,
                                                         ransacReprojThreshold=1.5)
                    if A is not None:
                        M = A.copy()
                        M[:, 2] *= k  # anjakan ke skala penuh
        mats.append(M.tolist())
        prev = g
    p.wait()
    return mats


def apply_box(M, b):
    """Pindahkan kotak dengan matriks affine (pusat & skala)."""
    M = np.asarray(M)
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    w, h = b[2] - b[0], b[3] - b[1]
    s = float(np.sqrt(abs(np.linalg.det(M[:, :2]))))
    nx, ny = M @ np.array([cx, cy, 1.0])
    return [nx - w * s / 2, ny - h * s / 2, nx + w * s / 2, ny + h * s / 2]


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


def link(frames, motion, min_w=18, max_miss=20):
    tracks = {}
    active = {}  # id -> (kotak ramalan, bil terlepas)
    nid = 0
    for t, dets in enumerate(frames):
        M = motion[t] if t < len(motion) else [[1, 0, 0], [0, 1, 0]]
        # ramal kedudukan trek aktif dengan gerakan kamera
        for i in list(active):
            b, miss = active[i]
            active[i] = (apply_box(M, b), miss)
        dets = [d for d in dets if d[2] - d[0] >= min_w]
        pairs = []
        for i, (b, miss) in active.items():
            for j, d in enumerate(dets):
                o = iou(b, d[:4])
                cw = max(b[2] - b[0], d[2] - d[0])
                dist = np.hypot((b[0] + b[2] - d[0] - d[2]) / 2, (b[1] + b[3] - d[1] - d[3]) / 2) / cw
                if o > 0.2 or dist < 0.6:
                    pairs.append((o - 0.3 * dist, i, j))
        pairs.sort(reverse=True)
        used_t, used_d = set(), set()
        for _, i, j in pairs:
            if i in used_t or j in used_d:
                continue
            used_t.add(i)
            used_d.add(j)
            d = dets[j]
            tr = tracks[i]
            tr["f"].append(t)
            tr["b"].append([round(v, 1) for v in d[:4]])
            tr["s"].append(d[4])
            active[i] = (list(d[:4]), 0)
        for j, d in enumerate(dets):
            if j in used_d:
                continue
            tracks[nid] = {"f": [t], "b": [[round(v, 1) for v in d[:4]]], "s": [d[4]]}
            active[nid] = (list(d[:4]), 0)
            nid += 1
        for i in list(active):
            if i in used_t:
                continue
            b, miss = active[i]
            if miss + 1 > max_miss:
                del active[i]
            else:
                active[i] = (b, miss + 1)
    return tracks


def main():
    video, detp, out = sys.argv[1:4]
    D = json.load(open(detp))
    W, H = D["width"], D["height"]
    motion = global_motion(video, W, H)
    n = min(len(motion), len(D["frames"]))
    tracks = link(D["frames"][:n], motion[:n])
    json.dump({"video": video, "width": W, "height": H, "n": n,
               "motion": [[[round(v, 6) for v in r] for r in m] for m in motion[:n]],
               "tracks": tracks}, open(out, "w"))
    print(f"{video}: {n} frame, {len(tracks)} trek", file=sys.stderr)


if __name__ == "__main__":
    main()
