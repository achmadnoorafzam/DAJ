"""Music cues: the sound world of the films, one function per mood.

Every cue is cut from the score of the first film and carries the same four-note motif (G C D E, an umbrella going up), the
same instruments and the same harmony, so any order of cues sounds like one composer. A cue takes the Score and absolute times:
where it starts, where the story turns, where it ends. Times in the middle are taken from spoken words, so music and story
stay in step when a line is recorded again. Cues meet edge to edge: give the end of one as the start of the next.

    from cues import *
    def compose(tl):
        s = Score()
        home(s, tl.t("porch"), tl.t("phone"))
        ...
        return s"""
import numpy as np
from music import Beats, P, Score

def question(s, t0, td, t1):
    """Opening hook. A minor question, and from td a warm answer in F / C. 5-7 s."""
    s.swell("st", (t0, 40), (t0 + 1.2, 88), (td - .2, 70), (td + .3, 100), (t1, 92))
    s.chord("st", t0, td - t0 + .1, "A2 E3 A3 C4", 50)
    s.pedal(t0, td)
    s.chord("pf", t0 + .04, td - t0, "A1 A2 E3", 50)
    for i, (p, q) in enumerate((("E4", .30), ("A4", .66), ("B4", 1.02), ("C5", 1.38))):
        s.note("pf", t0 + q, 1.6, p, 56 + 3 * i)
    s.note("pf", t0 + 2.30, .8, "B4", 48)
    s.note("pf", t0 + 2.72, .8, "A4", 46)
    m = (td + t1) / 2
    s.pedal(td, m)
    s.pedal(m, t1)
    s.chord("pf", td, m - td, "F2 C3 F3 A3", 50)
    s.chord("pf", m, t1 - m, "E2 C3 G3 C4", 50)
    s.line("pf", td + .02, (m - td) / 2, "A4:.5 C5:.5 F5:1", 58)
    s.line("pf", m, (t1 - m) / 2, "E5:1 G5:1", 60)
    s.chord("st", td, m - td + .1, "F3 A3 C4 F4", 52)
    s.chord("st", m, t1 - m + .05, "E3 G3 C4 E4", 52)


def twist(s, t0, tk, tp, t1):
    """Cold twist. Harp run up to a bright C major at tk (sudden luck), then it falls into A minor at tp."""
    s.swell("tr", (t0, 50), (tk - .1, 112), (tk, 60))
    s.chord("tr", t0, tk - t0 - .05, "G3 B3 D4 F4", 46)
    s.pedal(t0, tk)
    s.chord("pf", t0, tk - t0, "G2 D3 G3 B3", 46)
    s.line("pf", t0 + .3, .42, "D5:1 F5:1 E5:1 D5:1", 48)
    run = "G4 B4 C5 D5 E5 G5 B5 C6 D6 E6 G6".split()
    for i, p in enumerate(run):
        s.note("hp", tk - .58 + i * .053, .8, p, 48 + 3 * i, .002)
    mid = min(tp - .35, tk + 1.0)
    s.pedal(tk, mid)
    s.chord("pf", tk, mid - tk, "C2 C3 G3 E4 G4 C5", 74)
    s.chord("vs", tk, mid - tk, "E4 G4 C5 E5", 66)
    s.swell("vs", (tk, 110), (mid, 70))
    s.chord("gl", tk, 1.0, "C6 G6", 62)
    s.chord("hn", tk, mid - tk, "C3 G3 E4", 58)
    s.pedal(mid, tp)
    s.chord("pf", mid, tp - mid, "G#2 E3 B3 D4", 52)
    s.chord("st", mid, tp - mid + .05, "G#2 E3 B3 D4", 52)
    s.swell("st", (mid, 90), (tp, 100), (tp + 1.2, 120), (t1 - .1, 84), (t1, 0))
    s.pedal(tp, t1)
    s.chord("pf", tp, t1 - tp, "A1 A2 E3", 66)
    s.chord("st", tp, t1 - tp, "A2 E3 A3 C4 E4", 62)
    s.line("pf", tp + .10, (t1 - tp) / 7, "C5:1.5 B4:.5 A4:1 E5:4", 60)


def motif(s, t0, t1):
    """Title card. Music box and piano play the four-note motif G C D E, strings bloom under it. 2.5-3 s."""
    s.pedal(t0, t1)
    for i, p in enumerate("G C D E".split()):
        q = t0 + .46 + i * .19
        s.note("mb", q, 1.6, p + ("5" if p == "G" else "6"), 74 + 4 * i, .001)
        s.note("pf", q, 1.8, p + ("4" if p == "G" else "5"), 62 + 5 * i, .001)
    q = t0 + .46 + .57
    s.chord("pf", q, t1 - q, "C2 G2 C3 G3", 58)
    s.chord("st", q - .3, t1 - q + .5, "C3 G3 C4 E4 G4", 56)
    s.swell("st", (q - .3, 20), (q + .5, 100), (t1 + .2, 70))
    for i, p in enumerate("C4 E4 G4 C5 E5 G5 C6".split()):
        s.note("hp", q + .62 + i * .075, 1.2, p, 44 + i)


