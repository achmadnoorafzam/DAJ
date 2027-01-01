"""Muzik "Satu Jam". Filem ini tiada suara dan tiada kesan bunyi, jadi muzik yang bercerita: 100 ketukan seminit, dan setiap babak bertukar tepat
pada ketukan. Masa di sini dikira dalam ketukan sejak filem bermula.

Tiga benda mengikatnya. Tik-tok jam dinding pada hujung jari. Dua bunyi untuk dua pilihan: A ialah loceng kecil dan petikan, B ialah piano.
Dan empat nota keluarga, G C D E, yang pada mulanya hanya tiga: G C D, macam soalan. Nota keempat baru datang apabila ada sesuatu yang siap:
telefon pertama menyala (32), "Aku boleh baiki" (62), dua tangan bertemu (72), A memilih semula (79), "Belum terlambat" (83).
Soalan terakhir berhenti pada D lagi. Nota yang tinggal itu milik penonton, dan filem boleh bermula semula dari situ."""
from cues import *
from story import BEAT as K


class Beats:
    """Score yang mengira dalam ketukan, bukan saat."""
    def __init__(self, s):
        self.s = s

    def note(self, inst, b, d, p, v, loose=.005):
        self.s.note(inst, b * K, d * K, p, v, loose)

    def chord(self, inst, b, d, names, v, roll=0.0):
        self.s.chord(inst, b * K, d * K, names, v, roll)

    def line(self, inst, b, text, v, legato=1.02, shape=0.0):
        for i in (inst if isinstance(inst, tuple) else (inst,)):
            self.s.line(i, b * K, K, text, v, legato, shape)

    def arp(self, inst, b, d, names, v, n, ring=1.6):
        self.s.arp(inst, b * K, d * K, names, v, n, ring)

    def swell(self, inst, *pts):
        self.s.swell(inst, *((b * K, v) for b, v in pts))

    def pedal(self, a, b):
        self.s.pedal(a * K, b * K)

    def run(self, inst, a, b, names, v0, v1, ring=3.0):
        """Satu deret nota dari a ke b, makin kuat atau makin lembut."""
        ps = names.split()
        for i, p in enumerate(ps):
            self.note(inst, a + (b - a) * i / len(ps), (b - a) / len(ps) * ring, p, v0 + (v1 - v0) * i / max(1, len(ps) - 1))

    def tick(self, a, b, hi="G5", lo="E5", v=50, inst=("pz", "hp"), step=.5):
        """Tik-tok: dua nota berselang-seli."""
        n = round((b - a) / step)
        for i in range(n):
            for k in inst:
                self.note(k, a + i * step, step * .6, lo if i % 2 else hi, v + (5 if i % 2 == 0 else -4), .003)

    def motif(self, inst, times, v=66, at=5, ring=1.0, last=2.0):
        """G C D E pada ketukan yang diberi; tiga masa = soalan, empat masa = jawapan. at = oktaf nota G."""
        for i, (b, p) in enumerate(zip(times, ("G", "C", "D", "E"))):
            d = last if i == len(times) - 1 else max(ring, times[i + 1] - b)
            for k in (inst if isinstance(inst, tuple) else (inst,)):
                self.note(k, b, d, p + str(at if i == 0 else at + 1), v + 3 * i, .003)


