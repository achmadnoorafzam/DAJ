"""Choreography of the second telling. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement).

   The umbrella tells the story: he mends it -> it shelters them while he gets wet -> its stitches hold her back -> she shelters him with it
   -> to him it is "payung buruk" -> he shelters somebody else -> the child holds it over her mother."""
from acting import *

KIND = ex(eye=.85, mc=.32, mw=.28, ba=.22, blush=.15)                 # the rich man: warm and sincere, never sly
FLUSTER = ex(by=.32, ba=.35, mc=.16, mw=.2, blush=1, eye=1.05)        # flattered, does not know where to look
SHY = ex(happy=.55, by=.2, ba=.3, mc=.4, mw=.24, blush=1, ly=.7)
MOVED = ex(mc=.35, ba=.65, well=1, eye=.95, blush=.65)                # close to tears, but good ones
WORRY = ex(mc=-.32, mw=.22, ba=.75, by=.3, eye=1.05, blush=.3)


# ================================================================= things and poses of this story
def folded(c, x, y, s=1.0, ang=0.0):
    """The old red umbrella, closed and tied, his patch on top. (x, y) = the hand on it, just below the crook; ang 0 = tip straight down,
    ang > 0 swings the tip to the left."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.drawLine(0, -34, 0, 60, P(INK, 1, 10))
    c.drawLine(0, -34, 0, 60, P("#cfd3da", 1, 4.4))
    hk = skia.Path()
    hk.moveTo(0, 6)
    hk.lineTo(0, -42)
    hk.cubicTo(0, -70, 34, -70, 33, -46)
    c.drawPath(hk, P(INK, 1, 17))
    c.drawPath(hk, P("#8a5a33", 1, 9))
    c.drawLine(0, 214, 0, 236, P(INK, 1, 9))
    q = skia.Path()
    q.moveTo(-9, 44)
    q.cubicTo(-30, 62, -27, 120, -16, 168)
    q.quadTo(-9, 200, 0, 218)
    q.quadTo(9, 200, 16, 168)
    q.cubicTo(27, 120, 30, 62, 9, 44)
    q.close()
    c.drawPath(q, P("#e2474d"))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    c.drawPath(poly([(6, 40), (34, 40), (30, 170), (2, 222)]), P("#c5333c", .85))
    c.drawPath(quad((-13, 48), (-17, 120), (-5, 210)), P("#f47a72", .8, 5))
    for a, b in ((-5, -2), (9, 4)):
        c.drawPath(quad((a, 46), (a * 1.7, 120), (b, 214)), P("#8d232c", .8, 3))
    c.save()                                                         # the yellow patch, folded round with the cloth
    c.translate(1, 106)
    c.rotate(-7)
    rect(c, -25, -21, 50, 42, "#ffd25e")
    for i in (-12, 0, 12):
        c.drawLine(i, -21, i, 21, P("#f0a53a", .7, 4.4, "butt"))
        c.drawLine(-25, i, 25, i, P("#f0a53a", .55, 4.4, "butt"))
    st = P("#5b3425", 1, 2.8)
    for i in range(-18, 22, 9):
        c.drawLine(i, -26, i + 1, -16, st)
        c.drawLine(i, 16, i - 1, 26, st)
    c.restore()
    c.restore()
    c.drawPath(q, P(INK, 1, 5.4))
    c.drawPath(quad((-20, 146), (0, 156), (20, 146)), P(INK, 1, 13))
    c.drawPath(quad((-20, 146), (0, 156), (20, 146)), P("#7d1f2b", 1, 6))
    c.restore()


def tied(s=1.0, ang=0.0):
    """The closed umbrella for Actor.hold; ang may be a function of nothing but the shot time (give a number per frame)."""
    return lambda c, x, y: folded(c, x, y, s, ang)


def carrying(c, t, x, f=1, y=GY, e=SAD, ec=SICK, gone=None, ang=8, hold=None, wet=0.0, lean=4, nod=0.0, turn=None):
    """A mother with her child on the arm: near arm under the child, the far hand holds the old umbrella over both (ang = its tilt).
    gone = distance walked so far in px, None = standing still."""
    s = SW
    p = walking(gone / s, 14, step=50) if gone else pose()
    p.update(x=x, y=y, s=s, f=f, lean=lean, nod=nod, wet=wet, aF=(58, 92), aB=(40, -16))
    if turn is not None:
        p["turn"] = turn

    def um(k, j):
        q = (j.hB[0], j.hB[1], 1.24, ang)
        if hold is not None:
            hold["p"] = q
        k.save()                                                     # her hand is behind the child, so is the crook
        k.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 1400, j.hB[1] + 6))
        umbrella(k, *q, "old")
        k.restore()

    def kid(k, j):
        sc = SG * 1.06
        bob = 1.5 * math.sin(t * 7) if gone else 0
        hx, hy = j.sh[0] + 53 * f * s, j.sh[1] + 122 * s + bob       # the child's seat
        q = pose(x=hx, y=hy + (LEG + 6) * sc, s=sc, f=-f, lean=-3, tilt=-10 * f, breathe=.6, wet=wet,
                 lF=(34, -58), lB=(20, -50), aF=Wd(j.sh[0] - 2 * f, j.sh[1] + 30), aB=Wd(j.sh[0] + 16 * f, j.sh[1] + 26), nod=.35)
        person(k, "girl", q, ec, t, LOOKS["girl"]["seed"])
        arm(k, j.sF, j.eF, j.hF, s, LOOKS["wife"], True)
    contact(c, x, s, y)
    return person(c, "wife", p, e, t, LOOKS["wife"]["seed"], held_b=um, over=kid)


def big_hand(c, a, b, r=50, sleeve=None):
    """Close-up of an arm and a hand: from outside the picture at a to the hand at b."""
    w = r * 1.42
    c.drawLine(*a, *b, P(INK, 1, w))
    if sleeve:                                                       # (colour, where the sleeve ends 0..1)
        m = seg(a, b, sleeve[1])
        c.drawLine(*a, *m, P(INK, 1, w * 1.75))
        c.drawLine(*a, *m, P(sleeve[0], 1, w * 1.75 - 24))
    c.drawCircle(*b, r, P(SKIN))
    c.drawCircle(*b, r, P(INK, 1, r * .40))


# ================================================================= 1. hook: a stage, rain, two umbrellas and one woman between them
XR, XW, XH = 236, 500, 804                                           # rich man, wife, husband


def stage_rain(c, t, *dry):
    rain(c, t, 1.2, .72, .10, 12, clip=[umbrella_mask(*u) for u in dry if u])
    splashes(c, t, 1262, 1300, 26, .5, x0=40, x1=1060)


def hook_a(c, t, d, A):
    tc, tm, ts = A.w("n01", "curang"), A.w("n01", "masa"), A.w("n01", "suami")
    warm = ss(t, ts - .30, ts + .45)
    z = lerp(1.36, 1.44, smooth(t / d))
    lux, old = held(umbrella, s=1.22, ang=-3, kind="lux"), held(umbrella, s=1.24, ang=3, kind="old")
    with cam(c, lerp(500, 556, smooth(prog(t, tm, d))), camy(z, 1300), z):
        stage(c, [(XR, "#ffcf6a", lerp(1, .42, warm), 175), (XW, "#bcd3ff", .78, 145), (XH, "#ffb070", .22 + .85 * warm, 180)])
        rich = Actor("tycoon", XR, f=1, e=KIND, lean=4).hands(-2, -1, F=(94, 24), B=(20, -24)).hold("B", lux)
        man = Actor("hub_tired", XH, f=-1, e=TIRED, wet=.7, nod=.55, tilt=4).hands(-2, -1, F=(44, -6)).hold("F", old)
        man.body(ts, ts + .5, nod=0, tilt=0).feel(ts + .1, ex(mc=.6, mw=.3, by=.35, ba=.4, blush=.6, sweat=.3))
        w = Actor("wife", XW, f=-1, e=FLUSTER, wet=.9, lean=2).hands(-1.2, tc + .10, F=Wd(384, 934)).body(-.6, tc, lean=5, nod=.1)
        w.feel(tm - .15, GUILT).hands(tm - .05, tm + .40, F=(32, 46), B=(28, 54)).body(tm - .05, tm + .4, lean=-1, nod=.5)
        w.turn(ts + .02, 1).feel(ts + .25, MOVED).body(ts + .1, ts + .5, nod=0, lean=2)
        with layer(c, lerp(1, .55, warm)):
            rich.draw(c, t)
        man.draw(c, t)
        w.draw(c, t)
        head_wet(c, w.j, t, 1, .8)
        umbrella_splash(c, *lux.at, t, a=.8 * (1 - .4 * warm))
        umbrella_splash(c, *old.at, t, seed=4)
        stage_rain(c, t, lux.at, old.at)
    vignette(c, .62)


def hook_b(c, t, d, A):
    tk, tg = A.w("n02", "kaya"), A.w("n02", "dia")
    rich = t > tk
    cold = ss(t, tk + .55, tk + 1.1)
    push = smooth(prog(t, tg + .10, d + .1))
    pan = ss(t, .1, 1.3)
    z = lerp(lerp(1.44, 1.50, pan), 1.80, push)
    cx = lerp(lerp(556, 716, pan), 806, push)                        # all three stay in the picture: her tears, his smile, the other one
    cy = lerp(camy(lerp(1.44, 1.50, pan), 1300), 936, push)
    um = held(umbrella, s=1.24 if not rich else 1.30, ang=3 if not rich else lerp(3, 6, cold), kind="lux" if rich else "old")
    with cam(c, cx, cy, z):
        stage(c, [(XR, "#ffcf6a", .42 * (1 - ss(t, .1, .8)), 175), (lerp(XW, 632, ss(t, .1, 1.0)), "#8fb4ff", .55 + .3 * cold, 145),
                  (lerp(XH, 850, ss(t, tk + .3, tk + .9)), "#ffb070" if not rich else "#ffcf6a", 1.05 - .3 * push, lerp(180, 215, cold))])
        come = Actor("woman", 1250, f=-1, e=SMILE).hands(-2, -1, B=BAG_HAND).walk(tk - .15, tk + .85, 985).hands(tk + .9, tk + 1.3, F=(66, 76))
        come.hold("B", lambda k, x, y: handbag(k, x, y - 2, 1.0)).feel(tk + 1.0, ex(happy=1, mc=.9, mw=.34, blush=.6))
        if not rich:
            man = Actor("hub_tired", XH, f=-1, e=ex(mc=.6, mw=.3, by=.35, ba=.4, blush=.6, sweat=.3), wet=.7).feel(.8, WARM).hands(-2, -1, F=(44, -6)).hold("F", um)
        else:
            man = Actor("hub_rich", XH, f=-1, e=SMUG).hands(-2, -1, F=(44, -6)).hold("F", um).turn(tk + .42, 1).feel(tk + .75, ex(happy=1, mc=.8, mw=.34, blush=.4))
            man.hands(tk + .42, tk + .85, B=(56, -10))
        w = Actor("wife", XW, f=1, e=MOVED, wet=.9).hands(-2, -1, F=(32, 46), B=(28, 54)).walk(.12, 1.0, 632).rest(.35, .9).feel(.9, WARM)
        w.feel(tk + .15, SMILE).feel(tk + .62, SHOCK, .3).feel(tg + .10, HURT).feel(tg + .75, CRY, .6)
        w.hands(tk + .75, tk + 1.1, F=(92, 36)).hands(tg + .35, tg + .85, F=(20, 116)).body(tg + .3, tg + .9, nod=.35, tilt=3)
        if t > tk - .25:
            come.draw(c, t)
        man.draw(c, t)
        w.draw(c, t)
        umbrella_splash(c, *um.at, t, seed=4)
        k = prog(t, tk - .12, tk + .5)
        if 0 < k < 1:
            glow(c, XH - 30, 900, 460, "#ffe7a0", .95 * math.sin(math.pi * k))
            for i in range(14):
                an = i * 2 * math.pi / 14
                sparkle(c, XH - 30 + math.cos(an) * 250 * ease_out(k), 900 + math.sin(an) * 320 * ease_out(k), 34 * (1 - k), 1, rot=k * 90)
        hk = prog(t, .95, 1.3) * (1 - ss(t, tk - .35, tk - .1))
        if hk > 0:
            heart(c, 716, 800 - 8 * math.sin(t * 3), 25 * back_out(hk, 2.2), "#ff5d73", 1, INK)
        if cold > .05:
            head_wet(c, w.j, t, 1, cold)
        stage_rain(c, t, um.at)
    vignette(c, .62 + .14 * push)


# ================================================================= 2. title
def title(c, t, d, A):
    full(c, shader=lin((0, 0), (0, H), ["#101a35", "#1d2f57", "#0d152b"], [0, .55, 1]))
    glow(c, 540, 740, 720, "#4c72b8", .50)
    op = prog(t, .28, .80)
    y = 968 + 8 * math.sin(t * 2)
    rain(c, t, 1.4, .85, .12, 21, clip=[umbrella_mask(540, 968, 1.55, 0, .12, 1400)] if op > .6 else None)
    umbrella(c, 540, y, 1.55, 3 * math.sin(t * 1.4) * op, "old", op=max(.02, op))
    if op > .7:
        umbrella_splash(c, 540, y, 1.55, 0, t, 18, .9)
    title_words(c, t, ["SATU", "PAYUNG"], "Dua hati yang diuji")
    vignette(c, .6)


# ================================================================= 3. he mends it himself
def mend_wide(c, t, d):
    cx, cy, z = push(t, d, (566, 540), (1.24, 1.44), feet=1236, seed=2)
    with layer(c, cf=WARMT):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            bx, by = bulb(c, 480, 330, 345, t)
            mat(c, 560, 1300, 900, 170)
            um = held(umbrella, s=1.04, ang=-83, kind="old")
            w = Actor("wife", 838, f=-1, y=1290, seat="simpuh", e=SOFT, nod=.2).hands(-2, -1, F=Wd(722, 1176), B=(40, 86)).hold("F", um).feel(1.4, WARM)
            w.draw(c, t)
            g = Actor("girl", 640, f=-1, y=1296, seat="simpuh", e=JOY).hands(-2, -1, F=lambda q: (44, 30 - 26 * max(0, math.sin(q * 3.1))), B=(20, 76))
            st = lambda q: math.sin(q * 5.6)
            h = Actor("hub_home", 330, f=1, y=1296, seat="sila", e=ex(mc=.3, mw=.24, ba=-.12, ly=.75, blush=.5), nod=.42)
            h.hands(-2, -1, F=lambda q: Wd(452 - 16 * max(0, st(q)), 1106 - 46 * max(0, st(q))), B=(74, 62))
            h.draw(c, t)
            g.draw(c, t)
            x, y = h.j.hF
            c.drawPath(quad((462, 1112), (452, 1120 - 40 * max(0, st(t))), (x + 8, y - 8)), P("#fff4d8", 1, 3.4))
            c.drawLine(x + 6, y + 2, x + 30, y - 10, P("#eef2f6", 1, 4))
            bulb_light(c, bx, by, .95, 820)
        dust(c, t, 24, .5)
    vignette(c, .55)


SEW = []                                                             # the stitches round the patch, by hand and never quite straight
for k_ in range(30):
    r_ = random.Random(70 + k_)
    n_ = k_ if k_ < 8 else k_ - 8 if k_ < 15 else k_ - 15 if k_ < 23 else k_ - 23
    x_, y_, a_ = ((-232 + n_ * 66, -205, 90) if k_ < 8 else (262, -170 + n_ * 56, 0) if k_ < 15 else (232 - n_ * 66, 205, 90) if k_ < 23 else (-262, 170 - n_ * 56, 0))
    SEW.append((x_ + r_.uniform(-7, 7), y_ + r_.uniform(-6, 6), a_ + r_.uniform(-13, 13), r_.uniform(31, 40)))


def cloth(q):
    """The red canopy from very near, with the hole that the patch closes."""
    q.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 200), (W, 1700), ["#ee5d5c", "#e2474d", "#c5333c", "#a52a35"], [0, .35, .75, 1])))
    for x0, x1 in ((-60, 250), (560, 470), (1190, 820)):
        q.drawPath(quad((540, -500), (x0 * .5 + 270, 500), (x0, 2050)), P("#8d232c", .55, 30))
        q.drawPath(quad((540, -500), (x0 * .5 + 270, 500), (x0, 2050)), P(INK, .75, 9))
        q.drawPath(quad((556, -500), (x0 * .5 + 296, 500), (x0 + 40, 2050)), P("#ff8f86", .35, 12))
    r = random.Random(9)
    for i in range(420):                                             # weave
        x, y = r.uniform(0, W), r.uniform(0, H)
        q.drawLine(x, y, x + r.uniform(14, 40), y + r.uniform(4, 10), P("#ffffff" if i % 2 else "#5a1018", .06, 3))


def sewing(c, t, first=16, per=.40, hands=True):
    """Insert as large as the screen: the patch and his hand with the needle, one stitch after the other."""
    with layer(c, cf=WARMT):
        baked(c, "sew_cloth", cloth)
        n = first + max(0, t) / per
        px, py, tilt = 520, 860, -7 + .5 * math.sin(t * 1.3)
        c.save()
        c.translate(px, py)
        c.rotate(tilt)
        rip = [(-420, 262), (-352, 214), (-330, 226), (-282, 150), (-200, 120), (-200, 176), (-262, 196), (-300, 252), (-344, 246)]
        c.drawPath(poly(rip), P("#5a1018"))                          # the end of the tear, still open
        c.drawPath(poly(rip), P(INK, .9, 6))
        for i, (x, y) in enumerate(rip[:4] + rip[6:]):
            c.drawLine(x, y, x + (-1) ** i * 16, y + (18 if i > 3 else -20), P("#ff9d94", .8, 4))
        q = skia.Path()
        q.addRoundRect(skia.Rect.MakeLTRB(-262, -205, 262, 205), 14, 14)
        c.drawPath(q, P("#000000", .35, blur=14))
        c.drawPath(q, P("#ffd25e"))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        for i in range(-5, 6):
            c.drawLine(i * 58, -210, i * 58, 210, P("#f0a53a", .62, 24, "butt"))
            c.drawLine(-270, i * 58, 270, i * 58, P("#f0a53a", .50, 24, "butt"))
        c.drawPath(quad((-250, -190), (0, -150), (250, -195)), P("#ffffff", .30, 16))
        c.restore()
        c.drawPath(q, P("#b9782c", 1, 5))
        for i, (x, y, a, r) in enumerate(SEW):
            g = clamp((n - i) * 2.4)
            if g <= 0:
                continue
            u, v = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
            c.drawLine(x - u, y - v, x - u + 2 * u * g, y - v + 2 * v * g, P("#3a1f14", 1, 15))
            c.drawLine(x - u, y - v, x - u + 2 * u * g, y - v + 2 * v * g, P("#7a4a33", 1, 7))
        i = min(int(n), len(SEW) - 1)
        x, y, a, r = SEW[i]
        m = c.getTotalMatrix()
        c.restore()
        if hands:
            ph = n - int(n)
            out = math.sin(math.pi * clamp((ph - .30) / .70)) if ph > .3 else 0
            u, v = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
            ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            wx = lambda q: (px + q[0] * ca - q[1] * sa, py + q[0] * sa + q[1] * ca)
            nxt = SEW[min(i + 1, len(SEW) - 1)]
            tip = wx((lerp(x + u, nxt[0] + u, ss(ph, .5, 1)), lerp(y + v, nxt[1] + v, ss(ph, .5, 1))))
            eye = (tip[0] + 66 + 150 * out, tip[1] + 58 + 105 * out)
            c.drawPath(quad(wx((x + u, y + v)), (tip[0] + 40 + 60 * out, tip[1] + 130 * (1 - out) + 40), eye), P("#3a1f14", 1, 12))
            c.drawPath(quad(wx((x + u, y + v)), (tip[0] + 40 + 60 * out, tip[1] + 130 * (1 - out) + 40), eye), P("#9a6446", 1, 6))
            tp = (eye[0] - 84, eye[1] - 66)
            c.drawLine(*tp, *eye, P(INK, 1, 15))
            c.drawLine(*tp, *eye, P("#e8edf2", 1, 7))
            big_hand(c, (eye[0] + 760, eye[1] + 1160), (eye[0] + 26, eye[1] + 26), 56)
            big_hand(c, (-140, 330), (222 + 5 * math.sin(t * 2), 612), 56)
        glow(c, 540, 250, 900, "#ffd08a", .30)
    vignette(c, .5)


def mend(c, t, d, A):
    tp = A.w("n03", "suami") - .16
    if t < tp:
        mend_wide(c, t, tp)
    else:
        sewing(c, t - tp)
    label(c, "5 TAHUN LALU", t)


# ================================================================= 4. in the rain he shelters them, not himself
def share(c, t, d, A):
    td = A.w("n04", "Dia", n=2) - .10
    v, x = 62, 214 + 62 * t
    k = smooth(prog(t, td - .35, td + 1.0))
    dx, dy = drift(t, .7, 4)
    z = lerp(1.36, 1.72, k)
    cx, cy = x + lerp(208, 118, k) + dx, lerp(camy(1.36, 1300), 1010, k) + dy
    kampung(c, "rain", cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.2, .55, .12, 5, near=False)
        T0, T1 = -.6, d + .6
        go = lambda a, x0: a.walk(T0, T1, x0 + v * (T1 - T0))
        x0 = 214 + v * T0
        um = held(umbrella, s=1.2, ang=17 + 1.2 * math.sin(t * 2.3), kind="old")
        hand = lambda q: Wd(214 + v * q + 236, 1064 + 2 * math.sin(q * 5))                     # mother and child hand in hand
        with layer(c, cf=RAINY):
            m = go(Actor("wife", x0 + 270, f=1, e=SOFT, wet=0), x0 + 270).hands(-2, -1, F=hand).feel(td - .1, ex(by=.35, ba=.75, mc=.1, mw=.22, blush=.5)).feel(td + 1.2, MOVED)
            m.draw(c, t, turn=lerp(.75, -.42, ss(t, td - .35, td + .1)))
            g = go(Actor("girl", x0 + 200, f=1, e=JOY), x0 + 200).hands(-2, -1, B=hand)
            g.draw(c, t, turn=lerp(.6, -.3, bump(t, .6, 1.0, 1.8, 2.2)))
            h = go(Actor("hub_home", x0, f=1, e=ex(mc=.4, mw=.28, ba=.25, blush=.5), wet=1, lean=3), x0).hands(-2, -1, F=(118, -34)).hold("F", um)
            h.feel(td + .5, WARM).draw(c, t)
        umbrella_splash(c, *um.at, t)
        head_wet(c, h.j, t, 2, .95)
        drips_from(c, h.j, t, 4)
        rain(c, t, 1.2, .85, .12, 9, clip=[umbrella_mask(*um.at)])
        splashes(c, t, 1240, 1400, 36, .55)
    vignette(c, .5)


# ================================================================= 5. the child falls ill
def brow_cloth(c, x, y, s=1.0, a=-78):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    rect(c, -40, -13, 84, 25, "#cfe8f7", r=8)
    c.drawRoundRect(skia.Rect.MakeXYWH(-40, -13, 84, 25), 8, 8, P(INK, 1, 6))
    c.restore()


def fever(c, t, d):
    cx, cy, z = push(t, d, (430, 410), (1.44, 1.64), feet=1216, seed=5)
    with layer(c, cf=tint(.97, .95, .95)):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            bx, by = bulb(c, 640, 330, 300, t)
            h = Actor("hub_home", 560, f=-1, y=1262, seat="sila", e=WORRY, lean=8, nod=.35).hands(-2, -1, F=(74, 66), B=(60, 80)).feel(d * .5, HURT)
            h.draw(c, t)
            bed(c, t, "girl", 430, 1300, SICK, hospital=False, hand=False)
            brow_cloth(c, 196, 1221, .56)
            for i in range(3):                                       # heat
                k = (t * .55 + i / 3) % 1
                q = spline([(150 + i * 26 + 6 * math.sin(v * 1.9 + t * 5), 1174 - 60 * k - v * 9) for v in range(5)])
                c.drawPath(q, P("#ff9a76", .75 * math.sin(math.pi * k), 5))
            w = Actor("wife", 348, f=-1, y=1356, seat="simpuh", e=WORRY, lean=6, nod=.35).hands(-2, -1, F=lambda q: Wd(214 + 7 * math.sin(q * 3), 1204 + 4 * math.cos(q * 3)), B=(70, 84))
            w.body(d * .55, d * .8, nod=-.05).feel(d * .5, ex(mc=-.5, mw=.24, ba=1, by=.35, eye=1.1, well=.8, blush=.3))
            w.draw(c, t, turn=lerp(-.78, .45, ss(t, d * .55, d * .8)))   # she looks at him: we have to go
            bowl(c, 476, 1360, .8, food="#cfe8f7")
            bulb_light(c, bx, by, .8, 760)
    vignette(c, .6)


def emergency(c, x, y):
    """The entrance of the hospital at night, (x, y) = middle of its foot."""
    rect(c, x - 330, y - 760, 900, 770, None, paint=P(shader=lin((0, y - 760), (0, y), ["#b9c9d8", "#8fa5b8"])))
    c.drawRect(skia.Rect.MakeXYWH(x - 330, y - 760, 900, 770), P(INK, 1, 7))
    for wy in (y - 700, y - 540):
        for i in range(3):
            rect(c, x - 280 + i * 190, wy, 128, 92, "#ffe2a0" if (i + wy) % 3 else "#5f7a92", r=4)
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 280 + i * 190, wy, 128, 92), 4, 4, P(INK, 1, 5))
    rect(c, x - 132, y - 316, 264, 316, "#ffeec2")
    glow(c, x, y - 150, 460, "#ffe6b0", .8)
    for dx in (-132, 0):
        c.drawRect(skia.Rect.MakeXYWH(x + dx, y - 316, 132, 316), P(INK, 1, 7))
        c.drawLine(x + dx + 26, y - 290, x + dx + 26, y - 30, P("#ffffff", .7, 9))
    rect(c, x - 236, y - 420, 472, 92, "#d8343f", r=10)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 236, y - 420, 472, 92), 10, 10, P(INK, 1, 7))
    text(c, "KECEMASAN", x, y - 353, font("Baloo2-ExtraBold", 66), "#ffffff", track=3)
    glow(c, x, y - 374, 380, "#ff6a63", .5)


def running(c, t, d):
    """Father carries her, mother holds the one umbrella over the two of them."""
    x = -330 + 970 * t / d                                           # they run into the picture and right up to the door
    z = lerp(1.44, 1.38, smooth(t / d))
    dx, dy = drift(t, 1.6, 6)
    cx, cy = x + 100 + lerp(400, 190, smooth(t / (.45 * d))) + dx, camy(z, 1300) + dy + 5 * abs(math.sin(t * 8.4))
    kampung(c, "night", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        emergency(c, 1076, 1230)
        rain(c, t, 1.3, .55, .20, 5, near=False)
        hold = {}
        with layer(c, cf=NIGHT):
            hx = x + 196
            p = walking((hx + 400) / SH, 0, step=100, lift=32)
            p.update(x=hx, y=GY, s=SH, f=1, lean=12, wet=1, aF=(62, 88), aB=(58, 60), nod=-.12)

            def kid(k, j):
                sc, bob = SG * 1.06, 2.2 * math.sin(t * 16.8)
                sx, sy = j.sh[0] + 56 * SH, j.sh[1] + 116 * SH + bob
                q = pose(x=sx, y=sy + (LEG + 6) * sc, s=sc, f=-1, lean=-3, tilt=-12, breathe=.6, lF=(36, -56), lB=(22, -48), aF=Wd(j.sh[0] + 26, j.sh[1] + 40), aB=Wd(j.sh[0] + 34, j.sh[1] + 34), nod=.4)
                person(k, "girl", q, SICK, t, LOOKS["girl"]["seed"])
                arm(k, j.sF, j.eF, j.hF, SH, LOOKS["hub_home"], True)
            contact(c, hx, SH)
            jh = person(c, "hub_home", p, WORRY, t, LOOKS["hub_home"]["seed"], over=kid)
            q = walking((x + 400) / SW, 10, step=86, lift=30)

            def um(k, j):
                hold["p"] = (j.hF[0], j.hF[1], 1.24, 15 + 2 * math.sin(t * 8.4))
                umbrella(k, *hold["p"], "old")
            q.update(x=x, y=GY + 8, s=SW, f=1, lean=13, wet=1, aF=(118, -30), aB=(-30 + 14 * math.sin(t * 8.4), 104))
            contact(c, x, SW, GY + 8)
            jw = person(c, "wife", q, mixe(WORRY, HURT, .5), t, LOOKS["wife"]["seed"], held_f=um)
        umbrella_splash(c, *hold["p"], t)
        head_wet(c, jw, t, 1)
        rain(c, t, 1.3, .85, .20, 9, clip=[umbrella_mask(*hold["p"], .20)])
        splashes(c, t, 1240, 1400, 40, .6, x0=cx - 420, x1=cx + 420)
    vignette(c, .58)


def rush(c, t, d, A):
    tk = A.w("n05", "Kami", n=2) - .18
    if t < tk:
        fever(c, t, tk)
    else:
        running(c, t - tk, d - tk)


# ================================================================= 6. what it costs
def bill_page(c, x, y, s=1.0, ang=0.0, total=1.0, stamp=0.0):
    """The hospital bill as large as the screen allows; total 0..1 counts up, stamp 0..1 = PAID comes down on it."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = skia.Path()
    q.addRoundRect(skia.Rect.MakeXYWH(-360, -470, 720, 960), 16, 16)
    c.drawPath(q, P("#000000", .45, blur=22))
    c.drawPath(q, P(shader=lin((0, -470), (0, 490), ["#fffdf6", "#f3ecdc"])))
    c.drawPath(q, P(INK, 1, 9))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    rect(c, -370, -480, 740, 150, "#4f8fb0")
    c.restore()
    c.drawPath(q, P(INK, 1, 9))
    oval(c, -276, -400, 44, 44, "#ffffff")
    heart(c, -276, -396, 22, "#e2596a")
    text(c, "BIL HOSPITAL", 48, -376, font("Baloo2-ExtraBold", 84), "#ffffff", track=2)
    f, g = font("Poppins-SemiBold", 40), font("Poppins-Bold", 40)
    for i, (n, v) in enumerate((("Wad", "1,250.00"), ("Ubat", "980.00"), ("Ujian darah", "730.00"), ("Rawatan", "1,900.00"))):
        yy = -246 + i * 92
        k = ss(total, i * .16, i * .16 + .12)
        text(c, n, -300, yy, f, "#4a5563", k, "left")
        text(c, v, 300, yy, g, "#2f3947", k, "right")
        c.drawLine(-300, yy + 26, 300, yy + 26, P("#b9b2a2", .8, 4))
    rect(c, -318, 132, 636, 150, "#ffe08a", r=14)
    c.drawRoundRect(skia.Rect.MakeXYWH(-318, 132, 636, 150), 14, 14, P(INK, 1, 7))
    text(c, "JUMLAH", -290, 172, font("Poppins-Bold", 30), "#6a4a12", 1, "left")
    text(c, f"RM {4860 * ease_out(clamp(total), 2):,.2f}", 294, 266, font("Baloo2-ExtraBold", 98), "#c0272f", 1, "right")
    if stamp > 0:
        c.save()
        c.translate(10, 30)
        c.rotate(-15)
        k = lerp(2.3, 1, ease_in(min(1, stamp * 1.0), 2))
        c.scale(k, k)
        a = clamp(stamp * 2.2) * .95
        for off, w in ((0, 15), (22, 5)):
            c.drawRoundRect(skia.Rect.MakeLTRB(-322 + off, -92 + off, 322 - off, 92 - off), 22, 22, P("#1f8a4c", a, w))
        rect(c, -300, -70, 600, 140, "#dff3e4", .55 * a, r=12)
        text(c, "DAH DIBAYAR", 0, 32, font("Baloo2-ExtraBold", 96), "#1f8a4c", a, track=3)
        c.restore()
    c.restore()


