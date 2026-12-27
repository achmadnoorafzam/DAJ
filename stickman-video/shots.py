"""Choreography. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement)."""
from rig import *
from props import *
from sets import *
from sets2 import *

GY = 1262                                   # ground line for feet
SW, SH, ST, SF, SG, SK = 1.10, 1.18, 1.20, 1.13, .50, .74   # wife, husband, tycoon, other woman, toddler, girl


def camy(z, feet=1290):
    return GY - (feet - 960) / z


def drift(t, k=1.0, seed=0):
    return 5 * k * noise1(t * .35, seed), 4 * k * noise1(t * .3 + 9, seed + 1)


def flip(t, t0, a, b, dur=.32, m=.78):
    """Turn around: returns dict(f, turn) going from facing a to facing b."""
    tr = lerp(a * m, b * m, ss(t, t0, t0 + dur))
    return dict(turn=tr, f=a if tr * a > 0 else b)


NIGHT = tint(.80, .87, 1.04, sat=.92)
RAINY = tint(.90, .94, 1.0, sat=.94)
WARMT = tint(1.03, .99, .92)
COLDT = tint(.90, .95, 1.06, sat=.86)
DUSKT = tint(1.03, .95, .90)


def reach(p, side, xy, k):
    """Blend one arm of pose p (side "F"/"B") from its own hand offset to the world point xy."""
    q = dict(p)
    if q["seat"]:                        # same hip height person() uses when seated
        q["hip"] = .10 if q["seat"] == "simpuh" else .07
    root = getattr(solve(q), "s" + side)
    a, f, s = p["a" + side], p["f"], p["s"]
    p["a" + side] = (lerp(a[0], (xy[0] - root[0]) / (f * s), k), lerp(a[1], (xy[1] - root[1]) / s, k))
    return p


def contact(c, x, s=1.0, y=GY, a=.30, w=74):
    soft_shadow(c, x, y + 2, w * s, 15 * s, a)


def head_wet(c, j, t, seed=0, a=.8):
    """Rain splashing on an uncovered head and shoulders."""
    p = skia.Path()
    for i in range(9):
        r = random.Random(seed * 71 + i)
        per = r.uniform(.25, .45)
        k = (t / per + r.random()) % 1
        an = math.radians(random.Random(seed + i * 17 + int(t / per + r.random()) * 7).uniform(-155, -25))
        bx, by = j.head[0] + math.cos(an) * j.r * 1.18, j.head[1] + math.sin(an) * j.r * 1.18
        for sg in (-.5, 0, .5):
            q = an + sg
            p.moveTo(bx + math.cos(q) * 8 * k * j.s, by + math.sin(q) * 8 * k * j.s)
            p.lineTo(bx + math.cos(q) * 20 * k * j.s, by + math.sin(q) * 20 * k * j.s)
    c.drawPath(p, P("#e6f4ff", a * .75, 3 * j.s))


def drips_from(c, j, t, n=3):
    """Water dripping off a soaked figure."""
    for i in range(n):
        k = (t * .9 + i / n) % 1
        x = j.head[0] + (-1, 1, .2)[i % 3] * j.r * 1.05
        y = j.head[1] + j.r * (1.2 + .2 * i)
        c.drawLine(x, y + k * k * 190 * j.s, x, y + k * k * 190 * j.s + 13 * j.s, P("#bfe2fb", .8 * (1 - k), 4 * j.s))


def mirror(c, y, a, fn):
    """Wet-ground reflection of fn below the line y."""
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-400, y, W + 500, y + 760))
    c.saveLayer(None, P(a=a))
    c.translate(0, 2 * y)
    c.scale(1, -1)
    fn(c)
    c.restore()
    c.restore()


