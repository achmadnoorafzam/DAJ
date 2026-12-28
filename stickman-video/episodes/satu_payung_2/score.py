"""Which mood plays where. The cues themselves live in the engine (audio/cues.py); three short ones below are cut from them.

The idea: the music that plays when she is tempted comes back, note for note, when it is his turn."""
from cues import *


def home_short(s, t0, t1):
    """The first bars of `home` at its own calm pace: guitar, piano, strings. Five bars, 11-15 s."""
    bar = (t1 - t0) / 5
    bt = bar / 4
    gt = ["C3 G3 C4 E4 G4 E4 C4 G3", "B2 G3 B3 D4 G4 D4 B3 G3", "A2 E3 G3 C4 E4 C4 G3 E3", "F2 C3 F3 A3 G2 D3 G3 B3", "F2 C3 F3 A3 G2 D3 C4 B3"]
    mel = ["r:.5 G4:.5 C5:.5 D5:.5 E5:2", "r:.5 E5:.5 D5:.5 C5:.5 D5:2", "r:.5 C5:.5 B4:.5 C5:.5 E5:1 A4:1", "F5:1 E5:.5 D5:.5 D5:1.5 B4:.5", "A4:1 C5:1 C5:1 B4:1"]
    pad = [("C4 E4 G4",), ("B3 D4 G4",), ("C4 E4 G4",), ("C4 F4 A4", "B3 D4 G4"), ("A3 C4 F4", "C4 D4 G4", "B3 D4 G4")]
    dyn = [44, 48, 50, 54, 44]
    s.swell("st", (t0, 20), (t0 + bar, 60), (t0 + 3 * bar, 90), (t0 + 4 * bar, 66), (t1, 40))
    for i, g in enumerate(gt):
        a = t0 + i * bar
        s.arp("gt", a, bar, g, dyn[i] + 4, 8, 1.9)
        s.note("pf", a, bar * .95 if i < 3 else bar * .48, g.split()[0], dyn[i] - 4)
        if i >= 3:
            s.note("pf", a + 2 * bt, bar * .48, g.split()[4], dyn[i] - 6)
        s.line("pf", a, bt, mel[i], dyn[i] + 14, 1.15, 5)
        k = 0
        for h, n in zip(pad[i], {1: (4,), 2: (2, 2), 3: (2, 1, 1)}[len(pad[i])]):
            s.chord("st", a + k * bt, n * bt * 1.03, h, 48)
            k += n


def threat_again(s, t0, t1):
    """The first and the last bar of `threat`: the listener has heard it before, then it was she who stood there."""
    bar = (t1 - t0) / 2
    bt = bar / 4
    s.swell("tr", (t0, 24), (t0 + bar, 84), (t0 + 1.7 * bar, 108), (t1, 60))
    for k, d_, p in ((0, 1.4, "A2"), (1.5, .9, "A2"), (2.5, .45, "E3"), (3, .9, "A2")):
        s.note("pz", t0 + k * bt, .5, p, 72)
        s.note("cb", t0 + k * bt, d_ * bt * .8, P(p) - 12 if P(p) > 42 else p, 46)
    s.arp("ce", t0, bar, "A4 C5 E5 C5", 46, 8, 1.5, 6)
    s.chord("tr", t0, bar * 1.02, "A3 C4 E4", 44)
    a = t0 + bar
    for k, p, f_, h in ((0, "F2", "F4 A4 C5 A4", "F3 A3 C4 E4"), (2, "E2", "E4 G#4 B4 D5", "E3 G#3 B3 D4")):
        s.note("pz", a + k * bt, .6, p, 74)
        s.note("pz", a + (k + 1.5) * bt, .4, p, 62)
        s.note("cb", a + k * bt, bt * 1.9, p, 50)
        s.arp("ce", a + k * bt, bar / 2, f_, 46, 4, 1.5, 6)
        s.chord("tr", a + k * bt, bar / 2 * 1.02, h, 46)
    s.line("vc", t0, bt, "r:2 E3:1.5 F3:.5 | A3:2 G#3:2", 52, 1.0, 6)


