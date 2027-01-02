"""The orchestra: turns a Score into sound with FluidSynth and the MuseScore General sound font (MIT).
What is played is decided by the episode's score.py, which strings together the mood cues of cues.py."""
import os
import random
import subprocess
import mido
import numpy as np
import soundfile as sf

SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2")
SR = 48000

# name: (GM program, pan -1..1, stem)
INST = {
    "pf": (0, 0.0, "keys"), "ce": (8, .35, "keys"), "gl": (9, .4, "keys"), "mb": (10, .15, "keys"), "gt": (24, -.35, "keys"), "hp": (46, .45, "keys"),
    "st": (49, 0.0, "strings"), "vs": (48, -.25, "strings"), "vn": (40, -.2, "strings"), "vc": (42, .3, "strings"), "cb": (43, .35, "strings"),
    "tr": (44, .1, "strings"), "pz": (45, -.1, "strings"), "fl": (73, -.3, "strings"), "ch": (52, 0.0, "strings"), "hn": (60, .25, "strings"),
    "ti": (47, .1, "strings"),
}
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def P(n):
    """'F#4' -> midi number"""
    k = PC[n[0]]
    i = 1
    while n[i] in "#b":
        k += 1 if n[i] == "#" else -1
        i += 1
    return k + 12 * (int(n[i:]) + 1)


class Score:
    def __init__(self, seed=5):
        self.n, self.c, self.r = [], [], random.Random(seed)

    def note(self, inst, t, d, p, v, loose=.007):
        p = P(p) if isinstance(p, str) else p
        self.n.append((inst, max(0, t + self.r.gauss(0, loose)), max(.05, d), p, int(max(8, min(120, v + self.r.gauss(0, 2.2))))))

    def chord(self, inst, t, d, names, v, roll=0.0):
        for i, p in enumerate(names.split()):
            self.note(inst, t + i * roll, d - i * roll, p, v, .004)

    def line(self, inst, t, beat, s, v, legato=1.02, shape=0.0):
        """'G4:.5 C5:1 r:2' ; shape > 0 leans into the middle of the phrase."""
        q = [x.split(":") for x in s.replace("|", " ").split()]
        tot = sum(float(b) for _, b in q)
        k = 0.0
        for p, b in q:
            b = float(b)
            if p != "r":
                self.note(inst, t + k * beat, b * beat * legato, p, v + shape * np.sin(np.pi * min(1, (k + .3) / tot)))
            k += b
        return t + tot * beat

    def arp(self, inst, t, d, names, v, n=8, ring=1.6, accent=7):
        """Broken chord, n equal notes over d seconds, cycling through the given pitches."""
        ps = names.split()
        for i in range(n):
            self.note(inst, t + d * i / n, d / n * ring, ps[i % len(ps)], v + (accent if i % 4 == 0 else -2 if i % 2 else 0))

    def swell(self, inst, *pts, step=.05):
        """Expression curve (time, 0..127) ..."""
        ts, vs = zip(*pts)
        for t in np.arange(ts[0], ts[-1] + step, step):
            self.c.append((inst, float(t), 11, int(np.interp(t, ts, vs))))

    def pedal(self, t0, t1):
        self.c.append(("pf", t0 + .03, 64, 100))
        self.c.append(("pf", t1 - .02, 64, 0))


