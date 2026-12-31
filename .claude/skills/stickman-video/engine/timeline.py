"""Timing. Every shot is stretched around the recorded voice line(s) it carries, and the choreography asks for
anchors such as "when does she say 'tolak'" instead of using fixed numbers."""
import json
import os
import re
import sys
import numpy as np
import soundfile as sf
from episode import NARR, TEXT, WHO, WORK, story

VOICE = os.path.join(WORK, "voice")
TWICE = set()                                            # words already complained about


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


class Line:
    """One recorded line, trimmed; word times are fitted to the script text (not to the recogniser's spelling)."""

    guess = False                                        # True while the line has not been recorded yet

    def __init__(self, lid):
        self.id, self.text, self.who, self.narr = lid, TEXT[lid], WHO[lid], NARR[lid]
        if not os.path.exists(os.path.join(VOICE, lid + ".json")):
            return self._imagine()
        m = json.load(open(os.path.join(VOICE, lid + ".json")))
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

    def _imagine(self):
        """No recording yet: assume slow storytelling speed, so that pictures can be planned and previewed before the voices."""
        self.guess, self.sr, self.words, t = True, 48000, [], .03
        for w in self.text.split():
            n = .11 + .062 * len(norm(w))
            self.words.append((w, t, t + n))
            t += n + (.55 if w.endswith("...") else .45 if w[-1] in ".?!" else .28 if w[-1] in ",;:" else .035)
        self.dur = self.words[-1][2] + .12
        self.wav = np.zeros(int(self.dur * self.sr), "float32")
        k = np.arange(int(self.dur * 100)) / 100
        said = np.zeros(len(k))
        for _, a, b in self.words:
            said[int(a * 100):int(b * 100)] = 1
        self.env = said * (.35 + .35 * np.abs(np.sin(k * 15)))

    def _snap(self, e):
        """The recogniser glues pauses to the next word: move word edges to where the sound really starts / stops.
        PAUSE in story.py: the shortest silence, in 1/100 s, that is a pause. 16 leaves the stop in "ba-kar" or "cu-kup" inside its word; the first films were made with 9."""
        least = getattr(story, "PAUSE", 9)
        quiet = np.convolve(e, np.ones(3) / 3, "same") < e.max() * .045
        runs, i = [], 0
        while i < len(quiet):
            j = i
            while j < len(quiet) and quiet[j] == quiet[i]:
                j += 1
            if quiet[i] and j - i >= least:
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
        if least > 16:                                   # "berjeriji... dan ada": the recogniser puts a short word before the silence that is written before it
                                                         # (films with 16 or 9 are published and stay as they are)
            for k in range(1, len(out) - 1):
                (w0, a0, _), (w, a, b), (w2, _, b2) = out[k - 1:k + 2]
                late = [r for r in runs if a < r[0] <= b + .05]
                if w0[-1] in ".,?!" and w[-1] not in ".,?!" and late and not any(abs(r[1] - a) < .06 for r in runs):
                    r0, r1 = late[-1]
                    m = r1 + max(.06, (b2 - r1) * len(norm(w)) / (len(norm(w)) + len(norm(w2))))
                    out[k - 1:k + 2] = [(w0, a0, r0), (w, r1, m), (w2, m, max(b2, m + .06))]
        self.words = out

    def word(self, word, n=None):
        """Start of a word inside the line; capital letters make no difference. A word spoken twice wants n=1 or n=2."""
        hits = [a for w, a, b in self.words if norm(w) == norm(word)]
        if len(hits) < (n or 1):
            raise KeyError(f"{self.id}: no word {word!r}" + (f" number {n}" if hits else ""))
        if n is None and len(hits) > 1 and (self.id, norm(word)) not in TWICE:
            TWICE.add((self.id, norm(word)))
            print(f"  {self.id}: {word!r} is spoken {len(hits)} times and the first one was taken; say n=1 or n=2", file=sys.stderr)
        return hits[(n or 1) - 1]


class Shot:
    def __init__(self, i, name, lid, t0, d, tr, line_at):
        self.i, self.name, self.lid, self.t0, self.d, self.tr, self.line_at = i, name, lid, t0, d, tr, line_at


class Timeline:
    def __init__(self):
        self.lines, self.shots, self.at = {}, [], {}
        t = 0.0
        for i, (name, lid, pre, post, tr) in enumerate(story.PLAN):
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

    # absolute times, for music and sound
    def t(self, shot):
        """Start of a shot."""
        return self.byname[shot].t0

    def end(self, shot):
        return self.byname[shot].t0 + self.byname[shot].d

    def w(self, lid, word, n=None):
        """Moment at which a word of a line is spoken (n-th time it occurs)."""
        return self.at[lid] + self.lines[lid].word(word, n)

    def s(self, lid):
        return self.at[lid]

    def e(self, lid):
        return self.at[lid] + self.lines[lid].dur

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

    def w(self, lid, word, default=None, n=None):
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
        g = "~" if s.lid and T.lines[s.lid].guess else " "
        print(f"{s.t0:7.2f} {s.d:6.2f}{g} {s.name:12s} {s.lid or '':4s} {TEXT.get(s.lid, '')[:70]}")
    n = sum(L.guess for L in T.lines.values())
    print(f"total {T.total:.2f} s" + (f"   (~ {n} lines not recorded yet, length estimated)" if n else ""))
