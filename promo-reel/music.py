#!/usr/bin/env python3
"""Muzik latar ASLI untuk video (digubah & disintesis secara prosedural dengan NumPy).

Tiada sampel, tiada lagu orang lain -> bebas tuntutan hak cipta (Facebook/Instagram/TikTok).
Tempo & struktur diambil daripada CONFIG supaya setiap potongan video jatuh tepat pada rentak.

usage: music.py CONFIG.json OUT_RAW.wav [STEMS_DIR]

Struktur (rentak, 100 BPM = 0.6 s/rentak):
  0-6    pembuka: hentakan 'impact' + pad + not piano berkilau + riser
  6-34   groove A: arpeggio piano, pad, bes, kick/clap/shaker       (D A Bm G D A G)
  34-42  breakdown (gerak perlahan): pad + melodi piano, tanpa dram (Bm G)
  42-58  groove B: dram penuh, bes 1/8, melodi                        (D A Bm G-A)
  58-68  kad penutup: impact besar + kord D panjang, pudar keluar
"""
import json, math, os, sys, wave
import numpy as np

cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
STEMS = sys.argv[3] if len(sys.argv) > 3 else None
SR = 48000
BEAT = 60.0 / cfg["bpm"]
TOTAL_BEATS = sum(s["beats"] for s in cfg["shots"]) + cfg["endcard_beats"]
DUR = TOTAL_BEATS * BEAT
N = int((DUR + 2.5) * SR)
RNG = np.random.default_rng(20261209)


def bt(b):
    return b * BEAT


def mf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def tt(n):
    return np.arange(n, dtype=np.float64) / SR


# ------------------------------------------------------------------ penapis (domain FFT)
def resp_bp(fl=None, fh=None, order=2):
    def r(f):
        f = np.maximum(f, 1e-3)
        g = np.ones_like(f)
        if fl:
            g = g / np.sqrt(1 + (fl / f) ** (2 * order))
        if fh:
            g = g / np.sqrt(1 + (f / fh) ** (2 * order))
        return g
    return r


def ffilt(x, resp):
    n = len(x)
    nfft = 1 << int(math.ceil(math.log2(max(n, 2))))
    X = np.fft.rfft(x, nfft)
    return np.fft.irfft(X * resp(np.fft.rfftfreq(nfft, 1 / SR)), nfft)[:n]


def noise(n, seed=None):
    r = np.random.default_rng(seed) if seed is not None else RNG
    return r.standard_normal(n)


def swept_noise(dur, fc_fn, bw_oct=1.0, seed=None):
    """Hingar dengan penapis jalur yang bergerak (STFT): fc_fn(t) -> Hz."""
    n = int(dur * SR)
    win, hop = 1024, 256
    x = np.pad(noise(n + win, seed), (win, win))
    w = np.hanning(win)
    out = np.zeros(len(x))
    fr = np.fft.rfftfreq(win, 1 / SR)
    fr[0] = 1.0
    for i in range(0, len(x) - win, hop):
        t = (i - win + win / 2) / SR
        fc = max(fc_fn(min(max(t, 0.0), dur)), 40.0)
        g = np.exp(-0.5 * (np.log2(fr / fc) / (bw_oct / 2)) ** 2)
        out[i:i + win] += np.fft.irfft(np.fft.rfft(x[i:i + win] * w) * g, win) * w
    out = out[win:win + n] / 1.5
    return out / (np.sqrt(np.mean(out ** 2)) + 1e-9)


# ------------------------------------------------------------------ bas campuran (bus)
class Bus:
    def __init__(self, name):
        self.name = name
        self.x = np.zeros((2, N))

    def add(self, sig, t, pan=0.0, gain=1.0):
        s = int(round(t * SR))
        if s >= N:
            return
        if sig.ndim == 1:
            a = (pan + 1) * math.pi / 4
            sig = np.vstack([sig * math.cos(a), sig * math.sin(a)]) * math.sqrt(2)
        if s < 0:
            sig = sig[:, -s:]
            s = 0
        e = min(N, s + sig.shape[1])
        self.x[:, s:e] += sig[:, :e - s] * gain


B = {k: Bus(k) for k in ["piano", "lead", "pad", "bass", "kick", "perc", "fx"]}