def home(s, t0, t1):
    """Poor but together: guitar, piano and strings in C major, the main theme. 8 bars stretched over the time given; 15-30 s fits best."""
    bar = (t1 - t0) / 8
    bt = bar / 4
    gt = ["C3 G3 C4 E4 G4 E4 C4 G3", "B2 G3 B3 D4 G4 D4 B3 G3", "A2 E3 G3 C4 E4 C4 G3 E3", "F2 C3 F3 A3 C4 A3 F3 C3",
          "E2 C3 G3 C4 E4 C4 G3 C3", "F2 C3 F3 A3 G2 D3 G3 B3", "A2 E3 A3 C4 G2 E3 G3 B3", "F2 C3 F3 A3 G2 D3 C4 B3"]
    dyn = [44, 48, 50, 50, 54, 56, 46, 42]
    for i, g in enumerate(gt):
        s.arp("gt", t0 + i * bar, bar, g, dyn[i] + 4, 8, 1.9)
        b = g.split()[0]
        s.note("pf", t0 + i * bar, bar * .95, b, dyn[i] - 4)
        if i >= 5:
            s.note("pf", t0 + i * bar + 2 * bt, bar * .48, g.split()[4], dyn[i] - 6)
    mel = ["r:.5 G4:.5 C5:.5 D5:.5 E5:2", "r:.5 E5:.5 D5:.5 C5:.5 D5:2", "r:.5 C5:.5 B4:.5 C5:.5 E5:1 A4:1", "A4:1.5 G4:.5 A4:1 C5:1",
           "r:.5 G4:.5 C5:.5 D5:.5 E5:1 G5:1", "F5:1 E5:.5 D5:.5 D5:1.5 B4:.5", "C5:1.5 D5:.5 E5:1 B4:1", "A4:1 C5:1 C5:1 B4:1"]
    for i, g in enumerate(mel):
        s.line("pf", t0 + i * bar, bt, g, dyn[i] + 14, 1.15, 5)
        if 4 <= i <= 5:                      # housework: the flute hums along
            up = " ".join(x.replace("4:", "5:") if "4:" in x else x.replace("5:", "6:") if "5:" in x else x for x in g.split())
            s.line("fl", t0 + i * bar, bt, up, 46, .92, 6)
    pad = ["C4 E4 G4", "B3 D4 G4", "C4 E4 G4", "C4 F4 A4", "C4 E4 G4", ("C4 F4 A4", "B3 D4 G4"), ("C4 E4 A4", "B3 E4 G4"), ("A3 C4 F4", "C4 D4 G4", "B3 D4 G4")]
    s.swell("st", (t0, 20), (t0 + bar, 56), (t0 + 4 * bar, 80), (t0 + 6 * bar, 92), (t0 + 7 * bar, 66), (t1, 40))
    for i, g in enumerate(pad):
        g = (g,) if isinstance(g, str) else g
        ln = {1: (4,), 2: (2, 2), 3: (2, 1, 1)}[len(g)]
        k = 0
        for h, n in zip(g, ln):
            s.chord("st", t0 + i * bar + k * bt, n * bt * 1.03, h, 48)
            k += n
    for i in range(4, 6):                    # light plucked bounce for the housework
        for k in range(8):
            if k % 4:
                s.note("pz", t0 + i * bar + k * bt / 2, .2, ("E4 G4 C5" if i == 4 else "F4 A4 C5" if k < 4 else "G4 B4 D5").split()[k % 3], 40)


