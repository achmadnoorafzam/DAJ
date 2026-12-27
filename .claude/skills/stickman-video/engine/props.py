"""Props and weather: umbrellas, car, tiffin carrier, jewellery, crockery, rain, splashes, steam ..."""
import math
import random
import skia
from gfx import *

UPOLE = 214           # hand -> canopy rim plane, scale 1
UR = 158              # canopy half width


# ---------------------------------------------------------------- umbrellas
def umbrella(c, x, y, s=1.0, ang=0.0, kind="old", op=1.0, back=False, pole=None):
    """Umbrella held at (x, y). kind 'old' = red, patched; 'lux' = black with gold. ang>0 leans right."""
    pole = UPOLE if pole is None else pole
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    ink = INK
    k = clamp(op)
    rx = lerp(17, UR, back_out(k, 1.2) if k < 1 else 1)
    ry = lerp(150, 92, k)
    yb = -pole + (1 - k) * 60
    gold = "#d9ac45"
    if kind == "old":
        c1, c2, c3, inner, hnd = "#e2474d", "#c5333c", "#f47a72", "#7d1f2b", "#8a5a33"
    else:
        c1, c2, c3, inner, hnd = "#2c2d3a", "#1b1b26", "#565a72", "#0e0e15", gold
    # pole + handle
    c.drawLine(0, yb - ry * .55, 0, 26, P(ink, 1, 9.5))
    c.drawLine(0, yb - ry * .55, 0, 26, P("#cfd3da" if kind == "old" else gold, 1, 4))
    hk = skia.Path()
    hk.moveTo(0, 8)
    hk.lineTo(0, 44)
    hk.cubicTo(0, 66, 30, 66, 29, 46)
    c.drawPath(hk, P(ink, 1, 17))
    c.drawPath(hk, P(hnd, 1, 9))
    # inside of the canopy
    if k > .25:
        p = skia.Path()
        p.moveTo(-rx, yb)
        p.quadTo(0, yb - ry * .62, rx, yb)
        p.quadTo(0, yb + 20, -rx, yb)
        p.close()
        c.drawPath(p, P(inner))
        for u in (-.62, -.22, .22, .62):
            c.drawLine(0, yb - ry * .40, rx * u, yb + 4, P("#000000", .35, 3))
    # canopy
    n = 4
    ed = [(-rx + 2 * rx * i / n) for i in range(n + 1)]
    q = skia.Path()
    q.moveTo(-rx, yb)
    q.cubicTo(-rx * .92, yb - ry * .78, -rx * .42, yb - ry * 1.02, 0, yb - ry)
    q.cubicTo(rx * .42, yb - ry * 1.02, rx * .92, yb - ry * .78, rx, yb)
    for i in range(n, 0, -1):
        a, b = ed[i], ed[i - 1]
        q.quadTo((a + b) / 2, yb - 22 * k, b, yb + (0 if i == 1 else 4 * math.sin(math.pi * (i - 1) / n)))
    q.close()
    c.drawPath(q, P(c1))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    top = (0, yb - ry)
    # alternate panels
    for i in (1, 3):
        a, b = ed[i - 1], ed[i]
        g = skia.Path()
        g.moveTo(*top)
        g.quadTo(a * .80, yb - ry * .72, a, yb + 10)
        g.lineTo(b, yb + 10)
        g.quadTo(b * .80, yb - ry * .72, *top)
        c.drawPath(g, P(c2, .75))
    # highlight + ribs
    hl = skia.Path()
    hl.moveTo(-rx * .70, yb - ry * .42)
    hl.quadTo(-rx * .52, yb - ry * .82, -rx * .12, yb - ry * .92)
    c.drawPath(hl, P(c3, .75, 9))
    for e in ed[1:-1]:
        g = skia.Path()
        g.moveTo(*top)
        g.quadTo(e * .84, yb - ry * .70, e, yb + 6)
        c.drawPath(g, P(ink, .55, 3))
    if kind == "old" and k > .5:
        # the patch everybody remembers
        c.save()
        c.translate(rx * .30, yb - ry * .50)
        c.rotate(16)
        c.drawRect(skia.Rect.MakeXYWH(-25, -22, 50, 44), P("#ffd25e"))
        for d in (-12, 0, 12):
            c.drawLine(d, -22, d, 22, P("#f0a53a", .7, 5, "butt"))
            c.drawLine(-25, d, 25, d, P("#f0a53a", .55, 5, "butt"))
        st = P("#5b3425", 1, 3)
        for d in range(-20, 24, 10):
            c.drawLine(d, -26, d, -17, st)
            c.drawLine(d, 17, d, 26, st)
        for d in range(-14, 18, 10):
            c.drawLine(-30, d, -20, d, st)
            c.drawLine(20, d, 30, d, st)
        c.restore()
        c.save()
        c.translate(-rx * .58, yb - ry * .26)
        c.rotate(-20)
        c.drawRect(skia.Rect.MakeXYWH(-13, -11, 26, 22), P("#9cc4e4"))
        st = P("#5b3425", 1, 2.6)
        for d in (-8, 0, 8):
            c.drawLine(d, -14, d, -8, st)
            c.drawLine(d, 8, d, 14, st)
        c.restore()
    c.restore()
    c.drawPath(q, P(ink, 1, 6))
    c.drawLine(0, yb - ry - 16, 0, yb - ry, P(ink, 1, 9))
    if kind == "lux":
        c.drawLine(0, yb - ry - 16, 0, yb - ry, P(gold, 1, 4))
    c.restore()