def bubble_pic(c, x, y, r, k, fn, col="#fff8e2", ring="#ffd766"):
    """Round picture popping in (k 0..1)."""
    if k <= .01:
        return
    s = back_out(k, 2.2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawCircle(0, 5, r + 8, P("#000000", .28, blur=9))
    c.drawCircle(0, 0, r, P(col))
    c.save()
    q = skia.Path()
    q.addCircle(0, 0, r)
    c.clipPath(q, doAntiAlias=True)
    fn(c)
    c.restore()
    c.drawCircle(0, 0, r, P(INK, 1, 15))
    c.drawCircle(0, 0, r, P(ring, 1, 7))
    c.restore()


def flash(c, a, col="#ffffff"):
    if a > .003:
        full(c, col, a)


def coins(c, t, x, w, y0, y1, n=12, seed=1, a=1.0):
    for i in range(n):
        r = random.Random(seed * 37 + i)
        k = (t * r.uniform(.35, .6) + r.random()) % 1
        xx, yy = x + r.uniform(-w, w), lerp(y0, y1, k)
        sq = abs(math.cos(t * r.uniform(4, 7) + i))
        al = a * bump(k, 0, .1, .85, 1)
        c.drawOval(skia.Rect.MakeLTRB(xx - 13 * max(.18, sq), yy - 13, xx + 13 * max(.18, sq), yy + 13), P(INK, al, 6))
        c.drawOval(skia.Rect.MakeLTRB(xx - 13 * max(.18, sq), yy - 13, xx + 13 * max(.18, sq), yy + 13), P("#ffcf4d", al))


# ================================================================= 1. hook
HX0 = 804                                   # where the poor husband stands on the stage


def hook_a(c, t, d, A):
    tt, td = A.w("n01", "tolak"), A.w("n01", "demi")
    warm = ss(t, td - .25, td + .55)
    z = lerp(1.36, 1.46, smooth(t / d))
    wx = lerp(500, 590, ss(t, td - .05, td + .95))
    with cam(c, lerp(512, 575, warm), camy(z, 1300), z):
        stage(c, [(236, "#ffcf6a", 1 - .85 * warm, 175), (wx, "#fff4e0", .85, 150), (HX0, "#ffb070", .22 + .85 * warm, 180)])
        coins(c, t, 236, 120, 560, 1240, 12, a=1 - warm)
        contact(c, 236, ST)
        contact(c, wx, SW)
        contact(c, HX0, SH)
        reach = back_out(prog(t, -.5, .15), 1.2)
        def box(cc, j):
            jewel_box(cc, j.hF[0] + 26, j.hF[1] - 4, 1.0, 1.0, t)
        lean = 6 - 8 * ss(t, tt + .3, tt + .7)
        with layer(c, 1 - .55 * warm):
            person(c, "tycoon", pose(x=236, y=GY, s=ST, f=1, lean=lean, aF=(96 * reach, 18), aB=(18, 118)),
                   mixe(SMUG, ex(mc=-.45, mw=.26, by=.5, ba=-.2), ss(t, tt + .2, tt + .5)), t, seed=5, over=box)
        tired = mixe(TIRED, ex(mc=.6, mw=.3, by=.45, ba=.4, blush=.6, sweat=.4), ss(t, td + .3, td + .8))
        hold = ss(t, td + .75, td + 1.1)
        person(c, "hub_site", pose(x=HX0, y=GY, s=SH, f=-1, tilt=lerp(5, 0, warm), nod=lerp(.7, .1, warm),
                                   aF=(lerp(0, 74, hold), lerp(122, 64, hold)), aB=(-6, 121)), tired, t, seed=2)
        # wife: palm out, head away ... then walks to her husband
        no = ss(t, tt - .15, tt + .12) * (1 - ss(t, td - .15, td + .15))
        fl = flip(t, td - .15, -1, 1, .3)
        turn = fl["turn"] if t > td - .2 else lerp(-.78, .05 + .22 * math.sin((t - tt) * 9) * bump(t, tt, tt + .15, tt + .8, tt + 1.05), no)
        dist = wx - 500
        base = walking(dist, 22, step=52) if 0 < dist < 89.5 else pose()
        base.update(x=wx, y=GY, s=SW, f=fl["f"], turn=turn, lean=-3 * no + (2 if warm > .1 else 0))
        if no > 0:
            base.update(aF=(lerp(6, 100, no), lerp(122, 2, no)))
        elif hold > 0:
            base.update(aF=(lerp(6, 86, hold), lerp(122, 66, hold)), aB=(lerp(0, 8, hold), 120))
        e = ekf(t, (0, NEUTRAL), (tt - .2, NEUTRAL), (tt + .1, ex(happy=-1, mc=-.1, mw=.22, ba=.1)), (td - .1, FIRM), (td + .5, WARM))
        person(c, "wife", base, e, t, seed=1)
        hk = prog(t, td + 1.0, td + 1.35)
        if hk > 0:
            heart(c, 698, 836 - 10 * math.sin(t * 3), 30 * back_out(hk, 2.4), "#ff5d73", 1, INK)
    vignette(c, .62)


def hook_b(c, t, d, A):
    tk, tp = A.w("n02", "kaya"), A.w("n02", "aku", n=2)
    rich = t > tk
    cold = ss(t, tp - .1, tp + .6)
    push = smooth(prog(t, tp + .30, d + .2))
    pan = ss(t, tk + .25, tk + .95)
    z = lerp(1.46, 2.02, push)
    hx = lerp(HX0, 822, ss(t, tk + .5, tk + 1.0))
    with cam(c, lerp(lerp(575, 752, pan), 628, push), lerp(camy(1.46, 1300), 930, push), z):
        stage(c, [(236, "#ffcf6a", 0, 175), (590, "#fff4e0" if cold < .5 else "#8fb4ff", .85 - .2 * bump(cold, .3, .5, .5, .8), 150),
                  (872, "#ffcf6a", lerp(1, .55, push), 210)])
        contact(c, hx, SH)
        contact(c, 590, SW)
        wk = ss(t, tk + .15, tk + .7)
        fl = flip(t, tk + .45, -1, 1, .3)
        let = ss(t, tk + .30, tk + .55)
        rej = ss(t, tp + .05, tp + .30)
        if wk > 0:
            wmx = lerp(1180, 966, wk)
            contact(c, wmx, SF)
            pw = ease_arms(walking(1180 - wmx, 22, step=52) if wk < 1 else pose(), ss(wk, .6, 1), None, BAG_HAND)
            pw.update(x=wmx, y=GY, s=SF, f=-1, aF=(lerp(6, 62, ss(t, tk + .8, tk + 1.1)), lerp(122, 92, ss(t, tk + .8, tk + 1.1))))
            person(c, "woman", pw, SMILE, t, seed=4, held_b=bag_in_hand)
        aF = (lerp(74, 4, let), lerp(64, 122, let))
        aB = (-6, 121)
        if fl["f"] > 0:                   # back turned: pushes a palm toward his wife
            aB = (lerp(-6, -98, rej), lerp(121, 6, rej))
            aF = (lerp(4, 58, ss(t, tk + .8, tk + 1.1)), lerp(122, 88, ss(t, tk + .8, tk + 1.1)))
        e = WARM if not rich else ekf(t, (tk, SMUG), (tk + .9, ex(mc=.55, mw=.3, by=.15)))
        person(c, "hub_rich" if rich else "hub_site", pose(x=hx, y=GY, s=SH * (1 + .06 * bump(t, tk, tk + .08, tk + .1, tk + .3)), aF=aF, aB=aB, **fl), e, t, seed=2)
        kk = prog(t, tk - .12, tk + .5)
        if 0 < kk < 1:
            glow(c, HX0, 1010, 420, "#ffe7a0", .9 * math.sin(math.pi * kk))
            for i in range(14):
                an = i * 2 * math.pi / 14
                sparkle(c, HX0 + math.cos(an) * 230 * ease_out(kk), 1010 + math.sin(an) * 290 * ease_out(kk), 34 * (1 - kk), 1, rot=kk * 90)
        # wife
        drop = ss(t, tk + .30, tk + .6)
        e = ekf(t, (0, WARM), (tk + .1, SMILE), (tk + .6, SHOCK), (tp + .2, HURT), (tp + .8, CRY))
        reach = ss(t, tk + .6, tk + .9) * (1 - ss(t, tp + .3, tp + .7))
        j = person(c, "wife", pose(x=590, y=GY, s=SW, f=1, aF=(lerp(lerp(86, 10, drop), 82, reach), lerp(lerp(66, 121, drop), 60, reach)), aB=(8, 120),
                                   nod=.7 * cold, tilt=6 * cold, wet=cold), e, t, seed=1)
        if cold > .2:
            c.save()
            cone = poly([(550, -80), (630, -80), (756, 1300), (424, 1300)])
            c.clipPath(cone, doAntiAlias=True)
            rain(c, t, 1.7, .95 * cold, .05, 12)
            splashes(c, t, 1262, 1290, 9, .8 * cold, x0=458, x1=728)
            c.restore()
            head_wet(c, j, t, 1, cold)
    vignette(c, .62 + .16 * push)


# ================================================================= 2. title
def title(c, t, d, A):
    full(c, shader=lin((0, 0), (0, H), ["#101a35", "#1d2f57", "#0d152b"], [0, .55, 1]))
    glow(c, 540, 740, 720, "#4c72b8", .50)
    op = prog(t, .28, .80)
    m = umbrella_mask(540, 968, 1.55, 0, .12, 1400) if op > .6 else None
    rain(c, t, 1.4, .85, .12, 21, clip=[m] if m else None)
    s = 1.55
    umbrella(c, 540, 968 + 8 * math.sin(t * 2), s, 3 * math.sin(t * 1.4) * op, "old", op=max(.02, op))
    if op > .7:
        umbrella_splash(c, 540, 968 + 8 * math.sin(t * 2), s, 0, t, 18, .9)
    for i, (w, y, sz) in enumerate((("SATU", 1190, 132), ("PAYUNG", 1322, 168))):
        k = prog(t, .55 + i * .16, .95 + i * .16)
        if k > 0:
            c.save()
            c.translate(540, y - 40)
            c.scale(back_out(k, 1.9), back_out(k, 1.9))
            text(c, w, 0, 40, font("Baloo2-ExtraBold", sz), "#ffffff" if i == 0 else "#ff6a63", 1, stroke="#0c1326", sw=22, shadow=14, track=6)
            c.restore()
    a = ss(t, 1.05, 1.4)
    text(c, "Kisah seorang isteri yang setia", 540, 1412, font("Poppins-SemiBold", 40), "#dbe7ff", a, shadow=8)
    vignette(c, .6)


# ================================================================= 3. poor but together
def label(c, s, t, a0=.15, a1=2.6, y=318):
    a = bump(t, a0, a0 + .35, a1, a1 + .4)
    if a > 0:
        f = font("Poppins-Bold", 44)
        w = f.measureText(s) + 4 * (len(s) - 1) + 76
        c.drawRoundRect(skia.Rect.MakeXYWH(540 - w / 2, y - 53, w, 78), 39, 39, P("#0d1222", .62 * a))
        text(c, s, 540, y, f, "#ffe2a0", a, track=4)


def family_umbrella(c, t, tiltk=0.0, e_w=SOFT, e_h=SMILE, wet=0.0, sad=0.0, cx=540):
    """Wife holds the one umbrella over husband + toddler."""
    ox = cx - 540
    hx, wx = 446 + ox, 644 + ox
    contact(c, hx, SH)
    contact(c, wx, SW)
    person(c, "hub_home", pose(x=hx, y=GY, s=SH, f=1, aF=(34, 104), aB=(6, 120), tilt=2, nod=.1), e_h, t, seed=2)
    hold = {}
    def um(cc, j):
        hold["p"] = (j.hF[0], j.hF[1])
        umbrella(cc, j.hF[0], j.hF[1], 1.24, lerp(-4, -13, tiltk), "old")
    person(c, "wife", pose(x=wx, y=GY, s=SW, f=-1, aF=(lerp(70, 80, tiltk), lerp(0, -10, tiltk)), aB=(4, 120), wet=wet, tilt=-3 * tiltk), e_w, t, seed=1, held_f=um)
    contact(c, 540 + ox, SG, GY + 14)
    person(c, "girl", pose(x=540 + ox, y=GY + 16, s=SG, f=1, turn=.25 * math.sin(t * .9), aF=(14, 112), aB=(-14, 112), tilt=4 * math.sin(t * 1.1)), JOY, t, seed=3)
    return hold["p"]


def leak(c, t, d, A):
    tb, tp = A.w("n03", "Bila"), A.w("n03", "Payung")
    ta = A.w("n03", "satu", 5.2)
    k = smooth(prog(t, -.3, tb + 1.0))
    z = lerp(1.18, 1.52, k) + .06 * smooth(prog(t, tp, d))
    cy = lerp(716, camy(1.52, 1296), k)
    dx, dy = drift(t)
    tiltk = ss(t, ta - .3, ta + .5)
    with layer(c, cf=WARMT):
        hut(c, 540 + dx, cy + dy, z, t)
        with cam(c, 540 + dx, cy + dy, z):
            bx, by = bulb(c, 700, 330, 128, t)
            bulb_light(c, bx, by, .85)
            for x, y0, y1, ph in ((196, 300, 1212, .1), (906, 300, 1216, .55), (300, 300, 1240, .8), (820, 300, 1240, .3)):
                drip(c, t, x, y0, y1, 1.0, ph, 2.0)
            contact(c, 196, .8, 1282)
            contact(c, 906, .8, 1284)
            bucket(c, 196, 1284, .92)
            bucket(c, 906, 1286, .92, "#c96b4a")
            family_umbrella(c, t, tiltk, mixe(SOFT, WARM, tiltk), mixe(SMILE, ex(mc=.6, by=.4, ba=.5, well=.5), ss(t, ta + .4, ta + .9)), .8 * ss(t, ta + .5, ta + 1.4))
            if tiltk > .2:
                drip(c, t + .3, 706, 300, 962, .55, .0, 2.0)
            drip(c, t, 470, 300, 640, .7, .35, 1.8)
            glow(c, 540, 800, 760, "#ffbf66", .16)
    vignette(c, .55)
    label(c, "5 TAHUN LALU", t)


def site_shot(c, t, d, A):
    x = 250 + 118 * t
    z = 1.46
    cx = x + 90
    def carry(cc, j):
        sack(cc, j.head[0] - 66 * SH, j.head[1] + 4, 1.06, -14 + 2 * math.sin(t * 7))
    site(c, cx, camy(z, 1300), z, t)
    with cam(c, cx, camy(z, 1300), z):
        # a second labourer hammering in the background
        h = abs(math.sin(t * 4.2)) ** .6
        L2 = dict(LOOKS["hub_site"], col="#7fa0b8", vest="#ffd23f", helmet="#f4f4f4", hair="short")
        with layer(c, .92):
            person(c, L2, pose(x=770, y=1196, s=.86, f=1, lean=14, aF=(lerp(40, 92, h), lerp(-70, 44, h)), aB=(50, 84)), FIRM, t, seed=8,
                   held_f=lambda cc, j: (cc.drawLine(j.hF[0], j.hF[1], j.hF[0] + 26, j.hF[1] - 40 + 40 * h, P(INK, 1, 10)),
                                         rect(cc, j.hF[0] + 12, j.hF[1] - 54 + 40 * h, 36, 20, "#5c6470", r=4)))
        contact(c, x, SH * 1.2, a=.38)
        p = walking(x - 250, 10, step=62, lean=15)
        p.update(x=x, y=GY, s=SH, f=1, aF=(-62, -44), bF=-1, armtop=False, aB=(26, 84), nod=.45)
        person(c, "hub_site", p, TIRED, t, seed=2, mid=carry)
    glow(c, 860, 300, 760, "#ffdf9a", .30)
    dust(c, t, 34, .55, col="#ffe2ab")
    vignette(c, .5, "#3a1c08")


def pickup(c, t, d, A):
    z = 1.44
    dx, dy = drift(t, 1, 3)
    cx = lerp(500, 530, t / d) + dx
    hx = lerp(960, 664, smooth(prog(t, -.6, 1.25)))
    wx = lerp(300, 456, ss(t, .50, 1.25))
    kampung(c, "night", cx, camy(z, 1300) + dy, z, t)
    with cam(c, cx, camy(z, 1300) + dy, z):
        street_lamp(c, 150, 1236, 590)
        rain(c, t, 1.0, .5, .12, 5, near=False)
        hold = {}
        with layer(c, cf=NIGHT):
            contact(c, hx, SH)
            contact(c, wx, SW)
            p = walking(960 - hx, 14, step=64, lean=7)
            p.update(x=hx, y=GY, s=SH, f=-1, nod=lerp(.8, 0, ss(t, .8, 1.3)), aB=(6, 118))
            person(c, "hub_tired", p, ekf(t, (.5, TIRED), (1.3, ex(mc=.6, mw=.3, by=.3, ba=.4, sweat=.2, blush=.5))), t, seed=2)
            cover = ss(t, .85, 1.4)
            def um(cc, j):
                hold["p"] = (j.hF[0], j.hF[1], 1.24, lerp(2, 13, cover))
                umbrella(cc, *hold["p"], "old")
            q = walking(wx - 300, 14, step=56)
            q.update(x=wx, y=GY, s=SW, f=1, aF=(lerp(72, 88, cover), lerp(4, -14, cover)), wet=.7 * cover)
            person(c, "wife", q, ekf(t, (0, SOFT), (.8, WARM)), t, seed=1, held_f=um)
        umbrella_splash(c, *hold["p"], t)
        rain(c, t, 1.0, .75, .12, 9, clip=[umbrella_mask(*hold["p"])])
        splashes(c, t, 1240, 1400, 34, .55)
        lamp_light(c, 150, 1236, 590)
    vignette(c, .6)


def work(c, t, d, A):
    tc = A.w("n04", "balik") - .30
    if t < tc:
        site_shot(c, t, tc, A)
    else:
        pickup(c, t - tc, d - tc, A)


# ================================================================= 4. everything at home is her
def broom(cc, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    e = (b[0] + ux * 118, b[1] + uy * 118)
    s0 = (a[0] - ux * 46, a[1] - uy * 46)
    cc.drawLine(*s0, *e, P(INK, 1, 15))
    cc.drawLine(*s0, *e, P("#b98a4c", 1, 8))
    px, py = -uy, ux
    q = poly([(e[0] - px * 12, e[1] - py * 12), (e[0] + px * 12, e[1] + py * 12), (e[0] + ux * 70 + px * 36, e[1] + uy * 70 + py * 36), (e[0] + ux * 70 - px * 36, e[1] + uy * 70 - py * 36)])
    shape(cc, q, "#e2b04f", INK, 5)


def panel(c, y, h, k, side, fn):
    """Comic strip sliding in from the side."""
    if k <= 0:
        return
    u = ease_out(k, 4)
    c.save()
    c.translate((1 - u) * side * 1200, 0)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(50, y, 980, h), 34, 34)
    c.drawRRect(r, P("#000000", .45, blur=16))
    c.save()
    c.clipRRect(r, True)
    c.translate(50, y)
    fn(c, 980, h)
    c.restore()
    c.drawRRect(r, P("#fff7e6", 1, 12))
    c.drawRRect(r, P(INK, 1, 3))
    c.restore()


def chores(c, t, d, A):
    t1, t2, t3 = A.w("n05", "Masak", 2.6) - .18, A.w("n05", "basuh", 3.2) - .18, A.w("n05", "jaga", 3.9) - .18
    # sweeping, toddler running around
    z = 1.5
    hut(c, 540, camy(z, 1296), z, t, night=False, rain_out=False)
    with cam(c, 540, camy(z, 1296), z):
        sw = math.sin(t * 5.2)
        contact(c, 500, SW)
        gx = 760 + 90 * math.sin(t * 1.5)
        gf = 1 if math.cos(t * 1.5) > 0 else -1
        contact(c, gx, SG, GY - 14)
        g = walking(abs(90 * math.sin(t * 1.5)) * 2.4 + 40, 40, step=60)
        g.update(x=gx, y=GY - 14, s=SG, f=gf)
        person(c, "girl", g, JOY, t, seed=3)
        def br(cc, j):
            broom(cc, j.hB, j.hF)
        person(c, "wife_apron", pose(x=500, y=GY, s=SW, f=1, lean=9, aF=(58 + 26 * sw, 96), aB=(34 + 12 * sw, 44), lF=(20, 0), lB=(-16, 0), nod=.35), SOFT, t, seed=1, held_f=br)
        glow(c, 176, 570, 420, "#fff0c0", .28)
        dust(c, t, 22, .5)
    dim = ss(t, t1, t1 + .3)
    flash(c, .45 * dim, "#1b1210")

    def cook(q, w, h):
        baked(q, "p_cook", lambda k: (k.drawRect(skia.Rect.MakeWH(980, 400), P(shader=lin((0, 0), (0, 400), ["#b07a50", "#8c5d3c"]))),
                                     [k.drawLine(x, 0, x, 400, P("#4a2f1f", .6, 5)) for x in range(-10, 1000, 82)],
                                     rect(k, 620, 60, 300, 14, "#5b3c29"), [pot(k, 680 + i * 90, 60, .6, True, col_) for i, col_ in enumerate(("#c96b4a", "#8d99a6", "#6e9a7d"))]), 0, 0, 980, 400)
        st = math.sin(t * 8)
        person(q, "wife_apron", pose(x=330, y=478, s=1.0, f=1, aF=(92 + 12 * st, 44 + 6 * math.cos(t * 8)), aB=(40, 92), nod=.3), SOFT, t, seed=1,
               held_f=lambda cc, j: (cc.drawLine(j.hF[0], j.hF[1], j.hF[0] + 62, j.hF[1] + 66, P(INK, 1, 13)), cc.drawLine(j.hF[0], j.hF[1], j.hF[0] + 62, j.hF[1] + 66, P("#cfd3da", 1, 6))))
        rect(q, 430, 306, 560, 120, "#7a5638")
        q.drawRect(skia.Rect.MakeXYWH(430, 306, 560, 120), P(INK, 1, 6))
        k_ = skia.Path()
        k_.moveTo(440, 262)
        k_.quadTo(540, 340, 640, 262)
        k_.close()
        for i in range(5):
            f_ = 20 + 9 * math.sin(t * 13 + i * 2)
            q.drawPath(poly([(500 + i * 18, 306), (509 + i * 18, 306 - f_), (518 + i * 18, 306)]), P("#5fb4ff" if i % 2 else "#ff9a3c"))
        shape(q, k_, "#3c4048", INK, 6)
        oval(q, 540, 264, 88, 11, "#e9a63c")
        steam(q, 540, 236, t, 1.5, .7, 4)
        pot(q, 800, 306, 1.0)
        steam(q, 800, 210, t + .5, 1.2, .6)

    def wash(q, w, h):
        baked(q, "p_wash", lambda k: (k.drawRect(skia.Rect.MakeWH(980, 400), P(shader=lin((0, 0), (0, 330), ["#9fd3ee", "#e9f4e4"]))),
                                      cloud(k, 760, 110, .8), cloud(k, 170, 70, .6), hills_small(k)), 0, 0, 980, 400)
        glow(q, 900, 40, 260, "#fff0b0", .6)
        for x in (60, 930):
            q.drawLine(x, 400, x, 40, P(INK, 1, 16))
            q.drawLine(x, 400, x, 40, P("#8a6646", 1, 8))
        ln = quad((60, 66), (500, 98), (930, 66))
        q.drawPath(ln, P(INK, 1, 5))
        for i, (x, cc) in enumerate(((170, "#6fa58c"), (300, "#f7c948"), (690, "#ece6d6"), (820, "#f2a3ae"))):
            sway = 7 * math.sin(t * 2.2 + i)
            q.save()
            q.translate(x, 84)
            q.rotate(sway * .5)
            g = poly([(-54, 0), (54, 0), (74, 40), (48, 56), (40, 40), (44 + sway, 136), (-44 + sway, 136), (-40, 40), (-48, 56), (-74, 40)])
            shape(q, g, cc, INK, 5)
            for px in (-34, 34):
                rect(q, px - 4, -12, 8, 22, "#c5473d")
            q.restore()
        up = .5 + .5 * math.sin(t * 2.6)
        y0 = 112 - 16 * up
        g = poly([(520, y0), (636, y0 - 4), (628 + 4 * up, y0 + 132), (530 + 4 * up, y0 + 136)])
        shape(q, g, "#9cc4e4", INK, 5)
        q.drawLine(526, y0 + 14, 632, y0 + 10, P("#6d9cc4", 1, 4))
        person(q, "wife", pose(x=432, y=500, s=1.0, f=1, aF=(92, -76 - 16 * up), aB=(112, -40 - 16 * up), nod=-.5), WARM, t, seed=1)

    def care(q, w, h):
        baked(q, "p_care", lambda k: (k.drawRect(skia.Rect.MakeWH(980, 400), P(shader=lin((0, 0), (0, 400), ["#6d4d38", "#936647"]))),
                                      [k.drawLine(x, 0, x, 400, P("#3a2619", .6, 5)) for x in range(-30, 1000, 82)],
                                      photo(k, 830, 120, 1.15)), 0, 0, 980, 400)
        glow(q, 560, 60, 420, "#ffbf66", .45)
        a = 9 * math.sin(t * 2.4)
        q.save()                     # buaian: cloth cradle on a spring
        q.translate(590, -30)
        q.rotate(a)
        q.drawLine(0, 0, 0, 120, P(INK, 1, 6))
        for i in range(7):
            q.drawLine(-9, 40 + i * 11, 9, 46 + i * 11, P("#aab4bd", 1, 5))
        person(q, "girl", pose(x=6, y=412, s=.62, f=-1, turn=-.2, tilt=8), SLEEP, t, seed=3)
        b = skia.Path()
        b.moveTo(0, 116)
        b.cubicTo(-30, 180, -128, 226, -104, 318)
        b.cubicTo(-70, 392, 70, 392, 104, 318)
        b.cubicTo(128, 226, 30, 180, 0, 116)
        in_ = skia.Path()
        in_.moveTo(0, 150)
        in_.cubicTo(-30, 200, -84, 226, -80, 268)
        in_.cubicTo(-40, 306, 40, 306, 80, 268)
        in_.cubicTo(84, 226, 30, 200, 0, 150)
        b.addPath(in_)
        b.setFillType(skia.PathFillType.kEvenOdd)
        q.drawPath(b, P("#4f8a6b"))
        q.save()
        q.clipPath(b, doAntiAlias=True)
        for i in range(-6, 7):
            q.drawPath(quad((0, 120), (i * 24, 230), (i * 15, 390)), P("#f7c948" if i % 2 else "#3a6e54", .75, 6))
        q.restore()
        q.drawPath(b, P(INK, 1, 6))
        q.restore()
        person(q, "wife", pose(x=320, y=478, s=1.0, f=1, aF=(108 + 9 * math.sin(t * 2.4), 58), aB=(30, 104), tilt=4, nod=.3), WARM, t, seed=1)
        for i in range(3):
            k = (t * .5 + i / 3) % 1
            text(q, "z", 660 + 40 * k, 190 - 110 * k, font("Baloo2-ExtraBold", 34 + 20 * k), "#ffffff", .8 * math.sin(math.pi * k))

    panel(c, 176, 352, prog(t, t1, t1 + .34), -1, cook)
    panel(c, 552, 352, prog(t, t2, t2 + .34), 1, wash)
    panel(c, 928, 352, prog(t, t3, t3 + .34), -1, care)
    vignette(c, .35)


def hills_small(k):
    hills(k, 330, 60, "#a9cfc0", 3)
    hills(k, 372, 30, "#8fc06a", 5)


# ================================================================= 5. "saya dah makan"
def dinner(c, t, d, A):
    ts, tm = A.w("n06", "senyum"), A.w("n06", "saya")
    push = smooth(prog(t, tm - .6, d + .2))
    z = lerp(1.36, 2.0, push)
    cx, cy = lerp(545, 704, push), lerp(camy(1.36, 1196), 1138, push)
    dx, dy = drift(t, .7, 5)
    with layer(c, cf=WARMT):
        hut(c, cx + dx, cy + dy, z, t)
        with cam(c, cx + dx, cy + dy, z):
            bx, by = bulb(c, 540, 330, 330, t)
            mat(c, 540, 1286, 880, 170)
            for x, w_ in ((290, 100), (540, 60), (800, 110)):
                contact(c, x, 1.1, 1286, .28, w_)
            eat = math.sin(t * 3.4)
            look = ss(t, .9, 1.3) * (1 - ss(t, tm + .7, tm + 1.1))
            person(c, "hub_home", pose(x=286, y=1290, s=1.16, f=1, seat="sila", turn=.78, tilt=lerp(0, 3, look), nod=lerp(.6, 0, look),
                                       aF=(lerp(46 + 8 * eat, 66, look), lerp(34 - 30 * max(0, eat), 74, look)), aB=(40, 92)),
                   mixe(ex(happy=.9, mc=.5, mw=.24, mo=.15 + .15 * max(0, eat), blush=.5), ex(mc=-.1, by=.6, ba=.5, mw=.2), look), t, seed=2)
            person(c, "girl", pose(x=540, y=1262, s=.62, f=-1, turn=.15, seat="simpuh", aF=(16, 60 - 34 * max(0, math.sin(t * 4 + 1))), aB=(-14, 78)),
                   ex(happy=1, mc=.7, mw=.3, mo=.2 + .2 * max(0, math.sin(t * 4 + 1)), blush=.8), t, seed=3)
            smile = ss(t, ts - .35, ts + .10)
            fade = ss(t, tm + .75, tm + 1.45)
            e = mixe(mixe(ex(mc=-.25, ba=.6, lid=.3, ly=.8, eye=.85), ex(happy=.95, mc=.85, mw=.34, blush=.7), smile), ex(mc=-.4, ba=.85, lid=.5, eye=.8, well=.8, ly=.9), fade)
            hand = ss(t, tm - .25, tm + .05)
            shake = math.sin((t - tm) * 10) * bump(t, tm - .1, tm + .05, tm + .6, tm + .8)
            person(c, "wife", pose(x=806, y=1290, s=1.12, f=-1, seat="simpuh", turn=-.78 + .16 * shake, nod=lerp(lerp(.7, 0, smile), .8, fade),
                                   aF=(lerp(48, 6, hand), lerp(66, 98, hand)), aB=(lerp(30, 78, hand * (1 - fade)), lerp(84, 10 + 4 * shake, hand * (1 - fade)))), e, t, seed=1)
            plate(c, 404, 1330, 1.05, "rice")
            plate(c, 540, 1300, .8, "rice")
            pot(c, 566, 1366, .92, False)
            plate(c, 706, 1332, 1.05, None)
            if fade > 0:                 # a quiet tummy rumble
                for i in range(2):
                    q = spline([(752 - i * 15 + 6 * math.sin(v * 2.2 + t * 20), 1200 + v * 9) for v in range(6)])
                    c.drawPath(q, P("#ffe2a0", .75 * fade * abs(math.sin(t * 5)), 4))
            bulb_light(c, bx, by, .8, r=820)
    vignette(c, .62)


# ================================================================= 6. the rich man
def basket(cc, x, y, s=1.0):
    cc.save()
    cc.translate(x, y)
    cc.scale(s, s)
    cc.drawPath(quad((-40, 26), (0, -44), (40, 26)), P(INK, 1, 9))
    for i, (dx, col) in enumerate(((-26, "#6cb84f"), (-6, "#4f9a3b"), (14, "#e2574d"), (28, "#6cb84f"))):
        cc.drawCircle(dx, 18 - (i % 2) * 8, 15, P(col))
        cc.drawCircle(dx, 18 - (i % 2) * 8, 15, P(INK, 1, 4))
    b = poly([(-48, 24), (48, 24), (36, 76), (-36, 76)])
    shape(cc, b, "#d9a75a", INK, 5)
    for i in range(-3, 4):
        cc.drawLine(i * 13, 26, i * 10, 74, P("#8a5a33", .7, 3))
    cc.drawLine(-44, 46, 44, 46, P("#8a5a33", .7, 3))
    cc.restore()


def arrive(c, t, d, A):
    k = ease_out(prog(t, .1, 2.0), 3)
    z = lerp(1.40, 1.20, ss(t, .5, 2.1))
    carx = lerp(1900, 842, k)
    wx = lerp(130, 296, prog(t, -.4, 1.5))
    cx = lerp(420, 634, ss(t, .3, 2.1))
    kampung(c, "day", cx, camy(z, 1300), z, t)
    with cam(c, cx, camy(z, 1300), z):
        fi = ss(t, 2.05, 2.55)
        if fi > 0:                       # he gets out on the far side of the car
            tx = carx - 6
            person(c, "tycoon", pose(x=tx, y=GY + 150 * (1 - fi) - 8, s=ST, f=-1, turn=lerp(.2, -.78, ss(t, 2.4, 2.8)), aF=(kf(t, (2.5, 10), (2.9, 40), (3.4, 40), (3.8, 12)), kf(t, (2.5, 110), (2.9, 60), (3.4, 60), (3.8, 112)))),
                   SMUG, t, seed=5)
        car(c, carx, 1306, 1.02, -1, -(1900 - carx) / 52, lights=bump(t, 1.9, 2.0, 2.15, 2.3) * .9)
        for i in range(8):
            q = (t * .9 + i / 8) % 1
            if 0 < prog(t, .3, 2.0) < 1:
                c.drawCircle(carx + 300 + q * 170, 1290 - q * 60 - (i % 3) * 8, 20 + 46 * q, P("#e8d3ac", .55 * (1 - q)))
        contact(c, wx, SW)
        p = walking(wx - 130, 16, step=56) if t < 1.5 else pose()
        p.update(x=wx, y=GY, s=SW, f=1, aF=(34, 92), aB=(40, 86), lean=lerp(2, -4, ss(t, 1.6, 1.9)))
        person(c, "wife", p, ekf(t, (.6, SOFT), (1.2, ex(by=.5, mc=.0, mw=.18, eye=1.1)), (2.4, ex(by=.35, ba=.35, mc=-.15, mw=.2))), t, seed=1, held_f=lambda cc, j: basket(cc, j.hF[0], j.hF[1] + 12, .95))
    vignette(c, .38)


def ico_house(q):
    q.drawRect(skia.Rect.MakeXYWH(-120, -120, 240, 240), P("#bfe3f2"))
    rect(q, -120, 46, 240, 80, "#8fc06a")
    rect(q, -58, -26, 116, 78, "#fff3d6")
    q.drawRect(skia.Rect.MakeXYWH(-58, -26, 116, 78), P(INK, 1, 5))
    shape(q, poly([(-74, -24), (0, -74), (74, -24)]), "#c5473d", INK, 5)
    for x in (-40, 18):
        rect(q, x, -10, 22, 22, "#7fb6cf")
        q.drawRect(skia.Rect.MakeXYWH(x, -10, 22, 22), P(INK, 1, 4))
    rect(q, -11, 14, 22, 38, "#8a5a33")
    q.drawRect(skia.Rect.MakeXYWH(-11, 14, 22, 38), P(INK, 1, 4))


def ico_car(q):
    q.drawRect(skia.Rect.MakeXYWH(-120, -120, 240, 240), P("#f8e3b0"))
    rect(q, -120, 34, 240, 90, "#cda876")
    car(q, 0, 44, .24, -1, 0)


def ico_gold(q):
    q.drawRect(skia.Rect.MakeXYWH(-120, -120, 240, 240), P("#7d1f3a"))
    glow(q, 0, 10, 120, "#ffd766", .8)
    for i, (x, y) in enumerate(((-34, 34), (0, 34), (34, 34), (-17, 12), (17, 12), (0, -10))):
        b = poly([(x - 22, y + 10), (x + 22, y + 10), (x + 15, y - 11), (x - 15, y - 11)])
        shape(q, b, "#ffcf4d", INK, 4.4)
    sparkle(q, 30, -34, 22, 1)
    sparkle(q, -36, -16, 14, 1)


def offer(c, t, d, A):
    a = "k01"
    th, tc, tg = A.w(a, "Rumah"), A.w(a, "kereta"), A.w(a, "emas")
    z = lerp(1.46, 1.58, smooth(t / d))
    dx, dy = drift(t, .8, 7)
    cx, cy = 552 + dx, camy(z, 1316) + dy
    kampung(c, "day", cx, cy, z, t)
    gloom = ss(t, d - 1.6, d + .2)
    if gloom > 0:
        with layer(c, gloom):
            kampung(c, "rain", cx, cy, z, t)
    with cam(c, cx, cy, z):
        car(c, 1010, 1296, .98, -1, .4, 0)
        contact(c, 366, SW)
        contact(c, 694, ST)
        op = ss(t, tg - .25, tg + .15)
        ges = ss(t, th - .40, th - .05) * (1 - .25 * bump(t, tc - .35, tc - .2, tc - .15, tc + .05))
        def box(cc, j):
            if op > 0:
                jewel_box(cc, j.hF[0] - 22, j.hF[1] - 6, .98 * back_out(op, 1.8), op, t)
        person(c, "tycoon", pose(x=694, y=GY, s=ST, f=-1, lean=5 + 2 * math.sin(t * 1.7), aF=(lerp(lerp(44, 92, ges), 98, op), lerp(lerp(74, -16, ges), 30, op)), aB=(16, 118),
                                 tilt=2 * math.sin(t * 2.3)), SMUG, t, seed=5, talk=A.talk(a, t), over=box)
        e = ekf(t, (0, ex(by=.3, ba=.4, mc=-.2, mw=.2)), (tg, ex(by=.5, ba=.6, mc=-.35, mw=.22, eye=1.1)), (d, SAD))
        person(c, "wife", pose(x=366, y=GY, s=SW, f=1, lean=-4 - 3 * op, aF=(34, 92), aB=(40, 86)), e, t, seed=1, held_f=lambda cc, j: basket(cc, j.hF[0], j.hF[1] + 12, .95))
        out = 1 - ss(t, d - .5, d - .1)
        for x, y, t0, fn in ((338, 634, th, ico_house), (544, 592, tc, ico_car), (750, 626, tg, ico_gold)):
            bubble_pic(c, x, y + 6 * math.sin(t * 2 + x), 90, prog(t, t0 - .08, t0 + .30) * out, fn)
    vignette(c, .42 + .15 * gloom)


def rich_umbrella(c, t, ext, talk=0.0, e=SMUG, op=1.0, hold=None, x=672):
    """The rich man holding his black umbrella out over her."""
    def um(cc, j):
        p = (j.hF[0], j.hF[1], 1.3, lerp(2, -13, ext))
        if hold is not None:
            hold["l"] = p
        umbrella(cc, *p, "lux", op=max(.03, op))
    return person(c, "tycoon", pose(x=x, y=GY, s=ST, f=-1, lean=6 * ext, aF=(lerp(82, 96, ext), lerp(6, -22, ext)), aB=(16, 118)), e, t, seed=5, talk=talk, held_f=um)


def offer2(c, t, d, A):
    a = "k02"
    z = lerp(1.74, 1.86, smooth(t / d))
    dx, dy = drift(t, .8, 9)
    cx, cy = 530 + dx, 1000 + dy
    op = prog(t, .05, .45)
    ext = ss(t, .25, .9)
    kampung(c, "rain", cx, cy, z, t)
    with cam(c, cx, cy, z):
        car(c, 1010, 1296, .98, -1, .4, 0)
        rain(c, t, 1.1, .55, .12, 5, near=False)
        hold = {}
        with layer(c, cf=RAINY):
            rich_umbrella(c, t, ext, A.talk(a, t), SMUG, op, hold)
            e = ekf(t, (.2, SAD), (.9, ex(by=.5, ly=-.8, mc=-.15, mw=.18, ba=.4)), (1.9, ex(mc=-.3, ba=.55, lid=.3, ly=.9)), (d, FIRM))
            j = person(c, "wife", pose(x=400, y=GY, s=SW, f=1, lean=-4, aF=(34, 92), aB=(40, 86), nod=kf(t, (.4, 0), (1.0, -.7), (1.7, -.5), (2.3, .5))), e, t, seed=1,
                       held_f=lambda cc, j: basket(cc, j.hF[0], j.hF[1] + 12, .95))
        if op > .6:
            umbrella_splash(c, *hold["l"], t)
        rain(c, t, 1.1, .8, .12, 9, clip=[umbrella_mask(*hold["l"])] if op > .5 else None)
    vignette(c, .55)


def flowers(c, t, d, k):
    """Memory: a tired husband with one wild flower."""
    z = lerp(1.58, 1.72, smooth(t / d))
    cx, cy = 540, camy(z, 1306)
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        g = ss(t, .35, .85)
        with layer(c, cf=DUSKT):
            contact(c, 424, SW)
            contact(c, 640, SH)
            def fl(cc, j):
                flower(cc, j.hF[0], j.hF[1], 1.25, lerp(40, -8, g))
            person(c, "hub_tired", pose(x=640, y=GY, s=SH, f=-1, aF=(lerp(-46, 92, g), lerp(70, 26, g)), aB=(8, 118), lean=4 * g, tilt=-3), ex(happy=1, mc=.85, mw=.34, blush=.8, sweat=.6), t, seed=2, held_f=fl)
            e = mixe(ex(by=.6, mc=.2, mw=.2, eye=1.1), ex(happy=1, mc=1, mw=.36, mo=.25, blush=1), ss(t, .7, 1.0))
            up = ss(t, .8, 1.15)
            person(c, "wife_apron", pose(x=424, y=GY, s=SW, f=1, aF=(lerp(20, 34, up), lerp(110, 8, up)), aB=(lerp(10, 46, up), lerp(118, 12, up)), tilt=4 * up), e, t, seed=1)
        for i in range(5):
            q = prog(t, .95 + i * .22, 2.3 + i * .22)
            if 0 < q < 1:
                heart(c, 534 + (8 + 40 * q) * math.sin(i * 2.4 + q * 3), 850 - 250 * q, 13 + 6 * (i % 3), "#ff5d73", math.sin(math.pi * q))
        glow(c, 700, 1000, 620, "#ffc070", .30)
        dust(c, t, 26, .7, col="#ffe6b0")
    # soft white memory frame
    baked(c, "memframe", lambda q: q.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(540, 900, 1120, [C("#fff2d8", 0), C("#fff2d8", 0), C("#fff2d8", .85)], [0, .55, 1]))), a=.9)


