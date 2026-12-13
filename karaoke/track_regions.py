#!/usr/bin/env python3
"""Jejak kawasan sensitif (poster/papan politik) di sepanjang video.

Setiap kawasan ditakrif sebagai poligon dalam satu frame rujukan ("home").
Bagi setiap frame:
  1. padanan SIFT terus ke ciri rujukan di sekitar kawasan -> homografi H_direct
  2. homografi antara frame berturut (KLT, latar belakang) -> H_step
Frame tanpa padanan terus diisi dengan merambat H dari frame terdekat yang ada
padanan (ke depan & ke belakang). Sudut poligon kemudian dilicinkan.

Setiap kawasan boleh ada beberapa frame rujukan (sudut kamera berbeza);
padanan dengan inlier terbanyak dipilih.

Output: JSON {region: [[x,y]*4 | null] per frame} dalam koordinat resolusi penuh.
"""
import json, sys
from multiprocessing import Pool
import cv2
import numpy as np

S = 0.5  # skala analisis (1080x1920 -> 540x960)

def load_cfg(path):
    return json.load(open(path))

def frames_iter(video):
    cap = cv2.VideoCapture(video)
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        yield g
    cap.release()

def grab(video, t):
    cap = cv2.VideoCapture(video)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    cap.release()
    return cv2.cvtColor(cv2.resize(f, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)

_REFS = None
_SIFT = None

def init_worker(refs):
    global _REFS, _SIFT
    _SIFT = cv2.SIFT_create(nfeatures=4000)
    _REFS = []
    for r in refs:
        kp = np.array(r["kp"], np.float32)
        des = np.array(r["des"], np.float32)
        _REFS.append((r["name"], kp, des, np.array(r["poly"], np.float32), r["rid"]))

def direct_match(args):
    idx, g = args
    kp, des = _SIFT.detectAndCompute(g, None)
    out = {}
    if des is None or len(kp) < 10:
        return idx, out
    pts = np.array([k.pt for k in kp], np.float32)
    bf = cv2.BFMatcher(cv2.NORM_L2)
    for name, rkp, rdes, poly, rid in _REFS:
        m = bf.knnMatch(rdes, des, k=2)
        good = [a for a, b in (p for p in m if len(p) == 2) if a.distance < 0.72 * b.distance]
        if len(good) < 12:
            continue
        src = rkp[[a.queryIdx for a in good]]
        dst = pts[[a.trainIdx for a in good]]
        # transformasi keserupaan (anjak+skala+putar): stabil walaupun hanya
        # sebahagian kecil kawasan kelihatan di tepi frame
        A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4.0)
        if A is None or inl.sum() < 12:
            continue
        sc = np.hypot(A[0, 0], A[1, 0])
        if not (0.6 < sc < 1.7):
            continue
        H = np.vstack([A, [0, 0, 1]])
        # kawasan dinyatakan dalam koordinat ref "utama" (ref pertama) melalui
        # poligon setara ref ini; simpan poligon terus
        q = cv2.perspectiveTransform(poly[None], H)[0]
        score = int(inl.sum())
        if name not in out or score > out[name][1]:
            out[name] = (q.tolist(), score, rid)
    return idx, out