def umbrella_mask(x, y, s=1.0, ang=0.0, slant=.12, length=1500):
    """Dry area under an umbrella: polygon used to clip foreground rain."""
    a = math.radians(ang)
    def w(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    l, t, r = w(-UR, -UPOLE), w(0, -UPOLE - 88), w(UR, -UPOLE)
    p = skia.Path()
    p.moveTo(*l)
    p.quadTo(*w(-UR * .75, -UPOLE - 88), *t)
    p.quadTo(*w(UR * .75, -UPOLE - 88), *r)
    p.lineTo(r[0] - slant * length, r[1] + length)
    p.lineTo(l[0] - slant * length, l[1] + length)
    p.close()
    return p


def umbrella_splash(c, x, y, s, ang, t, n=14, a=.8, seed=1):
    """Drops bouncing off an open umbrella."""
    ar = math.radians(ang)
    p = skia.Path()
    for i in range(n):
        r = random.Random(seed * 977 + i)
        per = r.uniform(.28, .5)
        k = (t / per + r.random()) % 1
        u = random.Random(seed * 77 + i + int(t / per + r.random()) * 31).uniform(-.93, .93)
        px, py = u * UR, -UPOLE - 92 * (1 - abs(u) ** 2.3)
        wx, wy = x + (px * math.cos(ar) - py * math.sin(ar)) * s, y + (px * math.sin(ar) + py * math.cos(ar)) * s
        for sg in (-1, 1):
            d = 15 * k * s
            p.moveTo(wx + sg * d * .7, wy - 16 * s * k * (1.6 - k) * 1.1)
            p.lineTo(wx + sg * d * 1.15, wy - 19 * s * k * (1.5 - k) * 1.1)
    c.drawPath(p, P("#e6f4ff", a * .8, 3 * s))


# ---------------------------------------------------------------- weather
def rain(c, t, dens=1.0, a=.5, slant=.12, seed=3, col="#cfe4f7", clip=None, speed=1.0, near=True, y1=H):
    """Three depth layers of rain; clip = list of dry areas to leave out."""
    c.save()
    for m in clip or []:
        c.clipPath(m, skia.ClipOp.kDifference, True)
    for li, (n, ln, w, v, al) in enumerate(((150, 38, 1.7, 1.25, .42), (90, 64, 2.4, 1.75, .62), (26, 120, 3.6, 2.5, .50))):
        if li == 2 and not near:
            continue
        p = skia.Path()
        r = random.Random(seed * 31 + li)
        for _ in range(int(n * dens * 1.3)):
            x0, ph, k = r.uniform(-260, W + 520), r.random(), r.uniform(.8, 1.2)
            y = ((ph + t * v * speed * k * .82) % 1) * (y1 + 260) - 180
            L = ln * k
            x = x0 - slant * y
            p.moveTo(x, y)
            p.lineTo(x - slant * L, y + L)
        c.drawPath(p, P(col, a * al, w))
    c.restore()


def splashes(c, t, y0, y1, n=40, a=.6, seed=5, x0=0, x1=W, col="#dcecfb", clip=None):
    """Ring splashes on wet ground between y0..y1 (perspective: lower = bigger)."""
    c.save()
    if clip:
        for m in clip:
            c.clipPath(m, skia.ClipOp.kDifference, True)
    for i in range(n):
        r = random.Random(seed * 53 + i)
        per = r.uniform(.45, .8)
        ph = t / per + r.random()
        k, cyc = ph % 1, int(ph)
        q = random.Random(seed * 7 + i * 101 + cyc * 13)
        x, v = q.uniform(x0, x1), q.random()
        y = lerp(y0, y1, v)
        sc = lerp(.6, 1.25, v)
        rr = 20 * k * sc
        c.drawOval(skia.Rect.MakeLTRB(x - rr, y - rr * .32, x + rr, y + rr * .32), P(col, a * (1 - k), 2.2))
        if k < .5:
            h = 17 * sc * math.sin(math.pi * k * 2)
            c.drawLine(x - 6 * k * sc, y - h * .5, x - 9 * k * sc, y - h, P(col, a * (1 - k * 2), 2.4))
            c.drawLine(x + 6 * k * sc, y - h * .4, x + 10 * k * sc, y - h * .85, P(col, a * (1 - k * 2), 2.4))
    c.restore()


def drip(c, t, x, y0, y1, per=1.1, ph=0.0, s=1.0, col="#a9dcff"):
    """A single leaking-roof drip with splash; returns phase."""
    k = (t / per + ph) % 1
    if k < .35:
        r = 4.5 * s * k / .35
        c.drawCircle(x, y0 + r, r, P(col, .9))
    elif k < .75:
        u = (k - .35) / .4
        y = lerp(y0, y1, u * u)
        c.drawLine(x, y - 16 * s, x, y, P(col, .9, 5 * s))
        c.drawCircle(x, y, 4.2 * s, P(col, .95))
    else:
        u = (k - .75) / .25
        for sg in (-1, -.3, .5, 1):
            c.drawCircle(x + sg * 22 * u * s, y1 - math.sin(math.pi * u) * 20 * s * (1.3 - abs(sg) * .5), 3.2 * s * (1 - u * .5), P(col, .9 * (1 - u)))
        c.drawOval(skia.Rect.MakeLTRB(x - 24 * u * s, y1 - 6 * u * s, x + 24 * u * s, y1 + 6 * u * s), P(col, .6 * (1 - u), 2.5))
    return k


def steam(c, x, y, t, s=1.0, a=.5, n=3, seed=0, h=120):
    """Steam above hot food."""
    for i in range(n):
        k = (t * .28 + i / n) % 1
        xx = x + (i - (n - 1) / 2) * 17 * s
        p = skia.Path()
        yy = y - k * h * .75 * s
        p.moveTo(xx + 7 * s * math.sin(k * 7 + i), yy)
        for j in range(1, 7):
            v = j / 6
            p.lineTo(xx + 11 * s * math.sin(k * 7 + i + v * 4.6), yy - v * h * .45 * s)
        c.drawPath(p, P("#ffffff", a * math.sin(math.pi * k), 7 * s, blur=3.2 * s))


def dust(c, t, n=40, a=.35, seed=2, col="#ffe9b8", y0=200, y1=1500):
    """Floating specks in warm light."""
    for i in range(n):
        r = random.Random(seed * 91 + i)
        x = (r.uniform(0, W) + t * r.uniform(-14, 22)) % W
        y = y0 + (r.uniform(0, y1 - y0) - t * r.uniform(5, 26)) % (y1 - y0)
        c.drawCircle(x, y, r.uniform(1.4, 4.2), P(col, a * (.4 + .6 * abs(math.sin(t * r.uniform(.5, 1.4) + i)))))


def heart(c, x, y, s, col="#ff5d73", a=1.0, ink=None):
    """A heart, s = size."""
    p = skia.Path()
    p.moveTo(x, y + s * .9)
    p.cubicTo(x - s * 1.5, y - s * .1, x - s * .85, y - s * 1.15, x, y - s * .35)
    p.cubicTo(x + s * .85, y - s * 1.15, x + s * 1.5, y - s * .1, x, y + s * .9)
    p.close()
    c.drawPath(p, P(col, a))
    if ink:
        c.drawPath(p, P(ink, a, s * .16))


def sparkle(c, x, y, r, a=1.0, col="#fff3c0", rot=0):
    """A four-pointed star."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    p = skia.Path()
    for i in range(4):
        an = i * math.pi / 2
        q = (math.cos(an) * r, math.sin(an) * r)
        m = (math.cos(an + math.pi / 4) * r * .16, math.sin(an + math.pi / 4) * r * .16)
        (p.moveTo if i == 0 else p.lineTo)(*q)
        p.lineTo(*m)
    p.close()
    c.drawPath(p, P(col, a))
    c.restore()


# ---------------------------------------------------------------- car (black luxury saloon), facing left when f=-1
def car(c, x, y, s=1.0, f=-1, roll=0.0, lights=0.0, col="#1d1d27", door=0.0):
    """y = ground line, x = centre; length about 640 at scale 1."""
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    soft_shadow(c, 0, 4, 350, 26, .5)
    b = skia.Path()
    b.moveTo(-318, -58)
    b.cubicTo(-326, -98, -318, -122, -300, -128)
    b.lineTo(-190, -138)
    b.cubicTo(-140, -196, -108, -214, -52, -216)
    b.cubicTo(34, -220, 74, -204, 128, -146)
    b.cubicTo(200, -140, 268, -128, 304, -108)
    b.cubicTo(322, -98, 326, -74, 322, -54)
    b.lineTo(310, -40)
    b.lineTo(-308, -40)
    b.close()
    c.drawPath(b, P(shader=lin((0, -216), (0, -40), [shade(col, .34), col, shade(col, -.35)], [0, .5, 1])))
    c.drawPath(b, P(INK, 1, 6))
    # windows
    for pts in (((-168, -140), (-126, -186), (-96, -198), (-34, -200), (-34, -142)), ((-20, -142), (-20, -200), (34, -194), (68, -176), (104, -144))):
        w = poly(pts)
        c.drawPath(w, P(shader=lin((0, -200), (0, -140), ["#9fc4dd", "#4d6d88"])))
        c.save()
        c.clipPath(w, doAntiAlias=True)
        c.drawPath(poly([(pts[0][0] + 26, -138), (pts[0][0] + 74, -210), (pts[0][0] + 96, -210), (pts[0][0] + 48, -138)]), P("#ffffff", .35))
        c.restore()
        c.drawPath(w, P(INK, 1, 5))
    # chrome + door lines
    c.drawPath(spline([(-306, -112), (-100, -122), (120, -122), (312, -92)]), P("#e6c66a", 1, 4))
    c.drawLine(-27, -140, -27, -46, P("#000000", .55, 3))
    c.drawLine(112, -138, 104, -50, P("#000000", .45, 3))
    for hx in (-62, 42):
        rect(c, hx, -112, 30, 7, "#e6c66a", r=3)
    # lamps
    hl = skia.Path()
    hl.moveTo(276, -112)
    hl.quadTo(312, -104, 318, -84)
    hl.lineTo(286, -88)
    hl.close()
    c.drawPath(hl, P(mixc("#b9c6d0", "#fff6cf", lights)))
    c.drawPath(hl, P(INK, 1, 3))
    rect(c, -319, -108, 16, 26, "#d23a3a", r=4)
    for wx in (-196, 202):
        c.drawCircle(wx, -44, 52, P("#0b0b10"))
        c.drawCircle(wx, -44, 44, P("#23232b"))
        c.drawCircle(wx, -44, 27, P("#c9ced6"))
        c.save()
        c.translate(wx, -44)
        c.rotate(math.degrees(roll))
        for i in range(5):
            c.rotate(72)
            c.drawLine(0, 0, 0, -24, P("#6c7480", 1, 7))
        c.restore()
        c.drawCircle(wx, -44, 7, P("#3a3f48"))
        c.drawCircle(wx, -44, 48, P(INK, 1, 6))
    if lights > .02:
        glow(c, 312, -96, 170, "#fff2c0", .75 * lights)
        c.drawPath(poly([(312, -104), (780, -190), (780, 30), (312, -84)]),
                   P(shader=lin((312, 0), (780, 0), [C("#fff2c0", .40 * lights), C("#fff2c0", 0)]), blend=ADD))
    c.restore()


# ---------------------------------------------------------------- food / household
def tiffin(c, x, y, s=1.0, ang=0.0, handle=True):
    """Mangkuk tingkat (3-tier food carrier). (x, y) = top of the handle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    met = ["#f4f6f8", "#c3cbd4", "#8a95a3"]
    if handle:
        h = skia.Path()
        h.moveTo(-34, 94)
        h.lineTo(-34, 20)
        h.quadTo(-34, 0, -12, 0)
        h.lineTo(12, 0)
        h.quadTo(34, 0, 34, 20)
        h.lineTo(34, 94)
        c.drawPath(h, P(INK, 1, 11))
        c.drawPath(h, P("#dfe4ea", 1, 4.6))
    lid = skia.Path()
    lid.moveTo(-28, 34)
    lid.quadTo(0, 10, 28, 34)
    lid.close()
    shape(c, lid, "#ef6a5a", INK, 5)
    c.drawCircle(0, 19, 6, P("#ffd25e"))
    c.drawCircle(0, 19, 6, P(INK, 1, 4))
    for i in range(3):
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-31, 34 + i * 27, 62, 27), 6, 6)
        c.drawRRect(r, P(shader=lin((-31, 0), (31, 0), met + ["#e3e8ee"], [0, .35, .8, 1])))
        if i == 1:
            c.save()
            c.clipRRect(r, True)
            for k in range(-3, 4):
                c.drawCircle(k * 10, 34 + 40, 3.4, P("#ef6a5a", .9))
            c.restore()
        c.drawRRect(r, P(INK, 1, 4.6))
    c.restore()