# ------------------------------------------------------------------ instrumen
def piano_note(m, dur, vel, seed, bell=0.0):
    """Piano aditif: separa harmonik tak harmonik, reput dua peringkat, dua tali sedikit sumbang."""
    r = np.random.default_rng(seed)
    f0 = mf(m)
    T = min(dur + 0.6, 7.0)
    n = int(T * SR)
    t = tt(n)
    Bc = 1.2e-4 * (f0 / 261.6)
    out = np.zeros(n)
    nh = max(1, min(20, int(9000 / f0)))
    for k in range(1, nh + 1):
        fk = k * f0 * math.sqrt(1 + Bc * k * k)
        if fk > 14000:
            break
        amp = (1 / k ** 1.25) * (0.55 + 0.45 * abs(math.sin(math.pi * k * 0.13))) * math.exp(-(k - 1) * 0.12 * (1.3 - vel))
        tau = (0.25 + 2.2 * (261.6 / f0) ** 0.65) / (1 + 0.22 * (k - 1))
        env = 0.7 * np.exp(-t / tau) + 0.3 * np.exp(-t / (tau * 5))
        ph = r.uniform(0, 2 * math.pi)
        d = 1 + r.normal(0, 0.00035)
        out += amp * env * (np.sin(2 * math.pi * fk * t + ph) + 0.6 * np.sin(2 * math.pi * fk * d * t + ph * 1.3)) / 1.6
    if bell:
        out += bell * (0.30 * np.sin(2 * math.pi * 2 * f0 * t) * np.exp(-t / 1.1) +
                       0.10 * np.sin(2 * math.pi * 3.0 * f0 * 1.0015 * t) * np.exp(-t / 0.55))
    a = int(0.003 * SR)
    out[:a] *= np.linspace(0, 1, a)
    hn = int(0.015 * SR)
    ham = ffilt(noise(hn, seed) * np.exp(-tt(hn) / 0.003), resp_bp(700, 5000)) * 0.05
    out[:hn] += ham
    rs = int(dur * SR)
    if rs < n:
        out[rs:] *= np.exp(-(t[rs:] - dur) / 0.16)
    return out * vel


def pad_note(m, dur, attack, release, bright=0.5, voices=5, cents=9.0, seed=0):
    """Pad 'strings' hangat: gergaji jalur-terhad (aditif) yang dinyahtala, vibrato perlahan, stereo luas."""
    r = np.random.default_rng(seed)
    f0 = mf(m)
    T = dur + release
    n = int(T * SR)
    t = tt(n)
    env = np.ones(n)
    na = max(int(attack * SR), 1)
    env[:na] = np.sin(np.linspace(0, math.pi / 2, na)) ** 2
    rs = int(dur * SR)
    if rs < n:
        env[rs:] *= np.exp(-(t[rs:] - dur) / (release / 4.0))
    fc = 600 + 1800 * bright
    out = np.zeros((2, n))
    for v in range(voices):
        c = cents * ((v - (voices - 1) / 2) / ((voices - 1) / 2) if voices > 1 else 0)
        fv = f0 * 2 ** (c / 1200)
        vib = 1 + 0.0016 * np.sin(2 * math.pi * (4.6 + 0.35 * v) * t + r.uniform(0, 6.28))
        ph = 2 * math.pi * np.cumsum(fv * vib) / SR + r.uniform(0, 6.28)
        s = np.zeros(n)
        nh = int(min(30, 7000 / fv))
        for k in range(1, nh + 1):
            g = (1 / k) / (1 + (k * fv / fc) ** 2)
            s += g * np.sin(k * ph)
        p = ((v - (voices - 1) / 2) / ((voices - 1) / 2) if voices > 1 else 0) * 0.75
        a = (p + 1) * math.pi / 4
        out[0] += s * math.cos(a)
        out[1] += s * math.sin(a)
    return out * env * (1.4 / voices)


def sub_note(m, dur, vel):
    f0 = mf(m)
    n = int((dur + 0.15) * SR)
    t = tt(n)
    env = 0.82 + 0.18 * np.exp(-t / 0.25)
    a = int(0.006 * SR)
    env[:a] *= np.linspace(0, 1, a)
    rs = int(dur * SR)
    env[rs:] *= np.exp(-(t[rs:] - dur) / 0.05)
    x = (np.sin(2 * math.pi * f0 * t) + 0.35 * np.sin(2 * math.pi * 2 * f0 * t)
         + 0.15 * np.sin(2 * math.pi * 3 * f0 * t))
    return np.tanh(1.6 * x) / math.tanh(1.6) * env * vel