def reply(c, t, d, A):
    a = "i01"
    tm = A.w(a, "Tapi") - .22
    k = ss(t, tm, tm + .45)
    if k < 1:
        z = lerp(2.60, 2.80, t / max(.1, tm))
        dx, dy = drift(t, .6, 11)
        def back(q):
            kampung(q, "rain", 420, 940, 1.5, 0, house=False)
        baked(c, "reply_bg", back, blur=11)
        with cam(c, 388 + dx, 838 + dy, z):
            with layer(c, cf=RAINY):
                rich_umbrella(c, t, 1.0, x=712)
                e = ekf(t, (0, ex(mc=-.2, ba=.4, ly=.8, lid=.25)), (.45, ex(mc=.05, ba=.15, eye=1.02, mw=.24)), (tm, ex(mc=.25, ba=.2, eye=1.0, well=.5)))
                person(c, "wife", pose(x=400, y=GY, s=SW, f=1, nod=kf(t, (0, .7), (.5, 0)), aF=(34, 92), aB=(40, 86)), e, t, seed=1, talk=A.talk(a, t) * .8,
                       held_f=lambda cc, j: basket(cc, j.hF[0], j.hF[1] + 12, .95))
        rain(c, t, .7, .35, .12, 14)
        vignette(c, .55)
    if k > 0:
        with layer(c, k):
            flowers(c, t - tm, d - tm, k)
        flash(c, .55 * bump(t, tm, tm + .22, tm + .25, tm + .7), "#fff4dc")


