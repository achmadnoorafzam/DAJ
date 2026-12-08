"""Build a smooth per-output-frame exposure gain schedule from per-source-frame luma stats.

usage: make_schedule.py luma.json out.json fps start_s duration_s [target] [gmax]
"""
import json, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

src, dst = sys.argv[1], sys.argv[2]
fps, start, dur = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
TARGET = float(sys.argv[6]) if len(sys.argv) > 6 else 105.0   # desired median luma (0..255, full range)
GMAX = float(sys.argv[7]) if len(sys.argv) > 7 else 3.2
X0 = 0.12

rows = json.load(open(src))
t_src = np.array([r['t'] for r in rows]); med_src = np.array([r['p50'] for r in rows])
order = np.argsort(t_src); t_src, med_src = t_src[order], med_src[order]

# whole-clip 30 fps grid (smooth over the entire clip so a test excerpt matches the full render)
n_all = int(np.ceil((t_src[-1] + 1.0) * fps)) + 2
t_grid = np.arange(n_all) / fps
idx = np.clip(np.searchsorted(t_src, t_grid, side='right') - 1, 0, len(t_src) - 1)
m = np.maximum(med_src[idx], 4.0)

def medfilt(x, k):
    p = k // 2
    return np.median(sliding_window_view(np.pad(x, p, mode='edge'), k), axis=1)

def gauss(x, sigma_frames):
    r = int(3 * sigma_frames)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma_frames) ** 2); k /= k.sum()
    return np.convolve(np.pad(x, r, mode='edge'), k, mode='valid')

m = np.exp(gauss(np.log(medfilt(m, 15)), 0.7 * fps))   # robust, slow-moving scene brightness

def smoothstep(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def curve(x, G):
    R = G * x / (1 + (G - 1) * x); return x + (R - x) * smoothstep(x / X0)

x = m / 255.0; tgt = TARGET / 255.0
lo = np.ones_like(x); hi = np.full_like(x, 8.0)
for _ in range(40):                                    # vectorised bisection: curve(x, G) == target
    mid = (lo + hi) / 2
    below = curve(x, mid) < tgt
    lo = np.where(below, mid, lo); hi = np.where(below, hi, mid)
G = np.clip((lo + hi) / 2, 1.0, GMAX)
G = np.where(x >= tgt, 1.0, G)
G = np.maximum(gauss(G, 0.3 * fps), 1.0)

i0 = int(round(start * fps)); n = int(np.ceil(dur * fps)) + 2
sched = G[np.clip(np.arange(i0, i0 + n), 0, len(G) - 1)]
json.dump([round(float(g), 4) for g in sched], open(dst, 'w'))
print(f"schedule {dst.split('/')[-1]}: frames={len(sched)} G min={sched.min():.2f} mean={sched.mean():.2f} max={sched.max():.2f}")

# ---- adaptive denoise commands for hqdn3d@dn (sendcmd), interpolated by gain G ----
# G<=1: light, G=2: medium, G>=3: strong   (luma_spatial, chroma_spatial, luma_tmp, chroma_tmp)
LEVELS = np.array([[2.0, 1.5, 3.0, 2.25], [3.0, 2.5, 4.0, 3.5], [5.0, 4.0, 7.0, 6.0]])
def dn_params(g):
    g = min(max(g, 1.0), 3.0)
    i = min(int(g) - 1, 1); f = g - (i + 1)
    return LEVELS[i] * (1 - f) + LEVELS[i + 1] * f
names = ["luma_spatial", "chroma_spatial", "luma_tmp", "chroma_tmp"]
cmd_path = dst.rsplit('.', 1)[0] + '.cmd'
last = None; lines = []
step = int(fps // 2)
for i in range(0, len(sched), step):
    p = np.round(dn_params(float(sched[i])), 2)
    if last is None or np.abs(p - last).max() >= 0.1:
        t = i / fps
        lines.append(f"{t:.3f} " + ", ".join(f"hqdn3d@dn {nm} {v:g}" for nm, v in zip(names, p)) + ";")
        last = p
open(cmd_path, 'w').write("\n".join(lines) + "\n")
p0 = dn_params(float(sched[0]))
open(cmd_path + '.init', 'w').write(":".join(f"{v:g}" for v in np.round(p0, 2)))
print(f"denoise commands: {len(lines)} -> {cmd_path.split('/')[-1]}")
