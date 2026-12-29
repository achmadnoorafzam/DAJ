"""Which mood plays where. Most of it are cues of the engine (audio/cues.py); the ones below belong to this story.

Two ideas hold it together. The family's motif goes up like an umbrella: G C D E. The new man has the same four notes, only falling:
E D C G. It is charming on a music box, grand at the wedding, and when the lock closes it stays behind in the bass.
And whenever somebody is hurt, the music stops: the blow and the question "Kau mahu apa lagi?" stand in silence."""
from cues import *


def bar(s, t, d, low, pad=None, v=44, n=None):
    """One bar: a broken chord on the piano and strings that hold it."""
    s.pedal(t, t + d)
    s.arp("pf", t, d, low, v, n or len(low.split()))
    if pad:
        s.chord("st", t, d + .05, pad, v + 4)


def once(s, t0, tc, tp, t1):
    """The film before this one, remembered: two bars of `home` on a music box, then the other woman and the chord goes cold."""
    bt = (tc - t0) / 8
    s.swell("st", (t0, 20), (t0 + 1.2, 70), (tc - .1, 64), (tc + .2, 50), (tp, 92), (t1 - .1, 60), (t1, 40))
    for i, (g, h, m) in enumerate((("C3 G3 C4 E4 G4 E4 C4 G3", "C4 E4 G4", "r:.5 G5:.5 C6:.5 D6:.5 E6:2"), ("F2 C3 F3 A3 C4 A3 F3 C3", "C4 F4 A4", "r:.5 E6:.5 D6:.5 C6:.5 C6:2"))):
        a = t0 + 4 * bt * i
        s.arp("gt", a, 4 * bt, g, 48, 8, 1.9)
        s.chord("st", a, 4 * bt + .05, h, 44)
        s.line("mb", a, bt, m, 62, 1.3)
        s.note("pf", a, 4 * bt, g.split()[0], 42)
    m = min(tp, t1 - 1.2)
    s.pedal(tc, m)
    s.chord("pf", tc, m - tc, "A1 E2 C3", 52)
    s.line("pf", tc + .30, .46, "E5:1 C5:1 B4:2", 46, 1.4)
    s.chord("st", tc, m - tc + .05, "A2 E3 A3 C4", 46)
    s.pedal(m, t1)
    s.chord("pf", m, t1 - m, "F1 C2 A2", 56)
    s.chord("st", m, t1 - m + .1, "F2 C3 A3 E4", 52)
    s.note("vn", m + .05, t1 - m, "E5", 48)
    s.swell("vn", (m, 40), (m + .7, 80), (t1, 30))


def why(s, t0, tk, te, t1):
    """The child asks: two chords that lead nowhere, and three notes of the motif backwards after the question mark."""
    s.swell("st", (t0, 40), (t0 + 1, 66), (te, 60), (t1, 50))
    for a, b, l, h in ((t0, tk, "A1 E2 A2", "A3 C4 E4"), (tk, t1, "F1 C2 F2", "F3 A3 C4")):
        s.pedal(a, b)
        s.chord("pf", a + .05, b - a, l, 42)
        s.chord("st", a, b - a + .05, h, 42)
    s.note("mb", t0 + .25, 1.6, "E6", 54)
    s.note("mb", te + .10, 1.4, "E6", 58)
    s.note("mb", te + .42, 1.4, "C6", 54)


def old_house(s, t0, tu, t1):
    """Back in the little house: guitar and piano, and at tu the umbrella is hung up again: the motif, on the music box alone."""
    b = (tu - t0) / 3
    s.swell("st", (t0, 30), (t0 + 1.0, 62), (tu, 84), (tu + .6, 96), (t1, 60))
    rows = (("A2 E3 A3 C4 E4 C4", "A3 C4 E4", "r:.5 E4:.5 A4:.5 B4:.5 C5:2"), ("F2 C3 F3 A3 C4 A3", "A3 C4 F4", "A4:1.5 G4:.5 A4:2"), ("G2 D3 G3 B3 D4 B3", "B3 D4 G4", "r:.5 G4:.5 A4:.5 B4:.5 D5:2"))
    for i, (g, h, m) in enumerate(rows):
        a = t0 + i * b
        s.pedal(a, a + b)
        s.arp("gt", a, b, g, 46, 6, 1.9)
        s.note("pf", a, b * .95, g.split()[0], 42)
        s.chord("st", a, b + .05, h, 44)
        s.line("pf", a, b / 4, m, 56, 1.15, 5)
    s.pedal(tu, t1)
    s.arp("gt", tu, t1 - tu, "C3 G3 C4 E4 G4 E4", 44, 6, 1.9)
    s.chord("pf", tu, t1 - tu, "C2 G2 C3", 48)
    s.chord("st", tu, t1 - tu, "C4 E4 G4", 50)
    for i, p in enumerate(("G5", "C6", "D6", "E6")):
        s.note("mb", tu + .16 + i * .27, 1.8, p, 66 + 3 * i, .003)


