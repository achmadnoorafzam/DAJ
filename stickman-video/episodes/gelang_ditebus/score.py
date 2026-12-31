"""Which mood plays where.

The family's motif goes up like an umbrella: G C D E. In this film it belongs to the bangle: whenever gold is seen that was given with love it is heard on a
music box, slowly, and its last note stays open. Azli never appears; only his tune does, the same four notes falling (E D C G), low under his fire and his door."""
from cues import *

MOTIF = ("G", "C", "D", "E")


def bar(s, t, d, low, pad=None, v=44, n=None):
    """One bar: a broken chord on the piano and strings that hold it."""
    s.pedal(t, t + d)
    s.arp("pf", t, d, low, v, n or len(low.split()))
    if pad:
        s.chord("st", t, d + .05, pad, v + 4)


def falling(s, a, d, v=60, inst=("pf", "mb"), up=0):
    """Azli's four notes, E D C G."""
    for i, p in enumerate(("E5", "D5", "C5", "G4")):
        for k in inst:
            s.note(k, a + d * (0, .22, .44, .66)[i], d * (.24 if i < 3 else .34), P(p) + 12 * up + (12 if k == "mb" else 0), v - 2 * i, .003)


def rising(s, a, gap, d, v=66, inst=("mb",), at=5, n=4, last=None):
    """The motif; at = the octave of its G."""
    for i, p in enumerate(MOTIF[:n]):
        for k in inst:
            s.note(k, a + i * gap, (last or d) if i == n - 1 else d, p + str(at if i == 0 else at + 1), v + 3 * i, .003)


def bars(s, t0, t1, rows, v=42, swell=78):
    """Some quiet bars of equal length: rows = (broken chord, held chord)."""
    b = (t1 - t0) / len(rows)
    s.swell("st", (t0, 30), (t0 + min(1.2, b), swell), (t1 - .5, swell - 14), (t1, 30))
    for i, (low, pad) in enumerate(rows):
        bar(s, t0 + i * b, b, low, pad, v)


def gold(s, t0, tb, t1, warm=True):
    """The bangle: A minor until it is seen (tb), then the motif on the music box."""
    s.swell("st", (t0, 20), (t0 + .9, 66), (tb, 74), (tb + .8, 92), (t1 - .3, 62), (t1, 20))
    bar(s, t0, tb - t0, "A2 E3 A3 C4 E4 C4", "A2 E3 A3 C4", 40)
    s.pedal(tb, t1)
    s.arp("pf", tb, t1 - tb, "F2 C3 F3 A3 C4 A3" if warm else "F2 C3 F3 G#3 C4 G#3", 42, 6, 1.8)
    s.chord("st", tb, t1 - tb, "F3 A3 C4" if warm else "F3 G#3 C4", 48)
    rising(s, tb + .06, max(.28, min(.62, (t1 - tb) / 7)), 1.8, 70, ("mb",), 5, last=max(1.2, (t1 - tb) * .5))


def last_night(s, t0, tf, tm, t1):
    """Her name; his fire (tf); the morning after (tm)."""
    s.swell("st", (t0, 30), (tf - .1, 70), (tf + .4, 96), (tm - .1, 100), (tm + .4, 66), (t1, 50))
    bar(s, t0, tf - t0, "A2 E3 A3 C4", "A3 C4 E4", 42)
    s.chord("st", tf, tm - tf, "A2 E3 A3", 54)
    s.chord("pf", tf, tm - tf, "A0 A1 E2", 70)
    s.swell("vc", (tf, 86), (tm - .1, 108), (tm + .05, 0))
    falling(s, tf + .10, tm - tf, 68, ("vc", "hn"), -2)
    bar(s, tm, t1 - tm, "F2 C3 F3 A3 C4 A3", "F3 A3 C4", 42)