def midbass_note(m, dur, vel):
    """Bes 'pluck' satu oktaf lebih tinggi supaya kedengaran pada pembesar suara telefon."""
    f0 = mf(m)
    n = int((dur + 0.2) * SR)
    t = tt(n)
    s = np.zeros(n)
    for k in range(1, 12):
        s += (1 / k) / (1 + (k * f0 / 900) ** 2) * np.sin(2 * math.pi * k * f0 * t)
    env = np.exp(-t / 0.20)
    a = int(0.004 * SR)
    env[:a] *= np.linspace(0, 1, a)
    rs = int(dur * SR)
    env[rs:] *= np.exp(-(t[rs:] - dur) / 0.04)
    return s * env * vel


def kick(vel=1.0):
    n = int(0.5 * SR)
    t = tt(n)
    f = 56 + 115 * np.exp(-t / 0.030)
    body = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.15)
    click = ffilt(noise(n, 3) * np.exp(-t / 0.002), resp_bp(1500, 9000)) * 0.25
    return np.tanh(1.8 * (body + click)) / math.tanh(1.8) * vel


def clap(vel=1.0, seed=5):
    n = int(0.45 * SR)
    t = tt(n)
    env = np.zeros(n)
    for d in (0.0, 0.010, 0.021):
        s = int(d * SR)
        env[s:] += np.exp(-(t[: n - s]) / 0.0055)
    env += 0.55 * np.exp(-np.maximum(t - 0.024, 0) / 0.11) * (t > 0.024)
    x = ffilt(noise(n, seed), resp_bp(900, 5500)) * env
    return x / (np.abs(x).max() + 1e-9) * vel


def snare(vel=1.0, seed=7):
    n = int(0.35 * SR)
    t = tt(n)
    body = np.sin(2 * math.pi * 190 * t) * np.exp(-t / 0.06)
    nz = ffilt(noise(n, seed), resp_bp(1800, 9000)) * np.exp(-t / 0.13)
    x = 0.6 * body + 0.5 * nz / (np.abs(nz).max() + 1e-9)
    return x * vel


def shaker(vel=1.0, seed=None):
    n = int(0.09 * SR)
    t = tt(n)
    env = (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.035)
    x = ffilt(noise(n, seed), resp_bp(5000, 14000)) * env
    return x / (np.abs(x).max() + 1e-9) * vel


def hat_open(vel=1.0, seed=11):
    n = int(0.35 * SR)
    t = tt(n)
    x = ffilt(noise(n, seed), resp_bp(7000, 16000))
    for f in (6120, 7410, 9030, 10800):
        x += 0.25 * np.sin(2 * math.pi * f * t + f)
    x *= np.exp(-t / 0.12)
    return x / (np.abs(x).max() + 1e-9) * vel


def tom(freq, vel=1.0):
    n = int(0.4 * SR)
    t = tt(n)
    f = freq * (1 + 0.5 * np.exp(-t / 0.03))
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    x += 0.15 * ffilt(noise(n, int(freq)), resp_bp(300, 3000)) * np.exp(-t / 0.03)
    return np.tanh(1.5 * x) * vel


def crash(vel=1.0, seed=13, decay=1.8):
    n = int((decay * 1.6) * SR)
    t = tt(n)
    x = ffilt(noise(n, seed), resp_bp(2800, 15000))
    x = x / (np.abs(x).max() + 1e-9)
    for f in (3150, 4730, 6210, 8890, 11400):
        x += 0.12 * np.sin(2 * math.pi * f * t + f) * np.exp(-t / (decay * 0.5))
    env = np.exp(-t / (decay / 2.5)) * (1 - np.exp(-t / 0.002))
    return x * env * vel


