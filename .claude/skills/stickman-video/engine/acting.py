"""Staging: how stickmen move and how a shot is put together. An episode's shots.py starts with  from acting import *

Two layers:
  * building blocks taken straight from the first film (reach, flip, ease_arms, couple, kneel ...)
  * Actor: say where a character goes, what the hands do and what they feel; the in-betweens are worked out so that
    nothing pops. Prefer Actor for new shots and drop down to person(c, look, pose(...)) for special moments."""
from rig import *
from props import *
from sets import *

GY = 1262                                   # ground line for feet
SW, SH, ST, SF, SG, SK = 1.10, 1.18, 1.20, 1.13, .50, .74   # wife, husband, tycoon, other woman, toddler, girl

# ---------------------------------------------------------------- light: colour filters for characters inside a mood
NIGHT = tint(.80, .87, 1.04, sat=.92)
RAINY = tint(.90, .94, 1.0, sat=.94)
WARMT = tint(1.03, .99, .92)
COLDT = tint(.90, .95, 1.06, sat=.86)
DUSKT = tint(1.03, .95, .90)


# ---------------------------------------------------------------- camera
def camy(z, feet=1290):
    """Camera height that puts the feet at the usual line for zoom z."""
    return GY - (feet - 960) / z


def drift(t, k=1.0, seed=0):
    """Tiny hand-held camera movement (dx, dy)."""
    return 5 * k * noise1(t * .35, seed), 4 * k * noise1(t * .3 + 9, seed + 1)


def push(t, d, x, z=(1.5, 1.6), feet=1290, shake=.6, seed=0):
    """Slow camera move over the whole shot, with a breath of handheld drift -> (cx, cy, zoom). Each of x, z and feet
    (screen height of the ground line) is one number or (start, end)."""
    v = lambda q: lerp(q[0], q[1], smooth(t / d)) if isinstance(q, tuple) else q
    dx, dy = drift(t, shake, seed)
    return v(x) + dx, camy(v(z), v(feet)) + dy, v(z)


# ---------------------------------------------------------------- movement helpers
def face_push(t, d, x, s=1.1, z=(2.8, 3.1), y=830, seed=0):
    """Close-up, head and shoulders: like push, but the face of a standing person of size s (LOOKS[look]["size"]) stays at height y
    of the screen and is equally large for everybody, children too."""
    z = tuple(q * 1.1 / s for q in z) if isinstance(z, tuple) else z * 1.1 / s
    cx, _, z = push(t, d, x, z, shake=.5, seed=seed)
    return cx, GY - s * (LEG + TORSO + NECK + R) + (960 - y) / z, z


def flip(t, t0, a, b, dur=.32, m=.78):
    """Turn around: returns dict(f, turn) going from facing a to facing b."""
    tr = lerp(a * m, b * m, ss(t, t0, t0 + dur))
    return dict(turn=tr, f=a if tr * a > 0 else b)


def reach(p, side, xy, k):
    """Blend one arm of pose p (side "F"/"B") from its own hand offset to the world point xy."""
    q = dict(p)
    if q["seat"]:                        # same hip height person() uses when seated
        q["hip"] = .10 if q["seat"] == "simpuh" else .07
    root = getattr(solve(q), "s" + side)
    a, f, s = p["a" + side], p["f"], p["s"]
    p["a" + side] = (lerp(a[0], (xy[0] - root[0]) / (f * s), k), lerp(a[1], (xy[1] - root[1]) / s, k))
    return p


def ease_arms(p, k, aF=None, aB=None):
    """Blend the swinging arms of a walk into a standing pose (no jump on the last step)."""
    for n, v in (("aF", aF), ("aB", aB)):
        if v is not None:
            p[n] = (lerp(p[n][0], v[0], k), lerp(p[n][1], v[1], k))
    return p


def sit(x, y, s, f, **k):
    """Seated on a bench whose top is ~92 px above the ground."""
    d = dict(x=x, y=y, s=s, f=f, hip=.47, lF=(58, 0), lB=(38, 0))
    d.update(k)
    return pose(**d)


def arm_back_top(cc, j):
    """Back hand passing in front of the body (used for the bangle)."""
    limb(cc, seg(j.sB, j.eB, .8), j.eB, j.hB, j.s)
    hand_draw(cc, j.hB, j.s)


BAG_HAND = (-36, 108)                    # far hand, trailing behind her, so the bag and both hands are always visible