def satu_malam(m):
    """0-16: dua skrin yang sama (0), dua jari. A menekan (9) dan loceng kecil ketawa. B menekan (12) dan piano menjawab."""
    m.swell("st", (0, 78), (4, 64), (9, 60), (12, 74), (16, 92))
    m.chord("pf", 0, 2, "C3 G3 C4 E4", 62)
    m.chord("hp", 0, 2, "C4 G4 C5 E5 G5", 66, .03)
    m.chord("st", 0, 4, "C3 G3 E4", 46)
    m.motif(("mb", "gl"), (0, .5, 1), 62, 5, last=2.4)                    # soalan
    m.chord("pz", 1.5, .5, "C4 G4 D5", 74)                                # "TELEFON SAMA. HIDUP BERBEZA."
    m.chord("pf", 1.5, 2, "G3 D4 G4", 58)
    m.tick(2, 6)
    m.note("pz", 2, .5, "C3", 72)
    m.note("pz", 3, .5, "G2", 68)
    m.chord("st", 4, 2, "A2 E3 C4", 44)
    m.note("pz", 4, .5, "A2", 72)
    m.motif("pf", (4, 4.5, 5), 56, 4, last=1.1)                           # soalan yang sama, sekarang piano
    m.run("hp", 5.25, 6, "A3 C4 E4 A4 C5 E5", 40, 58)
    # dua skrin
    m.chord("st", 6, 3, "F3 A3 C4", 42)
    m.tick(6, 9, "A5", "F5", 56)
    for b, p in ((6, "F2"), (7, "C3"), (8, "F2"), (8.5, "G2")):
        m.note("pz", b, .5, p, 78)
        m.note("pf", b, .5, p, 52)
    for b in (6.5, 7.5):
        m.chord("pf", b, .4, "A3 C4 F4", 48)
    m.run("gl", 9, 9.5, "C6 E6 G6 C7", 62, 70, 2)                         # A menekan: kucing ketawa
    for b, lo, h in ((9, "C3", "E4 G4"), (10, "G2", "E4 G4"), (11, "C3", "E4 G4")):
        m.note("pz", b, .4, lo, 82)
        m.note("cb", b, .5, lo, 54)
        m.chord("pz", b + .5, .3, h, 72)
        m.chord("pf", b + .5, .3, h, 46)
    m.line(("mb", "gl"), 9.5, "G6:.25 E6:.25 G6:.5 E6:.25 C6:.25 E6:.5", 64, 1.1)
    m.chord("st", 9, 3, "C3 G3 C4", 36)
    m.chord("pf", 12, 2, "F2 C3 A3 C4", 66)                               # B menekan
    m.note("vc", 12, 2, "F2", 62)
    m.chord("st", 12, 2, "F3 A3 C4", 50)
    m.motif("pf", (12.5, 13, 13.5), 62, 4, last=1.6)
    m.tick(12, 14, "A5", "F5", 36, ("pz",))
    m.chord("pf", 14, 2, "G2 D3 G3 B3", 58)
    m.note("vc", 14, 2, "G2", 62)
    m.chord("st", 14, 2, "G3 B3 D4", 52)
    m.tick(14, 16, "B5", "G5", 42, ("pz",))
    m.run("hp", 15, 16, "G3 B3 D4 G4 B4 D5 G5 B5", 42, 66)


def malam_demi_malam(m):
    """16-28: satu malam setiap ketukan, loceng untuk A dan piano untuk B (16). Malam 100: seronok (20), litar pintas (22), cuba lagi (25.5)."""
    m.swell("st", (16, 70), (20, 112), (22, 90), (22.1, 118), (23.2, 60), (24, 62), (25.5, 66), (28, 104))
    rows = ((16, "C3", "C4 E4 G4", "gl", "E6 G6 C7"), (17, "B2", "B3 D4 G4", "pf", "G4 D5 G5"), (18, "A2", "A3 C4 E4", "gl", "C6 E6 A6"), (19, "G2", "G3 B3 D4", "pf", "D4 G4 B4 D5"))
    for b, lo, h, who, top in rows:
        m.note("cb", b, .8, lo, 60)
        m.note("pf", b, .9, lo, 62)
        m.note("ti", b, .5, lo, 40 + 4 * (b - 16))
        for i in range(4):
            m.chord("st", b + i * .25, .16, h, 50 + 3 * (b - 16) + (8 if i == 0 else 0))
        m.run(who, b, b + .5, top, 64, 72, 1.8)
        m.tick(b, b + 1, "G5" if b != 18 else "A5", "E5" if b in (16, 18) else "D5", 52, ("pz",), .25)
    # malam 100
    for b, lo in ((20, "C3"), (21, "G2")):
        m.note("pz", b, .4, lo, 80)
        m.note("cb", b, .5, lo, 58)
        m.chord("pz", b + .5, .3, "E4 G4 C5", 68)
    m.chord("st", 20, 2, "C3 G3 C4 E4", 46)
    m.line(("mb", "gl"), 20, "G6:.5 E6:.5 C6:.25 E6:.25 G6:.5", 64, 1.1)
    m.chord("pf", 20, 1.9, "C3 E4 G4 C5", 60)
    for i in "pf", "st", "pz":                                            # litar pintas
        m.chord(i, 22, .45, "F#3 A3 C4 D#4", 72)
    m.note("ti", 22, .6, "F#2", 58)
    m.run("fl", 22, 22.4, "F#5 A5 C6 D#6", 66, 76, 1.2)
    for i, p in enumerate(("D#5", "D5", "C#5", "C5", "B4", "A#4")):       # dan ketawanya sendiri jatuh tangga
        m.note("pz", 22.6 + i * .22, .3, p, 72 - 4 * i, .003)
    m.chord("pf", 24, 1.5, "A2 E3 C4", 48)
    m.chord("st", 24, 1.5, "A2 E3 A3 C4", 42)
    m.line("vc", 24, "E3:.5 D3:.5 C3:.5", 58, 1.05)
    m.chord("pf", 25.5, 2.5, "G2 D3 G3", 58)                              # cuba lagi
    m.chord("st", 25.5, 1.1, "G2 D3 G3 C4", 50)
    m.chord("st", 26.5, 1.5, "G2 D3 G3 B3", 50)
    m.motif("pf", (25.5, 26, 26.5), 64, 4, ring=.5, last=1.5)
    m.tick(26.5, 28, "D5", "B4", 46, ("pz",))
    m.note("cb", 25.5, 2.4, "G2", 54)
    m.run("hp", 27, 28, "G3 B3 D4 G4 B4 D5", 44, 60)


