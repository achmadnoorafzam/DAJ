#!/usr/bin/env python3
"""Bina semula gambar pegun (still) yang lebih bersih daripada video.

Video berita biasanya memaparkan satu gambar selama beberapa saat (kadang-kadang
dengan zum perlahan "Ken Burns"). Setiap frame mengandungi artifak mampatan yang
berbeza. Skrip ini:
  1. mengambil semua frame dalam julat masa [t0, t1] dan memotong kawasan gambar,
  2. membesarkan setiap frame (lalai 2x, bicubic),
  3. menjajarkan setiap frame kepada frame rujukan (OpenCV ECC, gerakan affine),
  4. menggabungkan frame dengan median (artifak, zarah animasi & hingar hilang),
  5. menajamkan sedikit (unsharp mask) dan menyimpan PNG.

Tiada AI/"hallucination": piksel hasil hanyalah gabungan piksel sebenar video.

Guna:
  python3 enhance_still.py VIDEO T0 T1 X0 Y0 X1 Y1 OUT.png [--scale 2] [--ref first|middle|last]
"""
import argparse
import subprocess
import sys

import cv2
import numpy as np


def probe_size(video):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0", video,
    ], text=True).strip()
    w, h = (int(v) for v in out.split(",")[:2])
    return w, h


def read_frames(video, t0, t1):
    w, h = probe_size(video)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", video,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("t0", type=float)
    ap.add_argument("t1", type=float)
    ap.add_argument("x0", type=int)
    ap.add_argument("y0", type=int)
    ap.add_argument("x1", type=int)
    ap.add_argument("y1", type=int)
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--ref", choices=["first", "middle", "last"], default="middle")
    ap.add_argument("--max-frames", type=int, default=36)
    ap.add_argument("--min-cc", type=float, default=0.90,
                    help="buang frame yang korelasi penjajarannya rendah (peralihan/overlay)")
    ap.add_argument("--sharpen", type=float, default=0.6)
    a = ap.parse_args()

    frames = read_frames(a.video, a.t0, a.t1)
    if len(frames) == 0:
        sys.exit("tiada frame dalam julat itu")
    step = max(1, int(np.ceil(len(frames) / a.max_frames)))
    frames = frames[::step]
    crop = frames[:, a.y0:a.y1, a.x0:a.x1, :]
    H, W = crop.shape[1:3]
    size = (int(round(W * a.scale)), int(round(H * a.scale)))
    ups = [cv2.resize(f, size, interpolation=cv2.INTER_CUBIC) for f in crop]

    ri = {"first": 0, "middle": len(ups) // 2, "last": len(ups) - 1}[a.ref]
    ref = ups[ri]
    ref_g = cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)

    acc, masks, kept = [], [], 0
    ones = np.ones(ref.shape[:2], np.uint8)
    for i, f in enumerate(ups):
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
        warp = np.eye(2, 3, dtype=np.float32)
        if i != ri:
            try:
                cc, warp = cv2.findTransformECC(ref_g, g, warp, cv2.MOTION_AFFINE, crit, None, 5)
            except cv2.error:
                print(f"  frame {i}: ECC gagal, dibuang")
                continue
            if cc < a.min_cc:
                print(f"  frame {i}: cc={cc:.3f} < {a.min_cc}, dibuang")
                continue
        al = cv2.warpAffine(f, warp, size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                            borderMode=cv2.BORDER_CONSTANT)
        m = cv2.warpAffine(ones, warp, size, flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        m = cv2.erode(m, np.ones((5, 5), np.uint8))
        if i != ri:
            sc = float(np.sqrt(abs(np.linalg.det(warp[:, :2]))))
            print(f"  frame {i}: skala={sc:.4f} dx={warp[0,2]:.1f} dy={warp[1,2]:.1f}")
        acc.append(al)
        masks.append(m.astype(bool))
        kept += 1
    print(f"frame digunakan: {kept}/{len(ups)} (langkah {step})")

    stack = np.stack(acc).astype(np.float32)
    mstack = np.stack(masks)
    stack[~mstack] = np.nan
    med = np.nanmedian(stack, axis=0)
    # piksel yang tiada liputan langsung -> guna rujukan
    hole = np.isnan(med)
    med[hole] = ref.astype(np.float32)[hole]
    out = np.clip(med, 0, 255)

    if a.sharpen > 0:
        blur = cv2.GaussianBlur(out, (0, 0), 1.2 * a.scale)
        out = np.clip(out + a.sharpen * (out - blur), 0, 255)
    cv2.imwrite(a.out, cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_RGB2BGR))
    print(f"disimpan {a.out} {size[0]}x{size[1]}")


if __name__ == "__main__":
    main()