def impact(vel=1.0, seed=17, size=1.0):
    """Hentakan sinematik: sapuan sub 75->32 Hz + 'thump' + crash, sedikit tepu untuk harmonik."""
    n = int(3.2 * SR)
    t = tt(n)
    f = 42 + 58 * np.exp(-t / 0.16)
    boom = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / (0.55 * size))
    thump = ffilt(noise(n, seed), resp_bp(None, 400)) * np.exp(-t / 0.06)
    thump = thump / (np.abs(thump).max() + 1e-9)
    x = np.tanh(1.6 * (boom + 0.5 * thump)) / math.tanh(1.6)
    return x * vel


def riser(dur, vel=1.0, seed=19, f_lo=250, f_hi=5000):
    n = int(dur * SR)
    t = tt(n)
    u = t / dur
    nz = swept_noise(dur, lambda tq: f_lo * (f_hi / f_lo) ** (tq / dur), 1.2, seed)
    tone = np.sin(2 * math.pi * np.cumsum(180 * (8 ** u)) / SR) * 0.25
    env = u ** 2.2
    x = (0.20 * nz + tone) * env
    x[-int(0.045 * SR):] *= np.linspace(1, 0, int(0.045 * SR))     # 'sedutan' sebelum rentak jatuh
    return x * vel


