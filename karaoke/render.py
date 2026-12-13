#!/usr/bin/env python3
"""Render akhir: kaburkan kawasan dijejak + bingkai karaoke (pilihan) + subtitle .ass + audio asal.

Beri "none" sebagai frame.png untuk video asli tanpa bingkai.

  python3 render.py SRC.mp4 track.json frame.png lirik.ass OUT.mp4 [--start S --dur D]
"""
import argparse, json, os, subprocess
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def expand(poly, f):
    c = poly.mean(0)
    return c + (poly - c) * f

def blur_regions(img, polys, person=None, feather=31):
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    for p in polys:
        cv2.fillConvexPoly(mask, expand(np.array(p, np.float32), 1.08).astype(np.int32), 255)
    if not mask.any():
        return img
    ys, xs = np.nonzero(mask)
    x0, x1 = max(0, xs.min() - 60), min(w, xs.max() + 60)
    y0, y1 = max(0, ys.min() - 60), min(h, ys.max() + 60)
    roi = img[y0:y1, x0:x1]
    # pikselkan kasar + Gaussian: teks & wajah tidak boleh dibaca/dikenali
    sw, sh = max(1, (x1 - x0) // 28), max(1, (y1 - y0) // 28)
    small = cv2.resize(roi, (sw, sh), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    bl = cv2.GaussianBlur(bl, (0, 0), 18)
    m = cv2.GaussianBlur(mask[y0:y1, x0:x1], (feather, feather), 0).astype(np.float32) / 255
    if person is not None:
        # orang di hadapan poster kekal jelas
        p = cv2.resize(person, (w, h), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1]
        p = cv2.GaussianBlur(cv2.dilate(p, np.ones((15, 15), np.uint8)), (21, 21), 0).astype(np.float32) / 255
        m = m * (1 - p)
    m = m[..., None]
    out = img.copy()
    out[y0:y1, x0:x1] = (roi * (1 - m) + bl * m).astype(np.uint8)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("track"); ap.add_argument("frame"); ap.add_argument("ass"); ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0); ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--crf", default="20")
    ap.add_argument("--fade", type=float, default=0, help="fade masuk/keluar (saat) untuk klip")
    ap.add_argument("--masks", help="masks.npy dari person_masks.py (pilihan)")
    a = ap.parse_args()
    tr = json.load(open(a.track))
    fps = tr["fps"]
    regs = list(tr["regions"].values())
    W, H = 1080, 1920
    first = int(round(a.start * fps))
    masks = np.load(a.masks, mmap_mode="r") if a.masks else None
    nmax = int(round(a.dur * fps)) if a.dur else tr["n"] - first

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a.start), "-i", a.src] +
                           (["-t", str(a.dur)] if a.dur else []) +
                           ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    fontsdir = os.path.join(HERE, "fonts")
    assf = a.ass.replace("\\", "/").replace(":", "\\:")
    use_frame = a.frame.lower() != "none"
    vf = (("[0:v][1:v]overlay=0:0," if use_frame else "[0:v]") + f"subtitles=filename='{assf}':fontsdir='{fontsdir}',"
          f"setpts=PTS-STARTPTS" +
          (f",fade=in:d={a.fade},fade=out:st={a.dur - a.fade}:d={a.fade}" if a.fade and a.dur else "") +
          ",format=yuv420p[v]")
    af = (["-af", f"afade=in:d={a.fade},afade=out:st={a.dur - a.fade}:d={a.fade}"] if a.fade and a.dur else [])
    enc_cmd = ["ffmpeg", "-v", "error", "-y",
               "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
               ] + (["-i", a.frame] if use_frame else []) + [
               "-ss", str(a.start)] + (["-t", str(a.dur)] if a.dur else []) + ["-i", a.src,
               "-filter_complex", vf.replace("[0:v]", f"[0:v]setpts=PTS+{a.start}/TB[base];[base]"),
               "-map", "[v]", "-map", ("2:a" if use_frame else "1:a"),
               "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-profile:v", "high",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
               ] + af + ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.out]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    fsz = W * H * 3
    i = 0
    while i < nmax:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        idx = min(first + i, tr["n"] - 1)
        polys = [r["corners"][idx] for r in regs if r["corners"][idx] is not None]
        person = None
        if masks is not None and polys:
            # maks ±1 frame: elak kelipan jika segmentasi terlepas satu frame
            person = np.max(masks[max(0, idx - 1): idx + 2], axis=0)
        enc.stdin.write(blur_regions(img, polys, person).tobytes())
        i += 1
        if i % 900 == 0:
            print("frame", i, flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print("done", a.out, i, "frames")

if __name__ == "__main__":
    main()
