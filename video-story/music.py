#!/usr/bin/env python3
"""Penjana muzik latar asli (bebas hak cipta) untuk video cerita.

Semua bunyi disintesis dengan NumPy/SciPy: piano (sintesis aditif dengan
inharmonisiti + dua tali sedikit sumbang), pad lembut, loceng/celesta untuk
melodi, bes, dan perkusi ringan.  Tiada sampel atau lagu orang lain digunakan,
jadi hasilnya selamat dimuat naik ke Facebook/Instagram/YouTube tanpa tuntutan
hak cipta.

Guna:
    python3 music.py plan.json keluaran_prefix
Fail plan (JSON) menerangkan tempo dan bahagian; lihat PLAN_LALAI di bawah.
Setiap "piece" dalam plan ditulis sebagai <prefix>_<nama>.wav (48 kHz, stereo,
float32).
"""
import json
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
RNG = np.random.default_rng(1212)


def midi_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


# ---------------------------------------------------------------- instrumen

def piano_note(m, hold, vel):
    """Satu not piano. hold = tempoh sebelum damper (saat)."""
    f0 = midi_hz(m)
    tail = 1.2
    n = int((hold + tail) * SR)
    t = np.arange(n) / SR
    B = 0.00018 * 2 ** ((m - 60) / 20)              # inharmonisiti
    t60 = float(np.clip(13.0 * 2 ** (-(m - 21) / 17.0), 0.9, 13.0))
    out = np.zeros(n)
    kmax = int(min(36, 10000 / f0))
    norm = 0.0
    for k in range(1, kmax + 1):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 15000:
            break
        a = k ** -(1.45 - 0.5 * vel) * (0.35 + 0.65 * abs(np.sin(np.pi * k * 0.137)))
        a *= np.exp(-(k - 1) * (0.10 - 0.05 * vel))
        tk = t60 / (1 + 0.16 * (k - 1))
        env = 0.65 * np.exp(-6.9 * t / (0.22 * tk)) + 0.35 * np.exp(-6.9 * t / tk)
        d = 0.00032 * (1 + 0.3 * RNG.standard_normal())
        p1, p2 = RNG.uniform(0, 2 * np.pi, 2)
        out += a * env * (np.cos(2 * np.pi * fk * t + p1) + np.cos(2 * np.pi * fk * (1 + d) * t + p2))
        norm += a * a
    out /= np.sqrt(norm) * 2
    out *= 1 - np.exp(-t / 0.0015)
    rel = t > hold
    out[rel] *= np.exp(-(t[rel] - hold) / 0.11)
    # bunyi tukul (hammer)
    hn = RNG.standard_normal(int(0.05 * SR))
    sos = butter(2, [150, 2500], btype="band", fs=SR, output="sos")
    hn = sosfilt(sos, hn) * np.exp(-np.arange(len(hn)) / SR / 0.004) * 0.05
    out[: len(hn)] += hn
    return out * vel


def bell_note(m, vel):
    """Loceng lembut ala celesta/kotak muzik."""
    f0 = midi_hz(m)
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    parts = [(1.0, 1.0, 2.6), (2.0, 0.35, 1.2), (3.0, 0.12, 0.7), (4.2, 0.07, 0.35), (5.4, 0.03, 0.2)]
    out = np.zeros(n)
    for r, a, t60 in parts:
        if f0 * r > 16000:
            continue
        out += a * np.exp(-6.9 * t / t60) * np.sin(2 * np.pi * f0 * r * t + RNG.uniform(0, 6.28))
    out *= 1 - np.exp(-t / 0.002)
    return out * vel * 0.55


def pad_chord(notes, dur, vel):
    """Pad hangat: 3 suara sawtooth sedikit sumbang, ditapis lembut. Stereo."""
    att, rel = 1.1, 1.3
    n = int((dur + rel) * SR)
    t = np.arange(n) / SR
    L = np.zeros(n)
    R = np.zeros(n)
    for i, m in enumerate(notes):
        f0 = midi_hz(m)
        for j, cents in enumerate((-7, 0, 7)):
            f = f0 * 2 ** (cents / 1200)
            vib = 1 + 0.0015 * np.sin(2 * np.pi * (4.6 + 0.4 * j) * t + RNG.uniform(0, 6.28))
            ph = 2 * np.pi * f * np.cumsum(vib) / SR
            s = np.zeros(n)
            for k in range(1, int(min(16, 3200 / f)) + 1):
                s += np.sin(k * ph) / k * np.exp(-k / 4.5)
            pan = (j - 1) * 0.55
            L += s * (1 - pan) * 0.5
            R += s * (1 + pan) * 0.5
    env = np.clip(t / att, 0, 1) ** 1.5
    env *= np.where(t > dur, np.exp(-(t - dur) / (rel / 4)), 1.0)
    env *= 1 + 0.08 * np.sin(2 * np.pi * 0.17 * t)
    k = vel / (len(notes) * 3) * 0.9
    return np.stack([L * env * k, R * env * k])