def bag_in_hand(k, j):
    """Hook: a handbag in the far hand."""
    handbag(k, j.hB[0], j.hB[1], .94)


# ---------------------------------------------------------------- picture tricks
def contact(c, x, s=1.0, y=GY, a=.30, w=74):
    """Shadow under the feet (Actor draws it itself)."""
    soft_shadow(c, x, y + 2, w * s, 15 * s, a)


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


def bubble_who(c, x, y, r, k, who, t):
    """Thought bubble (k 0..1) with one whole person in it, head to feet whatever their size. who = an Actor at x = 0."""
    h = who.s * (LEG + TORSO + NECK + 2 * R) + 30             # 30: hair or hat
    s = 1.8 * r / h

    def picture(q):
        q.scale(s, s)
        q.translate(0, h / 2 - GY)
        who.draw(q, t)
    bubble_pic(c, x, y, r, k, picture)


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


def strip(c, y, h, k, side, fn):
    """A comic strip that shows a normal scene: fn(c) draws set, cam and characters as if they had the whole screen, and the middle
    of the screen comes to the middle of the strip. For two places at the same time (a phone call), one above the other."""
    def inside(q, w, hh):
        q.translate((w - W) / 2, (hh - H) / 2)
        fn(q)
    panel(c, y, h, k, side, inside)


def label(c, s, t, a0=.15, a1=2.6, y=318):
    """Place or time in a dark pill near the top, e.g. '5 TAHUN LALU'."""
    a = bump(t, a0, a0 + .35, a1, a1 + .4)
    if a > 0:
        f = font("Poppins-Bold", 44)
        w = f.measureText(s) + 4 * (len(s) - 1) + 76
        c.drawRoundRect(skia.Rect.MakeXYWH(540 - w / 2, y - 53, w, 78), 39, 39, P("#0d1222", .62 * a))
        text(c, s, 540, y, f, "#ffe2a0", a, track=4)


def flash(c, a, col="#ffffff"):
    """Colour over the whole picture: flash(c, bump(...))."""
    if a > .003:
        full(c, col, a)


# ---------------------------------------------------------------- title and closing words: the same in every film
def title_words(c, t, rows, sub=None, y=1322, t0=.55, hot="#ff6a63"):
    """The film's title popping in row by row, the last row large and in colour, y = its base line. sub: one quiet sentence below."""
    place, base = [], y
    for i, w in reversed(list(enumerate(rows))):
        big = 168 if i == len(rows) - 1 else 132
        sz = big * min(1, 950 / (font("Baloo2-ExtraBold", big).measureText(w) + 6 * len(w)))
        place.append((i, w, base, sz))
        base -= sz * .79
    for i, w, base, sz in place:
        k = prog(t, t0 + i * .16, t0 + .4 + i * .16)
        if k > 0:
            c.save()
            c.translate(540, base - 40)
            c.scale(back_out(k, 1.9), back_out(k, 1.9))
            text(c, w, 0, 40, font("Baloo2-ExtraBold", sz), hot if i == len(rows) - 1 else "#ffffff", 1, stroke="#0c1326", sw=22, shadow=14, track=6)
            c.restore()
    if sub:
        text(c, sub, 540, y + 90, font("Poppins-SemiBold", 40), "#dbe7ff", ss(t, t0 + .5, t0 + .85), shadow=8)


def end_words(c, t, d, rows, ask=None, col="#24120a", out=.7):
    """Closing words over the last picture of a shot of length d: the message in one or two short rows (white, then gold), then a
    question in a pill (ask) that invites comments. The picture goes dark during the last `out` seconds."""
    k = ss(t, .0, .8)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, 860), [C(col, .72 * k), C(col, .50 * k), C(col, 0)], [0, .58, 1])))
    for i, s in enumerate(rows):
        a = ss(t, .45 + i * .30, .90 + i * .30)
        sz = 88 * min(1, 960 / font("Baloo2-ExtraBold", 88).measureText(s))
        text(c, s, 540, 376 + 104 * i + 18 * (1 - a), font("Baloo2-ExtraBold", sz), "#ffffff" if i == 0 else "#ffd766", a, stroke=col, sw=13, shadow=12)
    a = ss(t, 1.5, 1.95)
    if ask and a > 0:
        f, y = font("Poppins-SemiBold", 38), 1110 if AD else 1430
        w = f.measureText(ask) + 80
        c.drawRoundRect(skia.Rect.MakeXYWH(540 - w / 2, y, w, 84), 42, 42, P("#ffffff", .94 * a))
        text(c, ask, 540, y + 55, f, "#8c2430", a)
    if out:
        flash(c, ss(t, d - out, d - .05), "#000000")


