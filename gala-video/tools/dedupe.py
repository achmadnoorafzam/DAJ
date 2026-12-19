import sys, glob, os
import numpy as np
from PIL import Image, ImageOps
files = sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg")))
def dhash(p, n=16):
    im = ImageOps.exif_transpose(Image.open(p)).convert("L").resize((n + 1, n), Image.LANCZOS)
    a = np.asarray(im, dtype=np.int16)
    return (a[:, 1:] > a[:, :-1]).flatten()
info = []
for f in files:
    im = ImageOps.exif_transpose(Image.open(f))
    info.append((os.path.basename(f), im.size, dhash(f)))
n = len(info)
groups, seen = [], set()
for i in range(n):
    if i in seen: continue
    g = [i]; seen.add(i)
    for j in range(i + 1, n):
        if j in seen: continue
        ar_i = info[i][1][0] / info[i][1][1]; ar_j = info[j][1][0] / info[j][1][1]
        d = np.count_nonzero(info[i][2] != info[j][2])
        if d <= 40 and abs(ar_i - ar_j) < 0.05:
            g.append(j); seen.add(j)
    groups.append(g)
for k, g in enumerate(groups):
    print(k, " | ".join(f"{info[i][0]} {info[i][1][0]}x{info[i][1][1]}" for i in g))
