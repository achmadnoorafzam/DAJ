"""What is heard besides voice and music. The desk is explained in engine/audio/foley.py, the sounds in engine/audio/sfx.py.

Rain is the third person in this film: it beats on him, it drums on the umbrella his daughter holds, it stops when Mira lets go, and comes back gently on the day there is room
for four. Blows are only low thuds under the thunder. The siren is made here."""
import importlib.util
import os
import numpy as np
import sfx as fx

_spec = importlib.util.spec_from_file_location("sound_four", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gelang_ditebus", "sound.py"))
empat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(empat)
tiga = empat.tiga
knock, slam, creak, handle, breath = tiga.knock, tiga.slam, tiga.creak, tiga.handle, tiga.breath


def siren_(d, near=((0, .2), (1, 1))):
    """A police siren that comes closer: a tone that swings between two heights, soft like through rain."""
    t = np.arange(int(d * fx.SR)) / fx.SR
    f = 760 + 230 * np.sin(2 * np.pi * .55 * t)
    ph = 2 * np.pi * np.cumsum(f) / fx.SR
    x = np.sin(ph) + .28 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
    return fx.fade(fx.nz(fx.lp(x, 2100) * np.interp(t / d, *zip(*near))), .35, .5)


def beep(seed=0):
    """The quiet monitor beside a hospital bed."""
    t = np.arange(int(.14 * fx.SR)) / fx.SR
    return fx.fade(np.sin(2 * np.pi * 880 * t), .01, .05)


def brake(d=.9):
    """Tyres on a wet road."""
    t = np.arange(int(d * fx.SR)) / fx.SR
    f = np.interp(t, [0, d], [1150, 820])
    x = np.sin(2 * np.pi * np.cumsum(f) / fx.SR + 2.2 * np.sin(2 * np.pi * 57 * t))
    n = fx.bp(fx.rs(5).normal(size=len(t)), 700, 3800)
    return fx.fade(fx.nz(.5 * x + 1.1 * fx.nz(n)) * np.interp(t, [0, d * .5, d], [.3, 1, .1]), .05, .2)


def effects(F):
    b, d, V = F.b, F.d, F.V
    bed, hit, total = F.bed, F.hit, F.tl.total
    W = lambda shot, line, word, n=1: b[shot] + V[shot].w(line, word, n)
    S_ = lambda shot, line: b[shot] + V[shot].s(line)
    E = lambda shot, line: b[shot] + V[shot].e(line)
    end = lambda shot: b[shot] + d[shot]

    def ting(t, g=-18, p=0.0):
        hit(fx.ring(2600, 1.7, 3), t, g, p, "hall", .45)
        hit(fx.sparkle(1.1, 8, 5), t + .04, g - 10, p, "hall", .5)

    def rain(t0, t1, g=-21, seed=1, under=False, fin=.12, fout=.2):
        bed("rain", t0, t1, g, fin, fout, seed=seed)
        if under:
            bed("patter", t0, t1, g - 4, fin, fout, seed=seed + 1)

    def rumah(t0, t1, seed, tik=True):
        bed("wind", t0, t1, -35, .2, .3, seed=seed, lo=110, hi=330)
        if tik:
            for k, q in enumerate(np.arange(t0 + .5, t1 - .3, 1.0)):
                hit(fx.tick(k % 2 == 0, k), q, -32, .5, "hall", .7)

    def wad(t0, t1, every=1.5):
        bed("wind", t0, t1, -36, .2, .3, seed=int(t0), lo=90, hi=260)
        for q in np.arange(t0 + .6, t1 - .2, every):
            hit(beep(), q, -36, -.5, "hall", .4)

    def thud(t, g=-12):
        """What one hears of a blow: cloth and a low knock, far under the rain."""
        hit(fx.boom(1.5, 52, 7), t, g, 0, "open", .3)
        hit(fx.cloth(31), t, g - 4)

    # 1 the hook ------------------------------------------------------------------------------------------------
    t1, t2 = W("rebah", "n01", "akhirnya") - .22, W("rebah", "n01", "melindungi") - .22
    rain(0, t1, -20, 1)
    rain(t1, b["title"], -17, 3)
    hit(fx.thunder(4.0, 3, .4), .05, -18)
    hit(fx.splash(.7, 5), t1 + .02, -15)
    hit(fx.thunder(3.6, 9, .7), t2 - .02, -14)
    rain(b["title"], b["jawapan"], -20, 8, True)
    hit(fx.heartbeat(45), E("rebah", "n01") + .10, -17)
    hit(fx.fwap(3, 1.0), b["title"] + .1, -16, 0, "open", .2)
    # 2 the night before, the recording ----------------------------------------------------------------------------
    ta, tp = W("jawapan", "n03", "Semalam") - .2, W("jawapan", "n03", "tapi") - .2
    rumah(b["jawapan"], ta, 10)
    rain(ta, tp, -24, 12)
    ting(W("jawapan", "n03", "Aku", 3) - .26 + .75, -21)
    rumah(tp, b["rakaman"], 14)
    hit(fx.cloth(4), b["dengar"] + .22, -25, -.2)                      # the bangle into her pocket, the telephone out of Sofea's
    hit(fx.cloth(44), b["dengar"] + .5, -25, .2)
    hit(fx.click(2), b["rakaman"] + .18, -14)
    hit(fx.click(3), E("rakaman", "b01") + .35, -18)
    bed("wind", b["rakaman"], b["simpan"], -36, .1, .2, seed=17, lo=110, hi=330)
    hit(breath(.5, True, 9), W("simpan", "s02", "Tapi") - .5, -25, .2)
    rumah(b["simpan"], b["balai"], 18)
    hit(fx.cloth(45), E("simpan", "s02") + .26, -24)                   # the telephone on the bed
    hit(fx.cloth(14), b["seorang"] + .45, -23)
    # 3 the police station, the man in the dark ----------------------------------------------------------------------
    bed("birds", b["balai"], end("balai"), -31, .4, .3, seed=21, n=5)
    bed("city", b["balai"], end("balai"), -34, .4, .3, seed=22)
    F.footsteps("balai", -24, hard=.4, wet=.1, only=("wife_rumah", "sofea"))
    hit(fx.cloth(15), W("balai", "n04", "berpegangan") - .1, -22)
    tt = W("laporan", "n05", "Tapi") - .2
    for k in range(3):
        hit(tiga.scrape(.28, 60 + k, 2200, 6800), b["laporan"] + .05 + .3 * k, -26, .1, "room", .2)
    hit(slam(6), b["laporan"] + max(.9, V["laporan"].w("n05", "dibuat") + .18), -17, 0, "room", .25)
    hit(fx.buzz(.32, 2), tt + .12, -19)
    hit(fx.buzz(.32, 3), tt + .60, -21)
    bed("wind", tt, end("laporan"), -31, .1, .2, seed=24, lo=90, hi=300)
    # 4 the car, the door ------------------------------------------------------------------------------------------------
    ts = W("kereta", "n06", "mengejut")
    rain(b["kereta"], b["gegar"], -18, 30, fin=.3)
    hit(fx.thunder(4.4, 11, .4), b["kereta"] + .15, -17)
    t0 = W("kereta", "n06", "Sebuah") - .2
    hit(fx.engine(max(1.4, ts - t0 + .3), max(.9, ts - t0), 3), t0, -21, .3)
    hit(brake(.8), ts - .72, -19, -.15, "open", .25)                     # before the word, so that it stays clear
    hit(fx.splash(.8, 9), ts - .1, -19)
    hit(fx.door(4), ts + .95, -16, -.3, "open", .2)
    rain(b["gegar"], b["bilik"], -22, 34)
    hits = [.25, .55, .85] + [V["gegar"].w("b02", "Buka") + .05, V["gegar"].w("b02", "Buka") + .40]
    for i, h in enumerate(hits):
        hit(knock(i), b["gegar"] + h, -12 if i < 3 else -19, -.1, "hall", .35)
        hit(slam(i + 2), b["gegar"] + h, -17 if i < 3 else -25, -.1, "hall", .3)
    F.footsteps("gegar", -25, hard=.5, rev="hall", only=("wife_rumah", "sofea"))
    bed("roof", b["bilik"], b["hentak"], -27, .1, .2, seed=36)
    for i, h in enumerate((.1, .38, d["bilik"] - .75, d["bilik"] - .45)):
        hit(knock(i + 7), b["bilik"] + h, -20, -.5, "hall", .6)
    F.footsteps("bilik", -22, hard=.5, rev="hall", only=("wife_rumah", "girl_seragam"))
    hb = S_("hentak", "n07") - .62
    bed("roof", b["hentak"], hb, -31, .05, .02, seed=38)
    hit(fx.heartbeat(3), b["hentak"] + .12, -16)
    hit(slam(3), hb - .78, -17, 0, "hall", .4)
    hit(slam(8), hb, -9, 0, "hall", .45)
    hit(fx.boom(2.4, 50, 5), hb, -12)
    hit(fx.thunder(4.2, 7, .9), hb + .03, -11)
    hit(tiga.rattle(3, 3), hb + .12, -18)
    rain(hb, b["berani"], -19, 40, fin=.02)
    rain(b["berani"], b["rempuh"], -27, 42)
    F.footsteps("berani", -19, hard=.9, wet=.3, rev="hall", only=("bos_rumah",))
    # 5 in the rain ---------------------------------------------------------------------------------------------------------------
    rain(b["rempuh"], b["lari"], -23, 43)                            # the door is open
    F.footsteps("rempuh", -16, hard=.8, wet=.2, rev="hall")
    hit(breath(.45, True, 9), b["rempuh"] + .22, -19, .2)
    for k, q in enumerate((.18, .42, 1.62, 1.95, 2.60, 3.05)):        # she holds on, he pulls
        hit(fx.cloth(40 + k), b["rempuh"] + q, -19, .1)
    hit(fx.boom(1.6, 50, 9), b["rempuh"] + .05, -17, 0, "hall", .4)
    rain(b["lari"], W("angkat", "n08", "Rizal") - .25, -19, 44)
    F.footsteps("lari", -15, hard=.4, wet=.9)
    hit(fx.splash(.9, 11), b["lari"] + 2.50, -12, .3)                 # she falls
    hit(breath(.5, True, 5), b["lari"] + 2.72, -21, .3)
    hit(fx.thunder(3.8, 21, .9), b["lari"] + 3.03, -12)               # and there he stands
    hit(fx.boom(2.2, 44, 12), b["lari"] + 3.05, -15)
    tu = W("angkat", "n08", "angkat") - .1
    hit(fx.whoosh(.5, 220, 1500, 4), tu + .1, -24)
    t2, t3 = W("angkat", "n08", "Rizal") - .25, W("angkat", "n08", "berdiri") - .25
    for k in range(3):
        hit(fx.heartbeat(5 + k), t2 - 2.1 + .68 * k, -17)
    rain(t2, t3, -20, 46)
    tl = min(.9, (t3 - t2) * .28)
    hit(slam(7), t2 + tl * .3 + .33, -14, .2)
    hit(fx.steps(max(.8, t3 - t2 - tl - .1), 3.3, 11, .6, .8), t2 + tl + .1, -16, -.2, "open", .2)
    rain(t3, b["jangan"], -20, 48)
    hit(fx.steps(.5, 4, 13, .6, .9), t3, -15, .3, "open", .2)
    hit(fx.boom(2.4, 48, 6), t3 + .45, -18)
    rain(b["jangan"], b["payung"], -23, 50)
    hit(fx.thunder(4.0, 15, .25), b["buruh"] + .05, -22)
    h1, h2 = W("payung", "n09", "Sekali") + .02, W("payung", "n09", "Dua") + .02
    rain(b["payung"], W("payung", "n09", "jadi") - .2, -19, 54)
    thud(h1 - .16, -12)                                                 # just before the words, never on them
    thud(h2 - .16, -12)
    hit(fx.thunder(4.0, 21, .6), h1 - .1, -19)
    hit(fx.cloth(18), W("payung", "n09", "peluk") - .35, -19)
    tj = W("payung", "n09", "jadi") - .2
    bed("patter", tj, b["siren"], -20, .4, .3, seed=57)
    bed("rain", tj, b["siren"], -25, .1, .3, seed=58)
    hit(fx.fwap(5, 1.0), tj + .02, -20, 0, "open", .3)
    for k in range(3):
        hit(fx.heartbeat(20 + k), E("payung", "n09") + .15 + .62 * k, -16)
    # 6 the siren --------------------------------------------------------------------------------------------------------------------
    sn = W("siren", "n10", "Tapi") - .2
    rain(b["siren"], b["bangun"], -21, 60)
    q = max(.25, min(.8, (S_("siren", "n10") - .25 - b["siren"]) / (sn - b["siren"] + .3)))        # loud before the sentence, far under it
    hit(siren_(sn - b["siren"] + .3, ((0, .2), (q * .75, 1), (q, .22), (1, .25))), b["siren"] + .02, -23, -.4, "open", .4)
    hit(siren_(2.6, ((0, .8), (1, .2))), sn + .1, -37, -.5, "open", .5)
    hit(fx.steps(1.4, 3.2, 23, .9, .8), b["siren"] + 1.1, -22, -.5, "open", .2)
    hit(fx.splash(1.0, 15), sn - .02, -12)
    hit(fx.door(5), sn + .35, -24, -.5, "open", .3)
    top = W("bangun", "a01", "Adik") - .25
    rain(b["bangun"], b["hospital"], -22, 62, fout=.5)
    hit(fx.fwap(3, 1.0), top + .05, -17, 0, "open", .2)
    bed("patter", top + .3, b["hospital"], -24, .2, .5, seed=64)
    for k in range(2):
        hit(fx.heartbeat(30 + k), E("bangun", "a01") + .6 + .8 * k, -18)
    # 7 the night in the hospital ------------------------------------------------------------------------------------------------------
    t1 = W("hospital", "n11", "tempat") - .2
    rain(b["hospital"], t1, -24, 66, True, fin=.5)
    F.footsteps("hospital", -24, hard=.4, wet=.7, only=("wife_rumah",))
    wad(t1, b["doktor"])
    bed("wind", b["doktor"], b["apa"], -35, .2, .3, seed=70, lo=110, hi=300)
    for q in (.9, 4.1):
        hit(fx.ding(4), b["doktor"] + q, -36, .6, "hall", .7)
    wad(b["apa"], b["lepas"], 1.45)
    hit(breath(.6, False, 6), b["apa"] + .15, -24, -.3)
    hit(fx.cloth(21), b["genggam"] + .2, -25)
    ting(W("genggam", "n12", "Gelang") - .55, -19)
    hit(fx.clink(4, 1500), W("genggam", "n12", "tapak") + .12, -24, -.1, "room", .2)
    hit(fx.cloth(22), E("genggam", "n12") + .1, -21)
    hit(fx.cloth(23), W("berdiri", "i04", "Tapi") - .1, -25)
    tb = W("lepas", "n13", "Bukan") - .2
    wad(b["lepas"], tb, 1.45)
    bed("birds", tb, end("lepas"), -27, .6, .4, seed=74, n=7)
    for k in range(4):
        hit(fx.drip(620 + 60 * k, k, False), tb + .4 + .8 * k, -28, (-.4, .5, -.2, .3)[k], "open", .3)
    F.footsteps("lepas", -24, hard=.4, wet=.3)
    # 8 months later --------------------------------------------------------------------------------------------------------------------
    tg, tk = b["gerai_buka"], max(W("fasakh", "n14a", "fasakh") + .70, W("fasakh", "n14a", "kami") - .05)
    bed("wind", b["mahkamah"], tk, -34, .2, .2, seed=78, lo=90, hi=260)
    hit(tiga.scrape(.34, 71, 2000, 6200), b["fasakh"] + .06, -27, .1, "room", .2)
    hit(slam(6), W("fasakh", "n14a", "luluskan") + .10, -17, -.1, "room", .25)          # two orders, two stamps
    hit(slam(7), W("fasakh", "n14a", "fasakh") + .06, -17, .15, "room", .25)
    F.footsteps("fasakh", -24, hard=.5)
    hit(breath(.9, False, 12), tk + 1.15, -27, 0)
    bed("birds", tk, tg + .2, -28, .3, .4, seed=79, n=9)
    hit(fx.door(9), b["mahkamah"] + .25, -20, 0, "hall", .8)
    bed("birds", tg, b["hujan"] + .8, -29, .4, .6, seed=80, n=12)
    hit(fx.clink(4, 1900), tg + .9, -25, -.1)
    hit(fx.clink(5, 1700), tg + 1.3, -26, .2)
    F.footsteps("kongsi", -26, hard=.2)
    hit(fx.fwap(4, 1.0), W("kongsi", "s04", "Hari") - .12, -16, 0, "open", .2)
    rain(b["hujan"] + .2, b["empat"], -27, 82, True, fin=.9)
    hit(fx.thunder(4.2, 19, .2), b["hujan"] + .05, -23)
    F.footsteps("hujan", -20, hard=.3, wet=.5)
    ts2 = W("empat", "n15", "Sekarang") - .2
    bed("roof", b["empat"], ts2, -28, .1, .2, seed=86)
    rain(ts2, b["hakim"], -25, 88, True)
    t1, t3 = W("hakim", "n16", "Lelaki") - .2, W("hakim", "n16", "Dialah") - .2
    rain(b["hakim"], t3, -25, 90, True)
    st = max(1.0, t1 - .9 - b["hakim"])
    hit(fx.engine(st + .5, st, 7), b["hakim"] + .05, -23, .4)
    hit(fx.door(6), t1 + .1, -18, .2, "open", .2)
    hit(fx.fwap(6, .9), t1 + .45, -19, 0, "open", .2)
    hit(fx.boom(2.4, 50, 9), W("hakim", "n16", "aku", 1) - .35, -20)
    bed("wind", t3, end("hakim"), -35, .1, .2, seed=94, lo=110, hi=300)
    rain(b["budi"], W("budi", "h01", "budi") - .2, -25, 96, True)
    F.footsteps("budi", -24, hard=.3, wet=.6)
    rain(W("budi", "h01", "budi") - .2, W("budi", "h01", "tapi") - .25, -23, 97)
    rain(W("budi", "h01", "tapi") - .25, b["milik"], -25, 98, True)
    rain(b["milik"], b["terkaku"], -27, 99, True)
    rain(b["terkaku"], total, -24, 100, True, fout=1.4)
    th = W("terkaku", "n17", "hampir") - .1
    for k in range(3):
        hit(fx.heartbeat(40 + k), b["terkaku"] + .1 + .78 * k, -18)
    hit(tiga.scrape(.5, 90, 900, 3600), th + .2, -25)
    hit(fx.cloth(40), E("terkaku", "n17") + .1, -20)
    hit(fx.heartbeat(44), E("terkaku", "n17") + .45, -15)
    hit(fx.thunder(4.6, 14, .25), b["endcard"] + 1.9, -20)