def setahun(m):
    """28-40: jam yang mengheret kakinya dan seruling yang menguap (A). Skru terakhir (31), dan nota keempat datang bersama cahaya (32). RM50 (36)."""
    m.swell("st", (28, 56), (30.5, 58), (31.8, 84), (32, 112), (34, 92), (36, 108), (38, 98), (39.9, 60))
    m.swell("vs", (32, 96), (34, 88), (36, 110), (38, 100), (39.9, 66))
    m.tick(28, 31, "F5", "D5", 44, ("pz",), 1)                            # tik-tok dua kali lebih perlahan
    m.chord("pf", 28, 2.8, "D2 A2 F3 C4", 44)
    m.chord("st", 28, 2.95, "D3 A3 C4", 38)
    m.line("fl", 28.5, "A4:.5 C5:.5 D5:1 C5:.25 A4:.25", 56, 1.04, 6)     # menguap: naik, lama di atas, jatuh
    m.chord("st", 31, 1, "G2 D3 G3 B3", 46)
    m.note("pz", 31, .5, "G2", 62)
    m.tick(31, 32, "D5", "B4", 46, ("pz",), .25)
    m.motif(("pf", "mb"), (31, 31.34, 31.67, 32), 62, 5, ring=.34, last=2)
    # telefon pertama yang hidup semula
    m.pedal(32, 34)
    m.chord("pf", 32, 2, "C2 C3 G3 E4", 70)
    m.run("hp", 32, 33, "C4 E4 G4 C5 E5 G5 C6 E6", 72, 56)
    m.run("gl", 32, 32.5, "E6 G6 C7", 62, 56, 3)
    m.chord("st", 32, 2, "C3 G3 C4 E4", 54)
    m.note("cb", 32, 2, "C2", 58)
    m.line("vs", 32, "E5:2 C5:.5 D5:.5 E5:1 A5:1.5 G5:.5 G5:1 D5:.5 B4:.48", 62, 1.02, 6)
    for b, lo, br, h in ((34, "A2", "A2 E3 C4 E4", "A3 C4 E4"), (36, "F2", "F2 C3 A3 C4", "F3 A3 C4"), (38, "G2", "G2 D3 B3 D4", "G3 B3 D4")):
        m.pedal(b, b + 2)
        m.arp("pf", b, 2, br, 56, 8)
        m.chord("st", b, 2, h, 50)
        m.note("cb", b, 1.95, lo, 54)
        m.note("pz", b, .5, lo, 64)
        m.note("pz", b + 1, .5, lo, 58)
    m.tick(33, 36, "G5", "E5", 38, ("pz",))
    m.run("mb", 36.5, 37, "C6 F6 A6", 62, 70, 3)                          # RM50 berpindah tangan
    m.run("gl", 36.5, 37, "F6 A6 C7", 50, 56, 3)


