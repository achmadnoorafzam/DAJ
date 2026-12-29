"""Choreography of the sequel. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement).

   Umbrella against roof: he promises to hold an umbrella over her (golden, large, new) -> it becomes a roof with bars and a lock ->
   in the end the child opens the old mended one, indoors, because that is where they need it.
   Light against dark: outside he wears cream, at home he wears black."""
import importlib.util
import os
import rig
from acting import *

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "satu_payung_2", "shots.py")
_s = importlib.util.spec_from_file_location("filem_lama", _f)
before = importlib.util.module_from_spec(_s)                         # the film before this one: its scenes come back as memories
_s.loader.exec_module(before)
folded, tied, big_hand, ring, kuih_table = before.folded, before.tied, before.big_hand, before.ring, before.kuih_table

KIND = ex(eye=.9, mc=.45, mw=.30, ba=.18, blush=.25)                 # the new man outside: warm, playful
CHARM = ex(eye=.92, mc=.62, mw=.34, smirk=.35, ba=.05, by=.12, blush=.2)
FLUSTER = ex(by=.32, ba=.35, mc=.16, mw=.2, blush=1, eye=1.05)
SHY = ex(happy=.55, by=.2, ba=.3, mc=.4, mw=.24, blush=1, ly=.7)
MOVED = ex(mc=.35, ba=.65, well=1, eye=.95, blush=.65)
WORRY = ex(mc=-.32, mw=.22, ba=.75, by=.3, eye=1.05, blush=.3)
FEAR = ex(eye=1.28, by=.75, ba=.85, mc=-.45, mw=.2, blush=.15, well=.8)
ANGRY = ex(eye=.86, lid=-.62, ba=-1.0, by=-.15, mc=-.55, mw=.34, blush=0)
RAGE = ex(eye=1.0, lid=-.70, ba=-1.25, by=-.05, mc=-.75, mw=.38, mo=.30, blush=.3)
EMPTY = ex(eye=.8, lid=.4, ba=.55, mc=-.28, mw=.22, blush=.1, ly=.35)


# ================================================================= the cast of this story
LOOKS["bos"] = dict(size=1.19, seed=12, hair="slick", top="suit", col="#efe5cf", tie="#dbe8f4", shirt="#dbe8f4", pants="#3a4358", shoe="#7b4a2b", beard="#1d1b20")
LOOKS["bos_rumah"] = dict(LOOKS["bos"], top="tee", col="#3b3f52", collar="#565b72", pants="#262936", roll=False, shoe="#15151b")
LOOKS["bos_nikah"] = dict(LOOKS["bos"], hair="short", haircol="#1d1b20", cap="songkok", capcol="#23212b", top="tee", col="#f7edd6", collar="#d9ac45", pants="#f7edd6", roll=False,
                          shoe="#2b2320")
LOOKS["pengantin"] = dict(LOOKS["wife"], tudung="#f9cfd3", col="#fbf0da", col2="#fffaf0", dots="#dcb04a", shoe="#d9ac45", crown=True)
LOOKS["wife_rumah"] = dict(LOOKS["wife"], tudung="#e2a0ab", col="#7d8398", col2="#a3a9bb", dots="#cfd4e0")
LOOKS["isteri_dia"] = dict(LOOKS["neighbour"], tudung="#5b6fb0", col="#2f3a63", col2="#6a78ab", dots="#c6cfee", seed=31)
LOOKS["anak_dia"] = dict(LOOKS["boy"], col="#7ec48a", seed=32)
SB = LOOKS["bos"]["size"]

_head = rig.head


def head(c, j, p, L, e, t, bl, talk):
    """The engine's head, and what only this story needs on it: a trimmed beard with a wave of hair, and a bride's crown."""
    _head(c, j, p, L, e, t, bl, talk)
    if not (L.get("beard") or L.get("crown")):
        return
    tr = j.turn
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    c.scale(j.r, j.r)
    if L.get("beard"):
        col = L["beard"]
        mx, my = tr * .39, .47 + p["nod"] * .13
        op = max(e["mo"], talk)
        low = max(my + .105 + .07 * max(0, e["mc"]), my + .375 * op + .07)          # stays clear of the open mouth
        q = skia.Path()
        q.moveTo(-1.02, -.02)
        q.cubicTo(-.93, .34, -.74 + tr * .2, .56, mx - .33, my - .02)
        q.quadTo(mx - .26, my - .17, mx, my - .135)
        q.quadTo(mx + .26, my - .17, mx + .33, my - .02)
        q.cubicTo(.74 + tr * .2, .56, .93, .34, 1.02, -.02)
        q.lineTo(1.2, 1.2)
        q.lineTo(-1.2, 1.2)
        q.close()
        hole = skia.Path()
        hole.moveTo(mx - .27, my - .055)
        hole.quadTo(mx, my - .10, mx + .27, my - .055)
        hole.quadTo(mx + .30, low - .10, mx, low)
        hole.quadTo(mx - .30, low - .10, mx - .27, my - .055)
        hole.close()
        c.save()
        k = skia.Path()
        k.addCircle(0, 0, .955)
        c.clipPath(k, doAntiAlias=True)
        c.clipPath(hole, skia.ClipOp.kDifference, True)
        c.drawPath(q, P(col, .93))
        c.restore()
        if not L.get("cap"):
            f = 1 if tr >= 0 else -1
            q = skia.Path()
            q.moveTo(-.99 * f, -.06)
            q.cubicTo(-1.20 * f, -.74, -.78 * f, -1.27, -.14 * f, -1.30)
            q.cubicTo(.18 * f, -1.60, .98 * f, -1.54, 1.00 * f, -.98)
            q.cubicTo(1.00 * f, -.72, .86 * f, -.60, .64 * f, -.62)
            q.cubicTo(.26 * f, -.86, -.22 * f, -.86, -.62 * f, -.60)
            q.cubicTo(-.84 * f, -.46, -.92 * f, -.26, -.99 * f, -.06)
            q.close()
            shape(c, q, col, INK, OUT / R * .8)
            for a, b, w in (((-.52, -.80), (.30, -1.30), .92), ((-.30, -.92), (.40, -1.38), .82), ((.10, -.92), (.62, -1.22), .86)):
                c.drawPath(quad((a[0] * f, a[1]), ((a[0] + b[0]) / 2 * f, b[1] - .02), (w * f, -.90)), P("#6b5a52", .75, .035))
    if L.get("crown"):
        o = tr * .16
        q = skia.Path()
        q.moveTo(-.66 + o, -.93)
        for i in range(5):
            x = -.66 + o + i * .33
            q.lineTo(x + .02, -1.20 - .13 * (i == 2) - .05 * (i in (1, 3)))
            q.lineTo(x + .165, -1.02 - .10 * (1 - abs(i - 1.5) / 2.5)) if i < 4 else None
        q.lineTo(.66 + o, -.93)
        q.quadTo(o, -1.13, -.66 + o, -.93)
        q.close()
        shape(c, q, "#ffd25e", INK, .06)
        for i in range(5):
            c.drawCircle(-.64 + o + i * .33, -1.20 - .13 * (i == 2) - .05 * (i in (1, 3)), .05, P("#ffffff"))
    c.restore()


rig.head = head


def sampin(c, j):
    """Gold cloth round the groom's hips, over the trousers."""
    s, n, u = j.s, j.nrm, j.up
    at = lambda x, y: (j.hip[0] + n[0] * x * s - u[0] * y * s, j.hip[1] + n[1] * x * s - u[1] * y * s)
    q = poly([at(-27, -20), at(27, -20), at(35, 66), at(-35, 66)])
    c.drawPath(q, P(shader=lin(at(-30, 0), at(32, 0), ["#b57d22", "#f2c75a", "#b57d22"], [0, .5, 1])))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    for i in range(-3, 4):
        c.drawLine(*at(i * 13, -24), *at(i * 16, 70), P("#8a5a16", .55, 3))
    for y in (-2, 20, 42):
        c.drawLine(*at(-44, y), *at(44, y), P("#fff0b8", .75, 4))
    c.restore()
    c.drawPath(q, P(INK, 1, 5.2 * s))


# ================================================================= things
def payung(c, x, y, s=1.0, ang=0.0, op=1.0, fringe=False, t=0.0):
    """His umbrella: golden, the same build as the old one, so umbrella_mask and umbrella_splash fit. fringe: for the wedding."""
    c1, c2, c3, inner = "#f4c44f", "#dca437", "#ffeeb4", "#8d5c1d"
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    k = clamp(op)
    rx = lerp(17, UR, back_out(k, 1.2) if k < 1 else 1)
    ry, yb = lerp(150, 92, k), -UPOLE + (1 - k) * 60
    c.drawLine(0, yb - ry * .55, 0, 26, P(INK, 1, 9.5))
    c.drawLine(0, yb - ry * .55, 0, 26, P("#e9edf2", 1, 4))
    hk = skia.Path()
    hk.moveTo(0, 8)
    hk.lineTo(0, 30 if fringe else 44)                               # the one for the wedding has a straight grip
    if not fringe:
        hk.cubicTo(0, 66, 30, 66, 29, 46)
    c.drawPath(hk, P(INK, 1, 17))
    c.drawPath(hk, P("#5a3520", 1, 9))
    if k > .25:
        q = skia.Path()
        q.moveTo(-rx, yb)
        q.quadTo(0, yb - ry * .62, rx, yb)
        q.quadTo(0, yb + 20, -rx, yb)
        q.close()
        c.drawPath(q, P(inner))
        for u in (-.62, -.22, .22, .62):
            c.drawLine(0, yb - ry * .40, rx * u, yb + 4, P("#000000", .30, 3))
    ed = [(-rx + 2 * rx * i / 4) for i in range(5)]
    q = skia.Path()
    q.moveTo(-rx, yb)
    q.cubicTo(-rx * .92, yb - ry * .78, -rx * .42, yb - ry * 1.02, 0, yb - ry)
    q.cubicTo(rx * .42, yb - ry * 1.02, rx * .92, yb - ry * .78, rx, yb)
    for i in range(4, 0, -1):
        a, b = ed[i], ed[i - 1]
        q.quadTo((a + b) / 2, yb - 22 * k, b, yb + (0 if i == 1 else 4 * math.sin(math.pi * (i - 1) / 4)))
    q.close()
    if fringe and k > .9:                                            # tassels along the rim
        for i in range(29):
            u = i / 28
            xx = lerp(-rx, rx, u)
            yy = yb - 11 * abs(math.sin(math.pi * u * 4)) + 2
            sw = 4 * math.sin(t * 2.6 + i * .5)
            c.drawLine(xx, yy, xx + sw, yy + 25, P(INK, 1, 7))
            c.drawLine(xx, yy, xx + sw, yy + 25, P("#fff3c4", 1, 3.6))
            c.drawCircle(xx + sw, yy + 27, 4.4, P(INK))
            c.drawCircle(xx + sw, yy + 27, 2.8, P("#e2474d" if i % 2 else "#fff3c4"))
    c.drawPath(q, P(c1))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    top = (0, yb - ry)
    for i in (1, 3):
        a, b = ed[i - 1], ed[i]
        g = skia.Path()
        g.moveTo(*top)
        g.quadTo(a * .80, yb - ry * .72, a, yb + 10)
        g.lineTo(b, yb + 10)
        g.quadTo(b * .80, yb - ry * .72, *top)
        c.drawPath(g, P(c2, .8))
    hl = skia.Path()
    hl.moveTo(-rx * .70, yb - ry * .42)
    hl.quadTo(-rx * .52, yb - ry * .82, -rx * .12, yb - ry * .92)
    c.drawPath(hl, P(c3, .9, 9))
    for e in ed[1:-1]:
        g = skia.Path()
        g.moveTo(*top)
        g.quadTo(e * .84, yb - ry * .70, e, yb + 6)
        c.drawPath(g, P(INK, .55, 3))
    c.restore()
    c.drawPath(q, P(INK, 1, 6))
    c.drawLine(0, yb - ry - 18, 0, yb - ry, P(INK, 1, 10))
    c.drawLine(0, yb - ry - 18, 0, yb - ry, P("#fff3c4", 1, 4.6))
    c.restore()


def manggar(c, x, y, h=560, t=0.0, seed=0):
    """Bunga manggar: a tall pole with a fountain of glittering paper stems, carried at Malay weddings. (x, y) = its foot."""
    c.drawLine(x, y, x, y - h, P(INK, 1, 17))
    for i in range(int(h // 34)):
        c.drawLine(x, y - i * 34, x, y - i * 34 - 20, P("#e2474d" if i % 2 else "#ffe08a", 1, 9, "butt"))
    cols = ("#e2596a", "#ffd25e", "#5fb8d8", "#7ec48a", "#ffffff", "#f08a5d")
    for i in range(11):
        a = math.radians(-172 + i * 16.4)
        w = 5 * math.sin(t * 2.2 + i + seed)
        L = 178 + 22 * math.sin(i * 2.1 + seed)
        ex_, ey_ = x + math.cos(a) * L * 1.02 + w, y - h - 40 + math.sin(a) * L * .60 + 70
        q = quad((x, y - h), (x + math.cos(a) * L * .55, y - h - 120 + math.sin(a) * 60), (ex_, ey_))
        c.drawPath(q, P(INK, 1, 15))
        c.drawPath(q, P(cols[(i + seed) % 6], 1, 8.5))
        c.drawPath(q, P("#ffffff", .55, 3))
    c.drawCircle(x, y - h, 19, P("#ffd25e"))
    c.drawCircle(x, y - h, 19, P(INK, 1, 5.4))


def petals(c, t, n=34, a=1.0, seed=4, y0=-80, y1=1900, sides=False):
    """Flower petals drifting down across the whole screen: behind the people, or (sides) large ones in front, away from the faces."""
    r = random.Random(seed)
    for i in range(n):
        v, x0, ph, s = r.uniform(95, 190), r.uniform(-60, W + 60), r.uniform(0, 1), r.uniform(.7, 1.5)
        if sides:
            x0, s, v = (x0 * .13 - 20 if i % 2 else W + 20 - x0 * .13), s * 2.1, v * 1.7
        col = ("#ffb3c1", "#ffd7dd", "#fff1c9", "#ff97a8")[i % 4]
        y = y0 + ((ph + t * v / (y1 - y0)) % 1) * (y1 - y0)
        x = x0 + 46 * math.sin(t * 1.3 + i * 1.7)
        c.save()
        c.translate(x, y)
        c.rotate(t * 90 * (1 if i % 2 else -1) + i * 40)
        c.scale(s, s * (.45 + .55 * abs(math.sin(t * 2.1 + i))))
        c.drawOval(skia.Rect.MakeLTRB(-12, -7, 12, 7), P(col, a))
        c.drawOval(skia.Rect.MakeLTRB(-12, -7, 12, 7), P("#8c3a4a", .35 * a, 2.4))
        c.restore()


# ================================================================= his house: beautiful, high, and barred
WX, WY, WW, WH = 74, 372, 316, 610                                   # the tall window of the hall
DX, DY, DW, DH = 694, 556, 292, 628                                  # and its front door


def arch(x, y, w, h, r=.5):
    """A tall window with a round top."""
    q = skia.Path()
    q.moveTo(x, y + h)
    q.lineTo(x, y + w * r)
    q.arcTo(skia.Rect.MakeXYWH(x, y, w, w * 2 * r), 180, 180, False)
    q.lineTo(x + w, y + h)
    q.close()
    return q


def bars(c, x, y, w, h, n=6, wd=13, col="#1a1b24", curls=True, hl="#565a70"):
    """Iron bars in front of a window or door."""
    c.save()
    c.clipPath(arch(x, y, w, h), doAntiAlias=True)
    xs = [x + (i + .5) * w / n for i in range(n)]
    for u in (.34, .80):
        c.drawLine(x, y + h * u, x + w, y + h * u, P(col, 1, wd * .85, "butt"))
    for q in xs:
        c.drawLine(q, y - 20, q, y + h + 10, P(col, 1, wd, "butt"))
        c.drawLine(q - wd * .22, y - 20, q - wd * .22, y + h + 10, P(hl, .75, wd * .2, "butt"))
    if curls:
        for i in range(n - 1):
            m = (xs[i] + xs[i + 1]) / 2
            r = w / n * .30
            for v in (.40, .74):
                c.drawCircle(m, y + h * v, r, P(col, 1, wd * .55))
    c.restore()


def handle(c, x, y, turn=0.0, s=1.0, f=1):
    """Lever of the front door on its plate; (x, y) = its axis. turn: degrees it is pressed down."""
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-15, -40, 30, 112), 13, 13, P("#d9ac45"))
    c.drawRoundRect(skia.Rect.MakeXYWH(-15, -40, 30, 112), 13, 13, P(INK, 1, 5))
    c.drawCircle(0, 40, 7, P(INK))
    c.drawRect(skia.Rect.MakeXYWH(-3, 40, 6, 17), P(INK))
    c.rotate(turn)
    c.drawLine(0, 0, 54, 0, P(INK, 1, 21))
    c.drawLine(0, 0, 54, 0, P("#ffdf8a", 1, 11))
    c.drawCircle(0, 0, 13, P("#ffdf8a"))
    c.drawCircle(0, 0, 13, P(INK, 1, 4.5))
    c.restore()


def door_leaf(k, x, y, w, h, night, glass="#dfe9f2"):
    """One half of the front door: dark wood, frosted glass behind bars."""
    rect(k, x, y, w, h, "#4a2c23")
    k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(shader=lin((x, 0), (x + w, 0), [C("#6b4334", .9), C("#3a211b", .9)])))
    g = skia.Rect.MakeXYWH(x + 22, y + 34, w - 44, h * .52)
    k.drawRect(g, P(shader=lin((0, g.top()), (0, g.bottom()), ["#2f4678", "#5f7fb4"] if night else ["#cfe3ee", glass])))
    for i in range(1, 4):
        xx = g.left() + g.width() * i / 4
        k.drawLine(xx, g.top(), xx, g.bottom(), P("#1a1b24", 1, 7, "butt"))
    k.drawRect(g, P(INK, 1, 6))
    for v in (.66, .83):
        k.drawRect(skia.Rect.MakeXYWH(x + 22, y + h * v - 14, w - 44, h * .13), P("#7a4d3b", 1, 7))
        k.drawRect(skia.Rect.MakeXYWH(x + 22, y + h * v - 14, w - 44, h * .13), P(INK, .8, 3))
    k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, 1, 6))


def dewan(c, cx=W / 2, cy=H / 2, z=1.0, t=0.0, night=True, op=0.0, door=True, view=None, turn=0.0):
    """The hall of his house. Characters at y ~ 1262, window with bars on the left, front door on the right.
       op 0..1: the left half of the door swings open. view(c): what is seen through it."""
    def base(k):
        cols = ["#141a33", "#222c50", "#2f3b66"] if night else ["#aebccb", "#cdd8e0", "#dbe3e6"]
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1184), P(shader=lin((0, -MY), (0, 1184), cols, [0, .55, 1])))
        trim, tl = ("#4d5a88", "#6a78a8") if night else ("#eef2f5", "#ffffff")
        for x, w in ((-MX, 268), (428, 230), (1016, 300)):           # wall panels
            for y0, h0 in ((330, 560), (930, 206)):
                r0 = skia.Rect.MakeXYWH(x + 18, y0, w - 36, h0)
                k.drawRect(r0, P(shade(trim, -.35), .8, 11))
                k.drawRect(r0, P(tl, .7, 4))
        rect(k, -MX, 218, W + 2 * MX, 52, trim)
        for y in (218, 246, 270):
            k.drawLine(-MX, y, W + MX, y, P(INK, 1, 4.6 if y != 246 else 2.6))
        # window: the town behind it, then stone frame
        wn = arch(WX, WY, WW, WH)
        k.drawPath(wn, P(shader=lin((0, WY), (0, WY + WH), ["#0f1a38", "#2c477e", "#6484b8"] if night else ["#8fd0f0", "#cdeaf7", "#f4f8ee"], [0, .6, 1])))
        k.save()
        k.clipPath(wn, doAntiAlias=True)
        r = random.Random(4)
        if night:
            for _ in range(34):
                k.drawCircle(WX + r.uniform(8, WW - 8), WY + r.uniform(8, WH * .6), r.uniform(1, 2.8), P("#ffffff", .6))
        else:
            cloud(k, WX + 110, WY + 190, .7, "#ffffff", .9)
            cloud(k, WX + 260, WY + 300, .5, "#ffffff", .8)
        hills(k, WY + WH - 70, 60, "#22386a" if night else "#a8cbb4", 3)
        hills(k, WY + WH - 30, 40, "#1b2c56" if night else "#86b18e", 5)
        k.restore()
        k.drawPath(wn, P(INK, 1, 34))
        k.drawPath(wn, P(trim, 1, 24))
        k.drawPath(wn, P(INK, 1, 5))
        rect(k, WX - 30, WY + WH, WW + 60, 26, trim)
        k.drawRect(skia.Rect.MakeXYWH(WX - 30, WY + WH, WW + 60, 26), P(INK, 1, 5))
        # floor of marble
        rect(k, -MX, 1140, W + 2 * MX, 44, trim)
        k.drawLine(-MX, 1140, W + MX, 1140, P(INK, 1, 5))
        fl = ["#54649a", "#38456f", "#1a2140"] if night else ["#c3cbd6", "#a4afbd", "#7d8999"]
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1184, W + MX, H + MY), P(shader=lin((0, 1184), (0, H), fl, [0, .35, 1])))
        for i in range(-14, 28):
            xx = i * 132 - 60
            k.drawLine(540 + (xx - 540) * .8, 1184, 540 + (xx - 540) * 1.9, H + MY, P("#ffffff", .16 if night else .42, 4))
        for yy in (1228, 1298, 1400, 1552, 1766):
            k.drawLine(-MX, yy, W + MX, yy, P("#ffffff", .13 if night else .36, 4))
        k.drawLine(-MX, 1184, W + MX, 1184, P(INK, 1, 5))
        # door case
        if door:
            rect(k, DX - 40, DY - 62, DW + 80, DH + 62, trim)
            k.drawRect(skia.Rect.MakeXYWH(DX - 40, DY - 62, DW + 80, DH + 62), P(INK, 1, 6))
            rect(k, DX - 58, DY - 88, DW + 116, 30, trim)
            k.drawRect(skia.Rect.MakeXYWH(DX - 58, DY - 88, DW + 116, 30), P(INK, 1, 5))
            rect(k, DX, DY, DW, DH, "#0c1226" if night else "#e8f3f8")

    with cam(c, cx, cy, z):
        bg(c, ("dewan", night, door), base)
        if door:
            if op > 0 and view:
                c.save()
                c.clipRect(skia.Rect.MakeXYWH(DX, DY, DW, DH))
                view(c)
                c.restore()
            door_leaf(c, DX + DW / 2, DY, DW / 2, DH, night)
            c.save()                                                 # this half turns on its hinge
            c.translate(DX, 0)
            c.scale(max(.10, 1 - .90 * op), 1)
            door_leaf(c, 0, DY, DW / 2, DH, night)
            c.restore()
            handle(c, DX + DW / 2 + 22, DY + DH * .60, turn, .62)
        bars(c, WX, WY, WW, WH)


def barlight(c, x, y, w, len_, skew, n=6, col="#bcd2ff", a=.30, gap=.30):
    """The light of a barred window on the floor. (x, y) = its near corner at the wall, skew: how far it leans."""
    for i in range(n):
        u0, u1 = (i + gap / 2) / n, (i + 1 - gap / 2) / n
        q = poly([(x + w * u0, y), (x + w * u1, y), (x + skew + w * 1.35 * u1 - w * .17, y + len_), (x + skew + w * 1.35 * u0 - w * .17, y + len_)])
        c.drawPath(q, P(shader=lin((0, y), (0, y + len_), [C(col, a), C(col, a * .55), C(col, 0)], [0, .6, 1])))


def rumah(c, mood="night", lit=.9, t=0.0, gate=0.0, inside=None):
    """His house from the front, drawn as vectors so that the camera can go very close. Its ground is at y = 1290, the window for `inside` at LUAR."""
    wall, wall2, trim, roof, roof2 = {"night": ("#4a5683", "#3a4570", "#8390bd", "#1b2039", "#2b3255"),
                                      "rain": ("#5b6680", "#4a546c", "#99a4ba", "#262b3b", "#3a4155"),
                                      "day": ("#f0eadd", "#ddd3c0", "#ffffff", "#5a4a4a", "#776060")}[mood]
    dark = mood != "day"
    rect(c, 60, 620, 960, 670, wall)
    c.drawRect(skia.Rect.MakeXYWH(60, 620, 960, 670), P(shader=lin((0, 620), (0, 1290), [C("#000000", .30), C("#000000", 0)], [0, .30])))
    rect(c, 60, 940, 960, 26, trim)
    c.drawLine(60, 940, 1020, 940, P(INK, 1, 4))
    c.drawLine(60, 966, 1020, 966, P(INK, 1, 4))
    for i, (x, y, w, h) in enumerate(((130, 690, 150, 216), (LUAR[0], LUAR[1], LUAR[2], LUAR[3]), (800, 690, 150, 216), (130, 1020, 150, 216), (800, 1020, 150, 216))):
        q = arch(x, y, w, h, .5 if i != 1 else .5)
        on = lit * (1 if i == 1 else (.0, 1, .35, .5, .0)[i])
        c.drawPath(q, P(mixc("#141a30" if dark else "#7f9db3", "#ffce7a" if i != 1 else "#ffd994", on)))
        if i == 1 and inside:
            c.save()
            c.clipPath(q, doAntiAlias=True)
            inside(c)
            c.restore()
        c.drawPath(q, P(INK, 1, 17))
        c.drawPath(q, P(trim, 1, 11))
        bars(c, x, y, w, h, 5 if i != 1 else 6, 5.5 if i != 1 else 5, curls=False)
    for x in (60, 330, 706, 976):                                    # columns
        rect(c, x, 620, 44, 670, trim)
        c.drawRect(skia.Rect.MakeXYWH(x, 620, 44, 670), P(shader=lin((x, 0), (x + 44, 0), [C("#ffffff", .22), C("#000000", .22)])))
        c.drawRect(skia.Rect.MakeXYWH(x, 620, 44, 670), P(INK, 1, 5))
        for yy in (620, 1262):
            rect(c, x - 10, yy, 64, 28, trim)
            c.drawRect(skia.Rect.MakeXYWH(x - 10, yy, 64, 28), P(INK, 1, 5))
    rect(c, 452, 1030, 178, 260, "#43281f")                          # front door
    c.drawRect(skia.Rect.MakeXYWH(452, 1030, 178, 260), P(INK, 1, 7))
    c.drawLine(541, 1030, 541, 1290, P(INK, 1, 5))
    for x in (474, 562):
        c.drawRect(skia.Rect.MakeXYWH(x, 1056, 46, 190), P("#6d4535", 1, 6))
    c.drawCircle(528, 1164, 7, P("#ffdf8a"))
    c.drawCircle(554, 1164, 7, P("#ffdf8a"))
    big = poly([(-70, 640), (150, 392), (930, 392), (1150, 640)])     # the roof: far too heavy for what is under it
    c.drawPath(big, P(shader=lin((0, 392), (0, 640), [roof2, roof])))
    c.save()
    c.clipPath(big, doAntiAlias=True)
    for j in range(8):
        y = 404 + j * 32
        c.drawLine(-90, y, 1170, y, P("#000000", .32, 5))
        for i in range(-2, 34):
            c.drawLine(-80 + i * 40 + (j % 2) * 20, y, -80 + i * 40 + (j % 2) * 20, y + 32, P("#000000", .20, 4))
    c.restore()
    c.drawPath(big, P(INK, 1, 9))
    rect(c, -84, 632, 1248, 26, trim)
    c.drawRect(skia.Rect.MakeXYWH(-84, 632, 1248, 26), P(INK, 1, 6))
    gb = poly([(286, 640), (540, 300), (794, 640)])                  # the gable above the lit window
    c.drawPath(gb, P(wall2))
    c.drawPath(gb, P(shader=lin((0, 300), (0, 640), [C("#000000", .25), C("#000000", 0)])))
    c.drawPath(gb, P(INK, 1, 9))
    c.drawPath(poly([(248, 650), (540, 262), (832, 650), (786, 650), (540, 326), (294, 650)]), P(roof))
    c.drawPath(poly([(248, 650), (540, 262), (832, 650), (786, 650), (540, 326), (294, 650)]), P(INK, 1, 7))
    c.drawCircle(540, 494, 40, P(trim))
    c.drawCircle(540, 494, 40, P(INK, 1, 6))
    c.drawCircle(540, 494, 27, P("#141a30" if dark else "#7f9db3"))
    c.drawLine(540, 467, 540, 521, P(trim, 1, 5))
    c.drawLine(513, 494, 567, 494, P(trim, 1, 5))


LUAR = (440, 686, 200, 236)                                          # the lit window in the middle of rumah()


def gate(c, shut=1.0, y=1290, s=1.0, col="#14151d"):
    """The iron gate in front of the house; shut 0..1 swings both halves together. (540, y) = its middle on the ground."""
    c.save()
    c.translate(540, y)
    c.scale(s, s)
    for sg in (-1, 1):
        rect(c, sg * 420 - 38, -470, 76, 480, "#6b7390")
        c.drawRect(skia.Rect.MakeXYWH(sg * 420 - 38, -470, 76, 480), P(shader=lin((sg * 420 - 38, 0), (sg * 420 + 38, 0), [C("#ffffff", .2), C("#000000", .3)])))
        c.drawRect(skia.Rect.MakeXYWH(sg * 420 - 38, -470, 76, 480), P(INK, 1, 6))
        rect(c, sg * 420 - 52, -500, 104, 34, "#8d96b4")
        c.drawRect(skia.Rect.MakeXYWH(sg * 420 - 52, -500, 104, 34), P(INK, 1, 6))
        c.drawCircle(sg * 420, -526, 28, P("#ffe2a0"))
        c.drawCircle(sg * 420, -526, 28, P(INK, 1, 6))
        c.save()
        c.translate(sg * 380, 0)
        c.scale(-sg * lerp(.16, 1, shut), 1)
        w = 379
        for i in range(9):
            x = 14 + i * (w - 28) / 9
            top = -380 - 70 * math.sin(math.pi * .5 * i / 9)
            c.drawLine(x, 0, x, top, P(col, 1, 12))
            c.drawLine(x - 3, 0, x - 3, top, P("#4d5168", .8, 3))
            c.drawPath(poly([(x - 11, top + 2), (x, top - 32), (x + 11, top + 2)]), P("#d9ac45"))
            c.drawPath(poly([(x - 11, top + 2), (x, top - 32), (x + 11, top + 2)]), P(INK, 1, 4))
        for yy in (-24, -210, -350):
            c.drawLine(8, yy, w - 4, yy, P(col, 1, 14))
        for i in range(9):
            x = 14 + (i + .5) * (w - 28) / 9
            c.drawCircle(x, -280, 15, P(col, 1, 7))
        c.drawLine(8, 0, 8, -392, P(col, 1, 17))
        c.drawLine(w - 5, 0, w - 5, -452, P(col, 1, 12))
        c.restore()
    c.restore()


def halaman(c, cx, cy, z, t, mood="night", lit=.9, inside=None, shut=None, rainy=0.0):
    """The house in its garden, seen from the road."""
    cols, gr = {"night": (["#0a1128", "#1a2850", "#34487a"], ["#2b4256", "#16263a"]), "rain": (["#2a3345", "#46526a", "#6a768a"], ["#3f5650", "#22342f"]),
                "day": (["#7cc4ee", "#c9e8f5", "#f3f3dd"], ["#8cc068", "#5f9a4c"])}[mood]

    def far(k):
        sky(k, cols, [0, .6, 1], y1=1250)
        if mood == "night" and not rainy:
            r = random.Random(4)
            for _ in range(80):
                k.drawCircle(r.uniform(-MX, W + MX), r.uniform(-MY, 700), r.uniform(1, 2.8), P("#ffffff", r.uniform(.2, .7)))
        for i in range(9 if rainy else 5):
            r = random.Random(20 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(60, 420), r.uniform(1, 1.9), {"night": "#26355e", "rain": "#39445a", "day": "#ffffff"}[mood], .8)

    def ground(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1270, W + MX, H + MY), P(shader=lin((0, 1270), (0, H), gr)))
        way = {"night": ["#56608a", "#333c5e"], "rain": ["#6d7688", "#434c5c"], "day": ["#e6dcc8", "#c4b69c"]}[mood]
        k.drawPath(poly([(462, 1290), (620, 1290), (900, H + MY), (180, H + MY)]), P(shader=lin((0, 1290), (0, H), way)))
        for x, s_ in ((-90, 1.5), (110, 1.0), (260, .8), (820, .8), (980, 1.1), (1170, 1.5)):
            bush(k, x, 1300, s_, {"night": "#24405a", "rain": "#38564e", "day": "#5fa05a"}[mood], int(x) + 300)

    with cam(c, cx, cy, z, par=.25):
        bg(c, ("hal_far", mood, bool(rainy)), far)
    with cam(c, cx, cy, z):
        rumah(c, mood, lit, t, inside=inside)
        bg(c, ("hal_near", mood), ground)
        if lit > 0 and mood != "day":
            glow(c, LUAR[0] + LUAR[2] / 2, LUAR[1] + LUAR[3] * .6, 330, "#ffc873", .34 * lit)
    if shut is not None:
        with cam(c, cx, cy, z, par=1.18):
            gate(c, shut, 1420, 1.25)


