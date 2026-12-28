"""What is heard besides voice and music, against the picture. See audio/foley.py for the desk and audio/sfx.py for the sounds."""
import numpy as np
import sfx as fx
from sfx import SR, put

db = lambda g: 10 ** (g / 20)


def effects(F):
    tl, b, d, V = F.tl, F.b, F.d, F.V                  # timeline, start and length of each shot, word times inside each shot
    bed, hit, heels = F.bed, F.hit, F.heels
    # 1 hook: between two umbrellas -----------------------------------------------------
    A, s0 = V["hook_a"], 0
    ts = A.w("n01", "suami")
    bed("rain", 0, b["hook_b"] + .1, -23, .05, .2, seed=2)
    bed("patter", 0, b["hook_b"] + .1, -29, .1, .2, seed=3)
    hit(fx.thunder(3.6, 5, .15), .0, -19)
    hit(fx.cloth(2), A.w("n01", "masa") - .02, -28, -.2)
    hit(fx.sparkle(.8, 7, 3), ts + .05, -29, .4, "hall", .4)
    A, s0 = V["hook_b"], b["hook_b"]
    tk, tg = A.w("n02", "kaya"), A.w("n02", "dia")
    bed("rain", s0, b["title"], -24, .1, .02, seed=4)
    hit(fx.pop(620), s0 + .98, -27, .3)
    hit(fx.whoosh(.5, 300, 4200, 2, .8), s0 + tk - .42, -22, .3)
    hit(fx.sparkle(.8, 14, 4), s0 + tk - .05, -20, .3, "hall", .35)
    hit(fx.coins(8, .6, 8), s0 + tk + .05, -26, .4, "hall", .25)
    heels("hook_b", tk + .12, tk + .86, 52, 300, -22, .8, .4, "hall", 11)
    hit(fx.boom(2.2, 58, 1), s0 + tg + .12, -14)
    hit(fx.thunder(3.4, 5, .25), s0 + tg + .5, -18)
    # 2 title -----------------------------------------------------------------------------
    s0 = b["title"]
    bed("rain", s0, b["mend"] + .35, -13, .02, .5, seed=3)
    bed("patter", s0 + .55, b["mend"] + .2, -17, .1, .4, seed=4)
    hit(fx.fwap(1), s0 + .40, -9, 0, "open", .18)
    for i in (0, 1):
        hit(fx.pop(300 + 90 * i), s0 + .58 + .16 * i, -19)
    # 3 he mends it, he shelters them ---------------------------------------------------------
    A, s0 = V["mend"], b["mend"]
    tp = A.w("n03", "suami") - .16
    bed("roof", s0, s0 + tp + .1, -25, .4, .2, seed=1)
    bed("crickets", s0, b["share"] + .1, -39, .4, .3, seed=2)
    hit(fx.whoosh(.32, 300, 2200, 5), s0 + tp - .20, -25)
    q, k = tp + .16, 0
    while q < d["mend"] - .1:                             # needle and thread through thick cloth, one stitch each .40 s
        hit(fx.cloth(60 + k), s0 + q, -25 - k % 2, .15, "room", .12)
        hit(fx.paper(.16, 20 + k), s0 + q + .12, -34, .2)
        q += .40
        k += 1
    A, s0, e0 = V["share"], b["share"], b["rush"]
    bed("rain", s0 - .2, e0 + .25, -15, .4, .5, seed=5)
    bed("patter", s0, e0, -20, .3, .4, seed=6)
    F.footsteps("share", -27, hard=.25, wet=1)
    # 4 the hospital ------------------------------------------------------------------------------
    A, s0 = V["rush"], b["rush"]
    tk = A.w("n05", "Kami", n=2) - .18
    bed("roof", s0, s0 + tk + .05, -22, .3, .05, seed=7)
    hit(fx.thunder(4.2, 11, .3), s0 + tk - .15, -13)
    bed("rain", s0 + tk - .02, b["cost"] + .12, -13, .05, .2, seed=8)
    bed("patter", s0 + tk, b["cost"], -18, .05, .15, seed=9)
    run = d["rush"] - tk
    hit(fx.steps(run, 970 / run / 118, 31, .4, wet=1), s0 + tk, -19, .1)
    hit(fx.steps(run, 970 / run / 95, 32, .3, wet=1, first=.15), s0 + tk, -22, -.3)
    A, s0 = V["cost"], b["cost"]
    t1, t2, t3 = A.w("n06", "beribu") - .22, A.w("n06", "Suami") - .16, A.w("n06", "tetap") - .16
    bed("rain", s0, s0 + t2, -33, .2, .2, seed=10)
    for k in range(int(t1 / .62) + 1):                    # a monitor beside the bed
        hit(fx.ring(1046, .22, 3), s0 + .15 + .62 * k, -36, -.5, "room", .3)
    hit(fx.paper(.4, 3), s0 + .25, -28, .4)
    hit(fx.whoosh(.32, 250, 2600, 12), s0 + t1 - .14, -20)
    q, k = t1 + .14, 0
    while q < min(t1 + 1.05, t2 - .2):                    # the sum runs up
        hit(fx.tick(k % 2 == 0, k), s0 + q, -24, 0, "room", .1)
        q += .075
        k += 1
    hit(fx.boom(2.0, 52, 5), s0 + min(t1 + 1.02, t2 - .25), -14)
    dawn = t3 - t2
    n0 = t2 + dawn * .5
    bed("birds", s0 + t2, s0 + n0, -35, .1, .3, seed=8, n=3)
    bed("wind", s0 + t2, b["secret"] + .2, -31, .1, .4, seed=3)
    for k in range(int((n0 - t2) / .75) + 1):
        hit(fx.hammer(k), s0 + t2 + .2 + .75 * k, -25, .5, "open", .45)
    hit(fx.steps(dawn, 118 / 62, 5), s0 + t2, -22, -.05)
    bed("rain", s0 + n0 - .2, s0 + t3 + .1, -19, .3, .3, seed=11)
    hit(fx.paper(.35, 7), s0 + t3 + .25, -25, .1)
    hit(fx.coins(3, .4, 4), s0 + t3 + .45, -32, .1)
    # 5 quietly, somebody pays -------------------------------------------------------------------------
    A, s0 = V["secret"], b["secret"]
    tl_, tb, tk = A.w("n07", "seorang"), A.w("n07", "bayarkan"), A.w("n07", "kos")
    bed("rain", s0, b["paid"], -35, .4, .2, seed=12)
    q, k = .5, 0
    while q < d["secret"] - .1:
        hit(fx.tick(k % 2 == 0, k), s0 + q, -26, -.3, "hall", .7)
        q += 1.0
        k += 1
    F.footsteps("secret", -24, hard=.7, rev="hall")
    hit(fx.paper(.4, 11), s0 + tb + .20, -24, .3, "hall", .2)
    x = fx.whistle(.7, 5200)                               # "shhh"
    x = np.random.default_rng(3).normal(0, 1, len(x)) * np.hanning(len(x)) * .25
    hit(fx.lp(x, 6500) - fx.lp(x, 2200), s0 + tk + 1.12, -23, .1, "hall", .15)
    # 6 she finds out ---------------------------------------------------------------------------------------
    A, s0 = V["paid"], b["paid"]
    tb = A.w("n08", "dah") - .22
    bed("city", s0, b["hope"] + .4, -37, .3, .4, seed=5)
    hit(fx.paper(.4, 13), s0 + .12, -26, .3)
    hit(fx.pop(700), s0 + .34, -20, -.1)
    hit(fx.whoosh(.30, 250, 2400, 14), s0 + tb - .10, -21)
    hit(fx.puff(4), s0 + tb + .32, -17)
    hit(fx.hammer(9), s0 + tb + .33, -23)
    hit(fx.boom(1.8, 62, 6), s0 + tb + .34, -15)
    # 7 grateful; he goes on giving hope -------------------------------------------------------------------------
    A, s0 = V["hope"], b["hope"]
    t1, t2 = A.w("n19", "Dan") - .16, A.w("n19", "terus") - .16
    hit(fx.steps(.7, 2.6, 41, .5), s0, -27, .2, "hall", .3)
    hit(fx.cloth(21), s0 + .55, -30, .1)
    bed("crickets", s0 + t1, s0 + t2, -37, .1, .1, seed=4)
    hit(fx.whoosh(.26, 350, 2600, 15), s0 + t1 - .14, -26)
    F.footsteps("hope", -28, hard=.5, only=("tycoon",))
    hit(fx.pop(520), s0 + t1 + .85, -27, .1)
    bed("birds", s0 + t2, b["praise"] + .1, -31, .1, .2, seed=9, n=3)
    hit(fx.whoosh(.26, 350, 2600, 16), s0 + t2 - .14, -26)
    hit(fx.pop(660), s0 + t2 + .22, -26, .1)
    hit(fx.sparkle(.7, 8, 5), s0 + t2 + .26, -30, .1, "hall", .3)
    # 8 the words that nobody had said to her -------------------------------------------------------------------------
    bed("crickets", b["praise"], b["wish"] + .1, -36, .3, .3, seed=5)
    bed("wind", b["praise"], b["wish"], -33, .3, .2, seed=6)
    s0, e0 = b["wish"], b["stitches"]
    bed("rain", s0 - .35, e0 + .2, -19, .5, .3, seed=13)
    hit(fx.fwap(2), s0 - .04, -11, .1, "open", .2)
    bed("patter", s0 + .25, e0 + .1, -20, .15, .3, seed=14)
    A, s0 = V["waver"], b["waver"]
    tm, tg = A.w("n09", "Dan") - .20, A.w("n09", "goyah")
    q, k = tm + .35, 0
    while q < d["waver"] - .1:                              # her heart
        hit(fx.heartbeat(k), s0 + q, -17 + min(5, 1.6 * k))
        q += max(.58, .86 - .06 * k)
        k += 1
    # 9 his stitches hold her --------------------------------------------------------------------------------------------
    A, s0 = V["stitches"], b["stitches"]
    tj = A.w("n10", "yang") - .12
    bed("rain", s0, s0 + tj + .4, -23, .1, .4, seed=15)
    hit(fx.whoosh(.6, 300, 2600, 30, .6), s0 + tj - .2, -25)
    q, k = tj + .42, 0
    while q < d["stitches"] - .1:
        hit(fx.cloth(80 + k), s0 + q, -26, .15, "room", .2)
        q += .46
        k += 1
    A, s0, e0 = V["refuse"], b["refuse"], b["found"]
    tt = A.w("i01", "Tapi")
    bed("rain", s0 - .1, e0 + .2, -17, .2, .3, seed=16)
    bed("patter", s0, e0, -22, .2, .3, seed=17)
    hit(fx.cloth(33), s0 + .15, -29)
    hit(fx.fwap(3), s0 + tt + .15, -7, -.3, "open", .2)
    F.footsteps("refuse", -25, hard=.3, wet=1)
    # 10 home ------------------------------------------------------------------------------------------------------------------
    s0, e0 = b["found"], b["pawn_give"]
    bed("rain", s0 - .1, e0 + .2, -16, .3, .4, seed=18)
    bed("patter", s0, e0, -21, .4, .4, seed=19)
    F.footsteps("found", -24, hard=.3, wet=1)
    hit(fx.cloth(35), s0 + V["found"].w("n11", "Nasib") + .45, -26)
    A, s0 = V["pawn_give"], b["pawn_give"]
    t1, t2 = A.w("n12", "Duit") - .16, A.w("n12", "Selebihnya") - .16
    for k in range(int(t1 / .5)):
        hit(fx.tick(k % 2 == 0, k), s0 + .1 + .5 * k, -30, (-.5, .5)[k % 2], "room", .25)
    hit(fx.ring(2500, .7, 1), s0 + .45, -31, .1, "room", .2)
    lay = max(1.05, t1 * .52)
    hit(fx.ring(2900, 1.2, 2), s0 + lay + .24, -19, .15, "hall", .25)
    hit(fx.paper(.4, 3), s0 + lay + .35, -24, .5)
    bed("birds", s0 + t1, s0 + t2, -34, .1, .1, seed=7, n=3)
    hit(fx.paper(.35, 5), s0 + t1 + .62, -25, .1)
    bed("wind", s0 + t2, b["rise"], -31, .2, .3, seed=9)
    hit(fx.paper(.35, 6), s0 + t2 + .15, -27)
    A, s0 = V["promise"], b["promise"]
    te = A.e("s01")
    bed("crickets", s0, b["rise"], -40, .4, .3, seed=4)
    hit(fx.cloth(41), s0 + te + .25, -25)
    for i in range(3):
        hit(fx.pop(560 + 70 * i), s0 + te + .45 + .16 * i, -31)
    # 11 fortune ----------------------------------------------------------------------------------
    A, s0 = V["rise"], b["rise"]
    t3 = A.w("n13", "jadi") - .10
    bed("sizzle", s0 + .1, s0 + t3, -31, .2, .1, seed=6)
    bed("birds", s0, s0 + t3, -36, .2, .2, seed=10, n=4)
    hit(fx.coins(5, 1.6, 7), s0 + .6, -31, -.2)
    hit(fx.whoosh(.8, 250, 4200, 40, .75), s0 + t3 - .15, -18)
    hit(fx.puff(2), s0 + t3 - .02, -16)
    hit(fx.boom(1.6, 64, 3), s0 + t3 + .02, -20)
    hit(fx.coins(14, 1.2, 9), s0 + t3 + .2, -22, 0, "hall", .2)
    # 12 "payung buruk" ----------------------------------------------------------------------------
    A, s0, e0 = V["throwaway"], b["throwaway"], b["flatter"]
    bed("city", s0, e0, -32, .4, .3, seed=6)
    hit(fx.buzz(.26), s0 + .06, -27, .3)
    F.footsteps("throwaway", -21, hard=.9, rev="hall")
    hit(fx.cloth(44), s0 + A.e("s02") + .2, -28, -.3)
    # 13 his turn --------------------------------------------------------------------------------------
    s0, e0 = b["flatter"], b["rings"]
    bed("rain", s0 - .2, e0 + .2, -18, .4, .3, seed=20)
    bed("patter", s0 + .1, e0, -21, .3, .3, seed=21)
    bed("city", s0, e0, -30, .3, .3, seed=7)
    heels("flatter", .0, .92, 50, 235, -21, .8, .3, "open", 71)
    A, s0 = V["rings"], b["rings"]
    t1, t2, t3 = A.w("n15", "demi", n=1), A.w("n15", "Dia", n=2) - .22, A.w("n15", "demi", n=2)
    bed("rain", s0, b["reveal"], -27, .2, .4, seed=22)
    hit(fx.whoosh(.3, 300, 2400, 17), s0 - .05, -25, -.3)
    hit(fx.ring(2500, .9, 5), s0 + 1.35, -22, .1, "hall", .3)
    hit(fx.pop(540), s0 + t1 + .42, -28)
    hit(fx.whoosh(.3, 300, 2400, 18), s0 + t2 - .02, -24, .3)
    hit(fx.ring(3400, .8, 6), s0 + t2 + 1.2, -23, .1, "hall", .3)
    hit(fx.boom(1.6, 50, 9), s0 + t3 + .40, -17)
    # 14 the anniversary ----------------------------------------------------------------------------------
    A, s0, e0 = V["reveal"], b["reveal"], b["impact"]
    tk, tn, tm = A.w("n16", "kami") - .25, A.w("n16", "aku"), A.w("n16", "Sedang")
    hit(fx.paper(.45, 9), s0 + .25, -31, .3)
    hit(fx.metal(1250, .5, 3), s0 + tk * .62, -27, .1, "room", .25)
    hit(fx.click(5), s0 + tk * .66, -25, .1)
    bed("rain", s0 + tk, e0, -17, .1, .05, seed=14)
    bed("city", s0 + tk, e0, -27, .2, .1, seed=7)
    bed("patter", s0 + tk, e0, -21, .1, .1, seed=15)
    F.footsteps("reveal", -22, hard=.5, wet=1, only=("wife",))
    hit(fx.boom(1.8, 50, 6), s0 + tn - .04, -17)
    heels("reveal", tn + .50, tm + .15, 52, 385 / max(.5, tm - tn - .3), -22, .8, .3, "open", 71)
    for i in range(2):
        hit(fx.pop(640 + 110 * i), s0 + tm + .5 + .3 * i, -27, .3)
    # 15 the fall -------------------------------------------------------------------------------------------
    s0 = b["impact"]
    hit(fx.lp(fx.whoosh(.80, 160, 1300, 80, .82), 1500), s0 - .06, -13)
    hit(fx.clang(3), s0 + .66, -8.5, 0, "open", .30)
    hit(fx.boom(2.4, 60, 7), s0 + .66, -13)
    x = fx.lp(fx.rain(1.8, 21), 900)
    hit(fx.fade(x, .3, .4), s0 + .05, -13)
    hit(fx.whistle(1.9, 6100), s0 + .85, -41)
    for k in range(2):
        hit(fx.heartbeat(k + 5), s0 + 1.50 + .62 * k, -11)
    # 16 face to face, rain to the end ------------------------------------------------------------------------
    s0, e0 = b["confess"], b["breakdown"]
    A, a0 = V["answer"], b["answer"]
    go = A.e("i02") + .72
    bed("rain", s0 - .45, e0 + .3, -15, .5, .5, seed=16)
    bed("city", s0, e0, -30, .3, .3, seed=8)
    bed("patter", s0, a0 + .1, -23, .3, .3, seed=17)
    hit(fx.thunder(4.2, 11, .15), s0 + .1, -17)
    F.footsteps("answer", -20, hard=.7, wet=1, only=("hub_rich", "woman"))
    hit(fx.boom(1.8, 50, 8), a0 + go, -18)
    A, s0 = V["breakdown"], b["breakdown"]
    to, tb = A.w("n17", "payungi"), A.w("n17", "biarkan")
    x = fx.rain(d["breakdown"] + .5, 18)                     # the rain falls silent while she remembers
    k = np.interp(np.arange(len(x)) / SR, (0, to - .5, to, tb - .05, tb + .3, len(x) / SR), (1, 1, 0, 0, 1, 1))[:, None]
    put(F.amb, fx.fade(x * k + fx.lp(x, 700) * .8 * (1 - k), .4, .1), s0, db(-12))
    hit(fx.thunder(5.0, 14, .9), s0 + tb + .37, -8)
    # 17 the child -----------------------------------------------------------------------------------------------------
    A, s0, e0 = V["child"], b["child"], b["ending"]
    te = A.e("a01")
    bed("rain", s0 - .05, e0 + .02, -16, .05, .25, seed=19)
    bed("patter", s0 + .3, e0, -17, .4, .25, seed=20)
    hit(fx.steps(1.0, 3.6, 91, wet=1), s0 - .12, -21, .4)
    hit(fx.cloth(51), s0 + te + .35, -25)
    # 18 after -----------------------------------------------------------------------------------------------------------
    A, s0 = V["ending"], b["ending"]
    tc = A.w("n18", "Suami", n=2) - .30
    bed("rain", s0, s0 + tc + .2, -25, .3, .4, seed=23)
    bed("patter", s0, s0 + tc + .1, -28, .3, .4, seed=24)
    for k in range(int((d["ending"] - tc - .2) / .5) + 1):
        hit(fx.tick(k % 2 == 0, k), s0 + tc + .25 + .5 * k, -23, 0, "hall", .7)
    heels("ending", tc + .3, d["ending"] - .2, 52, 110, -29, -.3, .5, "hall", 95)
    s0, e0 = b["endcard"], tl.total
    bed("birds", s0 - .2, e0 - .3, -28, .5, .8, seed=31, n=9)
    bed("wind", s0 - .2, e0, -33, .4, 1.0, seed=12)
    x = fx.rain(3.0, 22)
    put(F.amb, x * np.linspace(1, 0, len(x))[:, None] ** 1.5, s0 - .1, db(-22))
    hit(fx.steps(e0 - s0 - .6, .98, 97), s0 + .2, -29)
