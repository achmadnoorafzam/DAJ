#!/usr/bin/env python3
"""Lembaran semakan: frame bersampel dengan kotak muka + ID trek (untuk melabel).

Guna:
  python3 preview_tracks.py klip.mp4 trek.json folder_keluaran [--every 10] [--from 0] [--to N]
         [--blur blur.json]   # jika diberi, lukis kotak kabur (merah) yang akan digunakan
"""
import argparse
import json
import os
import subprocess

import cv2
import numpy as np

COLS, ROWS, TW = 8, 5, 225


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("tracks")
    ap.add_argument("outdir")
    ap.add_argument("--every", type=int, default=10)
    ap.add_argument("--from", dest="f0", type=int, default=0)
    ap.add_argument("--to", dest="f1", type=int, default=10 ** 9)
    ap.add_argument("--blur", default=None, help="JSON elips kabur per frame (blur_faces.py --dump)")
    a = ap.parse_args()
    T = json.load(open(a.tracks))
    W, H = T["width"], T["height"]
    th = int(round(H * TW / W))
    k = TW / W
    per_frame = {}
    for tid, tr in T["tracks"].items():
        for f, b in zip(tr["f"], tr["b"]):
            per_frame.setdefault(f, []).append((tid, b))
    blur = json.load(open(a.blur)) if a.blur else {}
    os.makedirs(a.outdir, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps=30,scale={TW}:{th}:flags=area",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = TW * th * 3
    thumbs, sheet_no, t = [], 0, 0

    def flush():
        nonlocal thumbs, sheet_no
        if not thumbs:
            return
        while len(thumbs) < COLS * ROWS:
            thumbs.append(np.zeros_like(thumbs[0]))
        rows = [np.hstack(thumbs[r * COLS:(r + 1) * COLS]) for r in range(ROWS)]
        cv2.imwrite(os.path.join(a.outdir, f"sheet_{sheet_no:02d}.jpg"), np.vstack(rows),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        sheet_no += 1
        thumbs = []

    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        if a.f0 <= t <= a.f1 and (t - a.f0) % a.every == 0:
            img = np.frombuffer(buf, np.uint8).reshape(th, TW, 3).copy()
            for tid, b in per_frame.get(t, []):
                x1, y1, x2, y2 = [int(v * k) for v in b]
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 1)
                cv2.putText(img, tid, (x1, max(10, y1 - 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.38,
                            (0, 255, 255), 1, cv2.LINE_AA)
            for e in blur.get(str(t), []):
                cx, cy, ax, ay = [v * k for v in e[:4]]
                cv2.ellipse(img, (int(cx), int(cy)), (max(1, int(ax)), max(1, int(ay))), 0, 0, 360,
                            (0, 0, 255), 1)
            cv2.rectangle(img, (0, 0), (52, 13), (0, 0, 0), -1)
            cv2.putText(img, f"{t}", (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1,
                        cv2.LINE_AA)
            thumbs.append(cv2.copyMakeBorder(img, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(40, 40, 40)))
            if len(thumbs) == COLS * ROWS:
                flush()
        t += 1
    flush()
    p.wait()


if __name__ == "__main__":
    main()