def bowl(c, x, y, s=1.0, col="#f6f2e6", band="#4f8fc4", food=None):
    """A bowl."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if food:
        p = skia.Path()
        p.moveTo(-34, -30)
        p.quadTo(-20, -56, 4, -50)
        p.quadTo(26, -52, 34, -30)
        p.close()
        shape(c, p, food, INK, 4)
    p = skia.Path()
    p.moveTo(-40, -32)
    p.cubicTo(-38, -4, -18, 0, 0, 0)
    p.cubicTo(18, 0, 38, -4, 40, -32)
    p.close()
    c.drawPath(p, P(col))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    rect(c, -44, -25, 88, 7, band)
    c.restore()
    c.drawPath(p, P(INK, 1, 4.6))
    c.restore()


def plate(c, x, y, s=1.0, food=None, col="#f7f4ea", rim="#5b8fc0"):
    """Plate seen slightly from above; food: 'rice', 'little', 'fish', None (empty)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    oval(c, 0, 0, 58, 17, col)
    c.drawOval(skia.Rect.MakeLTRB(-58, -17, 58, 17), P(INK, 1, 4.6))
    c.drawOval(skia.Rect.MakeLTRB(-46, -12, 46, 12), P(rim, .8, 3))
    if food in ("rice", "little"):
        k = 1 if food == "rice" else .55
        p = skia.Path()
        p.moveTo(-34 * k, 2)
        p.cubicTo(-30 * k, -34 * k, 30 * k, -34 * k, 34 * k, 2)
        p.quadTo(0, 9 * k, -34 * k, 2)
        shape(c, p, "#ffffff", INK, 4)
        if food == "rice":
            fish(c, 26, -4, .55)
    elif food == "fish":
        fish(c, 0, -6, 1.0)
    elif food == "curry":
        oval(c, 0, -3, 40, 11, "#d9762b")
        for dx, dy in ((-18, -5), (4, -9), (20, -3)):
            oval(c, dx, dy, 11, 7, "#8c3f1c")
        for dx, dy in ((-6, -2), (12, -8), (-28, -1)):
            oval(c, dx, dy, 3, 2, "#4f9a3b")
    elif food == "veg":
        for i, dx in enumerate((-24, -8, 10, 25)):
            oval(c, dx, -6 - (i % 2) * 4, 15, 9, "#4f9a3b" if i % 2 else "#6cb84f")
    c.restore()