def walkaway(c, t, d, A):
    a = "i02"
    ta = A.w(a, "asalkan")
    go = prog(t, ta + .50, d + .9)
    wx = 384 - 34 * ss(t, .0, .6) - 235 * go
    z = lerp(1.72, 1.34, smooth(prog(t, ta - .2, d)))
    cx = lerp(470, 372, smooth(prog(t, ta - .3, d - .2)))
    cy = lerp(1010, camy(1.34, 1300), smooth(prog(t, ta - .2, d)))
    kampung(c, "rain", cx, cy, z, t)
    with cam(c, cx, cy, z):
        car(c, 1010, 1296, .98, -1, .4, 0)
        rain(c, t, 1.2, .55, .12, 5, near=False)
        hold = {}
        op = prog(t, ta - .05, ta + .42)
        with layer(c, cf=RAINY):
            contact(c, wx, SW)
            def lux(cc, j):
                hold["l"] = (j.hF[0], j.hF[1], 1.3, -13 + 9 * ss(t, .6, 1.3))
                umbrella(cc, *hold["l"][:2], 1.3, hold["l"][3], "lux")
            person(c, "tycoon", pose(x=690, y=GY, s=ST, f=-1, aF=(lerp(96, 82, ss(t, .6, 1.3)), lerp(-22, 0, ss(t, .6, 1.3))), aB=(10, 120)),
                   ekf(t, (.3, SMUG), (.9, ex(mc=-.4, by=.8, mw=.22, mo=.12))), t, seed=5, held_f=lux)
            fl = flip(t, ta - .35, 1, -1, .3) if t < ta + .4 else dict(f=-1, turn=-.78)
            dist = 350 - wx if go > 0 else 0
            p = walking(max(0, dist), 14, step=56) if go > 0 else pose()
            up = ss(t, ta - .3, ta + .05)
            p.update(x=wx, y=GY, s=SW, wet=1 - .2 * op, **fl)
            def um(cc, j):
                hold["o"] = (j.hF[0], j.hF[1], 1.22, 1)
                umbrella(cc, j.hF[0], j.hF[1], 1.22, 1, "old", op=max(.03, op))
            bk = lambda cc, j: basket(cc, j.hB[0], j.hB[1] + 12, .95)
            if fl["f"] < 0:              # turned away: umbrella in the front hand, basket behind her
                p.update(aF=(lerp(20, 84, up), lerp(100, 6, up)), aB=(-24, 100))
            else:
                p.update(aF=(24, 104), aB=(42, 88), nod=-.25)
            e = ekf(t, (0, ex(mc=.3, ba=.2, eye=.95)), (.6, ex(happy=1, mc=.5, mw=.28, ba=.2)), (ta, SMILE))
            j = person(c, "wife", p, e, t, seed=1, talk=A.talk(a, t) * .8, held_f=um if fl["f"] < 0 else None, held_b=bk)
        if op < .6:
            head_wet(c, j, t, 1)
        clips = [umbrella_mask(*hold["l"])]
        umbrella_splash(c, *hold["l"], t)
        if op > .5 and "o" in hold:
            clips.append(umbrella_mask(*hold["o"]))
            umbrella_splash(c, *hold["o"], t, seed=4)
        rain(c, t, 1.2, .8, .12, 9, clip=clips)
        splashes(c, t, 1236, 1396, 34, .5)
    vignette(c, .5)


# ================================================================= 7. always there when he had nothing
def blanket(cc, x0, x1, y0, y1, t):
    p = skia.Path()
    b = 3 * math.sin(t * 1.7)
    p.moveTo(x0, y1)
    p.lineTo(x0 - 4, y0 + 16)
    p.cubicTo(x0 + 30, y0 - 14 - b, x0 + 120, y0 - 16 - b, (x0 + x1) / 2, y0 + 2)
    p.cubicTo(x1 - 120, y0 + 10, x1 - 40, y0 - 16, x1, y0 + 26)
    p.lineTo(x1 + 8, y1)
    p.close()
    cc.drawPath(p, P("#5f86b3"))
    cc.save()
    cc.clipPath(p, doAntiAlias=True)
    cols = ["#d9785f", "#f0c36a", "#6fa58c", "#8f77ad"]
    for i in range(12):
        for k in range(3):
            if (i + k) % 2 == 0:
                rect(cc, x0 + i * 38, y0 - 20 + k * 38, 38, 38, cols[(i * 2 + k) % 4], .9)
    cc.restore()
    cc.drawPath(p, P(INK, 1, 6))


def sick(c, t, d, A):
    z = lerp(1.44, 1.56, smooth(t / d))
    dx, dy = drift(t, .7, 13)
    cx, cy = 446 + dx, 1070 + dy
    dawn = smooth(prog(t, d * .35, d))
    with layer(c, cf=tint(.98, .95, .93)):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            c.drawRect(skia.Rect.MakeXYWH(104, 478, 144, 184), P(shader=lin((0, 478), (0, 662), [C("#f6b88a", .9 * dawn), C("#ffe9b8", .9 * dawn)])))
            bx, by = bulb(c, 700, 330, 300, t)
            # mattress + pillow + husband lying down
            rect(c, 150, 1246, 600, 46, "#e9e2cf", r=16)
            c.drawRoundRect(skia.Rect.MakeXYWH(150, 1246, 600, 46), 16, 16, P(INK, 1, 6))
            for i in range(8):
                c.drawLine(176 + i * 74, 1250, 176 + i * 74, 1290, P("#8fa6c9", .8, 6))
            rect(c, 162, 1206, 164, 50, "#ffffff", r=22)
            c.drawRoundRect(skia.Rect.MakeXYWH(162, 1206, 164, 50), 22, 22, P(INK, 1, 5.4))
            c.save()
            c.translate(746, 1190)
            c.rotate(-90)
            person(c, "hub_home", pose(x=0, y=0, s=1.12, f=1, turn=.30, breathe=.6, aF=(10, 118), aB=(4, 118)), mixe(SICK, ex(happy=-1, mc=.1, mw=.2, ba=.3, blush=.7), dawn), t, seed=2)
            c.restore()
            blanket(c, 410, 744, 1140, 1250, t)
            # damp cloth on the forehead
            hx, hy = 746 - 1.12 * (LEG + TORSO + NECK + R * .93) - 6, 1190
            c.save()
            c.translate(hx - 47, hy - 14)
            c.rotate(-78)
            rect(c, -40, -13, 84, 25, "#cfe8f7", r=8)
            c.drawRoundRect(skia.Rect.MakeXYWH(-40, -13, 84, 25), 8, 8, P(INK, 1, 5))
            c.restore()
            contact(c, 500, 1.2, 1340, .3, 120)
            dab = math.sin(t * 2.6)
            sleepy = ss(t, d * .5, d * .7)
            person(c, "wife", pose(x=516, y=1346, s=1.14, f=-1, seat="simpuh", lean=12 + 3 * sleepy, nod=.5, tilt=-4 - 4 * sleepy, aF=(116 + 5 * dab, 30 + 4 * dab), aB=(84, 82)),
                   ex(mc=-.15, ba=.75, lid=.3, eye=.9, ly=.7), t, seed=1)
            bowl(c, 690, 1342, .95, food="#fff7e6")
            steam(c, 690, 1288, t, .8, .5)
            bulb_light(c, bx, by, .9 - .5 * dawn, 760)
            glow(c, 176, 570, 640, "#ffcf96", .36 * dawn)
    vignette(c, .6)


def bench(cc, x, y, w=420):
    for sx in (-w / 2 + 34, w / 2 - 34):
        cc.drawLine(x + sx, y + 12, x + sx, y + 92, P(INK, 1, 22))
        cc.drawLine(x + sx, y + 12, x + sx, y + 92, P("#8a5a33", 1, 12))
    rect(cc, x - w / 2, y, w, 24, "#b07a48", r=5)
    cc.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 24), 5, 5, P(INK, 1, 5.4))


def sit(x, y, s, f, **k):
    """Seated on a bench whose top is ~92 px above the ground."""
    d = dict(x=x, y=y, s=s, f=f, hip=.47, lF=(58, 0), lB=(38, 0))
    d.update(k)
    return pose(**d)


