"""Timing. Every shot is stretched around the recorded voice line(s) it carries, and the choreography asks for
anchors such as "when does she say 'tolak'" instead of using fixed numbers."""
import json
import os
import re
import sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "audio"))
from lines import LINES                                                     # noqa: E402

VOICE = os.path.join(HERE, "work", "voice")
TEXT = {l[0]: l[3] for l in LINES}
WHO = {l[0]: l[1] for l in LINES}
NARR = {l[0]: bool(l[2]) for l in LINES}

# name, voice line, silence before / after the line, transition in (kind, seconds)
PLAN = [
    ("hook_a", "n01", .18, .05, ("cut", 0)),
    ("hook_b", "n02", .10, .75, ("cut", 0)),
    ("title", None, 0, 2.55, ("cut", 0)),
    ("leak", "n03", .55, .55, ("fade", .45)),
    ("work", "n04", .20, .55, ("cut", 0)),
    ("chores", "n05", .30, .45, ("fade", .30)),
    ("dinner", "n06", .45, 1.05, ("fade", .35)),
    ("arrive", "n07", .55, .45, ("fade", .35)),
    ("offer", "k01", .30, .30, ("cut", 0)),
    ("offer2", "k02", .55, .35, ("cut", 0)),
    ("reply", "i01", .45, .55, ("cut", 0)),
    ("walkaway", "i02", .25, 1.15, ("fade", .35)),
    ("care", "n08", .40, .55, ("fade", .45)),
    ("pawn_give", "n09", .40, .60, ("fade", .40)),
    ("promise", "s01", .35, 1.25, ("fade", .30)),
    ("rise", "n10", .30, .60, ("white", .45)),
    ("lonely", "n11", .40, .70, ("fade", .45)),
    ("passby", "s02", 1.35, 1.75, ("fade", .35)),
    ("ironing", "n12", .40, 1.10, ("fade", .35)),
    ("anniversary", "n13", .40, .45, ("fade", .40)),
    ("reveal", "n14", .35, .45, ("cut", 0)),
    ("impact", None, 0, 3.05, ("cut", 0)),
    ("confront", "i03", .45, .45, ("cut", 0)),
    ("reject", "s03", .45, 1.75, ("cut", 0)),
    ("breakdown", "n15", .55, .65, ("fade", .50)),
    ("child", "a01", 1.10, 1.70, ("cut", 0)),
    ("ending", "n16", .45, .55, ("black", .60)),
    ("endcard", None, 0, 4.1, ("cut", 0)),
]


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


