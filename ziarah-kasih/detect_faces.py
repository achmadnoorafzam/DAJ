#!/usr/bin/env python3
"""Kesan muka pada setiap frame video (SCRFD, ONNX Runtime) -> JSON.

Video dinyahkod oleh FFmpeg dengan rotasi automatik dan ditukar ke 30 fps tetap
(CFR) supaya nombor frame sama dengan peringkat render (render_blur.py).

Guna:
  python3 detect_faces.py klip.mp4 det_10g.onnx keluaran.json [--scale 720] [--thresh 0.25]

Model: SCRFD 10G (det_10g.onnx) daripada pakej model sumber terbuka InsightFace.
Hanya pengesanan (bukan pengecaman) muka digunakan.
"""
import argparse
import json
import subprocess
import sys

import numpy as np
import onnxruntime as ort


def probe_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:stream_side_data=rotation", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"][0]
    w, h = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []):
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if abs(rot) in (90, 270):
        w, h = h, w
    return w, h


class SCRFD:
    def __init__(self, model, threads=2):
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        so.inter_op_num_threads = 1
        so.log_severity_level = 3  # senyapkan amaran bentuk output dinamik
        self.sess = ort.InferenceSession(model, so, providers=["CPUExecutionProvider"])
        self.inp = self.sess.get_inputs()[0].name
        self.strides = (8, 16, 32)
        self.na = 2
        self.cache = {}

    def anchors(self, h, w, s):
        key = (h, w, s)
        if key not in self.cache:
            gh, gw = h // s, w // s
            c = np.stack(np.mgrid[:gh, :gw][::-1], axis=-1).astype(np.float32)
            c = (c * s).reshape(-1, 2)
            c = np.stack([c] * self.na, axis=1).reshape(-1, 2)
            self.cache[key] = c
        return self.cache[key]

    def detect(self, bgr, thresh=0.25, nms=0.4):
        h0, w0 = bgr.shape[:2]
        H = (h0 + 31) // 32 * 32
        W = (w0 + 31) // 32 * 32
        img = np.zeros((H, W, 3), np.float32)
        img[:h0, :w0] = bgr[:, :, ::-1]  # BGR -> RGB
        blob = ((img - 127.5) / 128.0).transpose(2, 0, 1)[None]
        outs = self.sess.run(None, {self.inp: blob})
        boxes, scores, kpss = [], [], []
        for i, s in enumerate(self.strides):
            sc = outs[i][:, 0]
            bb = outs[i + 3] * s
            kp = outs[i + 6] * s
            ac = self.anchors(H, W, s)
            pos = np.where(sc >= thresh)[0]
            if len(pos) == 0:
                continue
            c = ac[pos]
            b = bb[pos]
            boxes.append(np.stack([c[:, 0] - b[:, 0], c[:, 1] - b[:, 1],
                                   c[:, 0] + b[:, 2], c[:, 1] + b[:, 3]], axis=-1))
            k = kp[pos].reshape(-1, 5, 2) + c[:, None, :]
            kpss.append(k.reshape(-1, 10))
            scores.append(sc[pos])
        if not boxes:
            return np.zeros((0, 15), np.float32)
        boxes = np.concatenate(boxes)
        scores = np.concatenate(scores)
        kpss = np.concatenate(kpss)
        keep = nms_boxes(boxes, scores, nms)
        return np.concatenate([boxes[keep], scores[keep, None], kpss[keep]], axis=1)


def nms_boxes(b, s, th):
    x1, y1, x2, y2 = b.T
    area = (x2 - x1 + 1) * (y2 - y1 + 1)
    order = s.argsort()[::-1]
    keep = []
    while order.size:
        i = order[0]
        keep.append(i)
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        inter = np.maximum(0, xx2 - xx1 + 1) * np.maximum(0, yy2 - yy1 + 1)
        ovr = inter / (area[i] + area[order[1:]] - inter)
        order = order[1:][ovr <= th]
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("model")
    ap.add_argument("out")
    ap.add_argument("--scale", type=int, default=720, help="lebar frame semasa pengesanan")
    ap.add_argument("--thresh", type=float, default=0.25)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()

    W0, H0 = probe_size(a.video)
    w = a.scale
    h = int(round(H0 * w / W0 / 2)) * 2
    f = W0 / w
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps=30,scale={w}:{h}:flags=area",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    det = SCRFD(a.model, a.threads)
    frames = []
    n = 0
    fs = w * h * 3
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        img = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        d = det.detect(img, a.thresh)
        d[:, :4] *= f
        d[:, 5:] *= f
        frames.append([[round(float(v), 1) if j != 4 else round(float(v), 3)
                        for j, v in enumerate(row)] for row in d])
        n += 1
        if n % 150 == 0:
            print(f"{a.video}: {n} frame", file=sys.stderr, flush=True)
    p.wait()
    json.dump({"video": a.video, "width": W0, "height": H0, "fps": 30, "frames": frames},
              open(a.out, "w"))
    print(f"{a.video}: siap, {n} frame", file=sys.stderr)


if __name__ == "__main__":
    main()