def threat(s, t0, t1):
    """Temptation or danger arrives: plucked bass sliding down step by step under a celesta figure, A minor. 5 bars; 10-20 s."""
    bar = (t1 - t0) / 5
    bt = bar / 4
    bass = [("A2", "E3"), ("G#2", "E3"), ("G2", "E3"), ("F#2", "D3"), ("F2", "E2")]
    fig = ["A4 C5 E5 C5", "G#4 C5 E5 C5", "G4 C5 E5 C5", "F#4 A4 D5 A4", None]
    pad = ["A3 C4 E4", "G#3 C4 E4", "G3 C4 E4", "F#3 A3 D4", None]
    s.swell("tr", (t0, 20), (t0 + bar, 66), (t0 + 3 * bar, 84), (t0 + 4.5 * bar, 104), (t1, 60))
    for i in range(5):
        a = t0 + i * bar
        if i < 4:
            for k, d_, p in ((0, 1.4, 0), (1.5, .9, 0), (2.5, .45, 1), (3, .9, 0)):
                s.note("pz", a + k * bt, .5, bass[i][p], 72)
                s.note("cb", a + k * bt, d_ * bt * .8, P(bass[i][p]) - 12 if P(bass[i][p]) > 42 else bass[i][p], 46)
            s.arp("ce", a, bar, fig[i], 44, 8, 1.5, 6)
            s.chord("tr", a, bar * 1.02, pad[i], 44)
        else:
            for k, p, f_, h in ((0, "F2", "F4 A4 C5 A4", "F3 A3 C4 E4"), (2, "E2", "E4 G#4 B4 D5", "E3 G#3 B3 D4")):
                s.note("pz", a + k * bt, .6, p, 74)
                s.note("pz", a + (k + 1.5) * bt, .4, p, 62)
                s.note("cb", a + k * bt, bt * 1.9, p, 50)
                s.arp("ce", a + k * bt, bar / 2, f_, 44, 4, 1.5, 6)
                s.chord("tr", a + k * bt, bar / 2 * 1.02, h, 46)
    s.line("vc", t0, bt, "r:2 E3:1.5 F3:.5 | E3:3 D#3:.5 E3:.5 | r:1 A3:1 G3:1 E3:1 | F#3:3 r:1 | A3:2 G#3:2", 52, 1.0, 6)


def devotion(s, t0, tm, t2, ta, t1):
    """Standing firm: quiet A minor until tm, warm F / C from tm, waiting from t2, and the motif bursts out in strings at ta (the brave act)."""
    s.pedal(t0, tm)
    s.chord("pf", t0, tm - t0, "A2 E3 A3", 44)
    s.line("pf", t0 + .1, (tm - t0) / 6, "r:1 C5:1 B4:1 E4:3", 46)
    s.swell("st", (t0, 40), (tm - .3, 60), (tm + .4, 96), (t2, 80), (ta - .2, 96), (ta + .5, 122), (t1 - .5, 96), (t1, 50))
    s.chord("st", t0, tm - t0 + .05, "A3 C4 E4", 46)
    for i, p in enumerate("C4 F4 G4 A4 C5 D5 F5 G5 A5 C6 F6".split()):
        s.note("hp", tm - .30 + i * .055, 1.0, p, 42 + 2 * i, .002)
    m = (tm + t2) / 2
    for a, b, l, h, ml in ((tm, m, "F2 C3 F3 A3 C4 A3", "F3 A3 C4 F4", "C5:.5 D5:.5 F5:1"), (m, t2, "E2 C3 G3 C4 E4 C4", "E3 G3 C4 E4", "E5:.5 D5:.5 C5:1")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 48, 6)
        s.chord("st", a, b - a + .05, h, 52)
        s.line("pf", a + .02, (b - a) / 2, ml, 62, 1.2)
        s.line("fl", a + .02, (b - a) / 2, ml.replace("5:", "6:"), 44, .95)
    m = (t2 + ta) / 2
    s.pedal(t2, m)
    s.pedal(m, ta - .1)
    s.arp("pf", t2, m - t2, "D2 A2 D3 F3", 48, 4)
    s.arp("pf", m, ta - m, "G2 D3 G3 B3", 50, 4)
    s.chord("st", t2, m - t2 + .05, "D3 A3 C4 F4", 52)
    s.chord("st", m, ta - m + .1, "G3 B3 D4 F4", 54)
    s.line("pf", t2 + .02, (m - t2) / 2, "A4:1 D5:1", 58)
    s.line("pf", m, (ta - m) / 2, "D5:1 C5:.4 B4:.4", 58)
    m = ta + (t1 - ta) * .54
    s.pedal(ta, m)
    s.pedal(m, t1)
    for i, p in enumerate(("G4", "C5", "D5", "E5")):   # umbrella opens on the motif
        q = ta - .12 + i * .19
        d_ = 1.3 if i == 3 else .3
        s.note("vs", q, d_, p, 74 + 4 * i, .002)
        s.note("vn", q, d_, P(p) + 12, 56 + 4 * i, .002)
        s.note("pf", q, 1.0, p, 66 + 4 * i, .002)
        s.note("mb", q, 1.0, P(p) + 12, 56 + 4 * i, .002)
    s.swell("vs", (ta - .2, 90), (ta + .6, 120), (t1 - .4, 100), (t1, 70))
    s.chord("pf", ta, m - ta, "C2 C3 G3 C4", 60)
    s.arp("pf", ta + .1, m - ta - .1, "E4 G4 E4 C4 E4 G4", 44, 6)
    s.chord("st", ta, m - ta + .05, "C3 G3 C4 E4", 62)
    s.chord("pf", m, t1 - m, "F2 C3 A3", 50)
    s.arp("pf", m, t1 - m, "F3 A3 C4 G3 B3 D4", 44, 6)
    s.chord("st", m, (t1 - m) / 2, "F3 A3 C4 F4", 56)
    s.chord("st", (m + t1) / 2, (t1 - m) / 2, "G3 B3 D4 G4", 54)
    s.line("vs", m, (t1 - m) / 4, "F5:1 A5:1 G5:1 D5:1", 62)