def reverse_cymbal(dur, vel=1.0, seed=23):
    c = crash(1.0, seed, decay=dur * 1.1)[: int(dur * SR)][::-1].copy()
    c[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    return c * vel


def whoosh(dur=0.6, vel=1.0, seed=29):
    def fc(tq):
        u = tq / dur
        return 350 * (9 ** math.sin(math.pi * min(max(u, 0), 1)))
    x = swept_noise(dur, fc, 1.4, seed)
    t = tt(len(x))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    x = x * env
    L = x * np.clip(1.2 - t / dur, 0.2, 1.0)
    R = x * np.clip(0.2 + t / dur, 0.2, 1.0)
    return np.vstack([L, R]) * vel


def swish(dur=0.28, vel=1.0, seed=31):
    x = swept_noise(dur, lambda tq: 2500 + 6000 * tq / dur, 1.0, seed)
    t = tt(len(x))
    return x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 3 * vel


# ------------------------------------------------------------------ gubahan
CH = {"D": [57, 62, 66, 69], "A": [57, 61, 64, 69], "Bm": [59, 62, 66, 71], "G": [59, 62, 67, 71]}
PADLOW = {"D": 50, "A": 45, "Bm": 47, "G": 43}
ROOT = {"D": 38, "A": 33, "Bm": 35, "G": 31}
ARP = {"D": [62, 69, 74, 78, 81], "A": [61, 64, 69, 73, 76], "Bm": [62, 66, 71, 74, 78], "G": [62, 67, 71, 74, 79]}
PATTERN = [0, 1, 2, 3, 4, 3, 2, 1]

# (rentak mula, kord, panjang rentak, bahagian)
plan = [(0, "D", 6, "hook")]
for i, c in enumerate(["D", "A", "Bm", "G", "D", "A", "G"]):
    plan.append((6 + 4 * i, c, 4, "A"))
for i, c in enumerate(["Bm", "G"]):
    plan.append((34 + 4 * i, c, 4, "break"))
for i, c in enumerate(["D", "A", "Bm"]):
    plan.append((42 + 4 * i, c, 4, "B"))
plan += [(54, "G", 2, "B"), (56, "A", 2, "B"), (58, "D", TOTAL_BEATS - 58, "end")]

seed = 100
kicks = []
for b0, ch, nb, sec in plan:
    seed += 1
    t0, dur = bt(b0), bt(nb)
    # ---- pad
    if sec in ("hook", "break", "end"):
        att, bright, g = (1.2 if sec != "end" else 0.05), 0.35, 0.55
    else:
        att, bright, g = 0.25, 0.5, 0.45
    for j, m in enumerate(CH[ch] + [PADLOW[ch]]):
        if sec == "hook" and j == 2:
            m = 64                                               # Dadd9 (E) pada pembuka
        B["pad"].add(pad_note(m, dur, att, 1.6 if sec == "end" else 0.5, bright, seed=seed * 10 + j), t0,
                     gain=g * (0.8 if j == 4 else 1.0))
    # ---- bes
    if sec in ("A", "B", "end", "break"):
        if sec == "B":
            for e in range(nb * 2):
                B["bass"].add(sub_note(ROOT[ch], BEAT * 0.45, 0.9), t0 + e * BEAT / 2)
                B["bass"].add(midbass_note(ROOT[ch] + 12, BEAT * 0.4, 0.55 if e % 2 else 0.7), t0 + e * BEAT / 2)
        elif sec == "A":
            for e in range(0, nb, 2):
                B["bass"].add(sub_note(ROOT[ch], BEAT * 1.9, 0.9), t0 + e * BEAT)
            if b0 >= 10:
                for e in range(nb):
                    B["bass"].add(midbass_note(ROOT[ch] + 12, BEAT * 0.7, 0.5), t0 + e * BEAT)
        elif sec == "break":
            B["bass"].add(sub_note(ROOT[ch], dur * 0.98, 0.6), t0)
        else:  # end
            B["bass"].add(sub_note(ROOT[ch], bt(6), 1.0), t0)
    # ---- arpeggio piano
    if sec in ("A", "B"):
        accents = [0.62, 0.42, 0.52, 0.42, 0.58, 0.42, 0.52, 0.45]
        lvl = (0.75 if b0 == 6 else 0.9) if sec == "A" else 1.0
        for e in range(nb * 2):
            m = ARP[ch][PATTERN[e % 8]]
            jt = RNG.normal(0, 0.004)
            v = accents[e % 8] * lvl * (1 + RNG.normal(0, 0.05))
            B["piano"].add(piano_note(m, BEAT * 0.9, v, seed * 100 + e), t0 + e * BEAT / 2 + jt,
                           pan=(m - 70) / 30.0)
    elif sec == "break":
        for e in range(nb):
            m = ARP[ch][[0, 2, 3, 2][e % 4]]
            B["piano"].add(piano_note(m, BEAT * 1.6, 0.34, seed * 100 + e), t0 + e * BEAT, pan=(m - 70) / 30.0)
    elif sec == "end":
        for e, m in enumerate([62, 66, 69, 74, 78, 81]):          # kord D bergulung ke atas
            B["piano"].add(piano_note(m, bt(7), 0.5 - 0.03 * e, 9000 + e), t0 + e * 0.045, pan=(m - 70) / 30.0)

# ---- melodi (lead: piano + loceng)
melody = [
    # pembuka (Dadd9): not berkilau menurun
    (0.5, 81, 2, 0.40), (1.5, 78, 2, 0.38), (2.5, 76, 2, 0.36), (3.5, 74, 2.5, 0.40),
    # breakdown (Bm, G)
    (34.0, 78, 1.5, 0.62), (35.5, 76, 0.5, 0.50), (36.0, 74, 1.0, 0.55), (37.0, 71, 1.0, 0.50),
    (38.0, 74, 1.5, 0.60), (39.5, 76, 0.5, 0.50), (40.0, 74, 0.5, 0.50), (40.5, 71, 0.5, 0.48), (41.0, 69, 1.0, 0.50),
    # groove B (D, A, Bm, G-A)
    (42.0, 81, 1.0, 0.70), (43.0, 78, 0.5, 0.60), (43.5, 76, 0.5, 0.55), (44.0, 74, 1.5, 0.60), (45.5, 76, 0.5, 0.55),
    (46.0, 76, 1.5, 0.65), (47.5, 74, 0.5, 0.55), (48.0, 73, 1.0, 0.60), (49.0, 69, 1.0, 0.55),
    (50.0, 74, 1.0, 0.65), (51.0, 78, 0.5, 0.60), (51.5, 76, 0.5, 0.55), (52.0, 74, 1.5, 0.60), (53.5, 73, 0.5, 0.55),
    (54.0, 71, 1.0, 0.60), (55.0, 74, 1.0, 0.62), (56.0, 76, 1.0, 0.66), (57.0, 73, 1.0, 0.68),
    # penutup
    (58.0, 74, 6.0, 0.72), (58.0, 81, 6.0, 0.50), (61.0, 78, 1.0, 0.40), (62.0, 76, 1.0, 0.38), (63.0, 74, 3.0, 0.42),
]
for k, (b, m, d, v) in enumerate(melody):
    B["lead"].add(piano_note(m, bt(d), v, 5000 + k, bell=0.8), bt(b) + RNG.normal(0, 0.003), pan=0.1)

# ---- dram
def add_kick(b, v=1.0):
    B["kick"].add(kick(v), bt(b))
    kicks.append(bt(b))


for bar in range(7):                                             # groove A: rentak 6..34
    b0 = 6 + 4 * bar
    add_kick(b0)
    add_kick(b0 + 2, 0.9)
    if bar in (3, 5):
        add_kick(b0 + 2.5, 0.7)
    if bar >= 1:
        B["perc"].add(clap(0.55, seed=bar), bt(b0 + 1), pan=0.05)
        B["perc"].add(clap(0.60, seed=bar + 50), bt(b0 + 3), pan=-0.05)
    for s16 in range(16):
        v = (0.9 if s16 % 4 == 0 else 0.55 if s16 % 2 == 0 else 0.35) * 0.30
        B["perc"].add(shaker(v), bt(b0 + s16 / 4) + RNG.normal(0, 0.003), pan=0.35)
for k, v in enumerate([0.25, 0.35, 0.48, 0.62]):                 # isian kecil sebelum breakdown
    B["perc"].add(snare(v, seed=70 + k), bt(33 + k / 4), pan=-0.1)

for bar in range(4):                                             # groove B: rentak 42..58
    b0 = 42 + 4 * bar
    for q in range(4):
        if bar == 3 and q == 3:
            continue
        add_kick(b0 + q, 1.0 if q % 2 == 0 else 0.85)
    for q in (1, 3):
        if not (bar == 3 and q == 3):
            B["perc"].add(clap(0.6, seed=90 + bar * 2 + q), bt(b0 + q), pan=0.05)
            B["perc"].add(snare(0.42, seed=95 + bar), bt(b0 + q), pan=-0.05)
    for s16 in range(16):
        v = (0.9 if s16 % 4 == 0 else 0.55 if s16 % 2 == 0 else 0.35) * 0.32
        B["perc"].add(shaker(v), bt(b0 + s16 / 4) + RNG.normal(0, 0.003), pan=0.35)
    for q in range(4):
        B["perc"].add(hat_open(0.16), bt(b0 + q + 0.5), pan=-0.3)
for k, f in enumerate([220, 196, 175, 165, 147, 131, 123, 110]):  # isian tom ke kad penutup
    B["perc"].add(tom(f, 0.35 + 0.06 * k), bt(56 + k / 4), pan=0.4 - 0.1 * k)

# ---- kesan bunyi (FX) diselaraskan dengan video
B["fx"].add(impact(0.85), 0.04)
B["fx"].add(crash(0.30, 41), 0.04)
B["fx"].add(riser(bt(3), 0.55, 43), bt(3))
B["fx"].add(reverse_cymbal(bt(1.5), 0.35, 45), bt(4.5))
B["fx"].add(crash(0.32, 47), bt(6))
B["fx"].add(impact(0.45, size=0.7), bt(34))                     # masuk gerak perlahan
B["fx"].add(riser(bt(2), 0.45, 49, 300, 4000), bt(40))
B["fx"].add(reverse_cymbal(bt(1.5), 0.32, 51), bt(40.5))
B["fx"].add(crash(0.30, 53), bt(42))
B["fx"].add(whoosh(0.62, 0.55, 55), bt(45) - 0.31)              # peralihan 'whip'
for c in cfg["captions"]:                                       # 'swish' halus ketika kapsyen masuk
    B["fx"].add(swish(0.28, 0.12, 57 + int(c["start_beat"] * 2)), bt(c["start_beat"]) - 0.06, pan=-0.2)
B["fx"].add(riser(bt(4), 0.60, 59, 220, 6000), bt(54))
B["fx"].add(reverse_cymbal(bt(1.5), 0.40, 61), bt(56.5))
B["fx"].add(impact(1.0, size=1.3), bt(58))                      # kad penutup
B["fx"].add(crash(0.42, 63, decay=2.6), bt(58))
add_kick(58, 1.0)

# ------------------------------------------------------------------ campuran (mix)
def make_ir(t60, seed, predelay=0.022):
    r = np.random.default_rng(seed)
    n = int(t60 * 1.1 * SR)
    t = tt(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    ir = np.zeros((2, n))
    for ch in range(2):
        Nz = np.fft.rfft(r.standard_normal(n))
        acc = np.zeros(n)
        for lo, hi, k in ((0, 300, 1.15), (300, 1200, 1.0), (1200, 4000, 0.8), (4000, 9000, 0.55), (9000, 24001, 0.35)):
            acc += np.fft.irfft(Nz * ((f >= lo) & (f < hi)), n) * np.exp(-6.91 * t / (t60 * k))
        ir[ch] = acc
    a = int(0.004 * SR)
    ir[:, :a] *= np.linspace(0, 1, a)
    ir = np.concatenate([np.zeros((2, int(predelay * SR))), ir], axis=1)
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def convolve(x, ir):
    nfft = 1 << int(math.ceil(math.log2(x.shape[1] + ir.shape[1])))
    y = np.fft.irfft(np.fft.rfft(x, nfft, axis=1) * np.fft.rfft(ir, nfft, axis=1), nfft, axis=1)
    return y[:, :x.shape[1]]


# 'sidechain': pad, bes & arpeggio tunduk sedikit setiap kali kick berbunyi (rasa 'mengepam' lembut)
duck = np.zeros(N)
t_all = tt(N)
for tk in kicks:
    s = int(tk * SR)
    e = min(N, s + int(0.45 * SR))
    duck[s:e] = np.maximum(duck[s:e], np.exp(-(t_all[s:e] - tk) / 0.12))
a = int(0.004 * SR)
duck = np.convolve(duck, np.ones(a) / a, mode="same")
B["pad"].x *= 1 - 0.40 * duck
B["bass"].x *= 1 - 0.35 * duck
B["piano"].x *= 1 - 0.18 * duck

gains = {"piano": 0.46, "lead": 0.52, "pad": 0.20, "bass": 0.17, "kick": 0.42, "perc": 0.85, "fx": 0.36}
sends = {"piano": 0.38, "lead": 0.50, "pad": 0.30, "bass": 0.0, "kick": 0.0, "perc": 0.18, "fx": 0.25}
dry = np.zeros((2, N))
send = np.zeros((2, N))
for k, bus in B.items():
    x = bus.x * gains[k]
    if k == "bass":
        x = np.vstack([ffilt(x[0], resp_bp(30, None, 2)), ffilt(x[1], resp_bp(30, None, 2))])
    dry += x
    send += x * sends[k]
    if STEMS:
        os.makedirs(STEMS, exist_ok=True)
        np.save(f"{STEMS}/{k}.npy", x.astype(np.float32))
ir = make_ir(2.4, 77)
wet = convolve(send, ir) * 0.32
wet = np.vstack([ffilt(wet[0], resp_bp(180, None, 2)), ffilt(wet[1], resp_bp(180, None, 2))])
mix = dry + wet


def master_eq(f):
    f = np.maximum(f, 1e-3)
    hp = 1 / np.sqrt(1 + (40 / f) ** 6)                       # tapis lulus-tinggi 40 Hz (18 dB/okt)
    lp = 1 / np.sqrt(1 + (f / 17500) ** 4)
    presence = 1 + 0.41 * f ** 2 / (f ** 2 + 3000.0 ** 2)      # +3 dB di atas ~3 kHz
    air = 1 + 0.26 * f ** 2 / (f ** 2 + 9000.0 ** 2)           # +2 dB 'udara' di atas ~9 kHz
    return hp * lp * presence * air


mix = np.vstack([ffilt(mix[0], master_eq), ffilt(mix[1], master_eq)])

# pudar keluar pada hujung kad penutup & potong ke panjang video
n_out = int(round(DUR * SR))
fo = int(1.6 * SR)
mix = mix[:, :n_out]
mix[:, -fo:] *= np.cos(np.linspace(0, math.pi / 2, fo)) ** 2
fi = int(0.01 * SR)
mix[:, :fi] *= np.linspace(0, 1, fi)
peak = np.abs(mix).max()
mix = mix / peak * 0.5                                            # ruang kepala; kenyaringan akhir oleh ffmpeg
print(f"durasi {n_out / SR:.3f}s  puncak asal {peak:.3f}  kicks {len(kicks)}", file=sys.stderr)

pcm = np.clip(mix.T * 32767 * 1.0, -32768, 32767).astype("<i2")
with wave.open(OUT, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ditulis", OUT, file=sys.stderr)