def fish(c, x, y, s):
    """A fried fish."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-32, 0)
    p.quadTo(-6, -18, 18, -2)
    p.lineTo(34, -13)
    p.lineTo(32, 11)
    p.lineTo(18, 2)
    p.quadTo(-6, 15, -32, 0)
    p.close()
    shape(c, p, "#c7803d", INK, 4)
    c.drawCircle(-20, -2, 2.6, P(INK))
    for k in (-8, 0, 8):
        c.drawLine(k, -7, k - 3, 5, P("#7a431a", .9, 2.6))
    c.restore()


def bucket(c, x, y, s=1.0, col="#4f93c9", fill=.5):
    """A bucket, y = ground."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = poly([(-44, -78), (44, -78), (34, 0), (-34, 0)])
    c.drawPath(p, P(shader=lin((-44, 0), (44, 0), [shade(col, .25), col, shade(col, -.3)], [0, .5, 1])))
    c.drawPath(p, P(INK, 1, 5))
    oval(c, 0, -78, 44, 11, shade(col, -.35))
    oval(c, 0, -76, 38, 8, "#a9dcff")
    c.drawOval(skia.Rect.MakeLTRB(-44, -89, 44, -67), P(INK, 1, 5))
    c.drawPath(quad((-44, -78), (0, -150), (44, -78)), P(INK, 1, 4))
    c.restore()