def care(s, c0, c1, c2, te, c3):
    """Always there: cello and piano, six slow bars with borders at c0, c1, c2 and te; from te (the embrace) full C major until c3."""
    segs = [(c0, (c0 + c1) / 2, "A2 E3 A3 C4 E4 C4 A3 E3", "A3 C4 E4", "r:.5 E3:.5 A3:.5 B3:.5 C4:2"),
            ((c0 + c1) / 2, c1, "F2 C3 F3 A3 C4 A3 F3 C3", "A3 C4 F4", "r:.5 C4:.5 B3:.5 A3:.5 A3:1 C4:1"),
            (c1, (c1 + c2) / 2, "C3 G3 C4 E4 G4 E4 C4 G3", "G3 C4 E4", "r:.5 G3:.5 C4:.5 D4:.5 E4:1.5 D4:.5"),
            ((c1 + c2) / 2, c2, "G#2 E3 G#3 B3 D4 B3 G#3 E3", "G#3 B3 E4", "D4:1 C4:1 B3:2"),
            (c2, (c2 + te) / 2, "F2 C3 F3 A3 C4 A3", "A3 C4 F4", "A3:2 C4:2"),
            ((c2 + te) / 2, te, "G2 D3 G3 B3 D4 B3", "B3 D4 G4", "D4:2 B3:2")]
    s.swell("vc", (c0, 70), (c0 + 1.5, 104), (c1, 92), (c1 + 2, 110), (c2, 90), (te, 104), (c3, 80))
    s.swell("st", (c0, 40), (c1, 66), (c2, 78), (te - .2, 80), (te + .4, 112), (c3, 80))
    for i, (a, b, l, h, ml) in enumerate(segs):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 46, len(l.split()))
        s.chord("st", a, b - a + .05, h, 46)
        s.line("vc", a, (b - a) / 4, ml, 62, 1.03, 8)
    s.note("pf", c1 + .5 * (c2 - c1) * .02, .9, "E5", 44)
    s.pedal(te, c3)                          # the embrace
    s.chord("pf", te, c3 - te, "C2 C3 G3", 56)
    s.arp("pf", te + .08, c3 - te - .1, "E4 G4 C5 E5 G5 E5", 50, 6)
    s.chord("st", te, c3 - te, "C3 G3 C4 E4 G4", 60)
    s.line("vs", te, (c3 - te) / 4, "G4:1 C5:1 E5:2", 64)
    s.line("vc", te, (c3 - te) / 4, "C4:4", 62)


def fortune(s, t0, t2, t3, t1):
    """Luck climbs: bouncing piano, pizzicato and flute, a whole tone higher at t2, arriving in a broad E major with timpani at t3."""
    for a, b, ch, low, ml in ((t0, t2, "C4 G4 E4 G4", ("C3", "G2"), "G4 C5 D5 E5 G5 E5 D5 C5"), (t2, t3, "D4 A4 F#4 A4", ("D3", "A2"), "A4 D5 E5 F#5 A5 F#5 E5 D5")):
        n = max(2, round((b - a) / .46))
        bt = (b - a) / n
        ps, mm = ch.split(), ml.split()
        hot = 6 if a == t2 else 0
        for i in range(2 * n):
            s.note("pf", a + i * bt / 2, bt * .5, ps[i % 4], 52 + hot + (6 if i % 4 == 0 else 0))
            s.note("pz", a + i * bt / 2, .2, P(ps[i % 4]) + 12, 50 + hot)
        for i in range(n):
            s.note("pf", a + i * bt, bt * .9, P(low[i % 2]) - 12, 58 + hot)
            s.note("pz", a + i * bt, .4, low[i % 2], 74 + hot)
            s.note("cb", a + i * bt, bt * .6, low[i % 2], 60)
            s.note("fl", a + i * bt, bt * .95, P(mm[i % 8]) + 12, 60 + hot)
            s.note("gl", a + i * bt, bt, P(mm[i % 8]) + 12, 50 + hot)
            s.note("vs", a + i * bt, bt * .98, mm[i % 8], 62 + hot)
        s.chord("st", a, b - a, " ".join(ps[0:1] + ps[2:3] + ps[1:2]), 50 + hot)
    s.swell("vs", (t0, 90), (t3, 112), (t3 + .8, 124), (t1 - .2, 80), (t1 + .1, 0))
    s.swell("st", (t0, 70), (t3, 100), (t3 + .8, 120), (t1 - .2, 70), (t1 + .1, 0))
    s.pedal(t3, t1)
    s.chord("pf", t3, t1 - t3, "E1 E2 B2 G#3 B3 E4", 78)
    s.chord("st", t3, t1 - t3, "E3 B3 E4 G#4 B4", 72)
    s.chord("hn", t3, t1 - t3, "E3 B3 G#4", 66)
    for i, p in enumerate(("B4", "E5", "F#5", "G#5")):
        s.note("vs", t3 + i * .15, .16 if i < 3 else t1 - t3 - .45, p, 78)
        s.note("gl", t3 + i * .15, .8, P(p) + 12, 66)
    for i in range(12):
        s.note("ti", t3 + i * .07, .12, "E2", 44 + 3 * i)
    s.note("ti", t3 + .86, 1.2, "E2", 86)