class Line:
    """One recorded line, trimmed; word times are fitted to the script text (not to the recogniser's spelling)."""

    def __init__(self, lid):
        m = json.load(open(os.path.join(VOICE, lid + ".json")))
        self.id, self.text, self.who, self.narr = lid, TEXT[lid], WHO[lid], NARR[lid]
        self.wav, self.sr = sf.read(os.path.join(VOICE, lid + ".wav"), dtype="float32")
        self.dur = len(self.wav) / self.sr
        off = m.get("cut", 0.0)
        # characters -> time, from the recogniser's word stamps
        ct = []
        for w, a, b, _ in m["words"]:
            n = max(1, len(norm(w)))
            ct += [(a - off + (b - a) * i / n, a - off + (b - a) * (i + 1) / n) for i in range(len(norm(w)))]
        self.words, k = [], 0
        tot = sum(len(norm(w)) for w in self.text.split())
        for w in self.text.split():
            n = len(norm(w))
            i0, i1 = [min(len(ct) - 1, round(q * len(ct) / tot)) for q in (k, k + n - 1)]
            self.words.append((w, max(0, ct[i0][0]), min(self.dur, ct[i1][1])))
            k += n
        # loudness envelope -> mouth opening, 100 values a second
        h = self.sr // 100
        e = np.sqrt(np.mean(self.wav[:len(self.wav) // h * h].reshape(-1, h) ** 2, axis=1) + 1e-12)
        self._snap(e)
        w, a, b = self.words[-1]                         # the last word lasts until the voice really stops
        self.words[-1] = (w, a, max(b, float(np.where(e > e.max() * .045)[0][-1]) / 100))
        e = np.convolve(e, np.hanning(7) / np.hanning(7).sum(), "same")
        self.env = np.clip((e / np.percentile(e, 92) - .10) / .85, 0, 1) ** .75

    def _snap(self, e):
        """The recogniser glues pauses to the next word: move word edges to where the sound really starts / stops."""
        quiet = np.convolve(e, np.ones(3) / 3, "same") < e.max() * .045
        runs, i = [], 0
        while i < len(quiet):
            j = i
            while j < len(quiet) and quiet[j] == quiet[i]:
                j += 1
            if quiet[i] and j - i >= 9:
                runs.append((i / 100, j / 100))
            i = j
        out = []
        for w, a, b in self.words:
            for r0, r1 in runs:
                lo, hi = max(a, r0), min(b, r1)
                if hi - lo > .07:
                    if (lo + hi) / 2 < a + (b - a) * .62:
                        a = r1                           # pause comes first: the word starts after it
                        b = max(b, r1 + .11)
                    elif r0 > a + .08:
                        b = min(b, r0)
            if out and a < out[-1][2]:                   # keep neighbours in order
                m = (max(a, out[-1][1] + .08) + out[-1][2]) / 2 if a < out[-1][1] + .08 else a
                out[-1] = (out[-1][0], out[-1][1], m)
                a = m
            out.append((w, a, max(b, a + .06)))
        self.words = out

    def word(self, word, n=1):
        for w, a, b in self.words:
            if norm(w) == norm(word):
                n -= 1
                if n == 0:
                    return a
        raise KeyError(f"{self.id}: no word {word!r}")


class Shot:
    def __init__(self, i, name, lid, t0, d, tr, line_at):
        self.i, self.name, self.lid, self.t0, self.d, self.tr, self.line_at = i, name, lid, t0, d, tr, line_at


class Timeline:
    def __init__(self):
        self.lines, self.shots, self.at = {}, [], {}
        t = 0.0
        for i, (name, lid, pre, post, tr) in enumerate(PLAN):
            d = pre + post
            if lid:
                self.lines[lid] = Line(lid)
                self.at[lid] = t + pre
                d += self.lines[lid].dur
            d = round(d * 30) / 30                       # whole frames
            self.shots.append(Shot(i, name, lid, t, d, tr, self.at.get(lid)))
            t += d
        self.total = t
        self.byname = {s.name: s for s in self.shots}

    def view(self, shot):
        return Anchors(self, shot)

    def find(self, t):
        for s in reversed(self.shots):
            if t >= s.t0 - 1e-6:
                return s
        return self.shots[0]


class Anchors:
    """Times relative to the start of one shot."""

    def __init__(self, tl, shot):
        self.tl, self.shot = tl, shot

    def w(self, lid, word, default=None, n=1):
        return self.tl.at[lid] + self.tl.lines[lid].word(word, n) - self.shot.t0

    def s(self, lid):
        return self.tl.at[lid] - self.shot.t0

    def e(self, lid):
        return self.tl.at[lid] + self.tl.lines[lid].dur - self.shot.t0

    def talk(self, lid, t):
        e = self.tl.lines[lid].env
        k = (t - self.s(lid)) * 100
        if k < 0 or k >= len(e) - 1:
            return 0.0
        i = int(k)
        return float(e[i] * (1 - k + i) + e[i + 1] * (k - i))

    def since(self, name, t):
        """Convert this shot's time to another shot's time."""
        return t + self.shot.t0 - self.tl.byname[name].t0

    def other(self, name):
        return Anchors(self.tl, self.tl.byname[name])


if __name__ == "__main__":
    T = Timeline()
    for s in T.shots:
        print(f"{s.t0:7.2f} {s.d:6.2f}  {s.name:12s} {s.lid or '':4s} {TEXT.get(s.lid, '')[:70]}")
    print(f"total {T.total:.2f} s")
