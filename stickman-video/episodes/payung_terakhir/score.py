"""Which mood plays where.

Azli's four notes fall (E D C G), the family's motif climbs (G C D E). In the film before, both were heard from far away. Here they meet: his tune beats on the door in
the low strings, and when Rizal turns his back to it the motif answers under the same rain, in strings, whole. In the hospital it is played slowly and ends
one note early: she does not come back. Under the patched umbrella it is whole again, in C major. Hakim brings the same notes, but the last one stays open."""
import importlib.util
import os
from cues import *

_s = importlib.util.spec_from_file_location("score_empat", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gelang_ditebus", "score.py"))
empat = importlib.util.module_from_spec(_s)
_s.loader.exec_module(empat)
bar, falling, rising, bars, gold = empat.bar, empat.falling, empat.rising, empat.bars, empat.gold


def hammer_(s, t0, t1, hits=()):
    """He is at the door: a low pulse, his four notes, tremolo that does not stop."""
    s.swell("tr", (t0, 40), (t1 - .4, 104), (t1, 60))
    s.chord("tr", t0, t1 - t0, "A2 E3 A3 C4", 48)
    n = max(4, round((t1 - t0) / .55))
    for i in range(n):
        s.note("vc", t0 + i * (t1 - t0) / n, .28, "A1" if i % 4 < 3 else "G1", 70 + 3 * (i % 2))
    falling(s, t0 + .1, (t1 - t0) * .8, 62, ("hn", "vc"), -2)


def held(s, t0, t1, low="A2 E3 A3", v=50, top=90):
    """One breath held: a low chord that only grows."""
    s.swell("st", (t0, 30), (t1 - .3, top), (t1, 50))
    s.chord("st", t0, t1 - t0, low, v)


def menjadi_payung(s, t0, th, tj, t1):
    """The blows (t0): cellos alone. He turns round (th): strings come in. He becomes an umbrella (tj): the motif, whole."""
    s.swell("vc", (t0, 60), (th, 96), (tj, 84), (t1, 40))
    s.chord("vc", t0, th - t0, "A1 E2", 62)
    s.swell("st", (t0, 20), (th, 62), (tj, 90), (tj + .8, 118), (t1 - .6, 100), (t1, 50))
    s.chord("st", th, tj - th, "D3 F3 A3", 54)
    s.pedal(tj, t1)
    s.chord("st", tj, t1 - tj, "F2 C3 F3 A3 C4", 60)
    s.arp("pf", tj, t1 - tj, "F2 C3 F3 A3 C4 A3", 50, 8, 1.9)
    rising(s, tj + .05, min(.62, (t1 - tj) / 6), .9, 78, ("vs", "mb"), 4, last=max(1.4, (t1 - tj) * .45))


def maaf(s, t0, t1, t2, t3, t4):
    """Her answer. t0 his question, t1 she forgives, t2 she stands, t3 both cry, t4 the end: the motif in piano and cello, warm, and its last note falls back."""
    bars(s, t0, t1, (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("E2 B2 E3 G3 B3 G3", "E3 G3 B3")), 38, 64)
    bars(s, t1, t3, (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4"), ("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 42, 82)
    rising(s, t2 + .1, .62, 1.3, 64, ("vc",), 4, 3)
    b = (t4 - t3) / 4
    s.swell("vs", (t3, 50), (t3 + b * 2, 108), (t4 - .6, 92), (t4, 20))
    bars(s, t3, t4, (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4"), ("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("C3 G3 C4 E4 G4 E4", "C3 G3 C4 E4")), 46, 100)
    s.line("vs", t3 + .05, b / 4, "F5:2 E5:1 D5:1 D5:2 C5:1 B4:1 G4:1 C5:1 D5:1 E5:1 E5:4", 60, 1.05)
    s.line("mb", t3 + 2 * b + .05, b / 4, "G5:1 C6:1 D6:1 E6:5", 52, 1.0)


def berempat(s, t0, td, t1):
    """One umbrella again: the theme in C major with the guitar of the poor years; td = the four of them."""
    s.pedal(t0, td)
    s.swell("st", (t0, 36), (td, 74), (td + 1, 106), (t1 - .5, 90), (t1, 30))
    s.arp("gt", t0, td - t0, "C3 G3 C4 E4 G4 E4", 48, 6, 1.9)
    s.chord("st", t0, td - t0, "C3 G3 C4 E4", 48)
    rising(s, t0 + .2, .42, 1.3, 62, ("mb",), 5)
    m = (td + t1) / 2
    for a, b, ch in ((td, m, "F2 C3 F3 A3 C4 A3"), (m, t1, "C3 G3 C4 E4 G4 E4")):
        s.pedal(a, b)
        s.arp("gt", a, b - a, ch, 52, 6, 1.9)
        s.arp("pf", a, b - a, ch, 42, 6, 1.9)
        s.chord("st", a, b - a, ch.rsplit(" ", 2)[0], 52)
    rising(s, td + .1, min(.55, (m - td) / 5), .9, 72, ("vs", "mb"), 4, last=(t1 - td) * .5)


def dia_lagi(s, t0, tk, tn, t1):
    """A black car. Cello and a far horn; when she knows him (tk) the strings grow warm, when he is named (tn) three notes of the motif are heard."""
    held(s, t0, tk, "A2 E3", 46, 70)
    s.line("vc", t0 + .3, (tk - t0) / 8, "A2:3 B2:1 C3:4", 56, 1.1)
    bars(s, tk, t1, (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("D2 A2 D3 F3 A3 F3", "D3 F3 A3")), 40, 80)
    rising(s, tn, .5, 1.5, 60, ("mb",), 5, 3)


def soalan(s, t0, tq, tk, t1, t2):
    """His question (tq) and no answer: harmonies that lead to C and never arrive there; the card from t1."""
    bars(s, t0, tq, (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 72)
    bars(s, tq, tk, (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"),), 38, 66)
    bars(s, tk, t1, (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 C4 D4 C4", "G3 C4 D4")), 40, 92)
    rising(s, tk + .2, .7, 1.8, 62, ("mb",), 5, 3)
    m = (t1 + t2) / 2
    s.swell("st", (t1, 70), (t1 + 1, 100), (t2 - 1.5, 76), (t2, 0))
    for a, b, ch in ((t1, m, "F2 C3 F3 A3 C4 A3"), (m, t2, "G2 D3 G3 C4 D4 G4")):
        s.pedal(a, b)
        s.arp("pf", a, b - a, ch, 42, 8, 1.9)
        s.chord("st", a, b - a, ch.rsplit(" ", 2)[0], 50)
    rising(s, t1 + .2, .6, 1.4, 66, ("vs", "mb"), 4, 3, last=2.4)


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    question(s, 0, W("n01", "melindungi") - .25, B("title"))
    motif(s, B("title"), B("jawapan"))
    gold(s, B("jawapan"), W("n03", "gelang") - .1, W("n03", "tapi") - .2, False)
    bars(s, W("n03", "tapi") - .2, B("dengar"), (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"),), 38, 62)
    held(s, B("dengar"), B("rakaman"), "A2 E3", 44, 60)
    s.swell("vc", (B("rakaman"), 50), (B("simpan") - .2, 92), (B("simpan"), 30))
    falling(s, B("rakaman") + .2, (B("simpan") - B("rakaman")) * .95, 58, ("vc",), -2)
    bars(s, B("simpan"), B("seorang"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("D2 A2 D3 F3 A3 F3", "D3 F3 A3")), 38, 64)
    bars(s, B("seorang"), B("balai"), (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 42, 86)
    bars(s, B("balai"), B("laporan"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 46, 92)
    rising(s, B("balai") + .3, .6, 1.4, 64, ("vs",), 4)
    ta = W("n05", "Tapi") - .2
    bars(s, B("laporan"), ta, (("C3 G3 C4 E4", "C3 G3 C4 E4"),), 42, 70)
    held(s, ta, B("kereta"), "A2 E3 A#3", 52, 104)
    # the afternoon
    threat(s, B("kereta"), B("gegar"))
    hammer_(s, B("gegar"), B("bilik"))
    hammer_(s, B("bilik"), B("hentak") - .1)
    th = tl.s("n07") - .62                                           # the door: everything stops before it, and falls with it
    s.chord("pf", th, 2.6, "A0 A1 E2", 72)
    s.chord("tr", th + .6, B("berani") - th - .6, "A2 E3 A3", 46)
    held(s, B("berani"), B("rempuh"), "A1 E2 A2", 54, 96)
    falling(s, B("berani") + .2, (B("rempuh") - B("berani")) * .9, 60, ("vc", "hn"), -2)
    hammer_(s, B("rempuh"), B("lari"))
    hammer_(s, B("lari"), B("lari") + 2.95)
    s.chord("pf", B("lari") + 3.05, 2.4, "A0 A1 E2", 70)             # he stands in the door
    held(s, B("lari") + 3.0, B("angkat"), "A1 E2 A2", 54, 100)
    discovery(s, B("angkat"), W("n08", "Dan") - .1, W("n08", "Rizal") - .25, W("n08", "berdiri") - .2)
    held(s, W("n08", "berdiri") - .2, B("jangan"), "D3 A3 D4", 56, 106)
    held(s, B("jangan"), B("buruh"), "D2 A2 D3", 46, 66)
    held(s, B("buruh"), B("ayahnya"), "A1 E2 A2", 48, 70)
    bars(s, B("ayahnya"), B("payung"), (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 84)
    menjadi_payung(s, B("payung"), W("n09", "peluk") - .5, W("n09", "jadi") - .2, B("siren"))
    shock(s, B("siren"), W("n10", "Tapi") - .2)
    bars(s, W("n10", "Tapi") - .2, B("bangun"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 38, 64)
    bars(s, B("bangun"), B("hospital"), (("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("E2 B2 E3 G#3 B3 G#3", "E3 G#3 B3")), 42, 96)
    rising(s, W("a01", "payungkan") - .2, .6, 1.6, 62, ("mb",), 5, 3)
    # the night
    empty(s, B("hospital"), W("n11", "tempat") - .1, B("doktor"))
    bars(s, B("doktor"), B("apa"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("D2 A2 D3 F3 A3 F3", "D3 F3 A3"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 36, 58)
    distance(s, B("apa"), tl.s("r03"), E("r03"), B("selamat"))
    bars(s, B("selamat"), B("sempat"), (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"),), 38, 66)
    bars(s, B("sempat"), B("genggam"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 78)
    gold(s, B("genggam"), W("n12", "Gelang") - .1, B("kahwin"))
    bars(s, B("kahwin"), B("kembali"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("A2 E3 A3 C4 E4 C4", "A3 C4 E4")), 38, 66)
    maaf(s, B("kembali"), B("berdiri"), W("i04", "Tapi") - .2, B("lepas"), B("mahkamah"))
    # months later
    tk, tg = max(W("n14a", "fasakh") + .70, W("n14a", "kami") - .05), B("gerai_buka")
    bars(s, B("mahkamah"), B("fasakh"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"),), 38, 60)
    bars(s, B("fasakh"), tk, (("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 74)            # both women are free
    bars(s, tk, tg, (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 44, 92)
    bars(s, tg, B("kongsi"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4")), 46, 80)
    bars(s, B("kongsi"), B("hujan"), (("A2 E3 A3 C4 E4 C4", "A3 C4 E4"), ("F2 C3 F3 A3 C4 A3", "F3 A3 C4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 40, 78)
    bars(s, B("hujan"), B("empat"), (("C3 G3 C4 E4 G4 E4", "C4 E4 G4"), ("G2 D3 G3 B3 D4 B3", "G3 B3 D4")), 46, 82)
    berempat(s, B("empat"), W("n15", "Sekarang") - .1, B("hakim"))
    dia_lagi(s, B("hakim"), W("n16", "aku", n=1) - .2, W("n16", "Hakim"), B("budi"))
    soalan(s, B("budi"), B("milik"), B("terkaku"), B("endcard"), tl.total)
    return s


def level(tl):
    """Extra music level, (second, dB)."""
    B, W, th = tl.t, tl.w, tl.s("n07") - .62
    return [(0, 0), (B("title") - .2, 0), (B("title"), -6.5), (B("title") + 1.8, -5.5), (B("jawapan"), 0),
            (B("rakaman") - .2, 0), (B("rakaman") + .3, -3), (B("simpan"), 0),
            (B("hentak") - .5, 0), (B("hentak") - .05, -16), (th - .05, -16), (th, -2), (th + 1, 0),
            (tl.s("r01") - .4, 0), (tl.s("r01") - .1, -7), (tl.e("r01") + .3, -7), (B("ayahnya"), 0),
            (W("n09", "jadi") - .3, 0), (W("n09", "jadi") + .9, -1.5), (B("siren") - .1, -2), (B("siren") + .3, 0),
            (tl.s("i04") - .3, 0), (tl.s("i04"), -2), (tl.e("i04"), 0), (tl.e("n13"), 0), (tl.e("n13") + .4, 3), (B("mahkamah"), 0),
            (tl.s("h02") - .3, 0), (tl.s("h02"), -5), (tl.e("h02") + .2, -5), (B("terkaku") + .4, 0),
            (B("endcard") + .8, -5), (B("endcard") + 3.5, -5), (tl.total, -4)]