def tiga_tahun(m):
    """40-52: seruling yang sama menguap lagi (A, masih sama). Lagu keluarga pada tangga yang baharu, dengan hon: kedai sendiri (42.5).
    Seribu sembilan puluh lima jam berdetik (46), dan telefon A padam (49)."""
    m.swell("st", (40, 44), (42.2, 46), (42.6, 84), (44, 104), (46, 92), (48, 70), (49, 34), (50, 50), (52, 84))
    m.swell("vs", (42.5, 84), (44, 104), (46, 78), (46.1, 0))
    m.swell("hn", (42.5, 74), (44, 98), (46, 70), (46.3, 0))
    m.chord("pf", 40, 2.4, "A1 E2 A2 C3", 46)
    m.chord("st", 40, 2.4, "A2 E3 A3", 38)
    m.line("fl", 40.25, "E4:.5 G4:.5 A4:.75 G4:.25 E4:.25", 56, 1.0, 6)
    # kedai
    for b, d, br, h, hn in ((42.5, 1.5, "F2 C3 F3 A3 C4 F4", "F3 A3 C4", "F3 C4"), (44, 1, "E2 C3 G3 C4", "G3 C4 E4", "E3 C4"), (45, 1, "F2 C3 A3 C4", "F3 A3 C4", "F3 C4")):
        m.pedal(b, b + d)
        m.arp("pf", b, d, br, 62, round(d * 4))
        m.chord("st", b, d, h, 54)
        m.chord("hn", b, d, hn, 52)
        m.note("cb", b, d * .96, br.split()[0], 56)
        m.note("pz", b, .5, br.split()[0], 70)
    m.line(("vs", "hn"), 42.5, "C5:.5 F5:.5 G5:.5 A5:1 G5:.5 A5:.5", 64, 1.02, 5)
    m.line("gl", 42.5, "C6:.5 F6:.5 G6:.5 A6:1", 50, 1.3)
    # 3 tahun = 1,095 jam
    m.note("pf", 46, 2.9, "G2", 60)
    m.note("cb", 46, 2.9, "G2", 52)
    m.chord("st", 46, 1.5, "G3 C4 D4", 46)
    m.chord("st", 47.5, 1.5, "G3 B3 D4", 44)
    m.chord("pf", 46, 1.4, "D4 G4 C5", 56)
    m.tick(46, 48, "G5", "D5", 62, ("pz", "hp"), .25)
    m.tick(46, 48, "G6", "D6", 44, ("gl",), .5)
    for b, p, v in ((48, "G5", 54), (48.25, "D5", 46), (48.75, "G5", 44), (49, "D5", 38)):   # jam itu tersangkut
        m.note("hp", b, .5, p, v, .003)
    for i, p in enumerate(("E5", "C5", "A4", "F4")):                      # padam
        m.note("mb", 49.05 + .22 * i, .8, p, 58 - 5 * i, .003)
    m.chord("st", 49.1, 1.9, "D3 F3 A3", 40)
    m.note("vc", 49.1, 1.9, "D2", 58)
    m.chord("pf", 49.1, 1.8, "D2 A2 F3", 42)
    for b in (50, 50.34, 50.68):                                          # diketuk, tidak jawab
        m.note("pz", b, .2, "D4", 58, .003)
    m.chord("st", 51, 1, "E3 G#3 B3", 48)
    m.chord("tr", 51, 1, "E3 G#3 B3", 50)
    m.note("vc", 51, 1, "E2", 62)
    m.swell("tr", (51, 30), (52, 96))


