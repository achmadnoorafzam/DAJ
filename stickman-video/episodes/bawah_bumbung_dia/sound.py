"""What is heard besides voice and music, against the picture. See audio/foley.py for the desk and audio/sfx.py for the sounds.

Two houses, two sounds. The old one: crickets, a roof that drips, coins in a tin. His: a hollow hum, keys, a bolt, a padlock, a
door that falls shut. The old umbrella opens at the very end - and with it, for a moment, the rain of those days comes back."""
import numpy as np
from scipy import signal
import sfx as fx
from sfx import SR, T, bp, fade, hp, lp, modal, nz, pan, put, rs


# ------------------------------------------------------------------ sounds that belong to this story
def keys(seed=0, n=5, d=.26):
    """A bunch of keys in a hand."""
    r = rs(seed)
    out = np.zeros(int((d + .32) * SR))
    for i in range(n):
        f = r.uniform(2300, 5000)
        put(out, nz(modal((f, f * 1.47, f * 2.13), (.05, .034, .02), (1, .8, .5), .26, seed * 31 + i)), r.uniform(0, d) if i else 0, r.uniform(.4, 1))
    return nz(out)


def bolt(seed=0):
    """A lock turns: the bolt slides and falls into place."""
    r = rs(seed)
    x = np.zeros(int(.45 * SR))
    n = int(.10 * SR)
    put(x, nz(bp(r.standard_normal(n), 900, 4200)) * np.linspace(.2, 1, n), 0, .30)
    put(x, nz(modal((310, 720, 1490, 2630), (.05, .036, .022, .012), (1, .8, .55, .3), .25, seed)), .10, 1.0)
    put(x, nz(modal((1900, 3100, 4700), (.012, .008, .005), (1, .7, .4), .06, seed + 1, .0003)), .104, .5)
    return nz(x)


def padlock(seed=0):
    """A padlock snaps shut: heavy, close, final."""
    x = np.zeros(int(1.1 * SR))
    put(x, nz(modal((540, 1130, 2210, 3480, 5120), (.11, .08, .05, .03, .015), (1, .8, .6, .45, .3), .7, seed, .0003)), 0, 1.0)
    put(x, nz(modal((1650, 2900), (.012, .008), (1, .6), .05, seed + 1, .0002)), .055, .7)
    n = int(.12 * SR)
    put(x, nz(lp(rs(seed).standard_normal(n), 260)) * np.exp(-np.arange(n) / SR / .025), 0, .9)
    return nz(x)


def handle(seed=0):
    """A door handle, pressed down and let go."""
    x = np.zeros(int(.5 * SR))
    put(x, nz(modal((820, 1710, 2900), (.022, .015, .008), (1, .7, .4), .1, seed, .0004)), 0, .8)
    put(x, nz(modal((640, 1390, 2450), (.028, .018, .01), (1, .7, .4), .12, seed + 1, .0004)), .20, 1.0)
    return nz(x)


def rattle(seed=0, n=5):
    """A locked door that does not give way."""
    r = rs(seed)
    x = np.zeros(int(.7 * SR))
    for i in range(n):
        q = i * .065 + r.uniform(0, .012)
        put(x, nz(modal((128, 236, 410, 880), (.05, .04, .025, .012), (1, .8, .5, .3), .16, seed + i)), q, r.uniform(.5, 1))
        put(x, nz(modal((1300, 2300), (.012, .008), (1, .6), .05, seed + 9 + i, .0003)), q + .012, r.uniform(.15, .3))
    return nz(x)


def slam(seed=0):
    """A heavy door, thrown shut."""
    t = T(1.0)
    r = rs(seed)
    x = np.sin(2 * np.pi * (74 * t - 36 * t * t)) * np.exp(-t / .11)
    x += .9 * nz(bp(r.standard_normal(len(t)), 260, 1900)) * np.exp(-t / .045)          # the part that a phone can play
    x += .8 * nz(modal((214, 347, 561, 842, 1290), (.13, .10, .07, .045, .03), (1, .9, .8, .5, .3), 1.0, seed + 5, .0006))[:len(t)]
    x += .30 * nz(bp(r.standard_normal(len(t)), 180, 760)) * np.exp(-t / .15)
    for i, q in enumerate((.05, .085, .13, .19)):
        put(x, modal((410, 980, 1760), (.03, .02, .012), (1, .6, .4), .15, seed + i), q, .20 * (1 - i * .2))
    return nz(np.tanh(1.6 * x))


def creak(d=.55, seed=0, f0=46, f1=88):
    """An old hinge."""
    t = T(d)
    r = rs(seed)
    k = t / d
    f = f0 + (f1 - f0) * np.sin(np.pi * .5 * k) + 7 * np.sin(2 * np.pi * 3.1 * t + seed)
    p = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) ** 9
    x = nz(bp(p, 420, 900, 1)) + .8 * nz(bp(p, 1200, 1900, 1)) + .4 * nz(bp(p, 2500, 3600, 1)) + .05 * r.standard_normal(len(t))
    return fade(nz(x * np.sin(np.pi * np.clip(k, 0, 1)) ** .7), .02, .06)


