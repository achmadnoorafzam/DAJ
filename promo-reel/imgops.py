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


def _box_axis(a, r, axis):
    """Purata kotak lebar 2r+1 sepanjang satu paksi (tepi dilanjutkan), melalui jumlah kumulatif."""
    n = a.shape[axis]
    lo = np.take(a, [0], axis=axis)
    hi = np.take(a, [n - 1], axis=axis)
    p = np.concatenate([np.repeat(lo, r + 1, axis=axis), a, np.repeat(hi, r, axis=axis)], axis=axis)
    cs = np.cumsum(p, axis=axis, dtype=np.float32)
    idx = np.arange(n)
    return (np.take(cs, idx + 2 * r + 1, axis=axis) - np.take(cs, idx, axis=axis)) / np.float32(2 * r + 1)


def blur_ellipse(img, cx, cy, rx, ry, core=1.12, edge=1.40, strength=0.45):
    """Kaburkan kawasan elips pada img (float32 HxWx3) di tempat, untuk privasi muka.

    (cx, cy) pusat dan (rx, ry) separuh saiz kepala dalam piksel. Dalam core*r kabur sepenuhnya
    (Gaussian anggaran 3 laluan kotak, sigma = strength * min(rx, ry): ciri muka hilang sepenuhnya),
    kemudian pinggir lembut hingga edge*r. Kabur Gaussian tidak berubah dengan anjakan, jadi tidak
    berkelip apabila elips bergerak dari frame ke frame.
    """
    H, W = img.shape[:2]
    r = max(1, int(round(strength * min(rx, ry))))
    m = 3 * r
    x0, x1 = max(int(np.floor(cx - edge * rx)) - m, 0), min(int(np.ceil(cx + edge * rx)) + m + 1, W)
    y0, y1 = max(int(np.floor(cy - edge * ry)) - m, 0), min(int(np.ceil(cy + edge * ry)) + m + 1, H)
    if x0 >= x1 or y0 >= y1:
        return img
    reg = img[y0:y1, x0:x1]
    b = reg
    for _ in range(3):
        b = _box_axis(_box_axis(b, r, 1), r, 0)
    xx = ((np.arange(x0, x1, dtype=np.float32) - np.float32(cx)) / np.float32(rx))[None, :]
    yy = ((np.arange(y0, y1, dtype=np.float32) - np.float32(cy)) / np.float32(ry))[:, None]
    u = np.clip((np.float32(edge) - np.sqrt(xx * xx + yy * yy)) / np.float32(edge - core), 0.0, 1.0)
    a = (u * u * (3 - 2 * u))[..., None]
    reg += (b - reg) * a
    return img
