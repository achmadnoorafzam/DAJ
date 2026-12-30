"""What is heard besides voice and music, against the picture. See audio/foley.py for the desk and audio/sfx.py for the sounds.

His house still sounds like last time: a hollow hum, keys, a padlock, a door that falls shut (the same sounds, taken from that film).
New is the fire in an oil drum, a pair of garden shears that stop in the middle of a cut, and running feet - which break off at the same
spot twice, and the third time land in the water on the other side."""
import importlib.util
import os
import numpy as np
import sfx as fx
from foley import db
from sfx import SR, T, bp, fade, hp, lp, modal, nz, pan, put, rs

_spec = importlib.util.spec_from_file_location("sound_before", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bawah_bumbung_dia", "sound.py"))
before = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(before)
keys, padlock, handle, rattle, slam, creak, breath, curtain, car_leaves, shatter, crumple = (
    getattr(before, k) for k in "keys padlock handle rattle slam creak breath curtain car_leaves shatter crumple".split())


# ------------------------------------------------------------------ sounds that belong to this story
def fire(d, seed=0, snaps=15):
    """A fire in an iron drum: a low breath that comes and goes, and wood that snaps."""
    t = T(d)
    r = rs(seed)
    g = np.arange(0, d + 1, .21)
    e = .45 + .55 * np.interp(t, g, r.uniform(0, 1, len(g)))
    n = len(t)
    x = .60 * nz(bp(r.standard_normal(n), 95, 420, 1)) * e + .34 * nz(bp(r.standard_normal(n), 420, 1900, 1)) * e ** 2 + .05 * nz(hp(r.standard_normal(n), 3000, 1)) * e
    out = np.stack([x, np.roll(x, 397)], 1)
    for _ in range(int(d * snaps)):
        m, lo = int(r.uniform(.002, .012) * SR), r.uniform(700, 3600)
        k = np.arange(m + 200)
        put(out, pan(nz(bp(r.standard_normal(len(k)), lo, lo * 2.2, 1)) * np.exp(-k / (m * .45)), r.uniform(-.6, .6)), r.uniform(0, max(.01, d - .05)), 1.1 * r.uniform(.2, 1) ** 2)
    return nz(out)


def match(seed=0):
    """A match over a rough side, and the small flame that jumps up."""
    r = rs(seed)
    x = np.zeros(int(.95 * SR))
    n, m = int(.17 * SR), int(.72 * SR)
    put(x, nz(bp(r.standard_normal(n), 2200, 7600, 1)) * np.linspace(.3, 1, n) ** 1.5, 0, .75)
    k = np.arange(m) / SR
    put(x, nz(bp(r.standard_normal(m), 700, 5200, 1)) * np.exp(-k / .16) * (1 - np.exp(-k / .012)), .15, 1.0)
    return fade(nz(x), .003, .1)


def whoomp(d=1.4, seed=0):
    """Fire takes hold of everything at once."""
    t = T(d)
    r = rs(seed)
    e = (1 - np.exp(-t / .05)) * np.exp(-t / (.28 * d))
    x = nz(lp(r.standard_normal(len(t)), 260)) * e + .85 * nz(bp(r.standard_normal(len(t)), 300, 1500, 1)) * e ** 1.3 + .4 * np.sin(2 * np.pi * (64 * t - 14 * t * t)) * np.exp(-t / .2)
    return fade(nz(x), .004, .2)


def tin(f=176, seed=0, d=.95):
    """An empty oil drum is hit."""
    return nz(modal([f * k for k in (1, 1.59, 2.31, 3.42, 4.9, 7.1)], (.30, .24, .18, .11, .07, .04), (1, .9, .8, .6, .4, .25), d, seed, .0006))


def snip(seed=0):
    """Garden shears close, a leaf falls."""
    r = rs(seed)
    x = np.zeros(int(.24 * SR))
    n, m = int(.07 * SR), int(.07 * SR)
    put(x, nz(hp(r.standard_normal(n), 3200, 1)) * np.linspace(.2, 1, n), 0, .42)
    put(x, nz(modal((2500, 3900, 6100), (.02, .013, .008), (1, .7, .5), .10, seed, .0003)), .066, 1.0)
    put(x, nz(bp(r.standard_normal(m), 900, 3400, 1)) * np.exp(-np.arange(m) / SR / .018), .07, .45)
    return nz(x)


def knock(seed=0):
    """A fist on a thick door."""
    r = rs(seed)
    x = modal((121, 217, 392, 690, 1240), (.07, .06, .045, .025, .012), (1, 1, .9, .55, .3), .36, seed, .0008)
    n = int(.03 * SR)
    put(x, nz(bp(r.standard_normal(n), 400, 2400)) * np.exp(-np.arange(n) / SR / .006), 0, .4 * np.abs(x).max())
    return nz(x)


def tears_out(seed=0):
    """A staple is torn out of hard wood: it barks, and then iron rings."""
    r = rs(seed)
    x = np.zeros(int(1.3 * SR))
    for q, g in ((0, 1), (.022, .7), (.05, .8), (.075, .4)):
        n = int(.05 * SR)
        put(x, nz(bp(r.standard_normal(n), 420, 3400)) * np.exp(-np.arange(n) / SR / .009), q, .9 * g)
    put(x, nz(modal((184, 330, 612, 980), (.07, .05, .035, .02), (1, .9, .7, .4), .4, seed)), .0, .9)
    put(x, nz(modal((760, 1490, 2380, 3650, 5200), (.24, .18, .13, .08, .05), (1, .8, .7, .4, .25), 1.1, seed + 1, .0004)), .055, .75)
    return nz(np.tanh(1.4 * x))


def scrape(d=.6, seed=0, lo=500, hi=2600):
    """Something is pushed over a hard surface."""
    t = T(d)
    r = rs(seed)
    x = nz(bp(r.standard_normal(len(t)), lo, hi, 1)) * (.55 + .45 * np.abs(np.sin(2 * np.pi * (17 * t + .5 * np.sin(5 * t)))))
    return fade(nz(x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6), .02, .08)


def wings(d=.8, seed=0):
    """A small bird flies up and away."""
    r = rs(seed)
    x = np.zeros(int((d + .1) * SR))
    for k in range(int(d * 16)):
        n = int(.035 * SR)
        put(x, nz(bp(r.standard_normal(n), 500, 3000, 1)) * np.hanning(n), k / 16, (1 - .8 * k / (d * 16)) * r.uniform(.7, 1))
    return nz(x)


def effects(F):
    b, d, V = F.b, F.d, F.V                              # start and length of each shot, word times inside each shot
    bed, hit, steps = F.bed, F.hit, fx.steps
    total = F.tl.total

    def lay(x, t0, g, fin=.3, fout=.3):
        """A long background made here."""
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        put(F.amb, fade(x, fin, fout), t0, db(g))

    def burn(t0, t1, g, fin=.2, fout=.3, seed=3, far=None, snaps=15):
        x = fire(t1 - t0, seed, snaps)
        lay(np.stack([lp(x[:, 0], far), lp(x[:, 1], far)], 1) if far else x, t0, g, fin, fout)

    def hum(t0, t1, g=-33, seed=3):
        """The hollow air of a very big house."""
        bed("wind", t0, t1, g, .3, .3, seed=seed, lo=60, hi=230)

    def garden(t0, t1, g=0.0, seed=1, n=None, fin=.3, fout=.3):
        """Outside, in the morning: birds, and wind in the palms."""
        bed("birds", t0, t1, -31 + g, fin, fout, seed=seed, n=n or max(3, int((t1 - t0) * 1.1)))
        bed("wind", t0, t1, -31 + g, fin, fout, seed=seed + 5, lo=240, hi=900)

    def clock(t0, t1, g=-28, step=1.0):
        for k in range(int((t1 - t0) / step) + 1):
            hit(fx.tick(k % 2 == 0, k), t0 + k * step, g, -.3, "hall", .7)

    def heart(t0, n, gap=.62, g=-15, up=0.0):
        for k in range(n):
            hit(fx.heartbeat(k), t0 + k * gap, g + up * k)

    def sniff(t0, g=-30, p=0.0, seed=0):
        """Breath that catches."""
        hit(breath(.28, True, seed), t0, g, p, "room", .2)
        hit(breath(.20, True, seed + 5), t0 + .28, g - 2, p, "room", .2)

    def run(t0, t1, gap=.27, g=-18, hard=.45, wet=.2, p0=-.2, p1=.2, seed=0, child=True, rev="open"):
        """Two people on their feet: her shoes, and the small ones between them."""
        q, k = t0, 0
        while q < t1:
            p = p0 + (p1 - p0) * (q - t0) / max(.1, t1 - t0)
            hit(steps(.1, 9, 300 + seed * 40 + k, hard, wet), q, g - (k % 2), p, rev, .2)
            if child:
                hit(steps(.1, 9, 500 + seed * 40 + k, hard * .6, wet), q + gap * .47, g - 5, p - .12, rev, .2)
            q += gap
            k += 1

    # 1 the fire --------------------------------------------------------------------------------------------------------------
    A, e0 = V["bakar"], b["terhenti"]
    t1 = A.w("n01", "satu-satunya") - .26                               # the fire strikes in the pause, never on the word "bakar"
    bed("crickets", 0, e0, -36, .05, .05, seed=3)
    burn(0, t1 + .1, -21, .05, .1, 3)
    burn(t1, e0 + .02, -15, .05, .05, 4, snaps=20)
    hit(whoomp(1.3, 2), t1 - .06, -13, 0, "open", .2)
    hit(fx.boom(2.0, 50, 2), t1 + .02, -16)
    hit(fx.riser(.9, 3), e0 - .9, -25)
    # 2 the run, and one step ---------------------------------------------------------------------------------------------------
    A, s0, e0 = V["terhenti"], b["terhenti"], b["title"]
    t1 = A.w("n02", "Tapi") - .14
    ts = t1 + max(.9, A.w("n02", "bebas") - t1 - .05)
    garden(s0, e0, 0, 2, fin=.02, fout=.1)
    run(s0 + .04, s0 + t1, .27, -17, .45, .2, -.3, .1, 1)
    hit(fx.splash(.45, 3), s0 + .62, -21, -.1)
    hit(fx.whoosh(.26, 320, 2600, 21), s0 + t1 - .13, -25)
    run(s0 + t1 + .05, s0 + ts - .22, .40, -14, .6, .3, -.2, 0, 2, child=False)
    hit(steps(.1, 9, 77, .9, .3), s0 + ts - .06, -11, 0, "open", .2)          # and stops
    hit(scrape(.26, 4, 900, 3600), s0 + ts - .08, -21)
    bed("city", s0 + ts, e0, -30, .3, .1, seed=6)
    hit(breath(.42, True, 3), s0 + ts + .28, -24, .1)
    hit(breath(.50, False, 4), s0 + ts + .78, -26, .1)
    heart(s0 + ts + .5, 3, .60, -17)
    # 3 title -------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["title"], b["dulu"]
    hit(fx.boom(2.4, 50, 4), s0 + .04, -14)
    hit(fx.thunder(3.4, 9, .4), s0 + .06, -15)
    hit(creak(1.1, 5, 30, 52), s0 + .55, -23, .4, "open", .4)                 # the big gate moves in the wind
    bed("wind", s0, e0 + .2, -24, .05, .4, seed=4)
    # 4 what happened before -----------------------------------------------------------------------------------------------------
    s0, e0 = b["dulu"], b["kurung"]
    bed("birds", s0, e0, -32, .3, .05, seed=2, n=6)
    hit(fx.fwap(5), s0 + .02, -20, -.2, "open", .2)
    hit(fx.sparkle(1.0, 12, 3), s0 + .12, -26, -.1, "hall", .35)
    A = V["dulu"]
    for w in ("Mira", "Azli", "Shila"):                                       # the three names
        hit(fx.pop(520, len(w)), s0 + A.w("n03", w), -27)
    A, s0, e0 = V["kurung"], b["kurung"], b["rindu"]
    tc, th = A.w("n04", "Dan") - .14, A.w("n04", "pukul")
    hit(padlock(4), s0 + .02, -12, -.2, "open", .25)
    bed("birds", s0, s0 + tc, -31, .1, .1, seed=19, n=4)
    for k in range(4):
        hit(steps(.1, 9, 70 + k, .8), s0 + .45 + .47 * k, -23 - 1.2 * k, .15 + .08 * k, "open", .25)
    hit(keys(31, 6, .3), s0 + .70, -20, .3, "open", .25)
    hum(s0 + tc, e0, -30)
    hit(fx.whoosh(.36, 220, 3800, 47, .75), s0 + th - .28, -13)
    hit(nz(lp(slam(3), 900)), s0 + th - .01, -10, 0, "hall", .25)
    hit(fx.boom(2.4, 58, 15), s0 + th, -13)
    hit(fx.whistle(2.4, 5600), s0 + th + .14, -37)
    s0, e0 = b["rindu"], b["tiup"]
    bed("rain", s0 - .1, e0 + .1, -20, .4, .5, seed=20)
    bed("patter", s0, e0, -21, .4, .5, seed=21)
    # 5 the night ------------------------------------------------------------------------------------------------------------------
    x = fx.rain(b["dodoi"] + 6.0 - b["tiup"], 23)                             # it still rains outside, and slowly stops
    lay(np.stack([lp(x[:, 0], 1100), lp(x[:, 1], 1100)], 1), b["tiup"], -23, .4, 4.5)
    bed("crickets", b["jawab"], b["cahaya"] + .3, -36, 4.0, .4, seed=5)
    A, s0 = V["tiup"], b["tiup"]
    te = A.e("a02")
    sniff(s0 + .30, -31, .2, 1)
    hit(breath(min(.95, d["tiup"] - te - .05), False, 7), s0 + te + .04, -19, .1)
    A, s0 = V["jawab"], b["jawab"]
    t1 = A.w("i01", "Tidurlah") - .14
    hit(fx.cloth(4), s0 + .12, -27, .1)
    hit(fx.cloth(5), s0 + t1 + .10, -22, 0)
    hit(fx.cloth(6), s0 + t1 + .55, -26, 0)
    A, s0, e0 = V["dodoi"], b["dodoi"], b["masuk"]
    ta, tt = A.w("n05", "peluk"), A.w("n05", "tertidur")
    q, k = .5, 0
    while q < tt - .4:                                                        # her hand over the child's hair
        hit(fx.cloth(60 + k), s0 + q, -36, .1 - .2 * (k % 2), "room", .15)
        q += 1.3
        k += 1
    hit(fx.cloth(9), s0 + ta + .1, -27)
    for k, q in enumerate((0, 1.7)):
        if tt + q + .9 < d["dodoi"] + .8:
            hit(breath(.75, True, 8 + k), s0 + tt + q, -35, -.1, "room", .15)
            hit(breath(.85, False, 9 + k), s0 + tt + q + .85, -34, -.1, "room", .15)
    # 6 he comes in without a sound - nearly --------------------------------------------------------------------------------------------
    A, s0 = V["masuk"], b["masuk"]
    t1, t2 = A.w("n06", "Azli") - .16, A.e("n06") - .30
    hum(s0, b["tong"], -33, 8)
    hit(handle(8), s0 + .26, -23, .5, "hall", .35)
    hit(creak(1.6, 3, 24, 40), s0 + .58, -25, .5, "hall", .4)
    for k, q in enumerate((.30, .95)):
        if t1 + q < t2:
            hit(steps(.1, 9, 40 + k, .22), s0 + t1 + q, -24, .2 - .2 * k, "hall", .35)
    hit(fx.boom(1.8, 46, 5), s0 + t2 + .04, -20)
    s0 = b["ambil"]
    heart(s0 + .10, 4, .66, -20)
    hit(fx.cloth(12), s0 + .55, -29, .3)
    hit(scrape(.60, 6, 1500, 5200), s0 + 1.00, -23, .1)                       # paper over cotton
    hit(fx.paper(.50, 21), s0 + 1.62, -20, .2)
    hit(fx.click(4), s0 + 2.55 + .28, -20, .2, "room", .25)
    hit(fx.cloth(13), s0 + 2.55 + .50, -23, .1)
    hit(fx.whoosh(.70, 160, 1100, 24), s0 + 2.55 + .45, -27)
    A, s0, e0 = V["mimpi"], b["mimpi"], b["tong"]
    tw, te = A.s("a03"), A.e("a03")
    hit(breath(.40, True, 12), s0 + max(.05, tw - .55), -30, .1, "room", .2)
    hit(fx.cloth(14), s0 + tw - .2, -30, .1)
    hit(crumple(.40, 5), s0 + te + .35 + .95, -20, .2, "hall", .2)
    t2 = d["mimpi"] - 1.02
    hit(creak(.62, 7, 44, 26), s0 + t2 + .10, -24, .5, "hall", .4)
    hit(handle(9), s0 + t2 + .74, -17, .5, "hall", .4)
    # 7 the drum in the yard ----------------------------------------------------------------------------------------------------------------
    s0, e0 = b["tong"], b["cahaya"]
    bed("wind", s0, e0, -32, .1, .3, seed=9, lo=160, hi=700)
    for k, q in enumerate((.15, 1.45)):
        hit(fx.drip(640 - 40 * k, k, False), s0 + q, -27, -.5, "open", .3)
    hit(tin(168, 3), s0 + .69, -10.5, .1, "open", .3)                          # the umbrella
    hit(rattle(5, 3), s0 + .72, -22, .1, "open", .2)
    hit(fx.paper(.55, 23), s0 + 1.04, -23, .1)
    hit(match(3), s0 + 1.75 + .22, -11.5, 0, "room", .15)
    hit(fx.puff(3), s0 + 1.75 + 1.18, -20)
    hit(whoomp(1.6, 5), s0 + 2.98, -12, 0, "open", .25)
    hit(fx.boom(2.0, 48, 7), s0 + 3.0, -19)
    burn(s0 + 2.96, b["hangus"] + .1, -17, .1, .2, 11, snaps=18)
    A, s0 = V["hangus"], b["hangus"]
    t1, te = A.w("b02", "dalam") - .40, A.e("b02")
    burn(s0, s0 + t1 + .1, -15.5, .1, .1, 12, snaps=26)                        # so near that paper can be heard
    burn(s0 + t1, e0 + .05, -18, .1, .2, 13, snaps=16)
    hit(crumple(.70, 8), s0 + .50, -23, -.1)
    hit(fx.fwap(4, .8), s0 + te - .06, -17, -.1, "open", .3)                    # the ribs spring open in the heat
    hit(tin(312, 9, .5), s0 + te + .02, -21, -.1, "open", .3)
    for k in range(3):
        q = te + .20 + .46 * k
        if q < d["hangus"] - .05:
            hit(steps(.1, 9, 84 + k, .7, .4), s0 + q, -20 - k, .3 + .1 * k, "open", .3)
    # 8 nobody wakes -------------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["cahaya"], b["kosong"]
    burn(s0, s0 + 3.2, -23, .1, 1.6, 14, far=520, snaps=12)
    hum(s0, e0, -34)
    for k in range(2):
        hit(breath(.80, True, 14 + k), s0 + .35 + 1.9 * k, -34, .1, "room", .15)
        hit(breath(.90, False, 15 + k), s0 + 1.25 + 1.9 * k, -33, .1, "room", .15)
    hit(fx.cloth(17), s0 + 2.45 + .60, -28)
    bed("birds", s0 + 3.0, e0 + .4, -36, 1.2, .3, seed=17, n=4)
    # 9 morning --------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["kosong"], b["kosong"], b["pagi"]
    bed("birds", s0, e0, -31, .4, .3, seed=11, n=13)
    hit(fx.cloth(18), s0 + .58, -23, .1)
    hit(fx.cloth(19), s0 + A.s("a04") + .60, -25, -.1)
    hit(fx.cloth(20), s0 + A.w("a04", "Lukisan") - .10, -24, .1)
    A, s0 = V["nanti"], b["nanti"]
    hit(fx.cloth(22), s0 + .10, -26)
    hit(fx.cloth(23), s0 + A.e("i02") + .15, -27)
    A, s0, e0 = V["pagi"], b["pagi"], b["cermin"]
    t0, t1, t2 = A.w("n07", "aku") - .16, A.w("n07", "Masak") - .22, A.w("n07", "siapkan") - .16
    hit(curtain(min(1.3, t0 - .1), 3), s0 + .08, -17, 0, "hall", .25)
    bed("birds", s0 + .3, e0 + .1, -32, .4, .2, seed=12, n=8)
    hit(fx.cloth(24), s0 + t0 + .12, -22, .1)
    hit(fx.cloth(25), s0 + t0 + .52, -23, -.1)
    hit(fx.click(6), s0 + t1 + .20, -17, 0, "room", .2)                        # an egg
    hit(fx.hiss(.40, 4), s0 + t1 + .28, -15)
    bed("sizzle", s0 + t1 + .3, s0 + t2 + .02, -25, .1, .05, seed=2)
    hit(fx.cloth(26), s0 + t2 + .25, -25, .1)
    hit(fx.cloth(27), s0 + t2 + .75, -26, -.1)
    A, s0, e0 = V["cermin"], b["cermin"], b["burung"]
    hit(scrape(.85, 9, 1100, 3300), s0 + .08, -24, 0, "room", .2)              # her palm over the wet glass
    q, k = 1.2, 0
    while q < d["cermin"] - .2:
        hit(fx.drip(720 - 30 * (k % 3), k), s0 + q, -26, .4, "room", .4)
        q += 1.35
        k += 1
    heart(s0 + A.w("n08", "penuh") - .1, 7, .74, -20, .4)
    A, s0, e0 = V["burung"], b["burung"], b["meja"]
    tl, tb, tk = A.w("n09", "lari"), A.w("n09", "Tapi") - .14, A.w("n09", "dikunci")
    bed("birds", s0, s0 + tb, -24, .1, .1, seed=23, n=6)
    hit(wings(.95, 3), s0 + tl + .02, -17, .1, "open", .15)
    D = d["burung"] - tb
    tk_ = max(tk - tb + .05, D - .95)
    clock(s0 + tb + .1, e0 - .2, -25, .5)
    hit(keys(12, 9, .20), s0 + tb + tk_ - .06, -13, .1, "room", .25)
    hit(keys(13, 6, .30), s0 + tb + tk_ + .22, -17, .2, "room", .25)
    # 10 breakfast ------------------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["meja"], b["tunggu"]
    clock(s0 + .2, b["sedap"], -29, 1.0)
    bed("birds", s0, e0, -36, .3, .3, seed=15, n=8)
    hit(fx.clink(4, 1700), s0 + .72, -18, -.1, "hall", .25)
    A, s0 = V["suap"], b["suap"]
    go, t1 = A.w("n10", "pun") + .05, A.w("n10", "Terima") - .16
    hit(scrape(.72, 11, 420, 2300), s0 + go, -16, -.1, "room", .2)
    hit(fx.clink(6, 1500), s0 + go + .70, -21, -.2, "hall", .25)
    hit(scrape(.38, 12, 210, 1100), s0 + t1 + .05, -17, .3, "hall", .3)        # his chair
    for k in range(5):
        q = t1 + 1.02 + .44 * k
        if q < d["suap"]:
            hit(steps(.1, 9, 90 + k, .7), s0 + q, -18 - k, .3 + .08 * k, "hall", .35)
    A, s0 = V["sedap"], b["sedap"]
    for q, g in ((.08, -23), (.62, -27), (A.w("a05", "Biar") + .15, -24)):
        hit(fx.clink(int(q * 50), 2600), s0 + q, g, .1, "room", .25)
    # 11 "pakcik, tunggu!" ------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["tunggu"], b["tunggu"]
    te3 = V["lambat"].e("b03")
    slam_ = min(d["lambat"] - .12, te3 + .62)
    F.footsteps("tunggu", -19, hard=.45, rev="hall")
    for q in (.15, .75):
        hit(keys(int(q * 60), 4, .10), s0 + q, -24, .2, "hall", .25)
    bed("birds", s0, b["lambat"] + slam_, -31, .2, .02, seed=24, n=9)
    A, s0 = V["lambat"], b["lambat"]
    hit(creak(.46, 12, 40, 80), s0 + te3 + .12, -19, 0, "open", .3)
    hit(slam(2), s0 + slam_, -7.5, 0, "hall", .45)
    hit(fx.boom(2.4, 46, 16), s0 + slam_ + .01, -15)
    A, s0, e0 = V["pejabat"], b["pejabat"], b["nakal"]
    t1 = A.w("n11", "terus") - .20
    click = max(.55, A.w("n11", "kunci") + .22)
    garden(s0 + .1, e0, -1, 25)
    hit(padlock(1), s0 + click, -11, 0, "open", .25)
    hit(keys(33, 7, .28), s0 + click + .34, -18, .2, "open", .25)
    hit(car_leaves(max(1.8, d["pejabat"] - t1), 3), s0 + t1 - .02, -13)
    hit(fx.splash(.6, 6), s0 + t1 + .30, -20, .1)
    # 12 "adik nakal ke?" --------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["nakal"], b["nakal"], b["kemas"]
    te = A.e("a07")
    hum(s0, e0, -32)
    clock(s0 + .2, s0 + te, -31, 1.0)
    sniff(s0 + max(.1, A.s("a07") - .75), -28, 0, 2)
    F_ = te + .12
    hit(fx.cloth(33), s0 + F_ + .28, -21)
    hit(fx.cloth(34), s0 + F_ + .62, -25)
    sniff(s0 + F_ + 1.0, -29, .1, 4)
    # 13 one bag, one child --------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["kemas"], b["kemas"], b["hentam"]
    t1, t2, t3 = A.w("n12", "Satu") - .16, A.w("n12", "seorang") - .16, A.w("n12", "tapi") - .16
    hum(s0, b["tolong"], -33, 4)
    sniff(s0 + .15, -29, 0, 6)
    hit(breath(.45, False, 21), s0 + max(.7, A.w("n12", "aku") - .30), -27)
    hit(fx.cloth(35), s0 + t1 + .12, -20, -.1)
    hit(fx.puff(6), s0 + t1 + .55, -20, .1)
    hit(fx.cloth(36), s0 + t1 + .62, -22, .1)
    hit(fx.cloth(37), s0 + t2 + .15, -26)
    hit(fx.whoosh(.60, 140, 700, 31, .7), s0 + A.w("n12", "hilang") - .30, -25)
    hit(fx.boom(1.6, 48, 5), s0 + A.w("n12", "hilang"), -20)
    A, s0, e0 = V["hentam"], b["hentam"], b["tolong"]
    k1, k2, k3 = A.w("n13", "ketuk"), A.w("n13", "hentam"), A.w("n13", "Pintu")
    t1, t2, t3 = A.w("n13", "Aku", n=2) - .14, A.w("n13", "Aku", n=3) - .14, k3 - .16
    q, k = .12, 0
    while q < t1 - .25:                                                        # wood that does not give way
        hit(creak(.42, 20 + k, 28, 40), s0 + q, -20, .2, "hall", .25)
        hit(rattle(60 + k, 3), s0 + q + .16, -16, .3, "hall", .25)
        q += .84
        k += 1
    for i in range(4):
        hit(knock(i), s0 + t1 + max(.10, k1 - t1 - .12) + i * .27, -9 - (i % 2), .1, "hall", .25)
        hit(rattle(70 + i, 1), s0 + t1 + max(.10, k1 - t1 - .12) + i * .27 + .02, -22, .2)
    h1, h2 = t2 + max(.42, k2 - t2 + .10), A.w("n13", "hati") + .10
    for i, h in enumerate((h1, h2)):
        hit(fx.whoosh(.24, 260, 2600, 40 + i), s0 + h - .20, -19, .1)
        hit(slam(6 + i), s0 + h, -10 - (1 - i), .2, "hall", .35)
        hit(rattle(80 + i, 5), s0 + h + .05, -16.5, .3, "hall", .25)
        hit(fx.boom(1.6, 56, 20 + i), s0 + h, -19)
    hit(shatter(5, 12, .30, 380, 1500), s0 + h2 + .01, -14, .1, "hall", .25)   # a leg of the stool
    for q, g in ((.44, -17), (.66, -22), (.82, -27)):
        hit(knock(20 + int(q * 10)), s0 + h2 + q, g, -.3, "hall", .3)
    hit(fx.cloth(38), s0 + t3 + .05, -21)
    hit(knock(31), s0 + t3 + .02, -24, -.4, "hall", .3)
    sniff(s0 + t3 + 1.0, -27, .1, 9)
    # 14 "tolong!" -----------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["tolong"], b["tolong"], b["kebun"]
    t1 = A.w("i04", "Sesiapa") - .14
    hit(rattle(90, 6), s0 + .04, -15, 0, "hall", .3)
    hum(s0, s0 + t1, -30)
    garden(s0 + t1, e0 + .02, 1, 31, fin=.05, fout=.05)
    step = 2 * np.pi / 17
    q, k = t1 + .25, 0
    while q < d["tolong"] - .05:                                                # far away somebody cuts a hedge
        hit(lp(snip(k), 3500), s0 + q, -27, .5, "open", .4)
        q += step
        k += 1
    A, s0, e0 = V["kebun"], b["kebun"], b["rayu"]
    t1, stop = A.w("p01", "Puan") - .52, max(.36, A.s("p01") - .10)
    garden(s0, e0, 1, 32, fin=.05)
    q, k = step / 2, 0
    while q < stop:
        hit(snip(10 + k), s0 + q - .066, -13, -.1, "open", .12)
        q += step
        k += 1
    for k in range(3):
        hit(steps(.1, 9, 120 + k, .4, .2), s0 + t1 - .42 + .24 * k, -17, -.4 + .2 * k, "open", .2)
    tk = A.w("p01", "dikunci")
    hit(rattle(95, 2), s0 + tk + .10, -17, .1, "open", .2)
    hit(fx.clink(31, 1300), s0 + tk + .22, -19, .1, "open", .2)
    A, s0, e0 = V["rayu"], b["rayu"], b["pecah"]
    garden(s0, e0, -3, 33)
    sniff(s0 + .10, -28, .1, 11)
    s0, e0 = b["pecah"], b["cepat"]
    garden(s0, s0 + 4.0, -5, 34, fout=.1)
    hit(breath(.45, True, 31), s0 + .42, -23, .2)
    hit(fx.whoosh(.34, 240, 2200, 33), s0 + 1.28, -20, .2)
    hit(scrape(.24, 14, 1200, 5200), s0 + 1.30 + .20, -15, 0, "open", .15)
    hit(tin(620, 5, .5), s0 + 1.30 + .24, -19, 0, "open", .15)
    hit(creak(.30, 31, 70, 120), s0 + 1.30 + .34, -15, 0, "open", .15)
    hit(creak(.34, 32, 80, 160), s0 + 1.30 + .84, -13, 0, "open", .15)
    hit(tears_out(3), s0 + 2.48, -8.5, 0, "open", .25)
    hit(fx.boom(1.6, 54, 23), s0 + 2.48, -18)
    hit(padlock(7), s0 + 3.40, -8, 0, "open", .25)
    hit(tin(540, 7, .6), s0 + 3.40, -14, 0, "open", .25)
    hit(padlock(8), s0 + 3.74, -17, .1, "open", .25)
    hit(creak(.62, 15, 38, 74), s0 + 4.05, -17, .1, "hall", .3)
    hit(fx.whoosh(.70, 160, 1500, 35, .6), s0 + 4.05, -20)
    hit(fx.sparkle(1.0, 12, 21), s0 + 4.20, -24, 0, "hall", .4)
    garden(s0 + 4.05, b["cepat"] + .3, 3, 35, fin=.15)
    # 15 run -------------------------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["cepat"], b["cepat"]
    te = A.e("p02")
    garden(s0, b["sah"], 0, 36)
    hit(fx.cloth(41), s0 + .15, -24)
    run(s0 + te - .22, b["lari"] - .02, .29, -17, .45, .2, 0, .4, 4)
    s0 = b["lari"]
    run(s0 + .03, s0 + 1.25, .27, -15.5, .45, .2, -.2, .1, 5)
    hit(fx.whoosh(.90, 200, 1500, 36), s0 + 1.10, -23)
    run(s0 + 1.28, s0 + 2.25, .27, -17, .45, .2, 0, 0, 6)
    for k, q in enumerate((1.42, 1.96)):
        hit(breath(.26, k % 2 == 0, 40 + k), s0 + q, -24)
    run(s0 + 2.27, b["selangkah"], .27, -13, .55, 1.0, -.1, .2, 7)
    for k, q in enumerate((2.30, 2.84, 3.2)):
        hit(fx.splash(.50, 30 + k), s0 + q, -14 - 2 * k, (-.2, .2)[k % 2])
    A, s0, e0 = V["selangkah"], b["selangkah"], b["sah"]
    tb = A.w("n14", "aku") - .20
    q, gap, k = .05, .33, 0
    while q < min(tb, e0 - s0 - .8):                                            # slower and slower
        run(s0 + q, s0 + q + .01, gap, -16, .5, .25, 0, 0, 8 + k)
        q += gap
        gap *= 1.16
        k += 1
    bed("city", s0 + tb - .3, b["pulang"], -32, .6, .6, seed=8)
    hit(steps(.1, 9, 79, .7, .2), e0 - .32, -15, 0, "open", .2)                  # the foot comes back
    hit(breath(.50, False, 44), e0 - .20, -24)
    # 16 "aku masih isterinya" -----------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["sah"], b["sah"], b["cukup"]
    t1, t2 = A.w("i06", "isterinya") - .18, A.w("i06", "Apakah") - .24
    garden(s0, e0, -4, 41)
    hit(fx.sparkle(.8, 7, 24), s0 + t1 + .50, -27, .1, "hall", .4)
    heart(s0 + t2 + .10, 4, .78, -21)
    A, s0, e0 = V["cukup"], b["cukup"], b["cinta"]
    t1, t2 = A.w("n15", "Makan") - .16, A.w("n15", "Belanja") - .16
    for i in range(5):                                                           # notes on a table, one by one
        hit(fx.paper(.15, 60 + i), s0 + .10 + .25 * i, -17, -.4 + .2 * i, "room", .2)
    hit(fx.whoosh(.22, 350, 2400, 37), s0 + t1 - .11, -26)
    hit(fx.clink(41, 1500), s0 + t1 + .16, -19, -.1, "room", .2)
    hit(fx.clink(42, 1900), s0 + t1 + .52, -23, .2, "room", .2)
    hit(fx.whoosh(.22, 350, 2400, 38), s0 + t2 - .11, -26)
    hit(fx.coins(5, .6, 4), s0 + t2 + .30, -23, .1)
    hit(fx.puff(9), s0 + t2 + .22, -23)
    A, s0, e0 = V["cinta"], b["cinta"], b["tanya"]
    t1, tc, tp = A.w("n16", "Adakah") - .22, A.w("n16", "cinta"), A.w("n16", "tertekan")
    hum(s0, s0 + t1, -28)
    hit(fx.rumble(1.8, 5), s0 + tp - .30, -20)
    hit(slam(9), s0 + tp + .20, -22, 0, "hall", .6)
    bed("rain", s0 + t1, e0, -20, .12, .3, seed=14)
    bed("patter", s0 + t1, e0, -23, .12, .3, seed=15)
    hit(fx.puff(12), s0 + tc - .02, -15)
    hit(fx.hiss(.5, 9), s0 + tc + .03, -26)
    A, s0 = V["tanya"], b["tanya"]
    garden(s0, b["pulang"], -3, 43)
    for q in (-.15, .38):
        hit(fx.cloth(50 + int(q * 10)), s0 + A.s("a08") + q, -22)
    A, s0, e0 = V["balik"], b["balik"], b["pulang"]
    t1 = A.w("i07", "Kita") - .26
    hit(fx.cloth(52), s0 + .10, -24)
    run(s0 + t1 + .25, e0, .56, -20, .4, .25, 0, -.4, 21)
    # 17 the ashes --------------------------------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["pulang"], b["abu"]
    run(s0 + .10, s0 + 2.15, .56, -19, .4, .25, 0, -.1, 22)
    bed("wind", s0 - .2, b["marah"], -27, .4, .4, seed=45, lo=220, hi=900)
    bed("birds", s0, s0 + 2.2, -35, .3, .4, seed=46, n=2)
    burn(s0 + .9, b["marah"] + .1, -34, 1.2, .3, 31, snaps=9)
    for k, q in enumerate((2.18, 2.55, 2.90)):
        hit(fx.paper(.24, 70 + k), s0 + q, -22 + k, -.6 + .25 * k)
    hit(scrape(.22, 41, 1500, 5000), s0 + 3.02, -21, .1)
    hit(fx.boom(1.8, 46, 25), s0 + 3.22, -19)
    A, s0 = V["abu"], b["abu"]
    hit(fx.paper(.42, 74), s0 + .42, -17, 0, "room", .15)
    hit(fx.drip(480, 13, False), s0 + A.e("a09") + .35, -23, 0, "hall", .3)
    sniff(s0 + A.e("a09") + .60, -26, 0, 14)
    A, s0, e0 = V["marah"], b["marah"], b["tekad"]
    t1, tk = A.w("n17", "Dia", n=2) - .16, A.w("n17", "KITA")
    burn(s0, e0, -26, .1, .1, 32, snaps=11)
    bed("wind", s0, e0, -30, .3, .3, seed=47, lo=200, hi=800)
    for k in range(3):                                                           # her palm over the yellow patch
        hit(scrape(.24, 50 + k, 1100, 4200), s0 + t1 + .36 + .23 * k, -20, (-.2, .2)[k % 2])
    hit(fx.puff(14), s0 + t1 + .50, -23)
    hit(fx.boom(2.6, 50, 26), s0 + tk, -11)
    hit(fx.thunder(3.6, 12, .5), s0 + tk + .02, -14)
    heart(s0 + tk + .55, 3, .52, -14)
    # 18 "cukup" -----------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["tekad"], b["tekad"], b["pecut"]
    t0, tp, tj = max(.30, A.s("i08") - .05), A.w("i08", "Pegang") - .30, A.w("i08", "Jangan") - .22
    bed("wind", s0, b["jalan"], -26, .2, .6, seed=48, lo=240, hi=1000)
    burn(s0, s0 + tp, -27, .1, .2, 33, snaps=10)
    hit(scrape(.46, 55, 600, 3400), s0 + t0 - .04, -16, .1, "open", .2)
    hit(tin(182, 11), s0 + t0 + .10, -15, .1, "open", .3)
    hit(tin(388, 12, .6), s0 + t0 + .36, -19, .1, "open", .3)
    hit(fx.puff(16), s0 + t0 + .22, -17, .1)
    hit(fx.whoosh(.46, 240, 2400, 41), s0 + t0 + .04, -18, .1)
    hit(fx.cloth(55), s0 + max(tp + .55, A.w("i08", "tangan")) + .34, -21)
    go = tj + max(.35, A.w("i08", "belakang") - tj - .25)
    run(s0 + go, e0, .29, -16, .5, .3, 0, .4, 24)
    # 19 not this time --------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["pecut"], b["pecut"], b["jalan"]
    ts = A.w("n18", "aku") - .30
    t1 = min(1.30, ts * .42)
    t2 = max(t1 + .7, ts - .05)
    cross = max(.55, A.w("n18", "berhenti") - t2 - .10)
    run(s0 + .02, s0 + t1, .24, -13.5, .5, .25, -.3, .1, 25)
    hit(fx.whoosh(1.0, 220, 1900, 42), s0 + .02, -20, -.2)
    run(s0 + t1, s0 + t2, .24, -14.5, .5, .25, 0, 0, 26)
    hit(fx.riser(max(.8, t2 - t1), 7), s0 + t1, -19)
    q, k = t1 + .1, 0
    while q < t2 - .2:
        hit(breath(.22, k % 2 == 0, 60 + k), s0 + q, -23)
        q += .30
        k += 1
    heart(s0 + t2 + .06, max(1, int((cross - .2) / .40)), .40, -11.5, .8)
    hit(steps(.1, 9, 140, .9, .8), s0 + t2 + cross, -9, 0, "open", .25)
    hit(fx.splash(.75, 41), s0 + t2 + cross + .05, -12)
    hit(fx.boom(2.4, 52, 27), s0 + t2 + cross, -14)
    hit(fx.sparkle(1.2, 14, 27), s0 + t2 + cross + .10, -21, 0, "hall", .4)
    hit(steps(.1, 9, 141, .7, .8), s0 + t2 + cross + .56, -12, .1, "open", .25)
    hit(fx.splash(.6, 42), s0 + t2 + cross + .60, -15, .1)
    run(s0 + t2 + cross + .87, e0, .26, -15, .5, .5, .1, .3, 27)
    bed("city", s0 + t2 + cross, e0 + 1.0, -28, .2, .8, seed=12)
    # 20 the road, the rain -----------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["jalan"], b["jalan"]
    bed("rain", s0 - .2, total, -20, .8, .7, seed=51)
    bed("wind", s0, total, -29, .4, .8, seed=52)
    run(s0 + .15, total - .8, .74, -23, .4, .9, -.1, .1, 30)
    hit(fx.thunder(4.6, 15, .35), s0 + A.e("a10") + .75, -17)
    hit(fx.thunder(3.6, 18, .3), b["endcard"] + 3.4, -19)