def shatter(seed=0, n=26, d=.9, lo=1900, hi=6800):
    """Glass - or lower: porcelain - breaks on the floor, and the pieces dance on."""
    r = rs(seed)
    out = np.zeros((int((d + .5) * SR), 2))
    m = int(.10 * SR)
    b = nz(hp(r.standard_normal(m), 1500 if lo > 1500 else 600)) * np.exp(-np.arange(m) / SR / .018)
    put(out, np.stack([b, b], 1), 0, .8)
    for i in range(n):
        f = r.uniform(lo, hi)
        q = 0.0 if i < 5 else d * r.uniform(0, 1) ** 1.7
        x = nz(modal((f, f * 1.53, f * 2.27), (.055, .034, .016), (1, .7, .4), .32, seed * 7 + i, .0004))
        put(out, pan(x, r.uniform(-.6, .6)), q, .9 if i < 5 else r.uniform(.15, .6) * (1 - q / (d * 1.3)))
    return nz(out)


def crumple(d=.6, seed=0):
    """Paper, crushed in a fist."""
    r = rs(seed)
    x = np.zeros(int((d + .1) * SR))
    for _ in range(int(d * 90)):
        q, n = d * r.uniform(0, 1), max(96, int(r.uniform(.002, .011) * SR))
        put(x, nz(bp(r.standard_normal(n), 1400, 8200, 1)) * np.hanning(n), q, r.uniform(.15, 1) * np.sin(np.pi * min(1, .1 + .9 * q / d)))
    return nz(x)


def scribble(d, seed=0):
    """A crayon on paper."""
    t = T(d)
    e = np.abs(np.sin(np.pi * 4.1 * t + .6 * np.sin(2.3 * t))) ** .7 * (.7 + .3 * np.sin(11 * t))
    return fade(nz(bp(rs(seed).standard_normal(len(t)), 1100, 5200, 1) * e), .02, .03)