def bass_note(m, hold, vel):
    f0 = midi_hz(m)
    n = int((hold + 0.4) * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) + 0.28 * np.sin(4 * np.pi * f0 * t) + 0.07 * np.sin(6 * np.pi * f0 * t)
    env = (1 - np.exp(-t / 0.012)) * np.exp(-6.9 * t / 4.5)
    env *= np.where(t > hold, np.exp(-(t - hold) / 0.08), 1.0)
    return s * env * vel * 0.5


def kick(vel):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 55 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.16) * (1 - np.exp(-t / 0.002)) * vel * 0.55


def shaker(vel):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    s = RNG.standard_normal(n)
    sos = butter(2, [4500, 12000], btype="band", fs=SR, output="sos")
    s = sosfilt(sos, s)
    return s * (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.028) * vel * 0.16


def tap(vel):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    s = RNG.standard_normal(n)
    sos = butter(2, [700, 2600], btype="band", fs=SR, output="sos")
    s = sosfilt(sos, s) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.8
    return s * np.exp(-t / 0.035) * vel * 0.12


# ---------------------------------------------------------------- akord & melodi

CHORDS = {
    #       bes   arpeggio (tangan kanan)      pad
    "D":     (38, [57, 62, 66, 69],  [62, 66, 69]),
    "A/C#":  (37, [57, 61, 64, 69],  [61, 64, 69]),
    "Bm":    (35, [54, 59, 62, 66],  [59, 62, 66]),
    "G":     (31, [55, 59, 62, 67],  [59, 62, 67]),
    "D/F#":  (30, [57, 62, 66, 69],  [62, 66, 69]),
    "Em7":   (28, [55, 59, 62, 64],  [59, 62, 64]),
    "A":     (33, [57, 61, 64, 69],  [61, 64, 69]),
    "Asus4": (33, [57, 62, 64, 69],  [62, 64, 69]),
    "F#m":   (30, [54, 57, 61, 66],  [57, 61, 66]),
}

PLAN_LALAI = {
    "bpm": 72,
    "pieces": {
        "utama": [
            {"name": "intro", "chords": ["D", "Asus4"], "piano": 0.42, "pad": 0.25, "fade_in_beats": 2},
            {"name": "A", "chords": ["D", "A/C#", "Bm", "G", "D/F#", "G", "Em7", "A"],
             "piano": 0.48, "pad": 0.45, "bass": 0.55, "bass_from_bar": 2, "melody": "p1", "bells": 0.8},
            {"name": "B", "chords": ["D", "A/C#", "Bm", "G", "D/F#", "G", "Em7", "A"],
             "piano": 0.55, "pad": 0.6, "bass": 0.7, "melody": "p2", "bells": 0.9, "perc": 0.9},
            {"name": "C", "chords": ["G", "D/F#", "Em7", "Asus4"], "piano": 0.42, "pad": 0.55,
             "bass": 0.5, "melody": "bridge", "bells": 0.7, "block": True, "fade_out_beats": 2},
        ],
        "penutup": [
            {"name": "outro", "chords": ["D", "A/C#", "Bm", "G", "D"], "piano": 0.4, "pad": 0.45,
             "bass": 0.45, "melody": "outro", "bells": 0.75, "final_ring": 5.0},
        ],
    },
}

# (bar, rentak dalam bar, midi, tempoh dalam rentak)
def _phrase(rows):
    out = []
    for bar, notes in enumerate(rows):
        b = 0.0
        for m, d in notes:
            if m is not None:
                out.append((bar, b, m, d))
            b += d
    return out


