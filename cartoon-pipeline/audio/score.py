"""Skor muzik asal "Abang Dah Makan" - digubah terus dalam kod, diselaraskan dengan babak, dimainkan FluidSynth.
guna: python audio/score.py work/cues.json work/stems [soundfont.sf2]"""
import json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import mido
cue = json.load(open(sys.argv[1])); out = sys.argv[2]; SF = sys.argv[3] if len(sys.argv) > 3 else "/usr/share/sounds/sf2/MuseScore_General_Full.sf2"; os.makedirs(out, exist_ok=True); random.seed(7)
SH = {s["id"]: s for s in cue["shots"]}; LN = {l["id"]: l for l in cue["lines"]}; a = lambda i: SH[i]["t0"]; z = lambda i: SH[i]["t1"]
PC = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11); PC.update({"C#": 1, "F#": 6, "G#": 8, "D#": 3, "A#": 10})
def n(s): return PC[s[:-1]] + 12 * (int(s[-1]) + 1)
Q = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "sus4": (0, 5, 7), "add9": (0, 4, 7, 14), "m7": (0, 3, 7, 10), "madd9": (0, 3, 7, 14), "7b9": (0, 4, 7, 10, 13), "sus2": (0, 2, 7)}
def chord(c, tr=0):  # -> (bass pitch class, [pitch classes])
    c, _, b = c.partition("/"); r = c[:2] if len(c) > 1 and c[1] in "b#" else c[:1]; pcs = [(PC[r] + i + tr) % 12 for i in Q[c[len(r):]]]; return ((PC[b] + tr) % 12 if b else pcs[0]), pcs
INS = dict(piano=0, guitar=24, bass=32, cello=42, pizz=45, harp=46, timp=47, pad=49, strings=48, choir=52, flute=73, clar=71, cel=8, box=10, vibes=11, trem=44, horn=60, violin=40)
TR = {k: [] for k in INS}; CC = {k: [] for k in INS}
def note(tr, t, d, p, v, hum=.008): TR[tr].append((max(0, t + random.uniform(-hum, hum)), max(.05, d), int(p), max(1, min(127, int(v + random.uniform(-4, 4))))))
def expr(tr, pts):  # expression curve [(t, 0..127)...]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        k = max(1, int((t1 - t0) / .06)); [CC[tr].append((t0 + (t1 - t0) * i / k, 11, int(v0 + (v1 - v0) * i / k))) for i in range(k)]
    CC[tr].append((pts[-1][0], 11, int(pts[-1][1])))
def ped(tr, t0, t1): CC[tr].append((t0 + .02, 64, 127)); CC[tr].append((t1 - .03, 64, 0))
def near(pc, c): p = c + ((pc - c) % 12); return p - 12 if p - c > 6 else p
def voice(pcs, centre, prev=None):  # close voicing with little movement
    best = None
    for k in range(len(pcs)):
        v = [near(pcs[k], centre - 6)]
        for pc in pcs[k + 1:] + pcs[:k]: v.append(v[-1] + 1 + ((pc - v[-1] - 1) % 12))
        for o in (-12, 0, 12):
            w = [x + o for x in v]; c = abs(sum(w) / len(w) - centre) + (sum(min(abs(x - y) for y in prev) for x in w) if prev else 0)
            if best is None or c < best[0]: best = (c, w)
    return best[1]