# ================================================================= the wedding
def majlis(c, cx, cy, z, t, blur=0):
    """Garden wedding in the last sun: drapes, flowers, strings of lights, carpet. Characters at y ~ 1262."""
    def base(k):
        sky(k, ["#ee9a76", "#ffc48c", "#ffe3b4"], [0, .55, 1], y1=1200)
        glow(k, 540, 860, 700, "#ffe9bc", .62)
        hills(k, 1120, 130, "#e0a27c", 3)
        hills(k, 1150, 90, "#c98a6a", 8)
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1172, W + MX, H + MY), P(shader=lin((0, 1172), (0, H + MY), ["#d9b46f", "#b98a4e", "#7d5630"])))
        for sg in (-1, 1):                                           # rows of round tables with guests' chairs
            for i, (dx, y, s) in enumerate(((330, 1176, .62), (470, 1200, .84))):
                x = 540 + sg * dx
                oval(k, x, y + 60 * s, 104 * s, 14 * s, "#000000", .18)
                q = poly([(x - 84 * s, y - 34 * s), (x + 84 * s, y - 34 * s), (x + 74 * s, y + 58 * s), (x - 74 * s, y + 58 * s)])
                shape(k, q, "#fff4e2", INK, 4 * s)
                oval(k, x, y - 34 * s, 86 * s, 15 * s, "#ffffff")
                k.drawOval(skia.Rect.MakeLTRB(x - 86 * s, y - 49 * s, x + 86 * s, y - 19 * s), P(INK, 1, 4 * s))
                for j in range(5):
                    k.drawCircle(x + (j - 2) * 13 * s, y - (58 + 8 * (j % 2)) * s, 12 * s, P(("#f28a9a", "#ffd7dd", "#ffffff")[j % 3]))
        rug = poly([(410, 1180), (670, 1180), (960, H + MY), (120, H + MY)])
        k.drawPath(rug, P(shader=lin((0, 1180), (0, H), ["#c8434f", "#8f2436"])))
        for a, b in ((410, 120), (670, 960)):
            k.drawLine(a, 1180, b, H + MY, P("#ffd25e", 1, 10))
        for sg in (-1, 1):                                           # posts with drapes and flowers
            x = 540 + sg * 330
            rect(k, x - 13, 420, 26, 770, "#fffaf0")
            k.drawRect(skia.Rect.MakeXYWH(x - 13, 420, 26, 770), P(INK, 1, 5))
            cu = skia.Path()
            cu.moveTo(540, 420)
            cu.cubicTo(540 + sg * 120, 560, 540 + sg * 300, 560, x - sg * 4, 720)
            cu.cubicTo(x + sg * 26, 900, x + sg * 18, 1060, x + sg * 44, 1186)
            cu.lineTo(x - sg * 46, 1186)
            cu.cubicTo(x - sg * 56, 1000, x - sg * 40, 860, x - sg * 60, 740)
            cu.cubicTo(540 + sg * 190, 600, 540 + sg * 90, 560, 540, 460)
            cu.close()
            shape(k, cu, "#fff7ea", INK, 5)
            r = random.Random(3 + sg)
            for i in range(26):
                fx_, fy_ = x + r.gauss(0, 40), 400 + r.gauss(0, 34) + (i > 15) * r.uniform(290, 350)
                rr = r.uniform(15, 27)
                k.drawCircle(fx_, fy_, rr + 3, P(INK))
                k.drawCircle(fx_, fy_, rr, P(r.choice(("#f28a9a", "#ffb9c4", "#ffffff", "#e2596a", "#9cc58a"))))
                k.drawCircle(fx_ - 3, fy_ - 3, rr * .38, P("#ffffff", .7))
        rect(k, 200, 404, 680, 26, "#fffaf0")
        k.drawRect(skia.Rect.MakeXYWH(200, 404, 680, 26), P(INK, 1, 5))
    with cam(c, cx, cy, z, par=.86):
        if blur:
            baked(c, "majlis_b", lambda k: (k.translate(MX, MY), base(k)), -MX, -MY, W + 2 * MX, H + 2 * MY, blur=blur)
        else:
            bg(c, "majlis", base)
        for j, (y0, sag, ph) in enumerate(((150, 130, 0), (250, 170, 2), (40, 150, 4))):       # strings of lights
            pts = [(-200 + i * 1480 / 26, y0 + sag * math.sin(math.pi * i / 26) + 9 * math.sin(t * .8 + ph)) for i in range(27)]
            c.drawPath(spline(pts), P("#7a4a34", .8, 4))
            for i, (x, y) in enumerate(pts):
                tw = .65 + .35 * math.sin(t * 2.3 + i * 1.9 + ph)
                glow(c, x, y + 14, 46, "#fff0b0", .55 * tw)
                c.drawCircle(x, y + 14, 9, P("#fff8dc"))
                c.drawCircle(x, y + 14, 9, P("#9a6a3a", .8, 2.6))


# ================================================================= the drawing "KITA"
def kita(c, x, y, s=1.0, ang=0.0, crumple=0.0, a=1.0, glow_=0.0, ayah=1.0):
    """The girl's drawing: father, mother, herself, one umbrella. (x, y) = middle of the sheet. crumple 0..1: pressed into a ball and smoothed again."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if glow_ > 0:
        glow(c, 0, 0, 330, "#ffe2a0", .8 * glow_)
    w, h = 250, 320
    pg = skia.Path()
    pg.moveTo(-w / 2, -h / 2)
    r = random.Random(8)
    edge = [(-w / 2, -h / 2), (0, -h / 2), (w / 2, -h / 2), (w / 2, 0), (w / 2, h / 2), (0, h / 2), (-w / 2, h / 2), (-w / 2, 0)]
    pts = []
    for i, p in enumerate(edge):
        q = edge[(i + 1) % 8]
        for u in (0, .34, .67):
            j = 9 * crumple
            pts.append((lerp(p[0], q[0], u) + r.uniform(-j, j), lerp(p[1], q[1], u) + r.uniform(-j, j)))
    pg = poly(pts)
    c.drawPath(pg, P("#fffdf4", a))
    c.save()
    c.clipPath(pg, doAntiAlias=True)
    a0 = a
    k = lambda pts_, col, wd: c.drawPath(spline(pts_) if len(pts_) > 2 else poly(pts_, False), P(col, .92 * a, wd))
    for i in range(7):                                               # grass and sun in crayon
        k([(-124 + i * 40, 128), (-112 + i * 40, 104), (-100 + i * 40, 128)], "#5fae5a", 6)
    c.drawCircle(88, -118, 20, P("#ffc83d", .92 * a, 7))
    for i in range(8):
        an = i * math.pi / 4
        k([(88 + 27 * math.cos(an), -118 + 27 * math.sin(an)), (88 + 38 * math.cos(an), -118 + 38 * math.sin(an))], "#ffc83d", 5)
    um = skia.Path()                                                 # the red umbrella with its yellow patch
    um.moveTo(-96, -28)
    um.cubicTo(-88, -98, 60, -104, 76, -28)
    um.quadTo(56, -46, 34, -28)
    um.quadTo(12, -46, -10, -28)
    um.quadTo(-32, -46, -54, -28)
    um.quadTo(-76, -46, -96, -28)
    um.close()
    c.drawPath(um, P("#e2474d", .85 * a))
    c.drawPath(um, P("#a8262f", a, 5))
    c.drawRect(skia.Rect.MakeXYWH(-46, -72, 24, 21), P("#ffc83d", a))
    c.drawRect(skia.Rect.MakeXYWH(-46, -72, 24, 21), P("#8a5a16", a, 3.4))
    k([(-10, -30), (-10, 62)], "#7a4a2a", 6)
    for px, ht, col, dress in ((-62, 1.0, "#3f7d5a", False), (28, .92, "#e8829a", True), (-16, .62, "#4a7fc8", True)):
        by = 118
        hd = by - 118 * ht
        a = a0 * (ayah if ht == 1.0 else 1)
        c.drawCircle(px, hd, 17 * ht + 3, P("#fff3df", a))
        c.drawCircle(px, hd, 17 * ht + 3, P(col, a, 5.4))
        c.drawCircle(px - 6 * ht, hd - 2, 2.4, P("#33272c", a))
        c.drawCircle(px + 6 * ht, hd - 2, 2.4, P("#33272c", a))
        k([(px - 7 * ht, hd + 5), (px, hd + 11 * ht), (px + 7 * ht, hd + 5)], "#d0344a", 3.4)
        k([(px, hd + 20 * ht), (px, by - 34 * ht)], col, 6)
        if dress:
            c.drawPath(poly([(px, hd + 26 * ht), (px - 23 * ht, by - 22 * ht), (px + 23 * ht, by - 22 * ht)]), P(col, .55 * a))
            c.drawPath(poly([(px, hd + 26 * ht), (px - 23 * ht, by - 22 * ht), (px + 23 * ht, by - 22 * ht)]), P(col, a, 4.6))
        k([(px, by - 34 * ht), (px - 12 * ht, by)], col, 6)
        k([(px, by - 34 * ht), (px + 12 * ht, by)], col, 6)
        k([(px - 26 * ht, hd + 54 * ht), (px, hd + 32 * ht), (px + 26 * ht, hd + 54 * ht)], col, 6)
    a = a0
    heart(c, 88, -46, 13, "#ff5d73", a)
    text(c, "KITA", -40, -112, font("Fredoka-SemiBold", 46), "#3b3f9c", a)
    if crumple > .01:                                                # folds that never leave again
        r = random.Random(5)
        for i in range(15):
            x0, y0 = r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)
            an, L = r.uniform(0, 6.28), r.uniform(50, 130)
            x1, y1 = x0 + math.cos(an) * L, y0 + math.sin(an) * L
            c.drawLine(x0, y0, x1, y1, P("#5a5266", .42 * crumple * a, 3.4))
            c.drawLine(x0 + 3, y0 + 3, x1 + 3, y1 + 3, P("#ffffff", .8 * crumple * a, 3))
            c.drawPath(poly([(x0, y0), (x1, y1), (x0 + math.cos(an + 1.0) * L * .6, y0 + math.sin(an + 1.0) * L * .6)]), P("#5a5266", .10 * crumple * a))
    c.restore()
    c.drawPath(pg, P(INK, a, 4.6))
    c.restore()


def paper_ball(c, x, y, r=40, ang=0.0):
    """The same sheet, crushed."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    rr = random.Random(12)
    pts = [(math.cos(i * .5236) * r * rr.uniform(.82, 1.08), math.sin(i * .5236) * r * rr.uniform(.82, 1.08)) for i in range(12)]
    q = poly(pts)
    c.drawPath(q, P("#fffdf4"))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    c.drawPath(poly([(-r, -r * .2), (r * .1, -r), (r * .3, -r * .1)]), P("#e2474d", .75))
    c.drawPath(poly([(r * .2, r * .1), (r, -r * .1), (r * .7, r)]), P("#e8829a", .6))
    for i in range(9):
        a0 = rr.uniform(0, 6.28)
        c.drawLine(rr.uniform(-r, r) * .5, rr.uniform(-r, r) * .5, math.cos(a0) * r, math.sin(a0) * r, P("#5a5266", .6, 3.4))
    c.restore()
    c.drawPath(q, P(INK, 1, 5))
    c.restore()


LOOKS["girl_nikah"] = dict(LOOKS["girl_school"], col="#ffd9df", col2="#ffeef0", shoe="#d9ac45")


def beg(c, x, y, s=1.0):
    """Everything they own: an old cloth bag, hanging from (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    hd = spline([(-34, 46), (-26, 8), (0, -2), (26, 8), (34, 46)])
    c.drawPath(hd, P(INK, 1, 13))
    c.drawPath(hd, P("#7a5236", 1, 6))
    q = skia.Path()
    q.moveTo(-66, 52)
    q.quadTo(0, 30, 66, 52)
    q.quadTo(84, 100, 70, 142)
    q.quadTo(0, 156, -70, 142)
    q.quadTo(-84, 100, -66, 52)
    q.close()
    shape(c, q, "#9c7650", INK, 6)
    c.save()
    c.clipPath(q, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(-90, 118, 180, 40), P("#000000", .16))
    for x0 in (-42, 42):
        c.drawLine(x0, 40, x0 * 1.1, 150, P("#7a5236", 1, 12, "butt"))
    c.restore()
    c.drawLine(-50, 58, 50, 58, P(INK, .8, 4))
    rect(c, 2, 84, 30, 28, "#6f8fae")
    for i in range(4):
        c.drawLine(4 + i * 9, 80, 4 + i * 9, 88, P("#f4ead6", 1, 3))
        c.drawLine(4 + i * 9, 108, 4 + i * 9, 116, P("#f4ead6", 1, 3))
    c.drawPath(q, P(INK, 1, 6))
    c.restore()


# ================================================================= 1. hook: everything she ever wished for
def janji(c, t, d, A):
    a = "n01"
    tk, tt = A.w(a, "anak"), A.w(a, "berteduh")
    cx, cy, z = push(t, d, (556, 540), (1.40, 1.62), feet=(1322, 1316), shake=.5, seed=41)
    majlis(c, cx, cy, z, t)
    petals(c, t + 3, 40)
    with cam(c, cx, cy, z):
        manggar(c, 148, 1284, 590, t)
        manggar(c, 968, 1284, 590, t, 2)
        ext = ss(t, -.10, .80)
        um = held(payung, s=1.60, ang=lerp(-3, 9, ext), fringe=True, t=t)
        h = Actor("bos_nikah", 378, f=1, e=SMILE).hands(-2, -1, F=(60, -2), B=(8, 118)).hold("F", um).hands(-.10, .80, F=(98, -20)).body(-.1, .8, lean=5)
        h.feel(tt - .15, ex(eye=.72, lid=.20, mc=.42, smirk=.8, mw=.30, ba=-.15, by=.08, blush=0), .7)            # one moment too long, his smile is not a smile
        w = Actor("pengantin", 676, f=-1, e=SOFT).hands(-2, -1, F=(40, 58), B=(34, 64)).feel(.35, WARM).body(tk - .25, tk + .3, nod=.45, tilt=-4).hands(tk - .25, tk + .30, F=(66, 96))
        g = Actor("girl_nikah", 578, f=1, y=GY + 24, e=SMILE).hands(-2, -1, F=(26, 58), B=(22, 62)).hold("F", lambda k, x, y: flower(k, x, y, 1.0, 6, "#ffffff")).body(.5, 1.0, nod=-.55).feel(.55, JOY)
        h.draw(c, t, mid=sampin)
        w.draw(c, t)
        g.draw(c, t)
    petals(c, t + 3, 9, sides=True)
    glow(c, 560, 760, 620, "#ffe6a8", .20)
    vignette(c, .34, "#5a2a10")


# ================================================================= 2. hook: and what it became
def beam(c, x, a, y=440, w=330, h=700):
    """Headlights shining through the bars: a bright window that slides over the wall and the floor."""
    if a <= .01:
        return
    c.save()
    c.clipPath(arch(x, y, w, h), doAntiAlias=True)
    for i in range(6):
        u0, u1 = x + (i + .16) * w / 6, x + (i + .84) * w / 6
        c.drawPath(poly([(u0, y), (u1, y), (u1 + 16, y + h), (u0 + 16, y + h)]), P("#ffeebc", .50 * a, blend=skia.BlendMode.kScreen))
    for u in (.34, .80):
        c.drawLine(x, y + h * u, x + w, y + h * u, P("#1b2445", .55 * a, 12, "butt"))
    c.restore()
    barlight(c, x + 10, 1188, w, 300, 130 * (x - 400) / 400, col="#ffeebc", a=.75 * a)


def under_table(c, t, op, legs):
    """Seen from below his table: the room behind it, the door that opens, and his shoes."""
    baked(c, "meja_bw", lambda k: dewan(k, 640, 1120, 1.9, 0, True), blur=9)
    # door light on the floor and wall
    if op > 0:
        x0, x1 = 900, 900 + 250 * op
        c.drawRect(skia.Rect.MakeLTRB(x0, -40, x1, 1050), P(shader=lin((0, 0), (0, 1050), ["#ffe9b8", "#fff3d0"]), a=.96))
        glow(c, x0 + 80, 700, 620, "#ffdf9a", .55 * op)
        c.drawPath(poly([(x0, 1050), (x1, 1050), (560 + 420 * op, 1990), (-260, 1990)]), P(shader=lin((0, 1050), (0, 1990), [C("#ffe7b0", .85 * op), C("#ffe7b0", .20 * op)])))


def sorok(c, t, d, A):
    a = "n02"
    tc = A.w(a, "anak") - .14
    if t < tc:
        z = lerp(1.34, 1.46, smooth(t / tc))
        dx, dy = drift(t, 1.0, 5)
        cx, cy = lerp(470, 520, smooth(t / tc)) + dx, camy(z, 1310) + dy
        dewan(c, cx, cy, z, t, True)
        with cam(c, cx, cy, z):
            k = prog(t, .18, 1.75)
            la = bump(t, .10, .35, 1.45, 1.85)
            glow(c, WX + WW * lerp(.2, .9, k), WY + WH * .72, 460, "#fff0c0", .95 * la)
            beam(c, lerp(330, 1010, smooth(k)), la)
            run = 1.12
            g = Actor("girl_school", 402, f=-1, e=SAD, nod=-.1).hands(-2, -1, F=(30, 40), B=(24, 62)).hold("F", tied(.80, -14))
            g.feel(.30, FEAR, .2).body(.30, .50, lean=-7).turn(run - .30, 1).walk(run, run + 1.5, 800).body(run, run + .25, lean=9).body(run + 1.2, run + 1.6, hip=.30, lean=20)
            g.draw(c, t)
            dining_table(c, 830, 1060, 330, cloth="#c9d2ea")
        full(c, "#070b1c", .30 * (1 - .8 * la))
        vignette(c, .66)
        return
    u = t - tc
    D = d - tc
    op = ss(u, .10, .50)
    z = lerp(2.75, 3.50, smooth(prog(u, .1, D)))
    dx, dy = drift(t, .8, 7)
    cx, cy = lerp(486, 446, smooth(prog(u, .1, D))) + dx, lerp(1128, 1122, smooth(u / D)) + dy
    under_table(c, u, op, 0)
    with cam(c, cx, cy, z):
        c.drawRect(skia.Rect.MakeLTRB(100, 1262, 980, 1560), P("#0b1022", .34))
        m = Actor("bos_rumah", 742, f=-1, y=GY - 4).walk(.32, 1.42, 588)
        with layer(c, cf=tint(.16, .17, .26)):
            m.draw(c, u)
        c.drawPath(poly([(588 - 30, 1262), (640, 1262), (470, 1420), (330, 1420)]), P("#05070f", .30 * ss(u, .9, 1.4)))
        shut = u > .2 and ss(u, 1.45, 1.75)
        e = ekf(u, (0, FEAR), (1.40, FEAR), (1.75, ex(happy=-1.15, mc=-.5, mw=.2, ba=.95, by=.2, blush=.2, tear=.0)))
        g = Actor("girl_school", 440, f=1, y=GY + 8, seat="simpuh", lean=4, nod=.05, e=FEAR).hands(-2, -1, F=(22, 34), B=(26, 22)).body(1.40, 1.80, lean=10, nod=.55)
        with layer(c, cf=tint(.84, .86, 1.0, sat=.9)):
            g.draw(c, u, e=e, mid=lambda k, j: folded(k, j.sh[0] + 15, j.sh[1] + 8, .62, -36))
        # the table above her: dark wood, a hem of cloth in the light
        c.drawRect(skia.Rect.MakeLTRB(-200, 300, 1300, 1012), P(shader=lin((0, 700), (0, 1012), ["#05060c", "#0d0f1c", "#1a1c2e"], [0, .7, 1])))
        hem = skia.Path()
        hem.moveTo(-200, 996)
        for i in range(24):
            x = -200 + i * 62
            hem.quadTo(x + 31, 1048, x + 62, 1010)
        hem.lineTo(1300, 990)
        hem.lineTo(-200, 990)
        hem.close()
        shape(c, hem, "#58628c", INK, 5)
        for x in (330, 860):
            c.drawLine(x, 1000, x, 1330, P(INK, 1, 34))
            c.drawLine(x, 1000, x, 1330, P("#241f2e", 1, 22))
    full(c, "#070b1c", .22 * (1 - op))
    vignette(c, .72)


# ================================================================= 3. title
def title(c, t, d, A):
    z = lerp(1.06, 1.16, smooth(t / d))
    fl = bump(t, .02, .06, .10, .34) + .7 * bump(t, .42, .46, .50, .80)

    def inside(k):
        glow(k, 540, 820, 190, "#fff0c0", .5)
        with layer(k, cf=tint(.10, .09, .14)):
            person(k, "wife", pose(x=522, y=948, s=.44, f=1, aF=(44, 96), nod=.4), NEUTRAL, t, 1)
            person(k, "girl_school", pose(x=566, y=950, s=.30, f=-1, nod=-.3), NEUTRAL, t, 3)
    cx, cy = 540, lerp(1086, 1070, smooth(t / d))
    halaman(c, cx, cy, z, t, "rain", .95, inside=inside)
    if fl > .02:
        flash(c, .42 * fl, "#dfe8ff")
    rain(c, t, 1.4, .75, .12, 9)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 820), (0, 1500), [C("#0a0f20", 0), C("#0a0f20", .86)])))
    title_words(c, t, ["SATU", "PAYUNG 2"], "Bawah bumbung dia", y=1290, t0=.10)
    vignette(c, .55)


# ================================================================= 4./5. what happened before
class Then:
    """Anchors for a scene of the earlier film: its words, at the times given here."""

    def __init__(self, end=9.0, **words):
        self.words, self.end = words, end

    def w(self, lid, word, n=1):
        return self.words[word]

    def s(self, lid):
        return 0.0

    def e(self, lid):
        return self.end

    def talk(self, lid, t):
        return 0.0


def memory(c, fn, k=1.0):
    """A scene from before: a little paler, with the soft white frame of an old photograph."""
    with layer(c, cf=tint(1.03, .985, .93, add=(.02, .015, .01), sat=.74)):
        fn(c)
    q = skia.Path()
    q.addRect(skia.Rect.MakeWH(W, H))
    q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(26, 26, W - 26, H - 26), 46, 46))
    q.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(q, P("#fff6e6", .96 * k))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(26, 26, W - 26, H - 26), 46, 46), P("#5a3a22", .5 * k, 5))


def dulu(c, t, d, A):
    a = "n03"
    tc = A.w(a, "Bila") - .16
    if t < tc:
        memory(c, lambda k: before.share(k, t + .5, tc + .5, Then(Dia=max(1.2, A.w(a, "masa") - .4))))
    else:
        u, tp = t - tc, A.w(a, "payungkan", n=2) - tc
        memory(c, lambda k: before.reveal(k, u, d - tc, Then(kami=-1.0, aku=min(.15, tp - 1.0), Sedang=tp + .55)))
    label(c, "SEBELUM INI", t, y=196)


def adik(c, t, d, A):
    memory(c, lambda k: before.child(k, t, d, A))


# ================================================================= 6. the paper
def cincin(c, x, y, r, q=1.0, phi=0.0, a=1.0):
    """A ring seen from above; q < 1: it stands up on its edge and wobbles."""
    c.save()
    c.translate(x, y)
    c.rotate(phi)
    oval(c, 5, 9 + 7 * (1 - q), r * 1.02, r * max(.22, q) * 1.02, "#000000", .22 * a)
    c.scale(1, max(.22, q))
    for col, w in ((INK, r * .50), ("#c98a1e", r * .31), ("#ffcf4d", r * .19)):
        c.drawCircle(0, 0, r, P(col, a, w))
    c.restore()
    c.save()
    c.translate(x, y)
    c.rotate(phi)
    y0 = -r * max(.22, q)
    g = poly([(0, y0 - 20), (17, y0 - 4), (0, y0 + 13), (-17, y0 - 4)])
    c.drawPath(g, P("#dff4ff", a))
    c.drawPath(g, P(INK, a, 5))
    c.restore()


def cerai(c, t, d, A):
    a = "n04"
    tk, tc, te = A.w(a, "aku"), A.w(a, "diceraikan"), A.e(a)
    baked(c, "cerai_tb", lambda k: (k.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (W, H), ["#56648a", "#36426a", "#1c2442"]))),
                                    [k.drawPath(poly([(x, 0), (x + w, 0), (x + w - 760, H), (x - 760, H)]), P("#ffffff", .05)) for x, w in ((620, 150), (860, 60), (1180, 260), (1560, 90))]))
    z = lerp(1.0, 1.09, smooth(t / d))
    dx, dy = drift(t, .8, 13)
    with cam(c, 540 + dx, lerp(960, 1010, smooth(t / d)) + dy, z):
        s = ease_out(prog(t, -.10, .72), 3)
        px, py, an = lerp(760, 540, s), lerp(-560, 770, s), lerp(13, -2.5, s)
        c.save()
        c.translate(px, py)
        c.rotate(an)
        c.drawRect(skia.Rect.MakeXYWH(-402, -556, 824, 1140), P("#000000", .30, blur=14))
        rect(c, -412, -570, 824, 1140, "#fdfbf4")
        c.drawRect(skia.Rect.MakeXYWH(-412, -570, 824, 1140), P(INK, 1, 7))
        c.drawCircle(0, -486, 34, P("#8a9bb5", 1, 7))
        c.drawPath(poly([(0, -508), (7, -492), (24, -490), (11, -478), (15, -461), (0, -470), (-15, -461), (-11, -478), (-24, -490), (-7, -492)]), P("#8a9bb5"))
        text(c, "SURAT CERAI", 0, -372, font("Baloo2-ExtraBold", 106), "#2b2f45")
        c.drawLine(-300, -336, 300, -336, P("#2b2f45", 1, 7))
        r = random.Random(4)
        for i in range(9):
            w = 640 if i % 3 != 2 else r.uniform(300, 480)
            rect(c, -320, -276 + i * 50, w, 15, "#c2c6d0", r=7)
        for x0, nm in ((-330, "Suami"), (50, "Isteri")):
            c.drawLine(x0, 372, x0 + 280, 372, P("#2b2f45", 1, 6))
            text(c, nm, x0 + 140, 424, font("Poppins-SemiBold", 36), "#6b7186")
        c.drawPath(spline([(-300, 340), (-262, 280), (-240, 356), (-206, 296), (-180, 352), (-142, 306), (-120, 346), (-70, 318)]), P("#1f3fa8", 1, 9))
        c.restore()
        out = ss(t, .80, 1.45)                                       # his hand pushed it over the table and is gone
        if out < 1:
            hx, hy = px + 250 + 520 * out, py - 520 - 620 * out
            big_hand(c, (hx + 460, hy - 720), (hx, hy), 56, ("#2c3654", .72))
        rx, ry = 662, 1086                                           # the place where she has to sign
        come = ss(t, tk - 1.05, tk - .10)
        back = ss(t, tc + .10, tc + 1.05)
        tremble = 5 * math.sin(t * 31) * (1 - back) * come
        x, y = lerp(180, rx, come) + tremble - 210 * back, lerp(2140, ry, come) + 620 * back
        u = t - (tc - .08)
        if u < 0:
            cincin(c, x - 4, y - 62, 47, .34, -24)
        else:                                                        # it dances on its edge and lies still
            k = math.exp(-2.6 * u)
            q = 1 - (.72 * k) * (.55 + .45 * abs(math.cos(u * (13 + 9 * u))))
            cincin(c, rx - 4, ry - 62, 47, q if u < 1.6 else 1, -24 + 300 * (1 - k))
        if come > 0 and back < 1:
            big_hand(c, (x - 330, y + 800), (x, y + 24 * back), 50, ("#7f5c8c", .60))
        v = t - (te + .20)                                           # one tear on the paper
        if v > -.45:
            fx, fy = 424, 1010
            if v < 0:
                k = (v + .45) / .45
                tear_drop(c, fx, lerp(300, fy, k * k), 24, 1)
            else:
                k = ease_out(prog(v, 0, .5), 3)
                oval(c, fx, fy, 50 * k, 42 * k, "#9fb2d8", .42)
                c.drawOval(skia.Rect.MakeLTRB(fx - 50 * k, fy - 42 * k, fx + 50 * k, fy + 42 * k), P("#6f83b3", .5, 5))
                for i in range(7):
                    an = i * .9 + .3
                    m = prog(v, 0, .32)
                    if m < 1:
                        c.drawCircle(fx + math.cos(an) * 110 * m, fy + math.sin(an) * 70 * m - 60 * math.sin(math.pi * m), 6 * (1 - m) + 2, P("#cfe4ff", 1 - m))
    full(c, "#0b1226", .16)
    vignette(c, .62)


# ================================================================= 7. away
def pergi(c, t, d, A):
    a = "a02"
    tq = A.w(a, "kenapa")
    v, T0, T1 = -78, -.7, d + .7
    mx = lambda q: 640 + v * q
    z = lerp(1.60, 1.78, smooth(t / d))
    dx, dy = drift(t, .8, 17)
    cx, cy = mx(t) + lerp(96, 40, smooth(t / d)) + dx, camy(z, 1306) + dy
    city(c, cx, cy, z, t, mode="end")
    with cam(c, cx, cy, z):
        with layer(c, cf=COLDT):
            # the other two walk the other way and do not look back
            w2 = Actor("woman", 918, f=1, y=GY - 26, s=SF * .94, e=SMUG).hands(-2, -1, F=(24, 78)).walk(T0, T1, 918 + 96 * (T1 - T0))
            h2 = Actor("hub_rich", 842, f=1, y=GY - 26, s=SH * .94, e=COLD).walk(T0, T1, 842 + 96 * (T1 - T0))
            w2.draw(c, t)
            h2.draw(c, t)
            hand = lambda q: Wd(mx(q) + 66, 1058 + 2 * math.sin(q * 5))
            lk = ss(t, tq - .55, tq - .15) * (1 - .0)
            w = Actor("wife", mx(T0), f=-1, e=SAD, nod=.25).walk(T0, T1, mx(T1)).hands(-2, -1, F=hand, B=(16, 118)).hold("B", lambda k, x, y: beg(k, x, y - 4, .86))
            w.feel(tq + .2, HURT).feel(A.e(a) + .1, CRY).body(tq, tq + .5, nod=.55)
            g = Actor("girl_school", mx(T0) + 118, f=-1, y=GY + 8, e=SAD).walk(T0, T1, mx(T1) + 118).hands(-2, -1, F=(34, 36), B=hand).hold("F", tied(.80, 16))
            g.feel(tq - .5, ex(mc=-.3, ba=.95, by=.3, well=.8, eye=1.08))
            w.draw(c, t)
            g.draw(c, t, A.talk(a, t), turn=lerp(-.78, .62, lk))
        rain(c, t, .5, .4, .12, 9)
    vignette(c, .58)


# ================================================================= 8. the old house
def paku(c, x, y):
    """The nail the umbrella hangs on."""
    c.drawLine(x - 2, y, x + 13, y - 5, P(INK, 1, 11))
    c.drawLine(x - 2, y, x + 13, y - 5, P("#aeb6c2", 1, 5))


NAIL = (700, 716)


def lampu(c, x, y, a=1.0, t=0.0):
    """Oil lamp on the floor."""
    fl = .92 + .08 * math.sin(t * 9) + .05 * math.sin(t * 23)
    glow(c, x, y - 60, 380, "#ffb75c", .62 * a * fl)
    rect(c, x - 24, y - 20, 48, 20, "#7a5a3a", r=5)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 24, y - 20, 48, 20), 5, 5, P(INK, 1, 4.6))
    q = skia.Path()
    q.moveTo(x - 15, y - 22)
    q.cubicTo(x - 34, y - 52, x - 12, y - 70, x - 11, y - 98)
    q.lineTo(x + 11, y - 98)
    q.cubicTo(x + 12, y - 70, x + 34, y - 52, x + 15, y - 22)
    q.close()
    c.drawPath(q, P("#fff3cf", .38))
    f = skia.Path()
    f.moveTo(x - 8, y - 32)
    f.quadTo(x - 12, y - 52, x + 2 * math.sin(t * 11), y - 74 * fl)
    f.quadTo(x + 12, y - 52, x + 8, y - 32)
    f.close()
    c.drawPath(f, P("#ffb02e", a))
    oval(c, x, y - 40, 5, 9, "#fff6c8", a)
    c.drawPath(q, P(INK, 1, 4.6))


def pulang(c, t, d, A):
    a = "n05"
    tb, tk, tp, te = A.w(a, "beg") - .55, A.w(a, "seorang") - .10, A.w(a, "dan") - .10, A.e(a)
    # the camera goes from one thing to the next: the bag, the child, the umbrella
    X = kf(t, (tb - .55, 430), (tb + .30, 520), (tk - .30, 526), (tk + .40, 432), (tp - .05, 440), (tp + .85, 648))
    Z = kf(t, (tb - .55, 1.46), (tb + .30, 2.45), (tk - .30, 2.52), (tk + .40, 2.20), (tp - .05, 2.26), (tp + .85, 2.02), (d, 2.10))
    Y = kf(t, (tb - .55, camy(1.46, 1300)), (tb + .30, 1118), (tk - .30, 1112), (tk + .40, 1004), (tp - .05, 1000), (tp + .85, 886))
    dx, dy = drift(t, .7, 19)
    hut(c, X + dx, Y + dy, Z, t, True, False)
    with cam(c, X + dx, Y + dy, Z):
        kita(c, 566, 742, .50, -3)
        paku(c, *NAIL)
        put = tb + .42
        give = tp - .06
        hung = tp + 1.12
        w = Actor("wife", 300, f=1, e=SAD, nod=.15).hands(-2, -1, F=(22, 112)).hold("F", lambda k, x, y: beg(k, x, y - 4, .92), -9, put)
        w.walk(-.80, max(.55, tb - .60), 492).body(tb - .45, tb + .15, lean=17, hip=.80, nod=.5).hands(tb - .45, tb + .20, F=(40, 112))
        w.body(put, put + .50, lean=0, hip=1.0, nod=.2).hands(put, put + .45, F=(8, 118)).turn(tk - .50, -1).hands(tk - .20, tk + .30, F=(92, 84)).feel(tk - .1, ex(mc=.18, ba=.75, well=.7, blush=.5, eye=.9))
        w.body(tk - .2, tk + .3, nod=.45, lean=5).hands(tk + .35, tk + .70, F=(100, 90)).hands(tk + .70, tk + 1.05, F=(90, 84))
        w.hands(give - .34, give, F=(94, 118)).hold("F", lambda k, x, y: folded(k, x, y - 72 * ss(t, give + .42, hung - .12), .92, lerp(-10, 4, ss(t, give, give + .5))), give, hung).turn(give + .06, 1)
        w.walk(give + .20, give + .92, 612).body(give + .1, give + .5, lean=0, nod=0).hands(give + .42, hung - .08, B=Wd(NAIL[0] + 1, NAIL[1] + 122)).body(give + .4, give + 1.0, nod=-.35)
        w.hands(hung + .05, hung + .60, B=(20, 114)).body(hung + .1, hung + .6, nod=.1)
        g = Actor("girl_school", 176, f=1, y=GY + 16, e=SAD).hands(-2, -1, F=(30, 38), B=(24, 50)).walk(-.80, max(.75, tb - .35), 372).hold("F", tied(.80, 12), -9, give)
        g.feel(tk + .1, ex(mc=.12, ba=.8, well=.6, eye=1.0)).body(tk, tk + .4, nod=-.30).hands(give + .02, give + .45, F=(8, 116), B=(-2, 118)).body(give + .3, give + .8, nod=-.5)
        with layer(c, cf=tint(.93, .90, .96, sat=.92)):
            if t >= put:
                beg(c, 540, GY - 126, .92)
            if t >= hung:
                k = t - hung
                c.save()
                c.translate(NAIL[0] + 6, NAIL[1] - 4)
                c.rotate(7 * math.exp(-2.2 * k) * math.sin(k * 9))
                folded(c, -5, 54, .92, 4)
                c.restore()
            g.draw(c, t)
            w.draw(c, t)
        glow(c, 300, 760, 520, "#5f7fc0", .22)
    vignette(c, .60)


# ================================================================= 9. she thinks nobody hears it
def tangis(c, t, d, A):
    a = "n06"
    tc = A.w(a, "anak") - .10
    k = smooth(prog(t, tc - .35, tc + .75))                          # from her back to the face beside her
    z = lerp(lerp(1.72, 1.92, smooth(t / tc)), 3.35, k)
    dx, dy = drift(t, .7, 23)
    cx, cy = lerp(520, 292, k) + dx, lerp(lerp(1010, 1022, smooth(t / tc)), 1158, k) + dy
    hut(c, cx, cy, z, t, True, True)
    with cam(c, cx, cy, z):
        c.drawPath(poly([(110, 1190), (270, 1190), (560, 1480), (240, 1480)]), P("#9fbcf5", .13))
        kita(c, 566, 742, .50, -3)
        paku(c, *NAIL)
        folded(c, NAIL[0] - 6, NAIL[1] + 50, .92, 3)
        lampu(c, 860, GY + 6, .85, t)
        sob = 3.4 * abs(math.sin(t * 5.2)) + 1.2 * math.sin(t * 11)
        with layer(c, cf=tint(.86, .88, 1.02, sat=.92)):
            w = Actor("wife", 642, f=1, y=GY - 4, seat="simpuh", e=ex(happy=-1.15, mc=-.55, mw=.26, ba=1, tear=1, blush=.6)).hands(-2, -1, F=(25, -40), B=(30, -30))
            w.draw(c, t, lean=9 + sob * .7, nod=.75, tilt=5)
            hx, hy = 520 - 320 + 100, GY + 24 - 46 - 37              # her face on the pillow
            open_ = ss(t, tc + .75, tc + 1.25)
            e = ekf(t, (tc + .75, ex(happy=-1.15, mc=-.05, mw=.16, ba=.3, blush=.2)), (tc + 1.25, ex(happy=0, eye=.92, mc=-.35, mw=.18, ba=.9, by=.15, well=1, blush=.35)))
            bed(c, t, "girl_school", 520, GY + 24, e=e, hospital=False, hand=False, rug="#6f8fbf", sheet="#f1ead9")
            r = 56 * .74 * 1.14
            tr = prog(t, tc + 1.35, tc + 2.35)
            if tr > 0:                                               # it runs down to the pillow, not to the chin
                x0, y0, y1 = hx + .12 * r, hy + .36 * r, hy + 1.02 * r
                y = lerp(y0, y1, smooth(tr))
                c.drawLine(x0, y0, x0 + 1, y, P("#8fd3ff", .6, 4.4))
                tear_drop(c, x0 + 1, y, 4.6, 1)
                oval(c, x0 + 1, y1 + 5, 9 * ss(tr, .85, 1), 4 * ss(tr, .85, 1), "#a9c6e8", .8)
        glow(c, 860, 1150, 460, "#ffb75c", .16)
    full(c, "#0a1230", .20)
    vignette(c, .70)


# ================================================================= 10. and gets up
def api(c, x, y, s, t, seed=0):
    """Fire: three moving tongues."""
    for col, k, w in (("#ff7a1f", 1.0, 1.0), ("#ffb02e", .74, .72), ("#fff0a8", .46, .42)):
        q = skia.Path()
        q.moveTo(x - 62 * s * w, y)
        for i in range(3):
            u0, u1 = -62 + i * 41.3, -62 + (i + 1) * 41.3
            h = (112 + 34 * math.sin(t * (9 + i * 2.3) + i * 2 + seed) + 18 * math.sin(t * 21 + i)) * k * s * (1.25 if i == 1 else .85)
            m = (u0 + u1) / 2 + 9 * math.sin(t * 7 + i * 1.7 + seed)
            q.quadTo(x + (u0 - 3) * s * w, y - h * .5, x + m * s * w, y - h)
            q.quadTo(x + (u1 + 3) * s * w, y - h * .45, x + u1 * s * w, y)
        q.close()
        c.drawPath(q, P(col, .95))


def dapur(c, t, d):
    """Before sunrise: a match, a fire under the steamer."""
    full(c, shader=lin((0, 0), (0, H), ["#0c0f1f", "#1c1622", "#2a1a18"]))
    lit = ss(t, .30, .85)
    z = lerp(1.0, 1.08, smooth(t / d))
    with cam(c, 540, 1010, z):
        glow(c, 540, 1240, 900, "#ff8a2a", .75 * lit * (.93 + .07 * math.sin(t * 13)))
        for i in range(11):
            c.drawLine(-60 + i * 120, 0, -60 + i * 120, 1330, P("#000000", .20, 7))
        for x in (238, 842):                                         # stones that carry the pot
            q = skia.Path()
            q.addRoundRect(skia.Rect.MakeXYWH(x - 92, 1130, 184, 250), 40, 40)
            shape(c, q, mixc("#3a2a2c", "#a4593a", .75 * lit), INK, 11)
        for i, (x0, x1) in enumerate(((330, 700), (420, 780), (300, 640))):
            y = 1360 - i * 24
            c.drawLine(x0, y + 12 * (i % 2), x1, y - 18 * (i % 2), P(INK, 1, 46))
            c.drawLine(x0, y + 12 * (i % 2), x1, y - 18 * (i % 2), P(mixc("#4a332a", "#b0683a", .6 * lit), 1, 32))
        if lit > 0:
            c.save()
            c.translate(540, 1330)
            c.scale(lerp(.3, 1.9, lit), lerp(.2, 1.75, lit))
            api(c, 0, 0, 1.0, t)
            c.restore()
        # steamer, two storeys
        for y, h, w in ((900, 230, 470), (690, 200, 440)):
            r0 = skia.Rect.MakeXYWH(540 - w / 2, y, w, h)
            c.drawRoundRect(r0, 26, 26, P(shader=lin((540 - w / 2, 0), (540 + w / 2, 0), ["#59606f", "#c3cad6", "#6a7180"], [0, .38, 1])))
            c.drawRect(skia.Rect.MakeXYWH(540 - w / 2, y + h - 60, w, 60), P(shader=lin((0, y + h - 60), (0, y + h), [C("#ff9a3a", 0), C("#ff9a3a", .55 * lit)])))
            c.drawRoundRect(r0, 26, 26, P(INK, 1, 11))
            c.drawLine(540 - w / 2 + 8, y + 34, 540 + w / 2 - 8, y + 34, P(INK, .55, 6))
        lid = skia.Path()
        lid.moveTo(306, 694)
        lid.quadTo(540, 560, 774, 694)
        lid.close()
        shape(c, lid, "#aab2c0", INK, 11)
        c.drawCircle(540, 612, 24, P("#3a2a2c"))
        c.drawCircle(540, 612, 24, P(INK, 1, 9))
        hx, hy = lerp(420, 60, ss(t, .85, 1.35)), lerp(1300, 1500, ss(t, .85, 1.35))              # her hand with the match
        m = 1 - ss(t, .85, 1.1)
        c.drawLine(hx, hy, hx + 74, hy - 40, P(INK, 1, 17))
        c.drawLine(hx, hy, hx + 74, hy - 40, P("#e8cf9a", 1, 9))
        if m > 0:
            glow(c, hx + 78, hy - 60, 260, "#ffc66a", .9 * m)
            c.save()
            c.translate(hx + 78, hy - 40)
            c.scale(.34 * m, .5 * m)
            api(c, 0, 0, 1.0, t * 1.3, 2)
            c.restore()
        big_hand(c, (hx - 520, hy + 470), (hx - 16, hy + 14), 58, ("#7f5c8c", .55))
        for i in range(16):                                          # sparks
            r = random.Random(i)
            k = (t * r.uniform(.5, .9) + r.random()) % 1
            c.drawCircle(540 + r.uniform(-200, 200) + 60 * math.sin(k * 5 + i), 1250 - 760 * k, 5 * (1 - k) + 1.5, P("#ffc66a", lit * (1 - k)))
        for i in range(3):
            steam(c, 420 + i * 120, 600, t + i, 2.4, .5 * lit, seed=i)
    vignette(c, .60)


KUIH = (("#8fbf6a", "#b9dd95"), ("#f2a3ae", "#ffd0d6"), ("#f7c948", "#ffe89a"))


def uli(c, t, d):
    """Her hands roll one after the other; the tray fills up."""
    full(c, shader=lin((0, 0), (0, H), ["#8a5b38", "#a9744a", "#7a4d2e"]))
    for i in range(9):
        c.drawLine(-20 + i * 140, 0, 20 + i * 134, H, P("#4a2c18", .45, 7))
    glow(c, 860, 160, 900, "#ffd9a0", .55)
    with cam(c, 540, 960, lerp(1.10, 1.02, smooth(t / d))):
        rr = skia.Rect.MakeXYWH(120, 330, 840, 560)
        c.drawRoundRect(skia.Rect.MakeXYWH(130, 352, 840, 560), 60, 60, P("#000000", .30, blur=16))
        c.drawRoundRect(rr, 60, 60, P("#dfe6ec"))
        c.drawRoundRect(rr, 60, 60, P(INK, 1, 11))
        lf = skia.Rect.MakeXYWH(158, 366, 764, 488)
        c.drawRoundRect(lf, 40, 40, P(shader=lin((158, 0), (922, 0), ["#3f8a4a", "#69b35f", "#3f8a4a"], [0, .5, 1])))
        for i in range(12):
            c.drawLine(190 + i * 64, 370, 176 + i * 64, 850, P("#2e6b3a", .5, 4))
        c.drawRoundRect(lf, 40, 40, P(INK, .7, 5))
        per = max(.16, (d - .1) / 8)
        n = 7 + (t + .1) / per
        for i in range(15):
            k = clamp(n - i)
            if k <= 0:
                continue
            x, y = 250 + (i % 5) * 145, 460 + (i // 5) * 150
            s = back_out(k, 2.6)
            fx, fy = lerp(540, x, ease_out(k, 2)), lerp(1130, y, ease_out(k, 2)) - 70 * math.sin(math.pi * k)
            oval(c, fx + 5, fy + 14, 56 * s, 46 * s, "#000000", .24)
            c.drawCircle(fx, fy, 54 * s, P(KUIH[i % 3][0]))
            c.drawCircle(fx - 14, fy - 16, 24 * s, P(KUIH[i % 3][1], .85))
            c.drawCircle(fx, fy, 54 * s, P(INK, 1, 7))
        an = t * 13
        bx, by = 540 + 26 * math.cos(an), 1108 + 16 * math.sin(an)   # the next one between her palms
        for i in range(16):
            r = random.Random(i + 40)
            c.drawCircle(540 + r.gauss(0, 260), 1200 + r.gauss(0, 100), r.uniform(4, 13), P("#fff3dc", .75))
        big_hand(c, (1240, 1900), (590 - 10 * math.cos(an), 1196 - 8 * math.sin(an)), 74, ("#7f5c8c", .46))
        c.drawCircle(bx, by, 50, P(KUIH[int(n) % 3][0]))
        c.drawCircle(bx - 12, by - 14, 20, P(KUIH[int(n) % 3][1], .85))
        c.drawCircle(bx, by, 50, P(INK, 1, 7))
        big_hand(c, (-160, 1900), (486 + 22 * math.cos(an), 1168 + 14 * math.sin(an)), 74, ("#7f5c8c", .46))
    vignette(c, .46, "#2a1408")


def tong(c, x, y, s=1.0):
    """The tin for the money; (x, y) = its bottom."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rect(c, -44, -86, 88, 86, "#d8574a")
    rect(c, -44, -60, 88, 34, "#fff3d6")
    text(c, "DUIT", 0, -34, font("Baloo2-ExtraBold", 27), "#c5333c")
    c.drawRect(skia.Rect.MakeXYWH(-44, -86, 88, 86), P(INK, 1, 6))
    oval(c, 0, -86, 44, 11, "#7a2f2a")
    c.drawOval(skia.Rect.MakeLTRB(-44, -97, 44, -75), P(INK, 1, 6))
    c.restore()