# ---------------------------------------------------------------- set pieces from the first film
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


def rich_umbrella(c, t, ext, talk=0.0, e=SMUG, op=1.0, hold=None, x=672):
    """The rich man holding his black umbrella out over her."""
    def um(cc, j):
        p = (j.hF[0], j.hF[1], 1.3, lerp(2, -13, ext))
        if hold is not None:
            hold["l"] = p
        umbrella(cc, *p, "lux", op=max(.03, op))
    return person(c, "tycoon", pose(x=x, y=GY, s=ST, f=-1, lean=6 * ext, aF=(lerp(82, 96, ext), lerp(6, -22, ext)), aB=(16, 118)), e, t, seed=5, talk=talk, held_f=um)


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


def kneel(cc, t, x=430, look=0.0, e=CRY, hands=1.0, cover=0.0):
    """The wife on her knees, crying."""
    sob = 3 * abs(math.sin(t * 5.4))
    return person(cc, "wife", pose(x=x, y=GY + 34, s=1.22, f=1, seat="simpuh", lean=lerp(12, 2, look) + sob * .6 * (1 - look), nod=lerp(1.0, -.55, look), tilt=lerp(7, -4, look), wet=1,
                                   aF=(lerp(34, 40, cover), lerp(92, 66, cover)), aB=(lerp(56, 52, cover), lerp(86, 60, cover))), e, t, seed=1)


# ---------------------------------------------------------------- Actor
# ---------------------------------------------------------------- lying in bed, riding a motorbike
def bed(c, t, look, x=470, y=GY + 24, e=SLEEP, talk=0.0, hospital=True, cover=.62, hand=True, sheet="#ffffff", rug="#8fc3dc", **k):
    """Somebody in bed, head to the left, under a blanket. (x, y) = middle of the bed and the floor under it; the mattress is 116 px
    high for a hospital bed and 46 px for a mattress on the floor. The near hand lies on the blanket and its place is returned:
    a visitor holds it with hands(..., F=Wd(*place)). k: hooks of rig.person (over= for a bandage)."""
    s = LOOKS[look]["size"]
    top = y - (116 if hospital else 46)
    w = 640
    x0 = x - w / 2
    if hospital:
        for sx in (48, w - 48):
            c.drawLine(x0 + sx, top + 30, x0 + sx, y - 8, P(INK, 1, 20))
            c.drawLine(x0 + sx, top + 30, x0 + sx, y - 8, P("#c3ccd6", 1, 11))
            c.drawCircle(x0 + sx, y - 7, 11, P(INK))
        c.drawLine(x0 + 20, y - 46, x0 + w - 20, y - 46, P(INK, 1, 17))
        c.drawLine(x0 + 20, y - 46, x0 + w - 20, y - 46, P("#c3ccd6", 1, 9))
        for sx, h in ((-8, 150), (w - 10, 96)):
            r = skia.Rect.MakeXYWH(x0 + sx, top - h + 42, 18, h)
            c.drawRoundRect(r, 8, 8, P("#dfe6ec"))
            c.drawRoundRect(r, 8, 8, P(INK, 1, 5))
    r = skia.Rect.MakeXYWH(x0, top, w, 46)
    c.drawRoundRect(r, 16, 16, P(sheet))
    c.drawRoundRect(r, 16, 16, P(INK, 1, 6))
    r = skia.Rect.MakeXYWH(x0 + 12, top - 42, 170, 52)
    c.drawRoundRect(r, 22, 22, P("#ffffff"))
    c.drawRoundRect(r, 22, 22, P(INK, 1, 5.4))
    feet, back = x0 + 104 + s * (LEG + TORSO + NECK + R * .93), top - 56 * s / 1.12
    p = pose(x=0, y=0, s=s, f=1, turn=.30, breathe=.6, aF=(32, 110) if hand else (10, 118), aB=(4, 118))
    c.save()
    c.translate(feet, back)
    c.rotate(-90)
    j = person(c, look, p, e, t, LOOKS[look]["seed"], talk, **k)
    c.restore()
    a, b = feet - s * (LEG + TORSO * cover), feet + 6                        # blanket from the chest to the toes
    q, rise = skia.Path(), 3 * math.sin(t * 1.7)
    q.moveTo(a, top + 6)
    q.cubicTo(a - 10, top - 40, a - 2, back - 38 * s, a + 26, back - 40 * s - rise)
    q.cubicTo(a + 110, back - 46 * s - rise, b - 120, back - 34 * s, b - 30, back - 34 * s)
    q.cubicTo(b + 4, back - 32 * s, b + 6, top - 20, b + 2, top + 6)
    q.close()
    c.drawPath(q, P(shader=lin((0, back - 44 * s), (0, top + 6), [shade(rug, .12), rug, shade(rug, -.16)])))
    c.drawPath(q, P(INK, 1, 5.4))
    c.drawPath(spline([(a + 8, top - 6), (a + 4, back - 10), (a + 30, back - 37 * s - rise)]), P("#ffffff", .9, 9))
    for u in (.42, .70):
        xx = lerp(a, b, u)
        c.drawPath(quad((xx, back - 34 * s), (xx - 16, back + 6), (xx + 6, top - 4)), P(shade(rug, -.3), .55, 5))
    if hand:                                                                 # the same arm once more, now on top of the blanket
        c.save()
        c.translate(feet, back)
        c.rotate(-90)
        arm(c, j.sF, j.eF, j.hF, s, LOOKS[look], True)
        c.restore()
    return feet + j.hF[1], back - j.hF[0]