def ward_wide(c, t, d):
    cx, cy, z = push(t, d, (546, 540), (1.32, 1.38), feet=1300, seed=13)
    ward(c, cx, cy, z, t, night=True)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.96, .97, 1.02)):
            drip_stand(c, 150, GY + 4, t)
            bed(c, t, "girl", 440, GY + 26, SICK)
            brow_cloth(c, 203, GY - 160, .56)
            doc = Actor("doctor", 872, f=-1, e=ex(ba=.4, mc=-.1, mw=.22)).hands(-2, -1, F=(98, 42), B=(24, 98))
            h = Actor("hub_home", 502, f=1, y=GY + 34, e=WORRY, wet=.7).hands(-2, -1, F=(30, 96), B=(12, 114)).feel(d * .55, SHOCK, .3).body(d * .4, d * .7, lean=5)
            w = Actor("wife", 664, f=1, y=GY + 40, e=WORRY, wet=.7).hands(-.2, d * .55, F=(80, 48), B=(28, 56)).feel(d * .6, SHOCK, .3)
            doc.draw(c, t)
            h.draw(c, t)
            w.draw(c, t)
            bill(c, doc.j.hF[0] - 10, doc.j.hF[1] - 34, .95, -5)
            hand_draw(c, doc.j.hF, 1.15)
    vignette(c, .5)


