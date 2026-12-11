"""Build per-frame blur regions from privacy_track.py output (stage 2 of 3: track -> regions -> blur).

* face targets : frames where the reference person is recognised (SFace similarity >= min_sim, plus a
                 position-consistency check) are anchors; the face box is lightly smoothed in time.
* plane targets: frames where ECC found the picture area (correlation >= min_cc) are anchors.
* Between anchors the region is carried forward from the previous anchor AND backward from the next one with
  the local optical flow (similarity transform fitted to the KLT tracks around the region) and the two
  estimates are cross-faded. Before the first / after the last anchor of a sighting it is carried one way
  until it has left the picture, so a face or photo entering or leaving at the frame edge stays covered.
  A carried region that stays out of view for > OUT_MAX frames is dropped (the camera has turned away).
* Carried regions grow with the distance to the nearest anchor (they are less certain), and a face cut by the
  picture edge (truncated detection box) is given the size of the nearby complete detections.

usage: privacy_regions.py TRACK.npz TARGETS.json OUT_regions.json

TARGETS.json = {"targets": [
  {"name": "portrait", "kind": "plane", "plane": "portrait", "min_cc": 0.8,
   "margin": 0.09, "feather": 0.02, "block": 6},
  {"name": "woman", "kind": "face", "ref": "woman", "min_sim": 0.36,
   "scale_w": 1.6, "scale_h": 1.65, "shift_y": -0.06, "feather": 0.06, "block": 6,
   "frames": [first, last]}            # optional: only consider this frame range
]}
Output: {"W":..,"H":..,"frames":N,"regions":[[shape, ...] per frame]}, where a shape is
  {"type": "poly", "pts": [[x, y], ...], "feather": px, "block": px}   or
  {"type": "ellipse", "c": [x, y], "ax": [rx, ry], "feather": px, "block": px}
"""
import json, sys
import cv2
import numpy as np

trk_path, tgt_path, out_path = sys.argv[1:4]
T = np.load(trk_path, allow_pickle=False)
W, H, N = int(T["W"]), int(T["H"]), int(T["frames"])
flow, fidx = T["flow"], T["flow_idx"]
refs = list(T["ref_names"])
faces = T["faces"]
OUT_MAX = 20          # frames a carried region may stay out of view before it is dropped
NEIGH = (2.5, 5.0)    # neighbourhood sizes (x region size) used to pick flow tracks
GROW_FACE, GROW_MAX_FACE = 0.025, 0.5      # carried face ellipse: +2.5 % radius per frame from an anchor, max +50 %
GROW_PLANE, GROW_MAX_PLANE = 0.004, 0.08   # carried picture area: margin +0.4 % of its size per frame, max +8 %


def flow_pairs(t):
    """KLT correspondences frame t-1 -> frame t (full-res coords)."""
    return flow[fidx[t]:fidx[t + 1]]


