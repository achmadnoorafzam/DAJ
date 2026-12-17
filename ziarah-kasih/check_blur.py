#!/usr/bin/env python3
"""Semak kebocoran kaburan pada video AKHIR (selepas render).

Pengesan muka (SCRFD) dijalankan semula pada video keluaran. Setiap muka yang dikesan
dipetakan kembali ke frame sumber mengikut garis masa edit.json, lalu dikelaskan:

  BOCOR  muka yang sepatutnya kabur tetapi sebahagiannya di luar elips kaburan, atau
         sepadan dengan trek berlabel "blur" yang langsung tidak dilitupi
  kabur  >= 90% kotak muka berada di dalam elips kaburan. Pengesan masih boleh "nampak"
         bentuk kepala yang telah dikaburkan (skor rendah), tetapi butiran muka sudah tiada.
  ok     sepadan dengan trek yang memang tidak dikaburkan (Datuk, rombongan, dll.)
  ?      tiada padanan trek (contoh: gambar/patung di dinding, tekstur) - semak dengan mata

Laporan: ringkasan dalam terminal + helaian kenalan JPEG dalam folder --report:
  bocor_dan_tidak_pasti.jpg  semua muka BOCOR (dahulu) dan ? (ikut skor)
  kabur_contoh.jpg           sampel muka "kabur" - sahkan tiada identiti yang terlihat
  trek_ok.jpg                satu contoh bagi setiap trek "ok"
Folder laporan mengandungi muka orang: simpan di luar repo, jangan kongsi.
Kod keluar 1 jika ada BOCOR.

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
MIN_COVER = 0.9
ORDER = ("ok", "kabur", "BOCOR", "?")
# Keutamaan semasa larut silang (dua segmen aktif): padanan trek "ok" menang, kemudian kabur,
# BOCOR, ?. Muka daripada segmen tanpa data kaburan / foto tidak dapat disahkan dengan trek,
# jadi ia paling rendah supaya tidak menyembunyikan kebocoran segmen yang satu lagi.
P_UNVERIFIED = 9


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


def coverage(box, ells, to_src=None, n=12):
    """Pecahan titik grid dalam 80% tengah kotak muka yang terletak di dalam elips kaburan."""
    if not ells:
        return 0.0
    x1, y1, x2, y2 = box
    mx, my = 0.1 * (x2 - x1), 0.1 * (y2 - y1)
    hit = 0
    for v in np.linspace(y1 + my, y2 - my, n):
        for u in np.linspace(x1 + mx, x2 - mx, n):
            px, py = to_src(u, v) if to_src else (u, v)
            hit += any(in_ellipse(px, py, e, grow=1.0) for e in ells)
    return hit / (n * n)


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
        elif "card" in d:
            segs.append({"d": d, "n": d["frames"], "card": True})
        else:
            segs.append({"d": d, "n": d["out"] - d["in"] + d.get("hold", 0)})
    xfs = [0] + [segs[i]["d"].get("xfade", xf) for i in range(1, len(segs))]
    starts, t = [], 0
    for i, s in enumerate(segs):
        starts.append(t)
        t += s["n"] - (xfs[i + 1] if i < len(segs) - 1 else 0)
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
            if "card" in s:  # kad branding: tiada orang sebenar untuk dikaburkan
                labs.append(("ok", f"kad s{i}", P_UNVERIFIED))
                continue
            if "photo" in s:
                x0, y0, sc = photo_xform(s["photo"], k)
                kk = s["photo"].k

                def to_src(u, v):
                    return (u / sc + x0) / kk, (v / sc + y0) / kk
                cov = coverage(box, s["ell"], to_src)
                px, py = to_src(x, y)
                if cov >= MIN_COVER:
                    labs.append(("kabur", f"foto s{i}"))
                elif any(in_ellipse(px, py, e) for e in s["ell"]):
                    labs.append(("BOCOR", f"foto s{i} liputan {cov:.0%}"))
                else:  # satu contoh bagi setiap kedudukan dalam foto
                    labs.append(("ok", f"foto s{i} @{int(px) // 150},{int(py) // 150}", P_UNVERIFIED))
                continue
            key = d.get("blur")
            if not key:
                labs.append(("ok", f"s{i} tanpa-kabur", P_UNVERIFIED))
                continue
            ell, byf, bl = data[key]
            sf = d["in"] + min(k, d["out"] - d["in"] - 1)
            ells = ell.get(str(sf), [])
            cov = coverage(box, ells)
            if cov >= MIN_COVER:
                labs.append(("kabur", f"{key}:{sf}"))
                continue
            if any(in_ellipse(x, y, e) for e in ells):
                labs.append(("BOCOR", f"{key}:{sf} liputan {cov:.0%}"))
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
        if not labs:
            return ("?", "tiada-segmen")
        best = min(labs, key=lambda lab: lab[2] if len(lab) > 2 else ORDER.index(lab[0]))
        other = [lab for lab in labs if len(lab) > 2]
        if best[0] == "BOCOR" and other:
            # larut silang: muka daripada segmen yang satu lagi mungkin kebetulan bertindih
            # dengan elips kaburan - tidak dapat dipastikan secara automatik, semak dengan mata
            return "?", f"{best[1]} / silang {other[0][1]}"
        return best[0], best[1]

    det = SCRFD(a.model, a.threads)
    dh = int(round(H * DET_W / W / 2)) * 2
    fct = W / DET_W
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    fs = W * H * 3
    counts = {c: 0 for c in ORDER}
    flagged, blurred, ok_tracks = [], [], {}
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
                if c in ("BOCOR", "?"):
                    flagged.append((crop, tag, c, float(r[4])))
                elif c == "kabur":
                    blurred.append((crop, tag))
                elif lab not in ok_tracks:
                    ok_tracks[lab] = (crop, tag)
        f += 1
    p.wait()
    print(f"{f} frame dibaca (jangkaan {total}); disemak setiap {a.every} frame")
    print("muka dikesan: " + "  ".join(f"{c}={counts[c]}" for c in ORDER))
    flagged.sort(key=lambda it: (it[2] != "BOCOR", -it[3]))
    for _, tag, _, _ in flagged[:60]:
        print("  ", tag)
    sheet([(c, t) for c, t, _, _ in flagged], os.path.join(a.report, "bocor_dan_tidak_pasti.jpg"))
    if blurred:
        idx = np.linspace(0, len(blurred) - 1, min(40, len(blurred))).round().astype(int)
        sheet([blurred[i] for i in sorted(set(idx))], os.path.join(a.report, "kabur_contoh.jpg"))
    sheet(list(ok_tracks.values()), os.path.join(a.report, "trek_ok.jpg"))
    print(f"ok ({len(ok_tracks)}): " + ", ".join(sorted(ok_tracks)))
    sys.exit(1 if counts["BOCOR"] else 0)


if __name__ == "__main__":
    main()