def pot(c, x, y, s=1.0, lid=True, col="#8d99a6"):
    """A cooking pot, y = its bottom."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(-52, -58, 104, 58), 14, 18)
    c.drawPath(p, P(shader=lin((-52, 0), (52, 0), [shade(col, .4), col, shade(col, -.35)], [0, .5, 1])))
    c.drawPath(p, P(INK, 1, 5))
    for sg in (-1, 1):
        c.drawPath(quad((sg * 52, -44), (sg * 74, -42), (sg * 52, -26)), P(INK, 1, 6))
    if lid:
        l = skia.Path()
        l.moveTo(-56, -58)
        l.quadTo(0, -92, 56, -58)
        l.close()
        shape(c, l, shade(col, .2), INK, 5)
        c.drawCircle(0, -80, 7, P(INK))
    else:
        oval(c, 0, -58, 52, 12, "#3d454e")
        c.drawOval(skia.Rect.MakeLTRB(-52, -70, 52, -46), P(INK, 1, 5))
    c.restore()


def sack(c, x, y, s=1.0, ang=0.0):
    """A rice sack."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-74, -20)
    p.cubicTo(-80, -44, 74, -50, 78, -24)
    p.cubicTo(84, 8, 78, 26, 66, 26)
    p.cubicTo(20, 34, -40, 32, -68, 24)
    p.cubicTo(-82, 16, -78, -4, -74, -20)
    p.close()
    shape(c, p, "#d9c7a3", INK, 5)
    text(c, "SIMEN", 0, 6, font("Poppins-Bold", 26), "#8b6d44")
    c.drawLine(-66, -26, -70, 20, P("#8b6d44", .8, 3))
    c.drawLine(70, -28, 72, 20, P("#8b6d44", .8, 3))
    c.restore()


def bangle(c, x, y, rx, ry, w=16, shine=0.0, a=1.0, front=None):
    """Gold bangle; front=None whole ring, True front half, False back half."""
    r = skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)
    st, sw = (0, 360) if front is None else ((0, 180) if front else (180, 180))
    for col, ww in ((INK, w + 9), ("#c98a1e", w), ("#ffcf4d", w * .62), ("#fff2bd", w * .2)):
        c.drawArc(r, st, sw, False, P(col, a, ww, cap="butt" if front is not None else "round"))
    if shine:
        sparkle(c, x + rx * .75, y + ry * .55, 34 * shine, a)


def jewel_box(c, x, y, s=1.0, op=1.0, t=0.0):
    """An open jewel box, op 0..1 = lid."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if op > .1:
        glow(c, 0, -34, 200 * op, "#ffd766", .75 * op)
    lid = skia.Path()
    lid.addRoundRect(skia.Rect.MakeXYWH(-56, -30 - 56 * op, 112, 14 + 44 * op), 8, 8)
    shape(c, lid, "#7d1f3a", INK, 5)
    if op > .5:
        rect(c, -46, -78, 92, 42, "#f6ead2", r=5)
    if op > .3:
        for i, (dx, r) in enumerate(((-26, 14), (4, 18), (31, 12))):
            c.drawCircle(dx, -34, r, P(INK, 1, 9))
            c.drawCircle(dx, -34, r, P("#ffcf4d", 1, 5.4))
        for i in range(4):
            sparkle(c, -40 + i * 27, -56 - (i % 2) * 16, (9 + 9 * abs(math.sin(t * 3 + i * 1.3))) * op, 1, rot=t * 30)
    b = skia.Path()
    b.addRoundRect(skia.Rect.MakeXYWH(-56, -28, 112, 38), 8, 8)
    shape(c, b, "#a02a4c", INK, 5)
    rect(c, -8, -14, 16, 12, "#ffcf4d", r=3)
    c.restore()


def envelope(c, x, y, s=1.0, ang=0.0):
    """An envelope with money."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for i in range(3):
        rect(c, -34 + i * 5, -40 + i * 4, 60, 30, "#7fbf7a", r=3)
        c.drawRect(skia.Rect.MakeXYWH(-34 + i * 5, -40 + i * 4, 60, 30), P(INK, 1, 3))
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(-40, -24, 80, 48), 5, 5)
    shape(c, p, "#e9cf9d", INK, 4.6)
    c.drawPath(poly([(-38, -22), (0, 6), (38, -22)], False), P("#a88a55", 1, 3.4))
    c.restore()


def phone(c, x, y, s=1.0, ang=0.0, lit=1.0):
    """A mobile phone; lit 0..1 = how bright its screen shines."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if lit:
        glow(c, 0, 0, 120, "#8fc6ff", .55 * lit)
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(-13, -25, 26, 50), 5, 5)
    shape(c, p, "#101018", INK, 4)
    rect(c, -9, -20, 18, 38, mixc("#1a2233", "#bfe0ff", lit), r=2)
    c.restore()


def flower(c, x, y, s=1.0, ang=0.0, col="#ffffff"):
    """Small wild daisy; (x, y) = where the hand holds the stem."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.drawPath(quad((0, 14), (4, -20), (0, -48)), P(INK, 1, 9))
    c.drawPath(quad((0, 14), (4, -20), (0, -48)), P("#5aa04a", 1, 4.4))
    c.drawPath(quad((2, -14), (20, -24), (22, -36)), P("#5aa04a", 1, 6))
    for i in range(8):
        a = i * math.pi / 4
        c.drawCircle(math.cos(a) * 12, -54 + math.sin(a) * 12, 8.6, P(INK))
    for i in range(8):
        a = i * math.pi / 4
        c.drawCircle(math.cos(a) * 12, -54 + math.sin(a) * 12, 6.4, P(col))
    c.drawCircle(0, -54, 8, P("#ffc93c"))
    c.restore()


