#!/usr/bin/env python3
"""Semak kebocoran kaburan pada video AKHIR (selepas render).

Pengesan muka (SCRFD) dijalankan semula pada video keluaran. Setiap muka yang dikesan
dipetakan kembali ke frame sumber mengikut garis masa edit.json, lalu dikelaskan:

  BOCOR  muka masih dapat dikesan di dalam elips kaburan, atau sepadan dengan trek yang
         sepatutnya dikaburkan (label "blur")
  ok     sepadan dengan trek yang memang tidak dikaburkan (Datuk, rombongan, dll.)
  ?      tiada padanan trek - semak sendiri dalam helaian kenalan

Laporan: ringkasan dalam terminal + helaian kenalan JPEG dalam folder --report:
  bocor_dan_tidak_pasti.jpg  semua muka BOCOR / ? (sepatutnya kosong)
  trek_ok.jpg                satu contoh bagi setiap trek "ok" untuk disahkan dengan mata
Folder laporan mengandungi muka orang: simpan di luar repo, jangan kongsi.

Guna:
  python3 check_blur.py keluaran.mp4 edit.json --src SUMBER --work KERJA --tracks TREK \\
      --labels labels --model det_10g.onnx --report LAPORAN [--every 3] [--thresh 0.3]
"""
import argparse
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blur_faces import box_to_ellipse  # noqa: E402
from compose import PhotoSeg, smooth, W, H  # noqa: E402
from detect_faces import SCRFD  # noqa: E402

DET_W = 720


def blurred_ids(labels):
    out = set()
    for e in labels["blur"]:
        if isinstance(e, dict):
            out |= set(e["ids"])
        elif isinstance(e, list):
            out |= set(e)
        else:
            out.add(e)
    return out


def in_ellipse(x, y, e, grow=1.15):
    cx, cy, ax, ay = e
    return ((x - cx) / (ax * grow)) ** 2 + ((y - cy) / (ay * grow)) ** 2 <= 1.0


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def photo_xform(ps, i):
    """Sama seperti PhotoSeg.frames(): pulangkan (x0, y0, s) untuk frame i."""
    (ax, ay, az), (bx, by, bz) = ps.path
    ih, iw = ps.img.shape[:2]
    t = smooth(i / max(1, ps.n - 1))
    cx, cy, z = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
    ww = ps.base_w / z * ps.k
    s = W / ww
    hh = H / s
    x0 = min(max(cx * ps.k - ww / 2, 0), iw - ww)
    y0 = min(max(cy * ps.k - hh / 2, 0), ih - hh)
    return x0, y0, s