def alone_then_home(s, t0, t1, t2):
    """The beginning and the end of `resolve`: bare notes for the man with everything, the whole motif for mother and child."""
    s.pedal(t0, t1)
    s.chord("pf", t0 + .15, t1 - t0 - .5, "A1 E2 C3", 46)
    s.line("pf", t0 + .55, .58, "E5:1 B4:2.2 r:.5 C5:1 A4:1.6", 42, 1.3)
    s.swell("vn", (t0, 10), (t0 + .8, 54), (t1 - .4, 26))
    s.note("vn", t0 + .1, t1 - t0 - .6, "E6", 32)
    s.swell("st", (t1 - .1, 60), (t1 + .8, 120), (t2 - 1.2, 84), (t2, 0))
    s.swell("vs", (t1, 90), (t1 + .8, 118), (t2 - 1.2, 76), (t2, 0))
    s.swell("vc", (t1, 90), (t2 - 1, 70), (t2, 0))
    s.pedal(t1, t2)
    s.chord("pf", t1, t2 - t1, "C2 G2 C3 G3", 62)
    s.chord("st", t1, t2 - t1, "C3 G3 C4 E4 G4", 66)
    s.note("vc", t1, t2 - t1, "C3", 60)
    s.note("cb", t1, t2 - t1, "C2", 50)
    for i, p in enumerate(("G4", "C5", "D5", "E5")):
        q = t1 + .22 + i * .30
        s.note("pf", q, 2.0, p, 66 + 3 * i, .003)
        s.note("mb", q, 2.4, P(p) + 12, 64 + 3 * i, .003)
        s.note("vs", q, .32 if i < 3 else t2 - q, p, 68 + 3 * i, .003)
    for i, p in enumerate("C4 E4 G4 C5 E5 G5 C6 E6 G6".split()):
        s.note("hp", t1 + 1.70 + i * .095, 2.0, p, 46 + i)
    s.note("mb", t1 + 2.70, 1.4, "E6", 58)


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    question(s, 0, W("n01", "masa"), B("hook_b"))
    twist(s, B("hook_b"), W("n02", "kaya"), W("n02", "dia"), B("title"))
    motif(s, B("title"), B("mend"))
    home_short(s, B("mend"), B("rush"))
    suspicion(s, B("rush"), W("n05", "Kami", n=2) - .18, W("n06", "beribu"), W("n06", "Suami") - .16, B("secret"))
    empty(s, B("secret"), W("n07", "bayarkan"), B("paid"))
    shock(s, B("paid"), B("hope"))
    hope(s, B("hope"), W("n19", "Dan") - .16, B("praise"))
    threat(s, B("praise"), B("stitches"))
    devotion(s, B("stitches"), W("n10", "yang") - .12, W("i01", "akan"), W("i01", "Tapi") + .25, B("pawn_give"))
    care(s, B("pawn_give"), W("n12", "Selebihnya") - .16, B("promise"), E("s01"), B("rise"))
    fortune(s, B("rise"), W("n13", "Daripada") - .05, W("n13", "jadi") - .10, B("throwaway"))
    distance(s, B("throwaway"), tl.s("s02"), E("s02"), B("flatter"))
    threat_again(s, B("flatter"), B("rings"))
    empty(s, B("rings"), W("n15", "Dia", n=2) - .22, B("reveal"))
    discovery(s, B("reveal"), W("n16", "aku"), W("n16", "Sedang"), B("impact"))
    shock(s, B("impact"), B("confess"))
    confrontation(s, B("confess"), W("s03", "Tapi"), B("answer"), W("i02", "tetap"), E("i02") + .30)
    heartbreak(s, E("i02") + .30, W("n17", "payungi"), W("n17", "biarkan"), B("child"))
    turn = W("n18", "Suami", 2) - .30
    comfort(s, B("child"), W("a01", "Biar"), E("a01"), turn)
    alone_then_home(s, turn, B("endcard") - .25, tl.total)
    return s


def level(tl):
    """Extra music level over time: (second, dB). It ducks under the voice by itself; this is only for dramatic moments."""
    B, W = tl.t, tl.w
    return [(0, 0), (B("secret") - .1, 0), (B("secret") + 1.0, 3), (B("paid") - .3, 3), (B("paid") + .3, 1), (B("hope") - .2, 1), (B("hope") + .3, 0),
            (B("throwaway"), 0), (B("throwaway") + .8, 2.5), (B("flatter") - .2, 2.5), (B("flatter") + .3, 1), (B("rings") - .2, 1), (B("rings") + 1.0, 3), (B("reveal") - .3, 3),
            (B("reveal") + .4, 0), (B("impact") - .02, 1.5), (B("impact") + .06, -14), (B("impact") + 1.4, -14), (B("impact") + 2.0, 0), (B("child"), 0),
            (W("n18", "Suami", 2) - .3, 0), (W("n18", "Suami", 2) + .4, 2.5), (B("endcard") - .4, 2), (B("endcard") + .3, -.5), (tl.total, -.5)]
