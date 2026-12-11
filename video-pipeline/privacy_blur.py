"""Frame server: irreversible privacy blur of per-frame regions (stage 3 of 3: track -> regions -> blur).

stdin  : raw yuv420p16le frames (W x H)
stdout : same frames with every region of that frame blurred
argv   : W H regions.json        (from privacy_regions.py; frame numbers = order of frames on stdin)

Blur: the area is reduced to blocks of `block` px (area average, which discards the detail for good),
enlarged again with bilinear interpolation and smoothed with a Gaussian, so it looks like a soft blur
rather than a mosaic. The mask edge is feathered (`feather` px) so there is no hard outline. Y is processed at
full resolution and U/V at half resolution with the same geometry.
"""
import json, sys
import cv2
import numpy as np

W, H = int(sys.argv[1]), int(sys.argv[2])
R = json.load(open(sys.argv[3]))
if (R["W"], R["H"]) != (W, H):
    sys.exit(f"regions are for {R['W']}x{R['H']}, frames are {W}x{H}")
regions = R["regions"]
ys, cs = W * H, (W // 2) * (H // 2)
fbytes = (ys + 2 * cs) * 2


def shape_mask(shape, x0, y0, w, h, s):
    """Anti-aliased filled shape (scale s: 1 for luma, 0.5 for chroma) in a w x h crop at (x0, y0)."""
    SUB = 4                                         # sub-pixel precision for cv2 drawing
    m = np.zeros((h, w), np.float32)
    if shape["type"] == "poly":
        p = (np.array(shape["pts"]) * s - [x0, y0]) * (1 << SUB)
        cv2.fillPoly(m, [np.round(p).astype(np.int32)], 1.0, cv2.LINE_AA, SUB)
    else:
        c = (np.array(shape["c"]) * s - [x0, y0]) * (1 << SUB)
        ax = np.array(shape["ax"]) * s * (1 << SUB)
        cv2.ellipse(m, tuple(np.round(c).astype(int)), tuple(np.maximum(np.round(ax).astype(int), 1)),
                    0, 0, 360, 1.0, -1, cv2.LINE_AA, SUB)
    return m


def bbox(shape, s):
    if shape["type"] == "poly":
        p = np.array(shape["pts"]) * s
        return p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()
    c = np.array(shape["c"]) * s; ax = np.array(shape["ax"]) * s
    return c[0] - ax[0], c[1] - ax[1], c[0] + ax[0], c[1] + ax[1]


def blur_plane(plane, shape, s, neutral):
    ph, pw = plane.shape
    feather = max(1.0, shape["feather"] * s)
    block = max(2.0, shape["block"] * s)
    pad = int(3 * feather + 2 * block) + 2
    bx0, by0, bx1, by1 = bbox(shape, s)
    x0, y0 = max(0, int(bx0) - pad), max(0, int(by0) - pad)
    x1, y1 = min(pw, int(np.ceil(bx1)) + pad), min(ph, int(np.ceil(by1)) + pad)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    crop = plane[y0:y1, x0:x1].astype(np.float32)
    h, w = crop.shape
    sw, sh = max(1, int(round(w / block))), max(1, int(round(h / block)))
    small = cv2.resize(crop, (sw, sh), interpolation=cv2.INTER_AREA)
    big = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    big = cv2.GaussianBlur(big, (0, 0), block * 0.6)
    m = shape_mask(shape, x0, y0, w, h, s)
    m = cv2.GaussianBlur(m, (0, 0), feather)
    out = crop + (big - crop) * m
    plane[y0:y1, x0:x1] = np.clip(np.rint(out), 0, 65535).astype(np.uint16)


inp, outp = sys.stdin.buffer, sys.stdout.buffer
buf = bytearray(fbytes)
mv = memoryview(buf)
n = blurred = 0
while True:
    got = 0
    while got < fbytes:
        r = inp.readinto(mv[got:])
        if not r:
            break
        got += r
    if got < fbytes:
        break
    shapes = regions[n] if n < len(regions) else []
    if shapes:
        a = np.frombuffer(buf, dtype=np.uint16).copy()
        Y = a[:ys].reshape(H, W); U = a[ys:ys + cs].reshape(H // 2, W // 2); V = a[ys + cs:].reshape(H // 2, W // 2)
        for sh in shapes:
            blur_plane(Y, sh, 1.0, None)
            blur_plane(U, sh, 0.5, 32768)
            blur_plane(V, sh, 0.5, 32768)
        outp.write(a.tobytes())
        blurred += 1
    else:
        outp.write(buf)
    n += 1
outp.flush()
sys.stderr.write(f"privacy_blur: {n} frames, {blurred} with blurred regions\n")
if n != len(regions):
    sys.stderr.write(f"privacy_blur: WARNING regions file has {len(regions)} frames, got {n}\n")