def empty(s, t0, m, t1):
    """The big cold house: high thin violin, the motif never reaches its last note. The harmony changes at m."""
    s.swell("vn", (t0, 10), (t0 + 1.6, 62), (t1, 44))
    s.note("vn", t0 + .2, m - t0, "E6", 34)
    s.note("vn", m + .1, t1 - m, "B5", 34)
    s.pedal(t0, m)
    s.chord("pf", t0 + .25, m - t0, "A1 E2", 44)
    s.line("pf", t0 + .9, .62, "E4:1 A4:1 B4:2.4", 48, 1.6)
    s.pedal(m, t1)
    s.chord("pf", m, t1 - m, "F1 C2 A2", 42)
    s.line("pf", m + .45, .62, "E5:1.4 C5:1 A4:2.6", 44, 1.6)


def distance(s, t0, ts, te, t1):
    """Two people who no longer talk: single piano notes around one short line spoken from ts to te."""
    s.swell("vn", (t0 + .01, 44), (ts, 30), (te + .6, 58), (t1, 30))
    s.note("vn", t0 + .1, te - t0, "A5", 32)
    s.note("vn", te + .1, t1 - te, "E5", 34)
    s.pedal(t0, te)
    s.chord("pf", t0 + .1, te - t0, "D2 A2 F3", 42)
    s.line("pf", t0 + .5, .5, "E4:1 A4:1", 44, 2.0)
    s.pedal(te, t1)
    s.chord("pf", te + .35, t1 - te, "A1 E2 C3", 42)
    s.line("pf", te + .75, .5, "C5:1 B4:3", 42, 1.3)


def suspicion(s, t0, tk, tg, tb, t1):
    """Finding out: ticking pizzicato, tremolo rising from tk, a low blow at tg (the thing is seen), lonely violin from tb."""
    s.swell("vc", (t0, 20), (t0 + 1.5, 74), (tk, 82), (tb, 96), (t1, 30))
    s.note("vc", t0, tk - t0 + .1, "A2", 46)
    s.note("vc", t0, tk - t0 + .1, "E3", 40)
    for i in range(int((tk - t0) / .84)):
        s.note("pz", t0 + .3 + i * .84, .3, "A2" if i % 2 == 0 else "E2", 50 + 2 * i)
    s.line("pf", t0 + .7, .84, "E5:1 r:1 D5:1 C5:1", 38, 1.5)
    s.swell("tr", (tk - .1, 10), (tb - .3, 112), (tb + .2, 70), (t1 - .2, 10))
    s.chord("tr", tk, tb - tk, "B3 C4 E4 A4", 52)
    s.chord("pf", tg - .02, 2.4, "A0 A1", 78)
    s.note("vc", tk, tb - tk, "A2", 56)
    s.note("vc", tb, t1 - tb, "E2", 50)
    s.chord("tr", tb, t1 - tb, "G#3 B3 E4", 40)
    s.line("vn", tb + .1, (t1 - tb) / 5, "E5:1.5 D5:.5 C5:1 B4:2", 58)
    s.swell("vn", (t1 - 2.4, 60), (tb + .4, 96), (t1 - .2, 60), (t1, 10))


