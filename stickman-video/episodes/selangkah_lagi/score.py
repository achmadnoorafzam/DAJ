"""Which mood plays where.

Three ideas hold it together. The family's motif goes up like an umbrella: G C D E. Azli's tune is the same four notes falling, E D C G: here it
lives in the bass, under his fire and his lock, and sweet on a celesta where his money lies. When she turns back at the gate, the family's motif
is played backwards - and that is his tune.
And her running has a pulse of its own, strings in short eighths. It starts in the hook and breaks off one step before the rail. It breaks off
there once more. The last time it stumbles at the same spot, and then the motif runs over it and does not stop any more."""
from cues import *

MOTIF = ("G", "C", "D", "E")


def bar(s, t, d, low, pad=None, v=44, n=None):
    """One bar: a broken chord on the piano and strings that hold it."""
    s.pedal(t, t + d)
    s.arp("pf", t, d, low, v, n or len(low.split()))
    if pad:
        s.chord("st", t, d + .05, pad, v + 4)


def falling(s, a, d, v=60, inst=("pf", "mb"), up=0):
    """Azli's four notes, E D C G. up: octaves (-2 = down in the bass)."""
    for i, p in enumerate(("E5", "D5", "C5", "G4")):
        q = a + d * (0, .22, .44, .66)[i]
        for k in inst:
            s.note(k, q, d * (.24 if i < 3 else .34), P(p) + 12 * up + (12 if k == "mb" else 0), v - 2 * i, .003)


def rising(s, a, gap, d, v=66, inst=("mb",), at=5, n=4, last=None):
    """The family's motif; at = the octave of its G. n: how many of the four notes, last = length of the last one."""
    for i, p in enumerate(MOTIF[:n]):
        for k in inst:
            s.note(k, a + i * gap, (last or d) if i == n - 1 else d, p + str(at if i == 0 else at + 1), v + 3 * i, .003)