def jatuh(m):
    """52-56: jatuh, kena garisan (53), dan garisan itu makin tegang sampai putus. Kemudian tiada apa-apa."""
    m.run("hp", 52, 53, "E6 C6 A5 F5 E5 C5 A4 F4 E4 C4 A3 E3", 66, 80, 1.4)
    m.run("vs", 52, 53, "E5 C5 A4 E4", 64, 70, 1.0)
    m.chord("pf", 53, 2.9, "A0 A1 E2 A2", 76)
    m.note("ti", 53, 1.2, "A2", 68)
    m.chord("st", 53, .5, "A2 E3 A3 C4", 74)
    m.note("cb", 53, 3, "A1", 64)
    m.swell("cb", (53, 110), (54, 80), (55.95, 124), (56, 0))
    m.swell("tr", (53, 76), (53.6, 48), (55.94, 126), (55.99, 0), (60, 0))
    m.swell("st", (53, 120), (53.5, 70), (55.94, 122), (55.99, 0), (57.4, 0))
    m.swell("vs", (52, 90), (53, 84), (55.94, 124), (55.99, 0), (57.4, 0))
    for i, h in enumerate(("A3 C4 E4", "A#3 C#4 E4", "B3 D4 F4", "C4 D#4 F#4", "D4 F4 G#4", "D4 F4 B4")):
        m.chord("tr", 53.1 + i * .48, .48, h, 54 + 5 * i)
    for i, p in enumerate("A4 A#4 B4 C5 C#5 D5 D#5 E5 F5 F#5 G5 G#5".split()):
        m.note("vs", 53.1 + i * .241, .24, p, 52 + 4 * i, .002)
    for i in range(12):
        m.note("ti", 54.5 + i * .122, .12, "E2", 28 + 3 * i, .002)


def sambut(m):
    """56-64: satu nota tinggi yang tidak putus, E. Telefon jatuh perlahan; tangan B menyambutnya (57.5), dan baru kita dengar E itu nota rumah.
    Piano seorang diri: "Aku boleh baiki" (60.5)."""
    m.swell("vn", (56, 40), (56.6, 92), (59, 84), (60.4, 30), (60.5, 0), (64, 0))
    m.note("vn", 56, 4.4, "E6", 52)
    m.chord("hp", 56, 1, "E5 B5 E6", 60)                                  # garisan putus
    for b, p in ((56.4, "B5"), (56.78, "G5"), (57.14, "E5")):
        m.note("ce", b, 1.0, p, 54, .003)
    m.pedal(57.5, 59)
    m.chord("pf", 57.5, 1.5, "C2 G2 C3 G3", 54)
    m.chord("hp", 57.5, 1.5, "C4 G4 C5 E5", 60, .05)
    m.swell("st", (57.45, 0), (57.9, 74), (59, 78), (62, 86), (64, 78))
    m.chord("st", 57.5, 1.5, "C3 G3 E4", 48)
    m.note("vc", 57.5, 1.5, "C3", 52)
    m.pedal(59, 60)
    m.chord("pf", 59, 1, "A1 E2 C3", 46)
    m.chord("st", 59, 1, "A2 E3 C4", 44)
    m.line("pf", 59, "A4:.5 G4:.5", 52, 1.1)
    m.pedal(60, 62)
    m.arp("pf", 60, 2, "F2 C3 F3 A3", 46, 4)
    m.chord("st", 60, 2, "F3 A3 C4", 44)
    m.motif(("pf", "mb"), (60.5, 61, 61.5, 62), 66, 4, last=2)
    m.pedal(62, 64)
    m.arp("pf", 62, 2, "E2 C3 G3 C4", 48, 4)
    m.chord("st", 62, 2, "G3 C4", 46)
    m.note("vc", 62, 2, "E3", 54)


