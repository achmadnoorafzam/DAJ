"""Muzik "RM5 Sehari": waltz yang perlahan, tiga ketukan satu bar, 90 ketukan seminit. Setiap babak bermula pada bar baharu. Masa di sini dikira dalam ketukan
sejak filem bermula. Tiada suara dan tiada kesan bunyi, jadi muzik yang bercerita, dengan sesedikit mungkin: piano, string yang lembut, dan dua bunyi kecil.

Kotak muzik ialah tin. Celesta ialah air manis: terus sedap, kemudian sentiasa jatuh.
Empat nota siri ini, G C D E, pada mulanya hanya tiga: G C D, macam soalan. Nota keempat datang apabila duit masuk ke dalam tin (15), apabila motor hidup (49), apabila
tin itu sampai kepada A (57), dan apabila A sendiri yang memasukkan RM5 (69). Yang terakhir berbunyi sama seperti yang pertama, kerana pilihannya sama.
Di hujung sekali tinggal tiga nota lagi: soalan untuk penonton, dan filem boleh bermula semula dari situ."""
from cues import *
from story import BEAT


def soalan(m):
    """0-6: dua gambar yang sama. Tiga nota, dua kali."""
    m.swell("st", (0, 66), (3, 84), (6, 80))
    m.pedal(0, 3, 6)
    m.chord("pf", 0, 3, "C3 G3", 54)
    m.motif("pf", (0, 1, 2), 62, 4, last=1.3)
    m.motif("mb", (0, 1, 2), 46, 5, last=2.4)
    m.chord("st", 0, 3.05, "C3 G3 D4", 46)
    m.chord("pf", 3, 3, "F2 C3 A3", 50)
    m.motif("pf", (3, 4, 5), 58, 4, last=1.2)
    m.chord("st", 3, 3.05, "F3 A3 C4", 46)


def pilihan(m):
    """6-18: A dan air manisnya, petikan dan celesta (6). B seorang diri dengan piano, soalan yang sama (12). Jawapannya: RM5 masuk ke dalam tin (15)."""
    m.swell("st", (6, 86), (9, 88), (12, 72), (14.5, 88), (15, 102), (18, 80))
    for b, lo, h in ((6, "C3", "E4 G4"), (9, "F2", "A3 C4")):
        m.note("pz", b, .5, lo, 66)
        m.note("pf", b, 1, lo, 44)
        for i in (1, 2):
            m.chord("pz", b + i, .4, h, 58 - 3 * i)
            m.chord("pf", b + i, .6, h, 46 - 2 * i)
    m.chord("st", 6, 3.05, "C3 G3 E4", 46)
    m.chord("st", 9, 3.05, "F3 A3 C4", 46)
    m.line("ce", 7, "G5:.5 E6:1.5", 60, 1.1)
    m.line("ce", 9, "D6:.5 C6:1 A5:.75 G5:.75", 58, 1.1)
    # B
    m.pedal(12, 15, 18)
    m.chord("pf", 12, 3, "G2 D3", 50)
    m.motif("pf", (12, 13, 14), 58, 4, last=1)
    m.chord("st", 12, 2, "G2 D3 G3 C4", 46)
    m.chord("st", 14, 1, "G2 D3 G3 B3", 48)
    m.chord("pf", 15, 3, "C3 G3 C4", 58)
    m.note("pf", 15, 3, "E5", 68)
    m.note("mb", 15, 3, "E6", 72, .002)
    m.note("gl", 15, 3, "G6", 46, .002)
    m.chord("st", 15, 3, "C3 G3 C4 E4", 48)
    m.note("pf", 17, 1, "G4", 46)


def hari_demi_hari(m):
    """18-24: satu nota setiap ketukan. Kotak muzik naik (duit di dalam tin), celesta turun (air di dalam cawan), dan bas membuka ruang di bawah mereka."""
    m.swell("st", (18, 72), (23.5, 106), (24, 100))
    rows = (("C3", "G3 C4 E4", "C5", "C6"), ("B2", "G3 B3 D4", "D5", "B5"), ("A2", "A3 C4 E4", "E5", "A5"),
            ("F2", "A3 C4 F4", "F5", "A5"), ("E2", "G3 C4 E4", "G5", "G5"), ("D2", "A3 D4 F4", "A5", "F5"))
    m.pedal(*range(18, 25))
    for i, (lo, h, naik, turun) in enumerate(rows):
        b, v = 18 + i, 3 * i
        m.note("pf", b, 1, lo, 52 + v)
        m.note("pz", b, .5, lo, 56 + v)
        m.chord("st", b, 1, h, 42 + v)
        m.arp("pf", b, 1, h, 40 + v, 3, 1.4)
        m.note("mb", b, .96, naik, 66 + v, .003)
        m.note("ce", b + .5, .46, turun, 54 - i, .003)


