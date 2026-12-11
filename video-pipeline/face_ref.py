"""Save the face-recognition embedding (SFace) of one person, picked by a point on their face in an image.

usage: face_ref.py MODELS_DIR IMAGE X Y OUT.npy

The face whose detection box contains (X, Y) is used (or the nearest one). The embedding is what
privacy_track.py compares every detected face against, to know whose face it is.
"""
import json, sys
import cv2
import numpy as np

models, img_path, px, py, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
det = cv2.FaceDetectorYN.create(f"{models}/face_detection_yunet_2023mar.onnx", "", (320, 320), 0.5, 0.3, 5000)
rec = cv2.FaceRecognizerSF.create(f"{models}/face_recognition_sface_2021dec.onnx", "")
im = cv2.imread(img_path)
det.setInputSize((im.shape[1], im.shape[0]))
_, faces = det.detect(im)
if faces is None:
    sys.exit("no face found")

def dist(f):
    x, y, w, h = f[:4]
    inside = x <= px <= x + w and y <= py <= y + h
    return (0 if inside else 1, (x + w / 2 - px) ** 2 + (y + h / 2 - py) ** 2)

f = min(faces, key=dist)
feat = rec.feature(rec.alignCrop(im, f))
np.save(out, feat)
json.dump({"image": img_path, "box": [round(float(v), 1) for v in f[:4]], "score": round(float(f[-1]), 3)},
          open(out.rsplit(".", 1)[0] + ".json", "w"))
print(f"{out}: face box {np.round(f[:4]).astype(int).tolist()} score {f[-1]:.2f}")