def another_man(s, t0, tb, t1):
    """The two notes of danger from the film before ... "bukan yang dulu": and it dissolves into a smile in C major."""
    b = (tb - t0) / 2
    bt = b / 4
    s.swell("tr", (t0, 20), (tb - .5, 78), (tb + .1, 20))
    for i, (p, q, f, h) in enumerate((("A2", "E3", "A4 C5 E5 C5", "A3 C4 E4"), ("G#2", "E3", "G#4 C5 E5 C5", "G#3 C4 E4"))):
        a = t0 + i * b
        for k, x in ((0, p), (1.5, p), (2.5, q), (3, p)):
            s.note("pz", a + k * bt, .4, x, 70)
            s.note("cb", a + k * bt, .5 * bt, P(x) - 12 if P(x) > 42 else x, 44)
        s.arp("ce", a, b, f, 44, 8, 1.4, 6)
        s.chord("tr", a, b, h, 42)
    s.swell("st", (tb - .1, 20), (tb + .5, 84), (t1, 76))
    m = (tb + t1) / 2
    s.pedal(tb, m)
    s.pedal(m, t1)
    s.chord("st", tb, m - tb + .05, "G3 B3 D4 F4", 48)
    s.chord("st", m, t1 - m + .05, "G3 C4 E4", 50)
    s.chord("pf", tb, m - tb, "G2 D3 F3", 48)
    s.chord("pf", m, t1 - m, "C3 G3", 48)
    s.line("pf", tb + .02, (m - tb) / 2, "D5:.5 F5:.5 B4:1", 58, 1.2)
    s.line("mb", m, (t1 - m) / 4, "E6:1 D6:1 C6:2", 62, 1.3)


def his_tune(s, a, d, v=60, inst=("pf", "mb")):
    """E D C G: the motif the wrong way round."""
    for i, p in enumerate(("E5", "D5", "C5", "G4")):
        q = a + d * (0, .22, .44, .66)[i]
        for k in inst:
            s.note(k, q, d * (.24 if i < 3 else .40), P(p) + (12 if k == "mb" else 0), v - 2 * i, .003)


def courting(s, t0, t1, t2, tb, t3):
    """Sweet words (t0), every morning again (t1), the umbrella in the rain (t2), and at tb he holds it over her."""
    s.swell("st", (t0, 60), (t0 + 1, 74), (t1, 78), (t2, 80), (tb, 88), (tb + .8, 118), (t3 - .3, 92), (t3, 70))
    m = (t0 + t1) / 2
    for a, b, l, h in ((t0, m, "C3 G3 C4 E4 G4 E4", "G3 C4 E4"), (m, t1, "F2 C3 F3 A3 C4 A3", "A3 C4 F4")):
        bar(s, a, b - a, l, h, 42)
        for k in range(4):
            s.note("pz", a + (k + .5) * (b - a) / 4, .25, h.split()[k % 3], 46)
    his_tune(s, t0 + .05, m - t0, 60)
    s.line("pf", m, (t1 - m) / 4, "A4:1 C5:1 F5:1 E5:1", 58, 1.15)
    n = 8                                                            # the mornings: light feet
    b = (t1 - t0) * 0 + (t2 - t1) / 4
    for i, (l, h, m_) in enumerate((("C3", "E4 G4 C5", "E5:.5 G5:.5 E5:.5 D5:.5"), ("A2", "E4 A4 C5", "C5:.5 E5:.5 C5:.5 B4:.5"), ("D3", "F4 A4 D5", "A4:.5 D5:.5 F5:.5 E5:.5"), ("G2", "F4 G4 B4", "D5:.5 G5:.5 F5:.5 D5:.5"))):
        a = t1 + i * b
        s.pedal(a, a + b)
        s.note("pz", a, .4, l, 74)
        s.note("cb", a, b * .4, l, 52)
        s.note("pz", a + b / 2, .3, P(l) + 7, 62)
        s.note("pf", a, b * .9, P(l) - 12 if P(l) > 45 else l, 48)
        for k in range(n):
            s.note("pf", a + k * b / n, b / n * .8, h.split()[(0, 2, 1, 2)[k % 4]], 46 + (5 if k % 4 == 0 else 0))
        s.chord("st", a, b + .04, h, 42)
        s.line("fl", a, b / 2, m_, 56, .92)
        s.line("gl", a, b / 2, m_.replace("5:", "6:").replace("4:", "5:"), 42, 1.1)
    m = (t2 + tb) / 2                                                # rain, and two people
    bar(s, t2, m - t2, "A2 E3 A3 C4 E4 C4", "A3 C4 E4", 42)
    bar(s, m, tb - m, "D2 A2 D3 F3 A3 F3", "A3 D4 F4", 43)
    s.line("vc", t2, (m - t2) / 4, "r:1 A3:1 B3:1 C4:1", 54, 1.03, 6)
    s.line("vc", m, (tb - m) / 4, "D4:2 F4:1 E4:1", 56, 1.03, 6)
    s.swell("vc", (t2, 60), (tb, 100), (t3, 60))
    m = tb + (t3 - tb) * .52
    bar(s, tb, m - tb, "C3 G3 C4 E4 G4 E4", "C4 E4 G4", 48)
    bar(s, m, t3 - m, "F2 C3 F3 G#3 C4 G#3", "G#3 C4 F4", 45)       # one minor chord too many: something is not right
    his_tune(s, tb + .05, m - tb, 66, ("vs", "pf"))
    s.swell("vs", (tb - .1, 60), (tb + .6, 104), (t3, 40))
    s.line("mb", m, (t3 - m) / 4, "C6:1 G#5:3", 56, 1.4)
    for i, p in enumerate("C4 E4 G4 C5 E5 G5 C6".split()):
        s.note("hp", tb - .35 + i * .06, 1.2, p, 44 + 2 * i, .002)