def gerai(c, t, x=330, back=True):
    """Her stall under the old red umbrella (back = what stands behind her, otherwise the table in front of her)."""
    if back:
        umbrella(c, x - 122, GY - 172, 1.86, 4 + .5 * math.sin(t * 1.3), "old")
        c.drawLine(x - 118, GY - 216, x - 135, GY + 14, P(INK, 1, 17))
        c.drawLine(x - 118, GY - 216, x - 135, GY + 14, P("#cfd3da", 1, 7.4))
    else:
        kuih_table(c, x, GY + 22)
        tong(c, x + 196, GY + 20, .74)


def jual(c, t, d):
    """Morning light, first customer, first coins."""
    cx, cy, z = push(t, d, (430, 452), (1.62, 1.50), feet=1300, seed=29)
    kampung(c, "dawn", cx, cy, z, t + 30)
    with cam(c, cx, cy, z):
        with layer(c, cf=WARMT):
            gerai(c, t)
            w = Actor("wife_apron", 366, f=1, y=GY - 16, e=TIRED).hands(-2, -1, F=(44, -50), B=(70, 88)).hands(.15, .55, F=(84, 62)).feel(.25, WARM)
            w.hands(.95, 1.35, F=(98, 34)).body(.9, 1.3, nod=.3)
            n = Actor("mother", 640, f=-1, e=SMILE).walk(-.9, .35, 590).hands(.35, .80, F=(96, 72))
            n.draw(c, t)
            w.draw(c, t)
            gerai(c, t, back=False)
            for i in range(4):                                       # coins into the tin
                k = prog(t, .85 + i * .13, 1.30 + i * .13)
                if 0 < k < 1:
                    x, y = lerp(n.j.hF[0], 526, k), lerp(n.j.hF[1], GY - 46, k * k) - 26 * math.sin(math.pi * k)
                    c.drawCircle(x, y, 9, P("#ffcf4d"))
                    c.drawCircle(x, y, 9, P(INK, 1, 3.6))
            g = Actor("girl_school", 196, f=1, y=GY + 16, e=SMILE).hands(-2, -1, F=(44, 20), B=(38, 26)).hold("F", lambda k, x, y: plate(k, x + 6, y - 4, .42, None))
            g.draw(c, t)
        dust(c, t, 26, .7, col="#fff0c0")
    vignette(c, .40, "#3a2410")


def kuih(c, t, d, A):
    a = "n07"
    t1, t2 = A.w(a, "tetap") + .10, A.w(a, "Jadi") + .55
    t2 = min(t2, A.w(a, "bangun"))
    t3 = A.w(a, "dan") - .16
    if t < t1:
        dapur(c, t, t1)
    elif t < t3:
        uli(c, t - t1, t3 - t1)
    else:
        jual(c, t - t3, d - t3)


# ================================================================= 11. another rich man
def roda(c, t, d):
    """The front wheel of a white car comes through a puddle and stops."""
    stop = min(1.15, d * .78)
    u = ease_out(prog(t, -.25, stop), 2.4)
    x = lerp(-420, 520, u)
    dip = 12 * bump(t, stop - .28, stop - .02, stop + .02, stop + .34)
    baked(c, "roda_bg", lambda k: kampung(k, "day", 300, 1010, 2.3, 0), blur=10)
    y0 = 1330
    c.drawRect(skia.Rect.MakeLTRB(0, y0 - 40, W, H), P(shader=lin((0, y0 - 40), (0, H), ["#d9bd90", "#b08d5e", "#6f5537"])))
    oval(c, 560, y0 + 30, 560, 78, "#8fb7cf")
    oval(c, 520, y0 + 22, 470, 54, "#cfe8f2", .8)
    c.save()
    c.translate(0, dip)
    body = skia.Path()                                               # just the lower front corner of the car
    body.moveTo(x - 1500, 640)
    body.lineTo(x + 60, 640)
    body.cubicTo(x + 330, 660, x + 560, 740, x + 640, 860)
    body.cubicTo(x + 700, 960, x + 690, 1080, x + 640, 1132)
    body.lineTo(x + 392, 1132)
    body.cubicTo(x + 380, 700, x - 380, 700, x - 392, 1132)
    body.lineTo(x - 1500, 1132)
    body.close()
    c.drawPath(body, P(shader=lin((0, 640), (0, 1140), ["#ffffff", "#eef0f2", "#bfc6cf"], [0, .55, 1])))
    c.save()
    c.clipPath(body, doAntiAlias=True)
    c.drawPath(spline([(x - 1500, 800), (x - 300, 770), (x + 200, 760), (x + 660, 880)]), P("#d9ac45", 1, 13))
    c.drawPath(spline([(x - 1500, 700), (x - 200, 676), (x + 260, 700), (x + 520, 780)]), P("#ffffff", .9, 26))
    c.restore()
    c.drawPath(body, P(INK, 1, 15))
    lamp = skia.Path()
    lamp.addOval(skia.Rect.MakeLTRB(x + 492, 800, x + 640, 896))
    shape(c, lamp, "#fff6cf", INK, 12)
    c.restore()
    r = 318
    cy = y0 - r + 44
    c.drawCircle(x, cy, r, P("#24242c"))
    c.drawCircle(x, cy, r, P(INK, 1, 14))
    c.drawCircle(x, cy, r * .70, P(shader=lin((x - r, cy - r), (x + r, cy + r), ["#f4f7fa", "#aeb7c4", "#eef2f6"], [0, .5, 1])))
    c.drawCircle(x, cy, r * .70, P(INK, 1, 12))
    rot = (x + 420) / r
    for i in range(5):
        a = rot + i * 2 * math.pi / 5
        for sg in (-1, 1):
            c.drawLine(x + math.cos(a) * 34, cy + math.sin(a) * 34, x + math.cos(a + sg * .20) * r * .64, cy + math.sin(a + sg * .20) * r * .64, P(INK, 1, 30))
            c.drawLine(x + math.cos(a) * 34, cy + math.sin(a) * 34, x + math.cos(a + sg * .20) * r * .64, cy + math.sin(a + sg * .20) * r * .64, P("#d5dce5", 1, 16))
    c.drawCircle(x, cy, 58, P("#d9ac45"))
    c.drawCircle(x, cy, 58, P(INK, 1, 11))
    v = 1 - prog(t, .1, stop + .1)
    for i in range(44):                                              # water leaps from under the tyre
        q = random.Random(i)
        k = (t * q.uniform(1.5, 2.3) + q.random()) % 1
        a = q.uniform(-2.75, -.4)
        L = q.uniform(120, 430) * (.35 + .65 * v)
        px, py = x + 40 + math.cos(a) * L * k, y0 + 6 + math.sin(a) * L * k * .9 + 330 * k * k
        c.drawCircle(px, py, 11 * (1 - k) + 2, P("#e6f4fb", .95 * (1 - k) * min(1, .15 + 1.6 * v)))
    for i in range(3):
        k = (t * .8 + i / 3) % 1
        c.drawOval(skia.Rect.MakeLTRB(x - 200 - 240 * k, y0 + 24 - 34 * k, x + 200 + 240 * k, y0 + 24 + 34 * k), P("#ffffff", .5 * (1 - k), 5))
    vignette(c, .34)


def flare(c, x, y, a):
    """Sun in the lens."""
    glow(c, x, y, 620, "#ffe9b0", .95 * a)
    glow(c, x, y, 190, "#fffdf0", 1.0 * a)


def datang(c, t, d, A):
    a = "n08"
    t1, tb = A.w(a, "seorang") - .30, A.w(a, "Bukan")
    if t < t1:
        roda(c, t, t1)
        return
    u, D = t - t1, d - t1
    up = smooth(prog(u, .50, max(1.5, tb - t1 + .25)))
    z = lerp(3.0, 2.55, up)
    dx, dy = drift(t, .7, 27)
    cx, cy = lerp(560, 540, up) + dx, lerp(1196, 872, up) + dy
    baked(c, "datang_bg", lambda k: kampung(k, "day", 700, 980, 1.7, 0), y=lerp(-330, 0, up), h=H + 330, blur=9)
    with cam(c, cx, cy, z):
        c.save()
        c.translate(842, GY + 14)
        c.scale(1.18, 1.18)
        car(c, 0, 0, 1.0, 1, .3, 0, "#f7f5f0", .9)
        c.restore()
        c.drawRect(skia.Rect.MakeLTRB(100, GY + 4, 1200, GY + 400), P(shader=lin((0, GY), (0, GY + 200), ["#dcc095", "#a98a5e"])))
        step = ss(u, .02, .42)
        b = Actor("bos", 540, f=-1, e=KIND).hands(-2, -1, F=(8, 116), B=(14, 114))
        fix = bump(u, .75, 1.15, 1.35, 1.80)                         # he buttons his jacket on the way up
        b.hands(.70, 1.10, F=(26, 60)).hands(1.35, 1.80, F=(10, 116)).feel(max(1.0, tb - t1 - .1), CHARM)
        b.draw(c, u, lF=(lerp(44, 12, step), lerp(-46, 0, step)), fp=(lerp(-24, 0, step), 0), tilt=-3 * up)
        if u < 1.1:
            for i in range(9):                                       # a little dust where the shoe lands
                q = random.Random(i + 9)
                k = prog(u, .40, .40 + q.uniform(.35, .75))
                if 0 < k < 1:
                    c.drawCircle(526 + q.uniform(-34, 40) * (1 + k), GY - 2 - 20 * k * q.random(), 5 + 9 * k, P("#f3e0be", .55 * (1 - k)))
    flare(c, 930, lerp(-500, 430, up), .85 * up * (.94 + .06 * math.sin(t * 2.2)))
    vignette(c, .40)


# ================================================================= 12. what he says about her smile
def tepi_jalan(c, cx, cy, z, t, mood, carx=1010):
    kampung(c, mood, cx, cy, z, t + 20)
    with cam(c, cx, cy, z):
        if carx:
            car(c, carx, 1236, .84, -1, .4, 0, "#f4f1ea")


def bola(c, x, y, bite=0.0, col=0, s=1.0):
    """One kuih between two fingers; bite 0..1."""
    c.save()
    q = skia.Path()
    q.addCircle(x, y, 15 * s)
    if bite > 0:
        h = skia.Path()
        h.addCircle(x + 13 * s, y - 9 * s, 12 * s * bite)
        q = skia.Op(q, h, skia.PathOp.kDifference_PathOp)
    c.drawPath(q, P(KUIH[col][0]))
    c.drawPath(q, P(INK, 1, 4.4 * s))
    c.restore()


def manis(c, t, d, A):
    a = "b01"
    ts, tt, tl, te = A.w(a, "sedap"), A.w(a, "Tapi"), A.w(a, "lagi"), A.e(a)
    cx, cy, z = push(t, d, (506, 496), (1.66, 1.92), feet=1326, seed=33)
    tepi_jalan(c, cx, cy, z, t, "day")
    with cam(c, cx, cy, z):
        gerai(c, t)
        eat = -.05
        b = Actor("bos", 634, f=-1, e=KIND, lean=2).hands(-2, -1, F=(56, 44), B=(14, 110)).hands(eat, eat + .34, F=(27, -38)).hold("F", lambda k, x, y: bola(k, x - 6, y - 9, 1.0 if t > eat + .45 else 0, 1), -9, ts + .55)
        b.hands(ts - .30, ts + .10, F=(66, 30)).feel(ts - .2, SMILE).body(ts - .1, ts + .2, nod=.35).body(ts + .2, ts + .5, nod=0).hands(ts + .5, ts + .9, F=(20, 104))
        b.body(tt - .1, tt + .5, lean=8, tilt=5).feel(tt, CHARM).hands(tt + .1, tt + .6, F=(80, 74)).feel(tl, ex(happy=.55, mc=.75, mw=.34, smirk=.4, blush=.35))
        w = Actor("wife_apron", 366, f=1, y=GY - 16, e=WARM).hands(-2, -1, F=(70, 86), B=(64, 90)).feel(ts, SMILE).feel(tt + .5, ex(by=.4, ba=.2, mc=.2, mw=.2, eye=1.1, blush=.6))
        w.feel(tl + .05, SHY).hands(tl - .05, tl + .42, F=(26, -40)).body(tl, tl + .5, nod=.45, tilt=-6).body(te + .1, te + .6, tilt=-3)
        b.draw(c, t, A.talk(a, t))
        w.draw(c, t)
        gerai(c, t, back=False)
        pk = ss(t, .5, .95)
        g = Actor("girl_school", 138, f=1, y=GY + 18, e=SMILE).hands(-2, -1, F=(20, 96), B=(16, 100)).feel(tl + .2, LAUGH)
        g.draw(c, t, lean=lerp(0, 9, pk), tilt=5 * pk)
        q = prog(t, tl + .12, tl + 1.0)
        if 0 < q < 1:
            sparkle(c, 404, 828, 26 * math.sin(math.pi * q), 1, "#fff3c0", 40 * q)
            sparkle(c, 424, 872, 15 * math.sin(math.pi * q), 1, "#fff3c0", -30 * q)
        dust(c, t, 18, .5, col="#fff6d0")
    vignette(c, .38)