def comfort(c, t, d, A):
    z = lerp(1.60, 1.74, smooth(t / d))
    dx, dy = drift(t, .7, 15)
    cx, cy = 552 + dx, camy(z, 1310) + dy
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            soft_shadow(c, 552, GY + 4, 280, 22, .4)
            bench(c, 552, GY - 98, 470)
            up = ss(t, d * .42, d * .8)
            # helmet left on the ground
            c.save()
            c.translate(846, GY - 4)
            c.scale(58, 58)
            q = skia.Path()
            q.moveTo(-1.10, -.10)
            q.cubicTo(-1.12, -.86, -.55, -1.2, 0, -1.2)
            q.cubicTo(.55, -1.2, 1.12, -.86, 1.10, -.10)
            q.close()
            shape(c, q, "#ffc92e", INK, .09)
            b = skia.Path()
            b.addRoundRect(skia.Rect.MakeLTRB(-1.3, -.2, 1.3, 0), .1, .1)
            shape(c, b, "#ffc92e", INK, .09)
            c.restore()
            e = mixe(ex(mc=-.6, ba=1, lid=.5, ly=.8, well=.9, eye=.8), ex(mc=.35, ba=.6, well=.9, by=.2), up)
            person(c, "hub_home", sit(664, GY, SH, -1, lean=lerp(9, 3, up), nod=lerp(1.0, .1, up), tilt=lerp(-7, 0, up), aF=(lerp(54, 44, up), 88), aB=(lerp(60, 30, up), 90)), e, t, seed=2)
            pat = 5 * math.sin(t * 4.5)
            person(c, "wife", sit(462, GY, SW, 1, lean=5, tilt=5, aB=(120, 24 + pat), aF=(60, 84), nod=.15), mixe(ex(mc=.25, ba=.6, eye=.95), WARM, up), t, seed=1,
                   over=lambda cc, j: (limb(cc, seg(j.sB, j.eB, .9), j.eB, j.hB, j.s), hand_draw(cc, j.hB, j.s)))
        glow(c, 820, 1010, 520, "#ffb060", .28)
        dust(c, t, 20, .6, col="#ffd9a0")
    vignette(c, .55)


def care(c, t, d, A):
    tc = A.w("n08", "Bila", n=2) - .38
    if t < tc:
        sick(c, t, tc, A)
    else:
        comfort(c, t - tc, d - tc, A)


def pawn(c, t, d, A):
    tg = A.w("n09", "gadaikan")
    off = ss(t, .55, 1.45)              # bangle slides off the wrist
    down = ss(t, tg - .25, tg + .45)    # and is laid on the counter
    z = lerp(1.08, 1.20, smooth(t / d))
    dx, dy = drift(t, .7, 17)
    cx, cy = 548 + dx, lerp(930, 962, down) + dy
    ct = pawnshop(c, cx, cy, z)
    with cam(c, cx, cy, z):
        def wrist(cc, j):
            p0 = seg(j.eF, j.hF, .72)
            an = math.degrees(math.atan2(j.hF[1] - j.eF[1], j.hF[0] - j.eF[0]))
            if off < .98:
                q = seg(p0, (j.hF[0] + (j.hF[0] - j.eF[0]) * .22, j.hF[1] + (j.hF[1] - j.eF[1]) * .22), off)
                cc.save()
                cc.translate(*q)
                cc.rotate(an)
                bangle(cc, 0, 0, 10, 27, 11, .9 * abs(math.sin(t * 2.4)))
                cc.restore()
        hB = kf(t, (0, (52, 100)), (.5, (96, 22)), (1.45, (128, 4)), (tg - .25, (122, 8)), (tg + .45, (116, 112)), (tg + 1.2, (74, 108)))
        def inhand(cc, j):
            if off >= .98 and down < .98:
                x, y = j.hB
                cc.save()
                cc.translate(x + 12, y + lerp(27, 14, down))
                bangle(cc, 0, 0, 29, lerp(29, 12, down), 11, abs(math.sin(t * 2.4)) + .3)
                cc.restore()
        e = ekf(t, (0, ex(mc=-.05, ba=.6, ly=.9, lid=.2)), (1.3, HURT), (tg + .3, mixe(HURT, CRY, .75)))
        person(c, "wife", pose(x=420, y=1560, s=1.92, f=1, lean=3, nod=.7, turn=.55, aF=(kf(t, (0, 82), (1.4, 78), (tg, 40)), kf(t, (0, 16), (1.4, 12), (tg, 62))), aB=hB, armtop=True), e, t, seed=1,
               over=lambda cc, j: (wrist(cc, j), arm_back_top(cc, j), inhand(cc, j)))
        ct(c)
        a = ss(t, tg + .35, tg + .5)
        rect(c, 566, 1148, 214, 20, "#7d1f3a", 1, r=8)
        c.drawRoundRect(skia.Rect.MakeXYWH(566, 1148, 214, 20), 8, 8, P(INK, 1, 5))
        if a > 0:
            bangle(c, 672, 1139, 50, 14, 12, 1.2 * abs(math.sin(t * 2.4)), a)
        # the shopkeeper's hand pushes the money across
        pay = ss(t, tg + .30, tg + .74)
        if pay > 0:
            hx, hy = lerp(1230, 958, pay), lerp(1330, 1196, pay)
            for i in range(4):
                c.save()
                c.translate(hx - 62, hy - 10 - i * 7)
                c.rotate(-6 + i * 2)
                rect(c, -62, -22, 124, 40, ["#7fb77e", "#8fc98c"][i % 2], r=4)
                c.drawRoundRect(skia.Rect.MakeXYWH(-62, -22, 124, 40), 4, 4, P(INK, 1, 4))
                c.drawCircle(0, -2, 11, P("#dff0d6", 1, 4))
                c.restore()
            c.drawLine(hx + 330, hy + 190, hx + 60, hy + 34, P(INK, 1, 62))
            c.drawLine(hx + 330, hy + 190, hx + 78, hy + 44, P("#4a5a72", 1, 50))
            c.drawLine(hx + 70, hy + 40, hx + 4, hy + 2, P(INK, 1, 25))
            c.drawCircle(hx, hy, 18, P(SKIN))
            c.drawCircle(hx, hy, 18, P(INK, 1, 8))
    glow(c, 540, 330, 560, "#ffd98a", .22)
    vignette(c, .62)


def arm_back_top(cc, j):
    """Back hand passing in front of the body (used for the bangle)."""
    limb(cc, seg(j.sB, j.eB, .8), j.eB, j.hB, j.s)
    hand_draw(cc, j.hB, j.s)


def give(c, t, d, A):
    """She hands him the money; he notices the bare wrist."""
    z = lerp(1.68, 1.84, smooth(t / d))
    dx, dy = drift(t, .7, 19)
    cx, cy = 540 + dx, camy(z, 1330) + dy
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            contact(c, 420, SW)
            contact(c, 656, SH)
            g = ss(t, .05, .55)
            tk = ss(t, .6, 1.0)
            person(c, "hub_home", pose(x=656, y=GY, s=SH, f=-1, aF=(lerp(20, 82, tk), lerp(112, 62, tk)), aB=(lerp(10, 76, tk), lerp(118, 66, tk)), nod=lerp(.1, .55, ss(t, 1.0, 1.5))),
                   ekf(t, (0, NEUTRAL), (.6, SHOCK), (1.4, mixe(HURT, SHOCK, .3)), (2.2, CRY)), t, seed=2)
            person(c, "wife", pose(x=420, y=GY, s=SW, f=1, aF=(lerp(20, 98, g), lerp(112, 58, g)), aB=(lerp(20, 92, g), lerp(112, 62, g))),
                   mixe(SOFT, ex(happy=1, mc=.6, mw=.3, ba=.5, blush=.6), ss(t, .8, 1.2)), t, seed=1, over=lambda cc, j: envelope(cc, (j.hF[0] + j.hB[0]) / 2 + 16, j.hF[1] - 6, 1.05, -6))
        glow(c, 820, 1010, 520, "#ffb060", .28)
    vignette(c, .5)


def pawn_give(c, t, d, A):
    tc = A.w("n09", "Supaya") - .18
    if t < tc:
        pawn(c, t, tc, A)
    else:
        give(c, t - tc, d - tc, A)


def promise(c, t, d, A):
    a = "s01"
    te = A.e(a)
    hug = ss(t, te + .05, te + .65)
    z = lerp(1.95, 2.15, smooth(t / d))
    dx, dy = drift(t, .6, 21)
    cx, cy = lerp(548, 530, hug) + dx, 948 + dy
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            hx, wx = lerp(644, 626, hug), lerp(440, 494, hug)
            shake = 1.5 * math.sin(t * 21) * (1 - hug)
            e1 = ekf(t, (0, CRY), (te, CRY), (te + .6, ex(happy=-1, mc=-.3, mw=.3, ba=.9, tear=1, blush=.7)))
            e2 = ekf(t, (0, ex(mc=.25, ba=.7, well=1, eye=.95)), (te * .6, ex(mc=.55, ba=.6, well=1, blush=.6)), (te + .5, ex(happy=1, mc=.7, mw=.32, ba=.5, tear=.8, blush=.8)))
            ph = pose(x=hx + shake, y=GY, s=SH, f=-1, lean=3 + 5 * hug, nod=.35 + .25 * hug, tilt=lerp(0, 5, hug), aF=(86, 48), aB=(lerp(80, 60, hug), lerp(52, 84, hug)))
            reach(ph, "F", (wx - 14, 1000), hug)
            jh = person(c, "hub_home", ph, e1, t, seed=2, talk=A.talk(a, t))
            person(c, "wife", pose(x=wx, y=GY, s=SW, f=1, lean=4 * hug, tilt=lerp(0, 8, hug), aF=(lerp(90, 84, hug), lerp(50, 62, hug)), aB=(lerp(84, 90, hug), lerp(54, 20, hug))), e2, t, seed=1)
            if hug > .25:                # the same arm, now in front of her shoulder
                with layer(c, ss(hug, .25, .55)):
                    arm(c, jh.sF, jh.eF, jh.hF, SH, LOOKS["hub_home"], True)
        glow(c, 720, 980, 520, "#ffb060", .30)
        dust(c, t, 22, .7, col="#ffd9a0")
        if hug > .6:
            for i in range(3):
                q = prog(t, te + .5 + i * .2, te + 1.7 + i * .2)
                if 0 < q < 1:
                    heart(c, 520 + 30 * math.sin(i * 2 + q * 3), 740 - 130 * q, 13 + 4 * i, "#ff5d73", math.sin(math.pi * q))
    vignette(c, .5)


# ================================================================= 8. fortune changes
def rise(c, t, d, A):
    a = "n10"
    t2 = A.w(a, "kedai") - .10
    t3 = A.w(a, "syarikat") - .12
    k2, k3 = smooth(prog(t, t2 - .1, t2 + .8)), smooth(prog(t, t3 - .15, t3 + 1.0))
    z = lerp(lerp(1.42, 1.22, k2), .60, k3)
    cx = 540
    cy = lerp(lerp(camy(1.42, 1296), camy(1.22, 1300), k2), camy(.60, 1330), k3)
    if t < t3 + .5:
        kampung(c, "day", cx, cy, max(z, 1.0), t, house=False)
    if k3 > 0:
        with layer(c, ss(t, t3 - .15, t3 + .35)):
            baked(c, "rise_city", lambda q: (q.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, 1350), ["#6fb1e6", "#cfe8f4", "#fff2d4"], [0, .7, 1]))),
                                             cloud(q, 190, 330, 1.1), cloud(q, 860, 520, .9), cloud(q, 700, 180, .7),
                                             skyline(q, 1330, 4, "#a9c4da", .0, 200, 620), skyline(q, 1336, 9, "#8dacc7", .10, 120, 400),
                                             q.drawRect(skia.Rect.MakeLTRB(-10, 1322, W + 10, H), P(shader=lin((0, 1322), (0, H), ["#aab3c4", "#6a7388"]))),
                                             q.drawLine(0, 1322, W, 1322, P(INK, 1, 5))))
    with cam(c, cx, cy, z):
        sq = lambda t0: 1 + .10 * math.exp(-5 * max(0, t - t0)) * math.sin(max(0, t - t0) * 15)
        if t < t2:
            stall(c, 540, GY - 10, t)
            contact(c, 352, SH)
            contact(c, 742, SW)
            fr = math.sin(t * 6)
            person(c, "hub_home", pose(x=356, y=GY, s=SH, f=1, aF=(88 + 8 * fr, 46 + 8 * math.cos(t * 6)), aB=(30, 100)), JOY, t, seed=2)
            person(c, "wife_apron", pose(x=742, y=GY, s=SW, f=-1, aF=(70, 46 + 5 * math.sin(t * 3)), aB=(40, 80)), WARM, t, seed=1)
        elif t < t3:
            c.save()
            c.translate(540, 1240)
            k = back_out(prog(t, t2, t2 + .42), 1.9)
            c.scale(lerp(.5, 1, k) * (2 - sq(t2 + .3)), lerp(.25, 1, k) * sq(t2 + .3))
            c.translate(-540, -1240)
            shop(c, 540, 1240, t)
            c.restore()
            contact(c, 262, SH)
            contact(c, 788, SW)
            wv = math.sin(t * 7)
            person(c, "hub_shop", pose(x=262, y=GY + 6, s=SH, f=-1, turn=-.15, aF=(84, -72 + 9 * wv), aB=(8, 118)), JOY, t, seed=2)
            sw_ = math.sin(t * 5)
            person(c, "wife_apron", pose(x=788, y=GY + 6, s=SW, f=1, lean=8, aF=(52 + 22 * sw_, 96), aB=(30, 48), nod=.4), SOFT, t, seed=1, held_f=lambda cc, j: broom(cc, j.hB, j.hF))
        else:
            c.save()
            c.translate(540, 1262)
            k = ease_out(prog(t, t3, t3 + .85), 4)
            c.scale(1 + .10 * (1 - k), k * sq(t3 + .55))
            c.translate(-540, -1262)
            tower(c, 540, 1262, 1690, 640)
            c.restore()
            contact(c, 470, SH * 1.5)
            person(c, "hub_rich", pose(x=470, y=GY + 34, s=SH * 1.55, f=1, turn=.15, aF=(-30, 74), aB=(30, 74), bF=-1, bB=-1, lF=(-20, 0), lB=(20, 0)), SMUG, t, seed=2)
            # she is still there ... but already far off to the side
            contact(c, 1010, SW * 1.1)
            person(c, "wife", pose(x=1050, y=GY + 26, s=SW * 1.25, f=-1, aF=(30, 100), aB=(20, 108)), SOFT, t, seed=1, over=lambda cc, j: tiffin(cc, j.hF[0], j.hF[1] - 2, .82))
        puff(c, 540, 1262, prog(t, t2 - .05, t2 + .7), 1.0)
        puff(c, 540, 1270, prog(t, t3 - .05, t3 + .9), 1.3)
        if t > t3:
            coins(c, t, 540, 640, -400, 1300, 26, 5, ss(t, t3 + .1, t3 + .5))
    vignette(c, .28)


