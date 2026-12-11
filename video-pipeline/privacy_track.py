"""Per-frame analysis for privacy blurring (stage 1 of 3: track -> regions -> blur).

For every frame of the clip (decoded exactly like process_clip.sh: autorotate + fps=30:start_time=0, so frame
numbers match the corrected intermediate) this records:

  * faces   - YuNet detections (box, 5 landmarks, score) and, for each, the SFace cosine similarity to every
              reference face in the config (who is this?)
  * planes  - position of a flat object, e.g. a framed photograph: the 4 corners of its picture area, found by
              ECC alignment (homography) against a template image. ECC is started from the previous frame's
              result, and/or from a similarity transform between the face landmarks seen in the template and in
              the frame (when the picture contains a face), and the best correlation is kept.
  * flow    - sparse optical flow (KLT, forward-backward checked) from the previous frame, used later to carry
              regions through frames where nothing was detected (motion blur, partly out of frame, occlusion).

usage: privacy_track.py CONFIG.json SRC.mp4 OUT.npz

CONFIG = {
  "models": "/dir/with/onnx/models",
  "faces":  {"name": "ref_name.npy", ...},                          # embeddings from face_ref.py
  "planes": {"name": {"template": "frame.jpg",                      # image showing the object
                      "quad": [[x, y], [x, y], [x, y], [x, y]],     # picture area in that image (TL, TR, BR, BL)
                      "crop": [x0, y0, x1, y1],                     # template region used for alignment
                      "use":  [[x0, y0, x1, y1], ...],              # rectangles with texture lying on the object
                      "skip": [[x0, y0, x1, y1], ...],              # things in front of it (excluded)
                      "face": "name"}}                              # optional: reference face printed on it
}
"""
import json, subprocess, sys, time
import cv2
import numpy as np

cfg_path, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(cfg_path))
M = cfg["models"]
FPS = 30

det = cv2.FaceDetectorYN.create(f"{M}/face_detection_yunet_2023mar.onnx", "", (320, 320), 0.5, 0.3, 5000)
rec = cv2.FaceRecognizerSF.create(f"{M}/face_recognition_sface_2021dec.onnx", "")
ref_names = list(cfg.get("faces", {}))
refs = [np.load(cfg["faces"][k]) for k in ref_names]


def detect(im):
    det.setInputSize((im.shape[1], im.shape[0]))
    _, f = det.detect(im)
    return [] if f is None else list(f)


def Tr(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)