# ================================================================= 13. every morning
def beg_sekolah(c, x, y, s=1.0):
    """A new school bag, (x, y) = its loop."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(quad((-15, 14), (0, -14), (15, 14)), P(INK, 1, 13))
    c.drawPath(quad((-15, 14), (0, -14), (15, 14)), P("#2e7fb0", 1, 6))
    r = skia.Rect.MakeXYWH(-46, 10, 92, 108)
    c.drawRoundRect(r, 24, 24, P("#3f9fd6"))
    c.drawRoundRect(skia.Rect.MakeXYWH(-34, 58, 68, 48), 12, 12, P("#7cc6ee"))
    c.drawRoundRect(skia.Rect.MakeXYWH(-34, 58, 68, 48), 12, 12, P(INK, 1, 4.6))
    c.drawPath(quad((-46, 44), (0, 60), (46, 44)), P(INK, 1, 5))
    heart(c, 0, 82, 11, "#ff5d73")
    c.drawRoundRect(r, 24, 24, P(INK, 1, 6))
    c.restore()


def borong(c, t, d):
    """First: he buys it all."""
    cx, cy, z = push(t, d, (494, 510), (1.50, 1.58), feet=1300, seed=35)
    tepi_jalan(c, cx, cy, z, t, "dawn")
    with cam(c, cx, cy, z):
        with layer(c, cf=WARMT):
            gerai(c, t)
            b = Actor("bos", 640, f=-1, e=SMILE).hands(-2, -1, F=(60, 40), B=(52, 60)).hands(.10, .55, F=(98, 22)).hold("F", lambda k, x, y: envelope(k, x - 16, y - 4, .62, -8), -9, .62)
            b.feel(.5, LAUGH).hands(.7, 1.1, F=(62, 60), B=(58, 72))
            w = Actor("wife_apron", 366, f=1, y=GY - 16, e=ex(by=.6, eye=1.2, mc=.3, mw=.24, mo=.2, blush=.5)).hands(-2, -1, F=(70, 80), B=(64, 88)).hands(.22, .62, F=(92, 40)).feel(.55, ex(happy=1, mc=.9, mw=.34, blush=.8))
            w.hands(.62, 1.0, F=(30, 44), B=(26, 52))
            b.draw(c, t)
            w.draw(c, t)
            gerai(c, t, back=False)
            g = Actor("girl_school", 176, f=1, y=GY + 18, e=JOY).hands(-2, -1, F=(12, 112), B=(6, 114)).hands(.45, .80, F=(34, -58), B=(20, -62)).feel(.45, LAUGH)
            g.draw(c, t, hy=-10 * abs(math.sin(max(0, t - .6) * 7)))
        for i in range(3):                                           # three stacked boxes on his arm
            k = prog(t, .85 + i * .13, 1.15 + i * .13)
            if k > 0:
                x, y = lerp(330 + 92 * (i - 1), 556, smooth(k)), lerp(GY - 190, GY - 236 - i * 34, smooth(k)) - 90 * math.sin(math.pi * k)
                r = skia.Rect.MakeXYWH(x - 42, y - 32, 84, 32)
                c.drawRoundRect(r, 6, 6, P("#fff3d6"))
                c.drawLine(x, y - 32, x, y, P(KUIH[i][0], 1, 12, "butt"))
                c.drawRoundRect(r, 6, 6, P(INK, 1, 5))
        dust(c, t, 18, .6, col="#fff0c0")
    vignette(c, .36, "#3a2410")


def hadiah(c, t, d):
    """Second: something for the child."""
    cx, cy, z = push(t, d, (470, 486), (1.92, 2.04), feet=1336, seed=37)
    tepi_jalan(c, cx, cy, z, t, "day", 1030)
    with cam(c, cx, cy, z):
        b = Actor("bos", 588, f=-1, e=SMILE, lean=14, hip=.86).hands(-2, -1, F=(64, 78), B=(56, 86)).hold("F", lambda k, x, y: beg_sekolah(k, x, y, .66), -9, .55).feel(.3, LAUGH).hands(.60, 1.0, F=(76, 40))
        w = Actor("wife_apron", 292, f=1, y=GY - 12, e=ex(mc=.3, ba=.5, by=.3, blush=.6)).hands(-2, -1, F=(26, 48), B=(22, 56)).feel(.5, MOVED)
        g = Actor("girl_school", 446, f=1, y=GY + 16, e=ex(by=.8, eye=1.25, mc=.4, mo=.35, mw=.24)).hands(-2, -1, F=(56, 34), B=(50, 40)).hold("F", lambda k, x, y: beg_sekolah(k, x - 5, y - 26, .66), .55, 99, where="over")
        g.hands(.60, .95, F=(28, 62), B=(22, 66)).feel(.55, LAUGH).body(.6, .9, tilt=8)
        w.draw(c, t)
        b.draw(c, t)
        g.draw(c, t, hy=-9 * abs(math.sin(max(0, t - .8) * 7)))
        dust(c, t, 16, .5, col="#fff6d0")
    vignette(c, .36)


def ayun(c, t, d):
    """Third: the way home, and the child flies between their hands."""
    v = 104
    x = lambda q: 340 + v * q
    z = 1.62
    dx, dy = drift(t, .7, 39)
    cx, cy = x(t) + 124 + dx, camy(z, 1306) + dy
    kampung(c, "dawn", cx, cy, z, t + 50)
    with cam(c, cx, cy, z):
        with layer(c, cf=WARMT):
            T0, T1 = -.6, d + .6
            up = bump(t, .30, .70, .86, 1.24) + bump(t, 1.55, 1.95, 2.11, 2.49)
            left = lambda q: Wd(x(q) + 60, 1040 - 26 * up)
            right = lambda q: Wd(x(q) + 188, 1040 - 26 * up)
            b = Actor("bos", x(T0), f=1, e=LAUGH).walk(T0, T1, x(T1)).hands(-2, -1, F=left)
            w = Actor("wife_apron", x(T0) + 248, f=1, e=ex(happy=.9, mc=.7, mw=.32, blush=.8)).walk(T0, T1, x(T1) + 248).hands(-2, -1, B=right)
            g = Actor("girl_school", x(T0) + 124, f=1, y=GY + 12, e=LAUGH).walk(T0, T1, x(T1) + 124).hands(-2, -1, F=left, B=right)
            w.draw(c, t, turn=-.45)
            b.draw(c, t, turn=.62)
            p = g.pose_at(t)
            p["y"] -= 52 * up
            for n, q in (("lF", (46, -34)), ("lB", (30, -20))):
                p[n] = (lerp(p[n][0], q[0], up), lerp(p[n][1], q[1], up))
            p["hip"], p["lean"] = lerp(p["hip"], .93, up), lerp(p["lean"], -13, up)
            contact(c, p["x"], SK, GY + 12, .30 * (1 - .4 * up))
            g.draw(c, t, p=p, shadow=0)
        dust(c, t, 20, .6, col="#fff0c0")
    vignette(c, .36, "#3a2410")


def setiap(c, t, d, A):
    a = "n09"
    t1, t2 = A.w(a, "Setiap", n=2) - .16, A.w(a, "dia", n=2) + .22
    if t < t1:
        borong(c, t, t1)
    elif t < t2:
        hadiah(c, t - t1, t2 - t1)
    else:
        ayun(c, t - t2, d - t2)
    for x in (t1, t2):                                               # a new morning: light sweeps through
        flash(c, .55 * bump(t, x - .10, x - .01, x + .01, x + .22), "#fff4d6")


# ================================================================= 14. the golden umbrella
def emas(c, t, d, A):
    a = "b02"
    tp, tb, tw, te = A.w(a, "payungkan", n=1), A.w(a, "Biar") - .10, A.w(a, "payungkan", n=2), A.e(a)
    k = smooth(prog(t, tb - .2, tw + .7))
    z = lerp(1.52, 1.94, k)
    dx, dy = drift(t, .8, 43)
    cx, cy = lerp(510, 486, k) + dx, lerp(camy(1.52, 1306), 976, k) + dy
    kampung(c, "rain", cx, cy, z, t + 10)
    with cam(c, cx, cy, z):
        car(c, 1020, 1236, .84, -1, .4, .8, "#f4f1ea")
        rain(c, t, 1.2, .55, .12, 5, near=False)
        ext = ss(t, tb, tb + .85)
        um = held(payung, s=1.46, ang=lerp(3, -9, ext) + .8 * math.sin(t * 1.7))
        with layer(c, cf=RAINY):
            gerai(c, t * 1.6)
            w = Actor("wife_apron", 366, f=1, y=GY - 16, e=TIRED).hands(-2, -1, F=(58, 88), B=(52, 92)).hands(.05, .45, F=(78, -46)).feel(.1, ex(by=.4, ba=.6, mc=-.2, mw=.2, eye=1.05)).body(.05, .5, nod=-.45)
            w.hands(tp - .1, tp + .35, F=(40, 60), B=(34, 66)).body(tp - .1, tp + .3, nod=0).feel(tp, ex(by=.35, ba=.4, mc=.05, mw=.2, eye=1.08, blush=.5))
            w.feel(tb + .45, ex(by=.55, ba=.45, mc=.22, mw=.2, eye=1.15, blush=.7)).body(tb + .4, tb + .8, nod=-.5).body(tw + .1, tw + .6, nod=.05, tilt=-4).feel(tw + .1, MOVED)
            b = Actor("bos", 800, f=-1, e=KIND).hands(-2, -1, F=(64, -4), B=(12, 116)).hold("F", um).walk(-.45, .72, 632).body(tp - .5, tp, nod=-.3).body(tb - .3, tb, nod=.1)
            b.hands(tb, tb + .85, F=(104, -32)).body(tb, tb + .85, lean=8).feel(tb, ex(eye=.92, mc=.4, mw=.28, ba=.45, by=.15, blush=.35)).feel(te, KIND)
            w.draw(c, t)
            gerai(c, t, back=False)
            # the patch lets water through, right onto her
            b.draw(c, t, A.talk(a, t))
        wet = 1 - ss(t, tb + .45, tb + .75)
        if wet > 0:
            for i in range(3):
                q = (t * 1.25 + i / 3) % 1
                y = lerp(GY - 566, GY - 496, q * q)
                tear_drop(c, 372 + 9 * i, y, 5.5, .95 * wet)
                if q > .86:
                    for sg in (-1, 1):
                        c.drawCircle(372 + 9 * i + sg * 13 * (q - .86) * 9, GY - 498 - 9 * math.sin((q - .86) * 22), 2.8, P("#dff0ff", wet))
        umbrella_splash(c, *um.at, t)
        dry = [umbrella_mask(*um.at), umbrella_mask(208, GY - 172, 1.86, 4)]
        rain(c, t, 1.3, .85, .12, 9, clip=dry)
        splashes(c, t, 1240, 1400, 40, .55)
        glow(c, lerp(620, 500, ext), 860, 420, "#ffdc8a", .42 * ext)
    vignette(c, .50)


# ================================================================= 15. what she is afraid of
def duduk(c, t, x=560, e=SAD, y=GY + 10, talk=0.0, umb=True, **k):
    """She sits on the floor with the old umbrella in her lap."""
    p = dict(seat="simpuh", nod=.3, aF=(26, 100), aB=(62, 104))
    p.update(k)
    pp = pose(x=x, y=y, s=1.16, f=p.pop("f", 1), **p)
    contact(c, x + 20, 1.5, y, .34, 100)
    return person(c, "wife", pp, e, t, 1, talk, mid=(lambda q, j: folded(q, j.sh[0] - 46 * j.f, j.hF[1] + 4, .92, -78 * j.f)) if umb else None)


def takut(c, t, d, A):
    a = "n10"
    tp, tt = A.w(a, "percaya"), A.w(a, "ditinggalkan")
    cx, cy, z = push(t, d, (540, 552), (1.50, 1.66), feet=(1320, 1330), seed=45)
    hut(c, cx, cy, z, t, True, True)
    with cam(c, cx, cy, z):
        lampu(c, 372, GY + 22, .9, t)
        kita(c, 566, 742, .50, -3)
        with layer(c, cf=tint(.94, .90, .98, sat=.92)):
            e = ekf(t, (0, ex(mc=-.25, ba=.75, eye=.95, blush=.3)), (tp - .2, SAD), (tp + .3, ex(mc=.15, ba=.75, well=.7, eye=.9, blush=.4)), (tt - .1, SAD), (tt + .4, CRY))
            hug_ = ss(t, tt - .1, tt + .5)
            duduk(c, t, 590, e, nod=lerp(.25, .75, hug_), lean=lerp(3, 10, hug_), aF=(lerp(26, 20, hug_), lerp(100, 86, hug_)), aB=(lerp(62, 50, hug_), lerp(104, 88, hug_)))
        glow(c, 372, 1180, 430, "#ffb75c", .22)
    # what she sees: he gives her shelter, then he gives it to somebody else
    m = bump(t, tp - .75, tp - .15, d - .05, d + .6)
    if m > 0:
        q = ss(t, tt - .55, tt - .05)
        c.save()
        c.translate(540, 452 + 8 * math.sin(t * 1.3))
        s = lerp(.94, 1.04, smooth(prog(t, tp - .7, d)))
        c.scale(s, s)
        c.saveLayer(None, P(a=m))
        ring_ = skia.Path()
        ring_.addCircle(0, 0, 300)
        c.drawCircle(0, 0, 308, P(mixc("#fff2d8", "#9fb7e8", q), .9, blur=16))
        c.save()
        c.clipPath(ring_, doAntiAlias=True)
        if q < 1:
            c.save()
            c.scale(.78, .78)
            c.translate(-606, -900)
            kampung(c, "night", 600, 900, 1.0, 0)
            glow(c, 600, 900, 620, "#ffd98a", .55)
            um, h, w = before.waiting(c, 5 + t, come=1.7, touch=2.6, she=WARM, he=WARM)
            rain(c, t, 1.0, .6, .12, 9, clip=[umbrella_mask(*um.at)])
            c.restore()
        if q > 0:
            with layer(c, q):
                c.save()
                u = t - tt + .55
                c.scale(.78, .78)
                c.translate(-640 - 40 * u, -900)
                with layer(c, cf=tint(.72, .80, 1.08, sat=.5)):
                    city(c, 640, 900, 1.0, 0)
                    couple(c, t, hx=520 + 86 * u, wx=652 + 86 * u, f=1, walk_=86 * u + 30, turn=.78)
                    rain(c, t, 1.3, .8, .12, 9)
                c.restore()
        c.restore()
        c.drawCircle(0, 0, 300, P(shader=rad(0, 0, 300, [C("#fff2d8", 0), C("#fff2d8", 0), C(mixc("#fff2d8", "#c6d6f6", q), .85)], [0, .68, 1])))
        c.restore()
        c.restore()
    vignette(c, .62)


# ================================================================= 16. and if this one is honest?
def jujur(c, t, d, A):
    a = "n11"
    tk, tj = A.w(a, "kalau"), A.w(a, "jujur")
    z = lerp(2.22, 2.62, smooth(prog(t, .1, d)))
    dx, dy = drift(t, .7, 47)
    f = ss(t, tk + .20, tk + 1.05)                                   # the eye goes from the umbrella to her
    cx, cy = lerp(636, 560, smooth(prog(t, .2, d))) + dx, 1040 + dy
    baked(c, "jujur_bg", lambda k: hut(k, 600, 1040, 1.7, 0, True, False), blur=8)
    full(c, "#0a1230", .30)
    lit = .55 + .45 * ss(t, tk, tk + 1.0) + .05 * math.sin(t * 2.4)
    glow(c, 540 + (806 - cx) * z, 960 + (1010 - cy) * z, 700, "#ffcf66", .55 * lit)
    with cam(c, cx, cy, z):
        far = dict(imf=skia.ImageFilters.Blur(6.5 * f, 6.5 * f)) if f > .02 else {}
        with layer(c, **far):                                        # his umbrella, left with her to dry
            c.save()
            soft_shadow(c, 806, 1206, 130, 16, .4)
            soft_shadow(c, 762, 1010, 150, 70, .30)
            c.translate(806, 1160)
            c.rotate(-24)
            payung(c, 0, 0, .74, 0)
            c.restore()
            for i in range(4):
                q = (t * .55 + i / 4) % 1
                sparkle(c, 762 + 30 * i, 990 - 26 * ((i * 7) % 3), 14 * math.sin(math.pi * q), 1, "#fff6d0", 60 * q)
        near = dict(imf=skia.ImageFilters.Blur(7 * (1 - f), 7 * (1 - f))) if f < .98 else {}
        with layer(c, cf=tint(1.0, .95, .93, sat=.95), **near):
            e = ekf(t, (0, ex(eye=1.0, by=.25, ba=.6, mc=-.05, mw=.18, blush=.3)), (tk + .3, ex(eye=1.02, by=.35, ba=.65, mc=.05, mw=.18, blush=.45, lx=.5)), (tj, ex(eye=1.0, by=.3, ba=.7, mc=.22, mw=.2, well=.7, blush=.7, lx=.5)),
                    (d, ex(eye=.9, by=.1, ba=.75, mc=.02, mw=.2, well=.8, blush=.5, ly=.6)))
            duduk(c, t, 470, e, y=GY + 30, nod=lerp(.05, .30, ss(t, tj + .5, d)), tilt=lerp(0, -5, ss(t, tj, tj + .6)), aF=(30, 40), aB=(44, 34), umb=False)
        glow(c, 560, 1000, 330, "#ffcf66", .20 * lit)
    vignette(c, .62)


# ================================================================= 17. the shoes
def kasut_putih(c, x, y, s=1.0, ang=0.0, hole=1.0, col="#f3f1ea", dirt=1.0):
    """A child's white canvas school shoe from the side, toe to the right, the front torn open. (x, y) = middle of the sole."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    up = skia.Path()
    up.moveTo(-250, -30)
    up.cubicTo(-276, -120, -262, -196, -236, -232)
    up.cubicTo(-190, -214, -110, -212, -62, -236)
    up.cubicTo(-20, -190, 60, -168, 142, -146)
    up.cubicTo(238, -122, 282, -84, 276, -30)
    up.close()
    shape(c, up, col, INK, 12)
    c.save()
    c.clipPath(up, doAntiAlias=True)
    c.drawPath(poly([(-280, -70), (290, -70), (290, 0), (-280, 0)]), P("#8a8371", .10 + .20 * dirt))
    c.drawPath(spline([(-260, -160), (-170, -150), (-80, -60), (-60, 0)]), P("#b9b3a4", 1, 7))
    for i in range(16):
        r = random.Random(i)
        oval(c, r.uniform(-240, 250), r.uniform(-130, -30), r.uniform(10, 30), r.uniform(4, 11), "#8f8672", .24 * dirt)
    c.restore()
    ins = skia.Path()
    ins.moveTo(-236, -232)
    ins.cubicTo(-190, -252, -110, -254, -62, -236)
    ins.cubicTo(-110, -212, -190, -214, -236, -232)
    ins.close()
    shape(c, ins, "#4c4a55", INK, 9)
    tg = skia.Path()
    tg.moveTo(-66, -236)
    tg.quadTo(-30, -286, 6, -276)
    tg.quadTo(14, -230, 34, -188)
    tg.close()
    shape(c, tg, "#dedacd", INK, 9)
    for i in range(3):                                               # laces, one of them a piece of string
        x0, y0 = -34 + i * 50, -214 + i * 25
        for w, k in ((17, INK), (9, "#ffffff" if i != 1 or dirt < .5 else "#c9a25c")):
            c.drawLine(x0 - 22, y0 + 30, x0 + 34, y0 - 14, P(k, 1, w))
    so = skia.Path()
    so.moveTo(-262, -36)
    so.lineTo(120, -36)
    so.cubicTo(190, -36, 240, -30, 292, -12 + 26 * hole)
    so.cubicTo(296, 6 + 26 * hole, 280, 14 + 22 * hole, 250, 12 + 18 * hole)
    so.cubicTo(200, 6, 150, 4, 110, 4)
    so.lineTo(-256, 4)
    so.quadTo(-276, -16, -262, -36)
    so.close()
    shape(c, so, "#d8d3c4", INK, 11)
    if hole > 0:
        hq = [(150, -96), (176, -112), (206, -98), (238, -92), (262, -62), (278, -30), (240, -16), (206, -26), (178, -34), (160, -58)]
        hp = spline(hq, True)
        c.drawPath(hp, P("#2c2730"))
        c.save()
        c.clipPath(hp, doAntiAlias=True)
        c.drawPath(poly([(140, -58), (300, -40), (300, 20), (140, 0)]), P("#c8bfa4"))          # newspaper folded inside
        for i in range(4):
            c.drawLine(150, -44 + i * 11, 290, -30 + i * 11, P("#7d7666", .8, 4))
        c.restore()
        c.drawPath(hp, P(INK, 1, 8))
        r = random.Random(3)
        for px, py in hq[:7]:
            for _ in range(2):
                c.drawLine(px, py, px + r.uniform(-22, 22), py + r.uniform(-22, 16), P(INK, 1, 8))
                c.drawLine(px, py, px + r.uniform(-20, 20), py + r.uniform(-20, 14), P("#f3f1ea", 1, 4))
    c.restore()


def fikir(c, t, d):
    """Night after night at the window; the moon walks over the sky."""
    cx, cy, z = push(t, d, (430, 452), (1.42, 1.54), feet=1296, seed=49)
    hut(c, cx, cy, z, t, True, False)
    with cam(c, cx, cy, z):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(102, 476, 250, 664))
        q = prog(t, -.2, d * .80)
        mx, my = lerp(84, 268, q), 560 - 62 * math.sin(math.pi * q)
        glow(c, mx, my, 120, "#e8f0ff", .8)
        c.drawCircle(mx, my, 21, P("#fdfbe8"))
        c.restore()
        c.drawLine(176, 470, 176, 670, P("#4a2c1e", 1, 10))
        c.drawLine(98, 570, 254, 570, P("#4a2c1e", 1, 10))
        c.drawPath(poly([(lerp(210, 120, q), 1190), (lerp(350, 270, q), 1190), (lerp(720, 330, q), 1470), (lerp(420, 60, q), 1470)]), P("#b9cdf8", .20))
        lampu(c, 500, GY + 24, lerp(.95, .45, q), t)
        kita(c, 566, 742, .50, -3)
        with layer(c, cf=tint(.88, .89, 1.0, sat=.92)):
            duduk(c, t, 300, ekf(t, (0, ex(eye=.9, ba=.55, mc=-.12, mw=.2, by=.1)), (d, ex(eye=.72, lid=.25, ba=.6, mc=-.2, mw=.2))), f=-1, nod=lerp(-.35, -.1, q), tilt=lerp(0, 6, q), aF=(24, 100), aB=(60, 104))
            bed(c, t, "girl_school", 820, GY + 26, hospital=False, hand=False, rug="#6f8fbf", sheet="#f1ead9")
        for x, y1, ph in ((602, GY + 2, 0),):
            drip(c, t, x, 330, y1 - 30, 1.0, ph, 1.2)
        bucket(c, 602, GY + 30, .82, fill=.6)
    full(c, "#0a1230", .12)
    vignette(c, .64)


def kasut(c, t, d, A):
    a = "n12"
    tc = A.w(a, "nampak") - .30
    if t < tc:
        fikir(c, t, tc)
        return
    u, D = t - tc, d - tc
    te = A.e(a) - tc
    baked(c, "kasut_lt", lambda k: (k.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, H), ["#3a2a2c", "#7a5338", "#5b3b28"], [0, .45, 1]))),
                                    [k.drawLine(540 + (i - 5) * 150, 560, 540 + (i - 5) * 330, H, P("#2c1a12", .6, 8)) for i in range(11)],
                                    k.drawRect(skia.Rect.MakeWH(W, 560), P(shader=lin((0, 0), (0, 560), ["#241c26", "#4a342c"]))),
                                    [k.drawLine(i * 170 - 60, 0, i * 170 - 60, 560, P("#1b1218", .7, 9)) for i in range(8)],
                                    k.drawLine(0, 560, W, 560, P("#20130f", 1, 26))))
    z = lerp(1.0, 1.22, smooth(prog(u, 0, D)))
    dx, dy = drift(t, .8, 51)
    with cam(c, lerp(540, 620, smooth(u / D)) + dx, lerp(960, 1000, smooth(u / D)) + dy, z):
        glow(c, 120, 700, 900, "#ffb75c", .55 + .05 * math.sin(t * 9))
        lift = ss(u, te - .30, te + .55)
        soft_shadow(c, 300, 1040, 250, 34, .5)
        with layer(c, cf=tint(.80, .78, .84, sat=.9)):
            kasut_putih(c, 300, 1020, .86, 0, 0)
        soft_shadow(c, 620, 1226, lerp(330, 260, lift), 42, lerp(.55, .30, lift))
        x, y, an = 610, lerp(1200, 1090, lift) + 3 * math.sin(t * 17) * lift, lerp(0, -9, lift)
        kasut_putih(c, x, y, 1.16, an)
        come = ss(u, te - 1.15, te - .35)
        hx, hy = lerp(1500, x + 150, come), lerp(1760, y + 40, come)
        if come > 0:                                                 # her hand under the torn toe
            big_hand(c, (hx + 520, hy + 620), (hx, hy), 74, ("#7f5c8c", .50))
        for v0 in (te + .45,):
            v = u - v0
            if -.42 < v < .7:
                fx, fy = 548, y - 190
                if v < 0:
                    q = (v + .42) / .42
                    tear_drop(c, fx, lerp(260, fy, q * q), 25, 1)
                else:
                    q = ease_out(prog(v, 0, .45), 3)
                    oval(c, fx, fy + 6, 46 * q, 20 * q, "#8fa6c9", .55 * (1 - ss(v, .4, .7) * .4))
                    for i in range(6):
                        an_, m = i * 1.05, prog(v, 0, .32)
                        if m < 1:
                            c.drawCircle(fx + math.cos(an_) * 90 * m, fy - 70 * math.sin(math.pi * m) + 14 * math.sin(an_), 7 * (1 - m) + 2, P("#cfe4ff", 1 - m))
    vignette(c, .60)


# ================================================================= 18. the proposal
def kotak(c, x, y, s=1.0, op=1.0, t=0.0):
    """A small velvet box with one ring, standing on the hand at (x, y); op 0..1 = lid."""
    c.save()
    c.translate(x, y - 12 * s)
    c.scale(s, s)
    if op > .1:
        glow(c, 0, -34, 120 * op, "#ffe08a", .8 * op)
    lid = skia.Path()
    lid.addRoundRect(skia.Rect.MakeXYWH(-31, -24 - 38 * op, 62, 12 + 28 * op), 7, 7)
    shape(c, lid, "#7d1f3a", INK, 4.6)
    if op > .5:
        rect(c, -24, -54, 48, 25, "#f6ead2", r=4)
    if op > .3:
        c.drawCircle(0, -27, 12, P(INK, 1, 8.4))
        c.drawCircle(0, -27, 12, P("#ffcf4d", 1, 4.8))
        q = poly([(0, -52), (9, -43), (0, -34), (-9, -43)])
        c.drawPath(q, P("#dff4ff"))
        c.drawPath(q, P(INK, 1, 3.4))
        sparkle(c, 0, -46, (15 + 8 * math.sin(t * 4)) * op, 1, "#ffffff", t * 40)
    b = skia.Path()
    b.addRoundRect(skia.Rect.MakeXYWH(-31, -24, 62, 27), 6, 6)
    shape(c, b, "#a02a4c", INK, 4.6)
    rect(c, -5, -15, 10, 8, "#ffcf4d", r=2)
    c.restore()


KNEEL = dict(hip=.52, lF=(50, 0), lB=(-80, -4))                      # on one knee
KNEE = (0, 50)


def lamar(c, t, d, A):
    a = "b03"
    ts, tn, te = A.w(a, "Saya", n=2) - .05, A.w(a, "anak", n=1) - .30, A.e(a)
    k = smooth(prog(t, tn - .5, tn + 1.3))
    z = lerp(lerp(1.54, 1.70, smooth(prog(t, 0, tn))), 2.02, k)
    dx, dy = drift(t, .7, 53)
    cx, cy = lerp(520, 488, k) + dx, lerp(camy(z, 1316), camy(z, 1352), k) + dy
    kampung(c, "dusk", cx, cy, z, t)
    with cam(c, cx, cy, z):
        car(c, 1060, 1236, .84, -1, .4, 0, "#f4f1ea")
        with layer(c, cf=DUSKT):
            c.save()                                                 # his umbrella stands open on the grass
            soft_shadow(c, 878, GY + 10, 150, 16, .35)
            c.translate(884, GY - 34)
            c.rotate(-24)
            payung(c, 0, 0, .82, 0)
            c.restore()
            dn = ss(t, -.35, .40)
            b = Actor("bos", 652, f=-1, e=KIND).hands(-2, -1, F=(54, 80), B=(30, 100)).hands(.15, .60, F=(98, 36)).hold("F", lambda q, x, y: kotak(q, x - 2, y - 6, 1.0, ss(t, .55, .95), t), .05)
            b.feel(ts, ex(eye=.95, mc=.4, mw=.28, ba=.5, by=.2, blush=.4)).hands(tn, tn + .5, B=(96, 78)).body(tn, tn + .5, nod=.25).feel(tn, KIND)
            w = Actor("wife_apron", 392, f=1, e=ex(by=.6, ba=.4, eye=1.2, mc=.05, mw=.18, blush=.5)).hands(-2, -1, F=(24, 88), B=(18, 96)).hands(.70, 1.15, F=(24, -38), B=(34, -22)).feel(.65, ex(by=.8, ba=.5, eye=1.28, mc=.1, mo=.4, mw=.2, blush=.8))
            w.feel(ts + .2, MOVED).hands(ts + .5, ts + 1.0, F=(24, 44), B=(20, 52)).body(tn + .1, tn + .6, nod=.75, tilt=-5).feel(tn + .15, ex(mc=.5, ba=.6, well=1, eye=.9, blush=.7))
            g = Actor("girl_school", 262, f=1, y=GY + 14, e=ex(by=.6, eye=1.2, mc=.2, mw=.2, blush=.4)).hands(-2, -1, F=(70, 6), B=(20, 70)).body(-2, -1, nod=-.3).feel(tn + .3, ex(happy=.2, by=.7, eye=1.25, mc=.75, mw=.34, blush=.9, well=.6)).body(tn + .1, tn + .5, nod=-.7)
            b.draw(c, t, A.talk(a, t), hip=lerp(1, KNEEL["hip"], dn), lF=(lerp(12, 50, dn), 0), lB=(lerp(-12, -80, dn), -4 * dn), fp=(0, 50 * dn))
            w.draw(c, t)
            g.draw(c, t)
        dust(c, t, 24, .7, col="#ffd9a0")
        glow(c, 556, 1010, 300, "#ffd98a", .28 * ss(t, .55, 1.1))
    vignette(c, .46)


# ================================================================= 19. may I call you father?
def panggil(c, t, d, A):
    a = "a03"
    ta, te = A.w(a, "ayah"), A.e(a)
    z = lerp(2.24, 2.52, smooth(t / d))
    dx, dy = drift(t, .6, 57)
    cx, cy = lerp(556, 566, smooth(t / d)) + dx, lerp(1066, 1060, smooth(t / d)) + dy
    baked(c, "panggil_bg", lambda k: kampung(k, "dusk", 560, 1040, 2.0, 0), blur=9)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT, imf=skia.ImageFilters.Blur(7, 7)):
            w = Actor("wife_apron", 372, f=1, e=MOVED).hands(-2, -1, F=(24, 44), B=(20, 52)).feel(ta, ex(mc=.5, ba=.75, well=1, tear=.5, blush=.7))
            w.draw(c, t)
        with layer(c, cf=DUSKT):
            pat = te + .72
            g = Actor("girl_school", 478, f=1, y=GY + 14, e=ex(by=.45, ba=.75, eye=1.12, mc=.12, mw=.18, blush=.8, well=.4)).hands(-2, -1, F=(22, 70), B=(28, 66)).body(-2, -1, nod=.35)
            g.body(ta - .5, ta, nod=-.15).feel(ta - .3, ex(by=.7, ba=.85, eye=1.22, mc=.3, mw=.22, blush=1, well=.7)).feel(pat + .15, ex(happy=1, mc=.95, mw=.36, blush=1)).body(pat + .1, pat + .5, tilt=7, nod=.15)
            b = Actor("bos", 646, f=-1, e=KIND, **KNEEL).hands(-2, -1, F=(50, 92), B=(30, 100)).body(-2, -1, nod=.35)
            b.feel(te + .02, ex(eye=.94, mc=.02, mw=.24, ba=-.05, by=.0, blush=0), .22)      # the smile goes out for a moment
            b.feel(te + .50, SMILE, .3).body(te + .28, te + .72, nod=.55, lean=13).hands(te + .30, pat, F=Wd(498, 944)).body(te + .75, te + 1.0, nod=.35)
            b.hands(pat, pat + .25, F=Wd(484, 943)).hands(pat + .25, pat + .5, F=Wd(498, 944))
            g.draw(c, t, A.talk(a, t))
            b.draw(c, t, fp=KNEE)
        dust(c, t, 16, .7, col="#ffd9a0")
    glow(c, 700, 700, 700, "#ffb060", .20)
    vignette(c, .52)


# ================================================================= 20. yes
def terima(c, t, d, A):
    a = "i01"
    ts, te = A.w(a, "saya", n=2) - .15, A.e(a)
    cx, cy, z = face_push(t, d, 545, SW, (2.95, 3.25), y=960, seed=59)
    baked(c, "terima_bg", lambda k: kampung(k, "dusk", 520, 960, 2.3, 0), blur=11)
    glow(c, 860, 560, 720, "#ffb060", .45)
    under = ss(t, ts - .1, ts + .9)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            w = Actor("wife_apron", 520, f=1, e=ex(mc=.12, ba=.8, well=1, eye=.95, blush=.5)).hands(-2, -1, F=(26, 40), B=(22, 48)).body(-2, -1, nod=.75, tilt=-4)
            w.body(ts - .55, ts, nod=-.15, tilt=0).feel(ts - .3, ex(mc=.3, ba=.85, well=1, tear=.7, eye=1.0, blush=.7)).feel(te + .05, ex(happy=.45, mc=.75, mw=.32, ba=.7, tear=.9, blush=.9)).body(te - .05, te + .25, nod=.35).body(te + .25, te + .6, nod=.05)
            w.draw(c, t, A.talk(a, t), turn=lerp(-.55, .72, ss(t, ts - .62, ts - .20)))
            # his umbrella comes over her: everything turns gold
            um = held(payung, s=1.16, ang=lerp(10, -15, under))
            b = Actor("bos", 1030, f=-1, e=KIND).walk(ts - .35, ts + .65, 812).hands(-2, -1, F=(64, 0), B=(10, 114)).hands(ts + .15, ts + .85, F=(126, -28)).hold("F", um)
            b.draw(c, t)
        glow(c, 540, 850, 300, "#ffcf66", .36 * under)
    vignette(c, .48)


# ================================================================= 21. the wedding
def tangan_jari(c, a, b, ang, r=54, L=96, sleeve=None, on=None, fr=19):
    """Close-up of a hand with its ring finger stretched out. on: 0..1 = where the ring sits on the finger."""
    w = r * 1.42
    c.drawLine(*a, *b, P(INK, 1, w))
    if sleeve:
        m = seg(a, b, sleeve[1])
        c.drawLine(*a, *m, P(INK, 1, w * 1.75))
        c.drawLine(*a, *m, P(sleeve[0], 1, w * 1.75 - 24))
    c.save()
    c.translate(*b)
    c.rotate(ang)

    def half(front):
        if on is None:
            return
        m = fr / 19
        x = lerp(L + r * 1.35, r + 26 * m, on)
        q = skia.Rect.MakeLTRB(x - 11 * m, -fr - 9, x + 11 * m, fr + 9)
        for col, ww in ((INK, 19 * m), ("#c98a1e", 11.5 * m), ("#ffcf4d", 6.5 * m)):
            c.drawArc(q, 90 if front else -90, 180, False, P(col, 1, ww, "butt" if col != INK else "round"))
        if front:
            g = poly([(x, -fr - 34 * m), (x + 13 * m, -fr - 20 * m), (x, -fr - 6 * m), (x - 13 * m, -fr - 20 * m)])
            c.drawPath(g, P("#dff4ff"))
            c.drawPath(g, P(INK, 1, 4.6 * m))
    half(False)
    h = skia.Path()
    h.addCircle(0, 0, r)
    f = skia.Path()
    f.addRoundRect(skia.Rect.MakeLTRB(-6, -fr, L + r * .55, fr), fr, fr)
    u = skia.Op(h, f, skia.PathOp.kUnion_PathOp)
    c.drawPath(u, P(INK, 1, r * .40))
    c.drawPath(u, P(SKIN))
    half(True)
    c.restore()