def baiki(m):
    """64-76: tangan yang tahu kerjanya, tik-tok yang yakin (64), kaca disapu (65.5), menyala (67). Kemudian naik (68) sampai dua tangan bertemu (72)."""
    m.swell("st", (64, 74), (67, 92), (68, 74), (71.9, 122), (72.2, 126), (74, 112), (76, 74))
    m.swell("vs", (68, 66), (71.9, 120), (72.2, 126), (74, 112), (75.9, 60), (76.1, 0))
    m.swell("hn", (70, 60), (71.9, 112), (72.2, 122), (75.9, 60), (76.1, 0))
    m.chord("st", 64, 1.5, "D3 F3 A3", 46)
    m.chord("st", 65.5, 1.5, "D3 G3 C4", 48)
    for b, lo in ((64, "D3"), (65, "A2"), (65.5, "G2"), (66, "D3"), (66.5, "G2")):
        m.note("pz", b, .4, lo, 74)
    m.note("cb", 64, 1.45, "D2", 52)
    m.note("cb", 65.5, 1.45, "G2", 52)
    m.line("pf", 64, "D5:.25 F5:.25 A5:.25 F5:.25 D5:.25 F5:.25 G5:.5 F5:.25 D5:.25 C5:.25 D5:.25", 60, .9)
    m.tick(64, 67, "A5", "D5", 44, ("pz",))
    m.run("hp", 65.5, 66.4, "G3 C4 D4 G4 C5 D5 G5 C6", 46, 66)
    m.chord("pf", 67, 1, "C3 G3 E4 G4 C5", 66)
    m.chord("st", 67, 1, "C3 G3 C4 E4", 52)
    m.run("gl", 67, 67.5, "C6 E6 G6 C7", 64, 72, 2.4)                     # loceng A, pada telefon yang B hidupkan
    m.note("pz", 67, .4, "C3", 76)
    for b, lo, br, h in ((68, "A2", "A2 E3 A3 C4", "A3 C4 E4"), (69, "G2", "G2 E3 G3 C4", "G3 C4 E4"), (70, "F2", "F2 C3 F3 A3", "F3 A3 C4"), (71, "G2", "G2 D3 G3 D4", "G3 D4 G4")):
        m.pedal(b, b + 1)
        m.arp("pf", b, 1, br, 52 + 4 * (b - 68), 4)
        m.chord("st", b, 1, h, 48 + 4 * (b - 68))
        m.note("cb", b, .95, lo, 50 + 4 * (b - 68))
        m.note("pz", b, .4, lo, 66 + 3 * (b - 68))
    m.line("vs", 68, "C5:1 E5:1 A5:.5", 56, 1.02)
    m.motif(("vs", "hn", "pf"), (70.5, 71, 71.5), 66, 4, ring=.5, last=.5)
    m.run("hp", 71, 72, "G3 C4 D4 G4 B4 D5 G5 B5", 50, 74, 2)
    for i in range(8):
        m.note("ti", 71 + i * .125, .12, "G2", 30 + 4 * i, .002)
    # dua tangan bertemu
    m.note("ti", 72, 1.6, "C3", 68)
    m.chord("pf", 72, 2, "C2 G2 C3 G3 C4 E4", 74)
    m.chord("st", 72, 2, "C3 G3 C4 E4 G4", 66)
    m.chord("hn", 72, 2, "G3 C4 E4", 68)
    m.note("cb", 72, 2, "C2", 70)
    m.run("hp", 72, 73, "C4 E4 G4 C5 E5 G5 C6 E6", 80, 62)
    m.line(("vs", "gl"), 72, "E5:1 G5:.5 E5:.5 D5:.5 E5:.5 C5:1", 74, 1.02)
    m.line("vn", 72, "E6:1 G6:.5 E6:.5 D6:.5 E6:.5 C6:1", 66, 1.02)
    for b, d, lo, br, h in ((74, 1, "B2", "B2 G3 B3 D4", "G3 B3 D4"), (75, 1, "A2", "A2 E3 A3 C4", "A3 C4 E4")):
        m.pedal(b, b + d)
        m.arp("pf", b, d, br, 60, 4)
        m.chord("st", b, d, h, 56)
        m.chord("hn", b, d, " ".join(h.split()[:2]), 54)
        m.note("cb", b, d, lo, 58)
    m.pedal(72, 74)