def handbag(c, x, y, s=1.0):
    """A handbag hanging from (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(quad((-20, 24), (0, -24), (20, 24)), P(INK, 1, 7))
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(-31, 18, 62, 44), 10, 10)
    shape(c, p, "#e8b84d", INK, 5)
    rect(c, -7, 30, 14, 10, "#ffffff", r=3)
    c.restore()


# ---------------------------------------------------------------- water on people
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


# ---------------------------------------------------------------- home, work and story objects
def coins(c, t, x, w, y0, y1, n=12, seed=1, a=1.0):
    """Falling coins between y0 and y1."""
    for i in range(n):
        r = random.Random(seed * 37 + i)
        k = (t * r.uniform(.35, .6) + r.random()) % 1
        xx, yy = x + r.uniform(-w, w), lerp(y0, y1, k)
        sq = abs(math.cos(t * r.uniform(4, 7) + i))
        al = a * bump(k, 0, .1, .85, 1)
        c.drawOval(skia.Rect.MakeLTRB(xx - 13 * max(.18, sq), yy - 13, xx + 13 * max(.18, sq), yy + 13), P(INK, al, 6))
        c.drawOval(skia.Rect.MakeLTRB(xx - 13 * max(.18, sq), yy - 13, xx + 13 * max(.18, sq), yy + 13), P("#ffcf4d", al))


def broom(cc, a, b):
    """A broom held at the points a and b."""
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


def basket(cc, x, y, s=1.0):
    """A shopping basket with vegetables, (x, y) = handle."""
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


def blanket(cc, x0, x1, y0, y1, t):
    """A blanket over somebody lying between x0 and x1."""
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


def bench(cc, x, y, w=420):
    """A wooden bench (pangkin), y = seat; sit() fits when y = GY - 98."""
    for sx in (-w / 2 + 34, w / 2 - 34):
        cc.drawLine(x + sx, y + 12, x + sx, y + 92, P(INK, 1, 22))
        cc.drawLine(x + sx, y + 12, x + sx, y + 92, P("#8a5a33", 1, 12))
    rect(cc, x - w / 2, y, w, 24, "#b07a48", r=5)
    cc.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 24), 5, 5, P(INK, 1, 5.4))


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


def grain_rice(c, x, y, t, n=30, a=1.0, seed=3):
    """Spilled rice."""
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


def old_umbrella_down(c, x, y, s=1.0, a=112):
    """The red umbrella lying on the wet ground."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    umbrella(c, 0, 150 * s, s, 0, "old")
    c.restore()


# ---------------------------------------------------------------- little pictures for bubble_pic (centre 0,0, about 240 px wide)
def ico_house(q):
    """Little picture for bubble_pic: a big house."""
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
    """Little picture: a car."""
    q.drawRect(skia.Rect.MakeXYWH(-120, -120, 240, 240), P("#f8e3b0"))
    rect(q, -120, 34, 240, 90, "#cda876")
    car(q, 0, 44, .24, -1, 0)


def ico_gold(q):
    """Little picture: gold bars."""
    q.drawRect(skia.Rect.MakeXYWH(-120, -120, 240, 240), P("#7d1f3a"))
    glow(q, 0, 10, 120, "#ffd766", .8)
    for i, (x, y) in enumerate(((-34, 34), (0, 34), (34, 34), (-17, 12), (17, 12), (0, -10))):
        b = poly([(x - 22, y + 10), (x + 22, y + 10), (x + 15, y - 11), (x - 15, y - 11)])
        shape(q, b, "#ffcf4d", INK, 4.4)
    sparkle(q, 30, -34, 22, 1)
    sparkle(q, -36, -16, 14, 1)


# ---------------------------------------------------------------- furniture and things of everyday life
def sofa(c, x, y, w=470, col="#5f8f8a"):
    """A sofa seen from the front, y = seat; sit() fits when y = GY - 98. Draw it before the people on it."""
    for sx in (-w / 2 + 40, w / 2 - 40):
        c.drawLine(x + sx, y + 70, x + sx, y + 96, P(INK, 1, 24))
        c.drawLine(x + sx, y + 70, x + sx, y + 96, P("#6b4a30", 1, 14))
    for r, cc in ((skia.Rect.MakeXYWH(x - w / 2 + 20, y - 122, w - 40, 160), shade(col, -.08)), (skia.Rect.MakeXYWH(x - w / 2 + 34, y, w - 68, 80), col)):
        c.drawRoundRect(r, 30, 30, P(cc))
        c.drawRoundRect(r, 30, 30, P(INK, 1, 5.4))
    c.drawLine(x, y - 104, x, y - 2, P(INK, .55, 5))
    c.drawLine(x - w / 2 + 40, y + 26, x + w / 2 - 40, y + 26, P(shade(col, .28), .8, 6))
    for sx in (-1, 1):
        r = skia.Rect.MakeXYWH(x + sx * (w / 2 - 4) - 32, y - 58, 64, 140)
        c.drawRoundRect(r, 28, 28, P(shade(col, .06)))
        c.drawRoundRect(r, 28, 28, P(INK, 1, 5.4))


def chair(c, x, y, f=1, col="#39465f"):
    """Office chair, y = seat; sit() fits when y = GY - 98. f = the way the person on it looks. Draw it before the person."""
    c.drawLine(x, y + 20, x, y + 74, P(INK, 1, 18))
    c.drawLine(x, y + 20, x, y + 74, P("#aeb8c8", 1, 9))
    for sx in (-52, 0, 52):
        c.drawLine(x, y + 74, x + sx, y + 86, P(INK, 1, 14))
        c.drawCircle(x + sx, y + 90, 8, P(INK))
    b = skia.Rect.MakeXYWH(x - f * 62 - 15, y - 150, 30, 150)
    c.drawLine(x - f * 58, y - 20, x - f * 40, y + 14, P(INK, 1, 16))
    for r, q in ((b, 14), (skia.Rect.MakeXYWH(x - 62, y, 124, 28), 13)):
        c.drawRoundRect(r, q, q, P(col))
        c.drawRoundRect(r, q, q, P(INK, 1, 5.4))


