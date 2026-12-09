"""Operasi imej NumPy (float32, HxWxC) yang dikongsi oleh shots.py dan compose.py.

Tiada OpenCV/SciPy: hanya NumPy, supaya mudah dipasang di mana-mana VPS.
"""
import numpy as np


def _catmull_rom(t):
    t2 = t * t
    t3 = t2 * t
    return np.stack([(-t3 + 2 * t2 - t) * 0.5,
                     (3 * t3 - 5 * t2 + 2) * 0.5,
                     (-3 * t3 + 4 * t2 + t) * 0.5,
                     (t3 - t2) * 0.5]).astype(np.float32)


def _taps(n_out, n_in, s_eff, centre):
    # pusat piksel output (i+0.5) -> koordinat sumber berterusan -> indeks
    x = centre + (np.arange(n_out) + 0.5 - n_out / 2.0) / s_eff - 0.5
    i0 = np.floor(x).astype(np.int64)
    idx = np.clip(i0[None, :] + np.arange(-1, 3)[:, None], 0, n_in - 1)
    return idx, _catmull_rom((x - i0).astype(np.float32))


def zoom(img, scale=1.0, cx=None, cy=None, out_hw=None):
    """Zum/anjak dengan interpolasi bikubik Catmull-Rom (boleh dipisahkan).

    scale > 1 = zum masuk. (cx, cy) = titik sumber yang jatuh di tengah output.
    out_hw = saiz output (lalai: saiz input).
    """
    H, W = img.shape[:2]
    Ho, Wo = out_hw or (H, W)
    cx = W / 2.0 if cx is None else cx
    cy = H / 2.0 if cy is None else cy
    iy, wy = _taps(Ho, H, scale * Ho / H, cy)
    ix, wx = _taps(Wo, W, scale * Wo / W, cx)
    tmp = wy[0][:, None, None] * img[iy[0]]
    for k in range(1, 4):
        tmp += wy[k][:, None, None] * img[iy[k]]
    out = wx[0][None, :, None] * tmp[:, ix[0]]
    for k in range(1, 4):
        out += wx[k][None, :, None] * tmp[:, ix[k]]
    return out


def hblur(img, length):
    """Kabur gerakan mendatar (purata kotak) menggunakan jumlah kumulatif."""
    L = int(round(length))
    if L < 2:
        return img
    H, W = img.shape[:2]
    pad = L // 2
    p = np.concatenate([np.repeat(img[:, :1], pad + 1, axis=1), img,
                        np.repeat(img[:, -1:], pad + 1, axis=1)], axis=1)
    cs = np.cumsum(p, axis=1, dtype=np.float32)
    a = np.arange(W) + 1
    return (cs[:, a + 2 * pad] - cs[:, a + 2 * pad - L]) / np.float32(L)


def shift_x(img, dx, fill=0.0):
    """Anjak mendatar dengan integer piksel (bahagian kosong diisi `fill`)."""
    dx = int(round(dx))
    if dx == 0:
        return img
    out = np.full_like(img, fill)
    if dx > 0:
        out[:, dx:] = img[:, :-dx]
    else:
        out[:, :dx] = img[:, -dx:]
    return out


# ---------- pelonggaran (easing) ----------
def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease_out_cubic(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in_cubic(x):
    x = clamp01(x)
    return x ** 3


def ease_in_out_cubic(x):
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x, s=1.4):
    x = clamp01(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ease_out_expo(x):
    x = clamp01(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def smoothstep(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)