def hope(s, t0, tc, t1):
    """One more hope: theme on piano and music box in C / F, more restless from tc."""
    m = (t0 + tc) / 2
    s.swell("st", (t0, 30), (tc, 78), (t1 - .5, 96), (t1, 60))
    for a, b, l, h, ml in ((t0, m, "C3 G3 C4 E4 G4 E4", "C4 E4 G4", "r:.4 G4:.4 C5:.4 D5:.4 E5:2.4"), (m, tc, "F2 C3 F3 A3 C4 A3", "C4 F4 A4", "F5:1 E5:.5 D5:.5 C5:2")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 44, 6)
        s.chord("st", a, b - a + .05, h, 46)
        s.line("pf", a, (b - a) / 4, ml, 58, 1.15)
        s.line("mb", a, (b - a) / 4, ml.replace("5:", "6:").replace("4:", "5:"), 54, 1.4)
    m = (tc + t1) / 2
    for a, b, l, h, ml in ((tc, m, "D2 A2 D3 F3 A3 F3", "C4 F4 A4", "r:.4 A4:.4 D5:.4 E5:.4 F5:2.4"), (m, t1, "G2 D3 G3 C4 D4 C4", "C4 F4 G4", "G5:2 F5:1 D5:1")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 46, 6)
        s.chord("st", a, b - a + .05, h, 48)
        s.line("pf", a, (b - a) / 4, ml, 60, 1.15)


def discovery(s, t0, tn, tm, t1):
    """Seeing it with their own eyes: a pulse that hurries, a blow at tn, then from tm their motif played for somebody else, growing to a cut at t1."""
    s.swell("tr", (t0, 24), (tn, 92), (tn + .3, 60), (tm, 88), (t1 - .05, 127))
    s.chord("tr", t0, tn - t0, "G3 B3 D4 F4", 48)
    k, q = .92, t0 + .2
    while q < tn - .2:                       # a pulse that hurries
        s.note("pz", q, .3, "G2", 60)
        q += k
        k = max(.42, k * .86)
    s.pedal(tn, tm - .5)
    s.chord("pf", tn, tm - tn, "A1 A2 E3", 66)
    s.chord("tr", tn, tm - .5 - tn, "A3 C4 E4", 50)
    s.note("pf", tn + .55, 1.4, "E5", 50)
    s.note("pf", tn + 1.05, 1.4, "C5", 48)
    a = tm - .5                              # their own motif, now played for somebody else
    m = a + (t1 - a) * .55
    s.pedal(a, m)
    s.pedal(m, t1)
    s.swell("vn", (a - .1, 70), (a + 1.2, 104), (t1 - .05, 124))
    for i, p in enumerate(("E5", "A5", "B5", "C6")):
        s.note("vn", a + i * .30, .32 if i < 3 else m - a - .9, p, 64 + 4 * i, .003)
    s.chord("pf", a, m - a, "F1 F2 C3 A3", 58)
    s.chord("tr", a, m - a, "F3 A3 C4 E4", 54)
    s.chord("pf", m, t1 - m, "E1 E2 B2 G#3", 66)
    s.chord("tr", m, t1 - m - .02, "E3 G#3 B3 D4 E4", 62)
    s.note("vn", m, t1 - m - .02, "B5", 74)
    s.note("cb", m, t1 - m - .02, "E2", 74)


def shock(s, t0, t1):
    """Right after the fall: near silence, strings creep back in 1.7 s later."""
    s.swell("st", (t0 + 1.7, 10), (t1, 74), (t1 + 1, 88))
    s.chord("st", t0 + 1.82, t1 - t0 - 1.75, "A2 E3 A3", 44)


def confrontation(s, t0, tk, r0, ta, t1):
    """The hard talk: slow broken chords; her question grows from tk, his answer from r0 with a turn at ta."""
    s.swell("st", (t0 + 1.05, 88), (tk, 74), (tk + 2, 102), (r0, 74), (ta, 66), (t1 - 1.4, 96), (t1, 80))
    q = [(t0, tk, "A2 E3 C4 E4", "A1 E2 A2 E3 C4 E3", "r:1 E5:1 D5:1 C5:1"), (tk, r0, "F2 C3 A3 E4", "F1 C2 F2 C3 A3 C3", "r:.5 C5:.5 E5:1 D5:1 C5:1"),
         (r0, ta, "D3 A3 C4 F4", "D2 A2 D3 F3 A3 F3", "A4:1 D5:1 F5:2"), (ta, t1, "E3 A3 B3 D4", "E2 B2 E3 A3 B3 A3", "E5:2 D5:2")]
    for i, (a, b, h, l, ml) in enumerate(q):
        s.pedal(a, b)
        if i < 3:
            s.chord("st", a, b - a + .06, h, 52)
        else:
            m = (a + b) / 2 + .2
            s.chord("st", a, m - a + .02, h, 52)
            s.chord("st", m, b - m + .06, "E3 G#3 B3 D4", 54)
        if i < 3:
            s.arp("pf", a, b - a, l, 40, 6, 1.8)
        else:
            s.arp("pf", a, m - a, l, 40, 3, 1.4)
            s.arp("pf", m, b - m, "E2 B2 E3 G#3 B3 G#3", 40, 4, 1.6)
        s.line("pf", a + .03, (b - a) / 4, ml, 50, 1.2)
    s.swell("vc", (tk, 60), (tk + 1.5, 98), (r0, 60))
    s.line("vc", tk, (r0 - tk) / 4, "A3:1.5 G3:.5 F3:1 E3:1", 54)


