#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
detect_overlays.py — kesan notifikasi pop-up & gangguan skrin dalam rakaman skrin telefon.

  python3 detect_overlays.py rakaman.mp4 overlays.json [--card-lum 28:100] [--fps 10]

Apa yang dikesan:
  * cards      : kad notifikasi "heads-up" (WhatsApp/Telegram/toast) — warna kelabu neutral & rata
                 (tema gelap; untuk tema cerah guna --card-lum 200:255). Disimpan dengan tempoh &
                 kotak sempadan (koordinat piksel sumber) supaya build_news.py boleh mengaburkannya
                 jika ia bertindih dengan kawasan video yang dipangkas.
  * anomalies  : tile video teranjak / hilang (skrin tersentuh, Control Centre, "No internet").
  * layout     : tempoh skrin pisah (tile kiri dikesan) vs lain-lain.
  * silence    : audio senyap digital >= 1 s (siaran terputus).

Kandungan notifikasi TIDAK disimpan — hanya masa & koordinat.
"""
import argparse
import json
import subprocess

import numpy as np


def scan_video(src, fps, lum_lo, lum_hi, scale=2):
    W, H = 576 // scale, 1280 // scale
    rows = 900 // scale
    cmd = ["ffmpeg", "-v", "error", "-i", src, "-vf",
           f"fps={fps},scale={W}:{H}:flags=area,crop={W}:{rows}:0:0,format=rgb24", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * rows * 3 * 32)
    res = []
    n = 0
    x0, x1 = 30 // scale, 546 // scale
    while True:
        buf = p.stdout.read(W * rows * 3)
        if len(buf) < W * rows * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(rows, W, 3).astype(np.int16)
        L = f.mean(axis=2)
        neutral = (np.abs(f[..., 0] - f[..., 1]) < 7) & (np.abs(f[..., 1] - f[..., 2]) < 7)
        flat = np.zeros_like(neutral)
        flat[:, 1:] = np.abs(np.diff(L, axis=1)) < 3
        cardpix = neutral & flat & (L > lum_lo) & (L < lum_hi)
        rowfrac = cardpix[:, x0:x1].mean(axis=1)
        lim = 480 // scale
        cr = np.where(rowfrac[10:lim] > 0.55)[0] + 10
        if len(cr) >= 25 // scale * 2:
            ctop, cbot = int(cr.min()), int(cr.max())
            colfrac = cardpix[ctop:cbot + 1].mean(axis=0)
            cc = np.where(colfrac > 0.5)[0]
            cl, crr = (int(cc.min()), int(cc.max())) if len(cc) else (x0, x1)
        else:
            ctop = cbot = cl = crr = -1
        lm = L[:, 10 // scale * 2: 276 // scale].mean(axis=1)
        # tepi atas tile: baris terang selepas >=5 baris hitam (baris tepi anti-alias diabaikan).
        # Antara semua calon, pilih yang diikuti kandungan terang paling berterusan (tile sebenar),
        # supaya pil/sepanduk UI yang pendek (cth "X sent a gift") tidak disangka tile.
        tt, best = -1, 0.8
        for r in range(40 // scale * 2, 600 // scale):
            if lm[r] > 40 and lm[r - 7:r - 1].max() < 12:
                score = float((lm[r:r + 120 // scale * 2] > 15).mean())
                if score > best:
                    tt, best = r, score
        res.append((n / fps, ctop, cbot, cl, crr, tt))
        n += 1
    p.wait()
    return np.array(res, np.float32), scale


def group(mask, t, gap):
    idx = np.where(mask)[0]
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def scan_silence(src, thr_db=-60.0, min_len=1.0):
    sr = 8000
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(sr),
                        "-af", "aresample=async=1:first_pts=0", "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32)
    hop = sr // 10
    nfr = len(x) // hop
    rms = np.sqrt(np.mean(x[:nfr * hop].reshape(nfr, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    out = []
    for g in group(db < thr_db, None, 1):
        a, bb = g[0] * 0.1, (g[-1] + 1) * 0.1
        if bb - a >= min_len:
            out.append({"start": round(a, 2), "end": round(bb, 2)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=10.0)
    ap.add_argument("--card-lum", default="28:100", help="julat kecerahan kad (0-255), cth 200:255 tema cerah")
    a = ap.parse_args()
    lo, hi = map(float, a.card_lum.split(":"))
    g, sc = scan_video(a.src, a.fps, lo, hi)
    t, ctop, cbot, cl, cr, tt = g.T
    dt = 1.0 / a.fps
    cards = []
    for gg in group(cbot >= 0, t, 3):
        s, e = gg[0], gg[-1]
        sl = slice(s, e + 1)
        cards.append({"start": round(float(t[s]), 2), "end": round(float(t[e] + dt), 2),
                      "bbox": [int(cl[sl][cl[sl] >= 0].min() * sc), int(ctop[sl][ctop[sl] >= 0].min() * sc),
                               int((cr[sl].max() + 1) * sc), int((cbot[sl].max() + 1) * sc)],
                      "kind": "notification"})
    # susun atur: tile kiri dikesan?
    has = (tt >= 0) | (cbot >= 0)          # kad notifikasi menutup tepi tile, bukan perubahan susun atur
    mode = float(np.median(tt[tt >= 0])) if (tt >= 0).any() else -1
    layout = []
    for gg in group(has, t, int(2 * a.fps)):
        if len(gg) / a.fps >= 5:
            layout.append({"start": round(float(t[gg[0]]), 2), "end": round(float(t[gg[-1]] + dt), 2),
                           "kind": "split", "tile_top": int(mode * sc)})
    anomalies = []
    card_frames = cbot >= 0
    for L in layout:
        m = (t >= L["start"]) & (t < L["end"])
        bad = m & ~card_frames & ((tt < 0) | (np.abs(tt - mode) > 2))
        for gg in group(bad, t, 3):
            anomalies.append({"start": round(float(t[gg[0]] - dt), 2), "end": round(float(t[gg[-1]] + 2 * dt), 2),
                              "kind": "layout_shift"})
    # tempoh pendek (<60 s) tanpa tile di antara dua tempoh skrin pisah = gangguan skrin penuh
    for A, B in zip(layout, layout[1:]):
        if B["start"] - A["end"] < 60:
            anomalies.append({"start": A["end"], "end": B["start"], "kind": "fullscreen_ui"})
    sil = scan_silence(a.src)
    out = {"source": a.src, "fps_scan": a.fps, "cards": cards, "anomalies": sorted(anomalies, key=lambda d: d["start"]),
           "layout": layout, "silence": sil}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"kad notifikasi: {len(cards)} | anomali: {len(anomalies)} | tempoh skrin pisah: {len(layout)} | senyap: {len(sil)}")
    for c in cards:
        print(f"  notifikasi {c['start']:8.2f}-{c['end']:8.2f}s  bbox={c['bbox']}")
    for an in out["anomalies"]:
        print(f"  {an['kind']:<13} {an['start']:8.2f}-{an['end']:8.2f}s")
    for s in sil:
        print(f"  senyap        {s['start']:8.2f}-{s['end']:8.2f}s")


if __name__ == "__main__":
    main()