def once(s, t0, td, ts, t1):
    """Two umbrellas from years ago: the poor one in C major, then (td) his tune over the rich one."""
    s.swell("st", (t0, 40), (t0 + .8, 84), (td - .1, 78), (td, 50), (ts, 84), (t1, 40))
    s.pedal(t0, td)
    s.arp("gt", t0, td - t0, "C3 G3 C4 E4 G4 E4", 48, 6, 1.9)
    s.chord("st", t0, td - t0, "C3 G3 C4 E4", 48)
    rising(s, max(t0 + .15, min(t0 + 1.8, td - 2.0)), .34, 1.4, 64)          # after the last note of the cue before has gone
    bar(s, td, ts - td, "A2 E3 A3 C4 E4 C4", "A3 C4 E4", 42)
    s.line("vc", td + .1, (ts - td) / 4, "E4:1 D4:1 C4:2", 56, 1.1)
    bar(s, ts, t1 - ts, "D2 A2 D3 F3", "D3 F3 A3", 42)


def poor_again(s, t0, tn, t1):
    """The guitar of the poor years; the motif comes when she says his name (tn)."""
    bars(s, t0, tn, (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 72)
    s.swell("st", (tn, 40), (tn + .8, 88), (t1 - .4, 70), (t1, 30))
    s.pedal(tn, t1)
    s.arp("gt", tn, t1 - tn, "C3 G3 C4 E4 G4 E4", 50, 6, 1.9)
    s.chord("st", tn, t1 - tn, "C3 G3 C4 E4", 48)
    rising(s, tn + .2, .55, 1.6, 66, ("mb", "vc"), 4)


def asks(s, t0, ts, t1):
    """A small girl sees more than she should: two quiet bars, and from ts three notes of the motif. The fourth is missing."""
    bars(s, t0, t1, (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("D2 A2 D3 F3 A3 F3", "D3 F3 A3")), 38, 60)
    rising(s, ts, .5, 1.6, 60, ("mb",), 5, 3)


def his_child(s, t0, ta, t1):
    """The boy at her knee, two soft bars; then (ta) whose son he is: the father's four notes, low, over a chord that is neither glad nor sad."""
    bars(s, t0, ta, (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 38, 64)
    s.swell("st", (ta, 40), (ta + .7, 80), (t1 - .5, 60), (t1, 20))
    bar(s, ta, t1 - ta, "A2 E3 A3 E4 A3 E3", "A2 E3 A3", 42)
    s.swell("vc", (ta, 74), (ta + 1.2, 98), (t1 - .1, 30))
    falling(s, ta + .10, (t1 - ta) * .95, 58, ("vc",), -2)


def opens(s, t0, tb, t1):
    """An umbrella opens over somebody else (tb): the motif climbs in the strings."""
    s.swell("st", (t0, 40), (tb, 74), (tb + .7, 112), (t1 - .6, 96), (t1, 40))
    bar(s, t0, tb - t0, "D2 A2 D3 F3 A3 F3", "D3 F3 A3", 42)
    m = (tb + t1) / 2
    bar(s, tb, m - tb, "F2 C3 F3 A3 C4 A3", "F3 A3 C4 F4", 48)
    bar(s, m, t1 - m, "G2 D3 G3 B3 D4 B3", "G3 B3 D4 G4", 48)
    s.swell("vs", (tb, 60), (tb + 1, 104), (t1 - .5, 90), (t1, 20))
    rising(s, tb + .10, min(.62, (m - tb) / 4), .7, 66, ("vs", "mb"), 4, last=m - tb)
    s.line("vs", m + .1, (t1 - m) / 4, "D5:1 B4:3", 60, 1.1)


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    # who opens, who comes back
    question(s, 0, W("n01", "Dan") - .16, B("pulangan"))
    gold(s, B("pulangan"), W("n02", "dengan") - .16, B("title"))
    motif(s, B("title"), B("semalam"))
    last_night(s, B("semalam"), W("n03", "Semalam") - .16, W("n03", "Pagi") - .16, B("jangan"))
    # the way to the green door
    threat(s, B("jangan"), B("penat"))
    bars(s, B("penat"), B("ketuk"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")))
    suspicion(s, B("ketuk"), B("buka"), W("n05", "aku", n=1) - .1, W("n05", "Muka", n=2) - .16, B("kau"))
    distance(s, B("kau"), tl.s("i02"), E("i02"), B("sofea"))
    once(s, B("sofea"), W("n06", "Dia") - .16, W("n06", "Sofea") - .2, B("susah"))
    confrontation(s, B("susah"), W("s02", "Azli"), B("kenalkah"), B("pertama"), B("madu"))
    shock(s, B("madu"), B("tinggalkan"))
    threat(s, B("tinggalkan"), B("biru"))
    asks(s, B("biru"), W("a02", "Sama") - .1, B("lebam"))
    discovery(s, B("lebam"), W("n08", "ada") - .1, W("n08", "tempat") - .3, B("masuklah"))
    bars(s, B("masuklah"), B("jeriji"), (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"),), 38, 62)
    # what is behind it
    empty(s, B("jeriji"), W("n09", "Tapi") - .1, W("n09", "dan", n=1) - .16)
    his_child(s, W("n09", "dan", n=1) - .16, W("n09", "dan", n=2) - .12, B("kenapa"))
    confrontation(s, B("kenapa"), B("harta"), B("separuh"), W("s07", "Bila") - .14, B("bermula"))
    gold(s, B("bermula"), W("n10", "gelang") - .1, B("balasan"), False)
    bars(s, B("balasan"), B("layak"), (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("A2 E3 A3 C4 E4 C4", "A3 C4 E4")), 38, 66)
    comfort(s, B("layak"), B("marahkah"), W("i07", "Tapi") - .14, B("tingkap"))
    # the afternoon
    hope(s, B("tingkap"), W("n11", "pandang"), B("buruh"))
    poor_again(s, B("buruh"), W("n12", "Rizal") - .2, W("n13", "Cuma") - .14)
    empty(s, W("n13", "Cuma") - .14, W("n13", "seorang"), B("payungkan"))
    opens(s, B("payungkan"), W("s10", "Biar") - .1, B("besar"))
    comfort(s, B("besar"), W("r01", "Ya"), W("a04", "Adik") - .35, B("bukan"))
    confrontation(s, B("bukan"), B("tahu"), W("r02", "tak"), B("hilang"), B("tebus"))
    gold(s, B("tebus"), W("r04", "tebus") - .3, B("simpan"))
    distance(s, B("simpan"), tl.s("r05"), E("r05"), B("cincin"))
    heartbreak(s, B("cincin"), W("n14", "Yang", n=1) - .1, W("n14", "Yang", n=2) - .1, B("milik"))
    bars(s, B("milik"), B("hulur"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 38, 64)
    gold(s, B("hulur"), W("n15", "tepat") - .2, B("sama"))
    bars(s, B("sama"), B("kehujanan"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 40, 66)
    bars(s, B("kehujanan"), B("patut"), (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("E2 B2 E3 G#3 B3 G#3", "E3 G#3 B3")), 40, 70)
    resolve(s, B("patut"), W("n17", "atau") - .2, B("endcard"), tl.total)
    return s


def level(tl):
    """Extra music level, (second, dB)."""
    B, W = tl.t, tl.w
    return [(0, 0), (B("title") - .2, 0), (B("title"), -6.5), (B("title") + 1.8, -5.5), (B("semalam"), 0),
            (tl.s("s01") - .5, 0), (tl.s("s01") - .2, -8), (tl.e("s01") + .2, -8), (B("awak") + .5, 0),        # "Kau?" stands alone
            (tl.e("n08") - .4, 0), (tl.e("n08") + .3, -3), (B("masuklah") - .1, -3), (B("masuklah") + .3, 0),
            (tl.s("i07") - .3, 0), (tl.s("i07") - .05, -7), (tl.e("i07") - 2.2, -6), (tl.e("i07"), 1), (B("tingkap") + 1, 0),
            (B("cincin") - .3, 0), (B("cincin") + .2, -4), (B("milik") - .4, -4), (B("milik"), 0),
            (tl.s("n17") - .3, 0), (tl.s("n17"), -3), (tl.e("n17"), -4.5), (B("endcard") + .8, -6), (B("endcard") + 3.5, -6), (tl.total, -4)]