# ================================================================= 9. big house, small wife
def lonely(c, t, d, A):
    z = lerp(1.62, 1.0, smooth(prog(t, -.3, d + .2)))
    cy = lerp(1010, 960, smooth(prog(t, 0, d)))
    with layer(c, cf=tint(.97, .99, 1.03)):
        tb = longhall(c, z, t, cy)
        with cam(c, 540, cy, z, par=.9):
            clock_face(c, 540, 652, 31, lerp(8.05, 11.2, smooth(prog(t, .2, d - .4))))
            e = ekf(t, (0, SOFT), (d * .35, NEUTRAL), (d * .6, SAD), (d, HURT))
            look = lerp(.5 * math.sin(t * 1.3), 0, ss(t, d * .5, d * .7))
            ch = skia.Path()
            ch.addRoundRect(skia.Rect.MakeXYWH(474, 858, 132, 220), 34, 34)
            shape(c, ch, "#5a2a45", INK, 4)
            person(c, "wife", pose(x=540, y=1146, s=.66, f=1, turn=look, nod=.6 * ss(t, d * .5, d * .8), aF=(4, 92), aB=(10, 92)), e, t, seed=1)
            bg(c, "lh_table", tb)
            for x, fd in ((478, "curry"), (540, "rice"), (602, "veg")):
                plate(c, x, 1072 + (4 if fd == "rice" else 0), .44, fd)
                steam(c, x, 1056, t, .45, .8 * (1 - ss(t, d * .25, d * .6)), 2)
        with cam(c, 540, cy, z, par=.6):
            chandelier(c, 540, -60, 1.06, t)
    vignette(c, .55)


def passby(c, t, d, A):
    a = "s02"
    ts = A.s(a)
    z = 1.5
    dx, dy = drift(t, .6, 23)
    vx = 236
    hx = 1010 - vx * t
    pass_t = (1010 - 470) / vx
    cx = lerp(560, 500, smooth(prog(t, pass_t - .6, d))) + dx
    cz = lerp(z, 1.72, smooth(prog(t, pass_t + .1, d + .3)))
    with layer(c, cf=COLDT):
        mansion(c, cx, camy(cz, 1306) + dy, cz, t)
        with cam(c, cx, camy(cz, 1306) + dy, cz):
            dining_table(c, 930, 1046, 520)
            for x, fd in ((760, "curry"), (880, "veg")):
                plate(c, x, 1036, .9, fd)
            contact(c, 430, SW)
            contact(c, hx, SH)
            tr = kf(t, (pass_t - .35, .78), (pass_t + .45, -.78))
            f = 1 if tr > 0 else -1
            e = ekf(t, (0, SMILE), (ts + .1, SMILE), (ts + .7, SHOCK), (pass_t + .5, SAD), (pass_t + 1.2, HURT))
            low = ss(t, pass_t + .3, pass_t + 1.0)
            def pl(cc, j):
                plate(cc, (j.hF[0] + j.hB[0]) / 2 + 26 * 1, min(j.hF[1], j.hB[1]) - 8, .92, "rice")
                steam(cc, (j.hF[0] + j.hB[0]) / 2 + 26, j.hF[1] - 40, t, .7, .6 * (1 - low))
            person(c, "wife_apron", pose(x=430, y=GY, s=SW, f=1, turn=tr, aF=(lerp(74, 48, low), lerp(38, 74, low)), aB=(lerp(80, 60, low), lerp(38, 74, low)), nod=.5 * low, tilt=-4 * low), e, t, seed=1, over=pl)
            p = walking(1010 - hx, 14, step=68)
            p.update(x=hx, y=GY + 12, s=SH, f=-1, aF=(62, 2), nod=.5)
            person(c, "hub_rich", p, ex(mc=.12, eye=.7, ly=.8, lx=-.4, mw=.22, blush=.1), t, seed=2, talk=A.talk(a, t) * .8, held_f=lambda cc, j: phone(cc, j.hF[0] - 6, j.hF[1] - 18, 1.0, -14, 1.0))
        with cam(c, cx, camy(cz, 1306) + dy, cz, par=.7):
            chandelier(c, 640, 40, 1.0, t)
    vignette(c, .58)


def shirt_held(cc, x, y, s, k=1.0):
    """The stained shirt hanging from her hands."""
    cc.save()
    cc.translate(x, y)
    cc.scale(s, s)
    q = skia.Path()
    q.moveTo(-58, -4)
    q.cubicTo(-20, 12, 20, 12, 58, -4)
    q.cubicTo(66, 60, 74, 130, 60, 196)
    q.cubicTo(20, 214, -26, 206, -64, 192)
    q.cubicTo(-76, 130, -66, 60, -58, -4)
    q.close()
    shape(cc, q, "#fbfcff", INK, 5)
    for a, b, m in (((-30, 24), (-40, 180), (-22, 100)), ((34, 24), (38, 186), (24, 110))):
        cc.drawPath(quad(a, m, b), P("#b9c4de", .9, 4))
    for sg in (-1, 1):
        shape(cc, poly([(0, 12), (sg * 40, 0), (sg * 46, 34), (sg * 18, 46)]), "#ffffff", INK, 4)
    cc.save()                            # the lipstick mark on the collar
    cc.translate(30, 23)
    cc.rotate(-14)
    lp = skia.Path()
    lp.moveTo(-15, 0)
    lp.cubicTo(-9, -8, -4, -8, 0, -4)
    lp.cubicTo(4, -8, 9, -8, 15, 0)
    lp.cubicTo(7, 9, -7, 9, -15, 0)
    cc.drawPath(lp, P("#d3203f"))
    cc.restore()
    cc.restore()


def ironing(c, t, d, A):
    tk, tb = A.w("n12", "ada") - .55, A.w("n12", "Bukan") - .30
    if t < tk:
        z = lerp(1.60, 1.76, t / tk)
        cx, cy = 560, 996
        with layer(c, cf=COLDT):
            iron_room(c, cx, cy, z)
            with cam(c, cx, cy, z):
                m = math.sin(t * 2.5)
                stop = ss(t, tk - .7, tk - .3)
                contact(c, 486, SW)
                j = person(c, "wife_apron", pose(x=486, y=GY, s=SW * 1.04, f=1, lean=7 + 2 * m, nod=.55, aF=(100 + 20 * m * (1 - stop), 54), aB=(70, 74)),
                           ekf(t, (tk - .7, ex(mc=.1, ba=.35, ly=.8, lid=.15, eye=.9)), (tk - .2, ex(mc=-.2, ba=.3, ly=.8, by=.4, eye=1.1, mw=.2))), t, seed=1)
                iron_board(c, 650, 1026, 560)
                shirt_flat(c, 670, 1026, 1.05)
                iron_tool(c, j.hF[0] + 8, 1010, 1.0)
                limb(c, seg(j.eF, j.hF, .2), seg(j.eF, j.hF, .6), j.hF, j.s)
                hand_draw(c, j.hF, j.s)
                steam(c, j.hF[0] + 40, 1000, t, 1.1, .55, 4)
        vignette(c, .5)
    elif t < tb:
        collar_closeup(c, t, prog(t, tk, tb + .3))
        vignette(c, .45)
    else:
        u = t - tb
        z = lerp(2.05, 2.35, smooth(prog(u, 0, d - tb)))
        baked(c, "iron_bg", lambda q: iron_room(q, 520, 860, 1.7), blur=10)
        with layer(c, cf=COLDT):
            with cam(c, 484, 892, z):
                e = ekf(u, (0, SHOCK), (.45, HURT), (1.1, CRY))
                person(c, "wife_apron", pose(x=470, y=GY, s=SW * 1.04, f=1, turn=.35, nod=.5, aF=(-6, 84), aB=(84, 74), bB=-1, tilt=3), e, t, seed=1,
                       over=lambda cc, j: (shirt_held(cc, (j.hF[0] + j.hB[0]) / 2, (j.hF[1] + j.hB[1]) / 2, .96), hand_draw(cc, j.hF, j.s), hand_draw(cc, j.hB, j.s)))
        vignette(c, .6)