def ride(c, t, look, x, f=1, y=GY + 20, e=NEUTRAL, behind=None, e2=SMILE, speed=0.0, lights=0.0, col="#c5333c", talk=0.0, talk2=0.0, k=1.12, basket=True):
    """Somebody on a small motorbike, and somebody behind holding on (behind = look). x = middle of the bike, speed in px per second
    (wheels and bumps follow it). Move x yourself: x = 1300 - 260 * t."""
    y = y + (1.5 * math.sin(t * 23) if speed else 0)
    at = lambda q, dx=0, dy=0: Wd(x + (q[0] + dx) * f * k, y + (q[1] + dy) * k)
    motor(c, x, y, k, f, t * speed / (45 * k), lights, col, basket)

    def on(who, dx, arms, ee, tk, lean, legs):
        s = LOOKS[who]["size"]
        q = pose(x=x + (SEAT[0] + dx) * f * k, y=y, s=s, f=f, hip=clamp((-SEAT[1] * k - 6 * s) / (LEG * s), .2, .99), lean=lean, ride=True, **arms(s), **legs(s))
        return person(c, who, q, ee, t, LOOKS[who]["seed"], tk)
    peg = lambda dx, px: lambda s: dict(lF=((PEG[0] + px - SEAT[0] - dx) * k / s, (PEG[1] * k + 6 * s) / s), lB=((PEG[0] + px + 12 - SEAT[0] - dx) * k / s, (PEG[1] * k + 6 * s) / s))
    if behind:
        small = LOOKS[behind]["size"] < .9
        on(behind, -62, lambda s: dict(aF=at(SEAT, 6, -46 if small else -62), aB=at(SEAT, 22, -40 if small else -56)), e2, talk2, 4, peg(-62, -62))
    return on(look, 0, lambda s: dict(aF=at(GRIP), aB=at(GRIP, 6, 2)), e, talk, 7, peg(0, 0))


REST = dict(F=(6, 122), B=(-4, 122))     # hanging hands, measured from the shoulder
EAR = (-22, -56)                         # near hand holding a phone to the ear: hands(t0, t1, F=EAR); the face stays free
STAGE = None                             # sound cues listen here to learn who walks when (see audio/foley.py)


def glide(u, r):
    """0..1 with a soft start and stop (the first and last share r of the time) and a constant speed between."""
    r = min(.5, max(1e-3, r))
    u = clamp(u)
    if u < r:
        return u * u / (2 * r * (1 - r))
    if u > 1 - r:
        return 1 - (1 - u) ** 2 / (2 * r * (1 - r))
    return (u - r / 2) / (1 - r)