def curtain(d=1.2, seed=0):
    """A heavy curtain is drawn: cloth, and rings on a rod."""
    t = T(d)
    r = rs(seed)
    x = nz(bp(r.standard_normal(len(t)), 420, 4600, 1)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8 * .55
    for i in range(int(d * 11)):
        f = r.uniform(2500, 3900)
        put(x, nz(modal((f, f * 1.6), (.016, .01), (1, .5), .07, seed + i, .0004)), min(d - .08, (i + r.uniform(0, .5)) * d / (d * 11)), r.uniform(.08, .24))
    return nz(x)


def drum(hard=False, seed=0):
    """A kompang at a wedding: 'bung' with the palm, 'pak' with the fingers."""
    r = rs(seed)
    if hard:
        x = nz(modal((342, 618, 955, 1490), (.045, .036, .02, .012), (1, .9, .7, .4), .3, seed, .0006))
        n = int(.05 * SR)
        put(x, nz(bp(r.standard_normal(n), 1100, 6000)) * np.exp(-np.arange(n) / SR / .008), 0, .5)
    else:
        x = nz(modal((122, 208, 318, 446), (.15, .08, .045, .03), (1, .6, .35, .2), .5, seed, .0010))
        n = int(.05 * SR)
        put(x, nz(lp(r.standard_normal(n), 1200)) * np.exp(-np.arange(n) / SR / .010), 0, .35)
    return nz(x)


def car_leaves(d=1.7, seed=0):
    """A big car pulls away and is gone."""
    t = T(d)
    r = rs(seed)
    v = np.interp(t, (0, .25 * d, d), (.25, .75, 1))
    x = signal.sawtooth(2 * np.pi * np.cumsum(32 + 38 * v) / SR) + .6 * signal.sawtooth(2 * np.pi * np.cumsum(64 + 76 * v) / SR, .6)
    k = np.interp(t, (0, .12 * d, .45 * d, d), (.2, 1, .55, 0))
    m = nz(lp(x, 360)) * k + .5 * nz(bp(r.standard_normal(len(t)), 700, 4600, 1)) * k * np.interp(t, (0, .2 * d, d), (.2, 1, 1))
    a = (np.interp(t, (0, d), (.1, -.8)) + 1) * np.pi / 4
    return fade(nz(np.stack([m * np.cos(a), m * np.sin(a)], 1)), .05, .2)


def breath(d=.5, inn=True, seed=0):
    """One breath."""
    t = T(d)
    lo, hi = (1000, 3900) if inn else (450, 2300)
    return fade(nz(bp(rs(seed).standard_normal(len(t)), lo, hi, 1) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4), .04, .08)


def coin_roll(d=1.0, seed=0):
    """A coin rolls over tiles."""
    t = T(d)
    r = rs(seed)
    f = np.interp(t, (0, d), (24, 13))
    e = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 3
    x = nz(bp(r.standard_normal(len(t)), 2600, 7600, 1) * (.25 + e))
    return fade(x * np.interp(t, (0, .25 * d, d), (.3, 1, .75)), .05, .03)


def coin_settles(d=.95, seed=0):
    """... and lies down, faster and faster."""
    x = np.zeros(int((d + .2) * SR))
    q, gap, k = 0.0, .085, 0
    while q < d:
        f = 3300 + 40 * (k % 2)
        put(x, nz(modal((f, f * 1.58, f * 2.4), (.05, .035, .02), (1, .7, .4), .14, seed + k % 5)), q, 1 - .8 * q / d)
        q += gap
        gap = max(.018, gap * .93)
        k += 1
    return nz(x)


def effects(F):
    b, d, V = F.b, F.d, F.V                              # start and length of each shot, word times inside each shot
    bed, hit, heels, steps = F.bed, F.hit, F.heels, fx.steps
    total = F.tl.total

    def hum(t0, t1, g=-33, seed=3):
        """The hollow air of a very big house."""
        bed("wind", t0, t1, g, .3, .3, seed=seed, lo=60, hi=230)

    def clock(t0, t1, g=-28, step=1.0):
        for k in range(int((t1 - t0) / step) + 1):
            hit(fx.tick(k % 2 == 0, k), t0 + k * step, g, -.3, "hall", .7)

    def heart(t0, n, gap=.62, g=-15, up=0.0):
        for k in range(n):
            hit(fx.heartbeat(k), t0 + k * gap, g + up * k)

    # 1 the promise ------------------------------------------------------------------------------------------------
    s0, e0 = b["janji"], b["sorok"]
    bed("birds", 0, e0, -34, .05, .05, seed=2, n=3)
    hit(fx.fwap(5), .02, -21, -.2, "open", .2)
    hit(fx.sparkle(1.0, 12, 3), .10, -25, -.1, "hall", .35)
    for k, x in enumerate("b.ppb.p.b.ppb.p."):                       # kompang
        if x != ".":
            hit(drum(x == "p", k), .06 + k * .205, -24 if x == "b" else -28, .35 if x == "p" else -.3, "open", .25)
    hit(fx.riser(1.0, 3), e0 - 1.0, -23)
    # 2 what became of it ------------------------------------------------------------------------------------------
    A, s0, e0 = V["sorok"], b["sorok"], b["title"]
    tc = A.w("n02", "anak") - .14
    hum(s0, e0, -31)
    hit(fx.boom(2.0, 50, 2), s0 + .02, -14)
    hit(fx.engine(2.0, 1.6, 3), s0 - .05, -11)
    F.footsteps("sorok", -23, hard=.2, rev="hall", only=("girl_school",))
    hit(fx.cloth(4), s0 + tc - .20, -23, .2)
    hit(handle(3), s0 + tc - .06, -17, .5, "hall", .3)
    hit(creak(.5, 2), s0 + tc + .12, -23, .5, "hall", .35)
    for k, q in enumerate((.46, .88, 1.30)):
        hit(steps(.1, 9, 40 + k, .85), s0 + tc + q, -12.5, .5 - .15 * k, "hall", .35)
    heart(s0 + tc + .30, int((d["sorok"] - tc - .3) / .56), .56, -17, 1.0)
    # 3 title --------------------------------------------------------------------------------------------------------
    s0 = b["title"]
    bed("rain", s0, b["dulu"] + .30, -17, .02, .4, seed=3)
    bed("wind", s0, b["dulu"], -29, .1, .4, seed=4)
    hit(padlock(2), s0 + .02, -14, 0, "hall", .4)
    hit(fx.thunder(4.2, 5, .85), s0 + .04, -12)
    hit(fx.thunder(3.2, 9, .5), s0 + .44, -14)
    hit(fx.boom(2.2, 52, 4), s0 + .06, -17)
    # 4 the film before this one ----------------------------------------------------------------------------------------
    A, s0, e0 = V["dulu"], b["dulu"], b["adik"]
    tc, tp = A.w("n03", "Bila") - .16, A.w("n03", "payungkan", n=2)
    bed("rain", s0, s0 + tc + .10, -22, .3, .1, seed=5)
    bed("patter", s0, s0 + tc, -25, .3, .1, seed=6)
    hit(fx.whoosh(.34, 250, 2600, 21), s0 + tc - .18, -22)
    bed("rain", s0 + tc, e0 + .1, -21, .05, .2, seed=7)
    bed("city", s0 + tc, e0, -31, .1, .2, seed=4)
    heels("dulu", tc + .85, tp + .60, 56, 200, -24, .8, .2, "open", 31)
    A, s0, e0 = V["adik"], b["adik"], b["cerai"]
    bed("rain", s0 - .1, e0 + .1, -18, .2, .5, seed=8)
    bed("patter", s0, e0, -20, .3, .5, seed=9)
    hit(fx.cloth(51), s0 + A.e("a01") + .30, -27)
    # 5 the letter --------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["cerai"], b["cerai"], b["pergi"]
    tc = A.w("n04", "diceraikan") - .08
    hit(fx.paper(.6, 5), s0 + .02, -18, .1, "room", .2)
    clock(s0 + .9, s0 + tc - .1, -30, .5)
    q, gap, k = 0.0, .24, 0
    while q < 1.6:                                                    # the ring dances on the table
        hit(fx.ring(2950 + 60 * (k % 2), .55, 3 + k), s0 + tc + q, -18 - 7 * q, .15, "hall", .25)
        q += gap
        gap = max(.045, gap * .84)
        k += 1
    hit(fx.drip(480, 3, False), s0 + A.e("n04") + .20, -22, -.2)
    # 6 away ----------------------------------------------------------------------------------------------------------------
    s0, e0 = b["pergi"], b["pulang"]
    bed("city", s0 - .1, e0 + .2, -29, .3, .4, seed=6)
    bed("rain", s0 - .1, e0 + .2, -27, .3, .4, seed=10)
    F.footsteps("pergi", -27, hard=.3, wet=.6, only=("wife", "girl_school"))
    F.footsteps("pergi", -30, hard=.7, wet=.5, only=("hub_rich", "woman"))
    # 7 the old house -----------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["pulang"], b["pulang"], b["tangis"]
    tb, tp = A.w("n05", "beg") - .55, A.w("n05", "dan") - .10
    bed("crickets", s0 - .1, b["kuih"] + .2, -35, .4, .4, seed=3)
    hit(creak(.45, 5, 60, 110), s0 + .05, -29, -.6, "room", .25)
    F.footsteps("pulang", -26, hard=.3, rev="room")
    hit(fx.cloth(11), s0 + tb + .38, -22, .1)
    hit(fx.puff(3), s0 + tb + .42, -23, .1)
    hit(fx.cloth(12), s0 + tp - .02, -27, -.1)
    hit(fx.click(4), s0 + tp + 1.10, -14, .3, "room", .25)
    hit(fx.paper(.25, 2), s0 + tp + 1.16, -26, .3)
    # 8 she thinks nobody hears ---------------------------------------------------------------------------------------------------
    A, s0 = V["tangis"], b["tangis"]
    tc = A.w("n06", "anak") - .10
    for k, q in enumerate((.35, 1.55, 2.75)):                          # breath that catches
        if q < tc - .5:
            hit(breath(.30, True, k), s0 + q, -31, .3, "room", .2)
            hit(breath(.22, True, k + 5), s0 + q + .30, -33, .3, "room", .2)
    hit(fx.drip(420, 5, False), s0 + tc + 2.30, -30, -.2)
    # 9 work ------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["kuih"], b["kuih"], b["datang"]
    t2, t3 = A.w("n07", "tetap") + .10, A.w("n07", "dan") - .16
    hit(fx.hiss(.40, 4), s0 + .28, -14, -.2)
    bed("wind", s0 + .5, s0 + t2, -26, .2, .1, seed=8, lo=70, hi=380)
    bed("sizzle", s0 + .8, s0 + t2, -34, .4, .1, seed=2)
    hit(fx.whoosh(.28, 300, 2400, 22), s0 + t2 - .14, -27)
    q, k = t2 + .15, 0
    while q < t3 - .1:
        hit(fx.cloth(60 + k), s0 + q, -28, .1 - .2 * (k % 2), "room", .15)
        if k % 2:
            hit(fx.pop(430 + 40 * (k % 5), k), s0 + q + .30, -31, .1)
        q += .40
        k += 1
    hit(fx.whoosh(.28, 300, 2400, 23), s0 + t3 - .14, -27)
    bed("birds", s0 + t3, e0 + .2, -31, .1, .3, seed=5, n=4)
    for i in range(4):
        hit(fx.ring(3500 + 300 * i, .18, i), s0 + t3 + .85 + .13 * i, -24, .45, "room", .25)
    # 10 the other man -----------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["datang"], b["datang"], b["manis"]
    t1 = A.w("n08", "seorang") - .30
    bed("birds", s0, b["emas"] - .1, -32, .2, .3, seed=11, n=14)
    hit(fx.engine(min(1.5, t1), min(1.15, t1 * .78), 7), s0 - .05, -18)
    hit(fx.splash(.6, 2), s0 + .22, -15, -.1)
    hit(fx.door(3), s0 + t1 + .04, -14, .3, "open", .15)
    for k, q in enumerate((.42, .90, 1.35)):
        hit(steps(.1, 9, 60 + k, .8), s0 + t1 + q, -17 - 2 * k, .1, "open", .15)
    hit(fx.click(6), s0 + t1 + .75, -28)
    hit(fx.cloth(13), s0 + t1 + .72, -28)
    A, s0 = V["manis"], b["manis"]
    F.footsteps("manis", -26, hard=.6)
    hit(fx.sparkle(.8, 9, 5), s0 + A.w("b01", "lagi") + .14, -25, .1, "hall", .3)
    # 11 every morning -------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["setiap"], b["setiap"], b["emas"]
    t1, t2 = A.w("n09", "Setiap", n=2) - .16, A.w("n09", "dia", n=2) + .22
    hit(fx.paper(.3, 21), s0 + .55, -25, .1)
    for k, q in enumerate((.88, 1.12, 1.36)):
        if q < t1 - .1:
            hit(fx.puff(k), s0 + q, -27, .2)
    hit(fx.whoosh(.26, 350, 2600, 24), s0 + t1 - .13, -26)
    hit(fx.cloth(16), s0 + t1 + .55, -26, .1)
    hit(fx.sparkle(.6, 7, 8), s0 + t1 + .62, -28, .1, "hall", .3)
    hit(fx.whoosh(.26, 350, 2600, 25), s0 + t2 - .13, -26)
    for q in (.30, 1.55):
        if t2 + q < d["setiap"]:
            hit(fx.whoosh(.62, 220, 1700, 26), s0 + t2 + q, -24)
    # 12 his umbrella ---------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["emas"], b["emas"], b["takut"]
    tb = A.w("b02", "Biar") - .10
    bed("rain", s0 - .05, e0 + .2, -19, .3, .4, seed=12)
    bed("patter", s0, e0 + .1, -23, .3, .4, seed=13)
    F.footsteps("emas", -25, hard=.6, wet=1, only=("bos",))
    hit(fx.whoosh(.7, 180, 1500, 27), s0 + tb - .05, -25)
    bed("patter", s0 + tb + .5, e0, -21, .3, .3, seed=14)
    hit(fx.sparkle(.9, 10, 9), s0 + tb + .70, -27, .1, "hall", .35)
    # 13 may she believe it? ------------------------------------------------------------------------------------------------------------------
    A, s0 = V["takut"], b["takut"]
    bed("crickets", s0, b["lamar"] - .1, -35, .4, .4, seed=6)
    ta, tk = A.w("n10", "percaya") - .75, A.w("n10", "ditinggalkan") - .55
    hit(fx.sparkle(.9, 8, 10), s0 + ta, -30, -.1, "hall", .4)
    bed("rain", s0 + ta + .2, s0 + tk + .1, -31, .4, .2, seed=15)
    x = fx.whoosh(.8, 160, 900, 28, .7)
    hit(x, s0 + tk - .30, -24)
    hit(fx.boom(1.6, 48, 5), s0 + tk + .20, -21)
    # 14 the torn shoe ------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["kasut"], b["kasut"]
    tc = A.w("n12", "nampak") - .30
    bed("roof", s0, b["lamar"], -33, .5, .3, seed=4)
    q, k = .0, 0
    while q < tc:
        hit(fx.drip(700 - 30 * (k % 3), k), s0 + q + .02, -24, .3, "room", .3)
        q += 1.2
        k += 1
    hit(fx.cloth(17), s0 + A.e("n12") - .35, -29)
    hit(fx.drip(500, 9, False), s0 + A.e("n12") + .45, -20, 0, "room", .3)
    # 15 yes --------------------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["lamar"], b["lamar"]
    bed("crickets", s0 - .1, b["nikah"], -35, .4, .1, seed=8)
    bed("birds", s0, b["panggil"], -37, .4, .3, seed=13, n=3)
    hit(fx.cloth(18), s0 + .10, -25, .2)
    hit(fx.click(8), s0 + .62, -16, .1)
    hit(fx.sparkle(.9, 10, 11), s0 + .90, -25, .1, "hall", .35)
    A, s0 = V["panggil"], b["panggil"]
    hit(fx.cloth(19), s0 + A.e("a03") + .62, -28, -.1)
    A, s0 = V["terima"], b["terima"]
    ts = A.w("i01", "saya", n=2)
    hit(fx.whoosh(.8, 180, 1400, 29), s0 + ts - .25, -25, .3)
    hit(fx.sparkle(1.0, 12, 12), s0 + ts + .50, -25, .1, "hall", .4)
    # 16 the wedding, and a lock ------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["nikah"], b["suri"]
    t1, t2, t3 = 2.75, 4.15, 5.10
    for k in range(20):                                                 # kompang, all of them
        x = "b.pbp.pbb.pbp.pb"[k % 16]
        q = .02 + k * .205
        if x != "." and q < t2 - .1:
            g = -16.5 if q < t1 else -20
            hit(drum(x == "p", k), s0 + q, g if x == "b" else g + .5, (.45, -.45)[k % 2], "open", .3)
            hit(drum(x == "p", k + 40), s0 + q + .012, g - 5, (-.6, .6)[k % 2], "open", .4)
    bed("birds", s0, s0 + t1, -33, .1, .2, seed=15, n=3)
    hit(fx.sparkle(1.2, 16, 13), s0 + .10, -23, 0, "hall", .35)
    hit(fx.ring(2900, 1.0, 9), s0 + t1 + .88, -17, .1, "hall", .35)
    hit(fx.riser(1.0, 5), s0 + t2 + .26 - 1.0, -20)
    hit(padlock(1), s0 + t2 + .265, -6.5, 0, "hall", .4)
    hit(fx.boom(2.6, 48, 6), s0 + t2 + .27, -13)
    hum(s0 + t2 + .3, e0, -27)
    hit(creak(.7, 7, 34, 60), s0 + t3 + .05, -25, .3, "open", .4)
    hit(slam(5), s0 + t3 + .62, -20, .2, "open", .5)
    # 17 his roof -------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["suri"], b["suri"], b["sayang"]
    tk, t1 = A.w("b04", "tak"), A.w("b04", "Duduk") - .22
    hum(s0, b["sempit"], -34)
    bed("birds", s0, s0 + t1 + .6, -36, .3, .6, seed=17, n=5)
    F.footsteps("suri", -26, hard=.6, rev="hall")
    hit(fx.clink(3, 1900), s0 + tk + .30, -25, .1, "hall", .25)
    hit(fx.cloth(23), s0 + tk + .10, -28)
    span = d["suri"] - .55 - (t1 + .35)
    hit(curtain(span, 3), s0 + t1 + .35, -17, -.2, "hall", .3)
    hit(fx.boom(1.6, 46, 7), s0 + d["suri"] - .55, -19)
    s0 = b["sayang"]
    hit(keys(11, 12, .9), s0 + .12, -32, 0, "room", .2)
    hit(fx.click(12), s0 + 1.20, -20, 0, "hall", .3)
    hit(fx.ring(3300, .7, 12), s0 + 1.24, -27, 0, "hall", .35)
    # 18 locked from outside --------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["kunci"], b["kunci"], b["sempit"]
    t1 = A.w("n14", "pintu") - .12
    hit(handle(5), s0 + .52, -15, .1, "hall", .25)
    hit(rattle(3, 4), s0 + .76, -13, .1, "hall", .3)
    hit(handle(6), s0 + 1.27, -15, .1, "hall", .25)
    if t1 > 1.55:
        hit(rattle(4, 5), s0 + 1.45, -11, .1, "hall", .3)
    bed("birds", s0 + t1, e0, -31, .1, .2, seed=19, n=5)
    hit(padlock(4), s0 + t1 + .02, -17, -.2, "open", .2)
    for k in range(5):
        hit(keys(20 + k, 2, .05), s0 + t1 + .25 + .42 * k, -29 - 1.5 * k, -.2)
        hit(steps(.1, 9, 70 + k, .8), s0 + t1 + .30 + .47 * k, -23 - 1.2 * k, .15 + .08 * k, "open", .25)
    hit(keys(31, 6, .3), s0 + t1 + .60, -19, .3, "open", .25)
    # 19 no air ------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["sempit"], b["sempit"], b["skrin"]
    t1, tk = A.w("n15", "Tapi") - .15, A.w("n15", "susah")
    hum(s0, b["pegang"], -31)
    clock(s0 + .1, s0 + t1 - .1, -20, .5)
    q, k = t1 + .20, 0
    while q < d["sempit"] - .45:
        g = -23 + min(5, 1.5 * k)
        hit(breath(.48, True, k), s0 + q, g, 0, "room", .15)
        hit(breath(.50, False, k), s0 + q + .52, g - 2, 0, "room", .15)
        q += 1.05
        k += 1
    hit(fx.rumble(1.6, 3), s0 + tk - .1, -21)
    hit(slam(9), s0 + d["sempit"] - .32, -19, 0, "hall", .5)
    # 20 "Isteri" -----------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["skrin"], b["skrin"], b["isteri_lain"]
    ti = A.w("n16", "Isteri")
    q, k = .16, 0
    while q < d["skrin"] - .1:
        hit(fx.buzz(min(.62, d["skrin"] - q), k), s0 + q, -21 + (3 if q > ti - .4 else 0), .1, "room", .2)
        hit(rattle(50 + k, 8), s0 + q, -30, .1)
        q += 1.02
        k += 1
    hit(fx.boom(2.0, 50, 8), s0 + ti + .02, -14)
    A, s0 = V["isteri_lain"], b["isteri_lain"]
    t1, te = A.w("n17", "Rupanya") - .15, A.e("n17")
    q, k = .16 - .45 + 1.02, 0
    while q < t1 - .1:
        hit(fx.buzz(min(.62, t1 - q), k + 9), s0 + q, -26, .5, "hall", .4)
        q += 1.02
        k += 1
    q = t1 + .10
    while q < te + .15:
        hit(fx.buzz(min(.62, te + .18 - q), k + 9), s0 + q, -18, .1, "room", .2)
        q += 1.02
        k += 1
    hit(fx.boom(1.8, 46, 9), s0 + t1 + .02, -16)
    hit(fx.click(14), s0 + te + .18, -22)
    # 21 the keys --------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["pegang"], b["pegang"], b["marah"]
    t1, t2, te = A.w("n18", "Tapi") - .12, A.w("n18", "dia") - .15, A.e("n18")
    hum(s0, e0, -32)
    F.footsteps("pegang", -26, hard=.25, rev="hall", only=("wife_rumah", "girl_school"))
    hit(handle(8), s0 + 1.04, -17, .4, "hall", .3)
    hit(rattle(9, 4), s0 + 1.32, -18, .4, "hall", .3)
    q, k = t1, 0
    while q < te + .05:                                                    # they dance on his finger
        hit(keys(40 + k, 4, .12), s0 + q, -19 if q < t2 else -22, .15, "hall", .25)
        q += .643 / 2
        k += 1
    hit(keys(61, 7, .10), s0 + te + .16, -11, .1, "hall", .3)
    hit(fx.cloth(27), s0 + te + .14, -20)
    # 22 every time he comes home ----------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["marah"], b["marah"], b["makan"]
    t1, t2 = A.w("n19", "setiap") + .30, A.w("n19", "marah-marah") - .10
    hum(s0, b["pukul"], -32)
    hit(fx.engine(max(1.5, t1 + .3), max(1.2, t1 - .1), 9), s0 - .05, -18)
    hit(slam(1), s0 + t1 + .18, -10, .4, "hall", .4)
    hit(fx.boom(2.0, 55, 10), s0 + t1 + .20, -16)
    for k in range(3):
        if t1 + .55 + .42 * k < t2 - .1:
            hit(steps(.1, 9, 80 + k, .85), s0 + t1 + .55 + .42 * k, -15, .4 - .1 * k, "hall", .35)
    q, k = t2, 0
    while q < d["marah"] - .05:
        hit(fx.boom(.9, 70 + 6 * (k % 2), 12 + k), s0 + q, -15, 0, "hall", .2)
        hit(fx.whoosh(.22, 300, 3400, 40 + k), s0 + q - .05, -22, (-.3, .3)[k % 2])
        q += .46
        k += 1
    # 23 the plate -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["makan"], b["makan"], b["lukisan"]
    t1 = A.w("b05", "Nasi") - .12
    push = t1 + min(.62, .42 * (d["makan"] - t1))
    hit(steps(.1, 9, 91, .85), s0 + .18, -17, .4, "hall", .35)
    hit(fx.clink(9, 1500), s0 + push + .02, -17, .1, "hall", .2)
    hit(fx.whoosh(.40, 260, 2600, 44), s0 + push - .02, -18, .2)
    hit(shatter(3, 30, 1.0, 900, 3800), s0 + push + .46, -9, .3, "hall", .35)
    # 24 her drawing ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["lukisan"], b["lukisan"], b["air"]
    t1 = A.w("n20", "pada") - .18
    grab, D = max(1.15, t1 - .95), d["lukisan"] - t1
    hit(scribble(.90, 3), s0 + .03, -20, .1, "room", .1)
    for k, q in enumerate((.30, .78)):
        hit(steps(.1, 9, 95 + k, .85), s0 + q, -17, .3, "hall", .4)
    hit(fx.whoosh(.40, 240, 2600, 45), s0 + grab - .02, -19)
    hit(fx.paper(.34, 31), s0 + grab + .03, -13, 0, "hall", .2)
    hit(crumple(.58, 4), s0 + t1 + .02, -10, .15, "hall", .2)
    dr = t1 + min(1.05, .40 * D)
    for q, g in ((.34, -20), (.62, -26), (.86, -31)):
        hit(fx.puff(int(q * 10)), s0 + dr + q, g, -.1, "hall", .3)
        hit(fx.paper(.10, int(q * 20)), s0 + dr + q, g - 3, -.1)
    # 25 a glass of water ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["air"], b["air"]
    F.footsteps("air", -25, hard=.15, rev="hall", only=("girl_school",))
    hit(fx.clink(12, 2100), s0 + A.w("a04", "Adik") + .10, -29, -.1, "hall", .2)
    # 26 "aku bukan ayah kau" ------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["bukan"], b["bukan"], b["halang"]
    t1 = A.w("b06", "Aku", n=1) - .10
    hit(creak(.35, 9, 40, 70), s0 - .02, -20, .3, "hall", .25)
    hit(fx.cloth(29), s0 + .06, -20, .3)
    hit(steps(.1, 9, 99, .9), s0 + .34, -13, .3, "hall", .3)
    hit(fx.splash(.35, 6), s0 + .34, -25, -.1)
    hit(fx.boom(2.0, 48, 14), s0 + t1 + .02, -14)
    hit(fx.whistle(max(1.2, d["bukan"] - t1), 5900), s0 + t1 + .10, -41)
    q, k = t1 + .2, 0
    while q < d["bukan"] - .1:                                                  # the glass trembles in her hands
        hit(fx.clink(k, 2600), s0 + q, -34, -.1)
        q += .185
        k += 1
    # 27 between them ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    s0 = b["halang"]
    F.footsteps("halang", -19, hard=.4, rev="hall", only=("wife_rumah",))
    hit(fx.cloth(30), s0 + .12, -20, -.1)
    # 28 what the wall sees: the blow is only heard, and then nothing ----------------------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["pukul"], b["syukur"]
    hit(fx.whoosh(.36, 220, 3800, 47, .75), s0 + .54, -12)
    x = lp(slam(3), 900)
    hit(nz(x), s0 + .81, -9, 0, "hall", .25)
    hit(fx.boom(2.4, 58, 15), s0 + .81, -12)
    hit(fx.whistle(3.2, 5600), s0 + .95, -36)
    hit(lp(shatter(8, 34, 1.3, 1500, 5200), 4200), s0 + 1.96, -12, 0, "hall", .5)
    heart(s0 + 2.75, 3, .66, -14, -.5)
    # 29 "kau tidak bersyukur?" --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0 = V["syukur"], b["syukur"]
    hum(s0 - .1, b["mahu"] + .2, -30)
    hit(steps(.1, 9, 103, .9), s0 + .12, -14, .2, "hall", .4)
    A, s0 = V["bagi"], b["bagi"]
    t1, t2 = A.w("b08", "bagi", n=1) - .12, A.w("b08", "bagi", n=2) - .12
    hit(fx.drip(460, 11, False), s0 + .52, -23, -.1, "room", .2)
    bed("rain", s0 + t1, s0 + t2 + .05, -18, .08, .08, seed=16)
    hit(fx.thunder(3.6, 7, .55), s0 + t1 + .06, -14)
    q, k = t2 + .35, 0
    while q < d["bagi"] - .05:                                                   # she picks the rice up, grain by grain
        hit(fx.clink(20 + k, 1700), s0 + q, -30, .1, "room", .2)
        q += .42
        k += 1
    A, s0 = V["duit"], b["duit"]
    t1 = A.w("b09", "anak") - .14
    for i in range(17):
        r = np.random.default_rng(i + 3)
        q = -.10 + i * .045 + .34
        if q < t1:
            f = r.uniform(3000, 4900)
            for u, g in ((0, 0), (.40, -5), (.65, -9)):
                if q + u < t1:
                    hit(nz(modal((f, f * 1.58, f * 2.4), (.07, .045, .025), (1, .7, .4), .3, i)), s0 + q + u, -20 + g, r.uniform(-.7, .7), "hall", .25)
    hit(fx.paper(1.1, 41), s0 + .25, -28, -.1)
    hit(coin_roll(.98, 3), s0 + t1, -20, .3, "hall", .2)
    hit(fx.ring(3300, .5, 15), s0 + t1 + .98, -19, .0, "hall", .3)
    hit(coin_settles(.95, 5), s0 + t1 + 1.10, -20, .0, "hall", .3)
    hit(coin_roll(1.0, 6), s0 + t1 + .20, -30, -.2, "hall", .3)
    for k, q in enumerate((1.48, 1.76)):
        hit(steps(.1, 9, 105 + k, .3), s0 + t1 + q, -23, -.1, "hall", .3)
    # 30 "kau mahu apa lagi?" - and the door --------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["lagi"], b["lagi"], b["mahu"]
    t1 = A.e("b10") + .30
    for k in range(4):
        q = t1 - .30 + .40 * k
        hit(steps(.1, 9, 110 + k, .9), s0 + q, -14 - 1.5 * k, .3 + .08 * k, "hall", .4)
    hit(creak(.5, 12, 40, 76), s0 + t1 + .60, -22, .5, "hall", .35)
    hit(slam(2), s0 + t1 + 1.13, -9, .4, "hall", .45)
    hit(fx.boom(2.2, 46, 16), s0 + t1 + 1.14, -18)
    hit(bolt(4), s0 + t1 + 1.55, -11, .4, "hall", .35)
    # 31 what is left --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["mahu"], b["mahu"], b["teduh"]
    hum(s0, b["endcard"] - 3.0, -33)
    hit(lp(car_leaves(1.8, 3), 1500), s0 + .02, -23)
    clock(s0 + .6, s0 + A.w("n21", "anak") - .4, -28, 1.0)
    tp = A.w("n21", "pintu")
    hit(lp(handle(12), 2200), s0 + tp - .06, -17, .4, "hall", .6)
    hit(lp(creak(.6, 14, 38, 70), 2000), s0 + tp + .02, -21, .4, "hall", .6)
    heart(s0 + tp + .10, 2, .5, -19)
    # 32 the old umbrella ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["teduh"], b["rindu"]
    F.footsteps("teduh", -23, hard=.15, rev="hall", only=("girl_school",))
    hit(fx.click(17), s0 + .95, -25, .2, "hall", .3)
    hit(fx.cloth(33), s0 + 1.0, -27, .2)
    hit(fx.fwap(2), s0 + 2.62, -8.5, -.05, "hall", .3)
    bed("patter", s0 + 3.0, b["rindu"] + .8, -34, .8, .8, seed=18)
    # 33 "aku rindu kita yang dulu" ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    A, s0, e0 = V["rindu"], b["rindu"], b["endcard"]
    ta, te = A.s("a05") - .30, A.e("a05")
    hit(fx.paper(.40, 51), s0 + .12, -19, 0, "hall", .2)
    hit(fx.paper(.36, 52), s0 + .62, -21, 0, "hall", .2)
    hit(fx.drip(520, 13, False), s0 + .52 * ta, -25, 0, "hall", .3)
    t2, t3 = te + .95, te + 3.05
    bed("rain", s0 + t2, s0 + t3 + .1, -17, .7, .35, seed=20)                    # the rain of those days, on their umbrella
    bed("patter", s0 + t2 + .1, s0 + t3, -18, .7, .35, seed=21)
    n = total - (s0 + t3)
    x = fx.rain(n + .1, 23)                                                      # out through the bars: rain outside, louder and louder
    k = np.interp(np.arange(len(x)) / SR, (0, .5, 2.6, 4.2, n), (.02, .12, .75, 1, 1))[:, None]
    put(F.amb, x * k + lp(x, 800) * (1 - k) * .10, s0 + t3, 10 ** (-17 / 20))
    bed("wind", s0 + t3 + .5, total, -27, 1.5, .8, seed=22)
    hit(fx.whoosh(1.6, 120, 900, 50, .6), s0 + t3 + .1, -23)
    hit(fx.thunder(4.6, 14, .75), s0 + t3 + 3.52, -11)
    hit(fx.thunder(3.4, 17, .4), s0 + t3 + 3.92, -14)
