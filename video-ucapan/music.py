#!/usr/bin/env python3
"""Muzik latar asli untuk video ucapan: piano lembut + pad + bass, disintesis sepenuhnya dengan NumPy.

Tiada sampel atau lagu pihak ketiga digunakan, jadi tiada isu hak cipta (Facebook/Instagram tidak akan
menyekat atau membisukan video). Struktur lagu (D major, 70 BPM, 1 bar = 3.43 s):

  bar 1-2   intro: pad + not piano jarang
  bar 3-13  arpeggio piano + bass        (I - V6 - vi7 - IVmaj7, berulang)
  bar 8-13  melodi                       (masuk bersama perenggan doa)
  bar 14-   kord D penutup, berdengung hingga tamat

usage: music.py OUT.wav [DURATION_S]
"""
import sys
import wave

import numpy as np

SR = 48000
BPM = 70.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
OUT = sys.argv[1]
TOTAL = float(sys.argv[2]) if len(sys.argv) > 2 else 53.5
N = int(round(TOTAL * SR))
rng = np.random.default_rng(7)

NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(note):
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((12 * (octave + 1) + NAMES[name] - 69) / 12)


def lowpass(x, fc, order=2):
    """Zero-phase Butterworth-shaped low-pass in the frequency domain (fine for an offline music bed)."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(x.shape[0], 1 / SR)
    g = 1 / np.sqrt(1 + (f / fc) ** (2 * order))
    return np.fft.irfft(X * (g[:, None] if x.ndim == 2 else g), n=x.shape[0], axis=0)


# ---------------------------------------------------------------- instruments
def piano(f0, vel, length=5.0):
    """Soft 'felt' piano: inharmonic partials, two-stage decay, two detuned strings, hammer thump."""
    n = int(length * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    b = 0.00032                                   # string inharmonicity
    tau = np.clip(2.8 * (220 / f0) ** 0.5, 0.7, 6.0)
    bright = 0.55 + 0.45 * vel                    # harder touch -> brighter tone
    for k in range(1, 13):
        fk = k * f0 * np.sqrt(1 + b * k * k)
        if fk > 9000:
            break
        amp = (bright ** (k - 1)) / k ** 1.35
        tk = tau / (1 + 0.55 * (k - 1))
        env = 0.62 * np.exp(-t / (0.22 * tk)) + 0.38 * np.exp(-t / tk)
        ph = rng.uniform(0, 2 * np.pi)
        det = 1 + 0.00045 * rng.uniform(0.6, 1.0)  # unison strings -> gentle beating
        out += amp * env * (np.sin(2 * np.pi * fk * t + ph) + np.sin(2 * np.pi * fk * det * t + ph * 1.3))
    out *= np.minimum(1, t / 0.006)               # soft (felt) attack
    thump = rng.normal(0, 1, int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / (0.006 * SR))
    out[:thump.size] += 0.04 * thump
    out[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
    return vel * out / 2.2


def pad_voice(f0, n, seed):
    """Warm pad voice: band-limited saw (8 harmonics, 1/k^1.6) x 3 detuned oscillators."""
    r = np.random.default_rng(seed)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for cents in (-7, 0, 7):
        f = f0 * 2 ** (cents / 1200)
        for k in range(1, 9):
            out += np.sin(2 * np.pi * f * k * t + r.uniform(0, 2 * np.pi)) / k ** 1.6
    return out / 3


# ---------------------------------------------------------------- score
CHORDS = {   # piano arpeggio voicing (bass first), pad voicing, bass root
    "D":     (["D3", "A3", "D4", "F#4", "A4"], ["D3", "F#3", "A3", "D4"], "D2"),
    "A/C#":  (["C#3", "A3", "C#4", "E4", "A4"], ["C#3", "E3", "A3", "E4"], "C#2"),
    "Bm7":   (["B2", "F#3", "B3", "D4", "A4"], ["B2", "D3", "F#3", "A3"], "B1"),
    "Gmaj7": (["G2", "D3", "G3", "B3", "F#4"], ["G2", "B2", "D3", "F#3"], "G1"),
    "Asus4": (["A2", "E3", "A3", "D4", "E4"], ["A2", "D3", "E3", "A3"], "A1"),
    "A":     (["A2", "E3", "A3", "C#4", "E4"], ["A2", "C#3", "E3", "A3"], "A1"),
}
PROG = ["D", "A/C#", "Bm7", "Gmaj7"] * 3   # bars 1-12
MELODY = [  # (bar, beat, note, beats) ; bar/beat are 1-based
    (8, 3, "D5", 1), (8, 4, "E5", 1),
    (9, 1, "F#5", 2), (9, 3, "E5", 1), (9, 4, "D5", 1),
    (10, 1, "E5", 2), (10, 3, "A4", 2),
    (11, 1, "D5", 1.5), (11, 2.5, "C#5", 0.5), (11, 3, "D5", 1), (11, 4, "F#5", 1),
    (12, 1, "D5", 2), (12, 3, "E5", 1), (12, 4, "F#5", 1),
    (13, 1, "E5", 2), (13, 3, "C#5", 2),
    (14, 1, "D5", 4),
]


def at(bar, beat=1.0):
    return (bar - 1) * BAR + (beat - 1) * BEAT


mix_l = np.zeros(N)
mix_r = np.zeros(N)


def place(sig, start, gain=1.0, pan=0.0):
    """Add a mono signal at time `start` (s) with constant-power panning (-1 left .. +1 right)."""
    i = int(round(start * SR))
    if i >= N:
        return
    s = sig[: N - i] * gain
    a = (pan + 1) * np.pi / 4
    mix_l[i:i + s.size] += s * np.cos(a)
    mix_r[i:i + s.size] += s * np.sin(a)


def pan_for(f):
    return float(np.clip((np.log2(f / 260)) * 0.35, -0.6, 0.6))


# intro: sparse notes over the pad (bars 1-2)
for bar, beat, note, v in [(1, 1, "A4", 0.42), (1, 3, "F#4", 0.36), (1, 4.5, "D4", 0.30),
                           (2, 1, "E4", 0.40), (2, 3, "C#4", 0.34), (2, 4.5, "A3", 0.30)]:
    place(piano(hz(note), v, 4.5), at(bar, beat) + rng.uniform(0, 0.012), 1.0, pan_for(hz(note)))

# arpeggios, bars 3-13 (8th notes, pattern 0 1 2 3 4 3 2 1), with a gentle swell
arp_bars = [(b, PROG[b - 1]) for b in range(3, 13)] + [(13, "Asus4")]
for bar, ch in arp_bars:
    notes = CHORDS[ch][0]
    for step, idx in enumerate([0, 1, 2, 3, 4, 3, 2, 1]):
        if bar == 13 and step >= 4:                # sus4 resolves to A major on beat 3
            notes = CHORDS["A"][0]
        swell = 0.42 + 0.18 * np.sin(np.pi * min(1, (bar - 3) / 9))
        vel = swell * (1.12 if step == 0 else 0.86 if step % 2 else 0.95) * rng.uniform(0.92, 1.05)
        f = hz(notes[idx])
        place(piano(f, vel, 3.6 if idx else 4.6), at(bar) + step * BEAT / 2 + rng.uniform(0, 0.010),
              0.9, pan_for(f))

# melody (bars 8-14), a little louder and slightly right
for bar, beat, note, beats in MELODY:
    f = hz(note)
    length = max(2.2, beats * BEAT + 1.6) if bar < 14 else 8.5
    place(piano(f, 0.62 * rng.uniform(0.95, 1.05), length), at(bar, beat) + rng.uniform(0, 0.008), 1.05, 0.18)

# final chord, bar 14: rolled, long ring
for k, note in enumerate(["D2", "A2", "D3", "F#3", "A3", "D4"]):
    place(piano(hz(note), 0.50 - 0.03 * k, 8.5), at(14) + 0.045 * k, 0.95, pan_for(hz(note)))

# bass: soft sine roots, bars 3-14
for bar in range(3, 15):
    ch = "D" if bar == 14 else ("Asus4" if bar == 13 else PROG[bar - 1])
    f = hz(CHORDS[ch][2])
    length = BAR + 1.2 if bar < 14 else TOTAL - at(14)
    t = np.arange(int(length * SR)) / SR
    env = np.minimum(1, t / 0.08) * np.exp(-t / (2.6 if bar < 14 else 4.0))
    env[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))
    place((np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t)) * env, at(bar), 0.16, 0.0)

# pad: one segment per bar (2 for bar 13), crossfaded with slow attack/release
pad_l = np.zeros(N)
pad_r = np.zeros(N)
segments = [(at(b), at(b + 1), PROG[b - 1]) for b in range(1, 13)]
segments += [(at(13), at(13, 3), "Asus4"), (at(13, 3), at(14), "A"), (at(14), TOTAL, "D")]
for si, (s0, s1, ch) in enumerate(segments):
    att, rel = 0.9, 1.6
    i0 = int(round(max(0, s0 - 0.25) * SR))
    i1 = min(N, int(round((s1 + rel) * SR)))
    n = i1 - i0
    t = np.arange(n) / SR
    env = np.clip(t / att, 0, 1) * np.clip((s1 + rel - (i0 / SR + t)) / rel, 0, 1)
    for vi, note in enumerate(CHORDS[ch][1]):
        f = hz(note)
        pad_l[i0:i1] += pad_voice(f * 0.9995, n, 1000 + si * 10 + vi) * env
        pad_r[i0:i1] += pad_voice(f * 1.0005, n, 2000 + si * 10 + vi) * env
pad = lowpass(np.stack([pad_l, pad_r], 1), 900, 2)
lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.13 * np.arange(N) / SR)
pad *= lfo[:, None]
intro = np.clip(np.arange(N) / SR / 2.5, 0, 1)    # pad fades in over the first 2.5 s
pad *= intro[:, None] * 0.055

dry = np.stack([mix_l, mix_r], 1) + pad

# ---------------------------------------------------------------- reverb (synthetic hall, ~2.6 s RT60)
ir_len = int(3.6 * SR)
t = np.arange(ir_len) / SR
ir = np.zeros((ir_len, 2))
for ch in range(2):
    noise = rng.normal(0, 1, ir_len)
    dark = lowpass(noise, 2500, 2)
    w = np.exp(-t / 0.35)                         # tail gets darker as it decays
    ir[:, ch] = (noise * w + dark * (1 - w)) * np.exp(-t * 6.91 / 2.6)
pre = int(0.022 * SR)
ir = np.concatenate([np.zeros((pre, 2)), ir])[:ir_len]
for d, g in [(0.011, 0.5), (0.019, 0.35), (0.027, 0.3), (0.041, 0.22)]:   # early reflections
    ir[int(d * SR), 0] += g * 6
    ir[int((d + 0.003) * SR), 1] += g * 6
ir /= np.sqrt((ir ** 2).sum(0, keepdims=True))
L = 1 << int(np.ceil(np.log2(N + ir_len)))
wet = np.fft.irfft(np.fft.rfft(dry, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:N]
wet = lowpass(wet, 6000, 1)
y = dry * 0.78 + wet * 0.30

# gentle high-pass (remove sub rumble below ~35 Hz) and end fade
Y = np.fft.rfft(y, axis=0)
f = np.fft.rfftfreq(N, 1 / SR)
Y *= (1 / np.sqrt(1 + (35 / np.maximum(f, 1e-3)) ** 4))[:, None]
y = np.fft.irfft(Y, n=N, axis=0)
fade = np.clip((TOTAL - np.arange(N) / SR) / 3.0, 0, 1) ** 1.5
y *= fade[:, None]
y *= np.clip(np.arange(N) / (0.05 * SR), 0, 1)[:, None]

peak = np.abs(y).max()
y = y / peak * 10 ** (-3 / 20)                    # peak -3 dBFS; loudness is set later by loudnorm
pcm = np.clip(np.round(y * 8388607), -8388608, 8388607).astype(np.int32)
raw = (pcm.astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3]).tobytes()   # 24-bit little endian
with wave.open(OUT, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(3)
    wf.setframerate(SR)
    wf.writeframes(raw)
print(f"wrote {OUT}: {TOTAL:.2f}s, bars={TOTAL / BAR:.2f}, final chord at {at(14):.2f}s, peak was {peak:.3f}")