# ---------------------------------------------------------------- planar objects (ECC templates)
planes = {}
for name, p in cfg.get("planes", {}).items():
    T = cv2.imread(p["template"])
    x0, y0, x1, y1 = p["crop"]
    g = cv2.GaussianBlur(cv2.cvtColor(T, cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32)
    m = np.zeros(g.shape, np.uint8)
    for a, b, c, d in p["use"]:
        m[b:d, a:c] = 255
    for a, b, c, d in p.get("skip", []):
        m[b:d, a:c] = 0
    quad = np.float32(p["quad"])
    lm = None
    if p.get("face"):
        cand =[f for f in detect(T) if cv2.pointPolygonTest(quad, (float(f[0] + f[2] / 2), float(f[1] + f[3] / 2)), False) > 0]
        if cand:
            f = max(cand, key=lambda f: f[2] * f[3])
            lm = f[4:14].reshape(5, 2).astype(np.float32)
    gT = g[y0:y1, x0:x1]; mT = m[y0:y1, x0:x1]
    gh = cv2.resize(gT, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    planes[name] = dict(quad=quad, off=(x0, y0), g=gT, m=mT, gh=gh,
                        mh=cv2.resize(mT, (gh.shape[1], gh.shape[0]), interpolation=cv2.INTER_NEAREST),
                        lm=lm, face=ref_names.index(p["face"]) if p.get("face") else None,
                        area=cv2.contourArea(quad), last=None, last_n=-99)
    print(f"plane {name}: template mask px={int((mT > 0).sum())}, face landmarks={'yes' if lm is not None else 'no'}",
          file=sys.stderr)

CRIT = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
Sd = np.diag([0.5, 0.5, 1.0]); Sdi = np.linalg.inv(Sd)


def quad_ok(q, P, W, H):
    if not np.all(np.isfinite(q)):
        return False
    c = np.round(q).astype(np.int32)
    if not cv2.isContourConvex(c):
        return False
    a = cv2.contourArea(q)
    if not (0.15 * P["area"] < a < 8 * P["area"]):
        return False
    for i in range(4):                                      # corner angles 45..135 deg
        u = q[i - 1] - q[i]; v = q[(i + 1) % 4] - q[i]
        cosang = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9)
        if abs(cosang) > 0.71:
            return False
    # visible fraction of the picture area
    vis = cv2.intersectConvexConvex(q.astype(np.float32), np.float32([[0, 0], [W, 0], [W, H], [0, H]]))[0]
    return vis / a >= 0.2


def ecc(P, gfull, W0):
    """W0: template-full-coords -> frame coords. Returns (cc, W) or None."""
    H, W = gfull.shape
    q0 = cv2.perspectiveTransform(P["quad"][None], W0)[0]
    if not np.all(np.isfinite(q0)):
        return None
    x, y, w, h = cv2.boundingRect(np.round(q0).astype(np.int32))
    ix0, iy0 = max(0, x - w // 2), max(0, y - h // 2)
    ix1, iy1 = min(W, x + w + w // 2), min(H, y + h + h // 2)
    if ix1 - ix0 < 48 or iy1 - iy0 < 48:
        return None
    gI = gfull[iy0:iy1, ix0:ix1]
    tx0, ty0 = P["off"]
    Wc = Tr(-ix0, -iy0) @ W0 @ Tr(tx0, ty0)
    try:
        gIh = cv2.resize(gI, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        Wh = (Sd @ Wc @ Sdi).astype(np.float32)
        _, Wh = cv2.findTransformECCWithMask(P["gh"], gIh, P["mh"], np.full(gIh.shape, 255, np.uint8), Wh,
                                             cv2.MOTION_HOMOGRAPHY, CRIT, 5)
        Wc = (Sdi @ Wh @ Sd).astype(np.float32)
        cc, Wc = cv2.findTransformECCWithMask(P["g"], gI, P["m"], np.full(gI.shape, 255, np.uint8), Wc,
                                              cv2.MOTION_HOMOGRAPHY, CRIT, 5)
    except cv2.error as e:
        if "converge" not in str(e) and "singular" not in str(e).lower():
            print(f"ECC error: {str(e).strip().splitlines()[-1][:160]}", file=sys.stderr)
        return None
    Wf = Tr(ix0, iy0) @ Wc.astype(np.float64) @ Tr(-tx0, -ty0)
    return float(cc), Wf


# ---------------------------------------------------------------- decode
probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:stream_side_data=rotation", "-of", "json", src],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
W, H = probe["width"], probe["height"]
rot = next((sd.get("rotation", 0) for sd in probe.get("side_data_list", []) if "rotation" in sd), 0)
if abs(rot) in (90, 270):
    W, H = H, W
proc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-map", "0:v:0", "-vf",
                         f"fps={FPS}:start_time=0,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
fbytes = W * H * 3

face_rows, flow_chunks, flow_idx = [], [], [0]
plane_out = {k: dict(quad=[], cc=[], src=[], simquad=[]) for k in planes}
prev_small = None
n = 0
t_start = time.time()
while True:
    buf = proc.stdout.read(fbytes)
    if len(buf) < fbytes:
        break
    im = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    # ---- optical flow prev -> cur (half res, stored in full-res coordinates)
    if prev_small is not None:
        p0 = cv2.goodFeaturesToTrack(prev_small, 900, 0.005, 9, blockSize=7)
        if p0 is not None and len(p0) >= 8:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev_small, small, p0, None, winSize=(21, 21), maxLevel=4)
            pb, st2, _ = cv2.calcOpticalFlowPyrLK(small, prev_small, p1, None, winSize=(21, 21), maxLevel=4)
            ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((pb - p0)[:, 0], axis=1) < 0.7)
            flow_chunks.append(np.hstack([p0[ok, 0], p1[ok, 0]]).astype(np.float32) * 2.0)
        else:
            flow_chunks.append(np.zeros((0, 4), np.float32))
    else:
        flow_chunks.append(np.zeros((0, 4), np.float32))
    flow_idx.append(flow_idx[-1] + len(flow_chunks[-1]))
    prev_small = small
    # ---- faces
    faces = detect(im)
    best_for = {}
    for f in faces:
        if f[2] < 20 or f[3] < 20:
            sims = [np.nan] * len(refs)
        else:
            feat = rec.feature(rec.alignCrop(im, f))
            sims = [rec.match(r, feat, cv2.FaceRecognizerSF_FR_COSINE) for r in refs]
        face_rows.append([n, *f[:15].tolist(), *sims])
        for k, s in enumerate(sims):
            if np.isfinite(s) and (k not in best_for or s > best_for[k][0]):
                best_for[k] = (s, f)
    # ---- planes
    gblur = None
    for name, P in planes.items():
        cands = []
        if P["last"] is not None and n - P["last_n"] <= 3:
            cands.append(("track", P["last"]))
        simq = np.full((4, 2), np.nan, np.float32)
        if P["lm"] is not None and P["face"] in best_for:
            s, f = best_for[P["face"]]
            if s >= 0.42 and f[2] >= 40:
                S, _ = cv2.estimateAffinePartial2D(P["lm"], f[4:14].reshape(5, 2).astype(np.float32))
                if S is not None:
                    W0 = np.vstack([S, [0, 0, 1]])
                    simq = cv2.perspectiveTransform(P["quad"][None], W0)[0]
                    cands.append(("face", W0))
        best = None
        if cands:
            if gblur is None:
                gblur = cv2.GaussianBlur(gray, (0, 0), 1.2).astype(np.float32)
            for tag, W0 in cands:
                r = ecc(P, gblur, W0)
                if r is None:
                    continue
                cc, Wf = r
                q = cv2.perspectiveTransform(P["quad"][None], Wf)[0]
                if cc >= 0.78 and quad_ok(q, P, W, H) and (best is None or cc > best[0]):
                    best = (cc, Wf, q, tag)
        if best is not None:
            P["last"], P["last_n"] = best[1], n
            plane_out[name]["quad"].append(best[2]); plane_out[name]["cc"].append(best[0])
            plane_out[name]["src"].append(best[3])
        else:
            plane_out[name]["quad"].append(np.full((4, 2), np.nan, np.float32)); plane_out[name]["cc"].append(np.nan)
            plane_out[name]["src"].append("")
        plane_out[name]["simquad"].append(simq)
    n += 1
    if n % 150 == 0:
        print(f"{src.split('/')[-1]}: {n} frames, {n / (time.time() - t_start):.1f} fps", file=sys.stderr)
proc.wait()

res = dict(W=W, H=H, frames=n, fps=FPS, ref_names=np.array(ref_names),
           faces=np.array(face_rows, np.float32).reshape(-1, 16 + len(refs)),
           flow=np.vstack(flow_chunks) if flow_chunks else np.zeros((0, 4), np.float32),
           flow_idx=np.array(flow_idx, np.int64))
for name, d in plane_out.items():
    res[f"plane_{name}_quad"] = np.array(d["quad"], np.float32)
    res[f"plane_{name}_cc"] = np.array(d["cc"], np.float32)
    res[f"plane_{name}_src"] = np.array(d["src"])
    res[f"plane_{name}_simquad"] = np.array(d["simquad"], np.float32)
np.savez_compressed(out, **res)
found = {k: int(np.isfinite(res[f"plane_{k}_cc"]).sum()) for k in planes}
print(f"{src.split('/')[-1]}: frames={n} faces={len(face_rows)} planes found={found} "
      f"time={time.time() - t_start:.0f}s", file=sys.stderr)