def proposal(s, t0, ta, te, tp, ty, t1):
    """He kneels; at ta the child asks for a father, at te his smile goes out for a moment, from tp he strokes her hair; at ty she says yes."""
    b = (ta - t0) / 4
    s.swell("st", (t0, 60), (t0 + 2, 90), (ta, 78), (te, 84), (te + .2, 60), (tp + .5, 88), (ty, 92), (t1 - .1, 120), (t1 + .1, 90))
    s.swell("vs", (t0, 50), (t0 + 2, 96), (ta, 60), (ty, 70), (t1, 116))
    for i, (l, h) in enumerate((("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("B2 G3 B3 D4 G4 D4", "B3 D4 G4"), ("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("G2 D3 F3 B3 D4 B3", "B3 D4 F4"))):
        bar(s, t0 + i * b, b, l, h, 46)
        s.arp("hp", t0 + i * b, b, l, 36, 6, 1.6)
    his_tune(s, t0 + .05, 2 * b, 62, ("vs", "pf"))
    s.line("pf", t0 + 2 * b, b / 4, "r:1 C5:1 E5:1 A5:1 | G5:1.5 F5:.5 D5:2", 58, 1.15)
    bar(s, ta, te - ta, "F2 C3 F3 A3 C4 A3", "A3 C4 F4", 40)         # the child
    s.line("mb", ta + .1, (te - ta) / 5, "r:.5 A5:1 C6:1 F6:1.5 E6:1", 62, 1.4)
    s.pedal(te, tp)                                                  # the smile goes out
    s.chord("tr", te, tp - te + .05, "G#3 B3 E4 F4", 40)
    s.swell("tr", (te - .05, 40), (te + .2, 92), (tp, 20))
    s.note("cb", te, tp - te, "E2", 46)
    bar(s, tp, ty - tp, "A2 E3 A3 C4 E4 A4", "A3 C4 E4", 42)
    s.line("mb", tp + .05, (ty - tp) / 4, "C6:1 E6:3", 56, 1.4)
    m = ty + (t1 - ty) * .46
    bar(s, ty, m - ty, "F2 C3 F3 A3 C4 F4", "A3 C4 F4", 48)
    bar(s, m, t1 - m, "G2 D3 G3 B3 D4 G4", "B3 D4 G4", 52)
    s.line("vs", ty, (m - ty) / 4, "C5:2 F5:2", 62, 1.03)
    s.line("vs", m, (t1 - m) / 4, "E5:1 D5:1 D5:2", 68, 1.03)
    for i, p in enumerate("G4 B4 D5 G5 B5 D6 G6".split()):
        s.note("hp", t1 - .50 + i * .066, 1.0, p, 46 + 3 * i, .002)


def wedding(s, t0, tr, tl, t1):
    """Grand and bright, his tune in the violins; at tr the ring, the last chord waits for its answer - and at tl a lock snaps instead."""
    m = (t0 + tr) / 2
    s.swell("vs", (t0, 112), (tr, 118), (tl - .1, 122), (tl, 0))
    s.swell("st", (t0, 104), (tr, 112), (tl - .1, 122), (tl, 0), (tl + .3, 0), (tl + 1.0, 70), (t1, 60))
    for a, b, l, h, hn in ((t0, m, "C2 G2 C3 E3 G3 E3", "C4 E4 G4 C5", "C3 G3 E4"), (m, tr, "F2 C3 F3 A3 C4 A3", "C4 F4 A4", "F3 A3 C4")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 60, 6)
        s.chord("st", a, b - a + .04, h, 62)
        s.chord("hn", a, b - a, hn, 56)
        s.note("cb", a, b - a, l.split()[0], 60)
        for k in range(6):
            s.note("pz", a + k * (b - a) / 6, .2, h.split()[k % 3], 58)
    his_tune(s, t0, m - t0, 80, ("vs", "gl"))
    s.line("vs", m, (tr - m) / 4, "F5:1 A5:1 G5:1 F5:1", 78, 1.02)
    s.note("ti", t0, 1.2, "C3", 78)
    s.note("ti", m, 1.0, "F2", 72)
    s.pedal(tr, tl)
    s.chord("pf", tr, tl - tr, "G1 G2 D3 F3 B3", 66)
    s.chord("st", tr, tl - tr, "G3 B3 D4 F4", 64)
    s.chord("hn", tr, tl - tr, "G3 B3 F4", 56)
    s.line("vs", tr, (tl - tr) / 4, "G5:1 A5:1 B5:2", 82, 1.0)
    for i in range(int((tl - tr) / .07)):
        s.note("ti", tr + i * .07, .1, "G2", 34 + 2 * i)
    s.chord("pf", tl + .02, 1.8, "A0 A1", 84)                        # the lock
    s.chord("st", tl + .4, t1 - tl - .35, "A2 E3 A3 C4", 46)
    s.note("cb", tl, t1 - tl, "A1", 62)
    s.line("pf", tl + .55, (t1 - tl - .5) / 3, "E4:1 D4:1 C4:1", 46, 1.4)


def rage(s, t0, tb, tf, t1, tc, t2, tg, td, t3):
    """The car (t0), the door (tb), his face (tf), at the table (t1, crash tc), with the child's drawing (t2, torn away tg); at td the
    paper ball falls and what is left is a motif that does not get to its last note."""
    s.swell("tr", (t0, 10), (tb - .1, 96), (tb + .1, 60), (tf, 90), (tc, 118), (t2, 70), (tg, 104), (td, 60), (td + .4, 0))
    s.chord("tr", t0, tb - t0, "A2 E3 A3", 50)
    s.chord("tr", tb, tf - tb + .02, "A2 E3 A3 C4", 54)
    s.note("cb", t0, tb - t0, "A1", 48)
    q, k = t0 + .1, .62
    while q < tb - .2:
        s.note("pz", q, .3, "A2", 58)
        s.note("pz", q + .16, .2, "A2", 46)
        q += k
        k = max(.40, k * .9)
    s.chord("pf", tb, 1.6, "A0 A1 E2", 84)
    s.note("ti", tb, 1.0, "A2", 84)
    step, i = .46, 0
    s.swell("st", (tf - .1, 96), (tc - .1, 116), (tc + .1, 100), (t2, 80), (tg, 112), (td, 70), (td + .2, 0), (td + .5, 0), (t3, 0))
    while tf + i * step < t2 - .1:
        a = tf + i * step
        lo, h = (("A1", "A2 C3 E3 A3"), ("A#1", "A#2 D3 F3 A#3"), ("A1", "A2 C3 E3 C4"), ("G#1", "G#2 B2 E3 B3"))[i % 4]
        s.chord("st", a, .20, h, 78)
        s.chord("st", a + .23, .13, h, 60)
        s.note("cb", a, .22, P(lo) + 12, 80)
        s.note("ti", a, .4, "A2", 66 if i % 2 == 0 else 54)
        s.note("pf", a, .3, lo, 70)
        i += 1
    s.chord("pf", tc, 1.4, "A0 A#0 A1", 88)
    s.note("ti", tc, 1.2, "A2", 90)
    s.chord("tr", tf, t2 - tf + .02, "A3 C4 E4", 48)
    s.chord("tr", t2, tg - t2 + .02, "G#3 B3 E4", 46)                 # the shadow over her paper
    s.note("cb", t2, tg - t2, "E2", 54)
    s.chord("pf", tg, 1.5, "F1 F2 C3", 80)
    s.chord("st", tg, td - tg, "F2 C3 F3 A3", 62)
    s.chord("tr", tg, td - tg, "A3 C4 F4", 56)
    s.note("ti", tg, 1.0, "F2", 76)
    s.note("vn", td - .05, t3 - td, "E6", 34)
    s.swell("vn", (td - .1, 10), (td + .8, 58), (t3 - .2, 40), (t3, 10))
    for i, p in enumerate(("G5", "C6", "D6")):                        # and no E
        s.note("mb", td + .42 + i * .40, 1.6, p, 58 - 4 * i, .003)


def glass_of_water(s, t0, t1):
    """A child who still means well: the music box alone, over two soft chords."""
    m = (t0 + t1) / 2
    s.swell("st", (t0, 10), (t0 + .8, 54), (t1 - .1, 60))
    s.chord("st", t0, m - t0 + .05, "F3 A3 C4 F4", 42)
    s.chord("st", m, t1 - m, "E3 G3 C4 E4", 42)
    s.pedal(t0, m)
    s.pedal(m, t1)
    s.chord("pf", t0, m - t0, "F2 C3 A3", 36)
    s.chord("pf", m, t1 - m, "E2 C3 G3", 36)
    s.line("mb", t0 + .1, (m - t0) / 4, "A5:1 C6:1 F6:2", 60, .98)
    s.line("mb", m, (t1 - m) / 4, "E6:1 D6:1 C6:2", 58, 1.4)


def not_your_father(s, t0, tu, t1):
    """He stands up; at tu the word lands in her face and only one high note stays."""
    s.chord("pf", t0, 2.2, "A0 A1 E2", 80)
    s.note("ti", t0, 1.0, "A2", 78)
    s.swell("tr", (t0, 70), (tu - .1, 108), (tu + .2, 40), (t1, 70))
    s.chord("tr", t0, tu - t0, "A2 E3 G#3 C4", 56)
    s.note("cb", t0, tu - t0, "A1", 62)
    s.swell("vn", (tu - .05, 20), (tu + .5, 78), (t1, 60))
    s.note("vn", tu, t1 - tu, "E6", 42)
    s.chord("tr", tu, t1 - tu, "G#3 B3 E4", 40)
    s.line("pf", tu + .55, .55, "B4:1 G#4:2", 40, 1.6)


def between(s, t0, t1):
    """She steps between them: strings that climb by half steps and break off at the blow."""
    rows = ("A2 E3 A3 C4", "A#2 F3 A#3 D4", "B2 F3 G#3 D4", "C3 F#3 A3 D#4", "E3 G#3 B3 F4")
    b = (t1 - t0) / len(rows)
    s.swell("tr", (t0, 70), (t1 - .02, 127), (t1, 0))
    s.swell("st", (t0, 50), (t1 - .02, 127), (t1, 0))
    for i, h in enumerate(rows):
        s.chord("tr", t0 + i * b, b * 1.01 if i < 4 else b - .02, h, 58 + 5 * i)
        s.chord("st", t0 + i * b, b * 1.01 if i < 4 else b - .02, h, 48 + 6 * i)
        s.note("cb", t0 + i * b, b - .02, P(h.split()[0]) - (12 if P(h.split()[0]) > 42 else 0), 62 + 4 * i)
    n = int((t1 - t0) / .085)
    for i in range(n):
        s.note("ti", t0 + i * (t1 - t0) / n, .1, "E2", 30 + 60 * i / n)


def the_bill(s, t0, hits, tq):
    """He counts what he has given: one low blow for every "bagi", each a little higher; at tq (his question) everything stops."""
    s.swell("cb", (t0, 60), (tq - .1, 112), (tq, 0))
    s.swell("tr", (t0, 20), (hits[0], 50), (tq - .1, 122), (tq, 0))
    s.swell("vc", (t0, 40), (tq - .1, 110), (tq, 0))
    s.note("cb", t0, hits[0] - t0, "A1", 56)
    s.line("pf", t0 + .25, .52, "E3:1 D3:1 C3:1 G2:3", 50, 1.4)       # his tune, down in the bass
    rows = (("A1", "A2 E3 C4"), ("A1", "A2 F3 C4"), ("A#1", "A#2 F3 D4"), ("B1", "B2 F3 G#3 D4"))
    for i, h in enumerate(hits):
        end = hits[i + 1] if i + 1 < len(hits) else tq
        lo, ch = rows[min(i, 3)]
        s.chord("pf", h, min(1.6, end - h), "%s %s" % (lo, lo[:-1] + "2"), 64 + 5 * i)
        s.note("ti", h, .8, "A2" if i < 2 else "E2", 58 + 7 * i)
        s.note("cb", h, end - h - .01, lo, 58 + 4 * i)
        s.chord("tr", h, end - h, ch, 48 + 4 * i)
        s.note("vc", h, end - h, ch.split()[0], 52 + 4 * i)


def what_i_want(s, t0, tm, t1):
    """Her answer, when nobody hears it any more: cello and a few piano notes; from tm what she wants is so small."""
    m = (t0 + tm) / 2
    s.swell("vc", (t0, 50), (t0 + 1.2, 96), (tm, 90), (t1 - 1, 100), (t1, 40))
    s.swell("st", (t0, 0), (t0 + 1.0, 40), (tm, 58), (tm + 1, 84), (t1, 50))
    n = (tm + t1) / 2
    for a, b, l, h, ml in ((t0, m, "A2 E3 A3 C4", "A3 C4 E4", "r:1 E3:1 A3:1 B3:1"), (m, tm, "F2 C3 F3 A3", "A3 C4 F4", "C4:2 A3:2"),
                           (tm, n, "C3 G3 C4 E4 G4 E4", "G3 C4 E4", "G3:1 C4:1 D4:1 E4:1"), (n, t1, "E2 B2 E3 G#3 B3 G#3", "G#3 B3 E4", "D4:1 C4:1 B3:2")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 38, len(l.split()))
        s.chord("st", a, b - a + .05, h, 42)
        s.line("vc", a, (b - a) / 4, ml, 60, 1.03, 7)


def under_the_old_one(s, t0, topen, t1):
    """A child has an idea. Nearly nothing, then the umbrella opens and the motif is whole."""
    s.swell("st", (t0, 40), (topen - .2, 50), (topen + .9, 116), (t1, 80))
    s.swell("vs", (topen - .2, 60), (topen + .8, 112), (t1, 70))
    m = (t0 + topen) / 2
    for a, b, l, h in ((t0, m, "A2 E3 A3 C4", "A3 C4 E4"), (m, topen, "G2 D3 G3 B3", "G3 B3 D4")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 36, 4)
        s.chord("st", a, b - a + .05, h, 40)
    for i, p in enumerate(("G4", "C5", "D5", "E5")):
        q = topen + i * .20
        s.note("mb", q, 2.0, P(p) + 12, 66 + 3 * i, .002)
        s.note("pf", q, 1.6, p, 58 + 3 * i, .002)
        s.note("vs", q, .22 if i < 3 else t1 - q, p, 60 + 4 * i, .002)
    a = topen + .12
    s.pedal(a, t1)
    s.chord("pf", a, t1 - a, "C2 G2 C3", 50)
    s.chord("st", a, t1 - a, "C3 G3 C4 E4 G4", 54)
    for i, p in enumerate("C4 E4 G4 C5 E5 G5 C6".split()):
        s.note("hp", topen + .85 + i * .08, 1.4, p, 42 + i)


def longing(s, t0, ts, te, to, tb, t1):
    """Under her line (ts to te) only a breath of strings and single notes. Then everything at once: at `to` the rain of those days
    and the motif, at tb the camera leaves the house and the strings break open."""
    s.swell("st", (t0, 60), (ts, 40), (te, 44), (te + .9, 104), (to - .1, 108), (to + .3, 72), (tb - .1, 86), (tb + .2, 127), (t1 - .5, 104), (t1, 96))
    s.swell("vs", (te, 20), (te + .9, 100), (to + .3, 70), (tb - .1, 86), (tb + .2, 127), (t1, 96))
    s.swell("vc", (t0, 40), (te, 60), (te + .8, 108), (tb, 90), (tb + .2, 124), (t1, 90))
    m = (t0 + ts) / 2 + .2
    s.pedal(t0, ts)
    s.chord("st", t0, te - t0 + .05, "F3 A3 C4", 40)
    s.line("pf", t0 + .3, .5, "A4:1 C5:1", 38, 1.8)
    s.pedal(ts, te)
    s.note("pf", ts, te - ts, "F2", 36)
    s.note("mb", te - .15, 1.6, "E6", 44)
    k = (to - te) / 2                                                # after her line
    for a, b, l, h, ml, cl in ((te, te + k, "D2 A2 D3 F3 A3 F3", "D3 A3 D4 F4", "A4:1 D5:1 F5:2", "D3:4"), (te + k, to, "G2 D3 G3 B3 D4 B3", "G3 B3 D4", "D5:2 B4:2", "G3:4")):
        bar(s, a, b - a, l, h, 48)
        s.line("vs", a, (b - a) / 4, ml, 62, 1.03)
        s.line("vc", a, (b - a) / 4, cl, 56)
    m = (to + tb) / 2                                                # those days
    s.pedal(to, m)
    s.pedal(m, tb)
    s.arp("gt", to, m - to, "C3 G3 C4 E4", 52, 4, 1.8)
    s.arp("gt", m, tb - m, "F2 C3 F3 A3", 52, 4, 1.8)
    s.chord("st", to, m - to + .04, "C3 G3 C4 E4", 50)
    s.chord("st", m, tb - m + .04, "F3 A3 C4", 50)
    for i, p in enumerate(("G5", "C6", "D6", "E6")):
        s.note("mb", to + .05 + i * .27, 1.6, p, 68 + 3 * i, .003)
        s.note("vs", to + .05 + i * .27, .28 if i < 3 else .8, P(p) - 12, 60 + 3 * i)
    b = (t1 - tb) / 2                                                # out through the bars, into the rain
    rows = (("A0 A1 E2 A2 C3 E3", "A2 E3 A3 C4 E4", "E6:1 D6:.5 C6:.5", "C4:1 A3:1", "A2 E3 C4", "E4 A4", "A2"),
            ("E1 E2 B2 E3 G#3", "E2 B2 G#3 B3 E4", "B5:1.2 G#5:.8", "B3:2", "E3 G#3 B3", "E4 G#4", "E2"))
    for i, (l, h, ml, cl, hn, ch, ti) in enumerate(rows):
        a = tb + i * b
        s.pedal(a, a + b)
        s.chord("pf", a, b, l, 80 - 6 * i)
        s.chord("st", a, b + .04, h, 78 - 4 * i)
        s.chord("hn", a, b, hn, 62 - 6 * i)
        s.chord("ch", a, b, ch, 46)
        s.line("vs", a, b / 2, ml, 86 - 5 * i)
        s.line("vs", a, b / 2, ml.replace("5:", "4:").replace("6:", "5:"), 78 - 5 * i)
        s.line("vc", a, b / 2, cl, 76 - 4 * i)
        s.note("ti", a, 1.8, ti, 86 - 10 * i)


def not_the_end(s, t0, tq, t1):
    """Closing card. The motif once more, whole, but the chord under it is not home yet: this story goes on."""
    s.swell("st", (t0, 104), (tq, 92), (t1 - 1.4, 76), (t1, 0))
    s.swell("vs", (t0, 90), (tq, 70), (t1 - 1.2, 50), (t1, 0))
    s.swell("vc", (t0, 96), (tq, 84), (t1 - 1.0, 60), (t1, 0))
    for a, b, l, h, c in ((t0, tq, "F1 C2 F2 A2 C3 E3", "F2 C3 A3 C4 E4", "F2"), (tq, t1, "A1 E2 A2 C3 E3 A3", "A2 E3 A3 C4 E4", "A2")):
        s.pedal(a, b)
        s.arp("pf", a, min(b - a, 2.0), l, 52, 6, 4.0)
        s.chord("st", a, b - a + .05, h, 56)
        s.note("vc", a, b - a, c, 54)
        s.note("cb", a, b - a, c, 46)
    for i, p in enumerate(("G5", "C6", "D6", "E6")):
        q = tq + .55 + i * .42
        s.note("mb", q, 2.6, p, 62 + 2 * i, .003)
        s.note("pf", q, 2.0, P(p) - 12, 46 + 2 * i, .003)
    s.note("vs", tq, t1 - tq, "E5", 50)


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    end = lambda shot: tl.end(shot)
    # 1 the promise, and what became of it
    twist(s, B("janji"), W("n01", "anak") - .10, B("sorok") + .05, B("title"))
    motif(s, B("title"), B("dulu"))
    # 2 what happened before
    tb = W("n03", "Bila") - .16
    once(s, B("dulu"), tb, W("n03", "payungkan", n=2) + .55, B("adik"))
    comfort(s, B("adik"), W("a01", "Biar"), E("a01"), B("cerai"))
    # 3 alone
    empty(s, B("cerai"), W("n04", "diceraikan") - .05, B("pergi"))
    why(s, B("pergi"), W("a02", "kenapa") - .15, E("a02"), B("pulang"))
    old_house(s, B("pulang"), W("n05", "dan") - .10, B("tangis"))
    devotion(s, B("tangis"), W("n06", "anak") - .10, B("kuih"), W("n07", "bangun"), B("datang"))
    # 4 the other man
    another_man(s, B("datang"), W("n08", "Bukan") - .12, B("manis"))
    courting(s, B("manis"), B("setiap"), B("emas"), W("b02", "Biar") - .10, B("takut"))
    confrontation(s, B("takut"), W("n10", "pernah", n=1), B("jujur"), W("n11", "kalau"), B("kasut"))
    hope(s, B("kasut"), W("n12", "nampak") - .30, B("lamar"))
    proposal(s, B("lamar"), B("panggil"), E("a03") + .02, E("a03") + .50, B("terima"), B("nikah"))
    wedding(s, B("nikah"), B("nikah") + 2.75, B("nikah") + 4.35, B("suri"))
    # 5 his roof
    threat(s, B("suri"), B("kunci"))
    suspicion(s, B("kunci"), B("kunci") + .95, W("n14", "pintu") - .10, W("n14", "luar"), B("sempit"))
    empty(s, B("sempit"), W("n15", "Tapi") - .15, B("skrin"))
    tr = W("n17", "Rupanya") - .15
    discovery(s, B("skrin"), W("n16", "Isteri") - .04, B("isteri_lain") + .50, tr)
    shock(s, tr, B("pegang"))
    distance(s, B("pegang"), tl.s("n18"), W("n18", "dia") - .15, B("marah"))
    # 6 his anger
    tm = W("n19", "setiap") + .30
    tn, tl_ = W("b05", "Nasi") - .12, W("n20", "pada") - .18
    crash = tn + min(.62, .42 * (end("makan") - tn)) + .50
    grab = B("lukisan") + max(1.15, tl_ - B("lukisan") - .95)
    drop = tl_ + min(1.05, .40 * (end("lukisan") - tl_)) + .34
    rage(s, B("marah"), tm + .20, W("n19", "marah-marah") - .10, B("makan"), crash, B("lukisan"), grab, drop, B("air"))
    glass_of_water(s, B("air"), B("bukan"))
    not_your_father(s, B("bukan"), W("b06", "Aku", n=1) - .10, B("halang"))
    between(s, B("halang"), B("pukul") + .82)
    # 7 "kau tidak bersyukur?"
    the_bill(s, B("syukur"), [B("bagi"), W("b08", "bagi", n=1) - .02, W("b08", "bagi", n=2) - .02, W("b09", "bagi") - .02], tl.s("b10") - .10)
    # 8 what is left
    what_i_want(s, B("mahu"), W("n21", "anak") - .22, B("teduh"))
    under_the_old_one(s, B("teduh"), B("teduh") + 2.66, B("rindu"))
    ee = E("a05")
    longing(s, B("rindu"), tl.s("a05"), ee, ee + 1.10, ee + 3.05, B("endcard"))
    not_the_end(s, B("endcard"), B("endcard") + 1.55, tl.total)
    return s


def level(tl):
    """Extra music level over time: (second, dB). It ducks under the voice by itself; this is only for dramatic moments."""
    B = tl.t
    q, ee, hit = tl.s("b10"), tl.e("a05"), B("pukul") + .82
    return [(0, 0), (B("title") - .2, 0), (B("title"), -3.0), (B("title") + 1.2, -3.0), (B("dulu"), 0),
            (B("nikah") - .2, 0), (B("nikah") + .2, -2.5), (B("nikah") + 4.3, -2.5), (B("nikah") + 4.6, 0),
            (B("halang"), 0), (hit - .05, 3), (hit, -60), (B("syukur") - .1, -60), (B("syukur"), 1.0),                 # the blow: silence
            (q - .12, 1.0), (q - .05, -60), (B("mahu") - .1, -60), (B("mahu"), 0),                                     # "kau mahu apa lagi?": silence
            (B("teduh"), 0), (B("teduh") + 2.6, -1.5), (B("rindu") - .3, -1.5), (B("rindu") + .5, 0),
            (ee, 0), (ee + 1.0, -1.5), (ee + 2.8, -1.5), (ee + 3.0, -3.5), (B("endcard") + .8, -3.0), (B("endcard") + 2.0, -1.5), (tl.total, 0)]