def gembok(c, x, y, s=1.0, up=0.0):
    """A brass padlock; (x, y) = middle of its body, up 0..1: the shackle is still open."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    sh = skia.Path()
    dy = -46 * up
    sh.moveTo(-58, -60)
    sh.lineTo(-58, -118 + dy)
    sh.arcTo(skia.Rect.MakeLTRB(-58, -176 + dy, 58, -60 + dy), 180, 180, False)
    sh.lineTo(58, -60 + dy if up < .02 else -84 + dy)
    c.drawPath(sh, P(INK, 1, 47, "butt"))
    c.drawPath(sh, P("#8f9bb2", 1, 31, "butt"))
    c.drawPath(sh, P("#e8eef8", .85, 8, "butt"))
    b = skia.Path()
    b.addRoundRect(skia.Rect.MakeLTRB(-108, -72, 108, 112), 26, 26)
    c.drawPath(b, P(shader=lin((-108, -72), (108, 112), ["#f3cf6a", "#c99431", "#8a5d1c"], [0, .55, 1])))
    c.drawPath(b, P(INK, 1, 13))
    c.drawLine(-78, -46, 60, -46, P("#fff3c4", .8, 9))
    c.drawCircle(0, 6, 21, P("#2a1c14"))
    c.drawPath(poly([(-9, 14), (9, 14), (14, 62), (-14, 62)]), P("#2a1c14"))
    c.restore()


def nikah(c, t, d, A):
    t1, t2, t3 = 2.75, 4.15, 5.10
    if t < t1:                                                       # the procession
        x = 226 + 112 * t
        z = lerp(1.34, 1.46, smooth(t / t1))
        dx, dy = drift(t, .7, 61)
        cx, cy = x + 176 + dx, camy(z, 1312) + dy
        majlis(c, cx, cy, z, t)
        petals(c, t + 9, 34)
        with cam(c, cx, cy, z):
            for mx, hh, sd in ((40, 560, 1), (1052, 575, 4)):
                manggar(c, mx, 1282, hh, t, sd)
            T0, T1 = -.5, t1 + .5
            X = lambda q: 226 + 112 * q
            um = held(payung, s=1.62, ang=8 + 1.2 * math.sin(t * 3.4), fringe=True, t=t * 1.6)
            h = Actor("bos_nikah", X(T0), f=1, e=SMILE).walk(T0, T1, X(T1)).hands(-2, -1, F=(96, -22)).hold("F", um)
            w = Actor("pengantin", X(T0) + 182, f=1, e=ex(happy=.5, mc=.6, mw=.3, ba=.4, blush=1, well=.6)).walk(T0, T1, X(T1) + 182).hands(-2, -1, F=(36, 58), B=(30, 64)).hold("F", lambda k, a_, b_: [flower(k, a_ + (i - 1) * 13, b_ - 10 - 7 * (i == 1), .95, 5, ("#ffffff", "#ff9fb0", "#fff1c9")[i]) for i in range(3)])
            g = Actor("girl_nikah", X(T0) + 356, f=1, y=GY + 18, e=LAUGH).walk(T0, T1, X(T1) + 356).hands(-2, -1, B=(30, 66))
            for i in range(5):                                       # she throws petals
                q = i * .74
                g.hands(q, q + .34, F=(52, -34)).hands(q + .36, q + .70, F=(26, 58))
            h.draw(c, t, mid=sampin)
            w.draw(c, t)
            j = g.draw(c, t, hy=-7 * abs(math.sin(t * 6.4)))
            r = random.Random(5)
            for i in range(26):                                      # from her hand up into the air
                q0 = (i // 6) * .74 + .22 + (i % 6) * .03
                u = t - q0
                if 0 < u < 1.5:
                    px = X(q0) + 356 + 46 + u * r.uniform(-60, 170)
                    py = 1012 - 330 * u + 300 * u * u + r.uniform(-16, 16)
                    c.save()
                    c.translate(px, py)
                    c.rotate(u * 300 + i * 40)
                    c.drawOval(skia.Rect.MakeLTRB(-10, -6, 10, 6), P(("#ffb3c1", "#ffd7dd", "#ff97a8")[i % 3]))
                    c.drawOval(skia.Rect.MakeLTRB(-10, -6, 10, 6), P("#8c3a4a", .5, 2.6))
                    c.restore()
                else:
                    r.uniform(0, 1), r.uniform(0, 1)
        petals(c, t + 9, 9, sides=True)
        glow(c, 560, 760, 640, "#ffe6a8", .22)
        vignette(c, .34, "#5a2a10")
    elif t < t2:                                                     # the ring goes on
        u, D = t - t1, t2 - t1
        majlis(c, 640, 760, 1.9 + .06 * u, t, blur=12)
        full(c, "#7a3a1c", .30)
        z = lerp(1.0, 1.10, u / D)
        with cam(c, 540, 930, z):
            on = ease_out(prog(u, .25, .92), 3)
            glow(c, 600, 900, 560, "#ffe2a4", .55)
            y = 950 + 4 * math.sin(t * 2)
            back = ss(u, .98, D + .1)
            q = lerp(lerp(690, 462, on), 960, back)
            tangan_jari(c, (-460, 1580), (268, y), -5, 124, 250, ("#fbf0da", .50), on if u > .05 else 0, 40)
            big_hand(c, (q + 760, y - 800), (q + 96, y - 196 - 120 * back), 104, ("#f7edd6", .50))
            sparkle(c, 468, y - 150, 92 * bump(u, .86, 1.02, 1.05, 1.35), 1, "#ffffff", 50 * u)
        petals(c, t + 9, 14)
        vignette(c, .40, "#5a2a10")
    elif t < t3:                                                     # the same circle, the same click: a lock
        u, D = t - t2, t3 - t2
        baked(c, "gembok_bg", lambda k: (k.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, H), ["#1a2850", "#34487a", "#1a2342"]))),
                                         skyline(k, 1500, 5, "#22305a", .5, 160, 420)), blur=10)
        z = lerp(1.02, 1.12, u / D)
        snap = prog(u, .20, .27)
        sh = 9 * math.exp(-9 * max(0, u - .27)) * math.sin(u * 95) if u > .27 else 0
        with cam(c, 540 + sh, 960, z):
            for i in range(-3, 9):
                x = 540 + (i - 2.5) * 236
                c.drawLine(x, -100, x, H + 100, P(INK, 1, 62, "butt"))
                c.drawLine(x, -100, x, H + 100, P("#2c3350", 1, 44, "butt"))
                c.drawLine(x - 11, -100, x - 11, H + 100, P("#7d8ab8", .8, 8, "butt"))
            for y in (560, 1330):
                c.drawLine(-100, y, W + 100, y, P(INK, 1, 66, "butt"))
                c.drawLine(-100, y, W + 100, y, P("#2c3350", 1, 48, "butt"))
                c.drawLine(-100, y - 12, W + 100, y - 12, P("#7d8ab8", .8, 8, "butt"))
            gembok(c, 540, 990, 1.75, 1 - snap)
            flash_ = bump(u, .24, .28, .30, .50)
            sparkle(c, 640, 800, 70 * flash_, 1, "#eaf2ff", 20)
        vignette(c, .55)
    else:                                                            # and behind it: his house
        u, D = t - t3, d - t3
        z = lerp(1.34, 1.16, smooth(prog(u, 0, D + .3)))
        dx, dy = drift(t, .6, 63)
        halaman(c, 540 + dx, lerp(1000, 960, u / D) + dy, z, t, "night", .95, shut=1)
        vignette(c, .52)


# ================================================================= 22. at home
def dulang(c, x, y, s=1.0):
    """A tray of kuih, (x, y) = the middle of its near edge."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for row in range(2):
        for i in range(5):
            col = KUIH[(i + row) % 3][0]
            c.drawCircle(-52 + i * 26 + row * 4, -30 + row * 13, 12.5, P(col))
            c.drawCircle(-52 + i * 26 + row * 4, -30 + row * 13, 12.5, P(INK, 1, 4))
    q = skia.Path()
    q.moveTo(-84, -16)
    q.lineTo(84, -16)
    q.quadTo(80, 6, 62, 6)
    q.lineTo(-62, 6)
    q.quadTo(-80, 6, -84, -16)
    q.close()
    shape(c, q, "#eef2f7", INK, 5)
    c.restore()


def langsir(c, k, col="#8c2f45"):
    """Heavy curtains in front of the tall window; k 0..1 = closed."""
    dk = shade(col, -.35)
    top = WY - 74
    for sg in (-1, 1):
        edge = WX + WW / 2 + sg * lerp(WW / 2 + 6, -4, k)
        out = WX + WW / 2 + sg * (WW / 2 + 70)
        x0, x1 = min(edge, out), max(edge, out)
        q = skia.Path()
        q.moveTo(x0, top)
        q.lineTo(x1, top)
        n = max(2, int((x1 - x0) / 34))
        q.lineTo(x1, WY + WH + 150)
        for i in range(n, 0, -1):
            xa, xb = lerp(x0, x1, i / n), lerp(x0, x1, (i - 1) / n)
            q.quadTo((xa + xb) / 2, WY + WH + 162, xb, WY + WH + 150)
        q.close()
        c.drawPath(q, P(shader=lin((0, top), (0, WY + WH + 150), [shade(col, .08), col, dk], [0, .5, 1])))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        for i in range(n + 1):
            x = lerp(x0, x1, i / n)
            c.drawLine(x, top, x, WY + WH + 170, P(dk, .75, 9))
            c.drawLine(x + 9, top, x + 9, WY + WH + 170, P("#ffffff", .10, 6))
        c.restore()
        c.drawPath(q, P(INK, 1, 6))
    c.drawLine(WX - 96, top, WX + WW + 96, top, P(INK, 1, 25))
    c.drawLine(WX - 96, top, WX + WW + 96, top, P("#d9ac45", 1, 13))
    for x in (WX - 104, WX + WW + 104):
        c.drawCircle(x, top, 17, P("#d9ac45"))
        c.drawCircle(x, top, 17, P(INK, 1, 6))


def rumah_siang(c, cx, cy, z, t, k=0.0):
    """The hall by day, curtains k closed; light through the bars on the floor."""
    dewan(c, cx, cy, z, t, False)
    with cam(c, cx, cy, z):
        barlight(c, WX + 6, 1186, WW, 330, 210, col="#fff4cf", a=.62 * (1 - k))
        langsir(c, k)


