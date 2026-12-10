#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_bed.py — jana muzik latar berita & kesan bunyi (SFX) secara prosedural (NumPy sahaja).

Semua bunyi disintesis dari kosong (gelombang sinus/hingar), jadi ia ASLI dan bebas hak cipta —
selamat untuk dimonetisasi di Facebook/TikTok/YouTube.

  python3 make_bed.py 95 bed.wav            # muzik latar 95 saat (stereo 48 kHz)
  python3 make_bed.py --sfx sfx_dir/        # whoosh.wav + hit.wav

Gaya: "news underscore" D minor, 96 BPM, progresi i–VI–III–VII (Dm–Bb–F–C):
pad lembut + denyut 1/8 + kick lembut + sub bass. Dicampur rendah di bawah suara.
"""
import sys
import wave
import numpy as np

SR = 48000


def midi_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def soft_saw(freq, t, n_harm=9, tilt=1.35):
    """Gelombang 'saw' terhad-jalur yang lembut (harmonik 1/k^tilt) — tanpa aliasing."""
    y = np.zeros_like(t)
    for k in range(1, n_harm + 1):
        if freq * k > SR / 2 - 1000:
            break
        y += np.sin(2 * np.pi * freq * k * t) / (k ** tilt)
    return y


def adsr(n, a, r, sr=SR):
    env = np.ones(n, np.float32)
    na, nr = int(a * sr), int(r * sr)
    if na > 0:
        env[:na] = np.linspace(0, 1, na) ** 2
    if nr > 0:
        env[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return env


def synth_bed(T, bpm=96, seed=7):
    rng = np.random.default_rng(seed)
    n = int(T * SR)
    out = np.zeros((n, 2), np.float32)
    beat = 60.0 / bpm
    bar = 4 * beat
    chords = [[50, 53, 57, 62], [46, 50, 53, 58], [41, 45, 48, 53], [48, 52, 55, 60]]  # Dm Bb F C
    roots = [38, 34, 41, 36]
    seg = 2 * bar
    # --- pad (bertindih 0.6 s supaya peralihan kord licin)
    i = 0
    t0 = 0.0
    while t0 < T:
        c = chords[i % 4]
        a, b = t0, min(T, t0 + seg + 0.6)
        ia, ib = int(a * SR), int(b * SR)
        tt = np.arange(ib - ia) / SR
        env = adsr(ib - ia, 0.5, 0.7)
        for j, m in enumerate(c):
            f = midi_hz(m)
            for det, pan in ((-0.0035, 0.25), (0.0035, 0.75)):
                v = soft_saw(f * (1 + det), tt) * env * (0.050 if j else 0.060)
                v *= 1 + 0.08 * np.sin(2 * np.pi * 0.23 * tt + j)       # tremolo perlahan
                out[ia:ib, 0] += v * (1 - pan)
                out[ia:ib, 1] += v * pan
        # sub bass
        sub = np.sin(2 * np.pi * midi_hz(roots[i % 4]) * tt) * env * 0.16
        out[ia:ib, :] += sub[:, None]
        t0 += seg
        i += 1
    # --- denyut 1/8 (pluck) pada nota akar + oktaf
    step = beat / 2
    k = 0
    tp = 0.0
    while tp < T - 0.3:
        ci = int(tp // seg) % 4
        m = chords[ci][0] + 12 + (7 if (k % 8) in (3, 7) else 0)
        ia = int(tp * SR)
        ln = int(0.22 * SR)
        tt = np.arange(ln) / SR
        f = midi_hz(m)
        v = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.07)
        acc = 0.050 if k % 2 == 0 else 0.032
        pan = 0.35 if k % 2 == 0 else 0.65
        ib = min(n, ia + ln)
        out[ia:ib, 0] += (v[: ib - ia] * acc * (1 - pan)).astype(np.float32)
        out[ia:ib, 1] += (v[: ib - ia] * acc * pan).astype(np.float32)
        tp += step
        k += 1
    # --- kick lembut pada rentak 1 & 3
    tk = 0.0
    while tk < T - 0.4:
        ia = int(tk * SR)
        ln = int(0.35 * SR)
        tt = np.arange(ln) / SR
        f = 45 + 45 * np.exp(-tt / 0.03)
        ph = 2 * np.pi * np.cumsum(f) / SR
        v = np.sin(ph) * np.exp(-tt / 0.12) * 0.32
        ib = min(n, ia + ln)
        out[ia:ib, :] += v[: ib - ia, None]
        tk += 2 * beat
    # --- hi-hat halus (hingar ditapis) pada 1/16 luar rentak
    th = beat / 4
    while th < T - 0.1:
        ia = int(th * SR)
        ln = int(0.04 * SR)
        nz = rng.standard_normal(ln)
        nz = np.diff(np.concatenate([[0], nz]))          # high-pass kasar
        v = nz * np.exp(-np.arange(ln) / SR / 0.012) * 0.012
        ib = min(n, ia + ln)
        out[ia:ib, 0] += v[: ib - ia] * 0.7
        out[ia:ib, 1] += v[: ib - ia]
        th += beat / 2
    # fade masuk/keluar
    fi, fo = int(1.2 * SR), int(1.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]
    out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out /= max(1e-6, np.abs(out).max()) / 0.6
    return out


def stft_band_noise(dur, centers, width=0.6, seed=1):
    """Hingar dengan jalur frekuensi yang bergerak (untuk whoosh)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    nfft, hop = 2048, 512
    x = rng.standard_normal(n + nfft)
    win = np.hanning(nfft)
    frames = 1 + (len(x) - nfft) // hop
    y = np.zeros(len(x))
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    for f in range(frames):
        pos = f / max(1, frames - 1)
        c = np.interp(pos, np.linspace(0, 1, len(centers)), centers)
        mask = np.exp(-0.5 * (np.log2(np.maximum(freqs, 1) / c) / width) ** 2)
        seg = x[f * hop: f * hop + nfft] * win
        spec = np.fft.rfft(seg) * mask
        y[f * hop: f * hop + nfft] += np.fft.irfft(spec) * win
    return y[:n]


def synth_whoosh(dur=0.7):
    y = stft_band_noise(dur, [350, 2600, 5200, 1400])
    t = np.linspace(0, 1, len(y))
    env = np.sin(np.pi * t ** 0.8) ** 2
    y = y * env
    y /= np.abs(y).max() / 0.5
    st = np.stack([y * np.linspace(1.0, 0.6, len(y)), y * np.linspace(0.6, 1.0, len(y))], 1)
    return st.astype(np.float32)


def synth_hit(dur=1.8):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 38 + 70 * np.exp(-tt / 0.05)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.35)
    rng = np.random.default_rng(3)
    nz = rng.standard_normal(n) * np.exp(-tt / 0.05) * 0.35
    ir = rng.standard_normal(int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / SR / 0.35) * 0.02
    tail = np.convolve(nz + boom * 0.3, ir)[:n]
    y = boom + nz + tail
    y /= np.abs(y).max() / 0.7
    return np.stack([y, y], 1).astype(np.float32)


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = x[:, None]
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--sfx":
        import os
        os.makedirs(sys.argv[2], exist_ok=True)
        write_wav(os.path.join(sys.argv[2], "whoosh.wav"), synth_whoosh())
        write_wav(os.path.join(sys.argv[2], "hit.wav"), synth_hit())
        print("SFX ditulis ke", sys.argv[2])
    elif len(sys.argv) >= 3:
        write_wav(sys.argv[2], synth_bed(float(sys.argv[1])))
        print("muzik latar ditulis:", sys.argv[2])
    else:
        print(__doc__)
