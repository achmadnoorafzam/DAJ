"""Synthesised sound design (whoosh, swish, boom, riser, shimmer) laid on the edit points, then mixed
with the FluidSynth score and mastered to -14 LUFS / -1.5 dBTP.
usage: sfx.py MUSIC.wav OUT_SFX.f32 END_SECONDS   (raw float32 stereo 48 kHz)"""
import sys
import numpy as np
from scipy import signal

SR = 48000
BAR = 240 / 88
B = lambda bar: (bar - 1) * BAR
rng = np.random.default_rng(21)


def bandnoise(n, f_lo, f_hi):
    x = rng.standard_normal(n)
    sos = signal.butter(2, [f_lo, f_hi], btype='band', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def sweep_filter(x, f0, f1, q=1.2):
    """time-varying band-pass via short overlapping blocks"""
    n = len(x)
    out = np.zeros(n)
    blk = 1024
    win = np.hanning(blk * 2)
    for i in range(0, n, blk):
        seg = x[i:i + 2 * blk]
        if len(seg) < 16:
            break
        f = f0 * (f1 / f0) ** (i / n)
        sos = signal.butter(2, [max(30, f / (1 + 1 / q)), min(SR / 2 - 100, f * (1 + 1 / q))], btype='band', fs=SR, output='sos')
        y = signal.sosfilt(sos, seg) * win[:len(seg)]
        out[i:i + len(y)] += y
    return out / (np.abs(out).max() + 1e-9)


def whoosh(dur=1.0, peak=0.6, f0=250, f1=3200, pan=(-0.7, 0.7)):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sweep_filter(rng.standard_normal(n), f0, f1)
    env = np.where(t < peak * dur, (t / (peak * dur)) ** 2, np.exp(-(t - peak * dur) / (0.18 * dur)))
    x *= env
    p = np.linspace(pan[0], pan[1], n)
    return np.stack([x * np.sqrt(0.5 * (1 - p)), x * np.sqrt(0.5 * (1 + p))], 1)


def boom(dur=2.4, f0=72, f1=32, level=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 3.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 1.6)
    click = bandnoise(n, 60, 900) * np.exp(-t * 40) * 0.6
    x = np.tanh((body + click) * 1.6) * level
    return np.stack([x, x], 1)


def riser(dur=2.0, level=0.8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sweep_filter(rng.standard_normal(n), 400, 7000, q=2.0) * (t / dur) ** 2.6
    tone = np.sin(2 * np.pi * np.cumsum(220 * 4 ** (t / dur)) / SR) * (t / dur) ** 3 * 0.25
    x = (x + tone) * level
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return np.stack([x * 0.9, x], 1)


def shimmer(dur=3.0, level=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in (2093, 2637, 3136, 3951, 4699, 5274):
        x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(4, 9) * t))
    env = np.minimum(1, t / 0.4) * np.exp(-t / (dur * 0.35))
    x = x / 6 * env * level
    return np.stack([x * 0.8, x], 1)


def swish(dur=0.32, level=0.35, f0=900, f1=4500, pan=0.0):
    w = whoosh(dur, 0.35, f0, f1, pan=(pan - 0.3, pan + 0.3))
    return w * level


def reverb(x, rt=1.6, mix=0.25):
    n = int(rt * SR)
    t = np.arange(n) / SR
    ir_l = rng.standard_normal(n) * np.exp(-t * 6.9 / rt)
    ir_r = rng.standard_normal(n) * np.exp(-t * 6.9 / rt)
    sos = signal.butter(1, 5000, btype='low', fs=SR, output='sos')
    ir_l, ir_r = signal.sosfilt(sos, ir_l), signal.sosfilt(sos, ir_r)
    ir_l /= np.sqrt((ir_l ** 2).sum()); ir_r /= np.sqrt((ir_r ** 2).sum())
    wl = signal.fftconvolve(x[:, 0], ir_l)[:len(x)]
    wr = signal.fftconvolve(x[:, 1], ir_r)[:len(x)]
    return x * (1 - mix) + np.stack([wl, wr], 1) * mix * 2.5


def place(buf, snd, t, align='start'):
    i = int(round(t * SR))
    if align == 'end':
        i -= len(snd)
    elif align == 'peak':
        i -= int(np.argmax(np.abs(snd[:, 0])))
    i0, i1 = max(0, i), min(len(buf), i + len(snd))
    if i1 > i0:
        buf[i0:i1] += snd[i0 - i:i1 - i]


def main():
    end = float(sys.argv[3])
    n = int((end + 1) * SR)
    fx = np.zeros((n, 2))
    db = lambda d: 10 ** (d / 20)
    place(fx, boom(3.0, 60, 30) * db(-12), 1.8)                       # title reveal
    place(fx, shimmer(3.5) * db(-4), 1.9)
    place(fx, whoosh(1.3, 0.62, 200, 2600) * db(-14), B(5), 'peak')     # into clip
    place(fx, whoosh(0.8, 0.5, 400, 4500, pan=(-0.8, 0.8)) * db(-12), B(9), 'peak')   # push
    place(fx, riser(2.2) * db(-15), B(11), 'end')                      # build to name card
    place(fx, boom(3.2, 75, 28) * db(-6), B(11))
    place(fx, shimmer(4.0) * db(-6), B(11) + 0.15)
    place(fx, whoosh(1.0, 0.55, 250, 2400) * db(-16), B(13), 'peak')
    for bar, k in ((15, 2), (19, 3), (23, 2), (27, 2), (31, 2)):        # panel reveals
        for j in range(k):
            place(fx, swish(0.34, 1.0, 900, 5000, pan=-0.6 + 1.2 * j / max(1, k - 1)) * db(-20), B(bar) + 0.05 + 0.11 * j)
    place(fx, whoosh(0.9, 0.5, 300, 5000) * db(-12), B(29), 'peak')     # zoom (section C)
    place(fx, boom(2.0, 70, 34) * db(-14), B(29))
    place(fx, whoosh(0.8, 0.5, 300, 5000) * db(-13), B(33), 'peak')
    place(fx, riser(2.6) * db(-14), B(37), 'end')                      # build to climax
    place(fx, boom(3.4, 78, 28) * db(-6), B(37))
    place(fx, shimmer(4.0) * db(-7), B(37) + 0.1)
    place(fx, whoosh(0.8, 0.5, 300, 5000) * db(-14), B(41), 'peak')
    place(fx, whoosh(1.6, 0.7, 150, 1800) * db(-17), B(45), 'peak')     # into closing
    place(fx, boom(4.0, 55, 28) * db(-14), B(49))
    place(fx, shimmer(5.0) * db(-8), B(49) + 0.2)
    fx = reverb(fx, 1.8, 0.22)
    fx.astype('<f4').tofile(sys.argv[2])          # raw float32 stereo 48 kHz (no clipping)
    print("sfx peak", np.abs(fx).max())


if __name__ == "__main__":
    main()