def babak_dulang(c, t, d, A):
    """He takes the tray from her."""
    a = "b04"
    tt = A.w(a, "tak") - .1
    cx, cy, z = push(t, d, (548, 540), (1.50, 1.70), feet=1314, seed=65)
    rumah_siang(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        beg(c, 246, GY - 116, .84)
        take, off = tt + .15, tt + .75
        w = Actor("wife_apron", 424, f=1, e=WARM).hands(-2, -1, F=(70, 78), B=(82, 70)).hold("F", lambda k, x, y: dulang(k, x + 8, y - 6, .84), -9, off - .20, where="over")
        w.hands(off, off + .5, F=(52, 74), B=(46, 78)).feel(off + .1, ex(by=.45, ba=.45, eye=1.12, mc=-.08, mw=.18, blush=.3)).body(off + .3, off + .8, nod=.2)
        b = Actor("bos", 664, f=-1, e=KIND).hands(-2, -1, F=(12, 114), B=(16, 112)).hands(take - .35, take + .12, F=(96, 72), B=(104, 62)).hands(off - .18, off + .45, F=(46, 74), B=(56, 64)).hold("F", lambda k, x, y: dulang(k, x - 10, y - 6, .84), off - .20, 99, where="over")
        b.feel(.1, ex(eye=.88, mc=.35, mw=.28, ba=.05, by=.05, blush=.1))
        g = Actor("girl_school", 288, f=1, y=GY + 16, e=WARM).hands(-2, -1, F=(30, 40), B=(24, 50)).hold("F", tied(.80, 12)).feel(off, ex(by=.3, ba=.5, eye=1.1, mc=-.1, mw=.18, blush=.3))
        w.draw(c, t)
        g.draw(c, t)
        b.draw(c, t, A.talk(a, t))
    vignette(c, .34)


def babak_langsir(c, t, d, A, t0):
    """And closes the curtain: her light goes."""
    a = "b04"
    pull = .35
    k = smooth(prog(t, pull, max(pull + 1.2, d - .55)))
    z = lerp(1.62, 1.74, smooth(t / d))
    dx, dy = drift(t, .6, 67)
    cx, cy = lerp(478, 494, t / d) + dx, camy(z, 1326) + dy
    rumah_siang(c, cx, cy, z, t, k)
    with cam(c, cx, cy, z):
        cord = lerp(888, 990, ss(t, pull, pull + 1.0))
        c.drawLine(WX + WW + 62, WY - 74, WX + WW + 62, cord + 46, P(INK, 1, 9))
        c.drawLine(WX + WW + 62, WY - 74, WX + WW + 62, cord + 46, P("#ffe08a", 1, 4))
        c.drawCircle(WX + WW + 62, cord + 54, 10, P("#d9ac45"))
        c.drawCircle(WX + WW + 62, cord + 54, 10, P(INK, 1, 4.4))
        with layer(c, cf=tint(lerp(1.0, .80, k), lerp(.98, .82, k), lerp(.94, .94, k), sat=lerp(1, .85, k))):
            b = Actor("bos", 536, f=-1, y=GY - 18, e=KIND).hands(-2, -1, F=lambda q: Wd(WX + WW + 62, lerp(888, 990, ss(q, pull, pull + 1.0))), B=(12, 114)).feel(pull + .4, ex(eye=.85, mc=.22, mw=.26, smirk=.5, ba=-.15, blush=0))
            b.draw(c, t, A.talk(a, t + t0), turn=lerp(.74, -.66, ss(t, pull + .75, pull + 1.1)))
            w = Actor("wife_apron", 700, f=-1, e=ex(mc=.1, ba=.5, by=.3, eye=1.05, blush=.4)).hands(-2, -1, F=(30, 72), B=(24, 78)).feel(pull + 1.1, ex(mc=-.12, ba=.65, by=.25, eye=1.05, blush=.2)).body(pull + 1.0, pull + 1.6, nod=.4)
            w.draw(c, t)
    full(c, "#101a38", .46 * k)
    vignette(c, lerp(.36, .62, k))


def suri(c, t, d, A):
    a = "b04"
    t1 = A.w(a, "Duduk") - .22
    if t < t1:
        babak_dulang(c, t, t1, A)
    else:
        babak_langsir(c, t - t1, d - t1, A, t1)


# ================================================================= 23. a present
def rantai(c, x0, y0, x1, sag, k=1.0, w=9):
    """A gold chain hanging between two hands or round a neck."""
    n = 15
    pts = [(lerp(x0, x1, i / n), y0 + sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    c.drawPath(spline(pts), P(INK, k, w * 1.9))
    c.drawPath(spline(pts), P("#ffcf4d", k, w))
    c.drawPath(spline(pts), P("#fff3c4", .8 * k, w * .3))
    mx, my = (x0 + x1) / 2, y0 + sag
    c.drawPath(poly([(mx, my - 4), (mx + 13, my + 13), (mx, my + 32), (mx - 13, my + 13)]), P("#dff4ff", k))
    c.drawPath(poly([(mx, my - 4), (mx + 13, my + 13), (mx, my + 32), (mx - 13, my + 13)]), P(INK, k, 4.6))


def sayang(c, t, d, A):
    a = "n13"
    ti, te = A.w(a, "itu") - .1, A.e(a)
    baked(c, "sayang_bg", lambda k: dewan(k, 470, 1000, 1.7, 0, False, door=False), blur=10)
    full(c, "#28365e", .34)
    z = lerp(1.0, 1.12, smooth(t / d))
    dx, dy = drift(t, .8, 69)
    with cam(c, 540 + dx, lerp(940, 920, smooth(t / d)) + dy, z):
        fr = skia.Rect.MakeLTRB(92, 96, 988, 1408)                   # a tall mirror
        c.drawOval(fr.makeOffset(16, 26), P("#000000", .35, blur=20))
        q = skia.Path()
        q.addOval(fr)
        c.save()
        c.clipPath(q, doAntiAlias=True)
        baked(c, "sayang_in", lambda k: dewan(k, 760, 1010, 1.75, 0, False), blur=5)
        full(c, "#33426e", .20)
        with cam(c, 556, 1006, 2.80):
            with layer(c, cf=tint(.95, .95, 1.02, sat=.95)):
                put = lambda q: ss(q, .10, 1.15)                     # the chain comes down over her head and closes
                hw, hy = lambda q: lerp(112, 60, put(q)), lambda q: lerp(830, 962, put(q))
                b = Actor("bos_rumah", 590, f=-1, y=GY - 34, e=KIND, tilt=5, nod=.35, lean=4).hands(-2, -1, B=lambda q: Wd(540 - hw(q), hy(q))).hands(-2, -1, F=lambda q: Wd(540 + hw(q), hy(q)), bend=-1)
                b.feel(te - .05, ex(eye=.82, lid=.1, mc=.3, mw=.28, smirk=.6, ba=-.2, blush=0), .6)
                w = Actor("wife_rumah", 540, f=1, y=GY + 44, e=ex(mc=.12, ba=.4, by=.3, eye=1.05, blush=.5)).hands(-2, -1, F=(20, 96), B=(14, 98)).feel(.9, ex(mc=.38, ba=.5, by=.35, eye=1.02, blush=.7)).hands(ti - .1, ti + .5, F=(8, 52)).body(ti, ti + .5, tilt=-5).feel(te + .05, ex(mc=.08, ba=.65, by=.3, eye=1.05, blush=.3))
                b.draw(c, t, turn=-.34)
                w.draw(c, t, turn=lerp(-.04, .14, ss(t, ti, ti + .6)))
                close = ss(t, .85, 1.25)
                rantai(c, 540 - lerp(hw(t), 32, close), lerp(hy(t), 988, close), 540 + lerp(hw(t), 32, close), lerp(34, 24, put(t)), 1, 5.4)
                sparkle(c, 540, 1032, 20 * bump(t, 1.15, 1.35, 1.5, 1.9), 1)
        for i, w_ in ((0, 120), (170, 46)):                          # shine of the glass
            c.drawPath(poly([(230 + i, 1400), (230 + i + w_, 1400), (640 + i + w_, 100), (640 + i, 100)]), P("#ffffff", .10))
        c.restore()
        c.drawOval(fr, P(INK, 1, 62))
        c.drawOval(fr, P("#d9ac45", 1, 44))
        c.drawOval(fr.makeInset(-12, -12), P("#fff0b8", .7, 6))
        for i in range(24):
            an = i * math.pi / 12
            x, y = 540 + 448 * math.cos(an), 752 + 656 * math.sin(an)
            c.drawCircle(x, y, 13, P("#f4d57e"))
            c.drawCircle(x, y, 13, P(INK, 1, 5))
    vignette(c, .56)


# ================================================================= 24. locked from outside
def anak_kunci(c, col, s=1.0):
    """One key hanging from (0, 0)."""
    for w, k in ((1.0, INK), (0.0, col)):
        g = lambda q: q + 9 * w
        c.drawCircle(0, 17 * s, 13 * s, P(k, 1, g(6) * s))
        c.drawLine(0, 30 * s, 0, 80 * s, P(k, 1, g(8) * s))
        for y, l in ((62, 13), (75, 17)):
            c.drawLine(0, y * s, l * s, y * s, P(k, 1, g(7) * s, "butt" if not w else "round"))


def gugus(c, x, y, s=1.0, ang=0.0, spread=1.0):
    """The keys of his house on their ring; (x, y) = the finger they hang on, ang: how far they have swung."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for i, col in ((0, "#d99a4a"), (2, "#c9d0dc"), (1, "#f0c95c")):
        c.save()
        c.translate((i - 1) * 9, 40)
        c.rotate((1 - i) * 23 * spread)
        anak_kunci(c, col)
        c.restore()
    c.drawCircle(0, 21, 22, P(INK, 1, 12))
    c.drawCircle(0, 21, 22, P("#e6ecf5", 1, 5.4))
    c.restore()


def tombol(c, t, d):
    """Her hand on the handle. The door does not move."""
    press = kf(t, (.50, 0), (.72, 34), (1.12, 34), (1.26, 8), (1.40, 34), (9, 34))
    j = lambda q: math.exp(-7 * (t - q)) * math.sin((t - q) * 46) if t > q else 0
    jolt = 9 * j(.78) + 13 * j(1.46)
    z = lerp(1.0, 1.14, smooth(t / d))
    dx, dy = drift(t, .7, 71)
    with cam(c, 560 + dx, 960 + dy, z):
        c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 200), P("#fff6da"))
        glow(c, 512, 960, 420, "#ffffff", .8)
        gap = 13 + abs(jolt) * .8
        for x0, x1, sg in ((-220, 500 - gap, -1), (500 + gap, 1300, 1)):
            r = skia.Rect.MakeLTRB(x0, -200, x1, H + 200)
            c.drawRect(r, P(shader=lin((x0, 0), (x1, 0), ["#4b2c22", "#6b4334", "#4b2c22"], [0, .5, 1])))
            g = skia.Rect.MakeLTRB(x0 + 90, -200, x1 - 90, 560)
            c.drawRect(g, P(shader=lin((0, 0), (0, 560), ["#dfeef5", "#a9c3d4"])))
            for i in range(1, 5):
                xx = g.left() + g.width() * i / 5
                c.drawLine(xx, -200, xx, 560, P("#14151d", 1, 26, "butt"))
            c.drawRect(g, P(INK, 1, 14))
            m = skia.Rect.MakeLTRB(x0 + 90, 690, x1 - 90, H + 260)
            c.drawRect(m, P("#865441", 1, 20))
            c.drawRect(m, P(INK, .85, 6))
            c.drawRect(r, P(INK, 1, 14))
        rect(c, 440, 1086, 128, 62, "#aab4c6")                       # the bolt lies across the gap of light
        c.drawRect(skia.Rect.MakeXYWH(440, 1086, 128, 62), P(shader=lin((0, 1086), (0, 1148), [C("#ffffff", .7), C("#000000", .3)])))
        c.drawRect(skia.Rect.MakeXYWH(440, 1086, 128, 62), P(INK, 1, 10))
        for x in (396, 588):
            rect(c, x - 34, 1066, 68, 102, "#c99431", r=10)
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 34, 1066, 68, 102), 10, 10, P(INK, 1, 9))
        hx, hy = 690 + jolt * .4, 860
        handle(c, hx, hy, press, 3.3)
        a = math.radians(press)
        ex_, ey_ = hx + 168 * math.cos(a), hy + 168 * math.sin(a)
        come = ss(t, -.05, .42)
        x, y = lerp(1300, ex_ - 6, come), lerp(1500, ey_ - 34, come)
        big_hand(c, (x + 520, y + 900), (x, y), 78, ("#6e7489", .56))
    vignette(c, .55)


def luar_pintu(c, t, d, sharp):
    """The other side of the same door: lock, her shadow behind the glass, and he strolls away with the keys. sharp 0..1: focus goes from the lock to him."""
    z = lerp(1.0, 1.07, smooth(t / d))
    dx, dy = drift(t, .7, 73)

    def far(k):
        sky(k, ["#7cc4ee", "#c9e8f5", "#f3f3dd"], [0, .6, 1], y1=1100)
        cloud(k, 760, 300, 1.5, "#ffffff", .95)
        cloud(k, 980, 520, 1.0, "#ffffff", .9)
        hills(k, 1010, 90, "#a9cfa4", 3)
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1040, W + MX, H + MY), P(shader=lin((0, 1040), (0, H), ["#93c46f", "#5f9a4c"])))
        k.drawPath(poly([(700, 1040), (900, 1040), (1180, H + MY), (440, H + MY)]), P(shader=lin((0, 1040), (0, H), ["#efe6d2", "#cbbca2"])))
        k.save()
        k.translate(800, 0)
        k.scale(.52, 1)
        k.translate(-540, 0)
        gate(k, 1, 1070, .78, "#22242f")
        k.restore()
        for x, y, s_ in ((560, 1120, 1.2), (1070, 1130, 1.3), (520, 1300, 1.9)):
            bush(k, x, y, s_, "#5fa05a", int(x))
    with cam(c, 540 + dx, 960 + dy, z):
        soft = 7 * (1 - sharp)
        with layer(c, **(dict(imf=skia.ImageFilters.Blur(soft, soft)) if soft > .3 else {})):
            bg(c, "luar_far", far)
            car(c, 1010, 1330, 1.0, 1, .4, 0, "#f7f5f0")
            spin = 300 * t
            b = Actor("bos", 600, f=1, y=1352, s=SB * 1.02, e=SMILE).walk(-.6, d + .6, 600 + 96 * (d + 1.2)).hands(-2, -1, F=(58, 22)).hold("F", lambda k, x, y: gugus(k, x, y, .58, spin))
            b.draw(c, t, turn=.95)
        near = 9 * sharp
        with layer(c, **(dict(imf=skia.ImageFilters.Blur(near, near)) if near > .3 else {})):
            c.drawRect(skia.Rect.MakeLTRB(-200, -200, 520, H + 200), P(shader=lin((0, 0), (520, 0), ["#d8cdb8", "#f0eadd"])))   # stone frame of the door
            for y in range(-100, 2000, 210):
                c.drawLine(420, y, 520, y, P("#b9ab92", 1, 7))
            c.drawLine(520, -200, 520, H + 200, P(INK, 1, 13))
            dr = skia.Rect.MakeLTRB(-200, -200, 408, H + 200)
            c.drawRect(dr, P(shader=lin((0, 0), (408, 0), ["#5b382b", "#6b4334", "#472a21"], [0, .6, 1])))
            g = skia.Rect.MakeLTRB(-200, 60, 312, 870)
            c.drawRect(g, P(shader=lin((0, 60), (0, 870), ["#8fa6b8", "#5f7688"])))
            c.save()
            c.clipRect(g)
            with layer(c, .80, imf=skia.ImageFilters.Blur(13, 13)):  # she, behind frosted glass
                br = 4 * math.sin(t * 3.1)
                c.drawPath(spline([(60, 900), (50, 640), (70, 420), (175, 330 + br), (285, 420), (300, 640), (300, 900)], True), P("#d98c9b"))
                oval(c, 178, 480 + br, 76, 88, "#fff1e6")
                c.drawCircle(152, 474 + br, 12, P(INK))
                c.drawCircle(208, 474 + br, 12, P(INK))
            with layer(c, .9, imf=skia.ImageFilters.Blur(5, 5)):
                for x, y in ((84, 700), (262, 716)):
                    c.drawCircle(x, y + 6 * bump(t, .2, .3, .32, .45), 46, P("#fff1e6"))
                    c.drawCircle(x, y + 6 * bump(t, .2, .3, .32, .45), 46, P("#4a4a5c", .6, 9))
            for i in range(-1, 4):
                c.drawLine(20 + i * 98, 40, 20 + i * 98, 890, P("#14151d", 1, 22, "butt"))
                c.drawLine(15 + i * 98, 40, 15 + i * 98, 890, P("#565a70", .8, 5, "butt"))
            c.restore()
            c.drawRect(g, P(INK, 1, 13))
            c.drawRect(skia.Rect.MakeLTRB(-200, 1290, 312, H + 260), P("#865441", 1, 18))
            c.drawRect(skia.Rect.MakeLTRB(-200, 1290, 312, H + 260), P(INK, .85, 6))
            c.drawRect(dr, P(INK, 1, 13))
            rect(c, 262, 962, 216, 58, "#aab4c6", r=9)               # hasp over the gap
            c.drawRoundRect(skia.Rect.MakeXYWH(262, 962, 216, 58), 9, 9, P(shader=lin((0, 962), (0, 1020), [C("#ffffff", .7), C("#000000", .3)])))
            c.drawRoundRect(skia.Rect.MakeXYWH(262, 962, 216, 58), 9, 9, P(INK, 1, 9))
            for x in (290, 332):
                c.drawCircle(x, 991, 9, P(INK))
            c.save()
            c.translate(420, 990)
            c.rotate(9 * math.exp(-1.7 * t) * math.sin(t * 7))
            gembok(c, 0, 146, .98)
            c.restore()
            c.drawCircle(420, 990, 21, P(INK))
            c.drawCircle(420, 990, 11, P("#c9d2e0"))
    vignette(c, .44)


def kunci(c, t, d, A):
    a = "n14"
    t1 = A.w(a, "pintu") - .12
    if t < t1:
        tombol(c, t, t1)
    else:
        luar_pintu(c, t - t1, d - t1, ss(t, A.e(a) - .15, A.e(a) + .35))


# ================================================================= 25. a big house, and no air
def balai(c, cx, cy, z, t, skew=0.0, light="#fff4cf", a=.7, cf=None, glass=("#8fd0f0", "#f4f8ee")):
    """The great hall in deep perspective: one tall barred window at its end, its light lies over the floor towards us. People here: s about .62, y about 1190."""
    VX, VY = 540, 900
    yf, yc = lambda x: VY + 160 * abs(540 - x) / 240, lambda x: VY - 480 * abs(540 - x) / 240

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P("#8e9bb0"))
        k.drawPath(poly([(300, 420), (780, 420), (W + MX, yc(W + MX)), (-MX, yc(-MX))]), P(shader=lin((0, 420), (0, -MY), ["#aab6c6", "#5f6b82"])))
        for i in range(1, 7):                                        # beams of the ceiling
            y = 420 - 34 * i * (1 + .42 * i)
            w = 240 * (VY - y) / 480
            k.drawLine(540 - w, y, 540 + w, y, P("#4f5a70", .8, 5 + i * 2.6))
        for sg in (-1, 1):
            q = poly([(540 + sg * 240, 420), (540 + sg * 240, 1060), (540 + sg * 770, yf(540 + sg * 770)), (540 + sg * 770, yc(540 + sg * 770))])
            k.drawPath(q, P(shader=lin((540 + sg * 240, 0), (540 + sg * 640, 0), ["#a7b3c4", "#64708a"])))
        k.drawRect(skia.Rect.MakeLTRB(300, 420, 780, 1060), P(shader=lin((0, 420), (0, 1060), ["#b9c4d2", "#cfd8e2"])))
        fl = poly([(300, 1060), (780, 1060), (W + MX, yf(W + MX)), (W + MX, H + MY), (-MX, H + MY), (-MX, yf(-MX))])
        k.drawPath(fl, P(shader=lin((0, 1060), (0, H), ["#c3ccd8", "#8f9bb0", "#5f6b84"], [0, .4, 1])))
        k.save()
        k.clipPath(fl, doAntiAlias=True)
        for i in range(-22, 23):
            x = 540 + i * 60
            k.drawLine(VX + (x - VX) * 1.0, 1060, VX + (x - VX) * 7.4, 1060 + 160 * 6.4, P("#ffffff", .30, 3.4))
        y, st = 1060, 17
        while y < H + MY:
            k.drawLine(-MX, y, W + MX, y, P("#ffffff", .28, 2 + (y - 1060) / 260))
            y += st
            st *= 1.32
        k.restore()
        for x in (300, 780):
            k.drawLine(x, 420, x, 1060, P(INK, 1, 6))
        k.drawLine(300, 420, 780, 420, P(INK, 1, 6))
        k.drawLine(300, 1060, 780, 1060, P(INK, 1, 6))
        for sg in (-1, 1):
            k.drawLine(540 + sg * 240, 1060, 540 + sg * 770, yf(540 + sg * 770), P(INK, 1, 8))
            k.drawLine(540 + sg * 240, 420, 540 + sg * 770, yc(540 + sg * 770), P(INK, 1, 8))
            for dx, w in ((318, 30), (430, 52), (620, 88)):          # columns along the walls
                x = 540 + sg * dx
                r = skia.Rect.MakeLTRB(x - w / 2, yc(x), x + w / 2, yf(x) + 6)
                k.drawRect(r, P(shader=lin((x - w / 2, 0), (x + w / 2, 0), ["#dfe6ee", "#9aa6ba"] if sg < 0 else ["#9aa6ba", "#dfe6ee"])))
                k.drawRect(r, P(INK, 1, 6))
                for y0 in (yc(x) - 4, yf(x) - w * .32):
                    r = skia.Rect.MakeXYWH(x - w * .68, y0, w * 1.36, w * .36)
                    k.drawRect(r, P("#c3ccd8"))
                    k.drawRect(r, P(INK, 1, 5.4))

    with layer(c, cf=cf) if cf is not None else layer(c):
        with cam(c, cx, cy, z):
            bg(c, "balai", base)
            wn = arch(430, 470, 220, 520)
            c.drawPath(wn, P(shader=lin((0, 470), (0, 990), list(glass))))
            c.drawPath(wn, P(INK, 1, 26))
            c.drawPath(wn, P("#e8edf3", 1, 17))
            bars(c, 430, 470, 220, 520, 6, 9)
    with cam(c, cx, cy, z):
        glow(c, 540, 760, 460, light, .50 * a)
        for i in range(6):                                           # light between the bars, all the way to us
            u0, u1 = (i + .16) / 6, (i + .84) / 6
            x0, x1 = 430 + 220 * u0, 430 + 220 * u1
            b0, b1 = 540 + (x0 - 540) * 4.6 + skew, 540 + (x1 - 540) * 4.6 + skew
            c.drawPath(poly([(x0, 1062), (x1, 1062), (b1, 1800), (b0, 1800)]), P(shader=lin((0, 1062), (0, 1800), [C(light, a), C(light, a * .62), C(light, 0)], [0, .55, 1])))


def bayang(c, x, y, s, skew, a=.34):
    """The long shadow of somebody who stands against that window."""
    L = 330 * s
    k = (x - 540 + skew * .30) / 700
    q = spline([(x - 24 * s, y), (x - 34 * s + k * L * .5, y + L * .5), (x - 44 * s + k * L, y + L), (x + 44 * s + k * L, y + L), (x + 34 * s + k * L * .5, y + L * .5), (x + 24 * s, y)], True)
    c.drawPath(q, P(shader=lin((0, y), (0, y + L), [C("#141c34", a), C("#141c34", 0)]), blur=5))


def hari_demi_hari(c, t, d):
    """Morning, noon, evening: the light walks through the hall, and she with it."""
    u = clamp(t / d)
    skew = lerp(560, -560, u)
    light = mixc("#ffeab0", "#fffdf0", ss(u, .1, .45)) if u < .5 else mixc("#fffdf0", "#ff9a5c", ss(u, .5, .95))
    g0 = mixc("#ffd9a8", "#8fd0f0", ss(u, .05, .4)) if u < .55 else mixc("#8fd0f0", "#a8567c", ss(u, .55, 1))
    g1 = mixc("#fff0cc", "#f4f8ee", ss(u, .05, .4)) if u < .55 else mixc("#f4f8ee", "#ffb46a", ss(u, .55, 1))
    e = ss(u, .55, 1)
    cf = tint(lerp(1.0, .86, e), lerp(1.0, .76, e), lerp(1.02, .92, e), sat=lerp(1, .92, e))
    z = lerp(.93, 1.02, smooth(u))
    cx, cy = 540, lerp(958, 990, smooth(u))
    balai(c, cx, cy, z, t, skew, light, lerp(.75, .62, e), cf, (g0, g1))
    s = .62
    with cam(c, cx, cy, z):
        def p1():
            sw = 14 * math.sin(t * 8)
            bayang(c, 454, 1196, s, skew)
            w = Actor("wife_rumah", 454, f=1, y=1196, s=s, e=TIRED, lean=9, nod=.5).hands(-2, -1, F=(40, 62), B=(30, 40))

            def sapu(k, j):
                a_, b_ = j.hB, (j.hF[0] + 34 + sw * .8, 1186)
                k.drawLine(*a_, *b_, P(INK, 1, 9))
                k.drawLine(*a_, *b_, P("#b98a4c", 1, 4.4))
                k.drawPath(poly([(b_[0] - 5, b_[1] - 22), (b_[0] + 6, b_[1] - 22), (b_[0] + 19 + sw * .3, b_[1] + 9), (b_[0] - 13 + sw * .3, b_[1] + 9)]), P("#e0b45c"))
                k.drawPath(poly([(b_[0] - 5, b_[1] - 22), (b_[0] + 6, b_[1] - 22), (b_[0] + 19 + sw * .3, b_[1] + 9), (b_[0] - 13 + sw * .3, b_[1] + 9)]), P(INK, 1, 4))
            w.draw(c, t, mid=sapu, lean=9 + sw * .12)

        def p2():
            bayang(c, 560, 1128, s * .8, skew)
            w = Actor("wife_rumah", 556, f=1, y=1128, s=s * .82, e=SAD).hands(-2, -1, F=(24, -30), B=(8, 118))
            w.draw(c, t)
            bayang(c, 492, 1134, .34, skew)
            Actor("girl_school", 494, f=1, y=1134, s=SK * .72, e=SAD, nod=-.3).hands(-2, -1, F=(26, -20)).draw(c, t)

        def p3():
            bayang(c, 566, 1238, s, skew)
            contact(c, 566, .9, 1238, .3, 90)
            person(c, "wife_rumah", pose(x=556, y=1238, s=s * 1.06, f=1, seat="simpuh", nod=.8, lean=6, aF=(30, 98), aB=(54, 100)), SAD, t, 1)
        w1, w2 = 1 - ss(u, .30, .40), ss(u, .62, .72)
        for w_, fn in ((w1, p1), (min(1 - w1, 1 - w2), p2), (w2, p3)):
            if w_ > .02:
                with layer(c, w_, cf=tint(lerp(1.0, .92, e), lerp(1.0, .86, e), 1.0, sat=.95)):
                    fn()
        dust(c, t, 22, .5, col="#fff6d0")
    vignette(c, .46)


def tingkap(c, t, w0=126, w1=954, y0=170, y1=1560, mood="dusk"):
    """The barred window from outside: stone all round it. Returns its shape."""
    q = arch(w0, y0, w1 - w0, y1 - y0)

    def wall(k):
        full(k, shader=lin((0, 0), (0, H), {"dusk": ["#6d5a78", "#574a6c", "#322d4c"], "night": ["#3a4570", "#2c3658", "#1b2240"]}[mood]))
        r = random.Random(5)
        for j in range(16):
            y = j * 126
            k.drawLine(-20, y, W + 20, y, P("#1d1a30", .55, 7))
            for i in range(-1, 6):
                x = i * 250 + (j % 2) * 125
                k.drawLine(x, y, x, y + 126, P("#1d1a30", .55, 7))
        k.drawPath(q, P(INK, 1, 104))
        k.drawPath(q, P("#a49ab8" if mood == "dusk" else "#7683ab", 1, 88))
        k.drawPath(q, P(INK, 1, 12))
        r_ = skia.Rect.MakeLTRB(w0 - 90, y1, w1 + 90, y1 + 74)
        k.drawRect(r_, P("#a49ab8" if mood == "dusk" else "#7683ab"))
        k.drawRect(r_, P(INK, 1, 12))
    c.save()
    c.clipPath(q, skia.ClipOp.kDifference, True)
    baked(c, ("tingkap", mood, w0, y0), wall)
    c.restore()
    return q


def terkurung(c, t, d, tb):
    """She holds on to the bars. The walls come nearer with every breath."""
    q = arch(126, 170, 828, 1390)
    br = .5 + .5 * math.sin((t - tb) * 2 * math.pi / 1.05 - 1.2)      # quick, shallow breaths
    z = lerp(2.62, 2.80, smooth(t / d))
    cy = lerp(912, 902, t / d)
    with cam(c, 540, 960, 1.0):
        c.save()
        c.clipPath(q, doAntiAlias=True)
        baked(c, "kurung_in", lambda k: (k.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 0), (0, H), ["#1b1a30", "#2c2a48", "#17162a"]))),
                                         glow(k, 760, 700, 420, "#5a4f86", .35)))
        with cam(c, 540, cy, z):
            with layer(c, cf=tint(1.02, .90, .92, sat=.86)):
                e = ekf(t, (0, ex(mc=-.2, ba=.75, eye=.95, by=.2)), (max(.3, tb - .2), ex(mc=-.25, ba=.95, eye=1.05, by=.5, mo=.18, mw=.2, well=.7)))
                e = mixe(e, ex(mc=-.2, ba=1.0, eye=.88, by=.6, mo=.42, mw=.22, well=1), .6 * br * ss(t, tb - .2, tb + .3))
                w = Actor("wife_rumah", 529, f=1, y=GY + 5 - 5 * br, e=e).hands(-2, -1, F=Wd(576, 1000), B=Wd(504, 990)).body(tb, tb + .5, nod=-.35)
                j = w.draw(c, t, turn=.10, e=e)
        fog = ss(t, tb - .1, tb + .3) * br
        oval(c, 556, 960, 150, 96, "#e8ecff", .16 * fog)
        c.restore()
        c.save()
        c.clipPath(q, doAntiAlias=True)
        xs = [255, 445, 635, 825]
        for y in (430, 1290):
            c.drawLine(100, y, 980, y, P(INK, 1, 46, "butt"))
            c.drawLine(100, y, 980, y, P("#2a2c3e", 1, 30, "butt"))
            c.drawLine(100, y - 8, 980, y - 8, P("#c98a7c", .55, 5, "butt"))
        for i in range(3):
            c.drawCircle(350 + 190 * i, 518, 60, P(INK, 1, 40))
            c.drawCircle(350 + 190 * i, 518, 60, P("#2a2c3e", 1, 25))
        for x in xs:
            c.drawLine(x, 100, x, 1600, P(INK, 1, 44, "butt"))
            c.drawLine(x, 100, x, 1600, P("#2a2c3e", 1, 29, "butt"))
            c.drawLine(x - 8, 100, x - 8, 1600, P("#e0a08c", .55, 5, "butt"))
        for hx, hy in (j.hF, j.hB):                                  # her hands close round two of them
            x, y = 540 + (hx - 540) * z, 960 + (hy - cy) * z
            x = min(xs, key=lambda v: abs(v - x))
            c.drawCircle(x, y, 37, P(SKIN))
            c.drawCircle(x, y, 37, P(INK, 1, 14))
            c.drawPath(spline([(x - 26, y - 6), (x, y - 14), (x + 26, y - 6)]), P(INK, .8, 6))
        c.restore()
        tingkap(c, t)
    glow(c, 980, 300, 620, "#ff9a6a", .22)
    k = ss(t, tb - .1, d) * .30 + .045 * br * ss(t, tb, tb + .4)      # and the picture itself gets narrow
    for x0, x1 in ((-10, W * k), (W * (1 - k), W + 10)):
        c.drawRect(skia.Rect.MakeLTRB(x0, 0, x1, H), P("#000000"))
    for sg, x in ((1, W * k), (-1, W * (1 - k))):
        c.drawRect(skia.Rect.MakeLTRB(min(x, x + sg * 90), 0, max(x, x + sg * 90), H), P(shader=lin((x, 0), (x + sg * 90, 0), [C("#000000", .85), C("#000000", 0)])))
    vignette(c, .60)


def sempit(c, t, d, A):
    a = "n15"
    t1 = A.w(a, "Tapi") - .15
    if t < t1:
        hari_demi_hari(c, t, t1)
    else:
        terkurung(c, t - t1, d - t1, A.w(a, "susah") - t1)


# ================================================================= 26. the name on the screen
def gambar_keluarga(c, w, h, t=0.0):
    """The picture behind that name: he, his wife, their son, and the same golden umbrella. Drawn round (0, 0), w x h."""
    baked(c, "gk_bg", lambda k: (sky(k, ["#5fb4e6", "#bfe3f4", "#fbf3dc"], [0, .6, 1], y1=1150), cloud(k, 300, 560, 1.0, "#ffffff", .95), cloud(k, 860, 700, .8, "#ffffff", .9), hills(k, 1080, 90, "#a9cfa4", 3),
                                 k.drawRect(skia.Rect.MakeLTRB(-60, 1130, W + 60, H), P(shader=lin((0, 1130), (0, 1500), ["#9bcb78", "#6aa554"])))), -w * .75, -h * .62, w * 1.5, w * 1.5 * H / W)
    c.save()
    c.translate(0, 222)
    c.scale(.535, .535)
    c.translate(-556, -GY)
    with layer(c, cf=WARMT):
        um = held(payung, s=1.62, ang=5)
        b = Actor("bos", 442, f=1, e=ex(happy=1, mc=.9, mw=.36, blush=.4)).hands(-2, -1, F=(88, -20), B=(10, 116)).hold("F", um)
        w_ = Actor("isteri_dia", 672, f=-1, e=ex(happy=1, mc=.9, mw=.36, blush=.7)).hands(-2, -1, F=(44, 66), B=(40, 72))
        a_ = Actor("anak_dia", 562, f=1, y=GY + 22, e=JOY).hands(-2, -1, F=(46, 30), B=(20, 60))
        b.draw(c, 0)
        w_.draw(c, 0)
        a_.draw(c, 0)
    c.restore()


def telefon(c, x, y, s=1.0, ang=0.0, lit=1.0, t=0.0, name=1.0, her=None):
    """His phone, ringing: the screen is 400 x 800. her(c): what the dark glass mirrors when it goes out."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    body = skia.Path()
    body.addRoundRect(skia.Rect.MakeXYWH(-222, -424, 444, 848), 58, 58)
    c.drawPath(body, P("#0d0d14"))
    c.drawPath(body, P(INK, 1, 13))
    c.drawPath(body, P("#8a93a8", .8, 4))
    scr = skia.Path()
    scr.addRoundRect(skia.Rect.MakeXYWH(-200, -400, 400, 800), 40, 40)
    c.save()
    c.clipPath(scr, doAntiAlias=True)
    c.drawPath(scr, P("#0b0c16"))
    if her:
        her(c)
    if lit > 0:
        c.saveLayer(None, P(a=lit))
        gambar_keluarga(c, 400, 800, t)
        c.drawRect(skia.Rect.MakeXYWH(-200, -400, 400, 260), P(shader=lin((0, -400), (0, -140), [C("#0b1230", .90), C("#0b1230", .62), C("#0b1230", 0)], [0, .6, 1])))
        c.drawRect(skia.Rect.MakeXYWH(-200, 130, 400, 270), P(shader=lin((0, 130), (0, 400), [C("#0b1230", 0), C("#0b1230", .88)])))
        text(c, "panggilan masuk", 0, -334, font("Poppins-SemiBold", 25), "#dfe6ff")
        with layer(c, name):
            text(c, "Isteri", -20, -254, font("Baloo2-ExtraBold", 96), "#ffffff")
            heart(c, 132, -284, 24 + 3 * math.sin(t * 7), "#ff4d6a")
        for x0, col, r in ((-106, "#ff4b4b", 135), (106, "#3ccf6a", 0)):
            pu = .5 + .5 * math.sin(t * 9 + (x0 > 0) * 1.6)
            c.drawCircle(x0, 306, 50 + 9 * pu, P(col, .30))
            c.drawCircle(x0, 306, 47, P(col))
            c.save()
            c.translate(x0, 306)
            c.rotate(r)
            q = skia.Path()
            q.moveTo(-21, -10)
            q.quadTo(-8, 20, 21, 21)
            c.drawPath(q, P("#ffffff", 1, 11))
            c.drawLine(-22, -17, -14, -4, P("#ffffff", 1, 13))
            c.drawLine(10, 23, 22, 15, P("#ffffff", 1, 13))
            c.restore()
        c.restore()
    c.drawPath(poly([(-60, -400), (60, -400), (-150, 400), (-270, 400)]), P("#ffffff", .055))
    c.restore()
    c.drawRoundRect(skia.Rect.MakeXYWH(-46, -386, 92, 22), 11, 11, P("#050509"))
    c.restore()


def dengung(t, first=.16, on=.62, every=1.02):
    """1 while the phone buzzes, 0 in between."""
    u = (t - first) % every if t > first else 9
    return 1.0 if u < on else 0.0


def skrin(c, t, d, A):
    a = "n16"
    tn, ti = A.w(a, "Nama") - .15, A.w(a, "Isteri")
    k = smooth(prog(t, tn - .2, ti + .35))
    bz = dengung(t)
    jx, ja = bz * 5 * math.sin(t * 173), bz * 1.1 * math.sin(t * 151)
    z = lerp(lerp(.94, 1.0, smooth(prog(t, 0, tn))), 1.50, k)
    dx, dy = drift(t, .7, 79)
    baked(c, "skrin_tb", lambda q: (q.drawRect(skia.Rect.MakeWH(W + 200, H + 200), P(shader=lin((0, 0), (W, H), ["#33263a", "#241a2e", "#140f1e"]))),
                                    [q.drawLine(-20, i * 214 + 60, W + 200, i * 214 + 30, P("#0f0a16", .7, 8)) for i in range(10)],
                                    [q.drawPath(spline([(r.uniform(0, W) + j * 60, r.uniform(0, H) + (j % 2) * 9) for j in range(1)] + [(r.uniform(0, W), r.uniform(0, H))]), P("#0f0a16", .3, 3)) for r in [random.Random(3)] for _ in range(6)]),
          -60, -60, W + 120, H + 120)
    with cam(c, lerp(540, 628, k) + dx, lerp(960, 1062, k) + dy, z):
        lit = .92 + .08 * math.sin(t * 11)
        glow(c, 628, 960, 760, "#7fb2ff", .62 * lit)
        # a glass of water: rings run over it with every buzz
        gx, gy = 236, 1010
        c.drawCircle(gx + 14, gy + 20, 128, P("#000000", .35, blur=14))
        c.drawCircle(gx, gy, 122, P("#aac4ea", .30))
        c.drawCircle(gx, gy, 122, P(INK, 1, 13))
        c.drawCircle(gx, gy, 122, P("#cfe0fb", .8, 5))
        c.drawCircle(gx, gy, 100, P("#6f97d8", .42))
        for i in range(4):
            u = (t * 2.6 + i / 4) % 1
            if bz:
                c.drawCircle(gx, gy, 96 * u, P("#eaf4ff", .8 * (1 - u), 4))
        c.drawPath(spline([(gx - 70, gy - 50), (gx - 44, gy - 76), (gx - 8, gy - 88)]), P("#ffffff", .8, 9))
        c.save()
        c.translate(20, 26)
        c.drawRoundRect(skia.Rect.MakeXYWH(628 - 236, 930 - 430, 472, 880), 70, 70, P("#000000", .45, blur=22))
        c.restore()
        fog = 9 * (1 - ss(t, ti - .55, ti - .10))                    # the name comes into focus when she says it
        with layer(c, **(dict(imf=skia.ImageFilters.Blur(fog, fog)) if fog > .3 else {})):
            telefon(c, 628 + jx, 930, 1.0, 5 + ja, 1, t, 1)
    vignette(c, .60)


# ================================================================= 27. and I was standing right there
def isteri_lain(c, t, d, A):
    a = "n17"
    t1, te = A.w(a, "Rupanya") - .15, A.e(a)
    if t < t1:                                                       # her face in the light of his phone
        cx, cy, z = face_push(t, t1, 520, SW, (2.75, 3.05), y=850, seed=83)
        baked(c, "il_bg", lambda k: dewan(k, 560, 900, 1.9, 0, True), blur=12)
        full(c, "#060a1c", .45)
        bz = dengung(t + .45)
        lit = .72 + .28 * bz * (.7 + .3 * math.sin(t * 60))
        glow(c, 540, 1560, 900, "#7fb2ff", .60 * lit)
        with cam(c, cx, cy, z):
            tr = .9 * math.sin(t * 27)
            with layer(c, cf=tint(.70, .84, 1.12, sat=.72)):
                w = Actor("wife_rumah", 520 + tr * .4, f=1, e=ex(eye=1.15, by=.35, ba=.5, mc=-.1, mw=.18, blush=.1, ly=.9)).hands(-2, -1, F=(24, 62), B=(20, 70)).body(-2, -1, nod=.55)
                w.feel(.45, ex(eye=1.28, by=.75, ba=.85, mc=-.25, mo=.22, mw=.18, blush=0, ly=.8, well=.6), .5)
                w.draw(c, t)
            glow(c, 530, 1010, 210, "#9cc6ff", .55 * lit)
        vignette(c, .66)
        return
    u, D = t - t1, d - t1
    off = te + .18 - t1                                              # the call ends, the glass goes black, and there she is
    dark = ss(u, off, off + .10)
    z = lerp(1.62, 1.78, smooth(u / D))
    dx, dy = drift(t, .6, 85)
    baked(c, "skrin_tb2", lambda q: (q.drawRect(skia.Rect.MakeWH(W + 200, H + 200), P(shader=lin((0, 0), (W, H), ["#33263a", "#241a2e", "#140f1e"]))),
                                     [q.drawLine(-20, i * 214 + 60, W + 200, i * 214 + 30, P("#0f0a16", .7, 8)) for i in range(10)]), -60, -60, W + 120, H + 120)
    bz = dengung(u, .1) * (1 - dark)

    def her(k):
        k.saveLayer(None, P(a=.62 * ss(u, off + .10, off + .60)))
        k.save()
        k.scale(1.78, 1.78)
        k.translate(-524, -(GY - 366 * SW) + 4)
        with layer(k, cf=tint(.62, .72, 1.0, sat=.55), imf=skia.ImageFilters.Blur(1.4, 1.4)):
            w = Actor("wife_rumah", 520, f=1, e=ex(mc=-.45, ba=.95, by=.2, eye=.95, well=1, tear=.9, blush=.1)).hands(-2, -1, F=(24, 62), B=(20, 70)).body(-2, -1, nod=.35)
            w.draw(k, t, turn=.12, shadow=0)
        k.restore()
        k.restore()
    with cam(c, 540 + dx, 960 + dy, 1.0):
        glow(c, 540, 790, 900, "#7fb2ff", .60 * (1 - dark))
        telefon(c, 540 + bz * 4 * math.sin(t * 173), 782, z, 2 + bz * .7 * math.sin(t * 151), 1 - dark, t, 1, her)
    vignette(c, lerp(.55, .70, dark))


# ================================================================= 28. he has the key
def kerusi(c, x, y, col="#6a2f3b"):
    """His armchair with a high back, y = seat (sit() fits when y = GY - 98). Draw it before him."""
    for sx in (-86, 86):
        c.drawLine(x + sx, y + 66, x + sx, y + 97, P(INK, 1, 24))
        c.drawLine(x + sx, y + 66, x + sx, y + 97, P("#3a2418", 1, 14))
    b = skia.Path()
    b.moveTo(x - 104, y + 40)
    b.lineTo(x - 112, y - 190)
    b.cubicTo(x - 112, y - 292, x + 112, y - 292, x + 112, y - 190)
    b.lineTo(x + 104, y + 40)
    b.close()
    shape(c, b, shade(col, -.10), INK, 6)
    for i in range(3):
        for j in range(3 - i % 2):
            c.drawCircle(x + (j - (2 - i % 2) / 2) * 62, y - 198 + i * 56, 5.5, P(shade(col, -.45)))
    r = skia.Rect.MakeXYWH(x - 100, y, 200, 74)
    c.drawRoundRect(r, 22, 22, P(col))
    c.drawRoundRect(r, 22, 22, P(INK, 1, 6))
    for sg in (-1, 1):
        r = skia.Rect.MakeXYWH(x + sg * 112 - 27, y - 66, 54, 146)
        c.drawRoundRect(r, 25, 25, P(shade(col, .07)))
        c.drawRoundRect(r, 25, 25, P(INK, 1, 6))
        c.drawCircle(x + sg * 112, y - 40, 9, P("#d9ac45"))


def pegang(c, t, d, A):
    a = "n18"
    t1, t2, te = A.w(a, "Tapi") - .12, A.w(a, "dia") - .15, A.e(a)
    if t < t1:                                                       # with the same bag, at the same door
        cx, cy, z = push(t, t1, (640, 668), (1.52, 1.64), feet=1312, seed=87)
        go = .72
        press = 30 * bump(t, go + .30, go + .44, go + .62, go + .8)
        dewan(c, cx, cy, z, t, True, turn=press)
        with cam(c, cx, cy, z):
            barlight(c, WX + 6, 1186, WW, 330, 210, a=.34)
            with layer(c, cf=NIGHT):
                w = Actor("wife_rumah", 548, f=1, e=WORRY).walk(-.9, go - .05, 748).hands(-2, -1, B=(20, 116)).hold("B", lambda k, x, y: beg(k, x, y - 4, .88)).hands(go - .25, go + .22, F=Wd(890, 930)).hands(go + .30, go + .44, F=Wd(886, 946))
                w.feel(go + .6, ex(mc=-.4, ba=.9, by=.4, eye=1.1, mw=.22, blush=.2)).body(go - .2, go + .3, lean=4)
                g = Actor("girl_school", 412, f=1, y=GY + 14, e=WORRY).walk(-.9, go + .02, 622).hands(-2, -1, F=(30, 40), B=(24, 50)).hold("F", tied(.80, 12))
                g.draw(c, t)
                w.draw(c, t)
        full(c, "#0a1230", .18)
        vignette(c, .60)
        return
    if t < t2:                                                       # the keys dance on his finger
        u, D = t - t1, t2 - t1
        baked(c, "kunci_bg", lambda k: dewan(k, 330, 900, 2.0, 0, True), blur=13)
        full(c, "#0a0f24", .42)
        glow(c, 900, 420, 760, "#ffc873", .34)
        with cam(c, 540, 960, lerp(1.0, 1.08, u / D)):
            an = 560 * u
            hx, hy = 620, 830
            rad_ = math.radians(an)
            gugus(c, 392 + 26 * math.sin(rad_), hy - 26 * math.cos(rad_), 3.0, an, 1.25)
            tangan_jari(c, (1500, 1720), (hx, hy), 184, 112, 190, ("#3b3f52", .50), None, 37)
            for i in range(3):
                q = (u * 1.9 + i * .37) % 1
                sparkle(c, 392 + 150 * math.cos(i * 2.1 + 1), hy + 150 * math.sin(i * 2.1 + 1), 34 * math.sin(math.pi * q), 1, "#fff6d0", 80 * q)
        vignette(c, .60)
        return
    u, D = t - t2, d - t2                                            # and his hand closes round them
    cx, cy, z = push(u, D, (560, 552), (2.15, 2.42), feet=(1500, 1560), seed=89)
    dewan(c, cx - 190, cy, z, t, True, door=False)
    full(c, "#0a0f24", .30)
    with cam(c, cx, cy, z):
        glow(c, 760, 860, 420, "#ffc873", .50)
        shut = te + .10 - t2
        k = ss(u, shut, shut + .22)
        with layer(c, cf=tint(.92, .86, .90, sat=.9)):
            kerusi(c, 580, GY - 98)
            an = 560 * (u + t2 - t1) if u < shut else 0
            b = Actor("bos_rumah", 580, f=-1, e=ex(eye=.78, lid=.2, mc=.34, mw=.3, smirk=.8, ba=-.25, blush=0)).sit(-3, -2).hands(-2, -1, F=(66, 20), B=(40, 88)).hands(shut, shut + .30, F=(58, 30)).feel(shut, ex(eye=.80, lid=-.2, mc=.02, mw=.28, ba=-.6, blush=0), .35)
            if k < 1:
                b.hold("F", lambda q, x, y: gugus(q, x, y, lerp(.62, .20, k), an if u < shut else 0, 1.2), where="mid")
            b.draw(c, t)
    vignette(c, .64)


# ================================================================= 29. every time he comes home
def balik(c, t, d):
    """Headlights on the wall; both of them know what it means."""
    cx, cy, z = push(t, d, (470, 484), (1.62, 1.74), feet=1330, seed=91)
    dewan(c, cx, cy, z, t, True)
    with cam(c, cx, cy, z):
        beam(c, lerp(150, 760, smooth(prog(t, .05, d + .2))), ss(t, 0, .2))
        with layer(c, cf=NIGHT):
            contact(c, 420, 1.5, GY + 12, .34, 110)
            up = ss(t, .30, .62)
            p = pose(x=410, y=GY + 10, s=1.18, f=1, seat="simpuh", nod=lerp(.8, -.15, up), lean=lerp(6, 0, up), aF=(lerp(50, 34, up), lerp(92, 58, up)), aB=(lerp(60, 44, up), lerp(92, 62, up)))
            person(c, "wife_rumah", p, ekf(t, (.25, SAD), (.65, FEAR)), t, 1)
            g = Actor("girl_school", 560, f=-1, y=GY + 26, e=SAD, seat="simpuh", nod=.7).hands(-2, -1, F=(40, 88), B=(30, 92)).feel(.30, FEAR).body(.28, .55, nod=-.2).hands(.45, .80, F=(66, 60), B=(60, 66)).turn(.35, 1)
            kita(c, 636, GY + 34, .30, 78)
            g.draw(c, t)
        full(c, "#ffeebc", .05)
    vignette(c, .60)


def terjah(c, t, d):
    """The door flies open."""
    op = back_out(prog(t, .05, .25), 1.6)
    hit = math.exp(-6 * max(0, t - .20)) * (t > .20)
    cx, cy, z = push(t, d, (636, 652), (1.36, 1.54), feet=1330, seed=93)
    cx += 16 * hit * math.sin(t * 70)
    cy += 12 * hit * math.cos(t * 83)

    def outside(k):
        full(k, shader=lin((0, DY), (0, DY + DH), ["#fff0c4", "#ffe3a0", "#ffd27a"]))
        glow(k, 840, 860, 420, "#ffffff", .9)
    dewan(c, cx, cy, z, t, True, op=op, view=outside)
    with cam(c, cx, cy, z):
        lt = ss(t, .06, .26)
        c.drawRect(skia.Rect.MakeXYWH(DX, DY, DW * op * .95, DH), P("#fff0c4", .0))
        c.drawPath(poly([(DX, 1184), (DX + DW * .5 * op, 1184), (DX + 180, 1700), (DX - 470, 1700)]), P(shader=lin((0, 1184), (0, 1700), [C("#ffe7ae", .85 * lt), C("#ffe7ae", 0)])))
        c.drawPath(poly([(738, 1190), (806, 1190), (640, 1640), (430, 1640)]), P(shader=lin((0, 1190), (0, 1640), [C("#0b1024", .8 * lt), C("#0b1024", 0)])))
        with layer(c, lt, cf=tint(.20, .20, .32, sat=.6)):           # only his outline in the light
            b = Actor("bos_rumah", 772, f=-1, y=GY - 58, e=ANGRY).walk(.20, max(.9, d + .2), 700).hands(-2, -1, F=(30, 104), B=(16, 112))
            b.draw(c, t, shadow=0)
        with layer(c, cf=tint(.42, .46, .72, sat=.7)):               # the two of them, close to us
            jump = bump(t, .20, .30, .36, .55)
            w = Actor("wife_rumah", 470, f=1, y=GY + 74, s=SW * 1.18, e=FEAR).hands(-2, -1, F=(14, 104), B=(-6, 80)).body(.2, .45, lean=-5)
            g = Actor("girl_school", 392, f=1, y=GY + 86, s=SK * 1.18, e=FEAR).hands(-2, -1, F=(52, 20), B=(40, 34))
            g.draw(c, t, hy=-8 * jump)
            w.draw(c, t, hy=-8 * jump)
    flash(c, .5 * bump(t, .16, .22, .24, .42), "#fff0c4")
    vignette(c, .58)


def bengis(c, t, d):
    """His face, again and again."""
    n = int(t / .46) % 2
    u = t % .46
    zz = (3.7, 4.7)[n] + .5 * u
    sg = (1, -1)[n]
    full(c, shader=rad(W / 2, 760, 1300, ["#7a2330", "#3a1424", "#120a18"], [0, .5, 1]))
    r = random.Random(int(t * 12))
    for i in range(26):                                              # anger in the air
        an = i * 2 * math.pi / 26 + r.uniform(-.05, .05)
        r0 = r.uniform(520, 640)
        q = poly([(540 + math.cos(an - .012) * r0, 760 + math.sin(an - .012) * r0), (540 + math.cos(an + .035) * 1500, 760 + math.sin(an + .035) * 1500), (540 + math.cos(an - .035) * 1500, 760 + math.sin(an - .035) * 1500)])
        c.drawPath(q, P("#0c0712", .55))
    c.save()
    c.rotate(-5 * sg, 540, 800)
    sh = 5 * math.sin(t * 61)
    with cam(c, 540 + 52 * sg + sh * .4, GY - 366 * SB + (46, 34)[n] + sh * .3, zz):
        with layer(c, cf=tint(1.02, .84, .84, sat=.95)):
            mo = .35 + .55 * abs(math.sin(t * 8.6))
            b = Actor("bos_rumah", 540, f=sg, e=dict(RAGE, mo=mo), lean=7).hands(-2, -1, F=(66, 40), B=(20, 110))
            b.draw(c, t, shadow=0)
    c.restore()
    vignette(c, .55)


def marah(c, t, d, A):
    a = "n19"
    t1, t2 = A.w(a, "setiap") + .30, A.w(a, "marah-marah") - .10
    if t < t1:
        balik(c, t, t1)
    elif t < t2:
        terjah(c, t - t1, t2 - t1)
    else:
        bengis(c, t - t2, d - t2)


# ================================================================= 30. "the house is a mess, the rice is cold"
def krayon(c, x, y, ang=0.0, col="#e2474d", s=1.0):
    """A wax crayon, (x, y) = its middle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = poly([(-46, -11), (32, -11), (54, -3), (54, 3), (32, 11), (-46, 11)])
    c.drawPath(q, P(col))
    c.drawRect(skia.Rect.MakeXYWH(-30, -11, 44, 22), P(shade(col, -.28)))
    c.drawRect(skia.Rect.MakeXYWH(-30, -7, 44, 3), P("#ffffff", .6))
    c.drawPath(q, P(INK, 1, 6))
    c.restore()


def bersepah(c, t, d, A):
    """Everything shines. One crayon lies on the floor, and he points at it."""
    cx, cy, z = push(t, d, (520, 540), (1.42, 1.56), feet=1316, seed=95)
    dewan(c, cx, cy, z, t, True, door=False)
    with cam(c, cx, cy, z):
        glow(c, 540, 700, 760, "#ffc873", .30)
        chandelier(c, 560, 300, .9, t, 1, 150)
        krayon(c, 566, GY + 12, -14, s=.74)
        sparkle(c, 614, GY - 6, 15 * bump(t, .3, .6, .7, 1.1), 1)
        with layer(c, cf=tint(.95, .90, .96, sat=.94)):
            jab = .5 + .5 * math.sin(t * 15)
            b = Actor("bos_rumah", 728, f=-1, e=RAGE, lean=10).hands(-2, -1, F=lambda q: (92 + 7 * math.sin(q * 15), 86 + 5 * math.sin(q * 15)), B=(30, 96))
            w = Actor("wife_rumah", 418, f=1, e=WORRY).hands(-2, -1, F=(24, 74), B=(18, 80)).body(-2, -1, nod=.9, lean=2).feel(.1, ex(mc=-.35, ba=.9, eye=.75, lid=.3, mw=.2, blush=.1))
            g = Actor("girl_school", 316, f=1, y=GY + 14, e=FEAR).hands(-2, -1, F=(54, -2), B=(46, 10)).body(-2, -1, lean=-3)
            w.draw(c, t, hy=-3 * bump(t, .10, .16, .2, .34))
            g.draw(c, t)
            b.draw(c, t, A.talk("b05", t), lean=10 + 2 * jab)
    vignette(c, .52)


def sejuk(c, t, d):
    """The rice is so hot that it smokes. He sweeps it off the table."""
    hit = min(.62, d * .42)
    baked(c, "sejuk_bg", lambda k: dewan(k, 480, 860, 1.9, 0, True, door=False), blur=11)
    glow(c, 540, 420, 900, "#ffc873", .42)
    sh = 11 * math.exp(-7 * max(0, t - hit)) * (t > hit)
    z = lerp(1.0, 1.08, smooth(t / d))
    with cam(c, 540 + sh * math.sin(t * 90), 960 + sh * math.cos(t * 77), z):
        top = 1090
        c.drawPath(poly([(-60, top), (1140, top), (1260, H + 80), (-180, H + 80)]), P(shader=lin((0, top), (0, H), ["#f7f8fd", "#c6cde0"])))
        c.drawLine(-60, top, 1140, top, P(INK, 1, 9))
        for x in (190, 860):
            c.drawLine(x, top, x + (x - 540) * .30, H, P("#aeb7cf", .7, 7))
        for x, s_ in ((208, 1.5), (890, 1.5)):                       # everything in its place
            oval(c, x, top + 150, 128, 38, "#ffffff")
            c.drawOval(skia.Rect.MakeLTRB(x - 128, top + 112, x + 128, top + 188), P(INK, 1, 8))
            c.drawOval(skia.Rect.MakeLTRB(x - 92, top + 124, x + 92, top + 174), P("#5b8fc0", 1, 5))
        k = prog(t, hit, hit + .42)
        px, py = 540 + 980 * k, top + 96 - 150 * math.sin(math.pi * min(1, k * 1.15)) + 260 * k * k
        soft_shadow(c, 540 + 700 * k, top + 170, 250 * (1 - .5 * k), 34, .32 * (1 - k))
        c.save()
        c.translate(px, py)
        c.rotate(64 * k)
        rice = skia.Path()
        rice.moveTo(-170, 6)
        rice.cubicTo(-150, -150, 150, -150, 170, 6)
        rice.close()
        shape(c, rice, "#ffffff", INK, 9)
        r = random.Random(6)
        for i in range(46):
            a = r.uniform(-1, 1)
            y = -r.uniform(4, 104) * (1 - a * a * .8)
            c.save()
            c.translate(a * 140, y)
            c.rotate(r.uniform(-70, 70))
            oval(c, 0, 0, 13, 5.5, "#dfe5f1")
            c.restore()
        pl = skia.Path()
        pl.moveTo(-236, -6)
        pl.lineTo(236, -6)
        pl.quadTo(170, 62, 92, 62)
        pl.lineTo(-92, 62)
        pl.quadTo(-170, 62, -236, -6)
        pl.close()
        shape(c, pl, "#f7f4ea", INK, 9)
        c.drawLine(-196, 12, 196, 12, P("#5b8fc0", 1, 8))
        c.restore()
        if t < hit + .1:                                             # steam: the rice is anything but cold
            for i in range(5):
                q = [(540 + (i - 2) * 58 + 24 * math.sin(t * 2.6 + i * 1.7 + j * .9), top - 40 - j * 62) for j in range(8)]
                c.drawPath(spline(q), P("#ffffff", .46 * (1 - prog(t, hit - .1, hit + .1)), 19, blur=6))
        for i in range(40):                                          # grains fly
            r = random.Random(40 + i)
            u = t - hit - r.uniform(0, .10)
            if u > 0:
                vx, vy = r.uniform(180, 1250), r.uniform(-1050, -180)
                x, y = 520 + r.uniform(-120, 120) + vx * u, top + 20 + vy * u + 1500 * u * u
                c.save()
                c.translate(x, y)
                c.rotate(u * 700 + i * 30)
                oval(c, 0, 0, 14, 6, "#ffffff")
                c.drawOval(skia.Rect.MakeLTRB(-14, -6, 14, 6), P("#4a4a5c", .6, 2.6))
                c.restore()
        sw = kf(t, (hit - .30, 0), (hit + .03, 1), (hit + .30, 1.6))  # the back of his hand
        x = lerp(-260, 300, min(1, sw)) + 760 * max(0, sw - 1)
        big_hand(c, (x - 660, top - 420), (x, top + 66), 92, ("#3b3f52", .52))
    vignette(c, .52)


def makan(c, t, d, A):
    a = "b05"
    t1 = A.w(a, "Nasi") - .12
    if t < t1:
        bersepah(c, t, t1, A)
    else:
        sejuk(c, t - t1, d - t1)


# ================================================================= 31. the drawing
def lantai(k):
    """His marble floor from above."""
    k.drawRect(skia.Rect.MakeWH(W + 200, H + 200), P(shader=lin((0, 0), (W, H), ["#5a6aa2", "#3f4d7c", "#2a3560"])))
    for i in range(-1, 5):
        k.drawLine(-20, i * 520 + 110, W + 200, i * 520 + 110, P("#ffffff", .16, 6))
        k.drawLine(i * 520 + 20, -20, i * 520 + 20, H + 200, P("#ffffff", .16, 6))
    for x, w in ((300, 130), (620, 60), (980, 240)):
        k.drawPath(poly([(x, 0), (x + w, 0), (x + w - 700, H + 200), (x - 700, H + 200)]), P("#ffffff", .045))


def rampas(c, t, d):
    """She draws. A shadow falls on the paper, and a hand."""
    baked(c, "lantai", lantai, -60, -60, W + 160, H + 160)
    sh, grab = .55, max(1.15, d - .95)
    z = lerp(1.0, 1.07, smooth(t / d))
    with cam(c, 540, 960, z):
        glow(c, 540, 860, 760, "#ffd9a0", .30)
        for x, y, a_, col in ((196, 1390, 24, "#f7c948"), (868, 1420, -38, "#5fae7a"), (930, 1290, 12, "#5b8fc0")):
            krayon(c, x + 6, y + 12, a_, "#1c2342", 1.25)
            krayon(c, x, y, a_, col, 1.25)
        pull = ease_out(prog(t, grab, grab + .40), 1.6) if t > grab else 0
        px, py, an = 540 + 60 * pull, 850 - 1700 * pull, -3 + 16 * pull
        c.save()
        c.translate(px, py)
        c.rotate(an)
        c.drawRect(skia.Rect.MakeXYWH(-318, -404, 660, 840), P("#0b1024", .40 * (1 - pull), blur=16))
        c.restore()
        kita(c, px, py, 2.62, an, .22 * ss(t, grab - .05, grab + .1))
        # her hand still colours the grass
        stop = ss(t, sh + .30, sh + .46)
        an_ = 2 * math.pi * 2.6 * min(t, sh + .38)
        hx, hy = 660 + 74 * math.sin(an_), 1196 + 12 * math.sin(2 * an_)
        back = ss(t, grab + .05, grab + .45)
        hx, hy = hx + 90 * back, hy + 170 * back
        krayon(c, hx - 42, hy - 42, 46, "#5fae7a", 1.3)
        big_hand(c, (hx + 520, hy + 860), (hx, hy), 58, ("#ffcf3f", .56))
        k = ss(t, sh, sh + .55)                                      # his shadow
        c.save()
        c.translate(520, lerp(-1500, -260, k))
        q = spline([(-520, 1500), (-560, 700), (-330, 480), (-180, 410), (-230, 120), (0, -90), (230, 120), (180, 410), (330, 480), (560, 700), (520, 1500)], True)
        c.drawPath(q, P("#070a1c", .56, blur=20))
        c.restore()
        come = ss(t, grab - .42, grab - .02)
        gx, gy = 560 + 60 * pull, lerp(-420, 500, come) - 1700 * pull
        if come > 0:
            big_hand(c, (gx + 300, gy - 1000), (gx, gy), 104, ("#3b3f52", .42))
    vignette(c, .60)


def ramas(c, t, d):
    """He crushes it and lets it fall in front of her."""
    drop = min(1.05, d * .40)
    z = lerp(1.92, 2.14, smooth(t / d))
    dx, dy = drift(t, .7, 99)
    cx, cy = lerp(520, 470, smooth(prog(t, drop, d))) + dx, lerp(1096, 1150, smooth(prog(t, drop, d))) + dy
    dewan(c, cx - 60, cy, z, t, True, door=False)
    full(c, "#0a1230", .20)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.86, .86, 1.0, sat=.9)):
            contact(c, 404, 1.0, GY + 28, .34, 90)
            fear = .8 * math.sin(t * 29)
            g = Actor("girl_school", 392, f=1, y=GY + 26, e=FEAR, seat="simpuh").hands(-2, -1, F=(34, 58), B=(44, 52)).body(-2, -1, nod=-.6, lean=-6)
            g.feel(drop + .30, ex(mc=-.5, ba=1.0, by=.3, eye=1.0, well=1, blush=.4), .5).body(drop + .15, drop + .6, nod=.55, lean=3).feel(drop + 1.0, CRY, .6)
            g.hands(drop + .95, drop + 1.5, F=(72, 104), B=(56, 96))
            j = g.draw(c, t, hipx=fear * .2)
            # he: only the part of him that she can see
            crush = ss(t, .02, .55)
            hx, hy = 602, lerp(958, 930, crush)
            b = Actor("bos_rumah", 716, f=-1, y=GY + 34, s=SB * 1.30, e=ANGRY).body(-2, -1, nod=.5)
            sep = lerp(58, 15, crush) * (1 - ss(t, drop - .12, drop + .02)) + 62 * ss(t, drop - .12, drop + .02)
            tw = 7 * math.sin(t * 24) * bump(t, .1, .2, drop - .3, drop - .15)
            b.hands(-2, -1, F=lambda q: Wd(hx + sep, hy + tw), B=lambda q: Wd(hx - sep, hy - tw))

            def paper(k, jj):
                if t < drop:
                    if crush < .75:
                        kita(k, hx, hy, .46 * (1 - .55 * crush), 8 * math.sin(t * 20), .9)
                    if crush > .45:
                        paper_ball(k, hx, hy, lerp(20, 29, crush), t * 260)
            b.draw(c, t, held_b=paper)
            if t >= drop:                                            # it falls, jumps twice, rolls to her knees
                u = t - drop
                x = kf(u, (0, hx), (.34, 560), (.62, 520), (.86, 492), (1.15, 482))
                g0 = GY + 22
                if u < .34:
                    y = lerp(hy, g0, (u / .34) ** 2)
                elif u < .62:
                    y = g0 - 52 * math.sin(math.pi * (u - .34) / .28)
                elif u < .86:
                    y = g0 - 16 * math.sin(math.pi * (u - .62) / .24)
                else:
                    y = g0
                soft_shadow(c, x, g0 + 26, 34, 7, .35)
                paper_ball(c, x, y, 29, -260 * min(u, 1.0))
        glow(c, 720, 900, 300, "#ff8a6a", .10)
    vignette(c, .64)


def lukisan(c, t, d, A):
    a = "n20"
    t1 = A.w(a, "pada") - .18
    if t < t1:
        rampas(c, t, t1)
    else:
        ramas(c, t - t1, d - t1)


# ================================================================= 32. a glass of water
def gelas(c, x, y, s=1.0, ang=0.0, fill=.72, slosh=0.0):
    """A glass of water, (x, y) = its middle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = poly([(-15, -24), (15, -24), (12, 24), (-12, 24)])
    c.drawPath(q, P("#dfeefb", .45))
    if fill > 0:
        y0 = lerp(22, -20, fill)
        w = lerp(12, 14.7, fill)
        c.save()
        c.clipPath(q, doAntiAlias=True)
        c.drawPath(poly([(-18, y0 - slosh), (18, y0 + slosh), (18, 26), (-18, 26)]), P("#6fb4ec", .9))
        c.drawLine(-w, y0 - slosh, w, y0 + slosh, P("#e6f5ff", .95, 3))
        c.restore()
    c.drawLine(-8, -15, -6, 14, P("#ffffff", .85, 3))
    c.drawPath(q, P(INK, 1, 4.6))
    c.restore()


def sofa_dia(c, t, x=718, y=GY - 98):
    glow(c, 860, 760, 460, "#ffc873", .46)
    kerusi(c, x, y)


def air(c, t, d, A):
    a = "a04"
    tb, te = A.w(a, "Adik") - .1, A.e(a)
    cx, cy, z = push(t, d, (560, 578), (1.66, 1.92), feet=1326, seed=101)
    dewan(c, cx, cy, z, t, True, door=False)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.96, .92, .96, sat=.95)):
            sofa_dia(c, t)
            b = Actor("bos_rumah", 716, f=-1, e=ex(eye=.16, lid=0, mc=-.35, mw=.28, ba=-.55, by=.1, blush=0)).sit(-3, -2).hands(-2, -1, F=(66, 62), B=(46, 82)).body(-2, -1, nod=-.45, lean=-4, tilt=-3)
            b.feel(tb + .1, ex(eye=.80, lid=.25, mc=-.36, mw=.28, ba=-.6, blush=0), .35).body(tb, tb + .5, nod=.35, lean=3, tilt=0).feel(te, ex(eye=.88, lid=-.4, mc=-.45, mw=.3, ba=-.95, blush=0), .35)
            b.draw(c, t)
            wob = 2.4 * math.sin(t * 9)
            g = Actor("girl_school", 262, f=1, y=GY + 16, e=ex(by=.4, ba=.5, eye=1.08, mc=.25, mw=.22, blush=.6)).walk(-.7, .95, 466).hands(-2, -1, F=(46, 42), B=(56, 46)).hold("F", lambda k, x, y: gelas(k, x + 7, y - 13, 1.0, 0, .72, wob * .8), where="over")
            g.body(-2, -1, nod=.4).body(.75, 1.1, nod=-.35).hands(tb, tb + .5, F=(70, 34), B=(78, 40)).feel(tb, ex(happy=.15, by=.5, ba=.4, eye=1.1, mc=.6, mw=.3, blush=.9))
            g.draw(c, t, A.talk(a, t))
        glow(c, 560, 1010, 240, "#ffe0b0", .16)
    vignette(c, .54)


# ================================================================= 33. "do not call me father"
def bukan(c, t, d, A):
    a = "b06"
    t1, te = A.w(a, "Aku", n=1) - .10, A.e(a)
    if t < t1:                                                       # he rises over her
        cx, cy, z = push(t, t1, (584, 560), (1.72, 2.02), feet=(1330, 1372), seed=103)
        dewan(c, cx, cy, z, t, True, door=False)
        with cam(c, cx, cy, z):
            with layer(c, cf=tint(.98, .86, .90, sat=.92)):
                sofa_dia(c, t)
                up = ss(t, -.05, .40)
                b = Actor("bos_rumah", 716, f=-1, e=RAGE).sit(-3, -2).sit(-.05, .42, down=False).hands(-2, -1, F=(66, 62), B=(46, 82)).hands(.10, .45, F=(92, 44), B=(34, 96)).body(.35, .75, lean=17, nod=.75)
                back = Actor("girl_school", 466, f=1, y=GY + 16, e=FEAR)
                back.hands(-2, -1, F=(70, 34), B=(78, 40)).hold("F", lambda k, x, y: gelas(k, x + 7, y - 13, 1.0, 3 * math.sin(t * 38), .60, 4 * math.sin(t * 21)), where="over").walk(.22, .72, 408, turn=False).hands(.2, .6, F=(40, 44), B=(48, 48)).body(.2, .6, lean=-9, nod=-.6)
                back.draw(c, t)
                b.draw(c, t, A.talk(a, t), lF=None or (lerp(58, 26, up), 0), lB=(lerp(38, -16, up), 0))
            for i in range(9):                                       # water jumps out of the glass
                q = random.Random(i + 2)
                k = prog(t, .30 + .05 * i, .72 + .05 * i)
                if 0 < k < 1:
                    c.drawCircle(462 + q.uniform(-26, 44) * k, 1012 - 46 * math.sin(math.pi * k) + 210 * k * k, 4.6 * (1 - .4 * k), P("#a8d8ff"))
        vignette(c, .58)
        return
    u, D = t - t1, d - t1                                            # the word stays in her face
    cx, cy, z = face_push(u, D, 470, SK, (2.55, 3.0), y=880, seed=105)
    baked(c, "bukan_bg", lambda k: dewan(k, 360, 1000, 2.2, 0, True, door=False), blur=11)
    full(c, "#1a0d22", .34)
    with cam(c, cx, cy, z):
        sh = 1.3 * math.sin(t * 34)
        with layer(c, cf=tint(.86, .80, .92, sat=.9)):
            g = Actor("girl_school", 470 + sh * .3, f=1, y=GY + 16, e=FEAR).hands(-2, -1, F=(34, 52), B=(42, 56)).hold("F", lambda k, x, y: gelas(k, x + 7, y - 13, 1.0, 4 * math.sin(t * 38), .5, 4 * math.sin(t * 23)), where="over").body(-2, -1, nod=-.6, lean=-5)
            g.feel(.35, ex(eye=1.12, by=.5, ba=1.0, mc=-.55, mw=.2, well=1, blush=.4), .5).feel(max(.8, te - t1), ex(eye=.95, by=.3, ba=1.0, mc=-.6, mw=.2, well=1, tear=.8, blush=.5), .5).body(te - t1, te - t1 + .5, nod=.5)
            g.draw(c, t)
    k = ss(u, 0, .45)                                                # and his shadow over all of it
    c.save()
    c.translate(lerp(1500, 860, k), 700)
    c.drawPath(spline([(-560, 1500), (-520, 560), (-300, 360), (-190, 300), (-250, -20), (0, -270), (260, -20), (200, 300), (700, 420), (800, 1500)], True), P("#0a0614", .52, blur=26))
    c.restore()
    vignette(c, .62)


# ================================================================= 34. between them
def halang(c, t, d, A):
    a = "i02"
    tj = A.w(a, "pukul") - .1
    k = smooth(prog(t, .25, d))
    z = lerp(1.60, 1.96, k)
    dx, dy = drift(t, 1.3, 107)
    cx, cy = lerp(574, 588, k) + dx, lerp(camy(z, 1330), camy(z, 1392), k) + dy
    dewan(c, cx, cy, z, t, True, door=False)
    with cam(c, cx, cy, z):
        glow(c, 860, 760, 460, "#ffc873", .42)
        with layer(c, cf=tint(.96, .86, .90, sat=.93)):
            sh = 1.6 * math.sin(t * 31)
            b = Actor("bos_rumah", 742, f=-1, e=RAGE, lean=6).hands(-2, -1, F=(34, 88), B=(30, 60)).hands(-.35, .10, B=(-92, -84)).body(-.3, .1, lean=-3)
            b.draw(c, t, lF=(26, 0), lB=(-20, 0))
            g = Actor("girl_school", 392, f=1, y=GY + 12, e=FEAR).hands(-2, -1, F=(36, 18), B=(30, 26)).body(-2, -1, lean=-8, nod=.3).feel(.5, ex(eye=.9, happy=-1, by=.3, ba=1.0, mc=-.5, mw=.24, tear=.8))
            g.draw(c, t, hipx=sh * .3)
            w = Actor("wife_rumah", 420, f=1, e=ex(eye=1.2, by=.5, ba=.95, mc=-.3, mw=.26, well=.7, blush=.3)).walk(-.35, .42, 568).hands(-2, -1, F=(60, 60), B=(-40, 90)).hands(.0, .46, F=(92, -44), B=(-88, 36)).body(.2, .5, lean=3, nod=-.3)
            w.feel(tj, ex(eye=1.12, by=.45, ba=1.05, mc=-.4, mw=.3, well=1, tear=.7, blush=.5))
            w.draw(c, t, A.talk(a, t), hipx=sh * .2)
    vignette(c, .60)


# ================================================================= 35. what the wall sees
def pukul(c, t, d, A):
    t1, t2, t3 = .92, 1.22, 3.02
    if t < t1:                                                       # only shadows
        z = 1.0 + .10 * smooth(t / t1)
        baked(c, "pukul_bg", lambda k: (full(k, shader=rad(640, 1500, 1500, ["#c98a5a", "#7d4a4a", "#2c1f38"], [0, .5, 1])),
                                        [k.drawRect(skia.Rect.MakeXYWH(x, 160, 300, 1200), P("#2c1f38", .35, 9)) for x in (-120, 390, 900)]))
        with cam(c, 540, 960, z):
            fl = .92 + .08 * math.sin(t * 17)
            sw = prog(t, .62, .84) ** 2
            with layer(c, .82 * fl, cf=tint(0, 0, 0, add=(.07, .04, .11)), imf=skia.ImageFilters.Blur(5, 5)):
                g = Actor("girl_school", 196, f=1, y=1690, s=SK * 2.1, e=FEAR).hands(-2, -1, F=(30, -30), B=(34, -24)).body(-2, -1, lean=-6, nod=.5)
                w = Actor("wife_rumah", 420, f=1, y=1730, s=SW * 2.05, e=FEAR).hands(-2, -1, F=(84, -60), B=(-88, -14)).body(-2, -1, lean=-2 - 4 * 0)
                b = Actor("bos_rumah", 752, f=-1, y=1780, s=SB * 2.2, e=RAGE).hands(-2, -1, F=(26, 100), B=(20, 104))
                g.draw(c, t, shadow=0)
                w.draw(c, t, shadow=0)
                jb = b.draw(c, t, shadow=0, lean=lerp(-7, 10, sw))
                a_, m = math.radians(lerp(-34, -158, sw)), SB * 2.2          # the raised arm: a shadow grows longer than the arm
                sx, sy = jb.sh
                ex_, ey_ = sx + 78 * m * math.cos(a_), sy + 78 * m * math.sin(a_)
                b_ = a_ - math.radians(lerp(40, 8, sw))
                hx, hy = ex_ + 96 * m * math.cos(b_), ey_ + 96 * m * math.sin(b_)
                c.drawPath(poly([(sx, sy), (ex_, ey_), (hx, hy)], False), P(INK, 1, 27 * m))
                c.drawCircle(hx, hy, 21 * m, P(INK))
        k = ss(t, .80, .88)
        if k:
            full(c, "#ffffff", k)
        vignette(c, .55)
    elif t < t2:
        full(c, "#ffffff" if t < t1 + .05 else "#000000", 1 if t < t1 + .05 else 1)
    elif t < t3:                                                     # the glass, very slowly
        u = t - t2
        hit = .74
        baked(c, "gelas_bg", lambda k: dewan(k, 480, 1160, 2.3, 0, True, door=False), blur=13)
        full(c, "#0a1028", .34)
        y1 = 1330
        c.drawRect(skia.Rect.MakeLTRB(-60, y1 - 30, W + 60, H + 60), P(shader=lin((0, y1 - 30), (0, H), ["#46568c", "#1b2446"])))
        c.drawLine(-60, y1 - 30, W + 60, y1 - 30, P("#90a6dc", .45, 5))
        sk = 15 * math.exp(-6 * max(0, u - hit)) * (u > hit)
        c.save()
        c.translate(sk * math.sin(t * 90), sk * math.cos(t * 78))
        glow(c, 540, 900, 700, "#7f9ae0", .30)
        if u < hit:
            k = prog(u, -.25, hit)
            y = lerp(-200, y1 - 96, k ** 1.7)
            soft_shadow(c, 540, y1 + 26, 60 + 130 * k, 12 + 14 * k, .2 + .35 * k)
            c.save()
            c.translate(0, 0)
            with layer(c, .22):                                      # its image in the marble
                c.save()
                c.translate(0, 2 * (y1 + 14))
                c.scale(1, -1)
                gelas(c, 540, y, 4.6, -16 + 74 * k, .55, 6)
                c.restore()
            c.restore()
            for i in range(12):                                      # water that has already left it
                r = random.Random(i + 60)
                oval(c, 540 + r.uniform(-150, 90) * (.4 + k), y - 90 - r.uniform(20, 330) * k, r.uniform(7, 20), r.uniform(9, 24), "#a8d4fb", .85)
            gelas(c, 540, y, 4.6, -16 + 74 * k, .55, 6)
        else:
            v = u - hit
            k = ease_out(prog(v, 0, 1.05), 2.4)
            oval(c, 540, y1 + 26, 420 * k, 60 * k, "#8fc0f0", .42)
            oval(c, 540, y1 + 22, 300 * k, 38 * k, "#d8ecff", .30)
            for i in range(30):                                      # shards
                r = random.Random(i + 7)
                an = math.pi * (i + .5) / 30
                L = r.uniform(260, 640)
                hgt = r.uniform(140, 620)
                T = r.uniform(.75, 1.2)
                q = prog(v, 0, T)
                x = 540 - math.cos(an) * L * ease_out(q, 1.6)
                y = y1 + r.uniform(-8, 60) * q - hgt * math.sin(math.pi * q)
                sz = r.uniform(14, 44)
                c.save()
                c.translate(x, y)
                c.rotate(r.uniform(-500, 500) * ease_out(q, 1.6) + i * 40)
                p = poly([(-sz, -sz * .3), (sz * .2, -sz * .9), (sz * .9, sz * .1), (-sz * .1, sz * .7)])
                c.drawPath(p, P("#e8f4ff", .62))
                c.drawPath(p, P(INK, .9, 5))
                c.drawLine(-sz * .5, -sz * .2, sz * .3, -sz * .5, P("#ffffff", .95, 4))
                c.restore()
            for i in range(46):                                      # and drops
                r = random.Random(i + 300)
                an = math.pi * r.uniform(.02, .98)
                L, hgt = r.uniform(120, 700), r.uniform(120, 760)
                q = prog(v, 0, r.uniform(.6, 1.15))
                if q < 1:
                    c.drawCircle(540 - math.cos(an) * L * q, y1 + 20 - hgt * math.sin(math.pi * q), r.uniform(4, 13) * (1 - .4 * q), P("#bfe2ff", .95))
        c.restore()
        vignette(c, .62)
    else:                                                            # and silence
        u, D = t - t3, d - t3
        cx, cy, z = face_push(u, D, 500, SK, (2.75, 3.0), y=900, seed=109)
        baked(c, "diam_bg", lambda k: dewan(k, 330, 1000, 2.2, 0, True, door=False), blur=13)
        full(c, "#070b1e", .50)
        with cam(c, cx, cy, z):
            with layer(c, cf=tint(.74, .80, 1.05, sat=.75)):
                g = Actor("girl_school", 500 + .5 * math.sin(t * 33), f=1, y=GY + 16, e=ex(eye=1.34, by=.8, ba=1.0, mc=-.3, mw=.16, well=1, blush=0)).hands(-2, -1, F=(21, -42), B=(32, -31)).body(-2, -1, nod=-.1)
                g.feel(.45, ex(eye=1.30, by=.8, ba=1.0, mc=-.3, mw=.16, well=1, tear=1, blush=0), .5)
                g.draw(c, t)
        vignette(c, .70)
        if u < .12:
            full(c, "#000000", 1 - u / .12)


# ================================================================= 36. "are you not grateful?"
def dari_bawah(c, t, d, A, a, z0, z1, e, seed, arm=None, nod=.85, fy=532, back=None):
    """Seen from the floor: he is a tower against the light. Her head and the child's are dark in front."""
    k = smooth(t / d)
    z = lerp(z0, z1, k)
    dx, dy = drift(t, .8, seed)
    full(c, shader=lin((0, 0), (0, H), ["#1a1430", "#3a2640", "#6d4644"]))
    glow(c, 700, 320, 820, "#ffc27a", .62)
    with cam(c, 540 + dx, 960 + dy, 1.0):
        for sg, x0, x1 in ((-1, 150, -120), (-1, 330, 200), (1, 760, 900), (1, 960, 1250)):       # the walls lean together above him
            c.drawLine(x0 if sg < 0 else x0 - 60, -80, x1, H + 60, P("#0f0b1e", .42, 9))
        chandelier(c, 700, 190, 1.5, t, 1, 260)
    with cam(c, 556 + dx * .5, 826 + (960 - lerp(fy - 22, fy, k)) / z + dy * .5, z):
        with layer(c, cf=tint(.80, .68, .76, sat=.85)):
            b = Actor("bos_rumah", 590, f=-1, e=e).hands(-2, -1, F=arm or (14, 108), B=back or (22, 104)).body(-2, -1, nod=nod, lean=8)
            b.draw(c, t, A.talk(a, t))
    with layer(c, imf=skia.ImageFilters.Blur(5, 5), cf=tint(.36, .33, .52, sat=.6)):               # the two of them, close to us
        with cam(c, 540, 960, 3.0 + .1 * k):
            sob = 1.6 * math.sin(t * 7)
            w = Actor("wife_rumah", 408, f=1, y=GY + 268 + sob * .5, e=HURT).hands(-2, -1, F=(47, -58), B=(60, 60)).body(-2, -1, nod=-.5, tilt=-8, lean=-6)
            g = Actor("girl_school", 474, f=-1, y=GY + 214 + sob * .3, e=CRY).hands(-2, -1, F=(44, 30), B=(50, 34)).body(-2, -1, tilt=12, lean=8)
            g.draw(c, t, shadow=0)
            w.draw(c, t, shadow=0)
    vignette(c, .58)


def syukur(c, t, d, A):
    dari_bawah(c, t, d, A, "b07", 2.18, 2.38, ex(eye=.80, lid=-.35, mc=-.45, mw=.30, ba=-.9, blush=0), 111)


# ================================================================= 37. what he gave
def kaki_dia(c, x, y, s=1.0):
    """His legs and his polished shoes, toes towards us; y = the floor."""
    for sg in (-1, 1):
        lx = x + sg * 128 * s
        shape(c, poly([(lx - 90 * s, y - 1100 * s), (lx + 90 * s, y - 1100 * s), (lx + 74 * s, y - 84 * s), (lx - 74 * s, y - 84 * s)]), "#262936", INK, 13 * s)
        c.drawLine(lx + 4 * s, y - 1100 * s, lx + 4 * s, y - 120 * s, P("#3d4258", .8, 7 * s))
        q = skia.Path()
        q.moveTo(lx - 86 * s, y)
        q.cubicTo(lx - 108 * s, y - 76 * s, lx - 68 * s, y - 134 * s, lx, y - 134 * s)
        q.cubicTo(lx + 68 * s, y - 134 * s, lx + 108 * s, y - 76 * s, lx + 86 * s, y)
        q.close()
        shape(c, q, "#15151b", INK, 13 * s)
        c.drawPath(spline([(lx - 50 * s, y - 70 * s), (lx - 26 * s, y - 104 * s), (lx + 14 * s, y - 110 * s)]), P("#ffffff", .55, 8 * s))
        c.drawLine(lx - 80 * s, y - 9 * s, lx + 80 * s, y - 9 * s, P("#4a4f66", .9, 8 * s))


def kaca(c, seed, area, n=12, s0=12, s1=36, a=.62):
    """Pieces of the glass on the floor; area = (x0, y0, x1, y1)."""
    for i in range(n):
        r = random.Random(seed * 100 + i)
        x, y, z = r.uniform(area[0], area[2]), r.uniform(area[1], area[3]), r.uniform(s0, s1)
        c.save()
        c.translate(x, y)
        c.scale(1, .62)
        c.rotate(r.uniform(0, 360))
        p = poly([(-z, -z * .3), (z * .2, -z * .9), (z * .9, z * .1), (-z * .1, z * .7)])
        c.drawPath(p, P("#dcecff", a))
        c.drawPath(p, P(INK, .9, 4.6))
        c.drawLine(-z * .5, -z * .2, z * .3, -z * .5, P("#ffffff", .95, 3.6))
        c.restore()


def cincin_lantai(c, t, d):
    """'I married you': her hand on the floor, his ring on it, his shoes in front of it."""
    y1 = 560
    z = lerp(1.03, 1.12, smooth(t / d))
    dx, dy = drift(t, .7, 115)
    with cam(c, 540 + dx, 1000 + dy, z):
        baked(c, "cincin_bg", lambda k: (full(k, shader=lin((0, 0), (0, y1), ["#171d38", "#2b3764"])),
                                         k.drawRect(skia.Rect.MakeLTRB(0, y1, W + 200, H + 200), P(shader=lin((0, y1), (0, H), ["#5b6aa2", "#3b477a", "#1c2448"], [0, .4, 1]))),
                                         [k.drawLine(640 + (i - 6) * 190, y1, 640 + (i - 6) * 520, H + 200, P("#ffffff", .15, 6)) for i in range(13)],
                                         [k.drawLine(0, yy, W + 200, yy, P("#ffffff", .13, 6)) for yy in (640, 780, 1010, 1400)],
                                         k.drawLine(0, y1, W + 200, y1, P(INK, 1, 8))), -100, -100, W + 200, H + 200)
        glow(c, 860, 300, 700, "#ffc27a", .30)
        mirror(c, 800, .16, lambda k: kaki_dia(k, 600, 800, 1.0))
        soft_shadow(c, 600, 806, 330, 30, .55)
        kaki_dia(c, 600, 800, 1.0)
        for x, y, w, h in ((260, 1210, 210, 46), (150, 1100, 100, 26), (900, 960, 150, 30)):
            oval(c, x, y, w, h, "#a9d2fa", .26)
            oval(c, x - w * .2, y - h * .2, w * .5, h * .32, "#ffffff", .22)
        kaca(c, 3, (60, 930, 430, 1300), 9)
        kaca(c, 5, (720, 900, 1010, 1010), 5, 10, 24)
        sh = 4.2 * math.sin(t * 39) + 2.2 * math.sin(t * 57)
        hx, hy = 610 + sh * .6, 1130 + sh
        soft_shadow(c, hx - 60, hy + 86, 250, 34, .5)
        tangan_jari(c, (1230, 1640), (hx, hy), 190 + .5 * sh, 100, 172, ("#7d8398", .50), 1.0, 33)
        q = (t * .9) % 1
        gx, gy = hx - math.cos(math.radians(10)) * 160, hy - 74
        sparkle(c, gx, gy, 44 * math.sin(math.pi * q), 1, "#ffffff", 60 * q)
        v = t - .52                                                  # a tear beside the ring
        if -.36 < v < .5:
            if v < 0:
                w = (v + .36) / .36
                tear_drop(c, 400, lerp(560, 1236, w * w), 22, 1)
            else:
                w = ease_out(prog(v, 0, .5), 3)
                c.drawOval(skia.Rect.MakeLTRB(400 - 80 * w, 1246 - 22 * w, 400 + 80 * w, 1246 + 22 * w), P("#d8ecff", 1 - w, 6))
    vignette(c, .60)


def di_dalam(k, x, y, w, h, t):
    """Two small shadows behind the bars."""
    k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(shader=lin((0, y), (0, y + h), ["#ffdf9e", "#f0b25e"])))
    k.save()
    k.translate(x + w * .5, y + h + 4)
    k.scale(.43, .43)
    k.translate(-486, -GY)
    with layer(k, cf=tint(.16, .13, .24)):
        w_ = Actor("wife_rumah", 440, f=1, e=SAD).hands(-2, -1, F=(66, 60), B=(20, 100)).body(-2, -1, nod=.3)
        g = Actor("girl_school", 540, f=-1, e=SAD).hands(-2, -1, F=(50, 20), B=(44, 30)).body(-2, -1, lean=5)
        w_.draw(k, t, shadow=0)
        g.draw(k, t, shadow=0)
    k.restore()


