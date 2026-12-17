#!/usr/bin/env python3
"""Jana muzik latar piano + pad yang tenang (sintesis sendiri, bebas hak cipta).

Guna:
  python3 make_music.py keluaran.wav TEMPOH_SAAT

Progresi A minor yang sayu tetapi tenang, ~64-72 BPM, piano arpeggio + melodi ringkas
+ pad lembut + gema (reverb konvolusi). Semua dijana dengan NumPy.
Untuk video pendek, satu atau dua frasa 4-bar digugurkan supaya tempo kekal perlahan.
"""
import sys
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(7)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(m, dur, vel=0.7):
    """Nada seakan piano: separa harmonik + inharmonisiti + reput eksponen."""
    f0 = mtof(m)
    n = int(SR * (dur + 3.5))
    t = np.arange(n) / SR
    B = 0.00035
    T0 = 3.2 * (220.0 / f0) ** 0.35
    y = np.zeros(n)
    for k in range(1, 11):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > SR / 2.2:
            break
        amp = (1.0 / k ** 1.6) * np.exp(-(k - 1) * (0.55 - 0.35 * vel))
        tk = T0 / (1 + 0.6 * (k - 1))
        y += amp * np.sin(2 * np.pi * fk * t + RNG.uniform(0, 6.28)) * np.exp(-t / tk)
    # serangan lembut + lepasan selepas tempoh nota
    att = np.minimum(1, t / 0.006)
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.45))
    y *= att * rel
    return y * vel


def pad(ms, dur, amp=0.12):
    n = int(SR * (dur + 2.5))
    t = np.arange(n) / SR
    y = np.zeros(n)
    for m in ms:
        for det in (-5, 0, 5):  # sen
            f = mtof(m) * 2 ** (det / 1200)
            for k, a in ((1, 1.0), (2, 0.28), (3, 0.08)):
                y += a * np.sin(2 * np.pi * f * k * t + RNG.uniform(0, 6.28))
    env = np.minimum(1, t / 1.6) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 1.2))
    return y * env * amp / (3 * len(ms))


def reverb_ir(sec=2.8):
    n = int(SR * sec)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for c in range(2):
        noise = RNG.standard_normal(n)
        # redam frekuensi tinggi (gema yang hangat)
        k = 0.82
        for i in range(1, n):
            noise[i] = (1 - k) * noise[i] + k * noise[i - 1]
        ir[:, c] = noise * np.exp(-t * 6.9 / sec)
    pre = int(0.025 * SR)
    ir = np.vstack([np.zeros((pre, 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0))


def conv(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, N)
    return np.stack([np.fft.irfft(X * np.fft.rfft(ir[:, c], N), N)[:n] for c in range(2)], axis=1)


# Akord: (bass, nada tangan kanan)
CH = {
    "Am": (45, [64, 69, 72]), "F": (41, [65, 69, 72]), "C": (48, [64, 67, 72]),
    "G": (43, [62, 67, 71]), "Dm": (50, [62, 65, 69]), "Esus": (40, [64, 69, 71]),
    "E": (40, [64, 68, 71]), "Fmaj7": (41, [64, 69, 72]), "Am9": (45, [64, 71, 72]),
}
PROG = ["Am", "F", "C", "G", "Am", "F", "Dm", "Esus", "Am", "F", "C", "G", "Fmaj7", "G", "Am", "Am9"]
# Melodi: senarai (bar, rentak_mula, tempoh_rentak, nota)
MEL = [
    (4, 0, 2, 76), (4, 2, 1, 74), (4, 3, 1, 72),
    (5, 0, 3, 72), (5, 3, 1, 69),
    (6, 0, 2, 74), (6, 2, 1, 76), (6, 3, 1, 77),
    (7, 0, 4, 76),
    (8, 0, 2, 69), (8, 2, 1, 72), (8, 3, 1, 76),
    (9, 0, 2, 77), (9, 2, 1, 76), (9, 3, 1, 72),
    (10, 0, 2, 76), (10, 2, 1, 74), (10, 3, 1, 72),
    (11, 0, 4, 74),
    (12, 0, 2, 72), (12, 2, 2, 69),
    (13, 0, 2, 71), (13, 2, 2, 74),
    (14, 0, 4, 72),
    (15, 0, 4, 69),
]


# Frasa 4-bar: A = intro, B = melodi 1, C = melodi 2, D = penutup
PHRASES = {16: [0, 1, 2, 3], 12: [0, 1, 3], 8: [0, 3]}


def arrange(span, min_bar=3.3):
    """Pilih bilangan bar terbanyak yang masih memberi bar >= min_bar saat (<= ~72 BPM)."""
    nb = next((k for k in (16, 12, 8) if span / k >= min_bar), 8)
    keep = [p * 4 + i for p in PHRASES[nb] for i in range(4)]
    remap = {b: k for k, b in enumerate(keep)}
    prog = [PROG[b] for b in keep]
    mel = [(remap[b], st, du, m) for b, st, du, m in MEL if b in remap]
    return prog, mel


def main():
    out, total = sys.argv[1], float(sys.argv[2])
    tail = 3.2  # akord akhir berdering
    prog, mel = arrange(total - tail)
    bars = len(prog)
    bar = (total - tail) / bars
    print(f"{bars} bar, {60 / (bar / 4):.1f} BPM")
    beat = bar / 4
    n = int(SR * (total + 4))
    L = np.zeros(n)
    P = np.zeros(n)

    def add(buf, y, t0):
        i = int(t0 * SR)
        j = min(n, i + len(y))
        buf[i:j] += y[:j - i]

    for b, name in enumerate(prog):
        bass, tones = CH[name]
        t0 = b * bar
        last = b == bars - 1
        dur_bar = bar + (tail if last else 0)
        add(L, piano(bass, dur_bar, 0.55) + 0.5 * piano(bass + 12, dur_bar, 0.35), t0)
        add(P, pad([bass + 12] + tones, dur_bar), t0)
        if last:
            for k, m in enumerate(tones + [tones[0] + 12]):
                add(L, piano(m, dur_bar - k * beat / 2, 0.42), t0 + k * beat / 2 + RNG.normal(0, 0.008))
            continue
        pat = [0, 1, 2, 1, 0, 1, 2, 1]
        for e, idx in enumerate(pat):
            m = tones[idx] - (12 if e % 4 == 0 and idx == 0 and tones[0] > 64 else 0)
            v = 0.34 + 0.08 * (e % 4 == 0) + RNG.normal(0, 0.03)
            add(L, piano(m, beat * 1.4, v), t0 + e * beat / 2 + RNG.normal(0, 0.008))
    for b, st, du, m in mel:
        add(L, piano(m, du * beat * 0.95, 0.62 + RNG.normal(0, 0.03)), b * bar + st * beat + RNG.normal(0, 0.01))

    dry = 0.9 * L + P
    # fade masuk/keluar
    t = np.arange(n) / SR
    dry *= np.minimum(1, t / 1.5)
    ir = reverb_ir()
    wet = conv(dry, ir)[:n]
    st = np.stack([dry, dry], axis=1) * 0.78 + wet * 0.38
    end = int(total * SR)
    st = st[:end]
    fo = int(2.5 * SR)
    st[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    st /= np.max(np.abs(st)) / 0.89
    w = wave.open(out, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
    w.close()


if __name__ == "__main__":
    main()
