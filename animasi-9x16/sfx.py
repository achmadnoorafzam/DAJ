"""Sintesis kesan bunyi + muzik latar ringkas (NumPy sahaja, tiada sampel luar => tiada isu hak cipta).

Guna: python3 -I sfx.py output/cues.json output/sfx.wav
Kiu (masa & jenis bunyi) dijana oleh anim.js, jadi bunyi sentiasa selari dengan visual.
"""
import json
import sys
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(2026)


# ----------------------------------------------------------------- alat asas
def tt(d):
    return np.arange(int(round(d * SR))) / SR


def noise(n):
    return RNG.standard_normal(n)


def band(x, lo=None, hi=None, order=2):
    """Penapis lulus-jalur lembut, fasa sifar (domain frekuensi)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if lo:
        m /= 1 + (lo / np.maximum(f, 1e-3)) ** (2 * order)
    if hi:
        m /= 1 + (f / hi) ** (2 * order)
    return np.fft.irfft(X * m, n)


def pitchdrop(f_start, f_end, d, k):
    t = tt(d)
    f = f_end + (f_start - f_end) * np.exp(-t / k)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def chirp(f0, f1, d):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def peak(x, p):
    m = np.max(np.abs(x))
    return x * (p / m) if m > 0 else x


def env(n, a, shape=2.0):
    """Sampul naik hingga pecahan a, kemudian turun ke hujung."""
    t = np.linspace(0, 1, n)
    up = np.clip(t / max(a, 1e-6), 0, 1) ** shape
    dn = np.clip((1 - t) / max(1 - a, 1e-6), 0, 1) ** shape
    return np.minimum(up, dn)


def stereo(x, pan=0.0):
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1) * np.sqrt(2)


def moving_pan(x, p0, p1):
    a = (np.linspace(p0, p1, len(x)) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1) * np.sqrt(2)


def swept_noise(d, f_path, width=0.5, bands=14, fmin=120.0, fmax=9000.0):
    """Hingar dengan penapis yang bergerak (f_path: masa ternormal 0..1 -> Hz)."""
    n = int(d * SR)
    x = noise(n)
    centers = np.geomspace(fmin, fmax, bands)
    edges = np.sqrt(centers[:-1] * centers[1:])
    los = np.concatenate([[fmin / 1.4], edges])
    his = np.concatenate([edges, [fmax * 1.4]])
    fc = np.maximum(f_path(np.linspace(0, 1, n)), 1.0)
    out = np.zeros(n)
    for c, lo, hi in zip(centers, los, his):
        g = np.exp(-((np.log(c) - np.log(fc)) ** 2) / (2 * width ** 2))
        out += band(x, lo, hi, order=3) * g
    return out


# ----------------------------------------------------------------- bunyi
def s_boom(c, soft=False):
    d = 1.0 if soft else 1.6
    t = tt(d)
    body = pitchdrop(85 if soft else 95, 36, d, 0.1 if soft else 0.12) * np.exp(-t / (0.25 if soft else 0.42))
    sub = np.sin(2 * np.pi * 33 * t) * np.exp(-t / 0.8) * (0.15 if soft else 0.35)
    click = band(noise(len(t)), 150, 3000) * np.exp(-t / 0.012) * 0.5
    return stereo(peak(body + sub + click, 0.7 if soft else 0.95))


def s_hit(c):
    d = 1.4
    t = tt(d)
    low = pitchdrop(140, 45, d, 0.06) * np.exp(-t / 0.3)
    partials = [(196, 1.0), (311, 0.7), (467, 0.55), (742, 0.4), (1103, 0.25)]
    metal = sum(a * np.sin(2 * np.pi * f * t + 1.7 * i) * np.exp(-t / (0.35 - 0.05 * i))
                for i, (f, a) in enumerate(partials))
    crack = band(noise(len(t)), 1500, 9000) * np.exp(-t / 0.03)
    x = low + 0.35 * metal + 0.5 * crack
    right = 0.88 * x + 0.12 * np.roll(x, 300)
    return np.stack([peak(x, 0.9), peak(right, 0.9)], axis=1)


def s_hit_small(c):
    t = tt(0.5)
    x = pitchdrop(220, 90, 0.5, 0.03) * np.exp(-t / 0.09) + 0.5 * band(noise(len(t)), 800, 7000) * np.exp(-t / 0.015)
    return stereo(peak(x, 0.55))


def s_pop(c):
    p = c.get("pitch", 1.0)
    t = tt(0.18)
    x = pitchdrop(1400 * p, 500 * p, 0.18, 0.025) * np.exp(-t / 0.035)
    x += 0.2 * band(noise(len(t)), 2000, 8000) * np.exp(-t / 0.004)
    return stereo(peak(x, 0.42))


def tick_mono():
    t = tt(0.06)
    return band(noise(len(t)), 2500, 9000) * np.exp(-t / 0.004) + 0.5 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.006)


def s_tick(c):
    return stereo(peak(tick_mono(), 0.3))


def s_blip(c):
    p = c.get("pitch", 1.0)
    t = tt(0.22)
    f = 880 * p
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.06)
    return stereo(peak(x, 0.28))


def whoosh(c, d, f0, f1, f2, at, lvl):
    def path(tn):
        return np.where(tn < at, f0 * (f1 / f0) ** (tn / at), f1 * (f2 / f1) ** ((tn - at) / max(1 - at, 1e-6)))

    x = swept_noise(d, path) * env(int(d * SR), at, 2.2)
    x = peak(x, lvl)
    pan = c.get("pan", 0)
    return moving_pan(x, 0.9 * pan, 0) if pan else stereo(x)


SOUNDS = {
    "boom": s_boom,
    "boom_soft": lambda c: s_boom(c, soft=True),
    "hit": s_hit,
    "hit_small": s_hit_small,
    "pop": s_pop,
    "tick": s_tick,
    "blip": s_blip,
    "whoosh": lambda c: whoosh(c, 0.55, 300, 4000, 700, 0.6, 0.6),
    "whoosh_short": lambda c: whoosh(c, 0.32, 400, 5000, 900, 0.55, 0.55),
    "whoosh_low": lambda c: whoosh(c, 0.8, 150, 1200, 300, 0.55, 0.55),
    "whoosh_soft": lambda c: whoosh(c, 0.4, 400, 2500, 800, 0.55, 0.35),
    "whoosh_up": lambda c: whoosh(c, 0.5, 300, 6000, 5000, 0.85, 0.5),
    "whoosh_rev": lambda c: whoosh(c, 0.5, 500, 3000, 3000, 0.95, 0.5),
    "swish": lambda c: whoosh(c, 0.22, 2000, 8000, 3000, 0.5, 0.45),
}


def s_slash(c):
    p = c.get("pitch", 1.0)
    d = 0.35
    t = tt(d)
    x = swept_noise(d, lambda tn: 2500 * p * (7000 / 2500) ** np.minimum(tn / 0.25, 1)) * env(len(t), 0.12, 1.5)
    ring = sum(np.sin(2 * np.pi * f * p * t) * np.exp(-t / 0.12) for f in (3150, 4720, 6080)) * 0.15
    return stereo(peak(x + ring, 0.6))


def s_buzzer(c):
    p = c.get("pitch", 1.0)
    t = tt(0.62)

    def sq(f):
        return np.sign(np.sin(2 * np.pi * f * t))

    x = band(0.5 * sq(138 * p) + 0.5 * sq(146 * p) + 0.3 * sq(69 * p), 60, 1800)
    g = ((t < 0.2) | ((t >= 0.27) & (t < 0.6))).astype(float)
    k = int(0.006 * SR)
    g = np.convolve(g, np.ones(k) / k, mode="same")
    return stereo(peak(x * g, 0.55))


def s_dun(c):
    p = c.get("pitch", 1.0)
    d = 1.6
    t = tt(d)
    f = 55 * p
    tone = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in [(1, 1), (2, 0.6), (3, 0.35), (4, 0.2), (6, 0.1)])
    tone = band(tone * np.exp(-t / 0.7), None, 1600)
    attack = pitchdrop(160 * p, 55 * p, d, 0.04) * np.exp(-t / 0.2)
    return stereo(peak(tone + 0.6 * attack, 0.85))


def s_riser(c):
    d = c.get("dur", 0.6)
    t = tt(d)
    ramp = (t / d) ** 2
    x = swept_noise(d, lambda tn: 300 * (5000 / 300) ** tn) * ramp + 0.4 * chirp(200, 900, d) * ramp
    return stereo(peak(x, 0.45))


def s_shutter(c):
    t = tt(0.25)
    x = np.zeros(len(t))
    m = int(0.03 * SR)
    tc = np.arange(m) / SR
    for t0, a in ((0.0, 1.0), (0.075, 0.8)):
        s = int(t0 * SR)
        click = band(noise(m), 1500, 9000) * np.exp(-tc / 0.004) + 0.6 * np.sin(2 * np.pi * 3200 * tc) * np.exp(-tc / 0.003)
        x[s:s + m] += a * click
    x += np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.02) * 0.4
    return stereo(peak(x, 0.7))


def s_type(c):
    d = c.get("dur", 0.45)
    x = np.zeros(int((d + 0.1) * SR))
    k = 0.0
    while k < d:
        tk = tick_mono()
        s = int(k * SR)
        x[s:s + len(tk)] += tk * RNG.uniform(0.6, 1.0)
        k += RNG.uniform(0.03, 0.05)
    return stereo(peak(x, 0.3))


SOUNDS.update({"slash": s_slash, "buzzer": s_buzzer, "dun": s_dun, "riser": s_riser,
               "shutter": s_shutter, "type": s_type})


def bed(d):
    """Muzik latar 'suspens': dengung rendah + denyut 100 BPM + hi-hat lembut."""
    t = tt(d)
    n = len(t)
    beat = 0.6

    def saw(f):
        return 2 * ((t * f) % 1.0) - 1

    drone = 0.5 * saw(55.0) + 0.35 * saw(55.0 * 1.006) + 0.3 * saw(82.41) + 0.25 * np.sin(2 * np.pi * 27.5 * t)
    drone = band(drone, 30, 240, order=2) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 7.2))
    pad = band(saw(220.0) + saw(220.0 * 1.004) + 0.6 * saw(329.6), 150, 900) * 0.08
    pad *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 5.3) ** 2
    kick = np.zeros(n)
    duck = np.ones(n)
    hat = np.zeros(n)
    kt = tt(0.35)
    k_snd = np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-kt / 0.03)) / SR) * np.exp(-kt / 0.11)
    h_t = tt(0.05)
    for k in range(int(d / beat) + 1):
        s = int(k * beat * SR)
        e = min(n, s + len(kt))
        if s < n:
            kick[s:e] += k_snd[:e - s] * (1.0 if k % 4 == 0 else 0.75)
            duck[s:e] *= 1 - 0.5 * np.exp(-kt[:e - s] / 0.15)
        s2 = int((k * beat + beat / 2) * SR)
        if s2 < n:
            hs = band(noise(len(h_t)), 7000, None) * np.exp(-h_t / 0.012)
            e2 = min(n, s2 + len(hs))
            hat[s2:e2] += hs[:e2 - s2]
    mono = 0.55 * drone * duck + 0.8 * kick
    left = mono + pad + 0.1 * hat
    right = mono + np.roll(pad, int(0.011 * SR)) + 0.1 * np.roll(hat, int(0.004 * SR))
    fade = np.minimum(np.clip(t / 0.4, 0, 1), np.clip((d - t) / 1.5, 0, 1))
    return np.stack([left * fade, right * fade], axis=1)


def limit(x, ceiling=0.75, release=0.08, look=0.005):
    """Penghad puncak dengan pandang-depan: gandaan sudah turun sebelum puncak tiba (tiada 'clipping')."""
    from numpy.lib.stride_tricks import sliding_window_view as win

    w = max(2, int(look * SR))
    need = np.minimum(1.0, ceiling / np.maximum(np.max(np.abs(x), axis=1), 1e-9))
    g = win(np.pad(need, (w, w), constant_values=1.0), 2 * w + 1).min(axis=1)  # min berpusat (2w)
    h = w // 2
    g = win(np.pad(g, (h, h), mode="edge"), 2 * h + 1).mean(axis=1)  # licin (w), masih <= keperluan
    coef = np.exp(-1.0 / (release * SR))
    out = np.empty_like(g)
    cur = 1.0
    for i, v in enumerate(g.tolist()):
        cur = v if v < cur else v + (cur - v) * coef
        out[i] = cur
    return x * out[:, None]


def main():
    cues_path, out_path = sys.argv[1], sys.argv[2]
    info = json.load(open(cues_path))
    dur = float(info["END"])
    n = int(dur * SR)
    mix = np.zeros((n + SR * 2, 2))
    for c in info["cues"]:
        if c["type"] == "bed":
            b = bed(c.get("dur", dur))
            mix[: len(b)] += 0.36 * b / np.max(np.abs(b))
            continue
        fn = SOUNDS.get(c["type"])
        if fn is None:
            print("amaran: jenis bunyi tidak dikenali:", c["type"])
            continue
        snd = fn(c) * float(c.get("gain", 1.0))
        s = int(c["t"] * SR)
        e = min(len(mix), s + len(snd))
        mix[s:e] += snd[: e - s]
    mix = mix[:n]
    tail = int(0.05 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None]
    mix = limit(peak(mix, 1.0) * 10 ** (8 / 20))  # +8 dB, puncak dihadkan -2.5 dBFS
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{out_path}: {dur:.2f} s, {len(info['cues'])} kiu")


if __name__ == "__main__":
    main()