def bill(c, x, y, s=1.0, ang=0.0, paid=False):
    """The same bill, small, in somebody's hand."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = skia.Path()
    q.addRoundRect(skia.Rect.MakeXYWH(-40, -56, 80, 112), 4, 4)
    shape(c, q, "#fffdf6", INK, 5)
    rect(c, -37, -53, 74, 28, "#4f8fb0")
    text(c, "BIL", 0, -31, font("Baloo2-ExtraBold", 26), "#ffffff")
    for i, w in enumerate((46, 54, 40)):
        c.drawLine(-27, -10 + i * 13, -27 + w, -10 + i * 13, P("#9aa7b5", 1, 5))
    rect(c, -30, 28, 60, 18, "#ffe08a", r=3)
    if paid:
        c.rotate(-15)
        c.drawRoundRect(skia.Rect.MakeXYWH(-34, -14, 68, 30), 5, 5, P("#1f8a4c", 1, 5))
        text(c, "LUNAS", 0, 9, font("Baloo2-ExtraBold", 22), "#1f8a4c")
    c.restore()


def ward_blur(c, night=True):
    baked(c, ("wardb", night), lambda q: ward(q, 540, 960, 1.35, 0, night=night), blur=12)


def big_bill(c, t, d):
    ward_blur(c)
    k = back_out(prog(t, -.10, .34), 1.3)
    s = lerp(.98, 1.10, smooth(t / d))
    y = lerp(1500, 800, k)
    bill_page(c, 540, y, s, -3 + 1.0 * math.sin(t * 1.6), total=prog(t, .12, min(d - .35, 1.0)))
    big_hand(c, (-200, y + 900), (176, y + 420 * s), 54)
    big_hand(c, (1280, y + 900), (900, y + 400 * s), 54)
    vignette(c, .5)


def double_shift(c, t, d, dawn):
    """The father carries sacks, by day and by night; at dawn he counts what it brought."""
    if t < dawn:
        n = ss(t, dawn * .44, dawn * .62)
        x = 300 + 118 * t
        z = 1.46
        cx, cy = x + 96, camy(z, 1310)

        def scene(night):
            with layer(c, cf=tint(.36, .46, .84, sat=.70) if night else None):
                site(c, cx, cy, z, t)
            with cam(c, cx, cy, z):
                if night:
                    rain(c, t, 1.0, .5, .12, 5, near=False)
                    glow(c, x + 60, 800, 520, "#ffd98a", .30)
                p = walking((x - 300) / SH, 10, step=62, lean=15 + 3 * night)
                p.update(x=x, y=GY, s=SH, f=1, aF=(-62, -44), bF=-1, armtop=False, aB=(26, 84), nod=.45, wet=.8 * night)
                with layer(c, cf=tint(.72, .78, 1.0, sat=.88) if night else None):
                    contact(c, x, SH * 1.2, a=.38)
                    person(c, "hub_site", p, TIRED, t, seed=2, mid=lambda cc, j: sack(cc, j.head[0] - 66 * SH, j.head[1] + 4, 1.06, -14 + 2 * math.sin(t * 7)))
                if night:
                    rain(c, t, 1.1, .75, .12, 9)
        if n < 1:
            scene(False)
            glow(c, 860, 300, 760, "#ffdf9a", .30)
        if n > 0:
            with layer(c, n):
                scene(True)
        dust(c, t, 26, .5 * (1 - n), col="#ffe2ab")
        vignette(c, .52, "#1c1208")
        return
    u, e = t - dawn, d - dawn
    cx, cy, z = push(u, e, (560, 552), (1.92, 2.06), feet=1370, seed=17)
    with layer(c, cf=tint(.36, .46, .84, sat=.70)):
        site(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        glow(c, 700, 860, 520, "#ffd98a", .30)
        with layer(c, cf=tint(.76, .82, 1.0, sat=.9)):
            bench(c, 540, GY - 98, 330)
            h = Actor("hub_tired", 520, f=1, e=TIRED, wet=.8).sit(-3, -2).hands(-2, -1, F=(66, 44), B=(58, 50)).body(-2, -1, lean=9, nod=.6)
            h.feel(.35, SAD, .5).body(.6, 1.2, nod=.95, lean=14).draw(c, t)
            x, y = h.j.hF
            for i, a in enumerate((-16, 4)):                         # two notes and a few coins
                c.save()
                c.translate(x + 14, y - 10)
                c.rotate(a)
                rect(c, -30, -26, 60, 30, "#8fc98c", r=3)
                c.drawRoundRect(skia.Rect.MakeXYWH(-30, -26, 60, 30), 3, 3, P(INK, 1, 4))
                c.drawCircle(0, -11, 7, P("#dff0d6", 1, 3))
                c.restore()
            for i, (px, py) in enumerate(((6, 12), (22, 9), (14, 18))):
                c.drawCircle(x + px, y + py, 8, P("#ffcf4d"))
                c.drawCircle(x + px, y + py, 8, P(INK, 1, 3.4))
            hand_draw(c, h.j.hF, SH)
    vignette(c, .6)


def cost(c, t, d, A):
    t1, t2, t3 = A.w("n06", "beribu") - .22, A.w("n06", "Suami") - .16, A.w("n06", "tetap") - .16
    if t < t1:
        ward_wide(c, t, t1)
    elif t < t2:
        big_bill(c, t - t1, t2 - t1)
    else:
        double_shift(c, t - t2, d - t2, t3 - t2)


# ================================================================= 7. quietly, somebody pays
LOOKS["nurse"] = dict(LOOKS["neighbour"], tudung="#f6fafc", col="#5f9fc8", col2="#a9d2ea", dots=None, shoe="#e8eef2", seed=27)


def hall(c, cx, cy, z, night):
    """Payment hall of the hospital: bench on the left, counter with its window on the right."""
    def f(k):
        wall, band = (["#33475b", "#526e87"], "#2e4358") if night else (["#d3ebe4", "#f2f9f5"], "#a5d2c6")
        k.drawRect(skia.Rect.MakeLTRB(-MX_, -MY_, W + MX_, 1180), P(shader=lin((0, -MY_), (0, 1180), wall)))
        rect(k, -MX_, 880, W + 2 * MX_, 300, band)
        rect(k, -MX_, 866, W + 2 * MX_, 16, "#ffffff" if not night else "#9db4c6")
        for y in (866, 882):
            k.drawLine(-MX_, y, W + MX_, y, P(INK, 1, 3.4))
        for i in range(3):                                           # ceiling lamps
            x = -40 + i * 460
            rect(k, x, 250, 240, 26, "#fffbe8" if not night or i == 2 else "#6c8195", r=8)
            k.drawRoundRect(skia.Rect.MakeXYWH(x, 250, 240, 26), 8, 8, P(INK, 1, 5))
        for i, cc in enumerate(("#7fbfd8", "#f2b25c")):              # posters
            rect(k, 60 + i * 190, 520, 140, 190, "#ffffff" if not night else "#c6d3de")
            k.drawRect(skia.Rect.MakeXYWH(60 + i * 190, 520, 140, 190), P(INK, 1, 5))
            oval(k, 130 + i * 190, 596, 38, 38, cc)
            for q in range(3):
                k.drawLine(88 + i * 190, 660 + q * 15, 88 + i * 190 + (84, 70, 50)[q], 660 + q * 15, P("#9fb4bd", 1, 6))
        rect(k, 632, 640, 440, 440, "#223447" if night else "#7fa9b8")   # window of the counter, lit inside
        rect(k, 650, 658, 404, 422, "#ffe9b8" if night else "#eef7f4")
        for y in (760, 870):
            rect(k, 650, y, 404, 13, "#b98a5a")
            r = random.Random(y)
            x = 664
            while x < 1020:
                w = r.uniform(20, 38)
                rect(k, x, y - 74, w, 74, ("#d96f5f", "#6f9fc0", "#8fb56a", "#e3b34f")[r.randint(0, 3)], r=3)
                k.drawRoundRect(skia.Rect.MakeXYWH(x, y - 74, w, 74), 3, 3, P(INK, 1, 4))
                x += w + r.uniform(3, 14)
        k.drawRect(skia.Rect.MakeXYWH(632, 640, 440, 440), P(INK, 1, 8))
        rect(k, 632, 540, 440, 78, "#2f7f8f", r=10)
        k.drawRoundRect(skia.Rect.MakeXYWH(632, 540, 440, 78), 10, 10, P(INK, 1, 6))
        text(k, "KAUNTER BAYARAN", 852, 594, font("Baloo2-ExtraBold", 46), "#ffffff", track=1)
        rect(k, -MX_, 1140, W + 2 * MX_, 40, "#8cbcb0" if not night else "#2d4157")
        k.drawLine(-MX_, 1140, W + MX_, 1140, P(INK, 1, 4))
        k.drawRect(skia.Rect.MakeLTRB(-MX_, 1180, W + MX_, H + MY_), P(shader=lin((0, 1180), (0, H), ["#5d7488", "#26364a"] if night else ["#d7e6e8", "#93adb8"])))
        for i in range(-9, 22):
            k.drawLine(540 + (i - 6) * 92, 1180, 540 + (i - 6) * 232, H + MY_, P("#ffffff", .18, 4))
        yy, st = 1214, 46
        while yy < H + MY_:
            k.drawLine(-MX_, yy, W + MX_, yy, P("#ffffff", .18, 4))
            yy, st = yy + st, st * 1.34
        k.drawLine(-MX_, 1180, W + MX_, 1180, P(INK, 1, 5))
    with cam(c, cx, cy, z):
        bg(c, ("hall", night), f)


MX_, MY_ = 230, 130                                                  # margins of a baked place, as in sets.py


def desk_front(c, night):
    """Front of the counter: covers the nurse from the waist down."""
    rect(c, 622, 1076, 640, 194, None, paint=P(shader=lin((0, 1076), (0, 1270), ["#f3efe4", "#cfc8b8"] if not night else ["#93a4b3", "#64778a"])))
    c.drawRect(skia.Rect.MakeXYWH(622, 1076, 640, 194), P(INK, 1, 6))
    for i in range(4):
        rect(c, 646 + i * 148, 1112, 124, 134, "#2f7f8f", .55 if not night else .40, r=8)
        c.drawRoundRect(skia.Rect.MakeXYWH(646 + i * 148, 1112, 124, 134), 8, 8, P(INK, .8, 4.6))
    rect(c, 602, 1056, 680, 24, "#a8713f", r=7)
    c.drawRoundRect(skia.Rect.MakeXYWH(602, 1056, 680, 24), 7, 7, P(INK, 1, 6))


def secret(c, t, d, A):
    a = "n07"
    tl, tb, tk = A.w(a, "seorang"), A.w(a, "bayarkan"), A.w(a, "kos")
    k = smooth(prog(t, .2, tb + .6))
    z = lerp(1.18, 1.36, k)
    dx, dy = drift(t, .7, 41)
    cx, cy = lerp(560, 668, k) + dx, camy(z, 1300) + dy
    hall(c, cx, cy, z, True)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.93, .96, 1.03)):
            bench(c, 330, GY - 98, 330)                              # she has fallen asleep over the bill, his umbrella beside her
            folded(c, 466, GY - 226, 1.0, -7)
            w = Actor("wife", 346, f=1, e=SLEEP, wet=.2).sit(-3, -2).hands(-2, -1, F=(54, 78), B=(46, 84)).body(-2, -1, nod=.85, tilt=9, lean=4)
            w.draw(c, t, breathe=.7)
            bill(c, w.j.hF[0] + 6, w.j.hF[1] - 14, .72, 24)
            hand_draw(c, w.j.hF, SW)
            for i in range(3):
                q = (t * .45 + i / 3) % 1
                text(c, "z", 380 + 34 * q, 800 - 100 * q, font("Baloo2-ExtraBold", 28 + 18 * q), "#ffffff", .75 * math.sin(math.pi * q))
            n = Actor("nurse", 862, f=-1, e=ex(by=.35, eye=1.05, mc=.1)).hands(-2, -1, F=(40, 92), B=(34, 98)).hands(tb + .10, tb + .45, F=(76, 58))
            n.hands(tb + .75, tb + 1.2, F=(34, 62)).feel(tb + .2, SOFT).body(tk + 1.35, tk + 1.6, nod=.45).body(tk + 1.6, tk + 1.9, nod=.05)
            n.draw(c, t, shadow=0)
            desk_front(c, True)
            r = Actor("tycoon", 560, f=1, e=ex(eye=.85, mc=-.1, mw=.22, ba=.5)).walk(tl - .25, tl + .85, 672)
            r.hands(tb - .35, tb + .15, F=(94, 52)).hands(tb + .55, tb + .95, F=(20, 100)).hands(tk + .75, tk + 1.15, F=(44, -38)).feel(tb, KIND)
            look = bump(t, -.5, -.3, tl - .35, tl - .05) + .9 * bump(t, tk - .15, tk + .10, tk + .55, tk + .85)
            r.draw(c, t, turn=lerp(.78, -.55, clamp(look)))
            u = ss(t, tb + .30, tb + .48)
            if t > tb - .32:
                x, y = lerp(r.j.hF[0] + 12, n.j.hF[0] - 6, u), lerp(r.j.hF[1], n.j.hF[1], u)
                envelope(c, x, y - 10, .95 * ss(t, tb - .32, tb - .10), -6)
            sh = ss(t, tk + 1.05, tk + 1.25)
            if sh > 0:                                               # "shhh": she must not know
                text(c, "Shhh...", 566, 720, font("Baloo2-ExtraBold", 56), "#ffffff", sh, stroke=INK, sw=13)
        glow(c, 852, 860, 420, "#ffe2a0", .22)
    vignette(c, .56)


# ================================================================= 8. she finds out
def paid(c, t, d, A):
    a = "n08"
    tb = A.w(a, "dah") - .22
    if t >= tb:                                                      # the same bill, now with a stamp on it
        u, e = t - tb, d - tb
        ward_blur(c, False)
        hit = .34
        sh = 16 * math.exp(-8 * max(0, u - hit)) * (u >= hit)
        bill_page(c, 540 + sh * math.sin(u * 90), 800 + sh * math.cos(u * 77), lerp(1.04, 1.10, u / e), -3, 1.0, prog(u, .10, hit))
        big_hand(c, (-200, 1700), (176, 1254), 54)
        big_hand(c, (1280, 1700), (900, 1234), 54)
        flash(c, .55 * bump(u, hit - .02, hit + .01, hit + .04, hit + .28))
        vignette(c, .42)
        return
    cx, cy, z = push(t, tb, (718, 734), (2.12, 2.26), feet=1366, seed=43)
    hall(c, cx, cy, z, False)
    with cam(c, cx, cy, z):
        n = Actor("nurse", 866, f=-1, e=SMILE).hands(-2, -1, F=(30, 90), B=(30, 96)).hands(-.1, .35, F=(88, 36))
        n.draw(c, t, shadow=0)
        desk_front(c, False)
        w = Actor("wife", 604, f=1, e=WORRY).hands(-2, -1, F=(56, 76), B=(48, 84)).feel(.28, SHOCK, .25).hands(.45, .8, F=(44, -36), B=(30, 58)).body(.35, .6, lean=-4)
        w.draw(c, t)
        bill(c, n.j.hF[0] - 10, n.j.hF[1] - 36, .98, -5, paid=True)
        hand_draw(c, n.j.hF, LOOKS["nurse"]["size"])
        oval(c, 656, 1050, 44, 8, "#d9b07a")                         # what she had saved for it
        for i, (px, py) in enumerate(((-18, 0), (0, -4), (16, 1), (4, 5), (-8, 6))):
            c.drawCircle(656 + px, 1044 + py, 8, P("#ffcf4d"))
            c.drawCircle(656 + px, 1044 + py, 8, P(INK, 1, 3.4))
        k = ss(t, .30, .42) * (1 - ss(t, tb - .25, tb))
        for i in range(3):                                           # a start
            an = math.radians(-128 + i * 38)
            c.drawLine(w.j.head[0] + math.cos(an) * 84, w.j.head[1] + math.sin(an) * 84, w.j.head[0] + math.cos(an) * 112, w.j.head[1] + math.sin(an) * 112, P(INK, k, 8))
    vignette(c, .36)


# ================================================================= 9. grateful, and he goes on giving hope
def thanks(c, t, d):
    cx, cy, z = push(t, d, (412, 440), (1.52, 1.64), feet=1310, seed=45)
    hall(c, cx, cy, z, False)
    with cam(c, cx, cy, z):
        r = Actor("tycoon", 270, f=1, e=KIND).hands(-2, -1, F=(20, 104), B=(10, 116)).hands(d * .40, d * .62, F=(66, 56)).body(d * .35, d * .6, nod=.3)
        w = Actor("wife", 640, f=-1, e=SHOCK).walk(-.25, .55, 520).hands(.0, .4, F=(32, 46), B=(28, 54)).feel(.15, MOVED, .3).body(.5, .95, lean=11, nod=.55).feel(.7, dict(MOVED, tear=.8))
        r.draw(c, t)
        w.draw(c, t)
    vignette(c, .38)


def kuih_table(c, x, y):
    """Her little stall: a table, three trays, a sign."""
    for lx in (-138, 138):
        c.drawLine(x + lx, y - 138, x + lx * 1.06, y, P(INK, 1, 22))
        c.drawLine(x + lx, y - 138, x + lx * 1.06, y, P("#8a5a33", 1, 11))
    cl = skia.Path()
    cl.moveTo(x - 168, y - 156)
    cl.lineTo(x + 168, y - 156)
    cl.lineTo(x + 172, y - 70)
    for i in range(8):
        q = x + 172 - i * 43
        cl.quadTo(q - 21, y - 44, q - 43, y - 70)
    cl.close()
    shape(c, cl, "#4f8a9b", INK, 6)
    c.save()
    c.clipPath(cl, doAntiAlias=True)
    for i in range(-4, 5):
        c.drawLine(x + i * 43, y - 156, x + i * 43, y - 40, P("#ffffff", .20, 13, "butt"))
    c.restore()
    rect(c, x - 180, y - 172, 360, 22, "#a8713f", r=6)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 180, y - 172, 360, 22), 6, 6, P(INK, 1, 5))
    for tx, cc in ((-116, "#8fbf6a"), (-12, "#f2a3ae"), (92, "#f7c948")):
        q = skia.Path()
        q.addRoundRect(skia.Rect.MakeXYWH(x + tx - 46, y - 186, 92, 15), 6, 6)
        shape(c, q, "#e9eef4", INK, 4.4)
        for i in range(4):
            q = skia.Path()
            q.addOval(skia.Rect.MakeXYWH(x + tx - 42 + i * 21, y - 205, 21, 21))
            shape(c, q, cc, INK, 3.6)
    q = skia.Path()
    q.addRoundRect(skia.Rect.MakeXYWH(x - 50, y - 128, 100, 48), 7, 7)
    shape(c, q, "#fff3d6", INK, 5)
    text(c, "KUIH", x, y - 92, font("Baloo2-ExtraBold", 38), "#c5333c")


def visit(c, t, d, mood, n):
    """The same place, another day; she looks forward to it a little more each time."""
    cx, cy, z = push(t, d, (505 + 10 * n, 490 + 10 * n), (1.34 + .08 * n, 1.40 + .08 * n), feet=1290, seed=20 + n)
    kampung(c, mood, cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT if mood == "dusk" else None):
            car(c, 960, 1236, .84, -1, .4, 0)
            w = Actor("wife_apron", 330, f=1, y=GY - 16, e=(SOFT, SMILE)[n])
            g = Actor("girl", 178, f=1, y=GY + 12, e=JOY)
            r = Actor("tycoon", 760, f=-1, e=KIND)
            if n == 0:                                               # a basket of fruit
                r.walk(-.35, .70, 624).hands(-2, -1, F=(52, 74)).hands(.55, .95, F=(94, 52)).hold("F", lambda k, x, y: basket(k, x, y + 12, .9))
                w.hands(.60, 1.0, F=(86, 40), B=(80, 46)).feel(.5, ex(happy=.4, by=.3, mc=.5, mw=.3, blush=.8))
                g.feel(.4, LAUGH).body(.2, .5, nod=-.3)
            else:                                                    # a toy for the child
                r.x = 610
                r.hands(-2, -1, F=(70, 66), B=(62, 70)).body(-1, 0, lean=5, nod=.35)
                g.x, g.y = 470, GY + 18
                g.hands(-2, -1, F=(46, -30), B=(40, -34)).feel(0, LAUGH)
                w.hands(-2, -1, F=(30, 46), B=(26, 54)).feel(.25, ex(happy=.8, by=.2, mc=.7, mw=.32, blush=.95))
            r.draw(c, t)
            w.draw(c, t)
            kuih_table(c, 316, GY + 22)
            g.draw(c, t, **({} if n == 0 else {"nod": -.5}))
            if n:
                gift(c, r.j.hF[0] - 24, r.j.hF[1] + 16, .62)
        if mood == "dusk":
            glow(c, 820, 1010, 520, "#ffb060", .26)
        dust(c, t, 18, .5)
    vignette(c, .42)


def hope(c, t, d, A):
    t1, t2 = A.w("n19", "Dan") - .16, A.w("n19", "terus") - .16
    if t < t1:
        thanks(c, t, t1)
    elif t < t2:
        visit(c, t - t1, t2 - t1, "dusk", 0)
    else:
        visit(c, t - t2, d - t2, "day", 1)


# ================================================================= 10. what he says
def praise(c, t, d, A):
    a = "k01"
    ts, tp = A.w(a, "Sabar"), A.w(a, "penat")
    cx, cy, z = push(t, d, (520, 492), (1.70, 1.84), feet=1330, seed=31)
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            car(c, 1040, 1236, .84, -1, .4, 0)
            r = Actor("tycoon", 642, f=-1, e=KIND, lean=2).hands(-2, -1, F=(26, 96), B=(20, 104)).hands(ts - .25, ts + .2, F=(74, 58)).hands(tp + .5, tp + 1.0, F=(28, 92))
            r.body(ts, ts + .5, lean=5).draw(c, t, A.talk(a, t))
            w = Actor("wife_apron", 366, f=1, y=GY - 16, e=TIRED, nod=.35).hands(-2, -1, F=lambda q: (44 + 7 * math.sin(q * 7), -52), B=(70, 88))
            w.hands(ts - .55, ts - .15, F=(60, 84)).feel(ts - .35, ex(by=.45, ba=.4, mc=.0, mw=.18, eye=1.12, blush=.5)).body(ts - .4, ts, nod=-.05)
            w.feel(tp - .1, SHY).body(tp, tp + .5, nod=.4, tilt=-4).hands(tp + .1, tp + .6, F=(34, 50), B=(30, 58))
            w.draw(c, t)
            kuih_table(c, 330, GY + 22)
        glow(c, 820, 1010, 540, "#ffb060", .30)
        dust(c, t, 22, .7, col="#ffd9a0")
    vignette(c, .52)


def wish(c, t, d, A):
    a = "k02"
    tk, ts = A.w(a, "dulu"), A.w(a, "awak", n=2)
    dx, dy = drift(t, .8, 9)
    z = lerp(1.76, 1.94, smooth(t / d))
    cx, cy = 532 + dx, lerp(998, 978, smooth(t / d)) + dy
    ext = ss(t, -.6, .5)
    kampung(c, "night", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        with layer(c, cf=NIGHT):
            car(c, 1010, 1296, .98, -1, .4, .35)
        rain(c, t, 1.1, .55, .12, 5, near=False)
        hold = {}
        with layer(c, cf=tint(.88, .92, 1.0, sat=.95)):
            contact(c, 690, ST)
            e = ekf(t, (0, KIND), (tk - .1, KIND), (tk + .4, ex(eye=.85, mc=.08, mw=.24, ba=.55, ly=.4, blush=.2)), (ts + .3, ex(eye=.9, mc=.2, mw=.26, ba=.45)))
            rich_umbrella(c, t, ext, A.talk(a, t), e, 1.0, hold, x=690)
            w = Actor("wife", 408, f=1, e=SHY, lean=-1, wet=.3).hands(-2, -1, F=(24, 98), B=(8, 116)).hold("F", tied(1.0, -14))
            w.feel(tk - .1, ex(by=.45, ba=.45, mc=.05, mw=.18, eye=1.12, blush=.85)).feel(ts + .5, FLUSTER).body(ts + .4, ts + .9, nod=.3)
            w.draw(c, t)
        umbrella_splash(c, *hold["l"], t)
        rain(c, t, 1.1, .8, .12, 9, clip=[umbrella_mask(*hold["l"])])
        splashes(c, t, 1240, 1400, 30, .5)
        glow(c, 700, 1080, 420, "#fff2c0", .16)
    vignette(c, .58)


# ================================================================= 11. her heart gives way a little
def night_blur(c, key="nb"):
    baked(c, key, lambda q: kampung(q, "night", 420, 940, 1.5, 0, house=False), blur=11)


def waver(c, t, d, A):
    tm = A.w("n09", "Dan") - .20
    tg = A.w("n09", "goyah")
    if t < tm:                                                       # only her face
        cx, cy, z = face_push(t, tm, 410, SW, (2.70, 2.96), y=850, seed=33)
        night_blur(c)
        with cam(c, cx, cy, z):
            with layer(c, cf=tint(.90, .93, 1.0, sat=.96)):
                rich_umbrella(c, t, 1.0, x=722)
                w = Actor("wife", 400, f=1, e=ex(mc=.12, mw=.22, ba=.5, ly=.6, lid=.15, blush=.6), nod=.25)
                w.feel(.5, FLUSTER, .5).feel(tm * .62, SHY, .6).body(.4, 1.0, nod=0).body(tm * .6, tm * .85, nod=.35, tilt=4)
                w.draw(c, t, shadow=0)
        rain(c, t, .7, .35, .12, 14)
        vignette(c, .56)
        return
    u, e = t - tm, d - tm
    rot = 1.5 * math.sin((u - .1) * 2.1) * ss(u, .2, 1.0)            # the ground is no longer quite steady
    dx, dy = drift(t, .7, 35)
    z = lerp(2.05, 2.28, smooth(u / e))
    cx, cy = 548 + dx, 958 + dy
    kampung(c, "night", cx, cy, z, t, house=False, rot=rot)
    with cam(c, cx, cy, z, rot):
        rain(c, t, 1.1, .5, .12, 5, near=False)
        lux = held(umbrella, s=1.3, ang=-13, kind="lux")
        with layer(c, cf=tint(.88, .92, 1.0, sat=.95)):
            r = Actor("tycoon", 694, f=-1, e=KIND, lean=6).hands(-2, -1, F=(96, -22), B=(8, 118)).hold("F", lux).hands(-.2, .45, B=(92, 44))
            r.draw(c, t)
            w = Actor("wife", 400, f=1, e=SHY, nod=.3, wet=.2).hands(-2, -1, F=(20, 100), B=(8, 116)).hold("F", tied(1.0, -12))
            w.feel(.4 + tm, FLUSTER).hands(tm + .75, tg + .35, B=Wd(516, 962)).body(tm + .8, tg + .3, lean=4, nod=.12)
            w.draw(c, t)
        umbrella_splash(c, *lux.at, t)
        rain(c, t, 1.1, .75, .12, 9, clip=[umbrella_mask(*lux.at)])
        beat = max(bump(t, tg - .1, tg, tg + .05, tg + .30), .8 * bump(t, tg + .30, tg + .38, tg + .42, tg + .75))
        glow(c, 552, 956, 210, "#ff9fae", .24 * ss(t, tm + .9, tg + .3) + .26 * beat)
    vignette(c, .60 + .10 * beat)


# ================================================================= 12. his stitches hold her
def stitches(c, t, d, A):
    tp, tj = A.w("n10", "payung") - .10, A.w("n10", "yang") - .12
    k = ss(t, tj, tj + .5)
    if k < 1:                                                        # what is in her other hand
        g = smooth(prog(t, .1, tp + .7))
        night_blur(c)
        c.save()
        s = lerp(3.0, 4.3, g)
        c.translate(540 + 3 * math.sin(t * 1.4), lerp(760, 500, g))
        c.rotate(1.2 * math.sin(t * 1.1))
        glow(c, 0, 106 * s, 420, "#ffcf7a", .55 * ss(t, tp - .2, tp + .6))
        folded(c, 0, 0, s, 9)
        big_hand(c, (-330, -960), (-2, 6), 58)
        c.restore()
        rain(c, t, .9, .5, .12, 14)
        vignette(c, .60)
    if k > 0:                                                        # what she sees in it
        with layer(c, k):
            sewing(c, t - tj, first=21, per=.46)
            baked(c, "memframe", lambda q: q.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(540, 900, 1120, [C("#fff2d8", 0), C("#fff2d8", 0), C("#fff2d8", .9)], [0, .50, 1]))), a=.95)
        flash(c, .45 * bump(t, tj, tj + .2, tj + .25, tj + .7), "#fff4dc")


def refuse(c, t, d, A):
    a = "i01"
    tb, tt, tn = A.w(a, "akan"), A.w(a, "Tapi"), A.w(a, "bukan")
    dx, dy = drift(t, .7, 37)
    back = smooth(prog(t, tt - .05, tt + .75))
    z = lerp(1.98, 1.58, back)
    cx, cy = lerp(500, 452, back) + dx, lerp(972, camy(1.58, 1312), back) + dy
    kampung(c, "night", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        with layer(c, cf=NIGHT):
            car(c, 1010, 1296, .98, -1, .4, .35)
        rain(c, t, 1.1, .5, .12, 5, near=False)
        op = prog(t, tt + .15, tt + .60)
        lux = held(umbrella, s=1.3, ang=lerp(-13, -3, ss(t, tn + .2, tn + .9)), kind="lux")
        with layer(c, cf=tint(.88, .92, 1.0, sat=.95)):
            r = Actor("tycoon", 694, f=-1, e=KIND, lean=6).hands(-2, -1, F=(96, -22), B=(92, 44)).hold("F", lux)
            r.hands(.45, .95, B=(12, 116)).feel(.5, ex(by=.5, ba=.4, mc=-.05, mw=.2, eye=.95)).feel(tn + .3, ex(mc=-.12, mw=.22, ba=.5, ly=.6, eye=.85, lid=.2))
            r.hands(tn + .2, tn + .9, F=(80, -2)).body(tn + .2, tn + .8, lean=0).body(tn + .9, tn + 1.4, nod=.55)
            r.draw(c, t)
            um = {}
            def old(k, x, y):
                if op <= 0:                                          # still closed, held to her heart
                    folded(k, x, y, 1.0, 42)
                else:
                    um["p"] = (x, y, 1.24, 1.5)
                    umbrella(k, *um["p"], "old", op=max(.03, op))
            w = Actor("wife", 400, f=1, e=ex(mc=-.05, ba=.75, well=.7, eye=.95, blush=.6), nod=.15, wet=.2).hands(-2, -1, F=(20, 100), B=Wd(516, 962)).hold("F", old)
            w.hands(-.05, .45, F=(40, 34), B=(34, 58)).feel(tb, ex(mc=-.08, mw=.24, ba=.72, well=.8, eye=1.0, blush=.45)).body(tb - .3, tb + .3, nod=.35).body(tt - .3, tt, nod=0)
            w.walk(tt, tt + .75, 318, turn=False).hands(tt - .05, tt + .35, F=(62, -4), B=(16, 108)).feel(tn - .1, ex(mc=.02, mw=.24, ba=.38, by=.05, eye=1.02, well=.75, blush=.35))
            w.draw(c, t, A.talk(a, t) * .85)
        if op <= .6:
            head_wet(c, w.j, t, 1, ss(t, tt + .2, tt + .5))
        clips = [umbrella_mask(*lux.at)]
        umbrella_splash(c, *lux.at, t)
        if op > .5:
            clips.append(umbrella_mask(*um["p"]))
            umbrella_splash(c, *um["p"], t, seed=4)
        rain(c, t, 1.1, .8, .12, 9, clip=clips)
        splashes(c, t, 1240, 1400, 32, .5)
    vignette(c, .56)


# ================================================================= 13. home, where he waits
def waiting(c, t, he=None, she=None, come=1.7, touch=2.6, wet=1.0):
    """He stands in the rain without an umbrella; she brings the one he mended. Returns the umbrella."""
    um = held(umbrella, s=1.24, ang=lerp(3, 11, ss(t, come - .5, come + .1)), kind="old")
    h = Actor("hub_home", 690, f=-1, e=WORRY, wet=wet, tilt=2).hands(-2, -1, F=(34, 70), B=(28, 78)).feel(come - .75, ex(by=.75, ba=.35, mc=.15, mw=.24, eye=1.15, blush=.4), .3)
    h.feel(come + .15, he or ex(mc=.6, mw=.32, ba=.45, by=.25, blush=.6)).hands(touch - .35, touch + .15, F=Wd(608, 884), B="rest")
    w = Actor("wife", 80, f=1, e=ex(mc=-.1, ba=.75, well=.7, blush=.4)).hands(-2, -1, F=(84, -12), B=(10, 116)).hold("F", um).walk(-.3, come, 512)
    w.feel(come - .2, she or MOVED).feel(touch, dict(MOVED, tear=.8, mc=.25)).body(touch, touch + .6, nod=.4, lean=5)
    h.draw(c, t)
    w.draw(c, t)
    hand_draw(c, h.j.hF, SH)
    return um, h, w


def found(c, t, d, A):
    tn = A.w("n11", "Nasib")
    k = smooth(prog(t, tn - .7, d + .1))
    dx, dy = drift(t, .9, 3)
    z = lerp(1.40, 1.86, k)
    cx, cy = lerp(490, 590, smooth(prog(t, 0, tn))) + dx, lerp(camy(1.40, 1300), 1000, k) + dy
    kampung(c, "night", cx, cy, z, t)
    with cam(c, cx, cy, z):
        street_lamp(c, 1010, 1236, 560, f=-1)
        rain(c, t, 1.2, .55, .12, 5, near=False)
        with layer(c, cf=NIGHT):
            um, h, w = waiting(c, t, come=min(1.75, tn - .35), touch=tn + .35)
        cov = um.at[0] > 560
        if not cov:
            head_wet(c, h.j, t, 2, .95)
            drips_from(c, h.j, t, 4)
        umbrella_splash(c, *um.at, t)
        rain(c, t, 1.2, .8, .12, 9, clip=[umbrella_mask(*um.at)])
        splashes(c, t, 1240, 1400, 36, .55)
        lamp_light(c, 1010, 1236, 560, f=-1)
    vignette(c, .58)


# ================================================================= 14. the bangle
def pawn(c, t, d):
    """The bangle comes off, lies on the counter, the money comes back."""
    lay = max(1.05, d * .52)
    off, down = ss(t, .10, .80), ss(t, lay - .30, lay + .25)
    z = lerp(1.10, 1.22, smooth(t / d))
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
        hB = kf(t, (-.5, (78, 40)), (.10, (100, 16)), (.80, (128, 4)), (lay - .30, (122, 8)), (lay + .25, (116, 112)), (lay + .9, (74, 108)))

        def inhand(cc, j):
            if off >= .98 and down < .98:
                x, y = j.hB
                cc.save()
                cc.translate(x + 12, y + lerp(27, 14, down))
                bangle(cc, 0, 0, 29, lerp(29, 12, down), 11, abs(math.sin(t * 2.4)) + .3)
                cc.restore()
        e = ekf(t, (0, ex(mc=-.05, ba=.6, ly=.9, lid=.2)), (.8, HURT), (lay + .3, ex(mc=.1, ba=.75, well=1, ly=.7, blush=.5)))
        person(c, "wife", pose(x=420, y=1560, s=1.92, f=1, lean=3, nod=.7, turn=.55, aF=(kf(t, (0, 82), (.8, 78), (lay, 40)), kf(t, (0, 16), (.8, 12), (lay, 62))), aB=hB, armtop=True), e, t, seed=1,
               over=lambda cc, j: (wrist(cc, j), arm_back_top(cc, j), inhand(cc, j)))
        ct(c)
        a = ss(t, lay + .18, lay + .30)
        rect(c, 566, 1148, 214, 20, "#7d1f3a", 1, r=8)
        c.drawRoundRect(skia.Rect.MakeXYWH(566, 1148, 214, 20), 8, 8, P(INK, 1, 5))
        if a > 0:
            bangle(c, 672, 1139, 50, 14, 12, 1.2 * abs(math.sin(t * 2.4)), a)
        pay = ss(t, lay + .22, lay + .66)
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


def repay(c, t, d):
    """The debt is paid back, with both hands."""
    cx, cy, z = push(t, d, (536, 552), (1.60, 1.72), feet=1318, seed=47)
    kampung(c, "day", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        car(c, 1020, 1240, .92, -1, .4, 0)
        g = .30
        w = Actor("wife", 416, f=1, e=ex(mc=.3, ba=.3, eye=1, mw=.26, blush=.45)).hands(-2, -1, F=(44, 66), B=(38, 70)).hands(-.05, g + .15, F=(98, 46), B=(94, 50)).body(.1, .6, lean=7, nod=.3)
        w.hands(g + .75, g + 1.2, F=(20, 108), B=(12, 114))
        r = Actor("tycoon", 672, f=-1, e=ex(by=.45, eye=.95, mc=-.05, mw=.2, ba=.4)).hands(-2, -1, F=(16, 112), B=(8, 118)).hands(g, g + .45, F=(88, 40))
        r.hands(g + .75, g + 1.2, F=(40, 64)).feel(g + .5, ex(eye=.9, mc=.22, mw=.26, ba=.45, ly=.4)).body(g + .7, g + 1.2, nod=.5, lean=5)
        r.draw(c, t)
        w.draw(c, t)
        k = ss(t, g + .52, g + .66)
        x, y = lerp((w.j.hF[0] + w.j.hB[0]) / 2 + 14, r.j.hF[0] - 6, k), lerp(w.j.hF[1], r.j.hF[1], k)
        envelope(c, x, y - 6, 1.0, -5)
        if k > .5:
            hand_draw(c, r.j.hF, ST)
    vignette(c, .40)


def give(c, t, d):
    """The rest is for him; he notices the bare wrist."""
    z = lerp(1.70, 1.86, smooth(t / d))
    dx, dy = drift(t, .7, 19)
    cx, cy = 540 + dx, camy(z, 1330) + dy
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            h = Actor("hub_home", 656, f=-1, e=NEUTRAL).hands(.55, 1.0, F=(82, 62), B=(76, 66)).feel(.45, SHOCK).feel(1.3, mixe(HURT, SHOCK, .3)).feel(2.0, CRY).body(.9, 1.4, nod=.55)
            w = Actor("wife", 420, f=1, e=SOFT).hands(-2, -1, F=(40, 80), B=(34, 84)).hands(-.05, .5, F=(98, 58), B=(92, 62)).feel(.7, ex(happy=1, mc=.6, mw=.3, ba=.5, blush=.6))
            h.draw(c, t)
            w.draw(c, t)
            envelope(c, (w.j.hF[0] + w.j.hB[0]) / 2 + 16, w.j.hF[1] - 6, 1.05, -6)
        glow(c, 820, 1010, 520, "#ffb060", .28)
    vignette(c, .5)


def pawn_give(c, t, d, A):
    t1, t2 = A.w("n12", "Duit") - .16, A.w("n12", "Selebihnya") - .16
    if t < t1:
        pawn(c, t, t1)
    elif t < t2:
        repay(c, t - t1, t2 - t1)
    else:
        give(c, t - t2, d - t2)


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
            pw = pose(x=wx, y=GY, s=SW, f=1, lean=4 * hug, tilt=lerp(0, 8, hug), aF=(lerp(90, 84, hug), lerp(50, 62, hug)), aB=(lerp(84, 90, hug), lerp(54, 20, hug)))
            if 0 < hug < 1:
                D = 54 / SW
                legs, _ = stepping(Steps(D, D), hug * D, D, 1)
                pw.update(legs, hip=pw["hip"] * legs["hip"])
            person(c, "wife", pw, e2, t, seed=1)
            if hug > .25:                                            # the same arm, now in front of her shoulder
                with layer(c, ss(hug, .25, .55)):
                    arm(c, jh.sF, jh.eF, jh.hF, SH, LOOKS["hub_home"], True)
        glow(c, 720, 980, 520, "#ffb060", .30)
        dust(c, t, 22, .7, col="#ffd9a0")
        if hug > .6:
            for i in range(3):
                q = prog(t, te + .45 + i * .16, te + 1.5 + i * .16)
                if 0 < q < 1:
                    heart(c, 520 + 30 * math.sin(i * 2 + q * 3), 740 - 130 * q, 13 + 4 * i, "#ff5d73", math.sin(math.pi * q))
    vignette(c, .5)


# ================================================================= 15. fortune changes
def rise(c, t, d, A):
    t3 = A.w("n13", "jadi") - .10
    k3 = smooth(prog(t, t3 - .15, t3 + 1.0))
    near = smooth(prog(t, -.2, t3))
    z = lerp(lerp(1.40, 1.50, near), .60, k3)
    cx, cy = 540, lerp(camy(lerp(1.40, 1.50, near), 1298), camy(.60, 1330), k3)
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
        if t < t3:
            stall(c, 540, GY - 10, t)
            fr = lambda q: (88 + 8 * math.sin(q * 6), 46 + 8 * math.cos(q * 6))
            Actor("hub_home", 356, f=1, e=JOY).hands(-2, -1, F=fr, B=(30, 100)).draw(c, t)
            Actor("wife_apron", 742, f=-1, e=WARM).hands(-2, -1, F=lambda q: (70, 46 + 5 * math.sin(q * 3)), B=(40, 80)).draw(c, t)
            coins(c, t, 540, 150, 860, 1080, 5, 5, .9)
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
            contact(c, 1010, SW * 1.1)                               # she is still there, but already off to the side, with the old umbrella
            person(c, "wife", pose(x=1040, y=GY + 26, s=SW * 1.25, f=-1, aF=(26, 100), aB=(14, 112)), SOFT, t, seed=1, over=lambda cc, j: folded(cc, *j.hF, 1.2, 12))
        puff(c, 540, 1270, prog(t, t3 - .05, t3 + .9), 1.3)
        if t > t3:
            coins(c, t, 540, 640, -400, 1300, 26, 5, ss(t, t3 + .1, t3 + .5))
    vignette(c, .28)


# ================================================================= 16. "payung buruk"
def throwaway(c, t, d, A):
    a = "s02"
    ts, tm, te = A.s(a), A.w(a, "Malu"), A.e(a)
    k = smooth(prog(t, te - .3, d + .3))
    dx, dy = drift(t, .7, 23)
    z = lerp(1.62, 1.90, k)
    cx, cy = lerp(530, 446, k) + dx, lerp(camy(1.62, 1312), 996, k) + dy
    with layer(c, cf=COLDT):
        mansion(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            give_ = lerp(0, 1, ss(t, -.3, .35))
            hug_ = ss(t, te + .05, te + .60)
            w = Actor("wife", 372, f=1, e=SOFT).hands(-2, -1, F=(50, 70), B=(44, 74)).hands(-.35, .30, F=(92, 44), B=(76, 58)).feel(ts + .7, ex(mc=.05, ba=.6, by=.35, mw=.2, eye=1.05)).feel(tm + .3, SAD).feel(te + .1, HURT)
            w.hands(te + .05, te + .60, F=(36, 40), B=(30, 60)).body(te + .1, te + .7, nod=.6, lean=4).hold("F", lambda k_, x, y: folded(k_, x, y, 1.0, lerp(66, 40, hug_)))
            h = Actor("hub_rich", 668, f=-1, e=COLD).hands(-2, -1, F=(58, 6), B=(10, 116)).hold("F", lambda k_, x, y: phone(k_, x - 6, y - 18, 1.0, -14, 1.0), -9, 99)
            h.hands(ts + .15, ts + .5, B=(84, 44)).hands(ts + .75, ts + 1.05, B=(96, 78)).hands(ts + 1.3, ts + 1.7, B=(12, 116)).body(ts, ts + .3, nod=.1).feel(ts + .1, ex(mc=-.3, mw=.24, ba=-.35, eye=.7, lid=.1, blush=0))
            h.turn(te - .15, 1).walk(te + .05, te + 1.6, 1020)
            dining_table(c, 1010, 1046, 420)
            h.draw(c, t, A.talk(a, t) * .85)
            w.draw(c, t)
        with cam(c, cx, cy, z, par=.7):
            chandelier(c, 640, 40, 1.0, t)
    vignette(c, .58)


# ================================================================= 17. now he is tested, with the same words
def flatter(c, t, d, A):
    a = "w01"
    tl, tb, tm = A.w(a, "lain"), A.w(a, "berjaya"), A.w(a, "merendah")
    dx, dy = drift(t, .8, 9)
    z = lerp(1.62, 1.92, smooth(prog(t, .5, d)))
    cx, cy = lerp(520, 540, smooth(t / d)) + dx, lerp(camy(1.62, 1300), 984, smooth(prog(t, .5, d))) + dy
    city(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.1, .5, .12, 5, near=False)
        ext = ss(t, .55, 1.05)
        um = held(umbrella, s=1.32, ang=lerp(-2, 13, ext), kind="lux")
        h = Actor("hub_rich", 396, f=1, e=NEUTRAL).hands(-2, -1, F=(56, 0), B=(8, 118)).hold("F", um).hands(.55, 1.05, F=(96, -18)).body(.55, 1.05, lean=5)
        h.feel(.35, ex(by=.6, mc=.15, mw=.22, eye=1.1)).feel(tl + .1, SMILE).feel(tb + .3, SHY).body(tb + .3, tb + .8, nod=.3)
        w = Actor("woman", 1050, f=-1, e=ex(by=.3, mc=.3, mw=.26, ba=.3), wet=.4).hands(-2, -1, B=BAG_HAND).hold("B", lambda k, x, y: handbag(k, x, y - 2, 1.0)).walk(-.70, .95, 678)
        w.feel(.9, SMILE).feel(tl - .1, ex(happy=.35, mc=.75, mw=.34, by=.2, blush=.6)).hands(tm - .45, tm + .10, F=(92, 40)).body(tm - .4, tm + .1, lean=5, tilt=3)

        def both(k):
            h.draw(k, t)
            w.draw(k, t, A.talk(a, t))
        mirror(c, GY + 4, .18, both)
        with layer(c, cf=NIGHT):
            both(c)
        if t < .8:
            head_wet(c, w.j, t, 3, .9 * (1 - ss(t, .6, .8)))
        umbrella_splash(c, *um.at, t)
        rain(c, t, 1.1, .75, .12, 9, clip=[umbrella_mask(*um.at)])
        splashes(c, t, 1240, 1500, 40, .5)
        city_glow(c, 1.1)
    vignette(c, .56)


def ring(c, x, y, r, a=1.0, ang=0.0, shine=0.0):
    """A wedding ring seen a little from the side."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    q = skia.Rect.MakeLTRB(-r * .55, -r, r * .55, r)
    for col, w in ((INK, r * .52), ("#c98a1e", r * .32), ("#ffcf4d", r * .20)):
        c.drawArc(q, 0, 360, False, P(col, a, w))
    c.drawPath(poly([(0, -r - 22), (15, -r - 6), (0, -r + 10), (-15, -r - 6)]), P("#dff4ff", a))
    c.drawPath(poly([(0, -r - 22), (15, -r - 6), (0, -r + 10), (-15, -r - 6)]), P(INK, a, 5))
    c.restore()
    if shine > 0:
        sparkle(c, x, y - r - 8, 34 * shine, a)