def feet(s, a, b, rows, v=58, grow=0, step=.29):
    """Her running: short strings in eighths over a plucked bass. rows = (bass, chord) one after the other; grow = how much louder at the end."""
    n = max(4, 2 * round((b - a) / step / 2))
    w = (b - a) / n
    for i in range(n):
        lo, h = rows[min(len(rows) - 1, i * len(rows) // n)]
        g = v + grow * i / n
        s.chord("st", a + i * w, w * .52, h, g + (9 if i % 4 == 0 else 0))
        if i % 2 == 0:
            s.note("pz", a + i * w, .25, lo, g + 10)
            s.note("cb", a + i * w, w * 1.3, P(lo) - 12 if P(lo) > 42 else P(lo), g - 2)
        if i % 4 == 0:
            s.note("ti", a + i * w, .5, lo, g - 12)


def fire_and_lullaby(s, t0, tb, t1):
    """A music box for a sleeping child. At tb the fire takes over: his four notes, far down."""
    s.swell("st", (t0, 34), (t0 + .8, 62), (tb - .1, 56), (tb + .3, 104), (t1 - .05, 118), (t1 + .05, 0))
    s.pedal(t0, tb)
    s.chord("st", t0, tb - t0, "C3 G3 C4 E4", 44)
    s.note("pf", t0, tb - t0, "C3", 44)
    rising(s, t0 + .08, (tb - t0 - .15) / 4, 1.5, 74)
    s.swell("tr", (tb - .1, 30), (tb + .4, 92), (t1 - .05, 122), (t1 + .05, 0))
    s.swell("vc", (tb, 90), (t1 - .1, 116), (t1 + .05, 0))
    s.chord("tr", tb, t1 - tb, "A2 C3 E3 A3", 54)
    s.chord("pf", tb, t1 - tb, "A0 A1 E2", 78)
    s.note("ti", tb, 1.2, "A2", 78)
    s.note("cb", tb, t1 - tb, "A1", 60)
    falling(s, tb + .12, t1 - tb, 74, ("vc", "hn"), -2)
    s.note("vn", tb + .1, t1 - tb - .1, "E6", 40)


def one_step(s, t0, tf, ts, t1):
    """She runs (t0), the rail comes nearer (tf) - and at ts the shoe stops, and everything else with it."""
    s.swell("st", (t0, 96), (tf, 108), (ts - .06, 125), (ts - .02, 0), (t1, 0))
    s.swell("vs", (t0, 80), (tf, 104), (ts - .06, 122), (ts - .02, 0), (t1, 0))
    m = tf + (ts - tf) * .5
    feet(s, t0, tf, (("A2", "A3 C4 E4"), ("F2", "A3 C4 F4"), ("G2", "B3 D4 G4")), 60, 6)
    feet(s, tf, ts - .03, (("A2", "A3 C4 E4"), ("E2", "G#3 B3 E4")), 64, 14)
    rising(s, t0 + .10, (tf - t0) / 6, (tf - t0) / 6 * 1.03, 66, ("vs",), 4, last=(tf - t0) / 2)
    s.line("vs", tf, (m - tf) / 2, "E5:1 C5:1", 70, 1.02)
    s.line("vs", m, (ts - .04 - m) / 2, "D5:1 B4:1", 74, 1.0)
    s.chord("tr", tf, ts - .04 - tf, "A3 C4 E4", 46)
    s.swell("tr", (tf, 30), (ts - .06, 118), (ts - .02, 0))
    s.swell("vn", (ts - .02, 20), (ts + .6, 66), (t1, 40))            # what is left: one high note, and her breath
    s.note("vn", ts, t1 - ts, "E6", 40)
    s.line("pf", ts + .55, .6, "E5:1 B4:3", 44, 1.6)


def before_this(s, t0, tl, tc, th, tr, t1):
    """The story so far in three colours: a golden umbrella (his tune, still sweet), the lock (tl) and what came after it (tc, the blow th),
    and what the two of them had before all that (tr)."""
    m = (t0 + tl) / 2
    s.swell("st", (t0, 40), (t0 + 1.0, 84), (m, 80), (tl - .1, 98), (tl, 0), (tl + .35, 0), (tl + .9, 66), (tc, 74), (th - .04, 122), (th, 0),
            (tr - .05, 0), (tr + .9, 88), (t1, 66))
    s.swell("vs", (t0, 40), (t0 + 1.0, 88), (tl - .1, 80), (tl, 0), (tr, 0), (tr + 1.4, 84), (t1, 60))
    bar(s, t0, m - t0, "C3 G3 C4 E4 G4 E4", "C4 E4 G4", 46)
    bar(s, m, tl - m, "F2 C3 F3 G#3 C4 G#3", "G#3 C4 F4", 46)         # one minor chord too many: something is not right
    falling(s, t0 + .05, m - t0, 62, ("pf", "mb", "vs"))
    s.line("mb", m, (tl - m) / 4, "C6:1 G#5:3", 58, 1.4)
    s.chord("pf", tl + .02, 1.8, "A0 A1", 82)                         # the lock
    s.note("cb", tl, tc - tl, "A1", 60)
    s.chord("st", tl + .4, tc - tl - .35, "A2 E3 A3 C4", 48)
    s.line("pf", tl + .60, max(.3, (tc - tl - .6) / 4), "E4:1 D4:1 C4:1", 46, 1.4)
    s.swell("tr", (tc - .05, 20), (th - .04, 125), (th, 0))
    b = (th - tc) / 3
    for i, h in enumerate(("A2 E3 A3 C4", "A#2 F3 A#3 D4", "B2 F3 G#3 D4")):
        s.chord("tr", tc + i * b, b * 1.01 if i < 2 else b - .03, h, 58 + 7 * i)
        s.chord("st", tc + i * b, b * 1.01 if i < 2 else b - .03, h, 50 + 7 * i)
    s.pedal(tr, t1)                                                   # "aku rindu kita yang dulu"
    s.arp("gt", tr, t1 - tr, "C3 G3 C4 E4 G4 E4", 46, 6, 1.9)
    s.chord("st", tr, t1 - tr, "C3 G3 C4 E4", 50)
    s.note("pf", tr, t1 - tr, "C2", 46)
    rising(s, tr + .20, .32, 1.8, 66)
    s.note("vs", tr + 1.16, t1 - tr - 1.16, "E5", 56)


def sleep_now(s, t0, th, tl, t1):
    """A child blows on a bruise (t0). Two arms close round her (th) and a lullaby begins: the motif, rocking in three.
    From tl on only the music box is still awake."""
    m = (t0 + th) / 2
    s.swell("st", (t0, 50), (t0 + 1.0, 62), (th, 66), (th + 1.4, 90), (tl, 74), (t1 - .8, 40), (t1, 0))
    for a, b, h, l in ((t0, m, "F3 A3 C4 F4", "F2 C3 A3"), (m, th, "E3 G3 C4 E4", "E2 C3 G3")):
        s.pedal(a, b)
        s.chord("st", a, b - a + .05, h, 44)
        s.chord("pf", a, b - a, l, 38)
    s.line("mb", t0 + .15, (m - t0 - .15) / 4, "A5:1 C6:1 F6:2", 60, 1.1)
    s.line("mb", m, (th - m) / 4, "E6:1 D6:1 C6:2", 58, 1.3)
    rows = (("C3 G3 E4", "C4 E4 G4", "r:1 G4:1 C5:1"), ("B2 G3 D4", "B3 D4 G4", "D5:3"), ("A2 E3 C4", "A3 C4 E4", "E5:2 C5:1"), ("F2 C3 A3", "A3 C4 F4", "A4:3"),
            ("E2 C3 G3", "G3 C4 E4", "r:1 G4:1 C5:1"), ("F2 C3 A3", "A3 C4 F4", "D5:1 F5:2"), ("G2 D3 B3", "B3 D4 G4", "E5:1 D5:2"), ("C3 G3 E4", "G3 C4 E4", "C5:3"))
    b = (t1 - th) / len(rows)
    for i, (l, h, ml) in enumerate(rows):
        a = th + i * b
        k = 1 if a < tl - .3 else .72
        s.pedal(a, a + b)
        s.arp("gt", a, b, l, 50 * k, 3, 1.45)
        s.note("pf", a, b * .95, l.split()[0], 44 * k)
        s.chord("st", a, b + .05, h, 46 * k)
        s.line("mb", a, b / 3, ml.replace("5:", "6:").replace("4:", "5:"), 64 * k + 6, 1.3, 4)
        if k == 1:
            s.line("pf", a, b / 3, ml, 52, 1.15, 4)


def his_fire(s, t0, tf, th, tk, tu, t1):
    """The drum in the yard: the umbrella falls in (t0), the fire jumps up (tf), the drawing burns (th), "kenangan" (tk: the motif on the
    music box does not get to its last note), "di dalam rumah aku" (tu). At t1 it is only smoke."""
    s.swell("tr", (t0, 20), (tf - .1, 88), (tf + .2, 108), (th, 86), (tk, 92), (tu - .1, 120), (tu + .5, 92), (t1 - .1, 40), (t1, 0))
    s.swell("vc", (t0, 60), (tf, 96), (th, 84), (tu, 112), (t1, 0))
    s.swell("st", (tf - .1, 30), (tf + .3, 104), (th, 78), (tu - .1, 112), (tu + .4, 90), (t1 - .2, 30), (t1, 0))
    s.swell("hn", (tf, 80), (tu, 100), (t1, 20))
    s.note("cb", t0, tf - t0, "A1", 56)
    s.chord("tr", t0, tf - t0, "A2 E3 A3", 48)
    s.note("ti", t0 + .55, .9, "A2", 66)                              # it hits the bottom
    falling(s, t0 + .55, tf - t0 - .4, 66, ("vc",), -2)
    m = (tf + th) / 2
    for i in range(9):
        s.note("ti", tf - .54 + i * .06, .1, "F2", 34 + 5 * i)
    for a, b, l, h, hn in ((tf, m, "F1 F2 C3", "F2 C3 F3 A3", "F3 C4"), (m, th, "E1 E2 B2", "E2 B2 E3 G#3", "E3 B3")):
        s.chord("pf", a, b - a, l, 70)
        s.chord("st", a, b - a + .04, h, 60)
        s.chord("tr", a, b - a + .02, h, 54)
        s.chord("hn", a, b - a, hn, 58)
        s.note("cb", a, b - a, l.split()[0], 60)
        s.note("ti", a, 1.0, l.split()[1], 70)
    n = (tk + tu) / 2
    for a, b, lo, h in ((th, tk, "A1", "A2 E3 A3 C4"), (tk, n, "D2", "D3 A3 D4 F4"), (n, tu, "E1", "E2 B2 E3 G#3")):
        s.chord("tr", a, b - a + .02, h, 50)
        s.chord("st", a, b - a + .04, h, 44)
        s.note("cb", a, b - a, lo, 56)
        s.note("pf", a, b - a, lo, 58)
    for i, (p, v) in enumerate((("G5", 72), ("C6", 70), ("D6", 66), ("D#6", 58), ("D6", 48))):
        s.note("mb", th + .30 + i * .42, 1.5, p, v, .003)
    s.chord("pf", tu, 2.4, "A0 A1 E2", 82)
    s.note("ti", tu, 1.2, "A2", 82)
    s.note("cb", tu, t1 - tu, "A1", 60)
    s.chord("tr", tu, t1 - tu, "A2 E3 A3 C4", 50)
    s.chord("st", tu, t1 - tu, "A2 E3 A3", 46)
    falling(s, tu + .30, t1 - tu, 72, ("hn", "vc"), -2)


def where_is_it(s, t0, tk, tn, te, t1):
    """The child misses two things (tk the second), her mother has no answer (tn) and a small promise (te): three notes backwards, then a cello."""
    s.swell("st", (t0, 40), (t0 + 1, 66), (te, 60), (t1, 50))
    s.swell("vc", (tn, 40), (te, 70), (te + .8, 92), (t1, 40))
    m = (tn + t1) / 2
    for a, b, l, h in ((t0, tk, "A1 E2 A2", "A3 C4 E4"), (tk, tn, "F1 C2 F2", "F3 A3 C4"), (tn, m, "D2 A2 D3", "F3 A3 D4"), (m, t1, "E2 B2 E3", "E3 G#3 B3")):
        s.pedal(a, b)
        s.chord("pf", a + .05, b - a, l, 42)
        s.chord("st", a, b - a + .05, h, 42)
    s.note("mb", t0 + .25, 1.6, "E6", 54)
    for i, p in enumerate(("E6", "D6", "C6")):
        s.note("mb", tn - 1.15 + i * .36, 1.4, p, 58 - 2 * i)
    s.line("vc", tn, (m - tn) / 4, "r:1 A3:1 F3:1 D3:1", 54, 1.03, 6)
    s.line("vc", m, (t1 - m) / 4, "E3:2 G#3:2", 54, 1.03, 6)


def carry_on(s, t0, tc, tp, tj, tb, tl, tk, tg, t1):
    """The morning after. She works (t0): hands that know their way, in a minor key. Before the mirror (tc) the music only listens: "penuh
    tekanan" (tp), "aku tidak jangka" (tj). A bird on the sill (tb) flies away with the motif (tl). "Tapi" (tk), and the key (tg)."""
    s.swell("st", (t0, 40), (t0 + 1.2, 70), (tc - .3, 72), (tc + .3, 44), (tb - .3, 60), (tl, 74), (tl + .8, 104), (tk - .1, 84), (tk + .2, 60), (t1, 50))
    rows = (("A2", "E4 A4 C5", "A3 C4 E4", "E5:1 C5:.5 B4:.5 A4:2"), ("F2", "F4 A4 C5", "A3 C4 F4", "r:.5 A4:.5 C5:.5 D5:.5 C5:2"),
            ("C3", "E4 G4 C5", "G3 C4 E4", "E5:1 D5:.5 C5:.5 G4:2"), ("E2", "E4 G#4 B4", "G#3 B3 E4", "B4:1 C5:.5 B4:.5 G#4:2"))
    b = (tc - t0) / 4
    for i, (lo, f, h, ml) in enumerate(rows):
        a = t0 + i * b
        s.pedal(a, a + b)
        for k in range(8):
            s.note("pf", a + k * b / 8, b / 8 * .8, f.split()[(0, 2, 1, 2)[k % 4]], 42 + (5 if k % 4 == 0 else 0))
        for q, p in ((0, lo), (.5, P(lo) + 7)):
            s.note("pz", a + q * b, .35, p, 66)
        s.note("cb", a, b * .45, P(lo) - 12 if P(lo) > 42 else P(lo), 48)
        s.chord("st", a, b + .04, h, 42)
        s.line("pf", a, b / 4, ml, 56, 1.05, 5)
    s.swell("vc", (tc - .1, 40), (tc + 1.2, 88), (tp, 84), (tj, 92), (tb, 40))
    for a, e, l, h, ml in ((tc, tp, "A1 E2", "A2 E3 C4", "A3:4"), (tp, tj, "F1 C2", "F2 C3 A3", "C4:2 A3:2"), (tj, (tj + tb) / 2, "D2 A2", "D3 A3 F4", "F3:2 D3:2"),
                           ((tj + tb) / 2, tb, "E1 B1", "E3 G#3 B3", "E3:4")):
        s.pedal(a, e)
        s.chord("pf", a + .05, e - a, l, 40)
        s.chord("st", a, e - a + .05, h, 38)
        s.line("vc", a, (e - a) / 4, ml, 56, 1.03, 5)
    s.note("vn", tc + .4, tb - tc - .5, "E6", 30)
    s.swell("vn", (tc + .3, 10), (tc + 2.0, 52), (tb, 14))
    bar(s, tb, tl - tb, "F2 C3 F3 A3", "A3 C4 F4", 42)                # the bird
    m = (tl + tk) / 2
    bar(s, tl, m - tl, "C3 G3 C4 E4", "G3 C4 E4", 46)
    bar(s, m, tk - m, "G2 D3 G3 B3", "G3 B3 D4", 44)
    rising(s, tl + .04, .20, .22, 62, ("fl", "gl"), 5, last=1.1)
    s.note("vs", tl + .64, tk - tl - .7, "E5", 48)
    s.swell("tr", (tk - .1, 10), (tg, 84), (t1, 40))
    s.chord("tr", tk, tg - tk, "G#3 B3 D4", 44)
    s.note("cb", tk, tg - tk, "E2", 46)
    for i in range(int((tg - tk - .2) / .46)):
        s.note("pz", tk + .15 + i * .46, .3, "E2" if i % 2 == 0 else "B2", 52 + 3 * i)
    s.chord("pf", tg, 1.8, "A0 A1", 68)
    s.chord("tr", tg, t1 - tg, "A2 E3 C4", 42)
    falling(s, tg + .15, max(.9, t1 - tg), 56, ("vc",), -2)


def untouched(s, t0, tp, tr, t1):
    """A full plate goes back over the table (tp). He gets up (tr). His tune, polite and cold, on a celesta."""
    s.swell("tr", (t0, 30), (tp, 60), (tr, 50), (t1, 30))
    s.swell("vn", (tr, 20), (tr + .8, 62), (t1, 30))
    for i in range(int((tr - t0) / .52)):
        s.note("pz", t0 + .10 + i * .52, .3, ("D2", "A2")[i % 2], 58)
    s.note("cb", t0, tr - t0, "D2", 44)
    s.chord("tr", t0, tr - t0, "F3 A3 D4", 40)
    s.chord("pf", tp, 1.6, "D2 A2 F3", 50)
    s.note("cb", tr, t1 - tr, "A1", 46)
    s.chord("tr", tr, t1 - tr, "A2 E3 C4", 38)
    s.chord("pf", tr + .04, 2.2, "A1 E2", 48)
    falling(s, tr + .25, t1 - tr - .1, 50, ("ce",), 0)
    s.note("vn", tr + .2, t1 - tr - .3, "A5", 34)


def sweet(s, t0, t1):
    """A child eats it instead: the music box alone, over two soft chords."""
    m = (t0 + t1) / 2
    s.swell("st", (t0, 10), (t0 + .8, 58), (t1 - .1, 64))
    s.chord("st", t0, m - t0 + .05, "F3 A3 C4 F4", 42)
    s.chord("st", m, t1 - m, "E3 G3 C4 E4", 42)
    for a, b, l in ((t0, m, "F2 C3 A3"), (m, t1, "C2 G2 E3")):
        s.pedal(a, b)
        s.chord("pf", a, b - a, l, 36)
    s.line("mb", t0 + .1, (m - t0 - .1) / 4, "A5:1 C6:1 F6:2", 62, .98)
    s.line("mb", m, (t1 - m) / 4, "E6:1 D6:1 C6:2", 60, 1.4)


def shut_out(s, t0, tq, th, tc, tg, t1):
    """Small feet run after a big man (t0), he says one short thing (tq), the door falls shut (th) and there is nothing. Then the lock (tc),
    his tune in the bass, and a car that goes away (tg)."""
    m = (t0 + tq) / 2
    n = max(4, round((tq - t0) / .27))
    w = (tq - t0) / n
    s.swell("st", (t0, 50), (tq - .1, 84), (tq, 50), (th - .04, 108), (th, 0), (tc, 0), (tc + .8, 58), (t1, 50))
    for i in range(n):                                                # light, in a hurry, still full of hope
        a, h, lo = t0 + i * w, ("C4 E4 G4" if t0 + i * w < m else "B3 D4 G4").split(), "C3" if t0 + i * w < m else "G2"
        s.note("pz", a, .22, P(h[(0, 2, 1, 2)[i % 4]]) + 12, 54)
        s.note("pf", a, w * .7, h[(0, 2, 1, 2)[i % 4]], 48)
        if i % 4 == 0:
            s.note("pz", a, .35, lo, 66)
    s.line("fl", t0, (m - t0) / 4, "G5:1 C6:1 D6:1 E6:1", 54, .9)
    s.line("fl", m, (tq - m) / 4, "D6:1 B5:1 G5:2", 54, .9)
    s.chord("st", t0, m - t0 + .04, "C4 E4 G4", 40)
    s.chord("st", m, tq - m, "B3 D4 G4", 42)
    s.swell("tr", (tq, 40), (th - .04, 116), (th, 0))
    s.chord("tr", tq, th - tq - .03, "G#3 B3 D4 F4", 52)
    s.note("cb", tq, th - tq - .03, "E2", 56)
    s.chord("pf", tc, 2.0, "A0 A1", 84)
    s.note("ti", tc, .9, "A2", 60)
    s.note("cb", tc, t1 - tc, "A1", 54)
    s.chord("st", tc + .3, tg - tc - .25, "A2 E3 A3 C4", 44)
    falling(s, tc + .45, max(1.6, tg - tc), 62, ("pf", "vc"), -2)
    s.chord("st", tg, t1 - tg, "F2 C3 F3 A3", 42)
    s.swell("vn", (tg, 10), (tg + .9, 58), (t1, 34))
    s.note("vn", tg, t1 - tg, "C6", 34)


def naughty(s, t0, tq, th, t1):
    """"Adik nakal ke?" Three notes of the motif, and she waits for the fourth. When the arms close round her (th) the strings say what her mother cannot."""
    s.swell("st", (t0, 34), (t0 + .9, 52), (th - .1, 54), (th + .7, 112), (t1 - .4, 92), (t1, 60))
    s.swell("vs", (th - .1, 40), (th + .7, 112), (t1 - .3, 88), (t1, 50))
    s.swell("vc", (th - .1, 50), (th + .7, 104), (t1, 60))
    for a, b, l, h in ((t0, tq, "A1 E2 A2", "A3 C4 E4"), (tq, th, "D2 A2 D3", "A3 D4 F4")):
        s.pedal(a, b)
        s.chord("pf", a + .05, b - a, l, 40)
        s.chord("st", a, b - a + .05, h, 40)
    rising(s, t0 + .20, .40, 1.8, 62, n=3)
    m = th + (t1 - th) * .52
    for a, b, l, h, ml, cl in ((th, m, "F2 C3 F3 A3 C4 A3", "F3 A3 C4", "E5:1 C5:1 A4:2", "F3:4"), (m, t1, "E2 B2 E3 G#3 B3 G#3", "E3 G#3 B3", "D5:1 B4:3", "E3:4")):
        bar(s, a, b - a, l, h, 48)
        s.line("vs", a, (b - a) / 4, ml, 64, 1.03)
        s.line("vc", a, (b - a) / 4, cl, 56)


def her_mind(s, t0, tb, tl, t1):
    """The tears stop. Under her voice the running begins, still on tiptoe. When she looks for the umbrella (tl) there is only a hole: two notes, and no third."""
    s.swell("st", (t0, 56), (tb, 80), (tl - .06, 112), (tl - .02, 0), (tl + .2, 0), (tl + 1.0, 64), (t1, 72))
    s.swell("vc", (t0, 60), (tb, 90), (tl - .06, 112), (tl, 50), (t1, 60))
    feet(s, t0 + .15, tb, (("A2", "A3 C4 E4"), ("A2", "A3 C4 F4")), 42, 10, .36)
    feet(s, tb, tl - .03, (("F2", "A3 C4 F4"), ("G2", "B3 D4 G4")), 52, 14, .33)
    s.line("vc", t0 + .15, (tb - t0 - .15) / 4, "A3:2 C4:1 D4:1", 60, 1.03, 5)
    s.line("vc", tb, (tl - tb) / 4, "A3:1 C4:1 D4:2", 66, 1.0, 5)
    s.pedal(tl, t1)
    s.chord("pf", tl, t1 - tl, "F1 C2 A2", 46)
    s.chord("st", tl + .25, t1 - tl - .25, "F3 A3 C4", 42)
    rising(s, tl + .30, .52, 1.9, 60, n=2)


def the_door(s, t0, tk, hits, ts, th, tw, t1):
    """She pushes (t0), knocks (tk), throws herself against it (hits). Nothing moves (ts). She screams (th), and the house swallows it (tw)."""
    s.swell("tr", (t0, 40), (tk, 90), (hits[-1], 122), (ts - .05, 80), (ts, 0), (th - .05, 0), (th, 90), (tw - .1, 122), (tw + .2, 40), (t1, 30))
    s.swell("st", (t0, 60), (tk, 88), (hits[-1], 118), (ts - .05, 60), (ts + .3, 40), (th - .1, 58), (th + .1, 100), (tw - .1, 120), (tw + .1, 0), (t1, 0))
    s.swell("vc", (t0, 80), (ts, 90), (ts + .8, 88), (th, 50), (t1, 40))
    m = (t0 + tk) / 2
    for a, b, lo, h in ((t0, m, "A1", "A2 E3 A3"), (m, tk, "A#1", "A#2 F3 A#3"), (tk, hits[0], "B1", "B2 F3 G#3"), (hits[0], hits[1], "C2", "C3 F#3 A3 D#4"), (hits[1], ts, "D2", "D3 F3 G#3 B3")):
        s.chord("tr", a, b - a + .02, h, 52)
        s.note("cb", a, b - a, P(lo) if P(lo) >= 28 else P(lo) + 12, 60)
    q, k = t0 + .1, 0
    while q < tk - .1:                                                # effort, again and again
        s.chord("st", q, .26, "A2 E3" if q < m else "A#2 F3", 62)
        q += .42
        k += 1
    for i in range(4):
        s.chord("st", tk + i * .27, .13, "B2 F3 G#3", 70)
        s.note("ti", tk + i * .27, .3, "E2", 56)
    for i, h in enumerate(hits):
        s.chord("pf", h, 1.3, "A0 A1 E2" if i == 0 else "G#0 G#1 F2", 86)
        s.chord("st", h, .5, "C3 F#3 A3 D#4" if i == 0 else "D3 F3 G#3 B3", 84)
        s.note("ti", h, 1.1, "A2" if i == 0 else "F2", 90)
        s.chord("hn", h, .7, "C3 F#3" if i == 0 else "D3 G#3", 72)
    s.line("vc", ts + .25, (th - ts - .3) / 4, "A3:1 G#3:1 E3:2", 56, 1.05, 5)
    s.note("cb", ts + .2, th - ts - .25, "E2", 44)
    s.chord("tr", th, tw - th, "E4 F4 G#4 B4", 60)                    # the scream
    s.chord("st", th, tw - th, "E4 G#4 B4 E5", 62)
    s.note("cb", th, tw - th, "E2", 60)
    s.swell("vn", (tw, 80), (tw + .5, 66), (t1, 24))
    s.note("vn", tw, t1 - tw, "E6", 42)
    s.chord("tr", tw, t1 - tw, "E3 B3", 36)


def somebody(s, t0, td, tl, tr, tp, tb, tf, to, t1):
    """A man who only cuts the hedge lifts his head (t0), comes to the door (td), holds the lock in his hand (tl). Her plea (tr). He thinks of
    his job (tp), sets the iron (tb = it breaks, tf = the lock lies on the step) - and at `to` there is light."""
    s.swell("st", (t0, 30), (td, 60), (tr, 70), (tp, 74), (tb - .05, 118), (tb, 0), (to - .1, 0), (to + .5, 122), (t1, 104))
    s.swell("tr", (t0, 20), (tl, 70), (tr, 40), (tp, 50), (tb - .03, 126), (tb, 0))
    s.swell("vs", (to - .15, 80), (to + .7, 122), (t1, 100))
    for a, b, lo, h in ((t0, td, "D2", "D3 A3"), (td, tl, "F2", "F3 A3 D4"), (tl, tr, "E2", "E3 G#3 D4")):
        s.chord("tr", a, b - a + .03, h, 42)
        s.note("cb", a, b - a, lo, 46)
    for i in range(int((tr - td) / .40)):
        s.note("pz", td + i * .40, .25, (("D3", "A2") if td + i * .40 < tl else ("E3", "B2"))[i % 2], 58)
    m = (tr + tp) / 2                                                 # "anak saya takut"
    bar(s, tr, m - tr, "A2 E3 A3 C4 E4 C4", "A3 C4 E4", 42)
    bar(s, m, tp - m, "F2 C3 F3 A3 C4 A3", "A3 C4 F4", 42)
    s.swell("vc", (tr, 60), (m, 96), (tp, 70), (tb, 110))
    s.line("vc", tr, (m - tr) / 4, "r:1 E3:1 A3:1 B3:1", 58, 1.03, 6)
    s.line("vc", m, (tp - m) / 4, "C4:2 A3:2", 58, 1.03, 6)
    n, q, k = 0, tp, .44                                              # the pulse hurries towards the crack
    while q < tb - .12:
        lo, h = (("A2", "A3 C4 E4"), ("B2", "B3 D4 F4"), ("C3", "C4 E4 A4"), ("D3", "D4 F4 G#4"))[min(3, int(4 * (q - tp) / (tb - tp)))]
        s.chord("st", q, .17, h, 56 + 5 * n)
        s.note("pz", q, .25, lo, 62 + 3 * n)
        s.note("cb", q, .22, P(lo) - 12, 54 + 3 * n)
        q += k
        k = max(.20, k * .86)
        n += 1
    s.chord("tr", tp, tb - tp - .02, "A2 E3", 50)
    s.chord("pf", tb, 1.2, "E1 E2", 80)                               # iron
    s.note("ti", tb, .9, "E2", 84)
    for i, p in enumerate("G4 B4 C5 D5 E5 G5 B5 C6 D6 E6 G6".split()):
        s.note("hp", to - .50 + i * .045, .9, p, 46 + 3 * i, .002)
    s.pedal(to, t1)
    s.chord("pf", to, t1 - to, "C2 C3 G3 E4", 70)
    s.chord("st", to, t1 - to + .05, "C3 G3 C4 E4 G4", 66)
    s.chord("hn", to, t1 - to, "C3 G3 E4", 56)
    s.note("cb", to, t1 - to, "C2", 56)


def towards_the_gate(s, t0, tg, tr, tl, ts, t1):
    """The motif in the open (t0). "Pergi" (tg); they run (tr), the light behind the gate (tl), and one step before it (ts) her foot comes back."""
    s.swell("st", (t0, 100), (t0 + 1.4, 78), (tg, 84), (tr, 96), (tl, 112), (ts - .1, 124), (ts, 0), (t1, 0))
    s.swell("vs", (t0, 108), (t0 + 1.6, 84), (tg, 84), (tr, 104), (tl, 116), (ts - .1, 126), (ts, 0), (t1, 0))
    m = (t0 + tg) / 2
    for a, b, l, h in ((t0, m, "F2 C3 F3 A3 C4 A3", "A3 C4 F4"), (m, tg, "G2 D3 G3 B3 D4 B3", "B3 D4 G4")):
        bar(s, a, b - a, l, h, 48)
    rising(s, t0 + .05, .22, .24, 70, ("vs", "pf", "mb"), 4, last=1.4)
    s.line("vs", m, (tg - m) / 4, "D5:1 G5:1 F5:1 D5:1", 60, 1.02)
    feet(s, tg, tr, (("A2", "A3 C4 E4"), ("F2", "A3 C4 F4")), 50, 10, .31)
    feet(s, tr, tl, (("C3", "C4 E4 G4"), ("G2", "B3 D4 G4"), ("A2", "C4 E4 A4"), ("F2", "C4 F4 A4")), 64, 10)
    b = (tl - tr) / 8
    s.line("vs", tr, b, "G4:1 C5:1 D5:1 E5:1 | G5:1 E5:1 C5:1 A5:1", 76, 1.02)
    s.line("gl", tr, b, "G5:1 C6:1 D6:1 E6:1", 54, 1.1)
    e = tl + (ts - tl) * .55
    feet(s, tl, e, (("F2", "A3 C4 F4"), ("G2", "B3 D4 G4")), 66, 10)
    feet(s, e, ts - .02, (("G2", "B3 D4 F4"),), 74, 12)
    s.line("vs", tl, (e - tl) / 4, "A5:2 G5:1 F5:1", 78, 1.02)
    s.line("vs", e, (ts - .02 - e) / 4, "G5:1 A5:1 B5:2", 82, 1.0)
    s.chord("hn", tl, e - tl, "F3 C4", 54)
    s.chord("hn", e, ts - e - .02, "G3 D4", 58)
    s.note("vn", ts, t1 - ts + .6, "B5", 38)                          # the C it was waiting for does not come
    s.swell("vn", (ts - .02, 40), (ts + .5, 62), (t1 + .5, 30))


def is_it_right(s, t0, tr, tq, t1):
    """"Aku masih isterinya yang sah": slow broken chords; the ring (tr), the question (tq)."""
    s.swell("st", (t0, 0), (t0 + .5, 36), (tr, 66), (tq, 74), (t1 - .5, 92), (t1, 70))
    s.swell("vc", (t0, 50), (tr, 84), (tq, 96), (t1, 60))
    for a, b, l, h, cl in ((t0, tr, "A1 E2 A2 C3", "A2 E3 C4", "A3:4"), (tr, tq, "F2 C3 F3 A3", "F3 A3 C4", "C4:2 A3:2"), (tq, t1, "E2 B2 E3 G#3 B3 G#3", "E3 G#3 B3 D4", "G#3:2 B3:2")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 40, len(l.split()), 1.8)
        s.chord("st", a, b - a + .05, h, 42)
        s.line("vc", a, (b - a) / 4, cl, 56, 1.03, 5)
    s.note("gl", tr + .5, 1.2, "E6", 46)
    s.line("pf", tr, (tq - tr) / 4, "r:1 E5:1 D5:1 C5:1", 48, 1.2)
    s.line("pf", tq, (t1 - tq) / 4, "B4:2 D5:1 B4:1", 48, 1.3)


def what_he_gives(s, t0, tm, tb, tt, tp, ta, th, t1):
    """His money (t0), a full table (tm), a school bag (tb): his tune, pretty and hollow, no strings under it. "Tapi entah kenapa" (tt), it presses (tp).
    The golden umbrella in the rain (ta) - and at "cinta" (th) the small light goes out."""
    rows = ((t0, tm, "C3", "E4 G4 C5"), (tm, tb, "F2", "F4 A4 C5"), (tb, tt, "G2", "D4 G4 B4"))
    for a, b, lo, h in rows:
        n = max(4, round((b - a) / .30))
        for i in range(n):
            s.note("pz", a + i * (b - a) / n, .2, h.split()[(0, 2, 1, 2)[i % 4]], 46)
        s.note("pz", a, .4, lo, 64)
        s.note("cb", a, (b - a) * .9, P(lo) - 12 if P(lo) > 42 else P(lo), 40)
        s.arp("ce", a, b - a, h, 40, 6, 1.4)
    falling(s, t0 + .05, tm - t0, 58, ("ce", "gl"), 1)
    s.line("gl", tm, (tb - tm) / 4, "C6:1 A5:1 F5:2", 50, 1.1)
    s.line("gl", tb, (tt - tb) / 4, "D6:1 B5:1 G5:2", 50, 1.1)
    s.swell("vc", (tt, 50), (tt + 1.2, 100), (tp, 104), (ta, 80), (th, 96), (t1, 30))
    s.swell("st", (tt, 0), (tt + 1.0, 56), (tp, 84), (ta - .1, 96), (ta + .3, 70), (th - .1, 92), (th + .3, 50), (t1, 30))
    for a, b, l, h, cl in ((tt, tp, "A1 E2 A2 C3 E3 C3", "A2 E3 A3 C4", "E3:1 A3:1 C4:1 B3:1"), (tp, ta, "D2 A2 D3 F3 A3 F3", "D3 A3 D4 F4", "A3:2 G#3:2")):
        bar(s, a, b - a, l, h, 42)
        s.line("vc", a, (b - a) / 4, cl, 60, 1.03, 6)
    s.pedal(ta, th)
    s.arp("pf", ta, th - ta, "F2 C3 F3 A3 C4 A3", 44, 6)
    s.chord("st", ta, th - ta + .02, "F3 A3 C4", 46)
    falling(s, ta + .10, th - ta, 58, ("vs",), 0)
    s.swell("vs", (ta, 60), (ta + .8, 92), (th, 60), (th + .5, 0))
    s.chord("st", th, t1 - th, "F3 G#3 C4", 40)                       # the major third goes out like a candle
    s.chord("pf", th, t1 - th, "F1 C2 G#2", 46)
    s.note("mb", th + .10, 1.8, "C6", 50)


def turn_back(s, t0, tk, tw, t1):
    """The child asks (t0). On her knees (tk) - and when they turn round (tw), the motif is played backwards: E D C G. It is his tune."""
    s.swell("st", (t0, 20), (tk, 60), (tk + 1.2, 88), (tw, 74), (t1, 50))
    s.swell("vc", (tk, 50), (tk + 1.0, 96), (tw, 84), (t1, 50))
    s.pedal(t0, tk)
    s.chord("st", t0, tk - t0 + .05, "D3 A3 C4 F4", 38)
    s.chord("pf", t0 + .05, tk - t0, "D2 A2", 38)
    s.note("mb", t0 + .25, 1.6, "A5", 52)
    s.note("mb", tk - .75, 1.6, "C6", 54)
    bar(s, tk, tw - tk, "A2 E3 A3 C4 E4 C4", "A3 C4 E4", 42)
    s.line("vc", tk, (tw - tk) / 4, "A3:2 E3:2", 58, 1.03, 6)
    s.pedal(tw, t1)
    s.chord("pf", tw, t1 - tw, "F1 C2 A2", 46)
    s.chord("st", tw, t1 - tw + .05, "F3 A3 C4", 42)
    for i, p in enumerate(("E6", "D6", "C6", "G5")):
        s.note("mb", tw + .06 + i * (t1 - tw) / 5, 1.6, p, 64 - 3 * i, .003)
        s.note("vc", tw + .06 + i * (t1 - tw) / 5, (t1 - tw) / 5 * 1.03, P(p) - 36, 56)


def ashes(s, t0, ts, tp, tu, tc, tk, te, t1):
    """Heavy steps (t0), smoke that was not there before (ts), a scrap of paper on the path (tp). She picks it up (tu). "KITA dah terbakar" (tk to te)
    stands nearly alone: a music box that has lost its last note. After that something begins to boil, far down."""
    s.swell("tr", (t0, 0), (ts, 20), (tp - .05, 104), (tp, 0), (te, 0), (te + .1, 20), (t1, 96))
    q = t0 + .05
    k = 0
    while q < tp - .3:
        s.note("pz", q, .5, ("A2", "E2")[k % 2], 62)
        s.note("cb", q, .42, ("A1", "E2")[k % 2], 46)
        q += .52
        k += 1
    s.note("vn", t0 + .3, tp - t0 - .3, "C6", 32)
    s.swell("vn", (t0, 10), (tp - .1, 74), (tp + .1, 40), (tk, 30), (t1, 20))
    s.chord("tr", ts, tp - ts - .02, "G#3 B3 D4", 44)
    s.note("vn", tp, te - tp, "G5", 34)
    s.chord("pf", tp + .02, 2.4, "A0 E1 A1", 52)
    s.pedal(tu, te)
    s.note("mb", tu + .10, 1.8, "G5", 66, .003)
    s.note("mb", max(tu + .55, tc - .10), 1.8, "C6", 64, .003)
    s.note("mb", max(tu + 1.0, tk - .28), 1.8, "D6", 60, .003)
    s.swell("st", (tk, 10), (te, 40), (t1, 78))
    s.chord("st", tk + .1, te - tk, "F3 A3 C4", 34)
    s.chord("st", te + .1, t1 - te - .05, "E3 G#3 B3", 44)
    s.chord("tr", te + .1, t1 - te - .12, "E2 B2 E3", 52)
    s.note("cb", te, t1 - te, "E2", 54)


def her_bill(s, t0, hits, tk, t1):
    """In his house he once counted what he gives, a low blow for every "bagi". Now she counts, with the same blows. And then the one thing
    he took: "KITA" (tk), all the strings at once."""
    s.swell("cb", (t0, 60), (tk - .1, 112), (tk, 118), (t1, 70))
    s.swell("tr", (t0, 40), (hits[0], 56), (tk - .1, 124), (tk, 110), (t1, 60))
    s.swell("vc", (t0, 40), (tk - .1, 110), (tk + .1, 124), (t1, 90))
    s.note("cb", t0, hits[0] - t0, "A1", 56)
    rows = (("A1", "A2 E3 C4"), ("A1", "A2 F3 C4"), ("A#1", "A#2 F3 D4"), ("B1", "B2 F3 G#3 D4"))
    for i, h in enumerate(hits):
        end = hits[i + 1] if i + 1 < len(hits) else tk
        lo, ch = rows[min(i, 3)]
        s.chord("pf", h, min(1.6, end - h), "%s %s" % (lo, lo[:-1] + "2"), 66 + 6 * i)
        s.note("ti", h, .8, "A2" if i < 2 else "E2", 60 + 8 * i)
        s.note("cb", h, end - h - .01, lo, 58 + 4 * i)
        s.chord("tr", h, end - h, ch, 48 + 5 * i)
        s.note("vc", h, end - h, ch.split()[0], 54 + 5 * i)
    s.swell("st", (tk - .4, 20), (tk - .05, 90), (tk + .1, 127), (t1 - .5, 104), (t1, 96))
    s.swell("vs", (tk - .1, 90), (tk + .1, 127), (t1 - .4, 104), (t1, 96))
    m = tk + (t1 - tk) * .5
    for a, b, l, h, hn, ti, ml, cl in ((tk, m, "A0 A1 E2 A2 C3 E3", "A2 E3 A3 C4 E4", "A2 E3 C4", "A2", "E6:1 D6:.5 C6:.5", "C4:1 A3:1"),
                                       (m, t1, "F0 F1 C2 F2 A2 C3", "F2 C3 F3 A3 C4", "F3 A3 C4", "F2", "C6:1 A5:1", "A3:2")):
        s.pedal(a, b)
        s.chord("pf", a, b - a, l, 82)
        s.chord("st", a, b - a + .04, h, 78)
        s.chord("hn", a, b - a, hn, 64)
        s.note("cb", a, b - a, P(l.split()[1]), 66)
        s.line("vs", a, (b - a) / 2, ml, 86)
        s.line("vs", a, (b - a) / 2, ml.replace("5:", "4:").replace("6:", "5:"), 78)
        s.line("vc", a, (b - a) / 2, cl, 76)
        s.note("ti", a, 1.6, ti, 88)


def enough(s, t0, tu, tp, tj, t1):
    """"Cukup." The umbrella comes out of the ashes (tu): the motif, in the horns, whole. A hand (tp). "Jangan pandang belakang" (tj): the running is there again."""
    s.swell("st", (t0, 88), (tu, 84), (tu + .6, 108), (tp, 88), (tj, 92), (t1, 118))
    s.swell("hn", (tu, 84), (tu + .8, 112), (tp, 80))
    s.swell("vs", (tp, 60), (tj, 88), (t1, 116))
    s.chord("st", t0, tu - t0, "G2 D3 F3 B3", 52)
    s.note("cb", t0, tu - t0, "G1", 52)
    s.pedal(tu, tp)
    s.chord("pf", tu, tp - tu, "C2 G2 C3", 62)
    s.chord("st", tu, tp - tu + .04, "C3 G3 C4 E4", 58)
    s.note("cb", tu, tp - tu, "C2", 54)
    s.note("ti", tu, 1.0, "C3", 66)
    w = min(.34, (tp - tu) / 5)
    for i, p in enumerate(("G3", "C4", "D4", "E4")):
        s.note("hn", tu + .04 + i * w, w * 1.05 if i < 3 else tp - tu - 3 * w, p, 70 + 3 * i, .003)
        s.note("vc", tu + .04 + i * w, w * 1.05 if i < 3 else tp - tu - 3 * w, p, 62 + 3 * i, .003)
    bar(s, tp, tj - tp, "F2 C3 F3 A3 C4 A3", "A3 C4 F4", 46)
    s.line("vs", tp, (tj - tp) / 4, "A4:1 C5:1 F5:2", 58, 1.03)
    feet(s, tj, t1, (("A2", "A3 C4 E4"), ("G2", "B3 D4 G4")), 56, 14, .30)
    s.line("vs", tj, (t1 - tj) / 4, "E5:2 D5:1 G5:1", 66, 1.02)


def not_this_time(s, t0, ts, tx, t1):
    """The same road, the same gate. At ts everybody holds their breath: this is where she stopped, twice. At tx the shoe comes down on the other side."""
    s.swell("st", (t0, 112), (ts - .06, 125), (ts - .02, 0), (ts + .1, 0), (tx - .06, 60), (tx + .1, 127), (t1, 104))
    s.swell("vs", (t0, 112), (ts - .06, 126), (ts - .02, 0), (tx - .06, 60), (tx + .1, 127), (t1, 100))
    feet(s, t0, ts - .03, (("C3", "C4 E4 G4"), ("G2", "B3 D4 G4"), ("A2", "C4 E4 A4"), ("F2", "C4 F4 A4"), ("G2", "B3 D4 F4")), 68, 12)
    b = (ts - .03 - t0) / 10
    s.line("vs", t0, b, "G4:1 C5:1 D5:1 E5:1 | G5:2 A5:1 F5:1 | B5:2", 80, 1.0)
    s.line("gl", t0, b, "G5:1 C6:1 D6:1 E6:1", 56, 1.1)
    for i in range(int((tx - ts - .15) / .36)):                       # a heart
        s.note("ti", ts + .12 + i * .36, .25, "C3" if i % 2 else "G2", 50 + 5 * i)
    s.chord("tr", ts, tx - ts - .02, "G3 B3 D4 F4", 50)
    s.swell("tr", (ts, 10), (tx - .05, 122), (tx, 0))
    s.pedal(tx, t1)
    s.chord("pf", tx, t1 - tx, "C1 C2 G2 E3 G3 C4", 86)
    s.chord("st", tx, t1 - tx + .05, "C3 G3 C4 E4 G4", 78)
    s.chord("hn", tx, t1 - tx, "C3 G3 E4", 70)
    s.note("cb", tx, t1 - tx, "C2", 66)
    s.note("ti", tx, 1.6, "C3", 92)
    rising(s, tx + .02, .17, .19, 82, ("vs", "gl"), 5, last=max(.6, t1 - tx - .6))
    rising(s, tx + .02, .17, .19, 74, ("vs", "pf"), 4, last=max(.6, t1 - tx - .6))


def open_road(s, t0, tq, te, t1):
    """Outside. A wide road, a little rain, and no plan at all: the strings step down, softer and softer, and her question (tq to te) hangs over F."""
    s.swell("st", (t0, 104), (tq, 72), (te, 66), (te + .8, 92), (t1, 100))
    s.swell("vc", (t0, 90), (tq, 70), (te, 70), (t1, 92))
    m = (t0 + tq) / 2
    for a, b, l, h, cl in ((t0, m, "B2 G3 B3 D4", "B3 D4 G4", "G3:4"), (m, tq, "A2 E3 A3 C4", "A3 C4 E4", "E3:4"), (tq, te, "F2 C3 F3 A3", "F3 A3 C4", "F3:4"), (te, t1, "G2 D3 G3 B3", "G3 B3 D4", "D3:2 G3:2")):
        if b - a < .15:
            continue
        s.pedal(a, b)
        s.arp("pf", a, b - a, l, 44, 4, 2.0)
        s.chord("st", a, b - a + .05, h, 46)
        s.line("vc", a, (b - a) / 4, cl, 54, 1.03, 4)
    s.note("mb", t0 + .30, 1.6, "D6", 54)
    s.note("mb", tq + .25, 1.8, "A5", 50)
    s.note("mb", te + .10, 1.6, "D6", 54)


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


def moments(tl):
    """Things that happen inside a shot and that music, level and sounds have to meet (the same formulas as in shots.py)."""
    B, W, E, s = tl.t, tl.w, tl.e, tl.s
    d = lambda shot: tl.end(shot) - tl.t(shot)
    q = {}
    q["halt"] = W("n02", "bebas") - .05                                # the shoe stops before the rail
    q["fire"] = B("tong") + 3.0
    q["slam"] = B("lambat") + min(d("lambat") - .12, E("b03") - B("lambat") + .62)
    q["lock"] = B("pejabat") + max(.55, W("n11", "kunci") - B("pejabat") + .22)
    t2 = W("n13", "Aku", n=3) - .14
    q["knock"] = B("hentam") + (W("n13", "Aku", n=2) - .14 - B("hentam")) + max(.10, W("n13", "ketuk") - W("n13", "Aku", n=2) + .14 - .12)
    q["blow1"], q["blow2"] = t2 + max(.42, W("n13", "hentam") - t2 + .10), W("n13", "hati") + .10
    q["iron"], q["step"], q["light"] = B("pecah") + 2.48, B("pecah") + 3.40, B("pecah") + 4.09
    q["paper"] = B("pulang") + 3.20
    q["pull"] = B("tekad") + max(.30, s("i08") - B("tekad") - .05)
    ts = W("n18", "aku") - .30 - B("pecut")
    t1 = min(1.30, ts * .42)
    t2 = max(t1 + .7, ts - .05)
    q["shoes"] = B("pecut") + t2
    q["over"] = B("pecut") + t2 + max(.55, W("n18", "berhenti") - B("pecut") - t2 - .10)
    return q


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    q = moments(tl)
    # 1 the fire, the run, the step that is missing
    fire_and_lullaby(s, 0, W("n01", "satu-satunya") - .20, B("terhenti"))
    one_step(s, B("terhenti"), W("n02", "Tapi") - .14, q["halt"], B("title"))
    motif(s, B("title"), B("dulu"))
    # 2 what happened before
    before_this(s, B("dulu"), B("kurung"), W("n04", "Dan") - .14, W("n04", "pukul") - .02, B("rindu"), B("tiup"))
    # 3 the night
    sleep_now(s, B("tiup"), B("jawab"), W("n05", "peluk"), B("masuk"))
    suspicion(s, B("masuk"), W("n06", "Azli") - .16, B("ambil") + .72, tl.s("a03") - .30, B("tong"))
    his_fire(s, B("tong"), q["fire"], B("hangus"), W("b02", "kenangan") - .10, W("b02", "rumah") - .10, B("cahaya"))
    empty(s, B("cahaya"), B("cahaya") + 2.45, B("kosong"))
    # 4 a morning like every other
    where_is_it(s, B("kosong"), W("a04", "Lukisan") - .10, B("nanti"), E("i02"), B("pagi"))
    carry_on(s, B("pagi"), B("cermin"), W("n08", "penuh") - .10, W("n08", "dan") - .10, B("burung"), W("n09", "lari") - .02, W("n09", "Tapi") - .14, W("n09", "dikunci") - .10, B("meja"))
    distance(s, B("meja"), tl.s("i03"), E("i03"), B("suap"))
    untouched(s, B("suap"), W("n10", "pun") + .05, W("n10", "Terima") - .16, B("sedap"))
    sweet(s, B("sedap"), B("tunggu"))
    shut_out(s, B("tunggu"), B("lambat"), q["slam"], q["lock"], W("n11", "terus") - .20, B("nakal"))
    naughty(s, B("nakal"), W("a07", "Kenapa") - .10, E("a07") + .12, B("kemas"))
    # 5 the locked door
    her_mind(s, B("kemas"), W("n12", "Satu") - .16, W("n12", "tapi") - .16, B("hentam"))
    the_door(s, B("hentam"), q["knock"], [q["blow1"], q["blow2"]], W("n13", "Pintu") - .16, B("tolong"), W("i04", "Sesiapa") - .14, B("kebun"))
    somebody(s, B("kebun"), W("p01", "Puan") - .52, W("p01", "dikunci"), B("rayu"), B("pecah"), q["iron"], q["step"], q["light"], B("cepat"))
    # 6 one step
    towards_the_gate(s, B("cepat"), W("p02", "Pergi") - .10, E("p02") - .20, B("selangkah"), B("sah") - .55, B("sah"))
    is_it_right(s, B("sah"), W("i06", "isterinya") - .18, W("i06", "Apakah") - .24, B("cukup"))
    what_he_gives(s, B("cukup"), W("n15", "Makan") - .16, W("n15", "Belanja") - .16, B("cinta"), W("n16", "tertekan") - .2, W("n16", "Adakah") - .22, W("n16", "cinta"), B("tanya"))
    turn_back(s, B("tanya"), B("balik"), W("i07", "Kita") - .26, B("pulang"))
    # 7 the ashes
    ashes(s, B("pulang"), B("pulang") + .9, q["paper"], B("abu") + .42, B("abu") + max(.95, tl.s("a09") - B("abu") - .28), W("a09", "KITA") - .05, E("a09"), B("marah"))
    her_bill(s, B("marah"), [W("n17", "bagi", n=1) - .02, W("n17", "bagi", n=2) - .02, W("n17", "bakar") - .05], W("n17", "KITA") - .03, B("tekad"))
    enough(s, B("tekad"), q["pull"], W("i08", "Pegang") - .30, W("i08", "Jangan") - .22, B("pecut"))
    not_this_time(s, B("pecut"), q["shoes"], q["over"], B("jalan"))
    open_road(s, B("jalan"), tl.s("a10"), E("a10"), B("endcard"))
    not_the_end(s, B("endcard"), B("endcard") + 1.55, tl.total)
    return s


def level(tl):
    """Extra music level over time: (second, dB). It ducks under the voice by itself; this is only for dramatic moments."""
    B, q = tl.t, moments(tl)
    hit = tl.w("n04", "pukul")
    return [(0, 0), (B("title") - .2, 0), (B("title"), -2.5), (B("title") + 1.2, -2.5), (B("dulu"), 0),
            (hit - .10, 1.5), (hit - .02, -60), (B("rindu") - .1, -60), (B("rindu") + .1, 0),                          # the blow: silence
            (tl.s("a03") - .4, 0), (tl.s("a03") - .1, -7), (tl.e("a03") + .05, -7), (tl.e("a03") + .4, 0),           # she talks in her sleep: hardly louder than breath
            (q["slam"] - .05, 1.5), (q["slam"], -60), (q["lock"] - .05, -60), (q["lock"], 0),                        # the door: silence
            (B("tolong") - .1, 0), (B("tolong"), -2), (B("kebun"), 0),
            (q["light"] - .1, 0), (q["light"] + .3, 1.0), (B("cepat") + 1.0, 0),
            (tl.w("n17", "KITA") - .1, 0), (tl.w("n17", "KITA") + .1, 2.0), (B("tekad"), .5),
            (q["over"] - .05, 0), (q["over"], -5.5), (tl.e("n18") - .05, -5.5), (tl.e("n18") + .20, .5), (B("jalan"), .5), (B("jalan") + 1.2, 0), (B("endcard") + .8, -1.0), (tl.total, 0)]