class Beats:
    """A Score that counts in beats instead of seconds, for films whose shots change on the beat (no voices): m = Beats(Score(), BEAT)."""
    def __init__(self, s, beat):
        self.s, self.k = s, beat

    def note(self, inst, b, d, p, v, loose=.005):
        for i in (inst if isinstance(inst, tuple) else (inst,)):
            self.s.note(i, b * self.k, d * self.k, p, v, loose)

    def chord(self, inst, b, d, names, v, roll=0.0):
        """roll is in seconds: how long after one another the notes start."""
        self.s.chord(inst, b * self.k, d * self.k, names, v, roll)

    def line(self, inst, b, text, v, legato=1.02, shape=0.0):
        for i in (inst if isinstance(inst, tuple) else (inst,)):
            self.s.line(i, b * self.k, self.k, text, v, legato, shape)

    def arp(self, inst, b, d, names, v, n, ring=1.6):
        self.s.arp(inst, b * self.k, d * self.k, names, v, n, ring)

    def swell(self, inst, *pts):
        self.s.swell(inst, *((b * self.k, v) for b, v in pts))

    def pedal(self, *bs):
        """Pedal down from each beat to the next one."""
        for a, b in zip(bs, bs[1:]):
            self.s.pedal(a * self.k, b * self.k)

    def motif(self, inst, times, v=60, at=4, ring=1.0, last=2.0):
        """The four notes of every film, G C D E, on the beats given. Three times = a question, four = the answer. at = octave of the G."""
        for i, (b, p) in enumerate(zip(times, ("G", "C", "D", "E"))):
            self.note(inst, b, last if i == len(times) - 1 else max(ring, times[i + 1] - b), p + str(at if i == 0 else at + 1), v + 3 * i, .003)


def render(score, out, total):
    """One wav per stem (dry, stereo, float)."""
    os.makedirs(out, exist_ok=True)
    stems = {}
    for stem in ("keys", "strings"):
        names = [k for k, v in INST.items() if v[2] == stem]
        chan = {k: [c for c in range(16) if c != 9][i] for i, k in enumerate(names)}
        ev = []
        for k in names:
            g, p, _ = INST[k]
            c = chan[k]
            ev += [(0, 0, mido.Message("program_change", channel=c, program=g)),
                   (0, 1, mido.Message("control_change", channel=c, control=10, value=int(64 + 63 * p))),
                   (0, 1, mido.Message("control_change", channel=c, control=7, value=100)),
                   (0, 1, mido.Message("control_change", channel=c, control=11, value=100))]
        for i, t, d, p, v in score.n:
            if i in chan:
                ev.append((t, 4, mido.Message("note_on", channel=chan[i], note=p, velocity=v)))
                ev.append((t + d, 2, mido.Message("note_off", channel=chan[i], note=p, velocity=0)))
        for i, t, cc, v in score.c:
            if i in chan:
                ev.append((t, 3, mido.Message("control_change", channel=chan[i], control=cc, value=max(0, min(127, v)))))
        ev.sort(key=lambda e: (e[0], e[1]))
        mid = mido.MidiFile(ticks_per_beat=960)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=500000))
        last = 0
        for t, _, m in ev:
            k = int(round(t * 1920))
            tr.append(m.copy(time=max(0, k - last)))
            last = max(last, k)
        tr.append(mido.MetaMessage("end_of_track", time=1920 * 2))
        f = os.path.join(out, stem)
        mid.save(f + ".mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-o", "synth.dynamic-sample-loading=1", "-o", "synth.polyphony=512",
                        "-O", "float", "-T", "wav", "-F", f + ".wav", SF2, f + ".mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, sr = sf.read(f + ".wav", dtype="float32", always_2d=True)
        assert sr == SR
        n = int(total * SR)
        x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2), "float32")])
        stems[stem] = x
    return stems


def audit(score, total):
    """Harmony check: list sustained semitone rubs, so that nothing sounds like a wrong note."""
    names = "C C# D D# E F F# G G# A A# B".split()
    bad = {}
    for t in np.arange(0, total, .1):
        on = [(p, i, v) for i, a, d, p, v in score.n if a + .06 <= t < a + d - .06 and i not in ("ti",)]
        on.sort()
        for x in range(len(on)):
            for y in range(x + 1, len(on)):
                iv = on[y][0] - on[x][0]
                if iv in (1, 13) or (iv == 11 and on[x][0] < 55):
                    k = (on[x][1], names[on[x][0] % 12] + str(on[x][0] // 12 - 1), on[y][1], names[on[y][0] % 12] + str(on[y][0] // 12 - 1))
                    bad.setdefault(k, []).append(round(float(t), 1))
    return bad