def setahun(m):
    """24-33: RM1,825, satu kord yang menunggu (24). Habis: celesta yang sama, dalam minor, sampai titik terakhir (27). Masih ada: pulang ke C (30)."""
    m.swell("st", (24, 98), (27, 80), (29.5, 74), (30, 90), (31.5, 98), (33, 80))
    m.pedal(24, 26, 27, 30, 33)
    m.chord("pf", 24, 2, "G2 D3 G3 C4", 60)
    m.chord("pf", 26, 1, "G2 D3 B3", 46)
    m.note("pf", 24, 3, "D5", 60)
    m.note("mb", 24, 3, "D6", 58, .002)
    m.chord("st", 24, 2, "G2 D3 G3 C4", 46)
    m.chord("st", 26, 1, "G2 D3 G3 B3", 42)
    m.chord("pf", 27, 3, "A2 E3", 50)
    m.chord("st", 27, 3, "A2 E3 C4", 46)
    m.line("ce", 27.5, "E5:.5 C5:.75 A4:1.2", 60, 1.1)
    m.chord("pf", 30, 3, "C3 G3 C4", 56)
    m.chord("st", 30, 3, "C3 G3 C4 E4", 46)
    m.note("vc", 30, 3, "C3", 44)
    m.line(("pf", "mb"), 30, "G5:.5 C6:.5 E6:2", 60, 1.2)


def rosak(m):
    """33-45: satu nota rendah (33), dan soalan yang sama dalam minor (36). Poket A kosong: tiada jawapan, hanya turun (39), sampai E yang keras (44)."""
    m.swell("st", (33, 84), (36, 74), (39, 84), (42, 80), (44.8, 90))
    m.pedal(33, 36, 39, 42, 44, 45)
    m.chord("pf", 33, 3, "D2 A2", 58)
    m.chord("st", 33, 3, "D3 F3 A3", 42)
    m.note("vc", 33, 3, "D2", 50)
    m.note("pf", 34, 2, "F4", 46)
    m.chord("pf", 36, 3, "E2 B2", 50)
    m.chord("st", 36, 3, "E3 A3 B3", 44)
    m.line("pf", 36, "E4:1 A4:1 B4:1", 54)
    m.chord("pf", 39, 3, "A2 E3", 50)
    m.chord("st", 39, 3, "A2 E3 A3 C4", 47)
    m.line("pf", 39, "C5:2 A4:1", 58)
    m.chord("pf", 42, 2, "F2 C3", 48)
    m.chord("st", 42, 2, "F3 A3 C4", 46)
    m.line("pf", 42, "A4:1 G4:1", 52)
    m.chord("st", 44, 1, "E3 G#3 B3", 40)
    m.chord("pf", 44, 1, "E2 B2 E4", 48)


def tunai(m):
    """45-51: B membuka tin, dan kotak muzik terbuka bersamanya (46). Empat nota cepat; yang keempat ialah lampu motor (49)."""
    m.swell("st", (45, 84), (47.5, 92), (49, 110), (51, 84))
    m.pedal(45, 47.5, 48, 49, 51)
    m.chord("pf", 45, 2.5, "F2 C3 A3", 54)
    m.chord("st", 45, 3, "F3 A3 C4", 44)
    m.line("mb", 45.8, "A4:.3 C5:.3 F5:.3 A5:1.4", 62, 1.4)
    m.chord("st", 48, .5, "G3 C4 D4", 46)
    m.chord("st", 48.5, .5, "G3 B3 D4", 46)
    m.chord("pf", 48, 1, "G2 D3", 52)
    m.motif("pf", (47.5, 48, 48.5, 49), 60, 4, ring=.5, last=2)
    m.chord("pf", 49, 2, "C3 G3 C4", 60)
    m.chord("st", 49, 2, "C3 G3 C4 E4", 52)
    m.note("mb", 49, 2, "E6", 68, .002)
    m.note("gl", 49, 2, "G6", 46, .002)
    m.note("pz", 49, .5, "C3", 62)