def semula(m, end):
    """76-89.5: malam pertama sekali lagi, tik-tok yang sama (76). Jari itu beralih (77.5), dan nota keempat ialah pilihannya (79): loceng dan piano
    bersama. Belum terlambat (83). Soalan terakhir, tiga nota (84)."""
    m.swell("st", (76, 50), (77.5, 54), (78.9, 84), (79, 104), (82, 96), (83, 116), (84, 96), (86, 88), (87.5, 60), (end - .2, 0))
    m.chord("st", 76, 1.5, "F3 A3 C4", 40)
    m.note("pf", 76, 1.5, "F2", 48)
    m.run("hp", 76.1, 76.85, "F4 A4 C5 F5 A5 C6", 46, 62, 2)              # garisan itu bercantum
    m.tick(77, 79, "A5", "F5", 48)
    m.note("pz", 76, .5, "F2", 62)
    m.note("pz", 77, .5, "C3", 58)
    m.chord("st", 77.5, 1.05, "G2 D3 G3 C4", 46)
    m.chord("st", 78.5, .5, "G2 D3 G3 B3", 48)
    m.note("pz", 77.5, .5, "G2", 62)
    m.note("pf", 77.5, 1.5, "G2", 50)
    m.motif("pf", (77.5, 78, 78.5, 79), 60, 4, ring=.5, last=1)
    m.chord("pf", 79, 1, "C3 G3 C4", 68)
    m.run("gl", 79, 79.5, "C6 E6 G6 C7", 62, 72, 2)
    m.run("hp", 79, 79.75, "C4 E4 G4 C5 E5 G5", 70, 60)
    for b, lo, h in ((79, "C3", "E4 G4 C5"), (80, "A2", "E4 A4 C5"), (81, "F2", "F4 A4 C5")):       # lompat gembira
        m.note("pz", b, .4, lo, 78)
        m.note("cb", b, .8, lo, 54)
        m.chord("pz", b + .5, .3, h, 64)
        m.chord("st", b, 1, {"C3": "C3 G3 E4", "A2": "A2 E3 C4", "F2": "F2 C3 A3"}[lo], 52)
    m.line(("mb", "pf"), 79.5, "G5:.25 E5:.25 C5:.5 E5:.5 A5:.25 G5:.25 F5:.5 A5:.25", 62, 1.1)
    m.line("gl", 79.5, "G6:.25 E6:.25 C6:.5 E6:.5 A6:.25 G6:.25 F6:.5 A6:.25", 50, 1.1)
    # belum terlambat
    m.pedal(82, 83)
    m.chord("pf", 82, 1, "G2 D3 G3 B3", 58)
    m.chord("st", 82, 1, "G2 D3 G3 B3", 52)
    m.note("cb", 82, 1, "G2", 52)
    m.motif(("pf", "mb", "vs"), (82, 82.34, 82.67, 83), 62, 5, ring=.34, last=1)
    m.swell("vs", (82, 70), (83, 110), (84, 74), (84.2, 0))
    m.pedal(83, 84)
    m.chord("pf", 83, 1, "C2 C3 G3 E4", 68)
    m.chord("st", 83, 1, "C3 G3 C4 E4", 56)
    m.chord("hn", 83, 1, "G3 C4", 50)
    m.swell("hn", (83, 96), (84, 60), (84.2, 0))
    m.note("cb", 83, 1, "C2", 58)
    m.run("hp", 83, 83.8, "C4 E4 G4 C5 E5 G5", 66, 54)
    # malam ni, kau A atau B?
    m.pedal(84, 86)
    m.chord("pf", 84, 2, "F2 C3 F3 A3", 54)
    m.chord("st", 84, 2, "F3 A3 C4", 46)
    m.note("cb", 84, 2, "F2", 50)
    m.motif(("mb", "gl", "pf"), (84, 84.5, 85), 64, 5, last=3.4)
    m.tick(85.5, 86, "A5", "F5", 38)
    m.pedal(86, end)
    m.chord("pf", 86, end - 86, "C2 G2 C3 G3 E4", 54)
    m.chord("hp", 86, 3, "C4 G4 C5 D5 G5", 58, .06)
    m.chord("st", 86, end - 86, "C3 G3 E4", 46)
    m.note("cb", 86, end - 86, "C2", 48)
    m.tick(86.5, 88.5, "G5", "E5", 34, ("pz", "hp"))


def compose(tl):
    s = Score()
    m = Beats(s)
    satu_malam(m)
    malam_demi_malam(m)
    setahun(m)
    tiga_tahun(m)
    jatuh(m)
    sambut(m)
    baiki(m)
    semula(m, tl.total / K)
    return s


def level(tl):
    """Tiada suara yang perlu diberi ruang, jadi rata sahaja."""
    return [(0, 0), (tl.total, 0)]