# ================================================================= 10. anniversary
def packing(c, t, d, A):
    z = lerp(1.62, 1.74, smooth(t / d))
    dx, dy = drift(t, .6, 25)
    cx, cy = 540 + dx, 1000 + dy
    mansion(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        # calendar with today's date ringed
        c.save()
        c.translate(764, 662)
        c.rotate(2)
        rect(c, -84, -96, 168, 196, "#fffaf0")
        rect(c, -84, -96, 168, 44, "#c5473d")
        for i in range(20):
            rect(c, -66 + (i % 5) * 30, -34 + (i // 5) * 31, 15, 15, "#8a8478", .7)
        c.drawRect(skia.Rect.MakeXYWH(-84, -96, 168, 196), P(INK, 1, 6))
        k = ss(t, .35, .8)
        hx, hy = -66 + 3 * 30 + 7, -34 + 2 * 31 + 7
        c.drawArc(skia.Rect.MakeLTRB(hx - 24, hy - 24, hx + 24, hy + 24), -90, 360 * k, False, P("#e2474d", 1, 6))
        heart(c, hx, hy, 11 * k, "#e2474d")
        c.restore()
        contact(c, 470, SW)
        lid = ss(t, d * .42, d * .62)
        e = mixe(SMILE, WARM, ss(t, d * .4, d * .6))
        def tif(cc, j):
            pass
        person(c, "wife_apron", pose(x=440, y=GY, s=SW * 1.06, f=1, lean=5, nod=.35, aF=(96, lerp(-24, 40, lid)), aB=(80, 74)), e, t, seed=1)
        dining_table(c, 600, 1066, 620)
        plate(c, 800, 1058, .95, "fish")
        steam(c, 800, 1030, t, .8, .6)
        c.save()
        tx, ty = 572, 924
        tiffin(c, tx, ty, 1.16, handle=lid > .98)
        if lid < .98:                    # open top tier with curry, lid still in her hand
            rect(c, tx - 40, ty - 6, 80, 50, "#000000", 0)
        c.restore()
        for i in range(4):
            q = (t * .42 + i / 4) % 1
            heart(c, tx + 40 * math.sin(i * 2.2 + q * 3), ty - 30 - 190 * q, 10 + 4 * (i % 3), "#ff8f9d", .9 * math.sin(math.pi * q))
    glow(c, 540, 700, 700, "#ffd9a0", .22)
    vignette(c, .42)


def walk_city(c, t, d, A):
    z = 1.42
    wx = -30 + 118 * t
    cx = wx + 186
    cy = camy(z, 1296)
    city(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        street_lamp(c, 520, 1236)
        rain(c, t, .9, .45, .12, 5, near=False)
        hold = {}
        def draw(cc, main=True):
            def um(k, j):
                hold["p"] = (j.hF[0], j.hF[1], 1.2, 7 + 1.5 * math.sin(t * 4))
                umbrella(k, *hold["p"], "old")
            p = walking(118 * t + 20, 12, step=58)
            p.update(x=wx, y=GY, s=SW, f=1, aF=(70, 6), aB=(22 + 6 * math.sin(t * 5), 108))
            person(cc, "wife", p, WARM if (t % 3) < 1.4 else SMILE, t, seed=1, held_f=um, held_b=lambda k, j: tiffin(k, j.hB[0], j.hB[1] - 2, 1.0, 5 * math.sin(t * 5)))
        mirror(c, GY + 4, .20, lambda k: draw(k))
        with layer(c, cf=NIGHT):
            contact(c, wx, SW)
            draw(c)
        umbrella_splash(c, *hold["p"], t)
        rain(c, t, .9, .7, .12, 9, clip=[umbrella_mask(*hold["p"])])
        splashes(c, t, 1240, 1500, 40, .5)
        lamp_light(c, 520, 1236, on=.8)
        city_glow(c)
    vignette(c, .55)


def anniversary(c, t, d, A):
    tc = A.w("n13", "aku", n=2) - .30
    if t < tc:
        packing(c, t, tc, A)
    else:
        walk_city(c, t - tc, d - tc, A)


BAG_HAND = (-36, 108)                    # far hand, trailing behind her, so the bag and both hands are always visible


def bag_in_hand(k, j):
    handbag(k, j.hB[0], j.hB[1], .94)


def ease_arms(p, k, aF=None, aB=None):
    """Blend the swinging arms of a walk into a standing pose (no jump on the last step)."""
    for n, v in (("aF", aF), ("aB", aB)):
        if v is not None:
            p[n] = (lerp(p[n][0], v[0], k), lerp(p[n][1], v[1], k))
    return p


def couple(cc, t, hx=770, wx=905, f=1, laugh=True, hold=None, eh=None, ew=None, talk=0.0, walk_=0.0, ang=None, turn=None):
    """Husband sheltering the other woman: he now holds HIS umbrella over her the way his wife once did for him."""
    ew = ew or ex(happy=1, mc=.9, mw=.34, blush=.6)
    eh = eh or ex(happy=1, mc=.8, mw=.34, blush=.4)
    pw = walking(walk_, 12, step=52) if walk_ else pose()
    pw.update(x=wx, y=GY, s=SF, f=-1 if not walk_ else f, aF=(46, 88), aB=(-46, 96) if walk_ else BAG_HAND, tilt=0 if walk_ else (-3 if f > 0 else 2))
    if f < 0 and not walk_:
        pw["aF"] = (58, 78)
    if turn is not None:                 # both heads swing round during a turn
        pw["turn"] = turn
    person(cc, "woman", pw, ew, t, seed=4, held_b=bag_in_hand)
    a = ang if ang is not None else (11 if f > 0 else 3)
    def um(k, j):
        h = j.hF if f > 0 else j.hB
        p = (h[0], h[1], 1.32, a)
        if hold is not None:
            hold["c"] = p
        umbrella(k, *p, "lux")
    ph = walking(walk_, 10, step=66) if walk_ else pose()
    if turn is not None:
        ph["turn"] = turn
    if f > 0:
        ph.update(x=hx, y=GY, s=SH, f=f, aF=(62, -10), aB=(6, 118))
        return person(cc, "hub_rich", ph, eh, t, seed=2, talk=talk, held_f=um)
    ph.update(x=hx, y=GY, s=SH, f=f, aF=(10, 118), aB=(-58, 2), bB=-1)
    return person(cc, "hub_rich", ph, eh, t, seed=2, talk=talk, held_b=um)


def reveal(c, t, d, A):
    t0, tn, tm = A.w("n14", "situ"), A.w("n14", "aku"), A.w("n14", "Sedang")
    pan = smooth(prog(t, t0 + .10, tn + .20))
    z = lerp(1.62, 1.72, pan)
    cx = lerp(300, 812, pan)
    cy = camy(z, 1300)
    city(c, cx, cy, z, t)
    # the other woman comes out of the door and slips under his umbrella
    come = smooth(prog(t, tn + .45, tm + .15))
    wmx = lerp(1290, 905, come)
    near_ = ss(t, tm - .55, tm + .25)
    with cam(c, cx, cy, z):
        street_lamp(c, 70, 1236)
        rain(c, t, 1.1, .5, .12, 5, near=False)
        hold = {}
        def wf(cc):
            def um(k, j):
                hold["o"] = (j.hF[0], j.hF[1], 1.2, 5)
                umbrella(k, *hold["o"], "old")
            person(cc, "wife", pose(x=250, y=GY, s=SW, f=1, aF=(70, 6), aB=(20, 108)), ekf(t, (0, WARM), (t0 - .7, SMILE), (t0 + .1, WARM)), t, seed=1, held_f=um,
                   held_b=lambda k, j: tiffin(k, j.hB[0], j.hB[1] - 2, 1.0))
        def cp(cc):
            if come > 0:
                pw = ease_arms(walking(1290 - wmx, 16, step=52) if come < 1 else pose(), ss(come, .72, 1), (50, 84), BAG_HAND)
                pw.update(x=wmx, y=GY, s=SF, f=-1, tilt=-4 * near_)
                person(cc, "woman", pw, ekf(t, (tm - .4, SMILE), (tm + .3, ex(happy=1, mc=.9, mw=.34, blush=.6))), t, seed=4, held_b=bag_in_hand)
            def um(k, j):
                hold["c"] = (j.hF[0], j.hF[1], 1.32, lerp(-3, 12, near_))
                umbrella(k, *hold["c"], "lux")
            person(cc, "hub_rich", pose(x=770, y=GY, s=SH, f=1, aF=(lerp(82, 64, near_), lerp(0, -12, near_)), aB=(6, 118), lean=3 * near_), ekf(t, (tn + .7, NEUTRAL), (tn + 1.3, SMILE), (tm, ex(happy=1, mc=.85, mw=.34, blush=.4))), t, seed=2, held_f=um)
        mirror(c, GY + 4, .20, lambda k: (wf(k), cp(k)))
        with layer(c, cf=NIGHT):
            contact(c, 250, SW)
            contact(c, 770, SH)
            if come > 0:
                contact(c, wmx, SF)
            wf(c)
            cp(c)
        for k in ("o", "c"):
            umbrella_splash(c, *hold[k], t, seed=ord(k))
        rain(c, t, 1.1, .75, .12, 9, clip=[umbrella_mask(*hold["o"]), umbrella_mask(*hold["c"])])
        splashes(c, t, 1240, 1500, 40, .5)
        lamp_light(c, 70, 1236)
        city_glow(c, 1.1)
        for i in range(2):
            q = prog(t, tm + .45 + i * .3, tm + 1.7 + i * .3)
            if 0 < q < 1:
                heart(c, 832 + i * 22, 728 - 70 * q, 20 - i * 5, "#ff5d73", math.sin(math.pi * q))
    vignette(c, .55)


def grain_rice(c, x, y, t, n=30, a=1.0, seed=3):
    for i in range(n):
        r = random.Random(seed + i)
        oval(c, x + r.gauss(0, 88), y + r.uniform(-14, 26), 7, 4, "#ffffff", a)


def tier(c, x, y, ang, s=1.0, food=None):
    """One separated tiffin tier."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-40, -18, 80, 36), 8, 8)
    c.drawRRect(r, P(shader=lin((-40, 0), (40, 0), ["#f4f6f8", "#c3cbd4", "#8a95a3", "#e3e8ee"], [0, .35, .8, 1])))
    c.drawRRect(r, P(INK, 1, 5))
    oval(c, 0, -18, 38, 9, food or "#6b7684")
    c.drawOval(skia.Rect.MakeLTRB(-38, -27, 38, -9), P(INK, 1, 4.6))
    c.restore()


def spilled(c, t, x=0, y=0, a=1.0):
    """Tiffin after the fall."""
    oval(c, x + 6, y + 14, 150, 26, "#b9561f", .55 * a)
    oval(c, x + 40, y + 8, 84, 16, "#d9762b", .75 * a)
    grain_rice(c, x - 40, y + 4, t, 44, a)
    fish(c, x + 96, y - 6, .9)
    tier(c, x - 126, y - 14, -74, 1.0, "#ffffff")
    tier(c, x + 10, y - 18, 8, 1.0, "#d9762b")
    tier(c, x + 168, y - 10, 96, 1.0)
    c.save()
    c.translate(x - 210, y + 6)
    c.rotate(160)
    lid = skia.Path()
    lid.moveTo(-34, 8)
    lid.quadTo(0, -24, 34, 8)
    lid.close()
    shape(c, lid, "#ef6a5a", INK, 5)
    c.restore()


def impact(c, t, d, A):
    """Slow-motion drop, burst, then her face."""
    hit = .84
    cut = hit + .98
    if t < cut:
        baked(c, "imp_bg", lambda q: city(q, 330, 1130, 2.6), blur=7)
        sh = 26 * math.exp(-7 * max(0, t - hit)) * (t >= hit)
        c.save()
        c.translate(sh * math.sin(t * 95), sh * math.cos(t * 80))
        y1 = 1150
        c.drawRect(skia.Rect.MakeLTRB(-60, y1 - 60, W + 60, H + 60), P(shader=lin((0, y1 - 60), (0, H), ["#5e6b8c", "#2a3350"])))
        c.drawLine(-60, y1 - 60, W + 60, y1 - 60, P("#8fa3cf", .5, 5))
        rain(c, t * .35, 1.2, .7, .10, 31)
        splashes(c, t * .45, y1 + 10, 1700, 46, .7)
        if t < hit:
            k = prog(t, -.12, hit)
            y = lerp(-60, y1 - 250, k ** 1.6)
            soft_shadow(c, 540, y1 + 40, 110 + 170 * k, 24 + 14 * k, .2 + .3 * k)
            # the hand that let go
            hk = prog(t, 0, .35)
            if hk < 1:
                a_ = 1 - ss(hk, .5, 1)
                c.drawLine(330, -60, 470, 60 - 60 * hk, P(INK, a_, 44))
                c.drawCircle(478, 68 - 60 * hk, 31, P(SKIN, a_))
                c.drawCircle(478, 68 - 60 * hk, 31, P(INK, a_, 14))
            c.save()
            c.translate(540, y + 140)
            c.rotate(-20 + 62 * k)
            tiffin(c, 0, -215, 3.4)
            c.restore()
        else:
            u = t - hit
            k = ease_out(prog(u, 0, .55), 3)
            c.save()
            c.translate(540, y1 + 70)
            c.scale(2.15, 2.15)
            oval(c, 6, 14, 190 * k, 30 * k, "#b9561f", .6)
            oval(c, 40, 8, 100 * k, 18 * k, "#d9762b", .8)
            for i in range(60):
                r = random.Random(3 + i)
                tx, ty = r.gauss(-10, 104), r.uniform(-12, 36)
                hgt = r.uniform(60, 250)
                v = prog(u, 0, r.uniform(.45, .85))
                oval(c, lerp(0, tx, v), lerp(-30, ty, v) - hgt * math.sin(math.pi * v), 7, 4, "#ffffff")
            for i, (tx, ty, a1, hgt, fd) in enumerate(((-128, -14, -434, 150, "#ffffff"), (6, -18, 368, 90, "#d9762b"), (150, -10, 456, 190, None))):
                v = prog(u, 0, .5 + .1 * i)
                tier(c, lerp(0, tx, ease_out(v, 2)), lerp(-40, ty, v) - hgt * math.sin(math.pi * v), lerp(0, a1, ease_out(v, 2)), 1.0, fd)
            v = prog(u, 0, .62)
            fish(c, lerp(0, 86, v), lerp(-50, 22, v) - 210 * math.sin(math.pi * v), .95)
            v = prog(u, 0, .7)
            c.save()
            c.translate(lerp(0, -196, v), lerp(-60, 14, v) - 220 * math.sin(math.pi * v))
            c.rotate(520 * v)
            lid = skia.Path()
            lid.moveTo(-34, 8)
            lid.quadTo(0, -24, 34, 8)
            lid.close()
            shape(c, lid, "#ef6a5a", INK, 5)
            c.restore()
            c.restore()
            for i in range(24):          # water crown
                an = math.pi * (i + .5) / 24
                w_ = prog(u, 0, .5)
                rr = 420 * ease_out(w_, 2)
                c.drawCircle(540 - math.cos(an) * rr, y1 + 60 - math.sin(an) * rr * .62 * (1.4 - w_) + 60 * w_ * w_, 11 * (1 - w_) + 1, P("#d8ecff", 1 - w_))
        c.restore()
        flash(c, .75 * bump(t, hit - .01, hit + .02, hit + .04, hit + .30), "#eaf2ff")
        vignette(c, .6)
    else:
        u = t - cut
        z = lerp(2.35, 2.80, smooth(prog(u, 0, d - cut)))
        baked(c, "imp_bg2", lambda q: city(q, 250, 800, 1.9), blur=9)
        with cam(c, 250, 846, z):
            with layer(c, cf=NIGHT):
                e = ekf(u, (0, SHOCK), (.45, mixe(SHOCK, HURT, .7)), (1.0, CRY))
                hd = ss(u, .1, .5)
                j = person(c, "wife", pose(x=246, y=GY, s=SW, f=1, aF=(lerp(12, 26, hd), lerp(118, 46, hd)), aB=(14, 116), wet=1, lean=-2), e, t, seed=1)
            head_wet(c, j, t, 2)
        rain(c, t * .6, 1.1, .8, .12, 33)
        vignette(c, .66)


# ================================================================= 11. confrontation
def old_umbrella_down(c, x, y, s=1.0, a=112):
    """The red umbrella lying on the wet ground."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    umbrella(c, 0, 150 * s, s, 0, "old")
    c.restore()


def confront(c, t, d, A):
    a = "i03"
    tk = A.w(a, "Kenapa", 3.0)
    push = smooth(prog(t, tk + 1.0, d))
    z = lerp(1.40, 2.0, push)
    dx, dy = drift(t, .9, 27)
    cx, cy = lerp(540, 392, push) + dx, lerp(camy(1.40, 1300), 938, push) + dy
    city(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.3, .55, .12, 5, near=False)
        hold = {}
        old_umbrella_down(c, 60, 1286, 1.0)
        def wf(cc):
            g1 = bump(t, .3, .8, tk - .5, tk)
            g2 = ss(t, tk + .1, tk + .6)
            sob = 2.0 * math.sin(t * 17) * (.4 + .6 * push)
            aF = (lerp(lerp(20, 26, g1), 92, g2), lerp(lerp(108, 34, g1), 26, g2))
            return person(cc, "wife", pose(x=346 + sob * .5, y=GY, s=SW, f=1, wet=1, lean=lerp(0, 5, g2), aF=aF, aB=(16, 114), nod=-.05), ekf(t, (0, HURT), (tk, CRY)), t, seed=1, talk=A.talk(a, t))
        eh = ekf(t, (0, SHOCK), (.6, GUILT), (tk + .6, dict(GUILT, lx=1.2)))
        def cp(cc, h=None):
            return couple(cc, t, 716, 862, f=-1, hold=h, eh=eh, ew=ekf(t, (0, ex(by=.6, mc=-.1, mw=.18)), (1.2, ex(mc=.2, eye=.7, ba=-.35, mw=.22))))
        mirror(c, GY + 4, .20, lambda k: (wf(k), cp(k)))
        with layer(c, cf=NIGHT):
            for x, s_ in ((346, SW), (716, SH), (862, SF)):
                contact(c, x, s_)
            cp(c, hold)
            j = wf(c)
        spilled(c, t, 486, 1330)
        head_wet(c, j, t, 2)
        drips_from(c, j, t)
        umbrella_splash(c, *hold["c"], t)
        rain(c, t, 1.3, .85, .12, 9, clip=[umbrella_mask(*hold["c"])])
        splashes(c, t, 1240, 1520, 48, .6)
        city_glow(c, 1.1)
    vignette(c, .6)


def reject(c, t, d, A):
    a = "s03"
    te = A.e(a)
    tw = A.w(a, "Awak", 1.1)
    lv = prog(t, te + .45, d + .6)
    z = lerp(2.02, 1.44, smooth(prog(t, te + .1, te + .9)))
    cx = lerp(742, 610, smooth(prog(t, te + .1, te + .9)))
    cy = lerp(944, camy(1.44, 1300), smooth(prog(t, te + .1, te + .9)))
    dx, dy = drift(t, .7, 29)
    city(c, cx + dx, cy + dy, z, t)
    with cam(c, cx + dx, cy + dy, z):
        rain(c, t, 1.3, .55, .12, 5, near=False)
        hold = {}
        gone = 250 * lv
        fl = flip(t, te + .28, -1, 1, .34)
        def wf(cc):
            rch = bump(t, te + .35, te + .8, te + 1.1, te + 1.6)
            return person(cc, "wife", pose(x=346, y=GY, s=SW, f=1, wet=1, aF=(lerp(14, 98, rch), lerp(116, 20, rch)), aB=(10, 118), nod=lerp(0, .5, ss(t, te + 1.2, te + 1.7)), lean=5 * rch), CRY, t, seed=1)
        def cp(cc, h=None):
            if fl["f"] < 0:
                eh = ekf(t, (0, GUILT), (tw, GUILT), (tw + .5, COLD))
                r = couple(cc, t, 716, 862, f=-1, hold=h, eh=eh, ew=ex(mc=.45, smirk=.6, eye=.75, ba=-.35, mw=.26), talk=A.talk(a, t), ang=lerp(3, 7, ss(t, te + .05, te + .28)), turn=fl["turn"])
                return r
            return couple(cc, t, 716 + gone, 862 + gone, f=1, hold=h, eh=COLD, ew=SMILE, walk_=gone + 1, ang=lerp(7, 11, ss(t, te + .28, te + .6)), turn=fl["turn"])
        mirror(c, GY + 4, .20, lambda k: (wf(k), cp(k)))
        with layer(c, cf=NIGHT):
            for x, s_ in ((346, SW), (716 + gone, SH), (862 + gone, SF)):
                contact(c, x, s_)
            cp(c, hold)
            j = wf(c)
        spilled(c, t, 486, 1330)
        head_wet(c, j, t, 2)
        umbrella_splash(c, *hold["c"], t)
        rain(c, t, 1.3, .85, .12, 9, clip=[umbrella_mask(*hold["c"])])
        splashes(c, t, 1240, 1520, 48, .6)
        city_glow(c, 1.1)
    vignette(c, .6)


# ================================================================= 12. left in the rain
def kneel(cc, t, x=430, look=0.0, e=CRY, hands=1.0, cover=0.0):
    sob = 3 * abs(math.sin(t * 5.4))
    return person(cc, "wife", pose(x=x, y=GY + 34, s=1.22, f=1, seat="simpuh", lean=lerp(12, 2, look) + sob * .6 * (1 - look), nod=lerp(1.0, -.55, look), tilt=lerp(7, -4, look), wet=1,
                                   aF=(lerp(34, 40, cover), lerp(92, 66, cover)), aB=(lerp(56, 52, cover), lerp(86, 60, cover))), e, t, seed=1)


def breakdown(c, t, d, A):
    a = "n15"
    to, tb = A.w(a, "orang", 4.3), A.w(a, "biarkan", 6.9)
    push = smooth(t / d)
    z = lerp(1.30, 1.72, push)
    cx, cy = lerp(520, 450, push), lerp(1000, 1040, push)
    dx, dy = drift(t, .8, 31)
    city(c, cx + dx, cy + dy, z, t)
    # rain-night dimming: the shop lights go out for her
    flash(c, .30, "#0b1226")
    with cam(c, cx + dx, cy + dy, z):
        rain(c, t, 1.5, .6, .12, 5, near=False)
        old_umbrella_down(c, 90, 1290, 1.0)
        e = ekf(t, (0, CRY), (2.4, SOB), (4.4, CRY), (to + 1.2, ex(happy=-1, mc=-.4, ba=1, tear=1, blush=.6)), (tb, CRY), (d, SOB))
        mirror(c, GY + 40, .16, lambda k: kneel(k, t, e=e))
        with layer(c, cf=NIGHT):
            contact(c, 440, 1.5, GY + 36, .4, 110)
            j = kneel(c, t, e=e)
        spilled(c, t, 664, 1322)
        head_wet(c, j, t, 2)
        drips_from(c, j, t)
        rain(c, t, 1.5, .95, .12, 9)
        splashes(c, t, 1240, 1520, 60, .7)
    # what she remembers: one umbrella, three people
    k = bump(t, to - .1, to + .5, tb - .1, tb + .35)
    if k > 0:
        c.save()
        c.translate(540, 500 + 10 * math.sin(t * 1.4))
        s = lerp(.92, 1.0, k)
        c.scale(s, s)
        c.saveLayer(None, P(a=k))
        glow(c, 0, 0, 480, "#ffc873", .5)
        def mem(q):
            q.save()
            q.scale(.56, .56)
            q.translate(-545, -930)
            hut(q, 540, 960, 1.0, 2.0)
            family_umbrella(q, t, .9, WARM, SMILE)
            glow(q, 560, 560, 700, "#ffbf66", .4)
            q.restore()
        cc = skia.Path()
        cc.addCircle(0, 0, 268)
        c.drawCircle(0, 0, 276, P("#fff2d8", .9, blur=14))
        c.save()
        c.clipPath(cc, doAntiAlias=True)
        mem(c)
        c.drawCircle(0, 0, 268, P(shader=rad(0, 0, 268, [C("#fff2d8", 0), C("#fff2d8", 0), C("#fff2d8", .8)], [0, .66, 1])))
        c.restore()
        c.restore()
        c.restore()
    flash(c, .5 * (bump(t, tb + .35, tb + .39, tb + .42, tb + .55) + .7 * bump(t, tb + .62, tb + .65, tb + .68, tb + .95)), "#dfeaff")
    vignette(c, .68)


def child(c, t, d, A):
    a = "a01"
    te = A.e(a)
    ti = A.w(a, "Biar")
    arr = ss(t, -.4, .85)
    hug = ss(t, te + .10, te + .75)
    gx = lerp(lerp(980, 646, arr), 584, hug)
    z = lerp(1.62, 1.92, smooth(prog(t, .2, d)))
    cx, cy = lerp(560, 540, smooth(t / d)), lerp(1040, 1066, smooth(t / d))
    dx, dy = drift(t, .6, 33)
    city(c, cx + dx, cy + dy, z, t)
    flash(c, .24 * (1 - .5 * hug), "#0b1226")
    with cam(c, cx + dx, cy + dy, z):
        rain(c, t, 1.3, .55, .12, 5, near=False)
        hold = {}
        look = ss(t, .75, 1.35)
        e = ekf(t, (0, CRY), (.8, CRY), (1.4, mixe(SHOCK, HURT, .6)), (ti + .3, ex(mc=.1, mw=.26, ba=1.0, well=1, tear=.7, blush=.6)), (te + .5, ex(happy=-1, mc=.35, mw=.3, ba=.95, tear=1, blush=.8)))
        def wf(cc, front=False):
            sob = 2.4 * abs(math.sin(t * 5.4)) * (1 - look * .7)
            p = pose(x=430 + 8 * hug, y=GY + 34, s=1.22, f=1, seat="simpuh", lean=lerp(12 + sob * .6, 2, look) + 5 * hug, nod=lerp(lerp(1.0, -.35, look), .3, hug), tilt=lerp(lerp(7, -3, look), 9, hug), wet=1,
                     aF=(34, 92), aB=(56, 86))
            reach(p, "F", (gx + 30, 1112), hug)
            reach(p, "B", (gx + 44, 1096), hug)
            return person(cc, "wife", p, e, t, seed=1)
        eg = ekf(t, (0, ex(mc=-.35, ba=.95, well=.8, by=.1)), (ti, ex(mc=.25, ba=.8, well=.9, by=.1)), (te + .5, ex(happy=-1, mc=.3, ba=.9, tear=.8, blush=.8)))
        def gl(cc):
            def um(k, j):
                hold["p"] = (j.hF[0], j.hF[1], 1.16, lerp(-19, -15, hug))
                umbrella(k, *hold["p"], "old")
            p = walking(980 - gx, 14, step=50) if arr < 1 else pose()
            p.update(x=gx, y=GY + 30, s=SK, f=-1, aF=(lerp(78, 66, hug), lerp(-34, -40, hug)), aB=(lerp(70, 60, hug), lerp(4, -4, hug)), wet=1, nod=lerp(.2, .1, hug), tilt=-8 * hug, lean=4 * hug)
            return person(cc, "girl_school", p, eg, t, seed=3, talk=A.talk(a, t), held_f=um)
        mirror(c, GY + 40, .16, lambda k: (wf(k), gl(k)))
        with layer(c, cf=NIGHT):
            contact(c, 440, 1.5, GY + 36, .4, 110)
            contact(c, gx, SK, GY + 32)
            j = wf(c)
            jg = gl(c)
            if hug > .25:                # her front arm, now in front of the girl
                with layer(c, ss(hug, .25, .55)):
                    arm_top(c, j, LOOKS["wife"])
        spilled(c, t, 664, 1322)
        umbrella_splash(c, *hold["p"], t)
        m = umbrella_mask(*hold["p"])
        if gx > 700:
            head_wet(c, j, t, 2)
        # her own little shoulder stays out in the rain, as her mother's did years ago
        for i in range(3):
            k = (t * 2.1 + i / 3) % 1
            c.drawCircle(jg.sh[0] + 20 + 10 * k, jg.sh[1] + 4 - 20 * math.sin(math.pi * k), 3.4 * (1 - k) + 1, P("#e6f4ff", .9 * (1 - k)))
        rain(c, t, 1.3, .9, .12, 9, clip=[m])
        splashes(c, t, 1240, 1520, 50, .6)
        glow(c, 540, 1000, 520, "#ffcf96", .20 * hug)
    vignette(c, .62)


# ================================================================= 13. after
def karma(c, t, d, A):
    """Same endless table - now he is the one alone; she walks past exactly as he once did."""
    z = lerp(2.15, 1.72, smooth(prog(t, -.3, d + .3)))
    cy = lerp(1086, 1060, smooth(t / d))
    with layer(c, cf=tint(.86, .92, 1.0, sat=.72)):
        tb = longhall(c, z, t, cy)
        with cam(c, 540, cy, z, par=.9):
            clock_face(c, 540, 652, 31, 11.4 + t * .25)
            ch = skia.Path()
            ch.addRoundRect(skia.Rect.MakeXYWH(474, 858, 132, 220), 34, 34)
            wx = lerp(392, 742, prog(t, -.3, d + .3))
            p = walking(wx - 392, 14, step=40)
            p.update(x=wx, y=1120, s=.62, f=1, aF=(54, 6), nod=.4)
            person(c, "woman", p, ex(mc=.1, eye=.7, ly=.7, mw=.22), t, seed=4, held_f=lambda cc, j: phone(cc, j.hF[0] + 4, j.hF[1] - 10, .60, 10))
            shape(c, ch, "#5a2a45", INK, 4)
            tr = clamp((wx - 540) / 160, -.7, .7)
            person(c, "hub_rich", pose(x=540, y=1160, s=.70, f=1, turn=lerp(tr, 0, ss(t, d * .72, d * .95)), nod=.7 * ss(t, d * .7, d * .95), aF=(4, 92), aB=(10, 92)),
                   ekf(t, (0, ex(mc=-.1, ba=.4)), (d * .5, SAD), (d, HURT)), t, seed=2)
            bg(c, "lh_table", tb)
            plate(c, 540, 1076, .46, None)
        with cam(c, 540, cy, z, par=.6):
            chandelier(c, 540, -60, 1.06, t, on=.35)
    vignette(c, .7)


def together(c, t, d, A, end=0.0):
    """Mother and daughter, one umbrella, the rain is over. end 0..1 pulls back to make room for the closing words."""
    z = lerp(lerp(1.62, 1.42, smooth(prog(t, 0, 5))), 1.16, end)
    wx = 160 + 47 * t
    cx = wx + lerp(84, 66, smooth(prog(t, 0, 5)))
    cy = camy(z, lerp(1296, 1366, end))
    kampung(c, "dawn", cx, cy, z, t)
    with cam(c, cx, cy, z):
        dry = ss(t, 1.0, 3.4)
        for i in range(5):               # birds
            bx, by = 30 + i * 90 + t * 60, 600 + 40 * math.sin(i * 1.9) - t * 9
            f = 11 * math.sin(t * 9 + i)
            c.drawPath(spline([(bx - 20, by - f), (bx, by), (bx + 20, by - f)]), P("#6b5a5a", .8, 4.6))
        glow(c, 560, 1000, 900, "#ffe2a4", .16 + .10 * dry)
        hold = {}
        contact(c, wx, SW)
        contact(c, wx + 128, SK)
        lk = bump(t, 1.0, 1.5, 2.9, 3.4)
        q = walking(47 * t, 26, step=42)
        hh = (wx + 82, GY - 196)          # hand in hand
        q.update(x=wx + 128, y=GY + 6, s=SK, f=1, aB=(8 * math.sin(t * 4), 118), turn=lerp(.7, -.5, lk), nod=-.35 * lk, aF=Wd(*hh))
        person(c, "girl_school", q, ekf(t, (0, SOFT), (1.2, JOY)), t, seed=3)
        def um(cc, j):
            hold["p"] = (j.hF[0], j.hF[1], 1.2, 11)
            umbrella(cc, *hold["p"], "old")
        p = walking(47 * t, 14, step=48)
        p.update(x=wx, y=GY, s=SW, f=1, aF=(74, -4), aB=Wd(*hh), nod=.3 * lk)
        person(c, "wife", p, ekf(t, (0, ex(mc=.2, ba=.5, well=.6)), (1.3, SOFT), (2.2, WARM)), t, seed=1, held_f=um)
        rain(c, t, .55, .5 * (1 - dry), .12, 9, clip=[umbrella_mask(*hold["p"])])
        dust(c, t, 26, .7 * dry, col="#fff0c0")
    vignette(c, .30, "#3a2410")


def ending(c, t, d, A):
    tc = A.w("n16", "Tapi") - .42
    k = ss(t, tc - .15, tc + .35)
    if k < 1:
        karma(c, t, tc, A)
    if k > 0:
        with layer(c, k):
            together(c, t - tc, d - tc + 5.0, A)


def endcard(c, t, d, A):
    e = A.other("ending")
    tc = e.w("n16", "Tapi") - .42
    together(c, A.since("ending", t) - tc, e.shot.d - tc + 5.0, A, smooth(prog(t, -.2, 1.5)))
    k = ss(t, .0, .8)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, 860), [C("#24120a", .72 * k), C("#24120a", .50 * k), C("#24120a", 0)], [0, .58, 1])))
    for i, (s, y, sz, col) in enumerate((("Hargai dia yang ada", 376, 88, "#ffffff"), ("waktu kita susah.", 480, 88, "#ffd766"))):
        a = ss(t, .45 + i * .30, .90 + i * .30)
        text(c, s, 540, y + 18 * (1 - a), font("Baloo2-ExtraBold", sz), col, a, stroke="#24120a", sw=13, shadow=12)
    a = ss(t, 1.5, 1.95)
    if a > 0:
        f = font("Poppins-SemiBold", 38)
        s = "Siapa yang pernah payungkan anda?"
        w = f.measureText(s) + 80
        c.drawRoundRect(skia.Rect.MakeXYWH(540 - w / 2, 1430, w, 84), 42, 42, P("#ffffff", .94 * a))
        text(c, s, 540, 1485, f, "#8c2430", a)
    flash(c, ss(t, d - .7, d - .05), "#000000")


