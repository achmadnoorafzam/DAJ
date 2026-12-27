"""Puts voice, music and effects together against the timeline.
  mix.py out.wav [--stems dir]     -14 LUFS, true peak below -1 dBTP"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import ndimage, signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import music                                                              # noqa: E402
import sfx as fx                                                          # noqa: E402
import timeline                                                           # noqa: E402
from sfx import SR, pan, put, verb                                        # noqa: E402

M = pyln.Meter(SR)
db = lambda g: 10 ** (g / 20)


def lufs(x):
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    if len(x) < SR * .45:
        x = np.concatenate([x, np.zeros((int(SR * .45) - len(x), 2))])
    return M.integrated_loudness(x)


def shelf(x, f, g, high=True):
    """First-order shelf by band split."""
    b = fx.hp(x, f, 1) if high else fx.lp(x, f, 1)
    return x + b * (db(g) - 1)


def follow(x, att, rel, hop=48):
    """Peak-ish envelope at 1 kHz with separate attack / release."""
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    e = np.sqrt(np.mean(m[:len(m) // hop * hop].reshape(-1, hop) ** 2, 1))
    a, r = np.exp(-1 / (att * SR / hop)), np.exp(-1 / (rel * SR / hop))
    out, y = np.empty(len(e)), 0.0
    for i, v in enumerate(e):
        y = v + (a if v > y else r) * (y - v)
        out[i] = y
    return out


def up(g, n, hop=48):
    return np.interp(np.arange(n), np.arange(len(g)) * hop + hop / 2, g)


def curve(n, *pts):
    ts, vs = zip(*pts)
    return db(np.interp(np.arange(n) / SR, ts, vs))


# ------------------------------------------------------------------ voices
def treat(w):
    """Clean-up, presence, gentle compression and de-essing; ends at -20 LUFS."""
    w = fx.hp(np.asarray(w, float), 78)
    w = w + fx.bp(w, 210, 420, 1) * (db(-2.0) - 1) + fx.bp(w, 2600, 5200, 1) * (db(2.2) - 1)
    w *= db(-20 - lufs(w))
    e = 20 * np.log10(follow(w, .006, .11) + 1e-6)
    w *= db(up(-np.maximum(0, e + 21) * .55, len(w)))
    s = fx.bp(w, 5600, 9800, 2)
    r = 20 * np.log10(follow(s, .002, .05) + 1e-6)
    w = w + s * (db(up(-np.maximum(0, r + 36) * .7, len(w))) - 1)
    for _ in range(3):                                    # tame single peaks here, so the master limiter never dips the music for them
        w *= db(-20 - lufs(w))
        q = ndimage.minimum_filter1d(np.minimum(1, db(-9.5) / np.maximum(np.abs(w), 1e-9)), 193)
        w = w * ndimage.uniform_filter1d(ndimage.minimum_filter1d(q, 97), 97)
    return w


PLACE = {  # line: (pan, reverb, wet)
    "k01": (.18, "open", .07), "k02": (.16, "open", .07), "i01": (-.05, "open", .06), "i02": (-.10, "open", .08), "s01": (.10, "open", .07), "s02": (.05, "hall", .20),
    "i03": (-.14, "open", .12), "s03": (.12, "open", .11), "a01": (.10, "open", .09)}


# ------------------------------------------------------------------ effects against the picture
def effects(tl, n):
    amb, one = np.zeros((n, 2)), np.zeros((n, 2))
    b = {s.name: s.t0 for s in tl.shots}
    d = {s.name: s.d for s in tl.shots}
    V = {s.name: tl.view(s) for s in tl.shots}
    IR = dict(open=fx.room(1.1, 3000, .02, 3), hall=fx.room(2.6, 5200, .025, 4), room=fx.room(.45, 6000, .006, 5))

    def bed(kind, t0, t1, g, fin=.4, fout=.4, **k):
        x = getattr(fx, kind)(t1 - t0, **k)
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        put(amb, fx.fade(x, min(fin, (t1 - t0) / 2), min(fout, (t1 - t0) / 2)), t0, db(g))

    def hit(x, t, g, p=0.0, rev=None, wet=.2):
        if x.ndim == 1:
            x = pan(x, p)
        put(one, verb(x, IR[rev], wet) if rev else x, t, db(g))

    def heels(shot, t0, t1, step, speed, g, p0, p1, rev="open", seed=0):
        q, i = t0, 0
        while q < t1:
            hit(fx.steps(.1, 9, seed + i, 1.0), b[shot] + q, g, p0 + (p1 - p0) * (q - t0) / max(.01, t1 - t0), rev, .25)
            q += step / speed
            i += 1

    # 1 hook ---------------------------------------------------------------------------
    A, s0 = V["hook_a"], 0
    tt, td = A.w("n01", "tolak"), A.w("n01", "demi")
    hit(fx.sparkle(1.0, 9, 3), .02, -27, -.5, "hall", .4)
    hit(fx.coins(9, td, 5), .1, -31, -.5, "hall", .3)
    hit(fx.whoosh(.32, 250, 1800, 1), tt - .20, -22, -.1)
    hit(fx.steps(.9, 2.2, 3), td, -24, .0, "hall", .25)
    hit(fx.pop(520), td + 1.02, -22, .2)
    A, s0 = V["hook_b"], b["hook_b"]
    tk, tp = A.w("n02", "kaya"), A.w("n02", "aku", n=2)
    hit(fx.whoosh(.5, 300, 4200, 2, .8), s0 + tk - .42, -22, .3)
    hit(fx.sparkle(.8, 14, 4), s0 + tk - .05, -20, .3, "hall", .35)
    hit(fx.coins(8, .6, 8), s0 + tk + .05, -25, .4, "hall", .25)
    heels("hook_b", tk + .15, tk + .72, 52, 300, -21, .8, .5, "hall", 11)
    hit(fx.boom(2.2, 58, 1), s0 + tp + .02, -13)
    bed("rain", s0 + tp - .1, b["title"], -21, .6, .02, seed=2)
    hit(fx.thunder(3.4, 5, .25), s0 + tp + .45, -17)
    # 2 title ---------------------------------------------------------------------------
    s0 = b["title"]
    bed("rain", s0, b["leak"] + .35, -13, .02, .5, seed=3)
    bed("patter", s0 + .55, b["leak"] + .2, -17, .1, .4, seed=4)
    hit(fx.fwap(1), s0 + .40, -7, 0, "open", .18)
    for i in (0, 1):
        hit(fx.pop(300 + 90 * i), s0 + .58 + .16 * i, -19)
    # 3 poor together ---------------------------------------------------------------------
    A, s0, e0 = V["leak"], b["leak"], b["leak"] + d["leak"]
    bed("roof", s0, e0 + .02, -17, .4, .05, seed=1)
    bed("patter", s0 + .2, e0, -29, .4, .1, seed=5, rate=26)
    for per, ph, g, p, f in ((1.0, .1, -23, -.7, 660), (1.0, .55, -23, .7, 560), (1.0, .8, -29, -.45, 980), (1.0, .3, -29, .45, 1050)):
        for k in range(12):
            q = per * (k + .75 - ph)
            if 0 < q < d["leak"]:
                hit(fx.drip(f * (1 + .05 * ((k * 7) % 3 - 1)), k, g > -25), s0 + q, g, p, "room", .2)
    hit(fx.cloth(4), s0 + A.w("n03", "satu", 5.2) - .1, -27, .1)
    A, s0 = V["work"], b["work"]
    tc = A.w("n04", "balik") - .30
    bed("wind", s0, s0 + tc, -24, .1, .1, seed=3)
    for k in range(9):
        q = .374 + .748 * k
        if q < tc:
            hit(fx.hammer(k), s0 + q, -20, .5, "open", .45)
    hit(fx.steps(tc, 118 / 62, 5), s0 + .1, -21, -.05)
    bed("rain", s0 + tc - .05, b["chores"] + .3, -16, .1, .4, seed=5)
    bed("patter", s0 + tc, b["chores"] + .2, -22, .1, .3, seed=6)
    hit(fx.steps(1.3, 1.9, 6, wet=1), s0 + tc, -22, .35)
    A, s0 = V["chores"], b["chores"]
    t1, t2, t3 = A.w("n05", "Masak", 2.6) - .18, A.w("n05", "basuh", 3.2) - .18, A.w("n05", "jaga", 3.9) - .18
    q, k = .08, 0
    while q < t1 + .3:
        hit(fx.sweep(.42, k), s0 + q, -24, (-.1, .15)[k % 2], "room", .15)
        q += np.pi / 5.2
        k += 1
    for i, (q, p) in enumerate(((t1, -.5), (t2, .5), (t3, -.5))):
        hit(fx.whoosh(.36, 350, 3000, 20 + i, .5), s0 + q - .04, -18, p)
        hit(fx.pop(260 + 60 * i), s0 + q + .24, -25, p)
    bed("sizzle", s0 + t1 + .1, b["dinner"] + .1, -27, .1, .3, seed=2)
    for k in range(7):
        q = t1 + .35 + k * np.pi / 8
        if q < d["chores"]:
            hit(fx.metal(2100, .12, k), s0 + q, -37, -.2)
    hit(fx.cloth(7), s0 + t2 + .25, -24, .2)
    hit(fx.birds(1.4, 5, 3), s0 + t2 + .2, -31)
    A, s0, e0 = V["dinner"], b["dinner"], b["dinner"] + d["dinner"]
    bed("roof", s0, e0 + .1, -23, .4, .4, seed=2)
    for k, (q, p) in enumerate(((.35, -.4), (1.05, 0), (1.9, -.4), (2.6, .05), (3.7, -.4), (4.6, 0))):
        hit(fx.clink(k), s0 + q, -31, p, "room", .2)
    hit(fx.rumble(.8, 2), s0 + A.w("n06", "saya") + 1.0, -23, .25, "room", .1)
    # 4 the rich man -----------------------------------------------------------------------
    A, s0 = V["arrive"], b["arrive"]
    bed("birds", s0, s0 + 2.2, -31, .2, .3, seed=8, n=5)
    bed("wind", s0, b["offer"] + d["offer"], -30, .3, .3, seed=5)
    hit(fx.engine(2.6, 1.95, 1), s0 + .05, -15)
    hit(fx.door(2), s0 + 2.28, -18, .35, "open", .15)
    hit(fx.steps(.9, 2.0, 21), s0 + 2.9, -27, .35)
    A, s0 = V["offer"], b["offer"]
    for i, w in enumerate(("Rumah", "kereta", "emas")):
        hit(fx.pop(380 + 80 * i), s0 + A.w("k01", w) - .04, -20, -.2 + .2 * i)
    hit(fx.click(3), s0 + A.w("k01", "emas") - .2, -24, .2)
    hit(fx.sparkle(.9, 12, 6), s0 + A.w("k01", "emas") - .05, -23, .2, "hall", .3)
    hit(fx.thunder(3.8, 8, .1), s0 + d["offer"] - 1.7, -15)
    s0 = b["offer2"]
    bed("rain", s0 - .35, b["reply"], -14, .4, .03, seed=7)
    hit(fx.fwap(2), s0 - .02, -10, .1, "open", .2)
    bed("patter", s0 + .3, b["reply"], -18, .15, .05, seed=8)
    A, s0 = V["reply"], b["reply"]
    tm = A.w("i01", "Tapi") - .22
    bed("rain", s0, s0 + tm + .35, -18, .02, .5, seed=9)
    bed("patter", s0, s0 + tm + .3, -19, .02, .4, seed=10)
    hit(fx.whoosh(.7, 300, 2600, 30, .6), s0 + tm - .25, -23)
    bed("birds", s0 + tm + .3, b["walkaway"], -33, .2, .2, seed=9, n=4)
    for i in range(3):
        hit(fx.pop(620 + 90 * i), s0 + tm + 1.0 + .22 * i, -30, .0)
    A, s0, e0 = V["walkaway"], b["walkaway"], b["walkaway"] + d["walkaway"]
    ta = A.w("i02", "asalkan")
    bed("rain", s0 - .1, e0 + .35, -13, .3, .5, seed=11)
    hit(fx.fwap(3), s0 + ta - .02, -8, -.35, "open", .2)
    bed("patter", s0 + ta + .3, e0 + .2, -18, .15, .4, seed=12)
    hit(fx.steps(e0 - s0 - ta - .5, 1.75, 31, wet=1), s0 + ta + .55, -21, -.35)
    # 5 always there --------------------------------------------------------------------------
    A, s0 = V["care"], b["care"]
    tc = A.w("n08", "Bila", n=2) - .38
    bed("roof", s0, s0 + tc + .05, -25, .4, .3, seed=4)
    bed("crickets", s0, s0 + tc, -38, .4, .4, seed=2)
    bed("wind", s0 + tc, b["pawn_give"] + .2, -30, .2, .3, seed=7)
    for k in range(3):
        hit(fx.cloth(30 + k), s0 + tc + .35 + 1.396 * k, -33, 0)
    A, s0 = V["pawn_give"], b["pawn_give"]
    tc, tg = A.w("n09", "Supaya") - .18, A.w("n09", "gadaikan")
    for k in range(int(tc / .5)):
        hit(fx.tick(k % 2 == 0, k), s0 + .1 + .5 * k, -29, (-.5, .5)[k % 2], "room", .25)
    hit(fx.ring(2500, .7, 1), s0 + .8, -32, .1, "room", .2)
    hit(fx.ring(2900, 1.2, 2), s0 + tg + .36, -19, .15, "hall", .25)
    hit(fx.paper(.42, 3), s0 + tg + .32, -23, .5)
    hit(fx.paper(.4, 5), s0 + tc + .15, -26)
    bed("wind", s0 + tc, b["rise"], -30, .2, .3, seed=9)
    A, s0 = V["promise"], b["promise"]
    te = A.e("s01")
    bed("crickets", s0, b["rise"], -40, .4, .3, seed=4)
    hit(fx.cloth(41), s0 + te + .25, -25)
    for i in range(3):
        hit(fx.pop(560 + 70 * i), s0 + te + .62 + .2 * i, -31)
    # 6 fortune ----------------------------------------------------------------------------------
    A, s0 = V["rise"], b["rise"]
    t2, t3 = A.w("n10", "kedai") - .10, A.w("n10", "syarikat") - .12
    bed("sizzle", s0 + .1, s0 + t2, -30, .2, .1, seed=6)
    hit(fx.puff(1), s0 + t2 - .03, -15)
    hit(fx.pop(300), s0 + t2, -16)
    hit(fx.ding(1), s0 + t2 + .22, -23, -.2)
    hit(fx.whoosh(.8, 250, 4200, 40, .75), s0 + t3 - .15, -16)
    hit(fx.puff(2), s0 + t3 - .02, -13)
    hit(fx.boom(1.6, 64, 3), s0 + t3 + .02, -17)
    hit(fx.coins(16, 1.3, 9), s0 + t3 + .2, -21, 0, "hall", .2)
    # 7 the cold house -------------------------------------------------------------------------------
    s0, e0 = b["lonely"], b["anniversary"]
    bed("city", s0, e0, -31, .8, .6, seed=6)
    q, k = s0 + .55, 0
    while q < b["ironing"] - .2:
        hit(fx.tick(k % 2 == 0, k), q, -23, .1, "hall", .75)
        q += 1.0
        k += 1
    A, s0 = V["passby"], b["passby"]
    vx = 236 / 68
    x = fx.steps(d["passby"] - .3, vx, 51, 1.0, first=.05)
    w = np.linspace(.75, -.75, len(x))
    x = np.stack([x * np.cos((w + 1) * np.pi / 4), x * np.sin((w + 1) * np.pi / 4)], 1)
    hit(x * np.interp(np.arange(len(x)) / SR, (0, 2.2, d["passby"]), (.45, 1, .5))[:, None], s0, -21, 0, "hall", .45)
    hit(fx.buzz(.26), s0 + .30, -25, .45)
    hit(fx.ding(2), s0 + .62, -29, .4)
    A, s0 = V["ironing"], b["ironing"]
    tk, tg, tb = A.w("n12", "ada") - .55, A.w("n12", "gincu"), A.w("n12", "Bukan") - .30
    hit(fx.hiss(1.0, 1), s0 + .45, -25, .15)
    hit(fx.hiss(.8, 2), s0 + 1.95, -27, .15)
    hit(fx.riser(tg - tk, 3), s0 + tk, -22)
    hit(fx.boom(2.4, 52, 5), s0 + tg - .02, -11)
    for k in range(4):
        q = tb + .05 + .86 * k
        if q < d["ironing"] - .3:
            hit(fx.heartbeat(k), s0 + q, -14 - k)
    # 8 anniversary -------------------------------------------------------------------------------------
    A, s0 = V["anniversary"], b["anniversary"]
    tc = A.w("n13", "aku", 2) - .30
    hit(fx.paper(.45, 9), s0 + .35, -31, .3)
    hit(fx.metal(1250, .5, 3), s0 + tc * .60, -27, .1, "room", .25)
    hit(fx.click(5), s0 + tc * .63, -25, .1)
    e0 = b["impact"]
    bed("rain", s0 + tc, e0, -17, .1, .05, seed=14)
    bed("city", s0 + tc, e0, -27, .2, .1, seed=7)
    bed("patter", s0 + tc, e0, -21, .1, .1, seed=15)
    hit(fx.steps(b["reveal"] - s0 - tc, 118 / 58, 61, .6, wet=1), s0 + tc + .1, -21, -.1, "open", .15)
    A, s0 = V["reveal"], b["reveal"]
    tn, tm = A.w("n14", "aku"), A.w("n14", "Sedang")
    hit(fx.boom(1.8, 50, 6), s0 + tn - .04, -17)
    hit(fx.door(5), s0 + tn + .70, -27, .6, "open", .3)
    heels("reveal", tn + .50, tm + .15, 52, 385 / max(.5, tm + .15 - tn - .45), -22, .8, .3, "open", 71)
    for i in range(2):
        hit(fx.pop(640 + 110 * i), s0 + tm + .5 + .3 * i, -26, .3)
    # 9 the fall -------------------------------------------------------------------------------------------
    s0 = b["impact"]
    hit(fx.lp(fx.whoosh(.95, 160, 1300, 80, .82), 1500), s0 - .06, -13)
    hit(fx.clang(3), s0 + .84, -4, 0, "open", .30)
    hit(fx.boom(2.4, 60, 7), s0 + .84, -10)
    x = fx.lp(fx.rain(2.1, 21), 900)
    hit(fx.fade(x, .3, .4), s0 + .05, -13)
    hit(fx.whistle(2.4, 6100), s0 + 1.05, -41)
    for k in range(2):
        hit(fx.heartbeat(k + 5), s0 + 1.86 + .74 * k, -11)
    # 10 confrontation, rain to the end ------------------------------------------------------------------------
    s0, e0 = b["confront"], b["breakdown"]
    bed("rain", s0 - .55, e0 + .3, -14, .6, .5, seed=16)
    bed("city", s0, e0, -29, .3, .3, seed=8)
    bed("patter", s0, b["reject"] + V["reject"].e("s03") + .5, -23, .3, .5, seed=17)
    hit(fx.thunder(4.2, 11, .15), s0 + .1, -16)
    A, s0 = V["reject"], b["reject"]
    te = A.e("s03")
    hit(fx.steps(d["reject"] - te - .35, 1.9, 81, .6, wet=1), s0 + te + .50, -20, .3, "open", .2)
    hit(fx.boom(1.8, 50, 8), s0 + te + .22, -18)
    A, s0, e0 = V["breakdown"], b["breakdown"], b["breakdown"] + d["breakdown"]
    to, tb = A.w("n15", "orang", 4.3), A.w("n15", "biarkan", 6.9)
    x = fx.rain(d["breakdown"] + .5, 18)
    k = np.interp(np.arange(len(x)) / SR, (0, to - .1, to + .5, tb, tb + .35, len(x) / SR), (1, 1, 0, 0, 1, 1))[:, None]
    put(amb, fx.fade(x * k + fx.lp(x, 700) * .8 * (1 - k), .4, .1), s0, db(-12))
    hit(fx.thunder(5.0, 14, .9), s0 + tb + .42, -8)
    # 11 child -----------------------------------------------------------------------------------------------------
    A, s0, e0 = V["child"], b["child"], b["ending"]
    te = A.e("a01")
    bed("rain", s0 - .05, e0 + .02, -16, .05, .25, seed=19)
    bed("patter", s0 + .3, e0, -17, .4, .25, seed=20)
    x = fx.steps(1.0, 3.6, 91, wet=1)
    hit(x, s0 - .12, -21, .4)
    hit(fx.cloth(51), s0 + te + .35, -25)
    # 12 ending -------------------------------------------------------------------------------------------------------
    A, s0 = V["ending"], b["ending"]
    tc = A.w("n16", "Tapi") - .42
    for k in range(int((tc - .3) / .5) + 1):
        hit(fx.tick(k % 2 == 0, k), s0 + .3 + .5 * k, -23, 0, "hall", .7)
    heels("ending", .55, tc, 52, 130, -29, .1, .5, "hall", 95)
    e0 = tl.total
    bed("birds", s0 + tc + .5, e0 - .3, -28, .6, .8, seed=31, n=16)
    bed("wind", s0 + tc, e0, -33, .4, 1.0, seed=12)
    x = fx.rain(3.6, 22)
    put(amb, x * np.linspace(1, 0, len(x))[:, None] ** 1.5, s0 + tc, db(-21))
    hit(fx.steps(6.5, .98, 97), s0 + tc + .3, -29)
    return amb, one


def limiter(x, ceil=-1.25, target=-14.0, look=.004):
    """Loudness to target, with a look-ahead limiter that works on the 4x oversampled peak."""
    pk = np.zeros(len(x))
    blk = 20 * SR
    for i in range(0, len(x), blk):                       # in blocks: less memory
        a, b = max(0, i - 512), min(len(x), i + blk + 512)
        u = np.abs(signal.resample_poly(x[a:b], 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
        pk[i:min(len(x), i + blk)] = u[i - a:i - a + min(len(x), i + blk) - i]
    k, r = int(look * SR) | 1, int(.03 * SR)
    g = target - lufs(x)
    for _ in range(3):
        need = np.minimum(1, db(ceil - g) / np.maximum(pk, 1e-9))
        q = ndimage.minimum_filter1d(need, 2 * k + 1)
        q = np.minimum(q, ndimage.uniform_filter1d(ndimage.minimum_filter1d(need, r), r))
        q = ndimage.uniform_filter1d(ndimage.minimum_filter1d(q, k), k)
        out = x * (db(g) * q)[:, None]
        e = target - lufs(out)
        g += e
        if abs(e) < .05:
            break
    return out, q, g


TARGET = dict(isteri=13.0, kaya=12.5, suami=12.5, anak=12.5)              # speech over background in dB, 300-4000 Hz


def ride(tl, voice, back):
    """Level automation the way a mixing engineer rides the fader: one steady dip per line, no pumping between words."""
    n = len(voice)
    band = lambda x: fx.bp(x.mean(1), 300, 4000, 1)
    v, o = band(voice), band(back)
    pts = []
    for lid, L in tl.lines.items():
        i, j = int(tl.at[lid] * SR), int((tl.at[lid] + L.dur) * SR)
        q = np.abs(ndimage.uniform_filter1d(np.abs(v[i:j]), 2400)) > .006
        r = 20 * np.log10(np.sqrt((v[i:j][q] ** 2).mean()) / np.sqrt((o[i:j] ** 2).mean() + 1e-12))
        pts.append((tl.at[lid], tl.at[lid] + L.dur, float(np.clip(r - TARGET[L.who], -16, 0))))
    t = np.arange(0, n / SR + .02, .01)
    g = np.zeros(len(t))
    for (_, b, x), (a, _, y) in zip(pts, pts[1:]):       # between lines the music may rise, but not jump
        lift = 8.0 if a - b < 2.2 else 13.0
        g = np.minimum(g, np.where((t > b - .2) & (t < a + .2), min(0, max(x, y) + lift), 0))
    for a, b, x in pts:
        g = np.minimum(g, x * np.interp(t, (a - .45, a - .05, b + .10, b + .85), (0, 1, 1, 0)))
    g = ndimage.uniform_filter1d(g, 35)
    return db(np.interp(np.arange(n) / SR, t, g))[:, None]


def _voices(tl):
    n = int(round(tl.total * SR))
    IR = dict(hall=fx.room(2.4, 5000, .022, 9), open=fx.room(1.0, 3200, .02, 3), room=fx.room(.38, 6500, .005, 5))
    voice = np.zeros((n, 2))
    for lid, L in tl.lines.items():
        assert L.sr == SR
        p, r, wet = PLACE.get(lid, (0.0, "room", .07))
        put(voice, verb(pan(fx.fade(treat(L.wav), .004, .02), p), IR[r], wet), tl.at[lid])
    return voice


def _music(tl, work):
    n = int(round(tl.total * SR))
    hall = fx.room(2.4, 5000, .022, 9)
    st = music.render(music.compose(tl), os.path.join(work, "music"), tl.total)
    keys, strs = [np.asarray(st[k], float) for k in ("keys", "strings")]
    keys *= db(-23.5 - lufs(keys))
    strs *= db(-25.0 - lufs(strs))
    mus = verb(keys, hall, .16)[:n] + verb(fx.hp(strs, 45), hall, .22)[:n]
    b = {s.name: s.t0 for s in tl.shots}
    return mus * curve(n, (0, 0), (b["title"], 0), (b["title"] + .3, 0), (b["leak"] + .6, 1), (b["arrive"], 0), (b["lonely"], 0), (b["lonely"] + 1.5, 3), (b["anniversary"] - .5, 3),
                       (b["anniversary"] + .5, 0), (b["impact"] - .02, 1.5), (b["impact"] + .06, -14), (b["impact"] + 1.6, -14), (b["impact"] + 2.2, 0), (b["child"], 0), (b["endcard"], 0),
                       (b["endcard"] + .5, -.5), (tl.total, -.5))[:, None]


def _effects(tl):
    return effects(tl, int(round(tl.total * SR)))


def build(tl, work, verbose=True):
    n = int(round(tl.total * SR))
    with ProcessPoolExecutor(3) as ex:
        a, b, c = ex.submit(_voices, tl), ex.submit(_music, tl, work), ex.submit(_effects, tl)
        voice, mus, (amb, one) = a.result(), b.result(), c.result()
    amb *= db(3.0)
    g = ride(tl, voice, mus + amb + one)
    mus, amb, one = mus * g, amb * g ** .75, one * g ** .4
    bus = dict(voice=voice, music=mus, ambience=amb, effects=one)
    mix = fx.hp(sum(bus.values()), 28)
    e = 20 * np.log10(follow(mix, .015, .18) + 1e-6)          # glue
    mix *= db(up(-np.maximum(0, e + 17) * .30, n))[:, None]
    mix *= np.interp(np.arange(n) / SR, (0, .01, tl.total - .9, tl.total - .03, tl.total), (0, 1, 1, 0, 0))[:, None]
    out, red, gain = limiter(mix)
    if verbose:
        print("bus loudness (LUFS):", {k: round(float(lufs(v)), 1) for k, v in bus.items()}, "master gain", round(float(gain), 1), "dB")
        w = np.where(red < db(-3))[0] / SR
        print("limiter deeper than 3 dB at:", sorted({round(float(x), 1) for x in w})[:40], "max", round(float(20 * np.log10(red.min())), 1))
        tp = max(20 * np.log10(np.abs(signal.resample_poly(out[i:i + 10 * SR], 4, 1, axis=0)).max()) for i in range(0, n, 10 * SR))
        print(f"master {lufs(out):.2f} LUFS, true peak {tp:.2f} dBTP, {len(out) / SR:.2f} s")
        band = lambda x: fx.bp(x.mean(1), 300, 4000, 1)
        v, m, a, o = [band(x) for x in (voice, mus, amb, one)]
        for lid, L in tl.lines.items():
            i, j = int(tl.at[lid] * SR), int((tl.at[lid] + L.dur) * SR)
            q = np.abs(ndimage.uniform_filter1d(np.abs(v[i:j]), 2400)) > .006
            lv = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
            print(f"  {lid} speech over background {lv(v[i:j][q]) - lv((m + a + o)[i:j]):5.1f} dB   (dip {20 * np.log10(g[(i + j) // 2, 0]):5.1f}, music {lv(m[i:j]):.0f}, ambience {lv(a[i:j]):.0f}, effects {lv(o[i:j]):.0f})")
    return out, bus


if __name__ == "__main__":
    TL = timeline.Timeline()
    out, bus = build(TL, os.path.join(os.path.dirname(HERE), "work"))
    sf.write(sys.argv[1], out, SR, subtype="PCM_24")
    if "--stems" in sys.argv:
        d_ = sys.argv[sys.argv.index("--stems") + 1]
        os.makedirs(d_, exist_ok=True)
        for k, v in bus.items():
            sf.write(os.path.join(d_, k + ".wav"), v.astype("float32"), SR)