# eight-bar theme (beat, length, note); the first five notes sing "a-bang dah ma-kan"
THEME = [(0, .5, "C5"), (.5, 1, "F5"), (1.5, .5, "E5"), (2, 1, "D5"), (3, 1, "C5"), (4, 2.5, "G4"), (6.5, .5, "A4"), (7, .5, "Bb4"), (7.5, .5, "C5"), (8, .5, "D5"), (8.5, 1, "F5"), (9.5, .5, "E5"), (10, 1, "D5"), (11, 1, "A4"), (12, 3, "Bb4"), (15, .5, "A4"), (15.5, .5, "Bb4"),
         (16, .5, "C5"), (16.5, 1, "F5"), (17.5, .5, "G5"), (18, 1.5, "A5"), (19.5, .5, "F5"), (20, 1, "G5"), (21, .5, "F5"), (21.5, 1.5, "D5"), (23, 1, "F5"), (24, .5, "E5"), (24.5, .5, "F5"), (25, 1, "G5"), (26, .5, "F5"), (26.5, .5, "E5"), (27, 1, "C5"), (28, 4, "F5")]
HARM = ["F", "C/E", "Dm", "Bb", "F/A", "Bb", "C", "F"]
class Sec:
    def __init__(s, t0, t1, bars, tr=0): s.t0, s.t1, s.b, s.tr = t0, t1, (t1 - t0) / bars / 4, tr
    def t(s, b): return s.t0 + b * s.b
    def tune(s, ins, b0, b1, at=0, v=78, oct=0, leg=1.02, only=None):
        for b, d, m in THEME:
            if b0 * 4 <= b < b1 * 4 and (only is None or only(b)): note(ins, s.t(b - b0 * 4 + at * 4), d * s.b * leg, n(m) + s.tr + 12 * oct, v + (6 if d >= 1 else 0))
    def pad(s, ins, chords, at=0, v=64, centre=62, bars=1, bass=None, bv=60):
        prev = None
        for i, c in enumerate(chords):
            b, pcs = chord(c, s.tr); vo = voice(pcs, centre + s.tr * .5, prev); prev = vo; t = s.t((at + i * bars) * 4); d = bars * 4 * s.b
            for x in vo: note(ins, t, d * 1.04, x, v)
            if bass: note(bass, t, d * 1.0, near(b, 41), bv)
    def arp(s, ins, chords, at=0, v=58, pat=(0, 2, 3, 4, 5, 4, 3, 2), low=41, div=2, bars=1, pedal=True):
        for i, c in enumerate(chords):
            b, pcs = chord(c, s.tr); r = near(b, low); lad = [r, r + 7 if (b + 7) % 12 in pcs else near(pcs[2], r + 7)]; x = r + 12
            up = sorted({r + 12 + ((pc - r) % 12) for pc in pcs} | {r + 24 + ((pc - r) % 12) for pc in pcs}); lad = [r, up[0] - 5 if (up[0] - 5) % 12 in pcs else up[0]] + up
            t0 = s.t((at + i * bars) * 4); t1 = s.t((at + (i + 1) * bars) * 4); k = int(bars * 4 * div)
            for j in range(k): q = pat[j % len(pat)]; note(ins, t0 + j * s.b / div, (t1 - t0) * .5 if pedal else s.b / div * .95, lad[min(q, len(lad) - 1)], v + (9 if j % (2 * div) == 0 else 0) - (j % 2) * 4)
            if pedal: ped(ins, t0, t1)
hit = lambda ins, t, ns, d, v, roll=0: [note(ins, t + i * roll, d, n(x) if isinstance(x, str) else x, v) for i, x in enumerate(ns)]