MELODIES = {
    "p1": _phrase([
        [(78, 1.5), (76, .5), (74, 1), (69, 1)],
        [(73, 1.5), (74, .5), (76, 2)],
        [(74, 1.5), (73, .5), (71, 1), (66, 1)],
        [(67, 1), (69, 1), (71, 2)],
        [(69, 1.5), (71, .5), (69, 1), (78, 1)],
        [(76, 1.5), (74, .5), (71, 2)],
        [(74, 1), (76, 1), (79, 1), (78, 1)],
        [(76, 3), (None, 1)],
    ]),
    "p2": _phrase([
        [(78, 1.5), (76, .5), (74, 1), (81, 1)],
        [(79, 1.5), (78, .5), (76, 2)],
        [(78, 1.5), (76, .5), (74, 1), (73, 1)],
        [(71, 1), (69, 1), (74, 2)],
        [(69, 1), (74, 1), (78, 1), (81, 1)],
        [(79, 1.5), (78, .5), (76, 1), (74, 1)],
        [(76, 1.5), (78, .5), (79, 1), (76, 1)],
        [(74, 2), (73, 2)],
    ]),
    "bridge": _phrase([
        [(71, 2), (74, 2)],
        [(69, 2), (66, 2)],
        [(67, 2), (71, 1), (69, 1)],
        [(69, 4)],
    ]),
    "outro": _phrase([
        [(78, 1.5), (76, .5), (74, 1), (69, 1)],
        [(73, 1.5), (74, .5), (76, 2)],
        [(74, 1.5), (73, .5), (71, 1), (66, 1)],
        [(67, 1), (69, 1), (71, 1), (73, 1)],
        [(74, 4)],
    ]),
}

ARP = [0, 1, 2, 3, 2, 1, 2, 3]   # corak 8 not (1/8) setiap bar


# ---------------------------------------------------------------- penyusun

class Bus:
    def __init__(self, seconds):
        self.x = np.zeros((2, int(seconds * SR) + SR))

    def add(self, sig, t, pan=0.0, gain=1.0):
        i = int(round(t * SR))
        if sig.ndim == 1:
            # pan kuasa-sama; pan=0 -> kedua-dua saluran gandaan 1
            a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
            sig = np.stack([sig * np.cos(a), sig * np.sin(a)]) * np.sqrt(2)
        if i < 0:                       # bermula sebelum t=0: buang bahagian awal
            sig = sig[:, -i:]
            i = 0
        n = min(sig.shape[1], self.x.shape[1] - i)
        if n > 0:
            self.x[:, i:i + n] += sig[:, :n] * gain


def reverb_ir(seconds=2.6, predelay=0.022):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((2, n + int(predelay * SR)))
    for ch in range(2):
        noise = RNG.standard_normal(n)
        lo = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), noise) * np.exp(-6.9 * t / 2.4)
        mid = sosfilt(butter(2, [900, 4000], "band", fs=SR, output="sos"), noise) * np.exp(-6.9 * t / 1.9)
        hi = sosfilt(butter(2, 4000, "high", fs=SR, output="sos"), noise) * np.exp(-6.9 * t / 1.0)
        tail = lo + 0.8 * mid + 0.45 * hi
        tail *= 1 - np.exp(-t / 0.04)
        d = int(predelay * SR)
        ir[ch, d:] = tail
        for ms, g in ((7, .5), (13, .35), (19, .3), (29, .22), (37, .16)):
            ir[ch, int((ms + 3 * ch) * SR / 1000)] += g
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    return ir