def rings(c, t, d, A):
    """Two hands, two farewells to gold: hers for him, his for somebody else."""
    a = "n15"
    t1, t2, t3 = A.w(a, "demi", n=1), A.w(a, "Dia", n=2) - .22, A.w(a, "demi", n=2)
    full(c, shader=lin((0, 0), (0, H), ["#2a1c22", "#141a2c", "#0b1122"], [0, .5, 1]))
    rain(c, t, 1.0, .35, .12, 31)

    def hers(q, w, h):
        baked(q, "r_warm", lambda k: (k.drawRect(skia.Rect.MakeWH(980, 520), P(shader=lin((0, 0), (0, 520), ["#7a4d30", "#a86d42", "#6f4328"]))),
                                      [k.drawLine(x, 0, x, 520, P("#3d2416", .55, 6)) for x in range(-20, 1000, 96)]), 0, 0, 980, 520)
        glow(q, 520, 60, 560, "#ffc873", .75)
        off = ss(t, .55, 1.65)
        hx, hy = 520, 268 + 4 * math.sin(t * 1.6)
        big_hand(q, (-160, 420), (hx, hy), 50)
        far = ss(t, t1 - .1, t1 + .45)                               # his hand comes to hold hers
        x, y = lerp(330, 700, off), lerp(327, 236, off)
        if far > 0:
            big_hand(q, (1160, 470), (lerp(1160, 604, far), lerp(470, 300, far)), 53, ("#6fa58c", .30))
            heart(q, 566, 170 - 8 * math.sin(t * 3), 34 * back_out(prog(t, t1 + .35, t1 + .75), 2.2), "#ff5d73", 1, INK)
        if off < 1 or far < .5:
            big_hand(q, (lerp(700, 1080, off), -160), (x + 34, y - 64), 48)
            q.save()
            q.translate(x, y)
            q.rotate(-19)
            bangle(q, 0, 0, 26, 66, 17, .8 * abs(math.sin(t * 2.6)) + .2)
            q.restore()

    def his(q, w, h):
        u = t - t2
        baked(q, "r_cold", lambda k: (k.drawRect(skia.Rect.MakeWH(980, 520), P(shader=lin((0, 0), (0, 520), ["#17213d", "#2b3b66", "#141c34"]))),
                                      skyline(k, 520, 6, "#223056", .5, 120, 380)), 0, 0, 980, 520)
        rain(q, t, 1.0, .5, .12, 44, y1=600)
        off = ss(u, .55, 1.55)
        hx, hy = 480, 278 + 4 * math.sin(t * 1.6)
        big_hand(q, (-160, 430), (hx, hy), 52, ("#2c3654", .52))
        q.drawLine(*seg((-160, 430), (hx, hy), .53), *seg((-160, 430), (hx, hy), .56), P("#ffffff", 1, 112, "butt"))
        x, y = lerp(hx, 690, off), lerp(hy, 214, off)
        far = ss(t, t3 - .1, t3 + .45)
        if off < .02:
            ring(q, hx, hy, 52, 1, -18, .8 * abs(math.sin(t * 2.6)) + .2)
        else:
            drop = ss(t, t3 - .75, t3 - .15)                         # and into the pocket
            ring(q, x + 60 * drop, y + 420 * drop ** 2, lerp(52, 44, off), 1, -18 + 50 * drop, (1 - drop) * (.8 * abs(math.sin(t * 2.6)) + .2))
            big_hand(q, (lerp(720, 1120, off), -180), (x + 38 + 60 * drop, y - 70 + 420 * drop ** 2), 50, ("#2c3654", .45)) if drop < .98 else None
        if far > 0:                                                  # another hand takes the place
            big_hand(q, (1160, 380), (lerp(1160, 566, far), lerp(380, 296, far)), 47)
            for i in range(3):
                an = math.radians(150 + i * 26)
                oval(q, lerp(1160, 566, far) + math.cos(an) * 47, lerp(380, 296, far) + math.sin(an) * 47, 9, 9, "#d8203f")

    def larger(fn):
        def f(q, w, h):
            q.save()
            q.translate(490, 0)
            q.scale(1.12, 1.12)
            q.translate(-490, 0)
            fn(q, w, h)
            q.restore()
        return f
    panel(c, 150, 560, prog(t, -.35, .10), -1, larger(hers))
    if t > t2:
        panel(c, 734, 560, prog(t, t2, t2 + .36), 1, larger(his))
    vignette(c, .4)