class Steps:
    """Every footprint of a walk of length D, planned before it starts: from the normal stand (feet 12 px before and behind
    the body) to the normal stand at the other end. The standing foot never moves on the ground."""

    def __init__(self, D, stride):
        n = max(2, round(D / stride) + 1)
        st = (D - 24) / (n - 1) if n % 2 == 0 else D / (n - 1)
        land = [12 + i * st for i in range(n)] + [D + 12 if n % 2 == 0 else D - 12]
        self.at = [0.0] + [12 + (i - .5) * st for i in range(1, n)] + [D]       # body position at which each step ends
        self.n, self.reach = n, .5 * abs(st)
        self.swing = [(self.at[i], self.at[i + 1], -12 if i == 0 else land[i - 1] if i > 1 else 12, land[i + 1]) for i in range(n)]
        self.lands = [a + .92 * (b - a) for a, b, _, _ in self.swing]

    def feet(self, d):
        """Body has moved d -> [(offset from body, lift, toe pitch)] for the foot that starts, and the other one."""
        out = [(-12, 0, 0), (12, 0, 0)]
        for i, (a, b, p, q) in enumerate(self.swing):
            if d <= a:
                break
            u = clamp(((d - a) / max(1e-6, b - a) - .08) / .84)
            h = 20 * min(1, abs(q - p) / 88)
            out[i % 2] = (lerp(p, q, smooth(u)), -h * math.sin(math.pi * u) ** .9, 26 * math.sin(math.pi * u) * (1 - 1.6 * u))
        return [(x - d, y, r) for x, y, r in out]


def stepping(plan, d, D, way):
    """Legs of a body that has moved d of D along a plan of Steps; way = 1 forwards, -1 backwards.
    -> (pose keys lF, lB, fp, hip), how much of a walk it is (0 while starting and stopping)."""
    one, two = plan.feet(d)
    near = min(abs(q[0]) for q in (one, two) if q[1] > -.01)                           # hips ride over the planted foot, low enough to reach it
    top, low = (math.sqrt((LEG - 1.5) ** 2 - (q + 6) ** 2) / LEG for q in (near, max(near, plan.reach)))
    k = smooth(d / 30) * smooth((D - d) / 30)
    F, B = (two, one) if way > 0 else (one, two)
    return dict(lF=(F[0] * way, F[1]), lB=(B[0] * way, B[1]), fp=(F[2] * way, B[2] * way), hip=lerp(1, low + .5 * (top - low), k)), k


def swing_to(a, b, u):
    """Hand on its way from a to b (offsets from the shoulder). Real hands travel in an arc round the shoulder, in front of the
    body; a straight line would pass through it."""
    if u <= 0 or u >= 1:
        return b if u >= 1 else a
    r = lerp(math.hypot(*a), math.hypot(*b), u)
    w = lerp(math.atan2(a[1], a[0]), math.atan2(b[1], b[0]), u)
    return r * math.cos(w), r * math.sin(w)


def elbow_over(a, b, sa, sb, u):
    """Hand on its way between two targets where the elbow points to different sides (ear -> chest): both joints turn, so the hand
    passes the shoulder like a real one and never the face. -> hand (offset from the shoulder), side of the elbow."""
    if u <= 0 or u >= 1:
        return (b, sb) if u >= 1 else (a, sa)

    def joints(h, side):
        e, q = ik((0, 0), h, UARM, FARM, side)
        return math.atan2(e[1], e[0]), math.atan2(q[1] - e[1], q[0] - e[0])
    w, v = (p + u * ((q - p + math.pi) % (2 * math.pi) - math.pi) for p, q in zip(joints(a, sa), joints(b, sb)))
    e = UARM * math.cos(w), UARM * math.sin(w)
    h = e[0] + FARM * math.cos(v), e[1] + FARM * math.sin(v)
    return h, min((1, -1), key=lambda q: math.dist(ik((0, 0), h, UARM, FARM, q)[0], e))