def main():
    video, cfgp, outp = sys.argv[1:4]
    cfg = load_cfg(cfgp)
    sift = cv2.SIFT_create(nfeatures=6000)
    refs = []
    for reg in cfg["regions"]:
      for rid, rf in enumerate(reg["refs"]):
        g = grab(video, rf["t"])
        poly = np.array(rf["poly"], np.float32) * S
        # ciri di dalam kawasan + jidar (konteks sekeliling membantu padanan)
        m = np.zeros_like(g)
        x0, y0 = poly.min(0); x1, y1 = poly.max(0)
        pad = rf.get("ctx_pad", 60)
        cv2.rectangle(m, (int(max(0, x0 - pad)), int(max(0, y0 - pad))), (int(x1 + pad), int(y1 + pad)), 255, -1)
        kp, des = sift.detectAndCompute(g, m)
        refs.append({"name": reg["name"], "rid": rid, "kp": [k.pt for k in kp], "des": des.tolist(), "poly": poly.tolist()})
        print(reg["name"], rf["t"], "ref features:", len(kp), flush=True)

    frames = list(frames_iter(video))
    n = len(frames)
    print("frames:", n, flush=True)

    # 1) padanan terus (selari)
    direct = [dict() for _ in range(n)]
    with Pool(4, initializer=init_worker, initargs=(refs,)) as pool:
        for k, (i, d) in enumerate(pool.imap_unordered(direct_match, enumerate(frames), chunksize=16)):
            direct[i] = d
            if k % 500 == 0:
                print("direct", k, flush=True)

    # 2) homografi antara frame berturut (KLT)
    step = [np.eye(3)]
    for i in range(1, n):
        a, b = frames[i - 1], frames[i]
        p0 = cv2.goodFeaturesToTrack(a, 800, 0.01, 8)
        H = None
        if p0 is not None and len(p0) >= 20:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, winSize=(21, 21), maxLevel=4)
            ok = st.ravel() == 1
            if ok.sum() >= 20:
                H, _ = cv2.findHomography(p0[ok], p1[ok], cv2.RANSAC, 3.0)
        step.append(H if H is not None else np.eye(3))
        if i % 2000 == 0:
            print("step", i, flush=True)

    result = {"fps": cfg.get("fps", 30), "n": n, "regions": {}}
    for reg in cfg["regions"]:
        name = reg["name"]
        Hd = [np.array(direct[i][name][0], np.float32) if name in direct[i] else None for i in range(n)]
        have = [i for i in range(n) if Hd[i] is not None]
        print(name, "direct hits:", len(have), "/", n, flush=True)
        fwd = [None] * n; fdist = [10**9] * n
        cur = None; last = -10**9
        for i in range(n):
            if Hd[i] is not None:
                cur = Hd[i]; last = i
            elif cur is not None:
                cur = cv2.perspectiveTransform(cur[None], step[i])[0]
            fwd[i] = cur; fdist[i] = i - last
        bwd = [None] * n; bdist = [10**9] * n
        cur = None; last = 10**9
        for i in range(n - 1, -1, -1):
            if Hd[i] is not None:
                cur = Hd[i]; last = i
            elif cur is not None and i + 1 < n:
                cur = cv2.perspectiveTransform(cur[None], np.linalg.inv(step[i + 1]))[0]
            bwd[i] = cur; bdist[i] = last - i
        corners = np.full((n, 4, 2), np.nan)
        for i in range(n):
            H = fwd[i] if fdist[i] <= bdist[i] else bwd[i]
            if H is None:
                H = fwd[i] if fwd[i] is not None else bwd[i]
            if H is not None:
                corners[i] = H
        # licin: median 5 frame lalu purata 9 frame (kurangkan getaran kotak kabur)
        c = corners.reshape(n, 8)
        sm = c.copy()
        for i in range(n):
            w = c[max(0, i - 2): i + 3]
            sm[i] = np.nanmedian(w, 0) if np.isfinite(w).any() else np.nan
        k = 4
        sm2 = sm.copy()
        for i in range(n):
            w = sm[max(0, i - k): i + k + 1]
            sm2[i] = np.nanmean(w, 0) if np.isfinite(w).any() else np.nan
        out = []
        for i in range(n):
            if np.isfinite(sm2[i]).all():
                out.append((sm2[i].reshape(4, 2) / S).round(1).tolist())
            else:
                out.append(None)
        result["regions"][name] = {"corners": out, "direct": [Hd[i] is not None for i in range(n)]}
    json.dump(result, open(outp, "w"))
    print("saved", outp)

if __name__ == "__main__":
    main()