def tempat_tinggal(c, t, d):
    """'A place to live': bars, a gate, rain."""
    k = smooth(t / d)
    z = lerp(1.02, 1.30, k)
    dx, dy = drift(t, .7, 117)
    halaman(c, 540 + dx, lerp(860, 842, k) + dy, z, t, "rain", lit=.5, inside=lambda q: di_dalam(q, *LUAR, t), shut=1)
    rain(c, t, 1.4, .8, .12, 9)
    flash(c, .35 * bump(t, .02, .06, .08, .30), "#dfeaff")
    vignette(c, .60)


def pinggan_pecah(c, x, y, s=1.0):
    """The plate, in pieces, seen from above. The cracks start where it hit the floor."""
    px, py = 118, 84
    wedge = ((-38, 34, 74, 6, 11), (34, 96, 40, 62, -9), (96, 172, -34, 44, 7), (172, 262, -40, -30, -4), (262, 322, 26, -58, 9))
    for n, (a0, a1, dx, dy, an) in enumerate(wedge):
        c.save()
        c.translate(x + dx * s, y + dy * s)
        c.rotate(an)
        c.scale(s, s)

        def crack(a):                                                # the same line for both neighbours
            r = random.Random(int(a) % 360 * 7 + 1)
            ex_, ey_ = 300 * math.cos(math.radians(a)), 300 * math.sin(math.radians(a))
            return [(lerp(px, ex_, u) + r.uniform(-17, 17), lerp(py, ey_, u) + r.uniform(-17, 17)) for u in (.28, .55, .80)]
        rim = [(300 * math.cos(math.radians(lerp(a0, a1, i / 9))), 300 * math.sin(math.radians(lerp(a0, a1, i / 9)))) for i in range(10)]
        q = poly([(px, py)] + crack(a0) + rim + crack(a1)[::-1])
        c.save()
        c.translate(9, 13)
        c.drawPath(q, P("#0b1024", .45, blur=6))
        c.restore()
        c.drawPath(q, P("#f7f4ea"))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        c.drawCircle(0, 0, 258, P("#5b8fc0", 1, 12))
        c.drawCircle(0, 0, 196, P("#c9c5b8", .8, 7))
        c.restore()
        c.drawPath(q, P(INK, 1, 10))
        c.restore()