def render_piece(sections, bpm):
    beat = 60.0 / bpm
    bar = 4 * beat
    total_bars = sum(len(s["chords"]) for s in sections)
    ring = max([s.get("final_ring", 0) for s in sections] + [0])
    seconds = total_bars * bar + ring + 4
    buses = {k: Bus(seconds) for k in ("piano", "bells", "pad", "bass", "perc")}
    gain_curve_pts = []
    t0 = 0.0
    for s in sections:
        nb = len(s["chords"])
        for bi, name in enumerate(s["chords"]):
            bass, arp, padn = CHORDS[name]
            tb = t0 + bi * bar
            last_bar = s is sections[-1] and bi == nb - 1
            hold_bar = bar + (s.get("final_ring", 0) if last_bar else 0)
            pv = s.get("piano", 0)
            if pv:
                if s.get("block") or (last_bar and s.get("final_ring")):
                    # akord blok digulung perlahan
                    for j, m in enumerate([bass + 12] + arp):
                        buses["piano"].add(piano_note(m, hold_bar - j * 0.045, pv * 0.8),
                                           tb + j * 0.045, pan=(m - 60) / 40)
                else:
                    buses["piano"].add(piano_note(bass + 12, bar, pv * 0.85), tb, pan=-0.25)
                    for k, idx in enumerate(ARP):
                        m = arp[idx]
                        hum = RNG.normal(0, 0.006)
                        v = pv * (0.75 + 0.2 * (k % 2 == 0)) * RNG.uniform(0.92, 1.05)
                        buses["piano"].add(piano_note(m, bar - k * beat / 2, v), tb + k * beat / 2 + hum,
                                           pan=(m - 62) / 30)
            if s.get("pad"):
                buses["pad"].add(pad_chord(padn, hold_bar + 0.3, s["pad"]), tb - 0.15)
            if s.get("bass") and bi >= s.get("bass_from_bar", 0):
                # bes dalam julat 69-123 Hz supaya kedengaran di speaker telefon
                bm = bass if bass >= 36 else bass + 12
                fifth = bm + 7 if bm + 7 <= 50 else bm - 5
                buses["bass"].add(bass_note(bm, 2 * beat - 0.05, s["bass"]), tb)
                if not last_bar:
                    buses["bass"].add(bass_note(fifth, 2 * beat - 0.05, s["bass"] * 0.7), tb + 2 * beat)
                else:
                    buses["bass"].add(bass_note(bm, hold_bar, s["bass"] * 0.6), tb + 2 * beat)
            if s.get("perc"):
                pv2 = s["perc"]
                for b in range(4):
                    if b in (0, 2):
                        buses["perc"].add(kick(pv2 * (1.0 if b == 0 else 0.75)), tb + b * beat)
                    else:
                        buses["perc"].add(tap(pv2), tb + b * beat)
                    for h in range(2):
                        acc = 1.0 if h == 1 else 0.6
                        buses["perc"].add(shaker(pv2 * acc * RNG.uniform(0.85, 1.1)),
                                          tb + (b + h / 2) * beat + RNG.normal(0, 0.004), pan=0.35)
        mel = s.get("melody")
        if mel:
            for barno, bb, m, d in MELODIES[mel]:
                tt = t0 + barno * bar + bb * beat + RNG.normal(0, 0.004)
                buses["bells"].add(bell_note(m, s.get("bells", 0.8) * RNG.uniform(0.9, 1.0)), tt, pan=0.15)
                # gandaan piano satu oktaf ke bawah: memberi "badan" pada melodi
                buses["piano"].add(piano_note(m - 12, d * beat * 0.95, s.get("piano", 0.4) * 0.55), tt, pan=0.1)
        # lengkung kekuatan (fade) bagi bahagian
        fi = s.get("fade_in_beats", 0) * beat
        fo = s.get("fade_out_beats", 0) * beat
        gain_curve_pts.append((t0, fi, t0 + nb * bar, fo))
        t0 += nb * bar

    ir = reverb_ir()
    wet = {"piano": 0.24, "bells": 0.42, "pad": 0.5, "bass": 0.04, "perc": 0.14}
    dry = {"piano": 1.0, "bells": 0.85, "pad": 0.75, "bass": 1.0, "perc": 0.8}
    mix = np.zeros_like(buses["piano"].x)
    for k, b in buses.items():
        x = b.x
        mix += dry[k] * x
        if wet[k] > 0:
            w = np.stack([fftconvolve(x[0], ir[0])[: x.shape[1]], fftconvolve(x[1], ir[1])[: x.shape[1]]])
            mix += wet[k] * w
    # fade in/out bahagian
    t = np.arange(mix.shape[1]) / SR
    g = np.ones_like(t)
    for (ts, fi, te, fo) in gain_curve_pts:
        if fi > 0:
            m = (t >= ts) & (t < ts + fi)
            g[m] *= ((t[m] - ts) / fi) ** 2
        if fo > 0:
            m = t >= te - fo
            g[m] *= np.clip((te - t[m]) / fo, 0, 1) ** 1.6
    mix *= g
    # high-pass 30 Hz, normalisasi puncak -3 dBFS (loudness akhir diurus oleh pengadun)
    mix = sosfilt(butter(2, 30, "high", fs=SR, output="sos"), mix, axis=1)
    peak = np.abs(mix).max()
    mix *= 10 ** (-3 / 20) / peak
    # potong senyap di hujung
    e = np.abs(mix).max(axis=0)
    last = np.nonzero(e > 1e-4)[0]
    end = min(mix.shape[1], (last[-1] if len(last) else mix.shape[1]) + int(0.2 * SR))
    mix = mix[:, :end]
    fade = int(0.2 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade)
    return mix.astype(np.float32), total_bars * bar


def write_wav(path, x):
    import wave
    y = np.clip(x.T, -1, 1)
    pcm = (y * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    plan = PLAN_LALAI
    if len(sys.argv) > 2 and sys.argv[1] != "-":
        with open(sys.argv[1]) as f:
            plan = json.load(f)
    prefix = sys.argv[2] if len(sys.argv) > 2 else "muzik"
    info = {}
    for name, sections in plan["pieces"].items():
        x, musical_len = render_piece(sections, plan["bpm"])
        path = f"{prefix}_{name}.wav"
        write_wav(path, x)
        info[name] = {"file": path, "musical_seconds": musical_len, "file_seconds": x.shape[1] / SR}
        print(f"{path}: {musical_len:.2f}s muzik, {x.shape[1] / SR:.2f}s fail")
    print(json.dumps(info))


if __name__ == "__main__":
    main()