def sheet(items, path, cols=10, tw=150):
    if not items:
        return
    tiles = []
    for img, lab in items:
        t = cv2.resize(img, (tw, tw), interpolation=cv2.INTER_AREA)
        t = cv2.copyMakeBorder(t, 0, 22, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0))
        cv2.putText(t, lab, (3, tw + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
        tiles.append(t)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]
    cv2.imwrite(path, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("edit")
    ap.add_argument("--src", required=True)
    ap.add_argument("--work", required=True, help="folder ell_<id>.json")
    ap.add_argument("--tracks", required=True, help="folder <id>.json daripada track_faces.py")
    ap.add_argument("--labels", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--every", type=int, default=3)
    ap.add_argument("--thresh", type=float, default=0.3)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(a.report, exist_ok=True)

    E = json.load(open(a.edit))
    xf = E.get("xfade", 15)
    segs = []
    for d in E["segments"]:
        if "photo" in d:
            ps = PhotoSeg(d, a.src, a.work)
            segs.append({"d": d, "n": ps.n, "photo": ps,
                         "ell": [box_to_ellipse(b, d.get("blur_scale", 1.15)) for b in d.get("blur_boxes", [])]})
        else:
            segs.append({"d": d, "n": d["out"] - d["in"] + d.get("hold", 0)})
    starts, t = [], 0
    for i, s in enumerate(segs):
        starts.append(t)
        t += s["n"] - (xf if i < len(segs) - 1 else 0)
    total = t

    data = {}
    for s in segs:
        key = s["d"].get("blur")
        if key and key not in data:
            T = json.load(open(os.path.join(a.tracks, f"{key}.json")))
            byf = {}
            for tid, tr in T["tracks"].items():
                for f, b in zip(tr["f"], tr["b"]):
                    byf.setdefault(f, []).append((int(tid), b))
            data[key] = (json.load(open(os.path.join(a.work, f"ell_{key}.json"))), byf,
                         blurred_ids(json.load(open(os.path.join(a.labels, f"{key}.json")))))

    def classify(f, box):
        """Kelas bagi satu muka pada frame keluaran f (semak semua segmen yang aktif)."""
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        labs = []
        for i, s in enumerate(segs):
            k = f - starts[i]
            if not 0 <= k < s["n"]:
                continue
            d = s["d"]
            if "photo" in s:
                x0, y0, sc = photo_xform(s["photo"], k)
                px, py = (x / sc + x0) / s["photo"].k, (y / sc + y0) / s["photo"].k
                if any(in_ellipse(px, py, e) for e in s["ell"]):
                    labs.append(("BOCOR", f"foto s{i}"))
                else:
                    labs.append(("ok", f"foto s{i}"))
                continue
            key = d.get("blur")
            if not key:
                labs.append(("ok", f"s{i} tanpa-kabur"))
                continue
            ell, byf, bl = data[key]
            sf = d["in"] + min(k, d["out"] - d["in"] - 1)
            if any(in_ellipse(x, y, e) for e in ell.get(str(sf), [])):
                labs.append(("BOCOR", f"{key}:{sf} dlm-elips"))
                continue
            best, bt = 0.0, None
            for tid, b in byf.get(sf, []):
                v = iou(box, b)
                if v > best:
                    best, bt = v, tid
            if bt is not None and best > 0.3:
                labs.append(("BOCOR" if bt in bl else "ok", f"{key}#{bt}"))
            else:
                labs.append(("?", f"{key}:{sf}"))
        if any(c == "ok" for c, _ in labs):
            return [lab for lab in labs if lab[0] == "ok"][0]
        if any(c == "BOCOR" for c, _ in labs):
            return [lab for lab in labs if lab[0] == "BOCOR"][0]
        return labs[0] if labs else ("?", "tiada-segmen")

    det = SCRFD(a.model, a.threads)
    dh = int(round(H * DET_W / W / 2)) * 2
    fct = W / DET_W
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    fs = W * H * 3
    counts = {"ok": 0, "BOCOR": 0, "?": 0}
    flagged, ok_tracks = [], {}
    f = 0
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        if f % a.every == 0:
            img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            small = cv2.resize(img, (DET_W, dh), interpolation=cv2.INTER_AREA)
            for r in det.detect(small, a.thresh):
                box = [float(v) * fct for v in r[:4]]
                if box[2] - box[0] < 14:
                    continue
                c, lab = classify(f, box)
                counts[c] += 1
                pad = 0.35 * (box[2] - box[0])
                x1, y1 = int(max(0, box[0] - pad)), int(max(0, box[1] - pad))
                x2, y2 = int(min(W, box[2] + pad)), int(min(H, box[3] + pad))
                crop = img[y1:y2, x1:x2].copy()
                tag = f"{f} {c} {r[4]:.2f} {lab}"
                if c != "ok":
                    flagged.append((crop, tag))
                elif lab not in ok_tracks:
                    ok_tracks[lab] = (crop, tag)
        f += 1
    p.wait()
    print(f"{f} frame dibaca (jangkaan {total}); disemak setiap {a.every} frame")
    print(f"muka dikesan: ok={counts['ok']}  BOCOR={counts['BOCOR']}  tidak-pasti={counts['?']}")
    for crop, tag in flagged[:60]:
        print("  ", tag)
    sheet(flagged, os.path.join(a.report, "bocor_dan_tidak_pasti.jpg"))
    sheet(list(ok_tracks.values()), os.path.join(a.report, "trek_ok.jpg"))
    print(f"trek ok ({len(ok_tracks)}): " + ", ".join(sorted(ok_tracks)))
    sys.exit(1 if counts["BOCOR"] else 0)


if __name__ == "__main__":
    main()