def heartbreak(s, t0, to, tb, t1):
    """The biggest moment: full strings and piano, a small warm memory of the motif from to, the break with timpani and choir at tb. 8-14 s."""
    bar = (to - t0) / 2
    bt = bar / 4
    s.swell("st", (t0, 80), (t0 + bar, 100), (to - .1, 112), (to + .2, 70), (tb - .1, 84), (tb + .15, 127), (t1 - .6, 104), (t1, 0))
    s.swell("vs", (t0, 76), (t0 + bar, 104), (to - .1, 116), (to + .2, 72), (tb - .1, 84), (tb + .15, 127), (t1 - .6, 100), (t1, 0))
    s.swell("vc", (t0, 84), (to, 112), (tb, 90), (tb + .2, 124), (t1 - .5, 90), (t1, 0))
    for i, (h, l, ml, cl) in enumerate((("A2 E3 A3 C4 E4", "A1 E2 A2 C3 E3 A3 E3 C3", "r:.5 E4:.5 A4:.5 B4:.5 C5:2", "A2:2 E3:1 A3:1"),
                                       ("F2 C3 A3 C4 F4", "F1 C2 F2 A2 C3 F3 C3 A2", "r:.5 C5:.5 B4:.5 A4:.5 A4:1 C5:1", "F2:2 A3:1 G3:1"))):
        a = t0 + i * bar
        s.pedal(a, a + bar)
        s.chord("st", a, bar * 1.02, h, 60)
        s.arp("pf", a, bar, l, 50, 8, 1.8)
        s.line("vs", a, bt, ml.replace("5:", "6:").replace("4:", "5:") if i else ml.replace("4:", "5:").replace("C5:", "C6:"), 72, 1.03, 8)
        s.line("vs", a, bt, ml, 62, 1.03, 8)
        s.line("vc", a, bt, cl, 60)
    m = (to + tb) / 2                        # what she remembers: C major, small and warm
    s.pedal(to, m)
    s.pedal(m, tb)
    s.arp("pf", to, m - to, "C3 G3 C4 E4", 48, 4)
    s.arp("pf", m, tb - m, "B2 G3 B3 D4", 48, 4)
    s.chord("st", to, m - to + .04, "C3 G3 C4 E4", 54)
    s.chord("st", m, tb - m + .04, "B2 G3 B3 D4", 54)
    for i, p in enumerate(("G5", "C6", "D6", "E6")):
        s.note("mb", to + .05 + i * .27, 1.6, p, 66 + 3 * i)
        s.note("vs", to + .05 + i * .27, .28 if i < 3 else max(.5, tb - to - .95), P(p) - 12, 62 + 3 * i)
    m = tb + (t1 - tb) * .5
    s.pedal(tb, m)
    s.pedal(m, t1)
    s.chord("pf", tb, m - tb, "A0 A1 E2 A2 C3 E3", 82)
    s.chord("pf", m, t1 - m, "E1 E2 B2 E3 G#3", 74)
    s.chord("st", tb, m - tb + .04, "A2 E3 A3 C4 E4", 80)
    s.chord("st", m, t1 - m, "E2 B2 G#3 B3 E4", 76)
    s.chord("hn", tb, m - tb, "A2 E3 C4", 66)
    s.chord("ch", tb, m - tb, "E4 A4", 46)
    s.chord("ch", m, t1 - m, "E4 G#4", 46)
    s.line("vs", tb, (m - tb) / 2, "E6:1 D6:.5 C6:.5", 88)
    s.line("vs", tb, (m - tb) / 2, "E5:1 D5:.5 C5:.5", 80)
    s.line("vs", m, (t1 - m) / 2, "B5:1.2 G#5:.8", 82)
    s.line("vs", m, (t1 - m) / 2, "B4:1.2 G#4:.8", 74)
    s.line("vc", tb, (t1 - tb) / 4, "C4:1 A3:1 B3:2", 78)
    s.note("ti", tb, 1.8, "A2", 88)
    s.note("ti", m, 1.6, "E2", 78)