class Actor:
    """One character inside one shot.

        son = (Actor("hub_rich", 1180, f=-1)
               .walk(.3, 2.1, 640)               # walks to x = 640 between .3 s and 2.1 s, turning first if it is behind
               .hands(2.3, 2.7, F=(84, 40))      # near hand to 84 px ahead of its shoulder and 40 px below it
               .feel(2.4, SAD)                   # the face changes from 2.4 s
               .body(2.4, 2.9, nod=.4, lean=4))
        son.draw(c, t, talk=A.talk("s01", t))

    F is the hand near the viewer and B the far one, seen from the way the character faces at that moment. An arm keeps its
    target, and what it holds, through walks and turns. Give the events in order of time. Sizes are at scale 1."""

    def __init__(self, look, x, f=1, y=GY, s=None, e=NEUTRAL, seed=None, **posture):
        L = LOOKS[look]
        if L.get("stoop"):                                   # old people stand a little bent
            posture = dict(posture, lean=posture.get("lean", 0) + L["stoop"])
        self.look, self.x, self.f, self.y, self.e, self.base = look, x, f, y, e, posture
        self.s, self.seed = s or L["size"], L["seed"] if seed is None else seed
        self._walks, self._turns, self._mood, self._post = [], [], [], []
        self._arms, self._hold = dict(R=[], L=[]), dict(R=[], L=[])
        self.j = None

    # ---- what happens
    def turn(self, t0, f, dur=.32):
        """Turn round to face f (-1 left, 1 right); the head leads through the front."""
        a = self._facing(t0)[0]
        if a != f:
            self._turns.append((t0, dur, a, f))
        return self

    def walk(self, t0, t1, x, swing=24, turn=True):
        """Walk to x. Stride follows the speed, feet stay planted, the last step closes into a normal stand.
        turn=False steps backwards or sideways without turning round."""
        a = self._walks[-1][3] if self._walks else self.x
        if abs(x - a) < 1:
            return self
        way = 1 if x > a else -1
        if turn:
            self.turn(t0 - .16, way)
        f = self._facing(t0 + .2)[0]
        D, T = abs(x - a) / self.s, t1 - t0
        stride = clamp(D / T / 1.9, 34, 100 if "pants" in LOOKS[self.look] else 76)      # skirts allow shorter steps
        self._walks.append((t0, t1, a, x, Steps(D, stride), swing * min(1, D / 60), way * f))
        return self

    def hands(self, t0, t1, F=None, B=None, bend=None):
        """Move one or both hands between t0 and t1. A target is (ahead, down) from the shoulder, Wd(x, y) for a fixed
        point in the scene, a function of time returning one of these, or "rest". The elbow points where a real one would: down and
        back, and for a hand at the ear (behind the shoulder and above it) out to the back. bend=1 or -1 decides it by hand."""
        f = self._facing(t1)[0]
        for side, q in (("F", F), ("B", B)):
            if q is not None:
                k = "R" if (side == "F") == (f > 0) else "L"
                up = isinstance(q, tuple) and not isinstance(q, World) and q[0] < 0 and q[1] < -20
                self._arms[k].append((t0, t1, q, bend or (-1 if up else 1)))
        return self

    def rest(self, t0, t1):
        """Let both hands sink back to the sides (they swing again when walking)."""
        return self.hands(t0, t1, "rest", "rest")

    def hold(self, side, fn, t0=-1e9, t1=1e9, where=None):
        """Put a prop into hand F or B: fn(canvas, x, y) draws it at the hand. It is drawn behind the body for B, in front for
        F; where="mid" or "over" changes that. The hand still needs hands(...) to lift it."""
        f = self._facing(max(t0, 0))[0]
        self._hold["R" if (side == "F") == (f > 0) else "L"].append((t0, t1, fn, where))
        return self

    def feel(self, t0, e, dur=.4):
        """Change the expression from t0."""
        self._mood.append((t0, e, dur))
        return self

    def body(self, t0, t1, **k):
        """Change posture between t0 and t1: lean, nod, tilt (degrees / head pitch -1..1), hip (1 standing .. .5 crouched) ..."""
        self._post.append((t0, t1, k))
        return self

    def sit(self, t0, t1, down=True):
        """Sit down on something about 92 px high (a bench, a step of the stairs) or, with down=False, stand up again."""
        m = (t0 + t1) / 2
        base = self.base.get("lean", 0)
        self.body(t0, m, lean=base + (16 if down else 22)).body(m, t1, lean=base)
        return self.body(t0, t1, hip=.47, lF=(58, 0), lB=(38, 0)) if down else self.body(t0, t1, hip=1.0, lF=(12, 0), lB=(-12, 0))

    # ---- where things are at time t
    def _facing(self, t):
        f, turn, mix = self.f, None, None
        for t0, dur, a, b in self._turns:
            if t >= t0 + dur:
                f = b
            elif t > t0:
                q = flip(t, t0, a, b, dur)
                f, turn, mix = q["f"], q["turn"], (a, b, ss(t, t0, t0 + dur))
        return f, turn, mix

    def _gait(self, t):
        x = self.x
        for t0, t1, a, b, plan, swing, way in self._walks:
            if t >= t1:
                x = b
            elif t > t0:
                D = abs(b - a) / self.s
                u = glide((t - t0) / (t1 - t0), .32 / (t1 - t0))
                g, k = stepping(plan, u * D, D, way)
                sw = clamp((g["lF"][0] - g["lB"][0]) / max(24, 2 * plan.reach), -1, 1)
                return lerp(a, b, u), (g, k, math.radians(swing * sw), way)
        return x, None

    def pose_at(self, t, **over):
        """The full pose; keyword arguments (lean, nod, tilt, hipx ...) replace single values."""
        s, (f, turn, mix) = self.s, self._facing(t)
        x, gait = self._gait(t)
        q = dict(self.base)
        for t0, t1, ch in self._post:
            if t > t0:
                w = ss(t, t0, t1)
                for n, v in ch.items():
                    o = q.get(n, D0[n])
                    q[n] = tuple(lerp(i, k, w) for i, k in zip(o, v)) if isinstance(v, tuple) else lerp(o, v, w)
        rest = dict(REST)
        if gait:
            g, k, a, way = gait
            q.update(lF=g["lF"], lB=g["lB"], fp=g["fp"], hip=q.get("hip", 1.0) * g["hip"], lean=q.get("lean", 0) + 3 * way * k)
            rest = dict(F=(lerp(6, -math.sin(a) * 118 + 8, k), lerp(122, math.cos(a) * 116, k)),
                        B=(lerp(-4, math.sin(a) * 118 + 2, k), lerp(122, math.cos(a) * 116, k)))
        q.update(over)
        p = pose(x=x, y=self.y, s=s, f=f, **q)
        if turn is not None and "turn" not in over:
            p["turn"] = turn
        f0, f1, u = mix or (f, f, 0)
        side = lambda k, ff: "F" if (k == "R") == (ff > 0) else "B"
        at, bend = {}, {}
        for ff in {f0, f1}:                                  # the same arm seen from both directions: turns stay continuous
            z = dict(p, f=ff)
            if z["seat"]:
                z["hip"] = .10 if z["seat"] == "simpuh" else .07
            j = solve(z)
            for k in "RL":
                root = j.sF if side(k, ff) == "F" else j.sB
                rel = lambda v: ((v[0] - root[0]) * ff / s, (v[1] - root[1]) / s) if isinstance(v, World) else v
                h, bend[k] = rest[side(k, ff)], 1
                base = h
                for t0, t1, goal, way in self._arms[k]:
                    if t > t0:
                        goal = goal(t) if callable(goal) else goal
                        goal = base if isinstance(goal, str) else rel(goal)
                        if way != bend[k]:
                            h, bend[k] = elbow_over(h, goal, bend[k], way, ss(t, t0, t1))
                        else:
                            h = swing_to(h, goal, ss(t, t0, t1))
                if mix:                                      # a raised hand comes down to the chest in the middle of a turn
                    h = (h[0], h[1] + math.sin(math.pi * u) * max(0, (40 if self._hold[k] else 84) - h[1]))
                at[ff, k] = (root[0] + h[0] * ff * s, root[1] + h[1] * s)
        for k in "RL":
            if "a" + side(k, f) not in over:
                p["a" + side(k, f)] = Wd(lerp(at[f0, k][0], at[f1, k][0], u), lerp(at[f0, k][1], at[f1, k][1], u))
            # the elbow swings through the viewer's direction while turning, instead of flipping over
            p["b" + side(k, f)] = bend[k] * lerp(f0, f1, u) * f
        return p

    def face_at(self, t):
        e = self.e
        for t0, goal, dur in self._mood:
            if t > t0:
                e = mixe(e, goal, ss(t, t0, t0 + dur))
        return e

    def footfalls(self):
        """[(time, x)] of every step, so that footsteps are heard exactly when a foot lands."""
        out = []
        for t0, t1, a, b, plan, *_ in self._walks:
            r, D = .32 / (t1 - t0), abs(b - a) / self.s
            for d in plan.lands:
                lo, hi = 0.0, 1.0
                for _ in range(24):
                    q = (lo + hi) / 2
                    lo, hi = (q, hi) if glide(q, r) < d / D else (lo, q)
                out.append((t0 + lo * (t1 - t0), lerp(a, b, d / D)))
        return out

    # ---- drawing
    def draw(self, c, t, talk=0.0, shadow=.30, p=None, e=None, **k):
        """Draw the character with its shadow -> joints (hF, hB, head, sh ...). Extra keywords: single pose values, or the
        hooks of rig.person (held_f, held_b, mid, over, under)."""
        if STAGE is not None:
            self.m = c.getTotalMatrix()
            STAGE.append(self)
        if p is None:
            p = self.pose_at(t, **{n: k.pop(n) for n in list(k) if n in D0})
        if shadow:
            contact(c, p["x"], self.s, self.y, shadow, 110 if p["seat"] else 74)
        for arm in "RL":
            near = (arm == "R") == (p["f"] > 0)
            for t0, t1, fn, where in self._hold[arm]:
                if t0 <= t < t1:
                    hook = where or ("held_f" if near else "held_b")
                    k[hook] = (lambda cc, j, fn=fn, near=near: fn(cc, *(j.hF if near else j.hB)))
        self.j = person(c, self.look, p, e or self.face_at(t), t, self.seed, talk, **k)
        return self.j


