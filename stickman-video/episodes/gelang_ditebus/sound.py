"""What is heard besides voice and music. The desk is explained in engine/audio/foley.py, the sounds in engine/audio/sfx.py.

Three places: the road after rain, a house where every sound is a little hollow, and the building site in heavy rain. Gold rings in all of them: thin and many on
Sofea's arm, one clear 'ting' for Mira's bangle. Fire, scraping cloth and the slammed door come from the third film."""
import importlib.util
import os
import numpy as np
import sfx as fx

_spec = importlib.util.spec_from_file_location("sound_three", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "selangkah_lagi", "sound.py"))
tiga = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tiga)
fire, scrape, tin, knock = tiga.fire, tiga.scrape, tiga.tin, tiga.knock
creak, handle, breath, crumple = tiga.creak, tiga.handle, tiga.breath, tiga.crumple


def effects(F):
    b, d, V = F.b, F.d, F.V
    bed, hit, total = F.bed, F.hit, F.tl.total
    W = lambda shot, line, word, n=1: b[shot] + V[shot].w(line, word, n)
    E = lambda shot, line: b[shot] + V[shot].e(line)
    names = [x for x in b]
    end = lambda shot: b[shot] + d[shot]

    def bangles(t, g, seed=0, n=4):
        """Sofea's gold slides along her arm."""
        for i in range(n):
            hit(fx.ring(3300 + 420 * ((i * 7 + seed) % 5), .5, seed + i), t + .07 * i, g - i, .2, "room", .3)

    def ting(t, g=-17, p=0.0):
        hit(fx.ring(2600, 1.7, 3), t, g, p, "hall", .45)
        hit(fx.sparkle(1.1, 8, 5), t + .04, g - 10, p, "hall", .5)

    def rain(t0, t1, g=-21, seed=1, under=False, fin=.15, fout=.25):
        bed("rain", t0, t1, g, fin, fout, seed=seed)
        if under:
            bed("patter", t0, t1, g - 5, fin, fout, seed=seed + 1)

    def road(t0, t1, seed):
        bed("rain", t0, t1, -29, .2, .3, seed=seed)
        bed("wind", t0, t1, -32, .2, .3, seed=seed + 1)

    def lane(t0, t1, seed):
        bed("city", t0, t1, -33, .2, .3, seed=seed)
        bed("birds", t0, t1, -36, .3, .3, seed=seed + 1, n=max(2, int((t1 - t0) / 4)))

    def rumah(t0, t1, seed):
        bed("wind", t0, t1, -35, .2, .3, seed=seed, lo=110, hi=330)
        for k, q in enumerate(np.arange(t0 + .5, t1 - .3, 1.0)):       # a clock somewhere
            hit(fx.tick(k % 2 == 0, k), q, -31, .5, "hall", .7)

    # 1 the hook ------------------------------------------------------------------------------------------
    s0 = b["kenal"]
    td, tr = W("kenal", "n01", "Dan") - .16, W("kenal", "n01", "rampas") - .20
    road(0, td, 1)
    F.footsteps("kenal", -17, hard=.4, wet=.4)
    hit(handle(1), td + .22, -17, .1, "hall", .4)
    hit(creak(.9, 3), td + .40, -19, .1, "hall", .5)
    rain(tr, end("kenal"), -22, 4, True)
    s0 = b["pulangan"]
    tc = W("pulangan", "n02", "dengan") - .16
    rain(s0, b["semalam"], -20, 6)
    hit(fx.thunder(4.0, 3, .4), s0 + .1, -17)
    ting(tc + .55, -16)
    ting(b["title"] + .5, -16)
    # 2 before this ----------------------------------------------------------------------------------------
    s0 = b["semalam"]
    ts, tp = W("semalam", "n03", "Semalam") - .16, W("semalam", "n03", "Pagi") - .16
    road(s0, ts, 8)
    hit(fire(tp - ts + .2, 4), ts, -19)
    hit(tiga.whoomp(1.2, 2), ts, -17)
    road(tp, b["penat"], 10)
    F.footsteps("semalam", -26, hard=.4, wet=.5)
    F.footsteps("jangan", -18, hard=.5, wet=.6)
    hit(breath(.4, False, 3), b["jangan"] + .30, -23, -.3)
    hit(breath(.35, True, 4), E("jangan", "p01") + .05, -26, -.3)
    lane(W("hujung", "p02", "Perempuan") - .16, end("hujung"), 14)
    # 3 the alley ---------------------------------------------------------------------------------------------
    lane(b["penat"], b["sofea"], 16)
    F.footsteps("penat", -20, hard=.4, wet=.2)
    hit(fx.cloth(4), b["dukung"] + .25, -23)
    t1 = W("dukung", "i01", "Ibu") - .1
    hit(fx.cloth(5), t1, -20)
    hit(fx.steps(max(.8, end("dukung") - t1 - .3), 1.7, 7, .4, .2), t1 + .3, -21, 0, "open", .2)
    hit(fx.drip(520, 3, False), b["penat"] + 1.4, -24, .5, "hall", .5)
    for i, q in enumerate((.62, .96, 1.30)):
        hit(knock(i), b["ketuk"] + q - .01, -12 - (i == 1), 0, "hall", .3)
    for k in range(4):
        hit(fx.heartbeat(k), W("ketuk", "n04", "Tangan") + .1 + .72 * k, -18)
    hit(handle(3), b["buka"] + .35, -15, .1, "hall", .3)
    hit(creak(1.2, 6), b["buka"] + .52, -17, .1, "hall", .5)
    hit(fx.boom(2.2, 54, 3), W("buka", "n05", "aku", 1) - .05, -17)
    rain(W("buka", "n05", "Muka", 2) - .16, end("buka"), -22, 18, True)
    # 4 at the door ----------------------------------------------------------------------------------------------
    rain(b["sofea"], end("sofea"), -23, 22, True)
    lane(b["susah"], b["jeriji"], 26)
    hit(fx.cloth(8), W("susah", "s02", "Azli") - .1, -26, .3)
    hit(fx.boom(2.4, 48, 5), E("pertama", "s03") + .02, -17)
    hit(tiga.slam(4), W("madu", "n07", "rupanya") - .1, -22, 0, "hall", .6)
    tp = W("pergilah", "s04", "Pergilah") - .25
    hit(fx.cloth(9), tp + .1, -24, .3)
    bangles(tp + .38, -18, 1)
    hit(fx.whoosh(.35, 300, 1700, 4), W("lebam", "n08", "ada") - .95, -28)
    bangles(W("lebam", "n08", "ada") - .85, -15, 3, 6)
    hit(fx.boom(2.6, 46, 6), W("lebam", "n08", "ada") - .02, -17)
    hit(fx.cloth(11), W("lebam", "n08", "tempat") - .2, -23, -.3)
    for k in range(3):
        hit(fx.heartbeat(5 + k), E("lebam", "n08") - .9 + .85 * k, -19 - k)
    bangles(b["masuklah"] + .2, -21, 5)
    F.footsteps("masuklah", -23, hard=.7, rev="hall")
    # 5 her house --------------------------------------------------------------------------------------------------
    rumah(b["jeriji"], b["separuh"], 30)
    F.footsteps("jeriji", -23, hard=.5, rev="hall")
    hit(fx.boom(2.2, 52, 8), W("jeriji", "n09", "Tapi") - .1, -20)
    t1, tn = W("harta", "s06", "Masa") - .14, W("harta", "s06", "atas") - .1
    for k in range(4):
        q = t1 + .4 + k * max(.5, (tn - t1 - .9) / 4)
        hit(scrape(.32, 60 + k, 2200, 6800), q, -25, .1, "room", .2)
    hit(fx.paper(.6, 4), tn + .35, -16, .3)
    hit(fx.whoosh(.6, 250, 1800, 6), tn + .5, -21, .4)
    s0 = b["separuh"]
    t1, t2 = W("separuh", "s07", "Bila") - .14, W("separuh", "s07", "Syarikat", 2) - .14
    bed("city", s0, end("separuh"), -30, .1, .2, seed=35)
    hit(fx.paper(.3, 7), s0 + 1.2, -20)
    F.footsteps("separuh", -20, hard=1.0)
    for k in range(5):
        hit(fx.click(k), t1 + .5 + k * max(.2, (t2 - t1 - .9) / 5), -21, .3)
    hit(fx.rumble(2.5, 3), t2 + .25, -14)
    hit(fx.boom(3.0, 44, 9), t2 + 1.45, -13)
    hit(fx.puff(4), t2 + 1.10, -16, .2)
    hit(fx.puff(5), t2 + 1.60, -16, -.2)
    ting(b["bermula"] + 1.35, -18, .1)
    hit(fx.clink(4, 1300), W("bermula", "n10", "gelang") + .1, -22, .1, "room", .2)
    rumah(b["balasan"], b["tingkap"], 38)
    hit(breath(.5, True, 9), W("balasan", "s08", "Mungkin") - .5, -24, .2)
    hit(fx.cloth(14), b["layak"] + .3, -23)
    bangles(b["layak"] + .5, -25, 7, 3)
    hit(breath(.4, True, 12), b["marahkah"] + .05, -25, .2)
    hit(fx.cloth(15), W("warna", "i07", "Tapi") - .1, -22)
    hit(fx.heartbeat(9), E("warna", "i07") + .1, -18)
    hit(fx.heartbeat(10), E("warna", "i07") + .85, -20)
    # 6 the afternoon --------------------------------------------------------------------------------------------------
    bed("roof", b["tingkap"], end("tingkap"), -25, .4, .2, seed=42)
    hit(fx.thunder(4.2, 7, .3), b["tingkap"] + .2, -19)
    hit(fx.clink(6, 1800), b["tingkap"] + 1.3, -26, .4, "room", .2)
    s0 = b["ayah"]
    t1, t2 = W("buruh", "n12", "Aku") - .14, W("buruh", "n12", "Rizal") - .22
    rain(s0, W("miskin", "n13", "Cuma") - .14, -21, 44)
    hit(tiga.rattle(3, 3), W("ayah", "a03", "ayah") - .2, -21)
    hit(fx.steps(t1 - b["buruh"], 1.45, 11, .6, .7), b["buruh"], -20, 0, "open", .2)
    hit(fx.steps(end("buruh") - t2, 1.2, 12, .6, .7), t2, -17, 0, "open", .2)
    for k in range(3):
        hit(fx.heartbeat(12 + k), t1 + .3 + .8 * k, -19)
    tc = W("miskin", "n13", "Cuma") - .14
    rain(tc, b["payungkan"], -19, 48)
    hit(fx.steps(end("miskin") - tc, 1.1, 13, .6, .7), tc, -21, 0, "open", .3)
    s0, tb = b["payungkan"], W("payungkan", "s10", "Biar") - .1
    rain(s0, b["lintas"], -24, 50)
    hit(fx.fwap(3, 1.0), tb + .12, -13, 0, "open", .2)
    bangles(tb - .1, -22, 9)
    bed("patter", tb + .5, b["lintas"], -26, .2, .2, seed=52)
    rain(b["lintas"], b["besar"], -20, 54, True)
    F.footsteps("lintas", -17, hard=.4, wet=.9)
    # 7 the building site -------------------------------------------------------------------------------------------------
    rain(b["besar"], b["bukan"], -23, 58)
    hit(tiga.slam(7), b["besar"] + .03, -26, .3)                      # the sack he let fall
    F.footsteps("besar", -17, hard=.4, wet=.9)
    hit(fx.splash(.6, 3), W("besar", "r01", "Ya") + 1.1, -19, .2)
    hug = W("lama", "a04", "Adik") - .35
    hit(fx.cloth(18), hug + .35, -18)
    hit(fx.cloth(19), hug + .62, -22)
    rain(b["bukan"], b["hilang"], -24, 60, True)
    F.footsteps("tahu", -22, hard=.6, wet=.8)
    rain(b["hilang"], b["tebus"], -24, 64)
    t2 = W("tebus", "r04", "tebus") - .55
    hit(fx.steps(1.0, 1.5, 21, .6, 0), b["tebus"], -26, -.3, "room", .3)
    hit(fx.paper(.3, 9), b["tebus"] + .55, -22, 0, "room", .2)
    ting(b["tebus"] + max(1.7, W("tebus", "r04", "tebus") - .55 - b["tebus"] - 1.0) + .1, -24)
    rain(t2, b["cincin"], -24, 66)
    hit(fx.cloth(21), t2 + .3, -23)
    ting(E("tebus", "r04") + .06, -19)                                # with the glint, after "gelang ni": ringing before it, it hid the word
    bed("patter", b["simpan"], b["cincin"], -29, .2, .3, seed=68)
    rain(b["cincin"], b["milik"], -27, 70)
    ting(b["cincin"] + .02, -17)
    ting(W("cincin", "n14", "Yang", 1) - .30, -24)
    rain(b["milik"], b["kehujanan"], -24, 74, True)
    F.footsteps("milik", -21, hard=.6, wet=.8)
    ting(W("hulur", "n15", "tepat") + .16, -18)
    for k in range(3):
        hit(fx.heartbeat(20 + k), W("hulur", "n15", "tepat") + 1.0 + .85 * k, -18)
    hit(fx.cloth(23), W("sama", "a05", "Kita") - .1, -25)
    t1 = W("kehujanan", "n16", "Sekarang") - .16
    rain(b["kehujanan"], t1, -20, 78)
    rain(t1, total, -21, 80, True, fout=1.2)
    hit(fx.thunder(4.6, 11, .3), t1 + .1, -18)
    ting(E("patut", "n17") + .3, -19)
    hit(fx.thunder(4.4, 14, .25), b["endcard"] + 3.2, -20)