def comfort(s, t0, ti, te, t1):
    """Somebody small cares: music box motif, strings warm from ti, the embrace at te."""
    s.swell("st", (t0 + .05, 0), (t0 + 1.0, 46), (te - .3, 66), (te + .5, 112), (t1 - .5, 90), (t1, 20))
    s.pedal(t0, ti)
    for i, p in enumerate(("G5", "C6", "D6", "E6")):
        s.note("mb", t0 + .22 + i * .30, 2.0, p, 68 + 2 * i)
    s.chord("st", t0 + .1, ti - t0, "C3 G3 C4 E4", 48)
    s.chord("pf", t0 + 1.12, ti - t0 - 1.1, "C3 G3 E4", 40)
    m = (ti + te) / 2
    s.pedal(ti, m)
    s.pedal(m, te)
    s.arp("pf", ti, m - ti, "F2 C3 F3 A3", 42, 4)
    s.arp("pf", m, te - m, "G2 D3 G3 B3", 44, 4)
    s.chord("st", ti, m - ti + .04, "F3 A3 C4 F4", 50)
    s.chord("st", m, te - m + .04, "G3 B3 D4 G4", 52)
    s.line("mb", ti, (te - ti) / 4, "A5:1 C6:1 B5:1 D6:1", 58, 1.6)
    s.pedal(te, t1)                          # and holds her mother
    s.chord("pf", te, t1 - te, "C2 C3 G3", 56)
    s.arp("pf", te + .1, t1 - te - .3, "E4 G4 C5 E5 D5 C5", 48, 6)
    s.chord("st", te, t1 - te, "C3 G3 C4 E4 G4", 62)
    s.line("vs", te, (t1 - te) / 4, "G4:1 C5:1 E5:2", 66)
    s.swell("vs", (te - .1, 80), (te + .8, 112), (t1 - .4, 90), (t1, 10))


def resolve(s, t0, tc, t1, t2):
    """Ending. Bare and lonely until tc, then the theme opens up in F / C; closing card from t1 with the motif whole again; fades at t2."""
    s.pedal(t0, tc)
    s.chord("pf", t0 + .25, tc - t0, "A1 E2 C3", 44)
    s.line("pf", t0 + .55, .5, "E5:1 B4:2", 40, 1.4)
    s.swell("vn", (t0, 10), (t0 + .8, 50), (tc, 20))
    s.note("vn", t0 + .2, tc - t0 - .2, "E6", 32)
    n4 = (t1 - tc) / 4
    s.swell("st", (tc, 44), (tc + 1, 88), (t1 - .5, 112), (t1 + .8, 120), (t2 - 1.2, 84), (t2, 0))
    s.swell("vs", (tc, 60), (tc + 1.5, 96), (t1 + .8, 118), (t2 - 1.2, 76), (t2, 0))
    s.swell("vc", (tc, 60), (tc + 1.5, 100), (t1, 104), (t2 - 1, 70), (t2, 0))
    for i, (l, h, ml, cl) in enumerate((("F2 C3 F3 A3 C4 A3", "F3 A3 C4 F4", "A4:1 C5:1 F5:2", "F3:2 A3:2"), ("E2 C3 G3 C4 E4 C4", "E3 G3 C4 E4", "E5:1.5 D5:.5 C5:2", "G3:2 C4:2"),
                                       ("D2 A2 D3 F3 C4 A3", "D3 A3 C4 F4", "D5:1 E5:1 F5:2", "A3:2 D4:2"), ("G2 D3 G3 C4 D4 B3", "G3 C4 D4 G4", "E5:1 D5:1 D5:2", "C4:2 B3:2"))):
        a = tc + i * n4
        s.pedal(a, a + n4)
        s.arp("pf", a, n4, l, 50, 6)
        if i < 3:
            s.chord("st", a, n4 + .05, h, 56)
        else:
            s.chord("st", a, n4 / 2, h, 56)
            s.chord("st", a + n4 / 2, n4 / 2 + .05, "G3 B3 D4 G4", 56)
        s.line("pf", a + .02, n4 / 4, ml, 60, 1.15)
        s.line("vs", a + .02, n4 / 4, ml, 54 + 3 * i, 1.03)
        s.line("vc", a, n4 / 4, cl, 58)
        s.arp("gt", a, n4, l, 44, 6)
    s.pedal(t1, t2)
    s.chord("pf", t1, t2 - t1, "C2 G2 C3 G3", 62)
    s.chord("st", t1, t2 - t1, "C3 G3 C4 E4 G4", 66)
    s.note("vc", t1, t2 - t1, "C3", 60)
    s.note("cb", t1, t2 - t1, "C2", 50)
    for i, p in enumerate(("G4", "C5", "D5", "E5")):
        q = t1 + .30 + i * .30
        s.note("pf", q, 2.0, p, 66 + 3 * i, .003)
        s.note("mb", q, 2.4, P(p) + 12, 64 + 3 * i, .003)
        s.note("vs", q, .32 if i < 3 else t2 - q, p, 68 + 3 * i, .003)
    for i, p in enumerate("C4 E4 G4 C5 E5 G5 C6 E6 G6".split()):
        s.note("hp", t1 + 1.75 + i * .095, 2.0, p, 46 + i)
    s.note("mb", t1 + 2.75, 1.4, "E6", 58)
    s.note("mb", t1 + 2.75, 1.4, "C7", 52)