def hug(c, t, t0, a, b, dur=.65, talk_a=0.0, talk_b=0.0):
    """Two Actors standing face to face embrace from t0; b rests the head on a. Each takes one or two small steps closer. Nobody
    grows a third arm: a's own near arm is drawn once more on top of b, so that it lies across b's back. Returns both sets of joints."""
    k = ss(t, t0, t0 + dur)
    pa, pb = a.pose_at(t), b.pose_at(t)
    mid, gap = (pa["x"] + pb["x"]) / 2, 116 * (a.s + b.s) / 2
    way = 1 if pa["x"] > pb["x"] else -1                      # a stands on this side
    for p, q, sd in ((pa, a, way), (pb, b, -way)):
        to = mid + sd * gap / 2
        nx, D = lerp(p["x"], to, k), abs(to - p["x"]) / q.s
        if D > 4 and 0 < k < 1 and not p["seat"]:
            legs, _ = stepping(Steps(D, min(D, 80)), k * D, D, p["f"] if to > p["x"] else -p["f"])
            p.update(legs, hip=p["hip"] * legs["hip"])
        for n in ("aF", "aB"):
            p[n] = (p[n][0] + nx - p["x"], p[n][1])
        p.update(x=nx, lean=p["lean"] + 5 * k, nod=lerp(p["nod"], .3, k), tilt=p["tilt"] + (5 if q is a else 8) * way * k)
    ya, yb = a.y - 6, b.y - 6
    goal = {("a", "aF"): (pb["x"] - 14 * way * b.s, yb - 232 * b.s), ("a", "aB"): (pb["x"] - 4 * way * b.s, yb - 190 * b.s),
            ("b", "aF"): (pa["x"] - 34 * way * a.s, ya - 222 * a.s), ("b", "aB"): (pa["x"] - 28 * way * a.s, ya - 262 * a.s)}
    for who, p in (("a", pa), ("b", pb)):
        j = solve(p)
        for n in ("aF", "aB"):
            g, root = goal[who, n], getattr(j, "s" + n[1])
            x, y = lerp(p[n][0], g[0], k) - root[0], lerp(p[n][1], g[1], k) - root[1]
            m = min(1, (UARM + FARM) * .97 * p["s"] / max(1, math.hypot(x, y)))          # still walking up: arms open, not stretched
            p[n] = Wd(root[0] + x * m, root[1] + y * m)
    ja = a.draw(c, t, talk_a, p=pa)
    jb = b.draw(c, t, talk_b, p=pb)
    if k > .25:
        with layer(c, ss(k, .25, .55)):
            arm(c, ja.sF, ja.eF, ja.hF, a.s, LOOKS[a.look], True)
    return ja, jb


def held(fn, dx=0.0, dy=0.0, **k):
    """Turn a prop function prop(c, x, y, s=..., ang=...) into something Actor.hold understands. .at remembers where it was
    drawn: held umbrellas give their dry area with umbrella_mask(*u.at)."""
    def draw_it(c, x, y):
        draw_it.at = (x + dx, y + dy, k.get("s", 1.0), k.get("ang", 0.0))
        fn(c, x + dx, y + dy, **k)
    draw_it.at = None
    return draw_it