def desk(c, x, y, w=430, col="#c08a55"):
    """A desk, y = top (GY - 164 suits somebody on a chair). Draw it after the person who sits behind it."""
    for sx in (-w / 2 + 26, w / 2 - 26):
        c.drawLine(x + sx, y + 10, x + sx, y + 160, P(INK, 1, 24))
        c.drawLine(x + sx, y + 10, x + sx, y + 160, P(shade(col, -.25), 1, 14))
    rect(c, x + w / 2 - 150, y + 16, 118, 100, shade(col, -.12))
    c.drawRect(skia.Rect.MakeXYWH(x + w / 2 - 150, y + 16, 118, 100), P(INK, 1, 5))
    for yy in (40, 82):
        c.drawLine(x + w / 2 - 106, y + yy, x + w / 2 - 76, y + yy, P(INK, 1, 6))
    c.drawLine(x + w / 2 - 150, y + 60, x + w / 2 - 32, y + 60, P(INK, 1, 4))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 22), 5, 5, P(col))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 22), 5, 5, P(INK, 1, 5.4))


def laptop(c, x, y, s=1.0, f=1, lit=1.0):
    """An open laptop on a desk whose top is y; its screen shines towards f."""
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    if lit:
        glow(c, 60, -56, 150, "#a9d4ff", .5 * lit)
    scr = poly([(-34, -8), (-58, -92), (-50, -94), (-26, -8)])
    shape(c, scr, "#4b5363", INK, 5)
    c.drawLine(-46, -90, -24, -10, P("#d8ecff" if lit else "#2a2f3a", 1, 4))
    c.drawRoundRect(skia.Rect.MakeXYWH(-36, -11, 108, 11), 5, 5, P("#8f98a8"))
    c.drawRoundRect(skia.Rect.MakeXYWH(-36, -11, 108, 11), 5, 5, P(INK, 1, 4.4))
    c.restore()


def drip_stand(c, x, y, t=0.0, h=400):
    """Drip on a stand beside a hospital bed, (x, y) = its foot."""
    for sx in (-44, 0, 44):
        c.drawLine(x, y - 30, x + sx, y - 6, P(INK, 1, 13))
        c.drawCircle(x + sx, y - 4, 7, P(INK))
    c.drawLine(x, y - 30, x, y - h, P(INK, 1, 13))
    c.drawLine(x, y - 30, x, y - h, P("#c9d2da", 1, 6))
    c.drawPath(quad((x - 40, y - h + 16), (x - 2, y - h - 16), (x + 40, y - h + 16)), P(INK, 1, 8))
    bag = skia.Rect.MakeXYWH(x - 62, y - h + 18, 46, 78)
    c.drawRoundRect(bag, 12, 12, P("#e9f6fb"))
    c.save()
    c.clipRect(bag)
    rect(c, x - 62, y - h + 44, 46, 60, "#9fd6ee", .9)
    c.restore()
    c.drawRoundRect(bag, 12, 12, P(INK, 1, 5))
    q = (t * 1.1) % 1
    c.drawLine(x - 39, y - h + 96, x - 39, y - h + 124, P(INK, 1, 9))
    c.drawCircle(x - 39, y - h + 104 + 18 * q, 3.4, P("#9fd6ee", 1 - q * .4))
    c.drawPath(spline([(x - 39, y - h + 124), (x - 46, y - h + 200), (x - 92, y - h + 236), (x - 122, y - h + 232)]), P("#7fb7cf", 1, 4))


def letter(c, x, y, s=1.0, ang=0.0):
    """A sheet of paper with writing, (x, y) = middle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    shape(c, poly([(-34, -46), (34, -46), (34, 46), (-34, 46)]), "#fffdf3", INK, 4.4)
    for i in range(6):
        c.drawLine(-23, -30 + i * 12, 23 - (14 if i == 5 else 0) - (i % 2) * 5, -30 + i * 12, P("#7a8397", 1, 3.6))
    c.restore()


def cake(c, x, y, t=0.0, s=1.0, candles=3, lit=1.0):
    """Birthday cake with burning candles, y = the table."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if lit:
        glow(c, 0, -120, 170, "#ffc86a", .7 * lit)
    oval(c, 0, -4, 96, 13, "#f4f4f8")
    c.drawOval(skia.Rect.MakeLTRB(-96, -17, 96, 9), P(INK, 1, 5))
    rect(c, -74, -78, 148, 70, "#f7c0cf", r=12)
    c.drawRoundRect(skia.Rect.MakeXYWH(-74, -78, 148, 70), 12, 12, P(INK, 1, 5))
    ic = skia.Path()
    ic.moveTo(-74, -66)
    ic.quadTo(-74, -84, -56, -84)
    ic.lineTo(56, -84)
    ic.quadTo(74, -84, 74, -66)
    for i in range(6):
        a = 74 - i * 148 / 6
        ic.quadTo(a - 12, -34 - 12 * (i % 2), a - 148 / 6, -62)
    ic.close()
    shape(c, ic, "#fff8f0", INK, 4.4)
    for i in range(candles):
        xx = (i - (candles - 1) / 2) * 34
        rect(c, xx - 5, -118, 10, 36, ("#6fb8e8", "#ffd34d", "#ff8a8a")[i % 3])
        c.drawRect(skia.Rect.MakeXYWH(xx - 5, -118, 10, 36), P(INK, 1, 3.6))
        if lit:
            w = 1.6 * math.sin(t * 9 + i * 2)
            q = skia.Path()
            q.moveTo(xx - 6, -122)
            q.quadTo(xx - 8, -134, xx + w, -148)
            q.quadTo(xx + 8, -134, xx + 6, -122)
            q.close()
            shape(c, q, "#ffb638", "#d9641e", 3, lit)
    c.restore()