def step(pts, t_from, t_to):
    """Carry points (Kx2) one frame forward (t_to = t_from+1) or backward (t_to = t_from-1)."""
    if t_to == t_from + 1:
        fp = flow_pairs(t_to); a, b = fp[:, :2], fp[:, 2:]
    else:
        fp = flow_pairs(t_from); a, b = fp[:, 2:], fp[:, :2]
    if len(a) < 6:
        return pts
    c = pts.mean(axis=0)
    size = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]), 40.0)
    for k in NEIGH + (None,):
        if k is None:
            sel = np.ones(len(a), bool)
        else:
            r = size * k / 2
            sel = (np.abs(a[:, 0] - c[0]) < r) & (np.abs(a[:, 1] - c[1]) < r)
        if sel.sum() >= 8:
            break
    if sel.sum() < 4:
        return pts
    S, inl = cv2.estimateAffinePartial2D(a[sel], b[sel], method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if S is None:
        d = np.median(b[sel] - a[sel], axis=0)
        return pts + d
    return pts @ S[:, :2].T + S[:, 2]


def in_view(pts, slack=0.3):
    x0, y0 = pts.min(axis=0); x1, y1 = pts.max(axis=0)
    mx, my = (x1 - x0) * slack, (y1 - y0) * slack
    return x1 > -mx and y1 > -my and x0 < W + mx and y0 < H + my


def carry(start_pts, t0, direction, stop):
    """Carry from anchor frame t0 in +1/-1 direction up to (not including) frame `stop`.
    Returns {t: pts} for frames while the region is (nearly) in view."""
    res, pts, out = {}, start_pts.copy(), 0
    t = t0
    while t + direction != stop and 0 <= t + direction < N:
        pts = step(pts, t, t + direction)
        t += direction
        if in_view(pts):
            out = 0
        else:
            out += 1
            if out > OUT_MAX:
                break
        res[t] = pts.copy()
    return res


def fill(anchors):
    """anchors: {t: Kx2 points}. Returns ({t: Kx2}, {t: frames to nearest anchor}) for all covered frames."""
    ts = sorted(anchors)
    full = dict(anchors)
    dist = {t: 0 for t in ts}
    if not ts:
        return full, dist
    # tails
    for t, p in carry(anchors[ts[0]], ts[0], -1, -1).items():
        if t not in full:
            full[t] = p; dist[t] = ts[0] - t
    for t, p in carry(anchors[ts[-1]], ts[-1], +1, N).items():
        if t not in full:
            full[t] = p; dist[t] = t - ts[-1]
    # gaps
    for a, b in zip(ts[:-1], ts[1:]):
        if b - a <= 1:
            continue
        fw = carry(anchors[a], a, +1, b)
        bw = carry(anchors[b], b, -1, a)
        for t in range(a + 1, b):
            f, g = fw.get(t), bw.get(t)
            if f is not None and g is not None:
                u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
                full[t] = (1 - u) * f + u * g; dist[t] = min(t - a, b - t)
            elif f is not None:
                full[t] = f; dist[t] = t - a
            elif g is not None:
                full[t] = g; dist[t] = b - t
    return full, dist


def smooth_runs(anchors, sigma=1.0):
    """Light temporal smoothing of anchor points inside runs of consecutive frames."""
    ts = sorted(anchors)
    out = {}
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    for t in ts:
        acc, wsum = 0, 0
        for d, w in zip(range(-r, r + 1), k):
            p = anchors.get(t + d)
            if p is not None:
                acc = acc + w * p; wsum += w
        out[t] = acc / wsum
    return out


def offset_poly(q, d):
    """Move every edge of a convex polygon outward by d pixels."""
    q = np.asarray(q, np.float64)
    n = len(q)
    if cv2.contourArea(q.astype(np.float32), oriented=True) < 0:
        q = q[::-1]
    lines = []
    for i in range(n):
        p, r = q[i], q[(i + 1) % n]
        e = r - p; e /= np.linalg.norm(e) + 1e-9
        nrm = np.array([e[1], -e[0]])                      # outward for counter-clockwise (image coords)
        lines.append((p + nrm * d, e))
    res = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        A = np.array([e1, -e2]).T
        if abs(np.linalg.det(A)) < 1e-6:
            res.append(p2)
            continue
        s = np.linalg.solve(A, p2 - p1)
        res.append(p1 + s[0] * e1)
    return np.array(res)


regions = [[] for _ in range(N)]
report = {}
cfg = json.load(open(tgt_path))
for tg in cfg["targets"]:
    name = tg["name"]
    f0, f1 = tg.get("frames", [0, N - 1])
    if tg["kind"] == "plane":
        q = T[f"plane_{tg['plane']}_quad"]; cc = T[f"plane_{tg['plane']}_cc"]
        anchors = {t: q[t].astype(np.float64) for t in range(N)
                   if f0 <= t <= f1 and np.isfinite(cc[t]) and cc[t] >= tg.get("min_cc", 0.8)}
        anchors = smooth_runs(anchors, tg.get("smooth", 1.0))
        full, dist = fill(anchors)
        for t, pts in full.items():
            size = np.sqrt(abs(cv2.contourArea(pts.astype(np.float32))))
            grow = min(GROW_MAX_PLANE, GROW_PLANE * dist[t])         # less certain the longer it is carried
            poly = offset_poly(pts, (tg.get("margin", 0.09) + grow) * size)
            regions[t].append({"type": "poly", "name": name, "pts": np.round(poly, 1).tolist(),
                               "feather": round(tg.get("feather", 0.02) * size, 1),
                               "block": round(max(4.0, size / tg.get("block", 6)), 1)})
    else:
        k = refs.index(tg["ref"])
        sim = faces[:, 16 + k]
        cand = {}
        for row, s in zip(faces, sim):
            t = int(row[0])
            if f0 <= t <= f1 and np.isfinite(s) and s >= tg.get("min_sim", 0.36):
                if t not in cand or s > cand[t][0]:
                    cand[t] = (s, row)
        # a face cut by the picture edge gets a truncated box: give it the size of the nearby full detections
        boxes ={t: row[1:5].astype(np.float64) for t, (s, row) in cand.items()}
        def cut(b):
            x, y, w, h = b
            return x <= 2, y <= 2, x + w >= W - 2, y + h >= H - 2
        full_ts = np.array([t for t, b in boxes.items() if not any(cut(b))])
        anchors = {}
        for t, (x, y, w, h) in boxes.items():
            cl, ct, cr, cb = cut((x, y, w, h))
            if (cl or ct or cr or cb) and len(full_ts):
                near = full_ts[np.abs(full_ts - t) <= 60]
                near = near if len(near) else full_ts
                wm = float(np.median([boxes[u][2] for u in near])); hm = float(np.median([boxes[u][3] for u in near]))
                if cl and w < wm: x, w = x + w - wm, wm
                if cr and w < wm: w = wm
                if ct and h < hm: y, h = y + h - hm, hm
                if cb and h < hm: h = hm
            anchors[t] = np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], np.float64)
        # consistency: drop anchors far from their neighbours' positions (a wrongly recognised person)
        ts = sorted(anchors)
        bad = set()
        for i, t in enumerate(ts):
            nb = [u for u in ts[max(0, i - 3):i + 4] if u != t and abs(u - t) <= 15]
            if len(nb) < 2:
                continue
            c = anchors[t].mean(axis=0); size = np.ptp(anchors[t][:, 0])
            dev = [np.linalg.norm(anchors[u].mean(axis=0) - c) for u in nb]
            if np.median(dev) > 1.5 * size + 4 * np.median([abs(u - t) for u in nb]):
                bad.add(t)
        for t in bad:
            anchors.pop(t)
        anchors = smooth_runs(anchors, tg.get("smooth", 1.0))
        full, dist = fill(anchors)
        for t, pts in full.items():
            x0, y0 = pts.min(axis=0); x1, y1 = pts.max(axis=0)
            w, h = x1 - x0, y1 - y0
            grow = 1 + min(GROW_MAX_FACE, GROW_FACE * dist[t])       # less certain the longer it is carried
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + tg.get("shift_y", -0.06) * h
            rx, ry = w * tg.get("scale_w", 1.6) / 2 * grow, h * tg.get("scale_h", 1.65) / 2 * grow
            size = np.sqrt(w * h)
            regions[t].append({"type": "ellipse", "name": name, "c": [round(cx, 1), round(cy, 1)],
                               "ax": [round(rx, 1), round(ry, 1)],
                               "feather": round(tg.get("feather", 0.06) * size, 1),
                               "block": round(max(4.0, size / tg.get("block", 6)), 1)})
        report[name + "_rejected"] = len(bad)
    report[name] = dict(anchors=len(anchors), covered=len(full),
                        first=min(full) if full else None, last=max(full) if full else None)
json.dump({"W": W, "H": H, "frames": N, "regions": regions}, open(out_path, "w"))
print(json.dumps(report))
