#!/usr/bin/env python3
"""Topeng orang setiap frame (MediaPipe selfie_multiclass_256x256) supaya orang yang
berdiri di hadapan poster TIDAK ikut dikaburkan.

  python3 person_masks.py SRC.mp4 selfie_multiclass_256x256.tflite masks.npy

Output: memmap uint8 (N, 480, 270) = kebarangkalian orang x255 untuk frame 1080x1920 /4.
Model: https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
"""
import sys
from multiprocessing import Pool
import cv2
import numpy as np

MW, MH = 270, 480
_seg = None

def init(model):
    global _seg
    import mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    _seg = (mp, vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=mpt.BaseOptions(model_asset_path=model), output_category_mask=True)))

def work(args):
    i, frame = args
    mp, seg = _seg
    out = np.zeros((MH, MW), np.uint8)
    # dua tetingkap bertindih (atas & bawah) supaya resolusi model mencukupi
    for y0, y1 in ((0, 1100), (820, 1920)):
        crop = cv2.cvtColor(frame[y0:y1], cv2.COLOR_BGR2RGB)
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop)))
        m = (r.category_mask.numpy_view().squeeze() > 0).astype(np.uint8) * 255
        m = cv2.resize(m, (MW, (y1 - y0) // 4), interpolation=cv2.INTER_LINEAR)
        out[y0 // 4: y0 // 4 + m.shape[0]] = np.maximum(out[y0 // 4: y0 // 4 + m.shape[0]], m)
    return i, out

def frames(video):
    cap = cv2.VideoCapture(video)
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        yield i, f
        i += 1

def main():
    video, model, outp = sys.argv[1:4]
    n = int(cv2.VideoCapture(video).get(cv2.CAP_PROP_FRAME_COUNT))
    mm = np.lib.format.open_memmap(outp, mode="w+", dtype=np.uint8, shape=(n, MH, MW))
    with Pool(4, initializer=init, initargs=(model,)) as pool:
        for k, (i, m) in enumerate(pool.imap_unordered(work, frames(video), chunksize=8)):
            if i < n:
                mm[i] = m
            if k % 1000 == 0:
                print("mask", k, "/", n, flush=True)
    mm.flush()
    print("saved", outp)

if __name__ == "__main__":
    main()