def kutip(c, t, d):
    """'Food': the rice he swept off the table. Two hands pick it up from the floor."""
    baked(c, "lantai", lantai, -60, -60, W + 160, H + 160)
    z = lerp(1.0, 1.09, smooth(t / d))
    with cam(c, 540, 940, z):
        glow(c, 540, 800, 760, "#ffd9a0", .24)
        pinggan_pecah(c, 520, 760, .92)

        def grains(k):
            r = random.Random(77)
            for i in range(300):
                x, y = 520 + r.gauss(0, 185), 850 + r.gauss(0, 165)
                k.save()
                k.translate(x, y)
                k.rotate(r.uniform(0, 180))
                oval(k, 0, 0, 14, 6, "#ffffff")
                k.drawOval(skia.Rect.MakeLTRB(-14, -6, 14, 6), P("#4a4a5c", .65, 2.6))
                k.restore()
        baked(c, "nasi", grains)
        a = 2 * math.pi * t / .95
        dip = .5 + .5 * math.sin(a)
        hx, hy = 690 - 24 * math.cos(a), 1040 - 34 * dip + 2.4 * math.sin(t * 41)
        for i in range(7):                                           # what she already holds
            oval(c, hx - 44 + (i % 4) * 13, hy - 60 - (i // 4) * 9, 13, 6, "#ffffff")
        big_hand(c, (1240, 1760), (hx, hy), 88, ("#7d8398", .52))
        b = 2 * math.pi * (t / 1.15 + .4)
        gx, gy = 330 + 22 * math.cos(b), 1070 - 26 * (.5 + .5 * math.sin(b))
        big_hand(c, (-120, 1700), (gx, gy), 60, ("#ffcf3f", .54))
        for i in range(3):
            oval(c, gx + 20 + i * 12, gy - 44 - (i % 2) * 8, 13, 6, "#ffffff")
    vignette(c, .62)


def bagi(c, t, d, A):
    a = "b08"
    t1, t2 = A.w(a, "bagi", n=1) - .12, A.w(a, "bagi", n=2) - .12
    if t < t1:
        cincin_lantai(c, t, t1)
    elif t < t2:
        tempat_tinggal(c, t - t1, t2 - t1)
    else:
        kutip(c, t - t2, d - t2)


# ================================================================= 38. money
def syiling(c, x, y, r, phi=0.0, ang=0.0):
    """A coin. phi: how far it is turned away (0 = full face, 90 = its edge), ang: how far it has rolled."""
    w = max(.16, abs(math.cos(math.radians(phi))))
    c.save()
    c.translate(x, y)
    c.scale(w, 1)
    c.drawCircle(0, 0, r, P("#e8b63c"))
    c.drawCircle(0, 0, r * .78, P("#c98f22", 1, r * .09))
    c.save()
    c.rotate(ang)
    for i in range(5):                                               # a flower, so that one sees it turn
        c.save()
        c.rotate(i * 72)
        oval(c, 0, -r * .34, r * .15, r * .25, "#fbe08a")
        c.restore()
    c.drawCircle(0, 0, r * .13, P("#a86f14"))
    c.restore()
    c.drawArc(skia.Rect.MakeLTRB(-r * .86, -r * .86, r * .86, r * .86), 200, 62, False, P("#fff6cf", .95, r * .10))
    c.drawCircle(0, 0, r, P(INK, 1, r * .15))
    c.restore()


def wang(c, x, y, s=1.0, ang=0.0, flip=1.0, col="#86b78f"):
    """A banknote turning in the air."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s * (abs(flip) * .88 + .12))
    r = skia.Rect.MakeXYWH(-130, -62, 260, 124)
    c.drawRoundRect(r, 7, 7, P(col if flip > 0 else shade(col, -.12)))
    c.drawRoundRect(skia.Rect.MakeXYWH(-116, -48, 232, 96), 5, 5, P(shade(col, -.30), 1, 5))
    c.drawCircle(58, 0, 33, P(shade(col, .42)))
    c.drawCircle(58, 0, 33, P(shade(col, -.30), 1, 5))
    text(c, "RM", -52, 17, font("Poppins-Bold", 46), shade(col, -.45))
    c.drawRoundRect(r, 7, 7, P(INK, 1, 7))
    c.restore()


def tabur(c, t, d):
    """He throws it on the floor."""
    y1 = 1010
    baked(c, "tabur_bg", lambda k: dewan(k, 610, 1120, 2.2, 0, True, door=False), blur=12)
    z = lerp(1.0, 1.06, smooth(t / d))
    dx, dy = drift(t, .9, 119)
    with cam(c, 540 + dx, 960 + dy, z):
        c.drawRect(skia.Rect.MakeLTRB(-100, y1, W + 100, H + 100), P(shader=lin((0, y1), (0, H), ["#56659c", "#374376", "#192043"], [0, .45, 1])))
        for i in range(13):
            c.drawLine(540 + (i - 6) * 170, y1, 540 + (i - 6) * 560, H + 100, P("#ffffff", .14, 6))
        c.drawLine(-100, y1, W + 100, y1, P("#90a6dc", .5, 6))
        glow(c, 700, 420, 760, "#ffc27a", .40)
        items = []
        for i in range(17):                                          # coins: fall, bounce twice, stay or roll out of the picture
            r = random.Random(i + 11)
            depth = r.random()
            g = lerp(y1 + 70, 1690, depth ** 1.3)
            sz = lerp(30, 86, depth)
            x0, vx = 640 + r.uniform(-90, 120), r.uniform(-560, 260) * (.6 + depth)
            t0 = -.10 + i * .045
            fall = .30 + .10 * depth
            u = t - t0
            if u < 0:
                continue
            x = x0 + vx * u if u < 1.2 else x0 + vx * 1.2
            if u < fall:
                y = lerp(330, g, (u / fall) ** 2)
            else:
                v, y, hgt, T = u - fall, g, 210 * (.7 + .5 * depth), .40
                for _ in range(3):
                    if v < T:
                        y = g - hgt * math.sin(math.pi * v / T)
                        break
                    v -= T
                    hgt *= .34
                    T *= .62
            items.append((g, x, y, sz, 620 * u + i * 40, r.uniform(-30, 30)))
        for g, x, y, sz, ph, an in sorted(items):
            soft_shadow(c, x, g + sz * .86, sz * .9, sz * .20, .42 * (1 - min(.7, (g - y) / 700)))
            syiling(c, x, y, sz, ph, an)
        for i, (x0, col, t0, sc) in enumerate(((420, "#86b78f", .10, 1.25), (760, "#c98a9a", .22, 1.05), (250, "#8fa6cf", .34, .95), (610, "#86b78f", .46, 1.5))):
            u = t - t0
            if u < 0:
                continue
            g = (1390, 1230, 1170, 1560)[i]
            T = 1.25 + .1 * i
            k = min(1, u / T)
            x = 660 + (x0 - 660) * smooth(k) + 74 * math.sin(u * 4.4 + i) * (1 - k)
            y = lerp(250, g, k ** 1.15)
            fl = math.cos(u * 6.2 + i) if k < 1 else 1
            soft_shadow(c, x, g + 40, 150 * sc, 18, .34 * k)
            wang(c, x, y, sc, lerp(26 * math.sin(u * 3.3 + i * 2), (-8, 11, -17, 6)[i], k), lerp(fl, .50, smooth(prog(k, .75, 1))), col)
        go = ss(t, .26, .62)
        big_hand(c, (1130, -480 - 500 * go), (690 + 60 * go, 286 - 640 * go + 60 * bump(t, -.2, 0, .02, .2)), 104, ("#3b3f52", .52))
    vignette(c, .56)


def guling(c, t, d):
    """One coin rolls on and stops at a child's shoes. They step back."""
    y1 = 1240
    baked(c, "guling_bg", lambda k: dewan(k, 420, 1130, 2.7, 0, True, door=False), blur=12)
    z = lerp(1.0, 1.05, smooth(t / d))
    dx, dy = drift(t, .7, 121)
    hit = .98
    with cam(c, 540 + dx, 960 + dy, z):
        c.drawRect(skia.Rect.MakeLTRB(-100, y1 - 190, W + 100, H + 100), P(shader=lin((0, y1 - 190), (0, H), ["#5b6aa4", "#3b477a", "#1c2448"], [0, .35, 1])))
        for i in range(13):
            c.drawLine(540 + (i - 6) * 210, y1 - 190, 540 + (i - 6) * 560, H + 100, P("#ffffff", .14, 6))
        c.drawLine(-100, y1 - 190, W + 100, y1 - 190, P("#90a6dc", .5, 6))
        glow(c, 900, 500, 700, "#ffc27a", .24)

        def shoe(x, y, k):                                           # k: the small step backwards
            x -= 92 * k
            lift = 34 * math.sin(math.pi * k)
            soft_shadow(c, x + 6, y + 12, 250 * .84, 24, .5 * (1 - .4 * math.sin(math.pi * k)))
            lx, ly = x - 128, y - 190 - lift
            c.drawLine(lx, ly, lx - 8 - 20 * k, -100, P(INK, 1, 62))                 # her leg, a white sock
            c.drawLine(lx, ly + 10, lx - 1, ly - 118, P(INK, 1, 84))
            c.drawLine(lx, ly + 10, lx - 1, ly - 112, P("#ffffff", 1, 62))
            for j in range(3):
                c.drawLine(lx - 28, ly - 104 + j * 15, lx + 28, ly - 104 + j * 15, P("#d9dce6", 1, 5))
            kasut_putih(c, x, y - lift, .84, -7 * math.sin(math.pi * k), 0, "#ffffff", 0)
        with layer(c, cf=tint(.86, .88, 1.0, sat=.9)):
            tw = 1.6 * math.sin(t * 31)
            shoe(478 + tw, y1 - 92, ss(t, hit + .42, hit + .80))
            k2 = prog(t, .12, 1.32)                                  # a second coin passes behind
            if 0 < k2 < 1:
                syiling(c, lerp(1220, -160, k2), y1 - 150, 40, 22, -1380 * k2 / 40 * 57.3 / 10)
            shoe(388 + tw, y1, ss(t, hit + .12, hit + .52))
        r = 74
        toe = 388 + 292 * .84 + r
        if t < hit:
            k = prog(t, 0, hit)
            x = lerp(1230, toe, 1 - (1 - k) ** 1.35)
            x = lerp(1230, toe, k ** .86)
            soft_shadow(c, x, y1 + 10, 62, 13, .5)
            syiling(c, x, y1 - r + 8, r, 26 + 8 * math.sin(t * 9), -(1230 - x) / r * 57.3)
        else:                                                        # touches the toe, turns on the spot, lies down
            u = t - hit
            x = toe + 26 * ease_out(prog(u, 0, .4), 2)
            k = prog(u, .25, 1.15)
            ph = 26 + 900 * ease_out(prog(u, 0, 1.15), 2)
            flat = ss(u, .55, 1.15)
            soft_shadow(c, x, y1 + 12, lerp(62, 88, flat), 13, .5)
            c.save()
            c.translate(x, y1 + 8)
            wob = (1 - k) * 9 * math.sin(u * 34) * (u > .5)
            c.rotate(wob)
            c.scale(1, lerp(1, .26, flat))
            syiling(c, 0, -r, r, lerp(ph, 900, flat), -(1230 - toe) / r * 57.3)
            c.restore()
        flash(c, 0)
    vignette(c, .56)


def duit(c, t, d, A):
    a = "b09"
    t1 = A.w(a, "anak") - .14
    if t < t1:
        tabur(c, t, t1)
    else:
        guling(c, t - t1, d - t1)


# ================================================================= 39. "what more do you want?"
def berdua(c, t, x=430, em=SAD, eg=SAD, usap=1.0, nod=.55, tilt=6, dekap=0.0, um=None, talk=0.0, paper=0.0, crumple=.9, gnod=.35, glean=13, gx=None, jolt=0.0, mturn=None, ayah=1.0, glow_=0.0):
    """Both on the floor: the child leans on her, her near arm lies round the child's back, the far hand strokes the hair. um: that hand
    holds the old umbrella over them instead (um = its tilt); paper: the child has the drawing in her lap. Returns (mother, child, umbrella)."""
    gx = (x + 118 if gx is None else gx) - 9 * dekap
    pg = pose(x=gx, y=GY + 22 - 3 * jolt, s=SK, f=-1, seat="simpuh", lean=glean + 3 * dekap - 4 * jolt, tilt=-13 - 4 * dekap, nod=gnod, aF=(46, 82), aB=(58, 86))
    pm = pose(x=x, y=GY + 10, s=1.18, f=1, seat="simpuh", lean=4 + 5 * dekap, nod=nod, tilt=tilt + 5 * dekap, aF=(50, 80), aB=(52, 96))
    if mturn is not None:
        pm["turn"] = mturn
    hd = solve(dict(pg, hip=.10), 1.14)                              # where her head is
    a = math.radians(-112 + 24 * math.sin(2 * math.pi * t / 2.3) * usap)
    r = hd.r * 1.06
    reach(pm, "F", (gx + 11, GY - 80 - 4 * dekap), 1)
    if um is None:
        reach(pm, "B", (hd.head[0] + r * math.cos(a), hd.head[1] + r * math.sin(a)), 1)
    else:
        pm["aB"] = (-26, 34)
    contact(c, x + 26, 1.6, GY + 10, .34, 100)
    contact(c, gx, 1.1, GY + 24, .30, 90)
    hold = {}

    def pole(k, j):
        hold["p"] = (j.hB[0], j.hB[1], 1.18, um)
        umbrella(k, *hold["p"], "old")
    j = person(c, "wife_rumah", pm, em, t, 1, held_b=pole if um is not None else None)

    def lap(k, jj):                                                  # between her body and her head: the drawing, and her mother's arm
        if paper:
            kita(k, jj.hF[0] - 22, jj.hF[1] + 6, .33 * paper, -7, crumple, 1, glow_, ayah)
        arm_top(k, j, LOOKS["wife_rumah"])
    g = person(c, "girl_school", pg, eg, t, 3, talk, mid=lap)
    if um is None:
        rig.hand_draw(c, j.hB, j.s)
    return j, g, hold.get("p")


def cahaya_pintu(k):
    """Outside is bright; seen through the open door."""
    full(k, shader=lin((0, DY), (0, DY + DH), ["#fff0c4", "#ffe3a0", "#ffd27a"]))
    glow(k, 840, 860, 420, "#ffffff", .9)


def tinggal(c, t, d):
    """He goes. The light gets narrow over the two of them, the door falls shut, the lock turns."""
    bang = 1.14
    shut = prog(t, .52, bang) ** 1.8
    hit = math.exp(-7 * max(0, t - bang)) * (t > bang)
    cx, cy, z = push(t, d, (566, 566), (1.40, 1.68), feet=(1330, 1318), seed=123)
    cx = lerp(cx, 462, smooth(prog(t, .7, d)))                       # when the door is shut, only the two of them are left
    cx, cy = cx + 9 * hit * math.sin(t * 74), cy + 7 * hit * math.cos(t * 83)

    def view(k):
        cahaya_pintu(k)
        with layer(k, cf=tint(.13, .13, .22, sat=.6)):               # only his outline, already on his way
            b = Actor("bos_rumah", 742, f=1, y=1186, s=SB * .96, e=COLD).walk(-.35, 1.2, 842).hands(-2, -1, F=(26, 110), B=(16, 114))
            b.draw(k, t, shadow=0)
    dewan(c, cx, cy, z, t, True, op=1 - shut, view=view, turn=26 * bump(t, bang + .34, bang + .42, bang + .5, bang + .62))
    with cam(c, cx, cy, z):
        lt = 1 - shut
        x1 = DX + DW * .5 * lt
        if lt > .01:                                                 # the wedge of light on the floor
            c.drawPath(poly([(DX, 1184), (x1, 1184), (lerp(DX - 420, DX + 60, lt), 1700), (DX - 500, 1700)]), P(shader=lin((0, 1184), (0, 1700), [C("#ffe7ae", .80 * lt ** .5), C("#ffe7ae", .10 * lt ** .5)])))
        barlight(c, WX + 6, 1186, WW, 330, 210, a=.20 + .16 * ss(t, bang, bang + .8))
        kaca(c, 9, (560, 1290, 690, 1370), 6, 6, 14)
        lift = lerp(1.0, .62, shut)
        with layer(c, cf=tint(.70 * lift + .06, .74 * lift + .06, 1.02 * lift + .08, sat=.84)):
            flinch = bump(t, bang, bang + .06, bang + .14, bang + .5)
            berdua(c, t, 330, em=ekf(t, (0, HURT), (bang, ex(happy=-1.1, mc=-.5, mw=.24, ba=.95, blush=.4)), (bang + .6, CRY)), eg=ekf(t, (0, CRY), (bang, ex(happy=-1.15, mc=-.5, mw=.2, ba=1, blush=.4))), usap=0, dekap=.6 + .4 * flinch,
                   nod=.5, jolt=flinch)
    full(c, "#070b1c", .14 + .26 * ss(t, bang - .3, bang + .1))
    vignette(c, lerp(.55, .74, ss(t, bang, d)))


def lagi(c, t, d, A):
    a = "b10"
    t1 = A.e(a) + .30
    if t < t1:
        jab = 5 * math.sin(t * 17)
        dari_bawah(c, t, t1, A, a, 3.05, 3.42, ex(eye=.98, lid=-.62, ba=-1.2, by=0, mc=-.55, mw=.36, mo=.10, blush=.2), 113, arm=(84, 64 + jab), back=(74, 40 - jab), nod=.8, fy=650)
    else:
        tinggal(c, t - t1, d - t1)


# ================================================================= 40. what she wants
def mahu(c, t, d, A):
    a = "n21"
    t1, tp = A.w(a, "anak") - .22, A.w(a, "pintu")
    if t < t1:                                                       # small, in a large room
        cx, cy, z = push(t, t1, (430, 452), (1.32, 1.62), feet=(1330, 1318), seed=125)
        dewan(c, cx, cy, z, t, True)
        with cam(c, cx, cy, z):
            k = prog(t, .05, 1.55)
            beam(c, lerp(560, -260, smooth(k)), .8 * bump(t, .05, .3, 1.2, 1.55))      # his car leaves
            barlight(c, WX + 6, 1186, WW, 360, 250, a=.42)
            c.save()
            c.translate(742, 1246)
            c.scale(1, .52)
            pinggan_pecah(c, 0, 0, .21)
            c.restore()
            grain_rice(c, 720, 1244, t, 36, 1.0, 5)
            kaca(c, 9, (598, 1276, 690, 1320), 5, 6, 13)
            glow(c, 470, 1080, 330, "#a9c0ff", .20)
            sob = 2.2 * abs(math.sin(t * 2.7))
            with layer(c, cf=tint(.80, .85, 1.06, sat=.86)):
                berdua(c, t, 400, em=ekf(t, (0, CRY), (A.w(a, "lagi") + .2, ex(eye=.8, lid=.3, ba=.75, mc=-.35, mw=.22, well=1, tear=.7, blush=.4)), (A.w(a, "cuma") + .1, ex(eye=.85, lid=.15, ba=.85, by=.2, mc=-.2, mw=.24, well=1, tear=.8, blush=.5))), eg=CRY,
                       nod=lerp(.55, .15, ss(t, A.w(a, "aku", n=2) - .4, A.w(a, "aku", n=2) + .3)) + .02 * sob)
        full(c, "#0a1230", .16)
        vignette(c, .68)
        return
    u, D, up = t - t1, d - t1, tp - t1                               # close: what one word does to a child
    z = lerp(2.85, 3.25, smooth(u / D))
    dx, dy = drift(t, .7, 127)
    cx, cy = lerp(496, 502, smooth(u / D)) + dx, lerp(1072, 1086, smooth(u / D)) + dy
    flash_ = bump(u, up - .04, up + .06, up + .24, up + .62)          # the door in her head: for a moment it is open again
    baked(c, "mahu_bg", lambda k: dewan(k, 470, 1090, 2.3, 0, True, door=False), blur=13)
    full(c, "#070c20", .34)
    with cam(c, cx, cy, z):
        sh = flash_ * 1.4 * math.sin(t * 37)
        with layer(c, cf=tint(lerp(.80, 1.10, flash_), lerp(.85, .98, flash_), lerp(1.06, .82, flash_), sat=lerp(.86, 1.0, flash_))):
            close = ss(u, up + .05, up + .35)
            berdua(c, t, 430 + sh * .4, em=ekf(u, (0, ex(eye=.85, lid=.2, ba=.85, by=.2, mc=-.2, mw=.24, well=1, tear=.8, blush=.5)), (up + .15, ex(happy=-1.1, ba=.95, mc=-.3, mw=.26, tear=1, blush=.6))),
                   eg=ekf(u, (0, ex(eye=1.0, by=.3, ba=.95, mc=-.3, mw=.16, well=1, blush=.4)), (up - .02, ex(eye=1.32, by=.7, ba=1, mc=-.5, mw=.2, well=1, blush=.3)), (up + .32, ex(happy=-1.15, ba=1, mc=-.5, mw=.2, tear=.8, blush=.4))),
                   dekap=.25 + .75 * close, jolt=bump(u, up, up + .08, up + .2, up + .6), usap=1 - close, nod=lerp(.45, .65, close))
    if flash_ > 0:                                                   # light of an opened door runs over them
        c.drawPath(poly([(1180, -60), (lerp(1180, 620, flash_), -60), (lerp(1180, 300, flash_), H + 60), (1180, H + 60)]), P(shader=lin((1080, 0), (200, 0), [C("#ffe2a0", .55 * flash_), C("#ffe2a0", 0)]), blend=skia.BlendMode.kScreen))
    vignette(c, .66)


# ================================================================= 41. the old umbrella, indoors
def sandar(c, x, y, s=.86, lean=9):
    """The closed umbrella leans against the wall, its tip on the floor at (x, y)."""
    a = math.radians(lean)
    folded(c, x + math.sin(a) * 236 * s, y - math.cos(a) * 236 * s, s, lean)


def teduh(c, t, d, A):
    """The child gets it. Where bars throw their light, she opens a small red roof."""
    grab, back, stop = .92, 1.28, 2.30
    up0, open0 = 2.30, 2.62
    op = prog(t, open0, open0 + .42)
    under = ss(t, open0 + .1, open0 + .9)
    k = smooth(prog(t, 1.5, 4.6))
    z = lerp(1.34, 1.86, k)
    dx, dy = drift(t, .6, 129)
    cx, cy = lerp(552, 486, k) + dx, lerp(camy(1.34, 1330), 1010, k) + dy
    dewan(c, cx, cy, z, t, True, door=False)
    with cam(c, cx, cy, z):
        barlight(c, WX + 6, 1186, WW, 360, 250, a=.42)
        kaca(c, 9, (610, 1300, 690, 1380), 5, 6, 13)
        hold = {}
        gx0, gx1, gx2 = 606, 748, 620
        lay = tint(lerp(.80, .96, under), lerp(.85, .90, under), lerp(1.06, .98, under), sat=lerp(.86, 1.0, under))
        g = Actor("girl_school", gx0, f=1, y=GY + 14, e=ex(ba=.8, eye=.95, mc=-.2, mw=.18, well=.8, blush=.4)).walk(-.10, .74, gx1).hands(.50, grab, F=Wd(810, 1084))
        g.turn(grab + .02, -1).hands(grab + .04, back + .06, B=(64, 44), F=(50, 62)).walk(back, stop, gx2).hands(up0 - .12, open0 + .02, F=(101, -34)).hands(up0 - .1, open0, B=(90, -10))
        g.feel(open0 + .4, ex(ba=.7, eye=1.0, mc=.28, mw=.24, well=1, blush=.7)).body(open0 + .3, open0 + .8, nod=.35, tilt=0)
        if t < grab:
            sandar(c, 846, GY + 2, .86, 9)
        with layer(c, cf=lay):
            look = ss(t, open0 + .35, open0 + 1.05)
            em = ekf(t, (0, CRY), (open0 + .2, ex(eye=.95, ba=.95, by=.3, mc=-.3, mw=.22, well=1, tear=.7, blush=.4)), (open0 + 1.3, ex(eye=.95, ba=.95, by=.35, mc=.22, mw=.26, well=1, tear=1, blush=.7)), (d - .5, ex(happy=-1, ba=.95, mc=.2, mw=.28, tear=1, blush=.8)))
            sob = 2.6 * abs(math.sin(t * 2.7)) * (1 - look)
            contact(c, 420, 1.6, GY + 10, .34, 100)
            person(c, "wife_rumah", pose(x=394, y=GY + 10, s=1.18, f=1, seat="simpuh", lean=6 + sob * .5 - 4 * look, nod=lerp(.95, -.45, look), tilt=lerp(8, -4, look), aF=(lerp(44, 34, look), lerp(94, 62, look)), aB=(lerp(56, 44, look), lerp(94, 66, look))), em, t, 1)

            def um(kk, x, y):                                        # she lifts it from the wall, tip up, carries it in front of her, opens it
                if t < open0:
                    folded(kk, x, y, lerp(.86, .92, ss(t, up0, open0)), lerp(9, -181 - 5 * ss(t, up0, open0), ss(t, grab, back + .04)))
                else:
                    hold["p"] = (x, y, 1.12, lerp(-6, -13, under))
                    umbrella(kk, *hold["p"], "old", op=max(.02, op))
            if t >= grab:
                g.hold("F", um)
            g.draw(c, t)
        if op > .5:                                                  # under it there is no shadow of bars
            glow(c, 470, 1040, 360, "#ff9a7a", .30 * under)
            glow(c, 470, 880, 220, "#ffd27a", .20 * under)
    full(c, "#0a1230", .16 * (1 - .6 * under))
    vignette(c, .68)


# ================================================================= 42. "I miss the way we were"
def ratakan(c, t, d):
    """She smooths the drawing on the floor. The folds stay."""
    baked(c, "lantai", lantai, -60, -60, W + 160, H + 160)
    full(c, "#070b1e", .34)
    z = lerp(1.04, 1.14, smooth(t / d))
    with cam(c, 540, 900, z):
        for i in range(5):                                           # moonlight between bars
            x = -160 + i * 300
            c.drawPath(poly([(x, -60), (x + 150, -60), (x + 420, H + 60), (x + 270, H + 60)]), P("#bcd2ff", .10))
        k = smooth(prog(t, -.2, d * .85))
        cr = lerp(1.0, .82, k)
        glow(c, 540, 860, 620, "#ffb08a", .30)
        c.save()
        c.translate(540, 860)
        c.scale(lerp(.93, 1.0, k), lerp(.95, 1.0, k))
        c.drawRect(skia.Rect.MakeXYWH(-300, -372, 624, 790), P("#050818", .5, blur=18))
        kita(c, 0, 0, 2.44, -3, cr)
        c.restore()
        st = .5 - .5 * math.cos(2 * math.pi * min(1, t / (d * .9)))
        a1, a2 = lerp(440, 268, st), lerp(640, 836, st)
        big_hand(c, (120, 1960), (a1, 1160 - 50 * st), 60, ("#ffcf3f", .50))
        big_hand(c, (960, 1960), (a2, 1140 - 60 * st), 60, ("#ffcf3f", .50))
        v = t - d * .52                                              # one drop on the paper
        if -.34 < v < 2:
            if v < 0:
                w = (v + .34) / .34
                tear_drop(c, 590, lerp(120, 720, w * w), 24, 1)
            else:
                w = ease_out(prog(v, 0, .5), 3)
                oval(c, 590, 726, 34 * w, 25 * w, "#8f9cc0", .45)
    vignette(c, .66)


def bawah_payung(c, t, d, A, a, te):
    """Under the old umbrella, in his dark hall."""
    k = smooth(t / d)
    z = lerp(2.02, 2.30, k)
    dx, dy = drift(t, .7, 131)
    cx, cy = lerp(486, 492, k) + dx, lerp(1068, 1104, k) + dy
    baked(c, "payung_bg", lambda q: dewan(q, 470, 1040, 1.9, 0, True, door=False), blur=9)
    full(c, "#070c20", .30)
    br = A.w(a, "dulu")
    with cam(c, cx, cy, z):
        glow(c, 480, 1060, 330, "#ff9a7a", .34)
        close = ss(t, te + .02, te + .60)
        with layer(c, cf=tint(.97, .90, .97, sat=.98)):
            berdua(c, t, 430, um=13, paper=1, crumple=.85, talk=A.talk(a, t),
                   em=ekf(t, (0, ex(eye=.85, lid=.2, ba=.85, mc=-.12, mw=.24, well=1, tear=.7, blush=.5)), (br, ex(eye=.95, by=.4, ba=1.0, mc=-.4, mw=.24, well=1, tear=1, blush=.6)), (te + .2, ex(happy=-1.15, ba=1.0, mc=-.5, mw=.28, tear=1, blush=.8))),
                   eg=ekf(t, (0, ex(eye=.92, ba=.9, by=.2, mc=-.15, mw=.2, well=1, blush=.6, ly=.35)), (A.w(a, "kita") - .1, ex(eye=.98, ba=.95, by=.35, mc=-.1, mw=.2, well=1, tear=.6, blush=.7)), (te + .1, ex(happy=-1.1, ba=1, mc=-.35, mw=.2, tear=1, blush=.7))),
                   nod=lerp(.40, .72, close), dekap=close, glean=12)
        glow(c, 470, 940, 200, "#ffd27a", .14)
    vignette(c, .62)


def kenangan(c, t, d):
    """The drawing becomes what it was drawn from, and lets go of him."""
    q = bump(t, .30, .80, d - .62, d - .12)                          # the real day behind the crayon
    z = lerp(2.62, 2.86, smooth(t / d))
    baked(c, "lantai", lantai, -60, -60, W + 160, H + 160)
    full(c, "#070b1e", .40)
    glow(c, 540, 900, 700, "#ffcf96", .40)
    kita(c, 540, 900, z, -2, .82, 1, .6, 1 - ss(t, d - .80, d - .15))
    if q > 0:
        with layer(c, q):
            memory(c, lambda k: before.share(k, t + 1.2, d + 1.4, Then(Dia=9.0)))
    vignette(c, lerp(.62, .10, q))


def dalam(k, t):
    """What one sees through the bars: a dark hall, a red umbrella, two people."""
    x, y, w, h = LUAR
    sc = w / 720
    k.save()
    k.translate(x + w / 2, y + h / 2)
    k.scale(sc, sc)
    k.translate(-496, -1026)
    k.drawRect(skia.Rect.MakeLTRB(80, 500, 920, 1184), P(shader=lin((0, 500), (0, 1184), ["#141a33", "#2f3b66"])))
    for x_ in (150, 420, 690):
        k.drawRect(skia.Rect.MakeXYWH(x_, 520, 220, 560), P("#4d5a88", .7, 7))
    k.drawRect(skia.Rect.MakeLTRB(80, 1184, 920, 1560), P(shader=lin((0, 1184), (0, 1560), ["#54649a", "#2a355f"])))
    k.drawLine(80, 1184, 920, 1184, P(INK, 1, 5))
    glow(k, 480, 1060, 420, "#ff9a7a", .50)
    with layer(k, cf=tint(.97, .90, .97, sat=.98)):
        berdua(k, t, 430, um=13, paper=1, crumple=.85, dekap=1, nod=.72, glean=12, em=ex(happy=-1.15, ba=1.0, mc=-.5, mw=.28, tear=1, blush=.8), eg=ex(happy=-1.1, ba=1, mc=-.35, mw=.2, tear=1, blush=.7))
    k.restore()


def undur(c, t, d, T=3.2):
    """Back through the bars, out into the rain, until the roof is larger than everything."""
    k = prog(t, 0, T)
    k = k * k * k * (k * (k * 6 - 15) + 10)
    z = math.exp(lerp(math.log(8.6), math.log(.97), k))
    x, y = LUAR[0] + LUAR[2] / 2, LUAR[1] + LUAR[3] / 2
    out = 1 - (math.log(z) - math.log(.97)) / (math.log(8.6) - math.log(.97))
    dx, dy = drift(t, .5, 133)
    cx, cy = x + dx / z, lerp(y, 776, max(0, (1 / z - 1 / 8.6) / (1 / .97 - 1 / 8.6))) + dy / z
    lt = .5 * (bump(t, T + .25, T + .29, T + .33, T + .55) + .6 * bump(t, T + .62, T + .65, T + .68, T + 1.1))
    halaman(c, cx, cy, z, t, "night", lit=0, inside=lambda q: dalam(q, t), rainy=1.0)
    through = ss(2.9 - z, 0, 1.1)
    if through > 0:
        with layer(c, through):
            with cam(c, cx, cy, z, par=1.18):
                gate(c, 1, 1420, 1.25)
    with cam(c, cx, cy, z):
        glow(c, x, y + 30, 190, "#ff9a7a", .30 * ss(out, .3, 1))
    full(c, "#0a1230", .10)
    wet = ss(out, .12, .7)
    rain(c, t, 1.5, .85 * wet, .12, 9)
    flash(c, .42 * lt, "#dfeaff")
    vignette(c, .58)


def rindu(c, t, d, A):
    a = "a05"
    ta, te = A.s(a) - .30, A.e(a)
    t2, t3 = te + .95, te + 3.05
    if t < ta:
        ratakan(c, t, ta)
    elif t < t2:
        bawah_payung(c, t, t2, A, a, te)
    elif t < t3:
        kenangan(c, t - t2, t3 - t2)
    else:
        undur(c, t - t3, d - t3)


# ================================================================= 43. closing card
def endcard(c, t, d, A):
    r = A.other("rindu")
    undur(c, t + r.shot.d - r.e("a05") - 3.05, d)                    # the camera goes on where the last shot ended
    end_words(c, t, d, ["Bumbung besar,", "belum tentu tempat berteduh."], "Patut dia bertahan, atau pergi?", col="#0a1024")
    k = ss(t, 2.1, 2.6) * (1 - ss(t, d - .7, d - .05))
    c.drawRoundRect(skia.Rect.MakeXYWH(100, 1544, 880, 68), 34, 34, P("#0a1024", .62 * k))
    text(c, "Perlu bantuan? Talian Kasih 15999 (24 jam)", 540, 1591, font("Poppins-SemiBold", 37), "#ffffff", .96 * k)