# 1 --- cangkuk: hujan, tekanan rendah
t0, t1 = 0, a("title"); hit("pad", t0, ["D2", "A2", "D3", "F3"], t1 - t0 - .1, 70); expr("pad", [(0, 34), (a("s1b"), 74), (a("s1c"), 48), (a("s1d"), 62), (t1 - .25, 118), (t1, 40)]); hit("trem", a("s1b"), ["A4", "D5"], z("s1b") - a("s1b"), 54); expr("trem", [(a("s1b"), 20), (z("s1b"), 92), (z("s1b") + .2, 0)])
hit("piano", .02, ["D2", "D1"], 3, 84); hit("piano", a("s1b") + .1, ["Bb1", "Bb2"], 3, 66); ped("piano", 0, a("s1b")); ped("piano", a("s1b"), a("s1c"))
c0 = a("s1c"); [note("piano", c0 + .2 + i * .62, 1.6, n(m), 52) for i, m in enumerate(["A5", "F5", "E5", "D5"])]; hit("piano", c0 + .1, ["D3", "A3"], 3.2, 42); ped("piano", c0, a("s1d")); c0 = a("s1d"); L = t1 - c0; [note("piano", c0 + .15 + i * L * .2, 1.8, n(m), 50 + i * 5) for i, m in enumerate(["F5", "D5", "Bb4", "A4"])]; hit("piano", c0 + .1, ["Bb2", "F3"], L * .5, 46); hit("piano", c0 + L * .55, ["A2", "E3", "C#4"], L * .42, 56); ped("piano", c0, c0 + L * .5); ped("piano", c0 + L * .54, t1); hit("cello", c0, ["D3"], L * .54, 60); hit("cello", c0 + L * .55, ["C#3"], L * .42, 66); expr("cello", [(c0, 30), (t1 - .3, 108), (t1, 20)])
# tajuk: lima nada motif
s = Sec(a("title"), z("title"), 1.25); hit("piano", s.t0, ["F2", "C3", "A3"], 2.6, 72, .02); [note("piano", s.t0 + .12 + b * .5, d * .52 + .3, n(m), 86) for b, d, m in THEME[:5]]; ped("piano", s.t0, s.t1 + .3); hit("pad", s.t0, ["F2", "C3", "A3", "C4", "F4"], 2.7, 80); expr("pad", [(s.t0, 60), (s.t0 + .9, 112), (s.t1, 34)]); hit("harp", s.t0, ["F3", "A3", "C4", "F4", "A4", "C5"], 2, 60, .045)
# 2 --- kampung
s = Sec(a("s2a"), a("s2f"), 5); H = HARM[:4] + ["Csus4"]; s.arp("guitar", H, v=66, low=43); s.pad("pad", H, v=60, bass="bass", bv=62); expr("pad", [(s.t0, 30), (s.t(6), 82), (s.t(16), 84), (s.t1, 40)]); s.tune("flute", 0, 4, v=80); note("flute", s.t(16), 3.2 * s.b, n("C5"), 70); expr("flute", [(s.t0, 86), (s.t(4), 96), (s.t(12), 100), (s.t(16), 84), (s.t(19.5), 24)]); [note("piano", s.t(4 * i + 2), 1.6, n(m), 44) for i, m in enumerate(["A5", "G5", "F5", "D5", "G5"])]
# ayah minum air
s = Sec(a("s2f"), z("s2f"), 2); [note("piano", s.t(b), d * s.b + .4, n(m), 62) for b, d, m in [(0, .5, "A4"), (.5, 1, "D5"), (1.5, .5, "C5"), (2, 1, "Bb4"), (3, 1, "A4"), (4, 1.5, "F4"), (5.5, .5, "G4"), (6, 2, "A4")]]; hit("piano", s.t(0), ["D2", "A2", "F3"], 3, 50, .03); hit("piano", s.t(4), ["Bb1", "F2", "D3"], 3, 50, .03); ped("piano", s.t(0), s.t(4)); ped("piano", s.t(4), s.t1); hit("cello", s.t(0), ["D3"], 4 * s.b, 58); hit("cello", s.t(4), ["Bb2"], 3.7 * s.b, 58); expr("cello", [(s.t0, 20), (s.t(3), 80), (s.t(6), 84), (s.t1, 10)])
# 3 --- kerja siang malam
s = Sec(a("s3a"), a("s4a"), 3); H = ["Bb", "C", "F/A"]; [[note("pizz", s.t(4 * i + j * .5), .25, q, 70 - (j % 2) * 14) for j, q in enumerate([near(chord(c)[0], 43)] + voice(chord(c)[1], 60) + [near(chord(c)[0], 43) + 12] + voice(chord(c)[1], 60)[::-1])] for i, c in enumerate(H)]
s.pad("pad", H, v=62, bass="cello", bv=58); expr("pad", [(s.t0, 44), (s.t(9), 104), (s.t1, 40)]); expr("cello", [(s.t0, 60), (s.t(9), 100), (s.t1, 20)]); [note("strings", s.t(b), d * s.b * 1.03, n(m), 74) for b, d, m in [(0, 2, "D5"), (2, 1, "F5"), (3, 1, "D5"), (4, 2, "E5"), (6, 1, "G5"), (7, 1, "E5"), (8, 3.5, "F5")]]; expr("strings", [(s.t0, 50), (s.t(8), 104), (s.t1, 20)]); t = a("s3c") + (z("s3c") - a("s3c")) * .46; hit("cel", t, ["F5", "A5", "C6", "F6", "A6"], 1.4, 62, .07); hit("harp", t - .05, ["F4", "A4", "C5", "F5"], 1.4, 58, .06)
# 4 --- lelaki yang ada segalanya: habanera yang licin
s = Sec(a("s4a"), a("s4i"), 6); H = ["Dm", "Gm", "A7", "Dm", "Bb", "A7"]
for i, c in enumerate(H):
    b, pcs = chord(c); r = near(b, 38); [note("bass", s.t(4 * i + x), l * s.b, r + o, 88) for x, l, o in [(0, 1.3, 0), (1.5, .45, 7), (2, .9, 12), (3, .9, 7)]]; [note("pizz", s.t(4 * i + x), .2, r + 12 + o, 58) for x, o in [(0, 0), (1.5, 7), (2, 12), (3, 7)]]; vo = voice(pcs, 60); [[note("vibes", s.t(4 * i + x), .9 * s.b, y, 48) for y in vo] for x in (1, 2.5)]