def gift(c, x, y, s=1.0, col="#e2596a", band="#ffe08a"):
    """A wrapped present, y = its bottom."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for r, cc in ((skia.Rect.MakeXYWH(-46, -64, 92, 64), col), (skia.Rect.MakeXYWH(-53, -84, 106, 26), shade(col, .12))):
        c.drawRect(r, P(cc))
        c.drawRect(skia.Rect.MakeXYWH(-9, r.top(), 18, r.height()), P(band))
        c.drawRect(r, P(INK, 1, 5))
    for sx in (-1, 1):
        p = skia.Path()
        p.moveTo(0, -84)
        p.cubicTo(sx * 16, -124, sx * 60, -118, sx * 38, -90)
        p.close()
        shape(c, p, band, INK, 4.4)
    c.restore()


GRIP, SEAT, PEG = (50, -214), (-44, -150), (18, -50)          # of motor(), for whoever rides it


def motor(c, x, y, s=1.0, f=1, roll=0.0, lights=0.0, col="#c5333c", basket=True):
    """A small old motorbike (kapcai) from the side; x = middle, y = ground, faces f. ride(...) puts people on it."""
    c.save()
    c.translate(x, y)
    c.scale(s * f, s)
    soft_shadow(c, 0, 3, 176, 15, .4)

    def tube(pts, col, w):
        q = spline(pts)
        c.drawPath(q, P(INK, 1, w + 8))
        c.drawPath(q, P(col, 1, w))
    for wx in (-112, 112):
        c.drawCircle(wx, -48, 45, P(INK, 1, 14))
        c.drawCircle(wx, -48, 45, P("#3b3b44", 1, 4))
        c.drawCircle(wx, -48, 34, P("#c9ced6", 1, 5))
        c.save()
        c.translate(wx, -48)
        c.rotate(math.degrees(roll))
        for i in range(10):
            c.rotate(36)
            c.drawLine(0, 0, 0, -34, P("#8b93a0", 1, 2.6))
        c.restore()
        c.drawCircle(wx, -48, 10, P("#8b93a0"))
        c.drawCircle(wx, -48, 10, P(INK, 1, 4))
    tube([(-112, -48), (-60, -58), (-14, -64)], "#6c7480", 9)
    tube([(112, -48), (96, -112), (74, -184)], "#aab2be", 10)
    rect(c, -34, -92, 64, 42, "#7b838f", r=8)                                    # engine
    c.drawRoundRect(skia.Rect.MakeXYWH(-34, -92, 64, 42), 8, 8, P(INK, 1, 5))
    for i in range(3):
        c.drawLine(-24, -82 + i * 11, 18, -82 + i * 11, P(INK, .7, 4))
    tube([(4, -44), (-60, -38), (-160, -52)], "#b9c0ca", 11)
    b = skia.Path()                                                              # body: leg shield, step-through, tail
    b.moveTo(66, -192)
    b.lineTo(92, -186)
    b.cubicTo(100, -140, 88, -96, 62, -62)
    b.cubicTo(44, -62, 40, -74, 42, -88)
    b.cubicTo(20, -100, -10, -104, -34, -100)
    b.cubicTo(-70, -92, -104, -96, -160, -122)
    b.cubicTo(-172, -136, -166, -146, -150, -146)
    b.cubicTo(-100, -138, -50, -140, -22, -132)
    b.cubicTo(20, -118, 48, -126, 58, -150)
    b.close()
    c.drawPath(b, P(shader=lin((0, -190), (0, -60), [shade(col, .16), col, shade(col, -.25)], [0, .5, 1])))
    c.drawPath(b, P(INK, 1, 5.4))
    st = skia.Path()
    st.moveTo(-158, -146)
    st.cubicTo(-140, -166, -110, -156, -78, -154)
    st.cubicTo(-50, -152, -24, -152, -14, -134)
    st.cubicTo(-60, -138, -110, -138, -158, -146)
    st.close()
    shape(c, st, "#33303a", INK, 5)
    m = skia.Path()
    m.addArc(skia.Rect.MakeLTRB(112 - 58, -48 - 58, 112 + 58, -48 + 58), 205, 118)
    c.drawPath(m, P(INK, 1, 14))
    c.drawPath(m, P(col, 1, 7))
    c.drawPath(spline([(76, -190), (70, -204), (GRIP[0], GRIP[1])]), P(INK, 1, 11))
    c.drawLine(60, -210, 56, -240, P(INK, 1, 5))
    oval(c, 54, -248, 13, 9, "#bcd6e4")
    c.drawOval(skia.Rect.MakeLTRB(41, -257, 67, -239), P(INK, 1, 4))
    if basket:
        bk = poly([(92, -204), (150, -204), (140, -160), (98, -160)])
        c.drawPath(bk, P("#cfd5dd", .55))
        for i in range(1, 4):
            c.drawLine(92 + i * 14.5, -204, 98 + i * 10.5, -160, P(INK, 1, 3))
        c.drawLine(95, -182, 145, -182, P(INK, 1, 3))
        c.drawPath(bk, P(INK, 1, 5))
    c.drawCircle(86, -194, 15, P(shade(col, .1)))
    c.drawCircle(86, -194, 15, P(INK, 1, 5))
    oval(c, 95, -194, 7, 11, mixc("#dfe6ea", "#fff6cf", lights))
    c.drawOval(skia.Rect.MakeLTRB(88, -205, 102, -183), P(INK, 1, 3.6))
    rect(c, -172, -136, 12, 16, "#e2474d", r=3)
    if lights > .02:
        glow(c, 98, -194, 120, "#fff2c0", .8 * lights)
        c.drawPath(poly([(100, -200), (560, -250), (560, 10), (100, -186)]), P(shader=lin((100, 0), (560, 0), [C("#fff2c0", .36 * lights), C("#fff2c0", 0)]), blend=ADD))
    c.restore()
