"""Frame server: adaptive exposure correction on raw yuv420p16le (full range, BT.709) frames.

stdin  : raw yuv420p16le frames (W x H), full range
stdout : raw yuv420p16le frames, same geometry
argv   : W H schedule.json   (schedule = list of per-frame gain G; G=1 means unchanged)

Curve (on luma Y'):  R_G(x) = G*x / (1 + (G-1)*x)   -> gain G in shadows, smooth roll-off, 1 -> 1
with a toe (smoothstep below x0) so true blacks stay black and noise in the deepest shadows is not boosted.
Chroma is scaled by (Y_new/Y_old)^CEXP so lifted areas keep natural saturation (not grey, not neon).
"""
import json, sys
import numpy as np

W, H = int(sys.argv[1]), int(sys.argv[2])
G_SCHED = np.asarray(json.load(open(sys.argv[3])), dtype=np.float64)
X0, CEXP = 0.12, 0.6
ys, cs = W * H, (W // 2) * (H // 2)
fbytes = (ys + 2 * cs) * 2

def smoothstep(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)

def curve(x, G):
    R = G * x / (1.0 + (G - 1.0) * x)
    return x + (R - x) * smoothstep(x / X0)

codes = np.arange(65536, dtype=np.float64) / 65535.0
lut_cache = {}
def lut_for(G):
    key = round(G, 3)
    lut = lut_cache.get(key)
    if lut is None:
        lut = np.clip(np.rint(curve(codes, key) * 65535.0), 0, 65535).astype(np.uint16)
        if len(lut_cache) > 512:
            lut_cache.clear()
        lut_cache[key] = lut
    return lut

inp, out = sys.stdin.buffer, sys.stdout.buffer
buf = bytearray(fbytes)
mv = memoryview(buf)
n = 0
while True:
    got = 0
    while got < fbytes:
        r = inp.readinto(mv[got:])
        if not r:
            break
        got += r
    if got < fbytes:
        break
    G = float(G_SCHED[min(n, len(G_SCHED) - 1)])
    if abs(G - 1.0) < 1e-3:
        out.write(buf)
        n += 1
        continue
    a = np.frombuffer(buf, dtype=np.uint16)
    Y = a[:ys].reshape(H, W)
    U = a[ys:ys + cs].astype(np.float32)
    V = a[ys + cs:].astype(np.float32)
    Y2 = lut_for(G)[Y]
    # chroma gain from 2x2-averaged luma (chroma is subsampled 4:2:0)
    yd = Y.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3), dtype=np.float32).ravel() / 65535.0
    yd2 = curve(yd.astype(np.float64), G).astype(np.float32)
    k = (yd2 / np.maximum(yd, 1.0 / 255.0)) ** CEXP
    k = np.where(yd < 1.0 / 255.0, 1.0, k).astype(np.float32)
    U2 = np.clip((U - 32768.0) * k + 32768.0, 0, 65535).astype(np.uint16)
    V2 = np.clip((V - 32768.0) * k + 32768.0, 0, 65535).astype(np.uint16)
    out.write(Y2.tobytes()); out.write(U2.tobytes()); out.write(V2.tobytes())
    n += 1
out.flush()
sys.stderr.write(f"tonemap: {n} frames\n")