SLY = [(0, 1.5, "D5"), (1.5, .5, "C#5"), (2, 1, "D5"), (3, 1, "F5"), (4, 1.5, "E5"), (5.5, .5, "Eb5"), (6, 2, "D5"), (8, 1, "C#5"), (9, .5, "E5"), (9.5, .5, "G5"), (10, 2, "Bb5"), (12, 1.5, "A5"), (13.5, .5, "G#5"), (14, 2, "A5"), (16, 1.5, "F5"), (17.5, .5, "E5"), (18, 1, "D5"), (19, 1, "Bb4"), (20, 1.5, "C#5"), (21.5, .5, "E5"), (22, 1.8, "A4")]
[note("clar", s.t(b), d * s.b * .98, n(m) - 12, 72) for b, d, m in SLY]; expr("clar", [(s.t0, 70), (s.t(10), 96), (s.t(16), 84), (s.t1, 50)]); hit("timp", s.t0, ["D2"], 1.4, 84); hit("horn", s.t0, ["D3", "A3"], 1.8, 60); expr("horn", [(s.t0, 104), (s.t0 + 1.8, 20)])
t0, t1 = a("s4i"), z("s4j"); hit("trem", t0, ["A3", "C#4", "G4", "Bb4"], t1 - t0 - .1, 70); expr("trem", [(t0, 24), (t1 - .7, 96), (t1 - .12, 122), (t1, 0)]); hit("cello", t0, ["A2"], t1 - t0, 70); expr("cello", [(t0, 40), (t1 - .2, 120), (t1, 0)]); hit("horn", a("s4j"), ["A2", "E3"], t1 - a("s4j"), 62); expr("horn", [(a("s4j"), 40), (t1 - .15, 110), (t1, 0)])
# 5 --- malam ribut
s = Sec(a("s5a"), a("s5d"), 3); H = ["Dm", "Bb", "Gm"]; [[note("cello", s.t(4 * i + j * .5), s.b * .42, near(chord(c)[0], 38) + [0, 12, 7, 12, 3 if "m" in c else 4, 12, 7, 12][j], 66 + (8 if j % 4 == 0 else 0)) for j in range(8)] for i, c in enumerate(H)]; expr("cello", [(s.t0, 56), (s.t(8), 92), (s.t1, 60)]); s.pad("pad", H, v=64, centre=66); expr("pad", [(s.t0, 26), (s.t(8), 88), (s.t1, 50)]); [note("violin", s.t(b), d * s.b, n(m), 64) for b, d, m in [(0, 4, "A5"), (4, 4, "Bb5"), (8, 4, "D6")]]; expr("violin", [(s.t0, 10), (s.t(6), 58), (s.t1, 44)]); hit("timp", s.t0, ["D2"], 2, 78)
t0, t1 = a("s5d"), z("s5d"); L = t1 - t0; [note("box", t0 + .1 + i * L / 6.4, 1.6, n(m), 60) for i, m in enumerate(["A5", "D6", "C6", "Bb5", "A5", "F5"])]; hit("pad", t0, ["D3", "A3", "F4"], L, 54); expr("pad", [(t0, 40), (t1, 60)])
s = Sec(a("s5e"), a("s5h"), 4); H = ["Dm", "Bb", "Gm", "A7"]; [[note("cello", s.t(4 * i + j * .5), s.b * .44, near(chord(c)[0], 38) + [0, 0, 7, 12, 0, 0, 7, 12][j], 78 + (10 if j % 4 == 0 else 0)) for j in range(8)] for i, c in enumerate(H)]; expr("cello", [(s.t0, 70), (s.t(14), 112), (s.t1, 80)]); s.pad("strings", H, v=70, centre=64); expr("strings", [(s.t0, 44), (s.t(14), 104), (s.t1 - .1, 84), (s.t1, 10)]); [note("timp", s.t(4 * i), 1, n("D2") if i != 3 else n("A1"), 80) for i in range(4)]; hit("horn", s.t(8), ["G2", "D3"], 4 * s.b, 66); hit("horn", s.t(12), ["A2", "E3"], 4 * s.b, 74); expr("horn", [(s.t(8), 40), (s.t1 - .2, 110), (s.t1, 10)])
# hati goyah: hampir senyap
t0, t1 = a("s5h"), a("s6b"); hit("violin", t0, ["A6"], t1 - t0, 58); expr("violin", [(t0, 34), (a("s6a"), 60), (t1 - .1, 116), (t1, 30)]); L = a("s6a") - t0; [note("piano", t0 + .3 + i * L / 4.3, 2, n(m), 46) for i, m in enumerate(["D3", "A3", "F4", "E4"])]; ped("piano", t0, a("s6a"))
t2 = a("s6a"); hit("strings", t2, ["Bb2", "F3", "D4", "F4"], (t1 - t2) * .5, 70); hit("strings", t2 + (t1 - t2) * .5, ["C3", "G3", "E4", "G4"], (t1 - t2) * .52, 78); expr("strings", [(t2, 16), (t1 - .15, 122), (t1, 110)]); L = t1 - t2; [note("harp", t1 - 1.0 + i * .085, 1.4, n(m), 56 + i * 4) for i, m in enumerate(["C4", "E4", "G4", "C5", "E5", "G5", "C6", "E6", "G6", "C7", "E7"])]
# 6 --- kemuncak: dia berlari
s = Sec(a("s6b"), a("s6f"), 4); H = ["F", "C/E", "Dm", "Bb"]; UP = [(0, .5, "C5"), (.5, 1.5, "F5"), (2, .5, "E5"), (2.5, 1.5, "D5"), (4, .5, "C5"), (4.5, 1.5, "G5"), (6, .5, "F5"), (6.5, 1.5, "E5"), (8, .5, "D5"), (8.5, 1.5, "A5"), (10, .5, "G5"), (10.5, 1.5, "F5"), (12, .5, "F5"), (12.5, 1.2, "Bb5"), (13.7, .5, "A5"), (14.2, .6, "Bb5"), (14.8, 1.2, "C6")]
for ins, o, v in (("strings", 0, 104), ("violin", 12, 84), ("horn", -12, 74)): [note(ins, s.t(b), d * s.b * 1.04, n(m) + o, v) for b, d, m in UP]; expr(ins, [(s.t0, 100), (s.t(8), 112), (s.t1 - .06, 127), (s.t1 + .02, 0)])
s.pad("pad", H, v=92, centre=62); s.pad("choir", H, v=74, centre=65); expr("pad", [(s.t0, 92), (s.t1 - .06, 124), (s.t1 + .02, 0)]); expr("choir", [(s.t0, 64), (s.t1 - .06, 116), (s.t1 + .02, 0)]); [[note("cello", s.t(4 * i + j * .5), s.b * .46, near(chord(c)[0], 38) + [0, 12, 7, 12][j % 4], 96) for j in range(8)] for i, c in enumerate(H)]; expr("cello", [(s.t0, 104), (s.t1, 118)]); [[note("timp", s.t(4 * i + x), .8, near(chord(c)[0], 41), v) for x, v in ((0, 104), (2.5, 72), (3, 84))] for i, c in enumerate(H)]; s.arp("piano", H, v=78, low=41, pat=(0, 2, 3, 4, 3, 2, 3, 4)); hit("bass", s.t0, ["F2"], 1, 90)
t0 = a("s6f"); hit("violin", t0 + .02, ["C7"], z("s6f") - t0, 60); expr("violin", [(t0 + .02, 70), (t0 + 1.0, 30), (z("s6f"), 12)]); t = t0 + 1.0; hit("timp", t, ["D2"], 2, 112); hit("piano", t, ["D1", "D2"], 2.4, 92); [note("piano", t + .45 + i * .34, 1.4, n(m), 48) for i, m in enumerate(["A5", "F5", "D5"])]; ped("piano", t, z("s6f"))
s = Sec(a("s6g"), z("s6g"), 1); [hit(ins, s.t(0), ["Bb2", "F3", "D4", "F4", "Bb4"], 2 * s.b, v) for ins, v in (("strings", 100), ("pad", 90), ("choir", 78))]; [hit(ins, s.t(2), ["C3", "G3", "E4", "G4", "C5"], 2.1 * s.b, v) for ins, v in (("strings", 104), ("pad", 94), ("choir", 82))]; [expr(i, [(s.t0, 118), (s.t(2), 124), (s.t1 - .1, 60), (s.t1 + .15, 0)]) for i in ("strings", "pad", "choir")]; hit("timp", s.t(0), ["Bb1"], 1, 112); hit("timp", s.t(2), ["C2"], 1, 104); [note("violin", s.t(b), d * s.b, n(m), 96) for b, d, m in [(0, 1, "F5"), (1, 1, "Bb5"), (2, 1, "G5"), (3, 1.1, "C6")]]; expr("violin", [(s.t0, 116), (s.t1 - .1, 70), (s.t1 + .1, 0)])
# pertemuan: piano seorang diri
s = Sec(a("s6h"), a("s6l"), 4); s.tune("piano", 0, 4, v=66, leg=1.25); H = HARM[:4]; s.arp("piano", H, v=42, low=41, pat=(0, 2, 3, 4), div=1); s.pad("pad", H, v=52, centre=60); expr("pad", [(s.t0, 16), (s.t(8), 58), (s.t1, 34)]); hit("cello", s.t(8), ["D3"], 4 * s.b, 58); hit("cello", s.t(12), ["Bb2"], 3.6 * s.b, 58); expr("cello", [(s.t(8), 12), (s.t(13), 72), (s.t1, 30)])
s = Sec(a("s6l"), a("s7c"), 4); H = ["F/A", "Bb", "C", "F"]; s.pad("pad", H, v=80, bass="cello", bv=72); s.pad("choir", H[:2], v=58, centre=65); [note("strings", s.t(b), d * s.b * 1.05, n(m), 88) for b, d, m in [(0, .5, "C5"), (.5, 1, "F5"), (1.5, .5, "G5"), (2, 1.5, "A5"), (3.5, .5, "F5"), (4, 1, "G5"), (5, .5, "F5"), (5.5, 1.5, "D5"), (7, 1, "F5"), (8, 1.5, "G5"), (9.5, .5, "F5"), (10, 1, "E5"), (11, 1, "C5"), (12, 3.8, "F5")]]
for i, (lo, hi) in dict(pad=(40, 108), strings=(36, 116), cello=(50, 104), choir=(20, 88)).items(): expr(i, [(s.t0, lo), (s.t(3), hi), (s.t(6), hi - 6), (s.t(9), hi * .55), (s.t(13), hi * .74), (s.t1, 24)])
s.arp("piano", H, v=50, low=41, pat=(0, 2, 3, 4, 5, 4, 3, 2))
# mereka pulang, dia tinggal
t0, t1 = a("s7c"), z("s7c"); L = t1 - t0; [note("flute", t0 + .1 + b * .46, d * .48, n(m), 72) for b, d, m in THEME[:5]]; expr("flute", [(t0, 92), (t0 + L * .55, 60), (t0 + L * .62, 0)]); hit("guitar", t0 + .05, ["F2", "C3", "A3", "C4"], 1.6, 62, .05); hit("pad", t0, ["F3", "C4", "A4"], L * .5, 60); hit("pad", t0 + L * .5, ["D3", "A3", "F4"], L * .5, 58); expr("pad", [(t0, 60), (t0 + L * .5, 56), (t1, 20)]); [note("piano", t0 + L * .52 + i * .42, 2, n(m), 50 - i * 3) for i, m in enumerate(["E5", "D5", "A4", "F4"])]; hit("piano", t0 + L * .5, ["D2", "A2"], 2.4, 48); ped("piano", t0 + L * .5, t1)
# 7 --- sebungkus nasi bertiga
s = Sec(a("s8a"), a("s8c"), 3); H = ["F", "C/E", "Bb"]; s.arp("guitar", H, v=66, low=43); s.pad("pad", H, v=62, bass="bass", bv=58); expr("pad", [(s.t0, 26), (s.t(6), 84), (s.t1, 40)]); s.tune("piano", 0, 2, v=70, leg=1.2); [note("piano", s.t(b), d * s.b * 1.2, n(m), 70) for b, d, m in [(8, .5, "D5"), (8.5, 1, "F5"), (9.5, .5, "G5"), (10, 2, "F5")]]; [ped("piano", s.t(4 * i), s.t(4 * i + 4)) for i in range(3)]; hit("cel", s.t(10), ["F5", "A5", "C6"], 1.4, 44, .09)
# rumah agam
t0, t1 = a("s8c"), z("s8c"); L = t1 - t0; [note("box", t0 + .3 + i * L / 7.6, 2, n(m), 56) for i, m in enumerate(["A5", "D6", "C#6", "Bb5", "A5", "E5"])]; hit("cello", t0, ["D3"], L * .5, 56); hit("cello", t0 + L * .5, ["C#3"], L * .5, 56); expr("cello", [(t0, 10), (t0 + L * .4, 66), (t1, 14)]); hit("violin", t0 + .2, ["A6"], L - .3, 46); expr("violin", [(t0, 6), (t0 + L * .5, 40), (t1, 4)])
# 8 --- dua puluh tahun kemudian (naik satu ton: G major)
s = Sec(a("s9a"), a("s10a"), 5, 2); H = HARM[:4] + ["C"]; s.arp("guitar", H, v=70, low=43); s.pad("pad", H, v=62, bass="bass", bv=66); expr("pad", [(s.t0, 60), (s.t(8), 88), (s.t1, 44)]); s.tune("flute", 0, 4, v=82, oct=0); expr("flute", [(s.t0, 100), (s.t(14), 96), (s.t(16), 80)]); [[note("pizz", s.t(4 * i + x), .22, near(chord(c, 2)[0], 43) + o, 62) for x, o in ((0, 0), (1, 12), (2, 7), (3, 12))] for i, c in enumerate(H)]; [note("cel", s.t(4 * i + 2), 1, n(m) + 2, 46) for i, m in enumerate(["A5", "G5", "F5", "D5", "G5"])]; hit("harp", s.t0, ["G3", "B3", "D4", "G4", "B4", "D5"], 2, 60, .05)
# 9 --- penutup
s = Sec(a("s10a"), a("s10d"), 3, 2); H = ["F/A", "Bb", "C"]; s.tune("strings", 4, 7, v=88); s.tune("piano", 4, 7, v=70, oct=0, leg=1.2); s.pad("pad", H, v=80, bass="cello", bv=74); s.pad("choir", H, v=62, centre=66); s.arp("harp", H, v=48, low=43, pedal=False)
for i, hi in dict(pad=108, strings=112, cello=100, choir=92).items(): expr(i, [(s.t0, hi * .5), (s.t(6), hi * .86), (s.t(11.5), hi), (a("s10d") + .1, hi)])
[ped("piano", s.t(4 * i), s.t(4 * i + 4)) for i in range(3)]; t0, t1 = a("s10d"), z("s10d"); L = t1 - t0
[hit(i, t0, c, L * .8, v) for i, c, v in (("pad", ["G2", "D3", "B3", "D4", "G4"], 82), ("choir", ["G3", "D4", "B4"], 62), ("strings", ["G4", "B4", "G5"], 84), ("cello", ["G2"], 76))]; [expr(i, [(t0 + .12, 108), (t0 + L * .35, 90), (t0 + L * .82, 0)]) for i in ("pad", "strings", "cello", "choir")]; hit("piano", t0, ["G1", "G2", "D3", "B3"], 4, 76, .012); hit("timp", t0, ["G1"], 2, 84); [note("piano", t0 + L * .30 + b * .42, d * .5 + .5, n(m) + 14, 56 - i * 3) for i, (b, d, m) in enumerate(THEME[:5])]; hit("piano", t0 + L * .30 + 4.1 * .42, ["G3", "B3", "D4"], 2, 40, .06); ped("piano", t0, t1)