# ================================================================= 18. the anniversary
def packing(c, t, d):
    cx, cy, z = push(t, d, 540, (1.62, 1.72), feet=1318, seed=25)
    mansion(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        c.save()                                                     # calendar with today's date ringed
        c.translate(764, 662)
        c.rotate(2)
        rect(c, -84, -96, 168, 196, "#fffaf0")
        rect(c, -84, -96, 168, 44, "#c5473d")
        for i in range(20):
            rect(c, -66 + (i % 5) * 30, -34 + (i // 5) * 31, 15, 15, "#8a8478", .7)
        c.drawRect(skia.Rect.MakeXYWH(-84, -96, 168, 196), P(INK, 1, 6))
        k = ss(t, .20, .55)
        hx, hy = -66 + 3 * 30 + 7, -34 + 2 * 31 + 7
        c.drawArc(skia.Rect.MakeLTRB(hx - 24, hy - 24, hx + 24, hy + 24), -90, 360 * k, False, P("#e2474d", 1, 6))
        heart(c, hx, hy, 11 * k, "#e2474d")
        c.restore()
        lid = ss(t, d * .30, d * .65)
        person(c, "wife_apron", pose(x=440, y=GY, s=SW * 1.06, f=1, lean=5, nod=.35, aF=(96, lerp(-24, 40, lid)), aB=(80, 74)), WARM, t, seed=1)
        dining_table(c, 600, 1066, 620)
        plate(c, 800, 1058, .95, "fish")
        steam(c, 800, 1030, t, .8, .6)
        tiffin(c, 572, 924, 1.16, handle=lid > .98)
        for i in range(4):
            q = (t * .42 + i / 4) % 1
            heart(c, 572 + 40 * math.sin(i * 2.2 + q * 3), 894 - 190 * q, 10 + 4 * (i % 3), "#ff8f9d", .9 * math.sin(math.pi * q))
    glow(c, 540, 700, 700, "#ffd9a0", .22)
    vignette(c, .42)


def reveal(c, t, d, A):
    a = "n16"
    tk, tn, tm = A.w(a, "kami") - .25, A.w(a, "aku"), A.w(a, "Sedang")
    if t < tk:
        packing(c, t, tk)
        return
    pan = smooth(prog(t, tn - .35, tn + .75))
    z = lerp(1.50, 1.72, pan)
    cx, cy = lerp(262, 812, pan), camy(z, 1300)
    city(c, cx, cy, z, t)
    come = smooth(prog(t, tn + .55, tm + .15))
    wmx = lerp(1290, 905, come)
    near_ = ss(t, tm - .55, tm + .25)
    with cam(c, cx, cy, z):
        street_lamp(c, -60, 1236)
        rain(c, t, 1.1, .5, .12, 5, near=False)
        hold = {}
        old = held(umbrella, s=1.2, ang=5, kind="old")
        w = Actor("wife", 60, f=1, e=WARM).hands(-2, -1, F=(70, 6), B=(20, 108)).hold("F", old).hold("B", lambda k, x, y: tiffin(k, x, y - 2, 1.0)).walk(tk - .5, tn - .15, 250)
        w.feel(tn - .1, ex(by=.4, mc=.3, mw=.24, eye=1.1, blush=.5))

        def cp(cc):
            if come > 0:
                pw = ease_arms(walking((1290 - wmx) / SF, 16, step=54) if come < 1 else pose(), ss(come, .72, 1), (50, 84), BAG_HAND)
                pw.update(x=wmx, y=GY, s=SF, f=-1, tilt=-4 * near_)
                person(cc, "woman", pw, ekf(t, (tm - .4, SMILE), (tm + .3, ex(happy=1, mc=.9, mw=.34, blush=.6))), t, seed=4, held_b=bag_in_hand)

            def um(k, j):
                hold["c"] = (j.hF[0], j.hF[1], 1.32, lerp(-3, 12, near_))
                umbrella(k, *hold["c"], "lux")
            person(cc, "hub_rich", pose(x=770, y=GY, s=SH, f=1, aF=(lerp(82, 64, near_), lerp(0, -12, near_)), aB=(6, 118), lean=3 * near_),
                   ekf(t, (tn + .5, NEUTRAL), (tn + 1.0, SMILE), (tm, ex(happy=1, mc=.85, mw=.34, blush=.4))), t, seed=2, held_f=um)
        mirror(c, GY + 4, .20, lambda k: (w.draw(k, t), cp(k)))
        with layer(c, cf=NIGHT):
            contact(c, 770, SH)
            if come > 0:
                contact(c, wmx, SF)
            w.draw(c, t)
            cp(c)
        umbrella_splash(c, *old.at, t, seed=2)
        umbrella_splash(c, *hold["c"], t, seed=9)
        rain(c, t, 1.1, .75, .12, 9, clip=[umbrella_mask(*old.at), umbrella_mask(*hold["c"])])
        splashes(c, t, 1240, 1500, 40, .5)
        lamp_light(c, -60, 1236)
        city_glow(c, 1.1)
        for i in range(2):
            q = prog(t, tm + .45 + i * .3, tm + 1.7 + i * .3)
            if 0 < q < 1:
                heart(c, 832 + i * 22, 728 - 70 * q, 20 - i * 5, "#ff5d73", math.sin(math.pi * q))
    vignette(c, .55)


def impact(c, t, d, A):
    """Slow-motion drop, burst, then her face."""
    hit, cut = .66, 1.44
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
            k = prog(t, -.14, hit)
            y = lerp(-60, y1 - 250, k ** 1.6)
            soft_shadow(c, 540, y1 + 40, 110 + 170 * k, 24 + 14 * k, .2 + .3 * k)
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
            for i in range(24):                                      # water crown
                an = math.pi * (i + .5) / 24
                w_ = prog(u, 0, .5)
                rr = 420 * ease_out(w_, 2)
                c.drawCircle(540 - math.cos(an) * rr, y1 + 60 - math.sin(an) * rr * .62 * (1.4 - w_) + 60 * w_ * w_, 11 * (1 - w_) + 1, P("#d8ecff", 1 - w_))
        c.restore()
        flash(c, .75 * bump(t, hit - .01, hit + .02, hit + .04, hit + .30), "#eaf2ff")
        vignette(c, .6)
    else:
        u = t - cut
        z = lerp(2.35, 2.72, smooth(prog(u, 0, d - cut)))
        baked(c, "imp_bg2", lambda q: city(q, 250, 800, 1.9), blur=9)
        with cam(c, 250, 846, z):
            with layer(c, cf=NIGHT):
                e = ekf(u, (0, SHOCK), (.40, mixe(SHOCK, HURT, .7)), (.95, CRY))
                hd = ss(u, .1, .5)
                j = person(c, "wife", pose(x=246, y=GY, s=SW, f=1, aF=(lerp(12, 26, hd), lerp(118, 46, hd)), aB=(14, 116), wet=1, lean=-2), e, t, seed=1)
            head_wet(c, j, t, 2)
        rain(c, t * .6, 1.1, .8, .12, 33)
        vignette(c, .66)


# ================================================================= 19. face to face
def street(c, t, cx, cy, z, w, h, o, um, extra=None):
    """Wet street in front of his company: wife without an umbrella, the couple under his."""
    city(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.3, .55, .12, 5, near=False)
        old_umbrella_down(c, 60, 1286, 1.0)

        def all_(k):
            o[0].draw(k, t, o[1])
            h[0].draw(k, t, h[1], **(h[2] if len(h) > 2 else {}))
            w[0].draw(k, t, w[1])
        mirror(c, GY + 4, .20, all_)
        with layer(c, cf=NIGHT):
            all_(c)
        spilled(c, t, 486, 1330)
        head_wet(c, w[0].j, t, 2)
        drips_from(c, w[0].j, t)
        umbrella_splash(c, *um.at, t)
        rain(c, t, 1.3, .85, .12, 9, clip=[umbrella_mask(*um.at)])
        splashes(c, t, 1240, 1520, 48, .6)
        city_glow(c, 1.1)
    vignette(c, .6)


UMB = Wd(773, 912)                                                   # his hand stays at this spot while he turns, so the umbrella does not swing


def the_three(t, um):
    w = Actor("wife", 346, f=1, e=CRY, wet=1)
    h = Actor("hub_rich", 716, f=-1, e=GUILT).hands(-2, -1, F=(10, 118)).hands(-2, -1, B=(-58, 2), bend=-1).hold("B", um)
    o = Actor("woman", 862, f=-1, e=ex(by=.6, mc=-.1, mw=.18), tilt=2).hands(-2, -1, F=(58, 78), B=BAG_HAND).hold("B", lambda k, x, y: handbag(k, x, y - 2, 1.0))
    return w, h, o


def confess(c, t, d, A):
    a = "s03"
    tt, tk = A.w(a, "Tapi"), A.w(a, "tak")
    push_ = smooth(prog(t, .1, d))
    z = lerp(1.40, 1.92, push_)
    dx, dy = drift(t, .9, 27)
    um = held(umbrella, s=1.32, ang=3, kind="lux")
    w, h, o = the_three(t, um)
    w.hands(-2, -1, F=(26, 36), B=(16, 114))
    h.feel(.15, GUILT).body(.3, .8, nod=.35).feel(tt, ex(mc=-.4, mw=.22, ba=.8, eye=.7, lid=.45, ly=.8, blush=.1)).body(tt, tt + .5, nod=.6).hands(tt - .2, tt + .3, F=(44, 70))
    o.feel(.9, ex(mc=.15, eye=.72, ba=-.25, mw=.22))
    look = ss(t, tk + .35, tk + .75)                                 # and his eyes go to the other one
    street(c, t, lerp(560, 706, push_) + dx, lerp(camy(1.40, 1300), 950, push_) + dy, z, (w, 0), (h, A.talk(a, t), dict(turn=lerp(.78, -.45, look))), (o, 0), um)


def answer(c, t, d, A):
    a = "i02"
    tm, tp, te = A.w(a, "Masa"), A.w(a, "tetap"), A.e(a)
    go = te + .72                                                    # he turns away
    push_ = smooth(prog(t, .1, tp + .6))
    pull = smooth(prog(t, te + .10, te + .95))
    z = lerp(lerp(2.24, 2.66, push_), 1.42, pull)
    dx, dy = drift(t, .7, 29)
    um = held(umbrella, s=1.32, ang=lerp(3, 10, ss(t, go, go + .4)), kind="lux")
    w, h, o = the_three(t, um)
    w.hands(-2, -1, F=(26, 40), B=(16, 114)).feel(0, ex(mc=-.35, mw=.28, ba=.95, well=1, eye=.95, tear=.6, blush=.5)).feel(tp - .1, ex(mc=.12, mw=.28, ba=1, well=1, eye=.95, tear=1, blush=.6))
    w.feel(te + .5, CRY).hands(go + .10, go + .55, F=(98, 22)).body(go + .1, go + .5, lean=5).hands(go + 1.0, go + 1.5, F=(16, 114)).body(go + 1.0, go + 1.5, nod=.5, lean=0)
    h.feel(te - .4, HURT).hands(te + .1, te + .5, F=(46, 74)).hands(te + .5, te + .8, F=(10, 118))
    o.feel(.5, ex(mc=.2, eye=.7, ba=-.3, mw=.22)).turn(go - .12, 1).walk(go + .10, go + 2.6, 1330)
    h.hands(-1.5, -1, B=UMB, bend=-1).turn(go, 1).hands(go + .1595, go + .1605, F=UMB).hands(go + .46, go + 1.0, F=(58, 6)).walk(go + .40, go + 2.9, 1180)
    street(c, t, lerp(lerp(384, 360, push_), 610, pull) + dx, lerp(lerp(948, 926, push_), camy(1.42, 1300), pull) + dy, z, (w, A.talk(a, t)), (h, 0), (o, 0), um)


# ================================================================= 20. left in the rain
def breakdown(c, t, d, A):
    a = "n17"
    to, tb = A.w(a, "payungi"), A.w(a, "biarkan")
    push_ = smooth(t / d)
    z = lerp(1.30, 1.72, push_)
    cx, cy = lerp(520, 450, push_), lerp(1000, 1040, push_)
    dx, dy = drift(t, .8, 31)
    city(c, cx + dx, cy + dy, z, t)
    flash(c, .30, "#0b1226")                                         # the shop lights go out for her
    with cam(c, cx + dx, cy + dy, z):
        rain(c, t, 1.5, .6, .12, 5, near=False)
        old_umbrella_down(c, 90, 1290, 1.0)
        e = ekf(t, (0, CRY), (to + .6, ex(happy=-1, mc=-.4, ba=1, tear=1, blush=.6)), (tb, CRY), (d, SOB))
        mirror(c, GY + 40, .16, lambda k: kneel(k, t, e=e))
        with layer(c, cf=NIGHT):
            contact(c, 440, 1.5, GY + 36, .4, 110)
            j = kneel(c, t, e=e)
        spilled(c, t, 664, 1322)
        head_wet(c, j, t, 2)
        drips_from(c, j, t)
        rain(c, t, 1.5, .95, .12, 9)
        splashes(c, t, 1240, 1520, 60, .7)
    k = bump(t, to - .55, to + .05, tb - .05, tb + .40)              # what she remembers: the night she covered him
    if k > 0:
        c.save()
        c.translate(540, 500 + 10 * math.sin(t * 1.4))
        s = lerp(.92, 1.0, k)
        c.scale(s, s)
        c.saveLayer(None, P(a=k))
        cc = skia.Path()
        cc.addCircle(0, 0, 268)
        c.drawCircle(0, 0, 276, P("#fff2d8", .9, blur=14))
        c.save()
        c.clipPath(cc, doAntiAlias=True)
        c.save()
        c.scale(.70, .70)
        c.translate(-606, -872)
        kampung(c, "night", 600, 900, 1.0, 0)
        glow(c, 600, 900, 620, "#ffd98a", .55)
        um, h, w = waiting(c, 5 + t, come=1.7, touch=2.6, she=WARM, he=WARM)
        rain(c, t, 1.0, .6, .12, 9, clip=[umbrella_mask(*um.at)])
        c.restore()
        c.drawCircle(0, 0, 268, P(shader=rad(0, 0, 268, [C("#fff2d8", 0), C("#fff2d8", 0), C("#fff2d8", .85)], [0, .66, 1])))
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

        def wf(cc):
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
            p = pose()
            if arr < 1:                                              # short quick steps, every foot stays where it lands
                D = 334 / SK
                legs, _ = stepping(Steps(D, 84), D * arr, D, 1)
                p.update(legs, hip=p["hip"] * legs["hip"])
            elif 0 < hug < 1:                                        # and small ones into her arms
                D = 62 / SK
                legs, _ = stepping(Steps(D, 42), D * hug, D, 1)
                p.update(legs, hip=p["hip"] * legs["hip"])
            p.update(x=gx, y=GY + 30, s=SK, f=-1, aF=(lerp(78, 66, hug), lerp(-34, -40, hug)), aB=(lerp(70, 60, hug), lerp(4, -4, hug)), wet=1, nod=lerp(.2, .1, hug), tilt=-8 * hug, lean=4 * hug)
            return person(cc, "girl_school", p, eg, t, seed=3, talk=A.talk(a, t), held_f=um)
        mirror(c, GY + 40, .16, lambda k: (wf(k), gl(k)))
        with layer(c, cf=NIGHT):
            contact(c, 440, 1.5, GY + 36, .4, 110)
            contact(c, gx, SK, GY + 32)
            j = wf(c)
            jg = gl(c)
            if hug > .25:                                            # her front arm, now in front of the girl
                with layer(c, ss(hug, .25, .55)):
                    arm_top(c, j, LOOKS["wife"])
        spilled(c, t, 664, 1322)
        umbrella_splash(c, *hold["p"], t)
        m = umbrella_mask(*hold["p"])
        if gx > 700:
            head_wet(c, j, t, 2)
        for i in range(3):                                           # her own little shoulder stays out in the rain, as her father's did once
            k = (t * 2.1 + i / 3) % 1
            c.drawCircle(jg.sh[0] + 20 + 10 * k, jg.sh[1] + 4 - 20 * math.sin(math.pi * k), 3.4 * (1 - k) + 1, P("#e6f4ff", .9 * (1 - k)))
        rain(c, t, 1.3, .9, .12, 9, clip=[m])
        splashes(c, t, 1240, 1520, 50, .6)
        glow(c, 540, 1000, 520, "#ffcf96", .20 * hug)
    vignette(c, .62)


# ================================================================= 21. after
def karma(c, t, d):
    """An endless table, everything he wanted, and nobody who looks at him."""
    z = lerp(2.15, 1.60, smooth(prog(t, -.3, d + .3)))
    cy = lerp(1086, 1050, smooth(t / d))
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


def chose_him(c, t, d):
    """The stage once more: the rich man's umbrella is empty, she stands under the mended one."""
    z = lerp(1.26, 1.36, smooth(t / d))
    lux, old = held(umbrella, s=1.22, ang=-3, kind="lux"), held(umbrella, s=1.24, ang=9, kind="old")
    with cam(c, lerp(536, 556, smooth(t / d)), camy(z, 1300), z):
        stage(c, [(XR, "#ffcf6a", .30, 170), (690, "#ffb070", 1.05, 235)])
        rich = Actor("tycoon", XR, f=1, e=ex(eye=.85, mc=-.05, mw=.22, ba=.45, ly=.4), nod=.3).hands(-2, -1, F=(78, 52), B=(20, -24)).hold("B", lux)
        man = Actor("hub_tired", 786, f=-1, e=WARM, wet=.8).hands(-2, -1, F=(60, 40), B=(8, 116))
        w = Actor("wife", 610, f=1, e=WARM).hands(-2, -1, F=(84, -12), B=(66, 70)).hold("F", old)
        with layer(c, .50):
            rich.draw(c, t)
        man.draw(c, t)
        w.draw(c, t)
        umbrella_splash(c, *lux.at, t, a=.4)
        umbrella_splash(c, *old.at, t, seed=4)
        stage_rain(c, t, lux.at, old.at)
        hk = prog(t, .35, .75)
        if hk > 0:
            heart(c, 700, 792 - 8 * math.sin(t * 3), 24 * back_out(hk, 2.2), "#ff5d73", 1, INK)
    vignette(c, .60)


def ending(c, t, d, A):
    tc = A.w("n18", "Suami", n=2) - .30
    k = ss(t, tc - .10, tc + .30)
    if k < 1:
        chose_him(c, t, tc)
    if k > 0:
        with layer(c, k):
            karma(c, t - tc, d - tc)


def together(c, t, end=0.0):
    """Mother and daughter, one umbrella, the rain is over. end 0..1 pulls back to make room for the closing words."""
    z = lerp(lerp(1.62, 1.42, smooth(prog(t, 0, 5))), 1.16, end)
    wx = 160 + 47 * t
    cx = wx + lerp(84, 66, smooth(prog(t, 0, 5)))
    cy = camy(z, lerp(1296, 1366, end))
    kampung(c, "dawn", cx, cy, z, t)
    with cam(c, cx, cy, z):
        dry = ss(t, 1.0, 3.4)
        for i in range(5):                                           # birds
            bx, by = 30 + i * 90 + t * 60, 600 + 40 * math.sin(i * 1.9) - t * 9
            f = 11 * math.sin(t * 9 + i)
            c.drawPath(spline([(bx - 20, by - f), (bx, by), (bx + 20, by - f)]), P("#6b5a5a", .8, 4.6))
        glow(c, 560, 1000, 900, "#ffe2a4", .16 + .10 * dry)
        hold = {}
        contact(c, wx, SW)
        contact(c, wx + 128, SK)
        lk = bump(t, 1.0, 1.5, 2.9, 3.4)
        q = walking(47 * t, 26, step=42)
        hh = (wx + 82, GY - 196)                                     # hand in hand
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


def endcard(c, t, d, A):
    together(c, t + 1.5, smooth(prog(t, -.2, 1.4)))
    k = ss(t, .0, .7)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, 860), [C("#24120a", .72 * k), C("#24120a", .50 * k), C("#24120a", 0)], [0, .58, 1])))
    end_words(c, t, d, ["Hargai dia yang setia", "waktu kita susah."], "Ujian mana lebih berat: susah atau senang?")