def hulur(m):
    """51-63: piano seorang diri di sebelah A (51). Empat nota yang sama, tetapi panjang: G garisan terbuka (53), C tin di atas garisan (54), D tangan A (55.5), E tin itu
    sampai (57). Di situ baru semua string bernyanyi. "Mula dengan RM5." (58.8)"""
    m.swell("st", (51, 70), (53, 74), (56.6, 106), (57, 114), (60, 100), (63, 72))
    m.swell("vs", (53, 40), (56.6, 108), (57.2, 118), (60, 104), (62.8, 50), (63.1, 0))
    m.pedal(51, 54, 55.5, 57, 58.5, 60, 61.5, 63)
    m.chord("pf", 51, 3, "A2 E3", 44)
    m.chord("st", 51, 3, "A2 E3 C4", 42)
    m.line("pf", 51, "E5:1 C5:1", 50)
    m.motif(("vs", "pf"), (53, 54, 55.5, 57), 58, 4, last=2)
    m.chord("pf", 54, 1.5, "F2 C3 A3", 50)
    m.chord("st", 54, 1.5, "F2 C3 F3 A3", 46)
    m.chord("pf", 55.5, 1.5, "G2 D3 B3", 54)
    m.chord("st", 55.5, 1.5, "G2 D3 G3 B3", 52)
    m.note("mb", 57, 3, "E6", 66, .002)
    m.chord("st", 57, 1.5, "C3 G3 C4 E4", 58)
    m.chord("st", 58.5, 1.5, "B2 G3 B3 D4", 52)
    m.note("cb", 57, 1.5, "C2", 52)
    m.note("cb", 58.5, 1.5, "B1", 46)
    m.arp("pf", 57, 1.5, "C3 G3 C4", 54, 3, .96)
    m.arp("pf", 58.5, 1.5, "B2 G3 D4", 50, 3, .96)
    m.line("vc", 57, "C3:1.5 B2:1.5 A2:1.5 G2:1.5", 52)
    m.note("vs", 59, 1, "G5", 58)
    m.arp("pf", 60, 1.5, "A2 E3 C4", 48, 3, .96)
    m.chord("st", 60, 1.5, "A2 E3 A3 C4", 48)
    m.line(("vs", "pf"), 60, "E5:1 C5:.5", 56)
    m.chord("pf", 61.5, 1.5, "G2 D3 C4", 46)
    m.chord("st", 61.5, 1.5, "G2 D3 G3 C4", 42)
    m.line(("vs", "pf"), 61.5, "D5:1.5", 52)


def semula(m, end):
    """63-79: gambar pertama, tiga nota pertama (63). Soalan B (66), dan kali ini A yang menjawabnya (69). Belum terlambat (72). Soalan terakhir milik penonton (75)."""
    m.swell("st", (63, 72), (66, 74), (68.6, 90), (69, 106), (71, 100), (72, 106), (75, 92), (77, 92), (end - .7, 64), (end - .05, 0))
    m.swell("vs", (69, 88), (72, 100), (74.8, 64), (75.1, 0))
    m.pedal(63, 66, 69, 72, 75, 77, end)
    m.chord("pf", 63, 3, "C3 G3", 52)
    m.motif("pf", (63, 64, 65), 60, 4, last=1.3)
    m.motif("mb", (63, 64, 65), 46, 5, last=2.4)
    m.chord("st", 63, 3.05, "C3 G3 D4", 46)
    m.chord("pf", 66, 3, "G2 D3", 50)
    m.motif("pf", (66, 67, 68), 58, 4, last=1)
    m.chord("st", 66, 2, "G2 D3 G3 C4", 46)
    m.chord("st", 68, 1, "G2 D3 G3 B3", 48)
    m.chord("pf", 69, 3, "C3 G3 C4", 60)                                  # tin: bunyi yang sama seperti pilihan B
    m.note("pf", 69, 2, "E5", 68)
    m.note("mb", 69, 3, "E6", 72, .002)
    m.note("gl", 69, 3, "G6", 46, .002)
    m.chord("st", 69, 3, "C3 G3 C4 E4", 52)
    m.note("vc", 69, 3, "C3", 48)
    m.line("vs", 69, "E5:2 G5:1", 54)
    m.note("pf", 71, 1, "G5", 56)
    m.chord("pf", 72, 3, "F2 C3 A3", 58)
    m.chord("st", 72, 3, "F2 C3 F3 A3", 50)
    m.note("vc", 72, 3, "F2", 48)
    m.line(("vs", "pf"), 72, "A5:1.5 G5:.5 C5:1", 58)
    m.chord("pf", 75, 2, "G2 D3", 50)
    m.chord("st", 75, 2, "G2 D3 G3 C4", 46)
    m.motif(("pf", "mb"), (75, 76, 77), 58, 4, last=end - 77)
    m.chord("pf", 77, end - 77, "C2 G2 C3 G3", 52)
    m.chord("hp", 77, end - 77, "C4 G4 C5 D5 G5", 46, .09)
    m.chord("st", 77, end - 77, "C3 G3 D4", 48)


def compose(tl):
    s = Score()
    m = Beats(s, BEAT)
    soalan(m)
    pilihan(m)
    hari_demi_hari(m)
    setahun(m)
    rosak(m)
    tunai(m)
    hulur(m)
    semula(m, tl.total / BEAT)
    return s


def level(tl):
    """Tiada suara yang perlu diberi ruang, jadi rata sahaja."""
    return [(0, 0), (tl.total, 0)]