# ---- MIDI (1 beat = 1 s) and rendering, one stem per instrument
def render(k):
    if not TR[k]: return
    m = mido.MidiFile(ticks_per_beat=960); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage("set_tempo", tempo=1000000)); ev = [(0, 0, mido.Message("program_change", program=INS[k])), (0, 0, mido.Message("control_change", control=7, value=110)), (0, 0, mido.Message("control_change", control=11, value=100))]
    for tt, c, v in CC[k]: ev.append((tt, 1, mido.Message("control_change", control=c, value=max(0, min(127, v)))))
    for tt, d, p, v in TR[k]: ev.append((tt, 3, mido.Message("note_on", note=p, velocity=v))); ev.append((tt + d, 2, mido.Message("note_off", note=p, velocity=40)))
    ev.sort(key=lambda e: (round(e[0] * 960), e[1])); last = 0
    for tt, _, msg in ev: q = round(tt * 960); msg.time = q - last; last = q; t.append(msg)
    t.append(mido.MetaMessage("end_of_track", time=960 * 3)); f = f"{out}/{k}.mid"; m.save(f); subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", "48000", "-T", "wav", "-O", "s24", "-F", f"{out}/{k}.wav", SF, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(3) as ex: list(ex.map(render, INS))
print("stems:", " ".join(f"{k}:{len(v)}" for k, v in TR.items() if v))
