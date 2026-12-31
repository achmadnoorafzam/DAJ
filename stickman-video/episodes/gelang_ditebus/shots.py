"""Choreography of the fourth part. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement).

   Gold covers the marks (Sofea's bangles), gold comes back to them (Mira's bangle in a bruised hand). One black umbrella: Rizal held it over Sofea once, now she holds
   it over Mira, and he stands outside it. A door cut open like a doll's house: the alley on the left, her pretty prison on the right."""
import importlib.util
import os
import rig
from acting import *

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "selangkah_lagi", "shots.py")
_s = importlib.util.spec_from_file_location("filem_tiga", _f)
tiga = importlib.util.module_from_spec(_s)                           # the film before this one ...
_s.loader.exec_module(tiga)
dua = tiga.before                                                    # ... the second ...
satu = dua.before                                                    # ... and the first
memory, Then, big_hand, beg, beg_sekolah, payung = tiga.memory, tiga.Then, tiga.big_hand, tiga.beg, dua.beg_sekolah, dua.payung
lebar, rangka, pek, nama, bars = tiga.lebar, tiga.rangka, tiga.pek, tiga.nama, tiga.bars


M, S, F_, Z, R_, RT = "wife_rumah", "girl_seragam", "sofea", "anak_sofea", "rizal", "rizal_topi"
PASRAH, SENYUM_SEDIH = tiga.PASRAH, tiga.SENYUM_SEDIH
BIRU, BIRU2 = "#6a6fd6", "#a9a4f5"                                   # the bruise on a wrist
TERGAMAM = ex(eye=1.22, by=.6, ba=.55, mc=-.2, mw=.17, mo=.22, blush=.2, well=.4)
DINGIN = ex(eye=.78, lid=-.12, ba=-.35, mc=-.22, mw=.24, blush=0)                         # Sofea's armour
CEMAS = ex(eye=1.05, by=.35, ba=.6, mc=-.3, mw=.22, blush=.1, lx=-.5)                     # and what is behind it
SEBAK = ex(eye=.92, lid=.3, ba=.95, mc=-.42, mw=.24, well=1, tear=.7, blush=.35)
MALU = ex(eye=.80, lid=.38, ly=.65, ba=.8, mc=-.38, mw=.23, well=.7, blush=.25)            # ashamed, eyes on the ground
LEMBUT = ex(eye=.95, by=.15, ba=.6, mc=.18, mw=.24, well=.8, blush=.45)
RINDU = ex(eye=1.05, by=.4, ba=.95, mc=-.15, mw=.18, well=1, tear=.7, blush=.6)
HUJAN = tint(.66, .74, .90, sat=.42)                                 # the building site on a wet afternoon


# ================================================================= marks and gold
def tanda(c, e, h, s, a=1.0, u=.74):
    """The bruise on a forearm (elbow e, hand h), where somebody's fingers closed round it."""
    if a <= .02:
        return
    p, q = seg(e, h, u - .17), seg(e, h, u + .15)
    c.drawLine(*p, *q, P(INK, a, 15.5 * s))
    c.drawLine(*p, *q, P(BIRU, a, 11.5 * s))
    n = (-(h[1] - e[1]), h[0] - e[0])
    L = max(1, math.hypot(*n))
    n = (n[0] / L, n[1] / L)
    for i in range(3):
        m = seg(p, q, .16 + .34 * i)
        c.drawLine(m[0] - n[0] * 3.4 * s, m[1] - n[1] * 3.4 * s, m[0] + n[0] * 3.4 * s, m[1] + n[1] * 3.4 * s, P(BIRU2, .9 * a, 3 * s))


def emas(c, e, h, s, u=.80, n=3, gap=.085):
    """Thin gold bangles on a forearm; u = where the one next to the hand lies."""
    an = math.degrees(math.atan2(h[1] - e[1], h[0] - e[0]))
    for i in range(n):
        x, y = seg(e, h, u - gap * i)
        c.save()
        c.translate(x, y)
        c.rotate(an)
        r = skia.Rect.MakeLTRB(-3.2 * s, -10.5 * s, 3.2 * s, 10.5 * s)
        for col, w in ((INK, 6.4), ("#ffcf4d", 3.0)):
            c.drawOval(r, P(col, 1, w * s))
        c.restore()


def gelang(c, x, y, s=1.0, ang=0.0, shine=0.0):
    """Mira's wedding bangle, small, in somebody's hand."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    bangle(c, 0, 0, 23 * s, 17 * s, 7.5 * s, shine)
    c.restore()


def side(f, k):
    """Which joints belong to the physical arm k ('R' / 'L') of somebody looking to f."""
    return ("eF", "hF") if (k == "R") == (f > 0) else ("eB", "hB")


def mira(luka=1.0, **k):
    """Drawing keywords for Mira: cheek and right wrist are marked through the whole film."""
    more = k.get("over")

    def over(c, j):
        tiga.lebam(c, j, luka)
        e, h = side(j.f, "R")
        if e == "eF":
            tanda(c, getattr(j, e), getattr(j, h), j.s, luka)
            rig.hand_draw(c, getattr(j, h), j.s)
        if more:
            more(c, j)
    return dict(k, over=over)


def sof(u=.86, luka=0.0, **k):
    """Drawing keywords for Sofea: gold on her left wrist (u: how far down it hangs), the bruise under it (luka 0..1)."""
    more = k.get("over")

    def over(c, j):
        e, h = side(j.f, "L")
        if e == "eF":
            e, h = getattr(j, e), getattr(j, h)
            tanda(c, e, h, j.s, luka, .80)
            emas(c, e, h, j.s, u)
            rig.hand_draw(c, h, j.s)
        if more:
            more(c, j)
    return dict(k, over=over)


def lengan(c, a, b, r=70, sleeve=None, luka=0.0, gold=None, n=4, col=None):
    """Close-up of an arm from a to the hand b. luka: the bruise; gold: 0..1 = how far the bangles have slid back from the wrist."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    w = r * 1.42

    def rings(front):                                                # half of each ring lies behind the arm
        if gold is None:
            return
        c.save()
        c.translate(*b)
        c.rotate(an)
        for i in range(n):
            x = -r * 1.32 - gold * r * 3.1 - i * r * lerp(.46, .40, gold)
            q = skia.Rect.MakeLTRB(x - r * .26, -w * .60, x + r * .26, w * .60)
            for col_, wd in ((INK, r * .33), ("#c98a1e", r * .22), ("#ffcf4d", r * .13)):
                c.drawArc(q, -90 if front else 90, 180, False, P(col_, 1, wd))
        c.restore()
    rings(False)
    c.save()
    big_hand(c, a, b, r, sleeve)
    c.restore()
    if luka > .01:
        c.save()
        c.translate(*b)
        c.rotate(an)
        q = skia.Path()
        q.addRect(skia.Rect.MakeLTRB(-r * 4.4, -w * .5, -r * .94, w * .5))
        c.clipPath(q, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeLTRB(-r * 3.4, -w * .40, -r * 1.12, w * .40), P(BIRU, .92 * luka, blur=r * .12))
        for i in range(4):                                           # four fingers
            x = -r * (1.50 + .52 * i)
            c.save()
            c.translate(x, 0)
            c.rotate(10)
            c.drawRoundRect(skia.Rect.MakeLTRB(-r * .15, -w * (.40 - .03 * abs(i - 1.5)), r * .15, w * .34), r * .15, r * .15, P(BIRU2, .85 * luka, blur=r * .05))
            c.restore()
        c.restore()
    rings(True)


# ================================================================= places
def bata(k, x0, x1, y0, y1, col, ink, bw=92, bh=44, seed=1, miss=.55):
    """Some bricks showing through old plaster."""
    r = random.Random(seed)
    for j in range(int((y1 - y0) / bh)):
        for i in range(int((x1 - x0) / bw) + 1):
            if r.random() < miss:
                continue
            x = x0 + i * bw + (j % 2) * bw / 2
            q = skia.Rect.MakeXYWH(x, y0 + j * bh, bw - 7, bh - 7)
            k.drawRoundRect(q, 5, 5, P(col, .75))
            k.drawRoundRect(q, 5, 5, P(ink, .55, 3))


def awan(k, seed, col, n=9, a=.8, y1=560):
    for i in range(n):
        r = random.Random(seed + i)
        cloud(k, r.uniform(-MX, W + MX), r.uniform(30, y1), r.uniform(1.1, 2.2), col, a)


def lorong(c, cx, cy, z, t, blur=0):
    """The back alley, seen from the side: the backs of the houses, their pipes, washing, bins, a drain."""
    def far(k):
        sky(k, ["#8fa3b8", "#bccad3", "#efe3cb"], [0, .6, 1], y1=1000)
        awan(k, 610, "#a9b6c4")

    def wall(k):
        x = -900
        cols = ["#c9b49a", "#b7bfb2", "#d0a98c", "#a9b3bd", "#c7bda0"]
        for i, w in enumerate((470, 520, 430, 560, 480, 640)):
            top = (330, 250, 390, 290, 360, 270)[i]
            k.drawRect(skia.Rect.MakeLTRB(x, top, x + w, 1200), P(shader=lin((0, top), (0, 1200), [cols[i % 5], shade(cols[i % 5], -.22)])))
            bata(k, x + 20, x + w - 80, top + 120, 1160, shade(cols[i % 5], -.28), "#5d4c43", seed=i + 3, miss=.90)
            k.drawRect(skia.Rect.MakeLTRB(x - 10, top - 26, x + w + 10, top + 8), P("#7d5f52"))
            k.drawRect(skia.Rect.MakeLTRB(x - 10, top - 26, x + w + 10, top + 8), P(INK, 1, 5))
            k.drawLine(x, top, x, 1200, P(INK, 1, 5))
            dx = x + (70 if i % 2 else w - 230)                      # a back door
            k.drawRect(skia.Rect.MakeXYWH(dx, 800, 150, 396), P(["#5f7f86", "#7b5a49", "#64745a"][i % 3]))
            for q in (838, 1010):
                k.drawRect(skia.Rect.MakeXYWH(dx + 22, q, 106, 140), P("#000000", .20, 5))
            k.drawRect(skia.Rect.MakeXYWH(dx, 800, 150, 396), P(INK, 1, 6))
            k.drawCircle(dx + 130, 1010, 7, P("#e6c15a"))
            wx = x + (270 if i % 2 else 60)                          # a small window
            k.drawRect(skia.Rect.MakeXYWH(wx, 560, 140, 150), P(shader=lin((0, 560), (0, 710), ["#5b7086", "#8ea5b3"])))
            for q in range(5):
                k.drawLine(wx + 14 + q * 28, 560, wx + 14 + q * 28, 710, P(INK, .8, 6))
            k.drawRect(skia.Rect.MakeXYWH(wx, 560, 140, 150), P("#eee4d2", 1, 12))
            k.drawRect(skia.Rect.MakeXYWH(wx - 6, 554, 152, 162), P(INK, 1, 4))
            px = x + w - 30                                          # a pipe
            k.drawLine(px, top + 10, px, 1196, P(INK, 1, 24))
            k.drawLine(px, top + 10, px, 1196, P("#8a95a0", 1, 14))
            for q in (520, 820, 1090):
                k.drawLine(px - 14, q, px + 14, q, P(INK, 1, 8))
            x += w
        for x0, x1, y in ((-420, 90, 470), (560, 1130, 440)):        # washing
            g = quad((x0, y), ((x0 + x1) / 2, y + 60), (x1, y))
            k.drawPath(g, P(INK, .9, 4))
            r = random.Random(int(x1))
            for i in range(4):
                u = .14 + .22 * i
                yy = y + 60 * 2 * u * (1 - u)
                xx = lerp(x0, x1, u)
                q = poly([(xx, yy), (xx + 74, yy + 4), (xx + 80, yy + 124), (xx - 6, yy + 118)])
                shape(k, q, r.choice(["#e9dcc4", "#8fb0c4", "#d98f86", "#c7cf9e"]), INK, 4.6)
        for x0 in (-560, 250, 1190):                                 # bins and crates
            shape(k, poly([(x0, 1060), (x0 + 120, 1060), (x0 + 106, 1206), (x0 + 14, 1206)]), "#5d7466", INK, 6)
            shape(k, poly([(x0 - 10, 1034), (x0 + 130, 1034), (x0 + 124, 1064), (x0 - 4, 1064)]), "#6f8a79", INK, 6)
            k.drawCircle(x0 + 172, 1172, 36, P("#33323c"))
            k.drawCircle(x0 + 172, 1172, 36, P(INK, 1, 5))
            k.drawLine(x0 + 172, 1138, x0 + 180, 1118, P(INK, 1, 10))

    def ground(k):
        k.drawRect(skia.Rect.MakeLTRB(-900, 1196, 2200, 2100), P(shader=lin((0, 1196), (0, 1900), ["#a9a6a0", "#86837f", "#57555a"], [0, .35, 1])))
        k.drawLine(-900, 1196, 2200, 1196, P(INK, 1, 5))
        rect(k, -900, 1200, 3100, 22, "#6d6a6b")
        k.drawLine(-900, 1222, 2200, 1222, P(INK, .7, 4))
        r = random.Random(4)
        for i in range(26):
            x, y = r.uniform(-900, 2200), r.uniform(1290, 1800)
            k.drawPath(poly([(x, y), (x + r.uniform(30, 90), y + r.uniform(-8, 8)), (x + r.uniform(90, 160), y + r.uniform(6, 20))], False), P("#6a676a", .55, 4))
        for x, y, w in ((-500, 1380, 190), (-90, 1330, 130), (420, 1400, 200), (980, 1330, 150), (1500, 1390, 210)):
            oval(k, x, y, w, w * .11, "#d5e0e7", .75)
            oval(k, x - w * .1, y - 2, w * .6, w * .045, "#fff4dc", .7)
    with cam(c, cx, cy, z, par=.15):
        bg(c, ("s4_lr_langit", blur), far, blur=blur)
    with cam(c, cx, cy, z, par=.90):
        lebar(c, ("s4_lr_dinding", blur), wall, -900, 2200, 200, 1230, blur=blur)
    with cam(c, cx, cy, z):
        lebar(c, ("s4_lr_tanah", blur), ground, -900, 2200, 1190, 2100, blur=blur)


def lorong_dalam(c, cx, cy, z, t):
    """The same alley as one looks into it: at its end a house with a green door and bars."""
    def base(k):
        sky(k, ["#8fa3b8", "#bccad3", "#f6e6c4"], [0, .6, 1], y1=980)
        awan(k, 640, "#a9b6c4", 7, .8, 500)
        k.drawRect(skia.Rect.MakeLTRB(330, 560, 750, 1090), P(shader=lin((0, 560), (0, 1090), ["#e8d9c2", "#cdb79b"])))       # the house
        shape(k, poly([(296, 566), (784, 566), (730, 440), (350, 440)]), "#8b5b52", INK, 6)
        for i in range(9):
            k.drawLine(312 + i * 57, 566, 362 + i * 45, 440, P("#5f3a35", .7, 4))
        k.drawRect(skia.Rect.MakeLTRB(330, 560, 750, 1090), P(INK, 1, 6))
        for x in (362, 636):
            rect(k, x, 650, 84, 130, "#ffe2a0")
            for q in range(4):
                k.drawLine(x + 12 + q * 20, 650, x + 12 + q * 20, 780, P(INK, 1, 6))
            for y in (690, 740):
                k.drawLine(x, y, x + 84, y, P(INK, 1, 5))
            k.drawRect(skia.Rect.MakeXYWH(x, 650, 84, 130), P(INK, 1, 6))
        rect(k, 476, 760, 128, 330, "#2f6a5d")
        for y, h in ((786, 110), (924, 136)):
            k.drawRect(skia.Rect.MakeXYWH(496, y, 88, h), P("#1f4c43", 1, 6))
        k.drawRect(skia.Rect.MakeXYWH(476, 760, 128, 330), P(INK, 1, 7))
        k.drawCircle(586, 930, 8, P("#ffd766"))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1086, W + MX, H + MY), P(shader=lin((0, 1086), (0, H), ["#b5b1a8", "#8d8a86", "#525057"], [0, .3, 1])))
        for sg in (-1, 1):                                           # the walls on both sides run towards it
            xs = [(270, 1100, 330), (30, 1250, 200), (-420, 1560, -80)]
            for i in range(2):
                (a, ya, ta), (b, yb, tb) = xs[i], xs[i + 1]
                X = lambda v: 540 + sg * (540 - v)
                q = poly([(X(a), ta), (X(b), tb), (X(b), yb), (X(a), ya)])
                col = ["#c9b49a", "#a9b3bd", "#d0a98c", "#b7bfb2"][i + (sg > 0) * 2]
                shape(k, q, shade(col, -.10 * i), INK, 6)
                m = lambda u, v: (X(lerp(a, b, u)), lerp(lerp(ta, tb, u), lerp(ya, yb, u), v))
                shape(k, poly([m(.25, .52), m(.62, .52), m(.62, 1), m(.25, 1)]), ["#7b5a49", "#5f7f86"][(i + (sg > 0)) % 2], INK, 6)
                shape(k, poly([m(.70, .22), m(.92, .22), m(.92, .40), m(.70, .40)]), "#6f8598", INK, 5)
            k.drawLine(540 + sg * 270, 1100, 540 + sg * 980, 1570, P(INK, 1, 7))
        for i in range(5):
            y = 1130 + 60 * i * (1 + .35 * i)
            k.drawLine(540 - 290 - i * 110, y, 540 + 290 + i * 110, y, P("#6a676a", .5, 4))
        for x, y, w in ((430, 1180, 90), (690, 1330, 160), (300, 1520, 220)):
            oval(k, x, y, w, w * .13, "#d5e0e7", .75)
            oval(k, x - w * .1, y - 2, w * .6, w * .05, "#fff4dc", .7)
        for y, x0, x1 in ((420, 180, 900), (300, 60, 1020)):          # washing across
            k.drawPath(quad((x0, y), (540, y + 60), (x1, y)), P(INK, .9, 4))
            r = random.Random(y)
            for i in range(5):
                u = .16 + .15 * i
                xx, yy = lerp(x0, x1, u), y + 120 * u * (1 - u)
                shape(k, poly([(xx, yy), (xx + 60, yy + 3), (xx + 64, yy + 96), (xx - 4, yy + 92)]), r.choice(["#e9dcc4", "#8fb0c4", "#d98f86", "#c7cf9e"]), INK, 4.4)
    with cam(c, cx, cy, z):
        bg(c, "s4_lorong_dalam", base)
        glow(c, 540, 860, 380, "#ffe6b0", .30)


EL, ER, ETOP = 506, 570, 690                                         # the wall that is cut, the top of the door


def pintu(c, cx, cy, z, t, buka=0.0, hujan=0.0, blur=0):
    """Left: the end of the alley. Right: Sofea's hall. Between them the wall, cut through, and her green door. buka 0..1: it opens into the hall.
    hujan 0..1: the afternoon, when it rains."""
    def far(k):
        sky(k, ["#8fa3b8", "#bccad3", "#efe3cb"], [0, .6, 1], y1=1150)
        awan(k, 610, "#a9b6c4")

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, 560, 330, 1200), P(shader=lin((0, 560), (0, 1200), ["#c9b49a", "#a38f78"])))                 # ---- the alley
        bata(k, -MX, 250, 640, 1160, "#a5846a", "#5d4c43", seed=8, miss=.86)
        k.drawRect(skia.Rect.MakeLTRB(-MX - 8, 536, 340, 566), P("#7d5f52"))
        k.drawRect(skia.Rect.MakeLTRB(-MX - 8, 536, 340, 566), P(INK, 1, 5))
        k.drawLine(330, 566, 330, 1200, P(INK, 1, 6))
        for i in range(5):
            r = random.Random(820 + i)
            bush(k, 356 + i * 44, 1204, r.uniform(.8, 1.1), r.choice(["#6f9a68", "#5f8a5c"]), i + 50)
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1190, EL, H + MY), P(shader=lin((0, 1190), (0, H), ["#b5b1a8", "#8d8a86", "#57555a"], [0, .35, 1])))
        for y in (1236, 1310, 1424, 1600, 1860):
            k.drawLine(-MX, y, EL, y, P("#6a676a", .5, 4))
        for i in range(1, 9):
            k.drawLine(540 - i * 96, 1190, 540 - i * 166, H + MY, P("#6a676a", .45, 4))
        k.drawLine(-MX, 1190, EL, 1190, P(INK, 1, 5))
        for x, y, w in ((150, 1360, 130), (330, 1480, 110)):
            oval(k, x, y, w, w * .11, "#d5e0e7", .7)
        rect(k, 300, 470, 220, 26, "#8b5b52")                        # a small roof over the door
        k.drawPath(poly([(270, 500), (520, 440), (520, 500)]), P("#8b5b52"))
        k.drawPath(poly([(270, 500), (520, 440), (520, 500)]), P(INK, 1, 6))
        x1 = ER                                                      # ---- the hall
        k.drawRect(skia.Rect.MakeLTRB(x1, -MY, W + MX, 1184), P(shader=lin((0, -MY), (0, 1184), ["#574b63", "#7b6a80", "#927e8d"], [0, .55, 1])))
        for i in range(12):
            k.drawRect(skia.Rect.MakeXYWH(x1 + i * 66, 300, 30, 840), P("#ffffff", .045))
        for y in (268, 300):
            k.drawLine(x1, y, W + MX, y, P("#d9ac45", 1, 7))
        qx = 860                                                     # a mirror in gold, a console with flowers
        k.drawOval(skia.Rect.MakeXYWH(qx - 84, 520, 168, 236), P(shader=lin((qx - 80, 520), (qx + 80, 756), ["#a9b4c9", "#e0e6ee", "#8f9ab3"])))
        k.drawOval(skia.Rect.MakeXYWH(qx - 84, 520, 168, 236), P(INK, 1, 24))
        k.drawOval(skia.Rect.MakeXYWH(qx - 84, 520, 168, 236), P("#e0b24a", 1, 14))
        rect(k, qx - 120, 930, 240, 24, "#8a5a46")
        k.drawRect(skia.Rect.MakeXYWH(qx - 120, 930, 240, 24), P(INK, 1, 6))
        for sx in (-1, 1):
            k.drawPath(quad((qx + sx * 100, 954), (qx + sx * 122, 1060), (qx + sx * 88, 1190)), P(INK, 1, 17))
            k.drawPath(quad((qx + sx * 100, 954), (qx + sx * 122, 1060), (qx + sx * 88, 1190)), P("#8a5a46", 1, 9))
        q = spline([(qx - 22, 930), (qx - 34, 880), (qx - 14, 840), (qx + 14, 840), (qx + 34, 880), (qx + 22, 930)])
        q.close()
        for i in range(7):
            an = -math.pi / 2 + (i - 3) * .32
            k.drawPath(quad((qx, 846), (qx + math.cos(an) * 40, 846 + math.sin(an) * 50), (qx + math.cos(an) * 74, 846 + math.sin(an) * 78)), P("#6f9a68", 1, 6))
            k.drawCircle(qx + math.cos(an) * 76, 846 + math.sin(an) * 80, 14, P("#d9a1ae"))
            k.drawCircle(qx + math.cos(an) * 76, 846 + math.sin(an) * 80, 14, P(INK, 1, 4))
        shape(k, q, "#d9e2ea", INK, 5)
        rect(k, x1, 1140, W, 44, "#a897a4")
        k.drawLine(x1, 1140, W + MX, 1140, P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(x1, 1184, W + MX, H + MY), P(shader=lin((0, 1184), (0, H), ["#a08a7c", "#7d6a60", "#4a3e3d"], [0, .35, 1])))
        for i in range(1, 9):
            k.drawLine(540 + i * 82, 1184, 540 + i * 150, H + MY, P("#000000", .16, 4))
        k.drawLine(x1, 1184, W + MX, 1184, P(INK, 1, 5))
        w0, w1 = EL, ER                                              # ---- the wall, cut
        k.drawRect(skia.Rect.MakeLTRB(w0, -MY, w1, ETOP), P(shader=lin((w0, 0), (w1, 0), ["#d6c5ac", "#eadcc6", "#c3b196"])))
        k.save()
        k.clipRect(skia.Rect.MakeLTRB(w0, -MY, w1, ETOP))
        for i in range(27):
            y = -MY + 6 + i * 32
            k.drawLine(w0, y, w1, y, P("#a3957c", .9, 5))
            x_ = lerp(w0, w1, .36 if i % 2 else .68)
            k.drawLine(x_, y, x_, y + 32, P("#a3957c", .9, 5))
        k.restore()
        k.drawRect(skia.Rect.MakeLTRB(w0, -MY, w1, ETOP), P(INK, 1, 7))
        rect(k, w0 - 8, ETOP - 30, w1 - w0 + 16, 32, "#245247")
        k.drawRect(skia.Rect.MakeXYWH(w0 - 8, ETOP - 30, w1 - w0 + 16, 32), P(INK, 1, 6))
        q = poly([(512, 1184), (564, 1184), (572, H + MY), (504, H + MY)])
        k.drawPath(q, P("#5d4238"))
        k.drawPath(q, P(INK, 1, 6))

    with cam(c, cx, cy, z, par=.2):
        bg(c, ("s4_pintu_langit", blur), far, blur=blur)
    with cam(c, cx, cy, z):
        bg(c, ("s4_pintu", blur), base, blur=blur)
        if hujan > 0:
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(-MX, -MY, EL, H + MY))
            full(c, "#33435c", .34 * hujan)
            c.restore()


def daun(c, buka=0.0):
    """Sofea's door from its edge: shut it is a slab in the wall, open it stands in her hall."""
    x0, x1, y0, y1 = 520, 556, ETOP, 1298
    if buka < .03:
        r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        c.drawRect(r, P(shader=lin((x0, 0), (x1, 0), ["#1f4c43", "#357565", "#245247"])))
        c.drawRect(r, P(INK, 1, 6.5))
        g = spline([(x0 - 2, 992), (x0 - 20, 990), (x0 - 22, 1012)])
        c.drawPath(g, P(INK, 1, 13))
        c.drawPath(g, P("#f0c95c", 1, 6))
        return
    a = buka * math.pi / 2 * .97
    x2 = x1 + 6 + 226 * math.sin(a)
    ya, yb = lerp(y0, y0 + 26, math.sin(a)), lerp(y1, 1222, math.sin(a))
    q = poly([(x1 - 4, y0 + 22), (x2, ya), (x2, yb), (x1 - 4, 1226)])
    shape(c, q, "#2f6a5d", INK, 6, shader=lin((x1, 0), (x2, 0), ["#1f4c43", "#37796a"]))
    m = lambda u, v: (lerp(x1 - 4, x2, u), lerp(lerp(y0 + 22, ya, u), lerp(1226, yb, u), v))
    for v0, v1 in ((.07, .44), (.54, .93)):
        g = poly([m(.16, v0), m(.84, v0), m(.84, v1), m(.16, v1)])
        c.drawPath(g, P("#245247"))
        c.drawPath(g, P(INK, 1, 5))
    x, y = m(.90, .52)
    c.drawCircle(x, y, 9, P("#ffd766"))
    c.drawCircle(x, y, 9, P(INK, 1, 4))


def tapak_kecil(k, x, y, w, h, hujan=0.0):
    """What one sees from Sofea's window: a road, and behind it the building site."""
    k.save()
    k.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(shader=lin((0, y), (0, y + h), ["#8297ac", "#a9b9c4", "#c9cdc8"] if hujan else ["#a6c4d8", "#d3e2e6", "#f6ecd2"])))
    for i in range(3):
        cloud(k, x + w * (.2 + .32 * i), y + h * (.16 + .08 * (i % 2)), .7, "#8b9bae" if hujan else "#ffffff", .85)
    g = y + h * .80
    a = "#7c6a60" if hujan else "#a5745a"
    cx = x + w * .24                                                 # crane
    for dx in (-7, 7):
        k.drawLine(cx + dx, g, cx + dx, y + h * .13, P(a, 1, 5))
    for i in range(12):
        yy = lerp(g, y + h * .13, i / 12)
        k.drawLine(cx - 7, yy, cx + 7, yy - h * .055, P(a, 1, 3))
    k.drawLine(cx - w * .15, y + h * .15, cx + w * .56, y + h * .15, P(a, 1, 7))
    k.drawLine(cx, y + h * .07, cx + w * .5, y + h * .145, P(a, 1, 3))
    k.drawLine(cx + w * .42, y + h * .15, cx + w * .42, y + h * .36, P(a, 1, 3))
    con = "#a3a19d" if hujan else "#cbb9a3"                          # floors and columns
    for f in range(3):
        yy = g - f * h * .19
        for i in range(4):
            rect(k, x + w * (.46 + .17 * i), yy - h * .19, 13, h * .19, con)
            k.drawRect(skia.Rect.MakeXYWH(x + w * (.46 + .17 * i), yy - h * .19, 13, h * .19), P(INK, .9, 3))
        rect(k, x + w * .42, yy - h * .205, w * .7, 13, con)
        k.drawRect(skia.Rect.MakeXYWH(x + w * .42, yy - h * .205, w * .7, 13), P(INK, .9, 3))
    rect(k, x, g, w, h * .07, "#b48d62" if not hujan else "#857665")
    k.drawLine(x, g, x + w, g, P(INK, .8, 4))
    rect(k, x, g + h * .07, w, h, "#7f868f")
    for i in range(5):
        rect(k, x + i * w * .24, g + h * .13, w * .13, 6, "#f3f0e4", .9)
    k.restore()


JX, JY, JW, JH = 96, 420, 372, 520                                   # her big window


def ruang(c, cx, cy, z, t, hujan=0.0, blur=0, lampu=1.0):
    """Sofea's living room: pretty, and barred."""
    wet = hujan > 0

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1184), P(shader=lin((0, -MY), (0, 1184), ["#6d5f78", "#9a8494", "#b59ca3"] if wet else ["#85748d", "#b79ca8", "#d6bcb8"], [0, .55, 1])))
        for i in range(-3, 18):
            k.drawRect(skia.Rect.MakeXYWH(i * 76, 300, 34, 840), P("#ffffff", .07))
        rect(k, -MX, 236, W + 2 * MX, 44, "#e9dccf")
        for y in (236, 280):
            k.drawLine(-MX, y, W + MX, y, P(INK, 1, 4.6))
        k.drawLine(-MX, 292, W + MX, 292, P("#d9ac45", 1, 6))
        tapak_kecil(k, JX, JY, JW, JH, hujan)
        for x, w, h, y, q in ((640, 150, 190, 470, 0), (830, 120, 150, 440, 1), (836, 110, 120, 620, 2)):      # pictures in gold: flowers and landscapes, no people
            rect(k, x, y, w, h, ["#8fb0a6", "#c7a9bd", "#c9b58a"][q])
            k.drawPath(poly([(x, y + h), (x + w * .4, y + h * .45), (x + w * .65, y + h * .7), (x + w, y + h * .4), (x + w, y + h)]), P(["#5f8a7c", "#8f6f8b", "#9b8455"][q]))
            k.drawCircle(x + w * .74, y + h * .26, 13, P("#fff3cf"))
            k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, 1, 20))
            k.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P("#e0b24a", 1, 11))
        rect(k, -MX, 1136, W + 2 * MX, 48, "#e9dccf")
        k.drawLine(-MX, 1136, W + MX, 1136, P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1184, W + MX, H + MY), P(shader=lin((0, 1184), (0, H), ["#a78c7b", "#86695b", "#51403c"] if wet else ["#c9a98f", "#a5836d", "#6d5449"], [0, .35, 1])))
        for i in range(-10, 24):
            xx = i * 118 - 60
            k.drawLine(540 + (xx - 540) * .8, 1184, 540 + (xx - 540) * 1.9, H + MY, P("#000000", .14, 4))
        k.drawLine(-MX, 1184, W + MX, 1184, P(INK, 1, 5))
        oval(k, 600, 1330, 520, 64, "#8d4a5c")
        oval(k, 600, 1330, 450, 50, "#e6cfae")
        oval(k, 600, 1330, 390, 41, "#a4596b")
        k.drawOval(skia.Rect.MakeLTRB(80, 1266, 1120, 1394), P(INK, 1, 5))

    def depan(k):                                                    # frame, bars, curtains
        r = skia.Rect.MakeXYWH(JX, JY, JW, JH)
        k.drawRect(r, P(INK, 1, 32))
        k.drawRect(r, P("#f3e8da", 1, 22))
        bars(k, JX, JY, JW, JH, 7, 11)
        rect(k, JX - 30, JY + JH + 6, JW + 60, 26, "#f3e8da")
        k.drawRect(skia.Rect.MakeXYWH(JX - 30, JY + JH + 6, JW + 60, 26), P(INK, 1, 5))
        for x, sg in ((JX - 46, 1), (JX + JW + 46, -1)):
            q = skia.Path()
            q.moveTo(x - sg * 34, JY - 62)
            q.lineTo(x + sg * 88, JY - 62)
            q.cubicTo(x + sg * 80, JY + 220, x + sg * 14, JY + 330, x + sg * 10, JY + 390)
            q.cubicTo(x + sg * 18, JY + 480, x + sg * 40, JY + 640, x + sg * 44, 1130)
            q.lineTo(x - sg * 34, 1130)
            q.close()
            shape(k, q, "#a8506a", INK, 6)
            for i in range(3):
                k.drawPath(quad((x - sg * (16 - i * 30), JY - 50), (x - sg * (8 - i * 10), JY + 260), (x - sg * 16, JY + 380)), P("#7c3750", .8, 5))
                k.drawPath(quad((x - sg * 16, JY + 400), (x - sg * (10 - i * 12), JY + 560), (x - sg * (18 - i * 20), 1122)), P("#7c3750", .8, 5))
            k.drawLine(x - sg * 36, JY + 392, x + sg * 16, JY + 388, P(INK, 1, 17))
            k.drawLine(x - sg * 36, JY + 392, x + sg * 16, JY + 388, P("#e0b24a", 1, 9))
        k.drawLine(JX - 110, JY - 66, JX + JW + 110, JY - 66, P(INK, 1, 20))
        k.drawLine(JX - 110, JY - 66, JX + JW + 110, JY - 66, P("#e0b24a", 1, 11))

    with cam(c, cx, cy, z):
        bg(c, ("s4_ruang", wet, blur), base, blur=blur)
        if wet:                                                      # rain on the glass
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(JX, JY, JW, JH))
            for i in range(46):
                r = random.Random(i)
                x, sp = JX + r.uniform(0, JW + 50), r.uniform(900, 1300)
                y = JY - 60 + (r.uniform(0, 700) + sp * t) % (JH + 120)
                c.drawLine(x, y, x - 6, y + r.uniform(26, 56), P("#e6f1fb", .5, 3))
            c.restore()
        bg(c, ("s4_ruang_depan", wet, blur), depan, blur=blur)
        if not wet:
            tiga.barlight(c, 120, 1190, 380, 330, 160, 7, "#fff3cf", .30)
        glow(c, 960, 420, 460, "#ffd9a0", .22 * lampu)


def tapak(c, cx, cy, z, t, a=1.0):
    """The building site across the road, wet and grey."""
    with layer(c, cf=HUJAN):
        site(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        for x, y, w in ((180, 1330, 170), (560, 1420, 210), (900, 1310, 140), (760, 1560, 240)):
            oval(c, x, y, w, w * .11, "#b9c9d8", .55)
            oval(c, x - w * .1, y - 2, w * .6, w * .045, "#eef5fa", .6)


# ================================================================= who stands where
MIRA_LENGAN, SOFEA_LENGAN = ("#7d8398", .34), ("#5c9484", .30)


def dinding_pintu(k):
    """The wall round Sofea's door, seen from the front."""
    k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1236), P(shader=lin((0, 0), (0, 1236), ["#d8c6ab", "#b9a488"])))
    bata(k, -MX, 300, 420, 1180, "#b08f74", "#5d4c43", seed=21, miss=.84)
    bata(k, 800, W + MX, 380, 1180, "#b08f74", "#5d4c43", seed=22, miss=.84)
    k.drawRect(skia.Rect.MakeLTRB(-MX, 1236, W + MX, H + MY), P(shader=lin((0, 1236), (0, H), ["#a9a6a0", "#77747a", "#4b4a52"], [0, .4, 1])))
    k.drawLine(-MX, 1236, W + MX, 1236, P(INK, 1, 5))
    for x in (-60, 860):                                             # barred windows on both sides
        rect(k, x, 640, 250, 300, "#5b7086")
        bars(k, x, 640, 250, 300, 5, 8, curls=False)
        k.drawRect(skia.Rect.MakeXYWH(x, 640, 250, 300), P(INK, 1, 26))
        k.drawRect(skia.Rect.MakeXYWH(x, 640, 250, 300), P("#f3e8da", 1, 16))
    shape(k, poly([(270, 520), (810, 520), (770, 440), (310, 440)]), "#8b5b52", INK, 6)
    rect(k, 300, 1262, 480, 40, "#8f8a84")
    k.drawRect(skia.Rect.MakeXYWH(300, 1262, 480, 40), P(INK, 1, 5))


def pintu_depan(c, cx, cy, z, t, buka, orang=None, key="depan"):
    """The green door from the front. buka 0..1; orang(c) draws who stands behind it."""
    x0, x1, y0, y1 = 366, 714, 590, 1264
    with cam(c, cx, cy, z):
        bg(c, "s4_" + key, dinding_pintu)
        r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        c.save()
        c.clipRect(r)
        c.drawRect(r, P(shader=lin((0, y0), (0, y1), ["#3d3348", "#6d5c70", "#584a5a"], [0, .7, 1])))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1180, x1, y1), P("#7d6a60"))
        c.drawLine(x0, 1180, x1, 1180, P(INK, 1, 5))
        glow(c, 640, 700, 260, "#ffd9a0", .35 * buka)
        if orang:
            orang(c)
        a = buka * math.pi / 2 * .93
        w = (x1 - x0) * math.cos(a)
        h = 34 * math.sin(a)
        X = x1 - w
        q = poly([(X, y0 + h * .2 - 2), (x1, y0 - 2), (x1, y1 + 2), (X, y1 - h)])
        shape(c, q, "#2f6a5d", INK, 7, shader=lin((X, 0), (x1, 0), [shade("#37796a", -.25 * buka), shade("#2f6a5d", -.35 * buka)]))
        m = lambda u, v: (lerp(X, x1, u), lerp(lerp(y0 + h * .2, y0, u), lerp(y1 - h, y1, u), v))
        for v0, v1 in ((.06, .42), (.52, .94)):
            g = poly([m(.14, v0), m(.86, v0), m(.86, v1), m(.14, v1)])
            c.drawPath(g, P("#245247"))
            c.drawPath(g, P(INK, 1, 5))
        if buka < .9:
            x, y = m(.07, .47)
            c.drawCircle(x, y, 12, P("#ffd766"))
            c.drawCircle(x, y, 12, P(INK, 1, 5))
        c.restore()
        c.drawRect(r, P(INK, 1, 34))
        c.drawRect(r, P("#245247", 1, 24))


def barang(c, x, y=GY + 22, tutup=True):
    """What they carry, standing on the floor: the bag, and beside it the burnt ribs, closed."""
    c.save()
    c.translate(x + 62, y - 176)
    c.rotate(192)
    rangka(c, 0, 0, .62, 0, 0.0)
    c.restore()
    contact(c, x, .9, y, .3, 80)
    beg(c, x, y - 132, .84)


def ambang(c, t, cam_, m, g, s, tm=0.0, tg=0.0, ts=0.0, buka=1.0, u=.86, luka=0.0, hujan=0.0, bag=True, **k):
    """The doorway with everybody in it: Mira and Shila in the alley, Sofea in her hall. k: turn values mt, gt, st."""
    cx, cy, z = cam_
    pintu(c, cx, cy, z, t, buka, hujan)
    with cam(c, cx, cy, z):
        daun(c, buka)
        if bag:
            barang(c, 196)
        if m:
            m.draw(c, t, tm, **mira(**k.get("mk", {})))
        if g:
            g.draw(c, t, tg, **dict(dict(under=pek(), mid=tiga._kutip) if bag else {}, **k.get("gk", {})))
        if s:
            s.draw(c, t, ts, **sof(u, luka, **k.get("sk", {})))


def di_pintu(em=TERGAMAM, eg=WORRY, es=DINGIN, mx=374, gx=296, sx=694):
    """The three at the door."""
    m = Actor(M, mx, f=1, e=em).hands(-3, -2, F=(18, 116), B=(-34, 104))
    g = Actor(S, gx, f=1, y=GY + 14, e=eg).hands(-3, -2, F=lambda q: Wd(*m.j.hB) if hasattr(m, "j") else (40, 40), B=(22, 34))
    s = Actor(F_, sx, f=-1, e=es).hands(-3, -2, F=(12, 118), B=(6, 120))
    return m, g, s


def payungan(c, t, cx, cy, z, **k):
    """Years ago: Rizal, rich, holds the black umbrella over Sofea."""
    city(c, cx, cy, z, t)
    hold = {}
    with cam(c, cx, cy, z):
        rain(c, t, 1.1, .5, .12, 5, near=False)
        mirror(c, GY + 4, .20, lambda q: couple(q, t, 470, 610, hold={}, **k))
        with layer(c, cf=NIGHT):
            contact(c, 470, SH)
            contact(c, 610, SF)
            couple(c, t, 470, 610, hold=hold, **k)
        umbrella_splash(c, *hold["c"], t)
        rain(c, t, 1.1, .75, .12, 9, clip=[umbrella_mask(*hold["c"])])
        splashes(c, t, 1240, 1500, 40, .5)
        city_glow(c, 1.1)


# ================================================================= the hook
def kenal(c, t, d, A):
    a = "n01"
    td, tr = A.w(a, "Dan") - .16, A.w(a, "rampas") - .20
    if t < td:                                                       # they run
        cx, cy, z = 560 + 236 * t + 14 * t / td, camy(1.55, 1300), 1.55
        tiga.taman(c, cx, cy, z, t, 1.0, False)
        with cam(c, cx, cy, z):
            p = tiga.DuaPayung(400, op=.0).lari(-.6, td + .6, 400 + 236 * (td + 1.2), lean=13)
            p.draw(c, t)
        tiga.taman_depan(c, cx, cy, z, t)
        vignette(c, .48)
        return
    if t < tr:                                                       # a green door, and a face behind it
        u, D = t - td, tr - td
        k = ss(u, .35, 1.35)
        z = lerp(1.40, 2.35, smooth(u / D))
        cx, cy = lerp(540, 524, smooth(u / D)), lerp(camy(1.40, 1300), 900, smooth(u / D))
        s = Actor(F_, 512, f=-1, e=COLD).feel(td + .8, TERGAMAM).feel(td + 2.2, DINGIN).hands(-2, -1, F=(10, 118), B=(6, 120))
        pintu_depan(c, cx, cy, z, t, .02 + .98 * k, lambda q: s.draw(q, t, turn=.62, shadow=0, **sof()))
        glow(c, 540, 800, 520, "#ffd9a0", .16 * k)
        vignette(c, .62)
        return
    u, D = t - tr, d - tr                                            # where she stood the last time
    z = lerp(1.60, 1.80, smooth(u / D))
    memory(c, lambda q: payungan(q, t, 548, lerp(camy(1.6, 1300), 985, smooth(u / D)), z))
    vignette(c, .40)


def pulangan(c, t, d, A):
    a = "n02"
    tc, tm = A.w(a, "dengan") - .16, A.w(a, "muncul") - .1
    if t < tc:                                                       # a man in the rain; he lifts his head
        k = smooth(t / tc)
        cx, cy, z = 540, lerp(camy(1.25, 1300), 940, k), lerp(1.25, 1.85, k)
        tapak(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            rain(c, t, 1.2, .5, .12, 5, near=False)
            glow(c, 540, 900, 420, "#cfe0f2", .35)
            r = Actor(R_, 540, f=-1, e=MALU, wet=1).body(-2, -1, nod=.8).body(tm, tm + .7, nod=0).feel(tm + .1, RINDU).hands(-2, -1, F=(16, 114), B=(12, 116))
            dark = 1 - ss(t, tm, tm + .8)
            with layer(c, cf=RAINY):
                r.draw(c, t, turn=lerp(.95, .60, ss(t, tm, tm + .7)))
            if dark > 0:
                with layer(c, dark * .86, cf=tint(.16, .19, .28, sat=.5)):
                    r.draw(c, t, shadow=0, turn=.95)
            head_wet(c, r.j, t, 3)
            drips_from(c, r.j, t, 4)
            splashes(c, t, 1262, 1420, 30, .55)
        rain(c, t, 1.2, .8, .12, 9)
        vignette(c, .60)
        return
    u, D = t - tc, d - tc                                            # what he holds
    k = smooth(u / D)
    tapak(c, 640, 900, 2.6, t)
    full(c, "#1b2436", .42)
    with cam(c, 540, 900, lerp(1.0, 1.12, k)):
        rain(c, t, 1.0, .45, .12, 5, near=False)
        y = 930 + 5 * math.sin(t * 1.7)
        glow(c, 500, y - 60, 420, "#ffdf9a", .55)
        x, sh = 470, abs(math.sin(t * 1.8))
        bangle(c, x, y - 40, 180, 128, 40, sh, 1, False)
        big_hand(c, (1330, 1500), (x + 168, y - 6), 92, ("#dcd6c6", .34))
        bangle(c, x, y - 40, 180, 128, 40, sh, 1, True)
        for i in range(7):                                           # drops that run off it
            r_ = random.Random(i + 5)
            q = (t * .9 + r_.random()) % 1
            xx = x + r_.uniform(-150, 150)
            c.drawLine(xx, y + 60 + 420 * q * q, xx, y + 84 + 420 * q * q, P("#cfe6fb", .85 * (1 - q), 6))
    sparkle(c, 400, 820, 46 * bump(u, .5, .75, .9, 1.3), 1)
    rain(c, t, 1.1, .7, .12, 9)
    vignette(c, .62)


def title(c, t, d, A):
    k = smooth(t / d)
    z = lerp(1.0, 1.08, k)
    tapak(c, 540, 860, z, t)
    full(c, "#0c1326", .52)
    rain(c, t, 1.0, .4, .12, 5, near=False)
    with cam(c, 540, 700, z):
        glow(c, 540, 600, 560, "#ffd27a", .62)
        bangle(c, 540, 600, 238, 220, 50, .5 + .5 * math.sin(t * 2))
        sparkle(c, 380, 440, 70 * bump(t, .5, .8, 1.1, 1.6), 1)
        with layer(c, cf=tint(.16, .17, .26, sat=.6)):               # seen through it: he stands in the rain, she has the umbrella
            c.save()
            q = skia.Path()
            q.addOval(skia.Rect.MakeLTRB(540 - 214, 600 - 196, 540 + 214, 600 + 196))
            c.clipPath(q, doAntiAlias=True)
            c.translate(540, 760)
            c.scale(.52, .52)
            c.translate(-540, -GY)
            person(c, R_, pose(x=690, y=GY, s=SH, f=-1, nod=.6, aF=(18, 114), aB=(10, 116)), NEUTRAL, t, 2)
            person(c, M, pose(x=410, y=GY, s=SW, f=1, nod=.2, aF=(60, -8), aB=(12, 116)), NEUTRAL, t, 1, held_f=lambda k_, j: umbrella(k_, j.hF[0], j.hF[1], 1.2, -4, "lux"))
            c.restore()
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 820), (0, 1240), [C("#0a0f20", 0), C("#0a0f20", .86)])))
    title_words(c, t, ["SATU", "PAYUNG 4"], "Gelang yang ditebus", y=1320, t0=.10)
    rain(c, t, .7, .45, .12, 9)
    vignette(c, .55)


# ================================================================= what happened before
def semalam(c, t, d, A):
    a = "n03"
    ts, tp = A.w(a, "Semalam") - .16, A.w(a, "Pagi") - .16
    if ts <= t < tp:                                                 # last night
        u, D = t - ts, tp - ts
        k = smooth(u / D)
        cx, cy, z = lerp(560, 548, k), lerp(946, 960, k), lerp(1.22, 1.36, k)

        def api(q):
            tiga.laman(q, cx, cy, z, t, True, .95)
            with cam(q, cx, cy, z):
                b = tiga.dia(862, 1276).hands(-2, -1, F=(20, 104), B=(12, 116)).body(-2, -1, nod=.35)
                tiga.dia_api(q, t, b)
                tiga.bersama_api(q, t + 2, op=.72, k=lerp(.12, .55, k), h=340)
                nama(q, "AZLI", 862, 720, prog(u, .15, .5))
        memory(c, api)
        vignette(c, .42)
    else:
        v = 64
        first = t < ts
        x = 470 + v * t
        if first:
            z = lerp(1.95, 2.05, t / ts)
            cx, cy = x + 4, lerp(925, 920, t / ts)
        else:
            k = smooth(prog(t, tp, d))
            z = lerp(1.18, 1.30, k)
            cx, cy = x - 40 + 30 * k, camy(z, 1300)
        jalan_besar(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            tiga.berpayung(c, t, 470, v, SENYUM_SEDIH if not first else ex(eye=.95, by=.2, ba=.8, mc=-.18, mw=.22, well=.8, blush=.45), ex(eye=1.0, by=.3, ba=.7, mc=-.1, mw=.18, well=.6, blush=.6), gnod=0, mturn=.45)
            if first:
                nama(c, "MIRA", x + 150, 800, prog(t, .55, .9))
            else:
                nama(c, "SHILA", x - 250, 1090, prog(t, A.w(a, "Shila") - .1, A.w(a, "Shila") + .26))
            splashes(c, t, 1262, 1420, 26, .55, 7, x - 420, x + 420)
        rain(c, t, .9, .55, .10, 9)
        vignette(c, .46)
    label(c, "SEBELUM INI", t, .15, 2.4, 210)


jalan_besar = tiga.jalan_besar


# ================================================================= the old gardener shows the way
def di_jalan(c, t, d, A, x=640):
    """Mira and Shila on the main road, looking back to him."""
    m = Actor(M, x, f=-1, e=WORRY).hands(-3, -2, F=(34, -14), B=(-16, 112))
    m.hold("B", lambda k, x_, y: beg(k, x_, y - 4, .84))
    g = Actor(S, x - 92, f=-1, y=GY + 14, e=WORRY).hands(-3, -2, F=(28, 34), B=(24, 40)).body(-3, -2, nod=-.3)
    return m, g


def pasang(c, t, m, g, tm=0.0, tg=0.0, **k):
    def pole(q, j):
        rangka(q, j.hF[0], j.hF[1], 1.22, 5 + 1.2 * math.sin(t * 2.1), .97, t=t)
    m.draw(c, t, tm, held_f=pole, **k)
    g.draw(c, t, tg, under=pek(-1), mid=tiga._kutip)


def jangan(c, t, d, A):
    a = "p01"
    ts, tl = A.s(a), A.w(a, "situ") - .3
    cx, cy, z = push(t, d, (430, 452), (1.42, 1.60), feet=1300, seed=21)
    jalan_besar(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, .6, .4, .10, 5, near=False)
        m, g = di_jalan(c, t, d, A)
        p = Actor("tukang_kebun", 60, f=1, e=ex(eye=1.05, by=.3, ba=.7, mc=-.2, mw=.24, mo=.1, sweat=1)).walk(-.5, ts - .02, 330, swing=30).body(-.6, -.4, lean=9).body(ts - .1, ts + .3, lean=4)
        p.hands(ts + .05, ts + .5, F=(74, 34)).hands(tl - .1, tl + .35, F=(118, -34)).body(tl, tl + .3, nod=-.2)
        m.feel(tl + .2, FEAR)
        pasang(c, t, m, g)
        p.draw(c, t, A.talk(a, t))
        splashes(c, t, 1262, 1420, 26, .55, 7, cx - 420, cx + 420)
    rain(c, t, .9, .55, .10, 9)
    vignette(c, .46)


def hujung(c, t, d, A):
    a = "p02"
    tc = A.w(a, "Perempuan") - .16
    if t < tc:
        cx, cy, z = push(t, tc, (392, 398), (1.95, 2.10), feet=1360, seed=22)
        jalan_besar(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            m, g = di_jalan(c, t, d, A, 560)
            p = Actor("tukang_kebun", 330, f=1, e=ex(eye=.95, by=.2, ba=.75, mc=-.1, mw=.24, blush=.3)).hands(-2, -1, F=(74, 34))
            th = A.w(a, "hujung")
            p.rest(th - .75, th - .35).turn(th - .45, -1).hands(th - .10, th + .35, F=(116, -20))
            pasang(c, t, m, g)
            p.draw(c, t, A.talk(a, t))
        rain(c, t, .9, .55, .10, 9)
        vignette(c, .48)
        return
    u, D = t - tc, d - tc                                            # the house he means
    k = smooth(u / D)
    lorong_dalam(c, 540, lerp(1010, 950, k), lerp(1.05, 1.75, k), t)
    dust(c, t, 16, .3)
    vignette(c, .58)


# ================================================================= the alley
def penat(c, t, d, A):
    a = "a01"
    ts = A.s(a)
    x1 = 610
    cx, cy, z = push(t, d, (500, 556), (1.50, 1.64), feet=1300, seed=23)
    lorong(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        m = Actor(M, 420, f=1, e=WORRY).hands(-3, -2, F=(16, 114), B=(-46, 96)).walk(-.4, ts + .12, x1, swing=0).hold("F", lambda k, x, y: beg(k, x, y - 4, .84))
        g = Actor(S, 320, f=1, y=GY + 14, e=TIRED).hands(-3, -2, F=lambda q: Wd(*m.j.hB), B=(22, 34)).walk(-.4, ts + .10, x1 - 100, swing=0)
        g.feel(ts, ex(eye=.8, lid=.3, ba=.9, mc=-.35, mw=.2, well=.6, blush=.8, ly=-.4)).body(ts + .1, ts + .6, hip=.90, lean=7, nod=-.4)
        lk = ss(t, ts + .35, ts + .75)
        m.feel(ts + .5, ex(eye=.9, by=.1, ba=.95, mc=-.1, mw=.24, well=.8, blush=.4, ly=.5))
        m.draw(c, t, turn=lerp(1, -.55, lk), nod=.45 * lk, under=lambda k, j: rangka(k, j.sh[0] - 20, j.sh[1] + 60, .86, -152, 0.0), **mira())
        g.draw(c, t, A.talk(a, t), under=pek(), mid=tiga._kutip)
    vignette(c, .44)


def dukung(c, t, d, A):
    a = "i01"
    tc = A.w(a, "Ibu") - .16
    if t < tc:                                                       # she kneels down to her
        cx, cy, z = push(t, tc, 546, (1.95, 2.05), feet=1330, seed=24)
        lorong(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            m = Actor(M, 640, f=-1, e=LEMBUT).body(-.4, .5, hip=.60, lean=14, nod=.15).hands(-2, -1, F=(40, 80), B=(20, 100)).hands(.2, .7, F=Wd(516, 1050))
            g = Actor(S, 470, f=1, y=GY + 14, e=ex(eye=.85, lid=.3, ba=.9, mc=-.3, mw=.2, well=.6, blush=.8)).hands(-2, -1, B=(22, 34))
            barang(c, 850)
            g.draw(c, t, under=pek(), mid=tiga._kutip)
            m.draw(c, t, A.talk(a, t))
        vignette(c, .46)
        return
    u, D = t - tc, d - tc                                            # and carries her
    v = 74
    x = 420 + v * u
    cx, cy, z = lerp(520, 590, u / D), camy(1.62, 1300), lerp(1.62, 1.70, u / D)
    lorong(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        mendukung(c, t, x, v * u, A.talk(a, t), 0)
    vignette(c, .46)


def mendukung(c, t, x, gone, tm=0.0, tg=0.0, em=None, eg=None):
    """Mira carries Shila on her back, the bag on her far arm."""
    p = walking(gone / SW, 0, step=48)
    p.update(x=x, y=GY, s=SW, f=1, lean=13, nod=-.1, aF=(-22, 88), bF=-1, aB=(34, 92))
    em = em or ex(eye=.9, by=.15, ba=.75, mc=.15, mw=.24, well=.5, blush=.55, sweat=1)
    eg = eg or ex(happy=-.9, ba=.3, mc=.2, mw=.2, blush=.8)

    def kid(q, j):
        s = SG * 1.42
        k = pose(x=j.sh[0] - 50, y=j.sh[1] + 98 + (LEG + 6) * s, s=s, f=1, lean=12, nod=.35, tilt=6, breathe=.6, lF=(52, -44), lB=(44, -48), aF=Wd(j.sh[0] + 26, j.sh[1] + 26), aB=Wd(j.sh[0] + 34, j.sh[1] + 20))
        kid.j = person(q, S, k, eg, t, 3, talk=tg, under=pek())

    def top(q, j):                                                   # her arm round Mira's neck, Mira's arm under her knee
        k = kid.j
        arm(q, k.sF, k.eF, k.hF, k.s, LOOKS[S], True)
        arm(q, j.sF, j.eF, j.hF, j.s, LOOKS[M], True)
        tiga.lebam(q, j, 1)
    contact(c, x, SW)
    person(c, M, p, em, t, 1, talk=tm, under=kid, over=top, held_b=lambda q, j: (rangka(q, j.hB[0] + 20, j.hB[1] + 30, .80, 24, 0), beg(q, j.hB[0], j.hB[1] - 4, .84)))


# ================================================================= the green door
def ketuk(c, t, d, A):
    a = "n04"
    tm = A.w(a, "Tangan") - .1
    k = smooth(t / d)
    with cam(c, 540, 900, lerp(1.0, 1.10, k)):
        def kayu(q):
            q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, 0), ["#285c50", "#37796a", "#2a6054"])))
            for y0, y1 in ((-300, 520), (700, 2300)):
                r = skia.Rect.MakeLTRB(120, y0, 960, y1)
                q.drawRect(r, P("#245247"))
                q.drawRect(r, P(INK, 1, 12))
                q.drawRect(skia.Rect.MakeLTRB(150, y0 + 30, 930, y1 - 30), P("#2f6a5d"))
                q.drawRect(skia.Rect.MakeLTRB(150, y0 + 30, 930, y1 - 30), P(INK, .7, 6))
            for i in range(24):
                r_ = random.Random(i)
                x, y = r_.uniform(-60, W), r_.uniform(0, H)
                q.drawPath(quad((x, y), (x + 8, y + 70), (x - 4, y + 160)), P("#1c4238", .5, 5))
            q.drawCircle(980, 620, 44, P("#ffd766"))
            q.drawCircle(980, 620, 44, P(INK, 1, 12))
        bg(c, "s4_kayu", kayu)
        hit = max(bump(t, t0 - .10, t0, t0 + .02, t0 + .14) for t0 in (.62, .96, 1.30))
        shake = ss(t, tm - .2, tm + .3)
        x = lerp(470, 575, hit) - 60 * shake + 9 * math.sin(t * 34) * shake
        y = 800 + 10 * hit + 70 * shake + 6 * math.sin(t * 41 + 1) * shake
        for t0 in (.62, .96, 1.30):
            q = prog(t, t0, t0 + .3)
            if 0 < q < 1:
                for i in range(5):
                    an = -.9 + i * .45
                    c.drawLine(640 + math.cos(an) * (40 + 90 * q), 800 + math.sin(an) * (40 + 90 * q), 640 + math.cos(an) * (70 + 120 * q), 800 + math.sin(an) * (70 + 120 * q), P("#fff3d0", 1 - q, 9))
        c.drawCircle(x + 40, y + 60, 130, P("#0e241e", .35, blur=30))
        lengan(c, (-260, 1560), (x, y), 104, MIRA_LENGAN, 1.0)
    vignette(c, .60)


def buka(c, t, d, A):
    a = "n05"
    tk, tm = A.w(a, "aku", n=1) - .1, A.w(a, "Muka", n=2) - .16
    if t < tm:
        k = ss(t, .5, 1.7)
        go = smooth(prog(t, 1.2, tm))
        z = lerp(1.62, 1.86, go)
        cx, cy = lerp(400, 556, go), lerp(camy(1.62, 1300), 1000, go)
        m, g, s = di_pintu(FEAR, FEAR, TERGAMAM)
        m.feel(tk - .1, TERGAMAM).hands(-3, -2, F=(70, 10)).rest(.5, 1.0)
        s.feel(tk + .7, DINGIN)
        ambang(c, t, (cx, cy, z), m, g, s, buka=k)
        r = 1 - ss(t, .55, 1.6)                                      # behind the closed door it is dark
        if r > 0:
            with cam(c, cx, cy, z):
                c.drawRect(skia.Rect.MakeLTRB(560, -400, 1500, 2300), P("#120f18", .94 * r))
        vignette(c, .50)
        return
    u, D = t - tm, d - tm
    k = smooth(u / D)
    z = lerp(1.75, 2.05, k)
    memory(c, lambda q: payungan(q, t, lerp(600, 566, k), lerp(980, 940, k), z))
    vignette(c, .42)


def kau(c, t, d, A):
    a = "s01"
    cx, cy, z = face_push(t, d, 664, 1.13, (2.35, 2.5), 850, seed=25)
    m, g, s = di_pintu()
    s.feel(A.e(a) + .1, DINGIN).body(A.e(a), A.e(a) + .4, nod=-.15)
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t))
    vignette(c, .52)


def awak(c, t, d, A):
    a = "i02"
    tr = A.w(a, "Rizal")
    cx, cy, z = face_push(t, d, 396, 1.10, (2.45, 2.75), 850, seed=26)
    m, g, s = di_pintu()
    m.feel(tr - .1, HURT)
    ambang(c, t, (cx, cy, z), m, g, s, tm=A.talk(a, t))
    vignette(c, .54)


def sofea(c, t, d, A):
    a = "n06"
    t1, t2 = A.w(a, "Dia") - .16, A.w(a, "Sofea") - .30
    if t < t1:                                                       # he, when they were poor
        memory(c, lambda q: satu.share(q, t + .4, 9.0, Then(Dia=99)))
        nama(c, "RIZAL", 330, 540, prog(t, .10, .45))
    else:
        u, D = t - t1, d - t1
        k = smooth(u / D)
        z = lerp(1.45, 1.98, k)
        memory(c, lambda q: payungan(q, t, lerp(500, 560, k), lerp(camy(1.45, 1300), 940, k), z, eh=ex(happy=1, mc=.8, mw=.34, blush=.4)))
        nama(c, "SOFEA", 760, 1130, prog(t, t2 + .2, t2 + .55))
    vignette(c, .42)


def susah(c, t, d, A):
    a = "s02"
    tz = A.w(a, "Azli")
    cx, cy, z = push(t, d, (548, 560), (1.66, 1.80), feet=1310, seed=27)
    m, g, s = di_pintu(HURT, WORRY, DINGIN)
    s.hands(.1, .5, F=(58, 60)).hands(tz - .5, tz - .1, F=(16, 114)).feel(tz - .1, CEMAS).body(tz - .1, tz + .3, lean=8)
    m.feel(tz + .5, TERGAMAM)
    look = bump(t, tz - .2, tz + .1, tz + .9, tz + 1.3)
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t), sk=dict(turn=lerp(.95, .25, look)))
    vignette(c, .48)


def kenalkah(c, t, d, A):
    a = "i03"
    cx, cy, z = push(t, d, (400, 410), (2.05, 2.2), feet=1395, seed=28)
    m, g, s = di_pintu(TERGAMAM, WORRY, DINGIN)
    m.body(.1, .5, lean=5)
    ambang(c, t, (cx, cy, z), m, g, s, tm=A.talk(a, t))
    vignette(c, .50)


def pertama(c, t, d, A):
    a = "s03"
    ti = A.w(a, "Isteri", n=2)
    cx, cy, z = face_push(t, d, 670, 1.13, (2.5, 2.9), 850, seed=29)
    m, g, s = di_pintu(TERGAMAM, WORRY, DINGIN)
    s.feel(ti - .1, ex(eye=.72, lid=.1, ba=.35, mc=-.32, mw=.24, well=.5, ly=.3)).body(ti, ti + .5, nod=.2)
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t))
    vignette(c, .56)


def madu(c, t, d, A):
    """Two women under one golden umbrella; the man who holds it has no face."""
    a = "n07"
    tr = A.w(a, "rupanya") - .1
    cx, cy, z = push(t, d, 540, (1.34, 1.52), feet=1310, seed=30)
    k = ss(t, tr, tr + .6)
    with cam(c, cx, cy, z):
        stage(c, [(330, "#ff9fb0", 1.0, 200), (540, "#ffcf6a", .55 * k, 200), (750, "#7fd8b8", 1.0, 200)])
        m = Actor(M, 330, f=1, e=HURT).feel(tr + .3, TERGAMAM)
        s = Actor(F_, 750, f=-1, e=DINGIN).feel(tr + .5, ex(eye=.75, lid=.2, ba=.6, mc=-.3, mw=.24, well=.5, ly=.4)).body(tr + .5, tr + 1, nod=.3)
        if k > 0:
            with layer(c, k, cf=tint(.13, .11, .17, sat=.4)):
                Actor("bos_nikah", 540, f=1, e=NEUTRAL, y=GY - 14).hands(-2, -1, F=(26, -30), B=(10, 116)).draw(c, t, turn=.1)
            with layer(c, k):
                payung(c, 566, GY - 14 - 372, 1.35, 0)
        m.draw(c, t, **mira())
        s.draw(c, t, **sof())
        dust(c, t, 22, .4)
    vignette(c, .60)


def tinggalkan(c, t, d, A):
    a = "i04"
    tz = A.w(a, "Azli")
    cx, cy, z = push(t, d, (486, 470), (1.85, 2.0), feet=1350, seed=31)
    m, g, s = di_pintu(ex(eye=.92, lid=-.2, ba=.35, mc=-.4, mw=.26, well=.9, blush=.4), WORRY, DINGIN)
    m.body(.1, .5, lean=6).hands(tz - .5, tz - .05, F=(70, 48)).hands(tz + .7, tz + 1.2, F=(18, 114))
    s.feel(tz + .3, ex(eye=.8, lid=.1, lx=.9, ba=.2, mc=-.3, mw=.24, blush=.1))
    ambang(c, t, (cx, cy, z), m, g, s, tm=A.talk(a, t))
    vignette(c, .50)


NAIK = Wd(584, 852)                                                  # her hand on the wall beside the door: the gold slides back


def turun(t, t0):
    """How far down the arm the bangles hang: .86 at the wrist, .42 when they have slid back."""
    return lerp(.86, .40, ss(t, t0, t0 + .5))


def pergilah(c, t, d, A):
    a = "s04"
    tp = A.w(a, "Pergilah") - .25
    cx, cy, z = push(t, d, (590, 600), (1.78, 1.92), feet=1330, seed=32)
    m, g, s = di_pintu(HURT, WORRY, DINGIN, sx=712)
    s.hands(tp, tp + .45, F=NAIK).feel(tp + .7, CEMAS).body(tp, tp + .4, lean=3)
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t), u=turun(t, tp + .3), luka=ss(t, tp + .3, tp + .6))
    vignette(c, .50)


def biru(c, t, d, A):
    a = "a02"
    tt = A.w(a, "tangan", n=1) - .2
    ti = A.w(a, "Sama") - .2
    k = smooth(t / d)
    z = lerp(1.95, 2.12, k)
    cx, cy = lerp(430, 446, k), lerp(1010, 985, k)
    m, g, s = di_pintu(HURT, WORRY, CEMAS, mx=318, gx=440, sx=696)
    s.hands(-2, -1, F=NAIK)
    g.hands(-1.5, -1, F=(24, 60), B=(28, 40)).hands(tt, tt + .45, F=(118, -30)).body(tt - .2, tt + .3, nod=-.55).feel(tt, ex(eye=1.1, by=.4, ba=.95, mc=-.2, mw=.18, well=.6, blush=.6, ly=-.5))
    m.feel(tt + .7, TERGAMAM).body(ti, ti + .5, nod=.3).hands(ti, ti + .5, F=(44, 74))
    ambang(c, t, (cx, cy, z), m, g, s, tg=A.talk(a, t), u=.40, luka=1.0)
    vignette(c, .48)


def lebam(c, t, d, A):
    """The gold slides away from what it covered; and Mira lays her own wrist beside it."""
    a = "n08"
    t1, t2 = A.w(a, "ada") - .15, A.w(a, "tempat") - .35
    k = smooth(t / d)
    with cam(c, 540, 900, lerp(1.0, 1.12, k)):
        def base(q):
            q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, H), ["#8d7a8b", "#6b5a70", "#4a3f52"])))
        bg(c, "s4_dekat", base)
        glow(c, 420, 820, 620, "#ffe2b8", .35)
        gold = ss(t, t1 - .9, t1 + .1)
        y = lerp(820, 640, ss(t, t2 - .2, t2 + .4))
        lengan(c, (1420, y + 470), (440, y), 96, SOFEA_LENGAN, ss(t, t1 - .7, t1), gold)
        q = ss(t, t2, t2 + .7)
        if q > 0:
            lengan(c, (lerp(-900, -340, q), 1520), (lerp(-140, 560, q), lerp(1360, 1050, q)), 96, MIRA_LENGAN, 1.0)
        sparkle(c, 640, 760, 44 * bump(t, .3, .6, .9, 1.4), 1)
    vignette(c, .60)


def masuklah(c, t, d, A):
    a = "s05"
    ts = A.s(a)
    cx, cy, z = push(t, d, (556, 580), (1.60, 1.72), feet=1305, seed=33)
    m, g, s = di_pintu(LEMBUT, WORRY, CEMAS, mx=360, sx=712)
    s.hands(-2, -1, F=NAIK).rest(.1, .6).feel(.2, MALU).body(.2, .6, nod=.4).body(ts - .1, ts + .2, nod=-.05).feel(ts - .1, CEMAS)
    te = A.e(a)
    s.walk(te - .25, te + .7, 812, turn=False).hands(ts, ts + .4, F=(56, 58))
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t), u=lerp(.40, .86, ss(t, .2, .6)), luka=1 - ss(t, .2, .55))
    vignette(c, .48)


# ================================================================= her house: pretty, and barred
KX, SX = 474, 742                                                    # where they sit


def di_sofa(em=SAD, es=SAD, kaki=True):
    """Mira and Sofea on the sofa."""
    m = Actor(M, KX, f=1, e=em).sit(-9, -8).hands(-9, -8, F=(50, 80), B=(44, 84))
    s = Actor(F_, SX, f=-1, e=es).sit(-9, -8).hands(-9, -8, F=(50, 80), B=(42, 84))
    return m, s


def duduk(c, t, cam_, m, s, tm=0.0, ts=0.0, u=.86, luka=0.0, anak=True, blur=0, hujan=0.0, mk=None, sk=None, over=None):
    cx, cy, z = cam_
    ruang(c, cx, cy, z, t, hujan, blur)
    with cam(c, cx, cy, z):
        sofa(c, 608, GY - 98, 520, "#c98a96")
        if anak:
            barang(c, 262, GY + 4)
            g = Actor(S, 356, f=1, y=GY + 14, e=SOFT).hands(-9, -8, F=(28, 34), B=(24, 40))
            g.draw(c, t, turn=.5, mid=tiga._kutip)
            k = Actor(Z, 846, f=-1, y=GY + 16, e=WORRY).hands(-9, -8, F=(50, 10), B=(50, 16))
            k.draw(c, t)
        m.draw(c, t, tm, **mira(**(mk or {})))
        s.draw(c, t, ts, **sof(u, luka, **(sk or {})))
        if over:
            over(c)


def jeriji(c, t, d, A):
    a = "n09"
    t1, t2, t3 = A.w(a, "Tapi") - .14, A.w(a, "dan", n=1) - .14, A.w(a, "Anak", n=1) - .1
    if t < t1:                                                       # pretty
        k = smooth(t / t1)
        cx, cy, z = lerp(800, 640, k), lerp(900, 930, k), lerp(1.12, 1.18, k)
        ruang(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            sofa(c, 860, GY - 98, 420, "#c98a96")
            m = Actor(M, 360, f=1, e=ex(eye=1.05, by=.35, ba=.5, mc=-.1, mw=.2, blush=.4)).hands(-3, -2, F=(18, 116), B=(-46, 96)).walk(-.5, t1 - .3, 520, swing=0).hold("F", lambda q, x, y: beg(q, x, y - 4, .84))
            g = Actor(S, 262, f=1, y=GY + 14, e=SHOCK).hands(-3, -2, F=lambda q: Wd(*m.j.hB), B=(22, 34)).walk(-.48, t1 - .28, 422, swing=0)
            g.feel(.1, ex(eye=1.15, by=.5, ba=.2, mc=.3, mw=.2, mo=.15, blush=.6))
            m.draw(c, t, **mira())
            g.draw(c, t, under=pek(), mid=tiga._kutip, nod=-.3)
        dust(c, t, 22, .4)
        vignette(c, .42)
        return
    if t < t2:                                                       # and barred
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        cx, cy, z = lerp(318, 300, k), lerp(800, 760, k), lerp(1.72, 2.05, k)
        ruang(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            Actor(M, 400, f=-1, e=ex(eye=1.05, by=.3, ba=.75, mc=-.25, mw=.2, blush=.3)).draw(c, t, turn=.7, nod=-.2)
        vignette(c, .55)
        return
    u, D = t - t2, d - t2                                            # a small boy at her knee
    k = smooth(u / D)
    cx, cy, z = lerp(620, 640, k), lerp(camy(1.75, 1300), 1010, k), lerp(1.75, 2.10, k)
    ruang(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        s = Actor(F_, 600, f=1, e=ex(eye=.9, lid=.1, ba=.5, mc=-.15, mw=.24, ly=.5, lx=.4, blush=.2)).body(-2, -1, nod=.35).hands(-2, -1, F=(20, 114), B=(4, 118))
        s.hands(t3 - t2 - .5, t3 - t2 + .1, F=(48, 92)).feel(t3 - t2, ex(eye=.9, lid=.1, ba=.7, mc=.1, mw=.24, ly=.6, lx=.4, well=.7, blush=.3)).body(t3 - t2 - .5, t3 - t2, lean=9, nod=.6)
        b = Actor(Z, 668, f=-1, y=GY + 12, e=WORRY).hands(-2, -1, F=Wd(612, 1128), B=Wd(624, 1140)).body(-2, -1, lean=6, nod=-.2)
        b.feel(t3 - t2 + .4, ex(eye=1.1, by=.3, ba=.6, mc=-.05, mw=.18, blush=.6, ly=-.4))
        s.draw(c, u + 0, turn=.75, **sof())
        b.draw(c, u, turn=.8)
    vignette(c, .46)


def kenapa(c, t, d, A):
    a = "i05"
    cx, cy, z = push(t, d, (600, 588), (1.46, 1.58), feet=1310, seed=34)
    m, s = di_sofa(LEMBUT, ex(eye=.85, lid=.25, ly=.5, ba=.6, mc=-.25, mw=.23, blush=.2))
    m.body(.1, .5, lean=6)
    s.body(-2, -1, nod=.4)
    duduk(c, t, (cx, cy, z), m, s, tm=A.talk(a, t))
    vignette(c, .44)


def surat(c, t, u, D, tn):
    """What she signed: a house, a car, gold ... then a dark hand takes the sheet away."""
    k = smooth(u / D)
    with cam(c, 540, 900, lerp(1.0, 1.08, k)):
        def meja(q):
            q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, H), ["#7a4d3b", "#5d3a2e", "#442a24"])))
            for i in range(9):
                q.drawPath(quad((-MX, 80 + i * 240), (540, 40 + i * 240 + 30 * (i % 3)), (W + MX, 100 + i * 240)), P("#3a231d", .5, 7))
        bg(c, "s4_meja", meja)
        glow(c, 420, 640, 700, "#ffdca0", .35)
        take = ss(u, tn + .1, tn + 1.5)
        c.save()
        c.translate(1250 * take * take, -260 * take)
        c.rotate(-4 + 10 * take, 540, 860)
        c.drawRect(skia.Rect.MakeXYWH(214, 414, 680, 900), P("#000000", .35, blur=22))
        rect(c, 200, 390, 680, 900, "#fffaf0", r=10)
        c.drawRoundRect(skia.Rect.MakeXYWH(200, 390, 680, 900), 10, 10, P(INK, 1, 8))
        rect(c, 330, 440, 420, 22, "#6c6478", r=8)
        for i, fn in enumerate((ico_house, ico_car, ico_gold)):
            bubble_pic(c, 330 + i * 210, 610, 88, prog(u, -.2 + i * .22, .15 + i * .22), fn)
        for i in range(6):
            rect(c, 270, 770 + i * 46, (540, 500, 540, 460, 540, 300)[i], 12, "#b9b2c0", r=6)
        c.drawLine(480, 1200, 820, 1200, P("#6c6478", 1, 5))
        sg = clamp(prog(u, .35, tn - .25))
        pts = [(500, 1176), (530, 1110), (560, 1190), (590, 1120), (600, 1186), (640, 1150), (660, 1190), (700, 1130), (716, 1184), (760, 1160), (800, 1172)]
        q = spline(pts)
        ms = skia.PathMeasure(q, False)
        dst = skia.Path()
        ms.getSegment(0, ms.getLength() * sg, dst, True)
        c.drawPath(dst, P("#2c3d8f", 1, 8))
        c.restore()
        if u < tn + .35:                                             # her hand with the pen
            back = ss(u, tn - .25, tn + .3)
            p = seg((500, 1176), (800, 1172), sg)
            px, py = p[0] + 380 * back, p[1] + 22 * math.sin(u * 22) * (0 < sg < 1) + 260 * back
            c.drawLine(px - 2, py, px + 84, py - 118, P(INK, 1, 26))
            c.drawLine(px + 8, py - 14, px + 84, py - 118, P("#e0b24a", 1, 13))
            lengan(c, (px + 700, py + 560), (px + 70, py - 6), 74, SOFEA_LENGAN, 0, 0)
        if u > tn - .3:                                              # his
            x = lerp(1500, 900, ss(u, tn - .3, tn + .06)) + 1250 * take * take
            big_hand(c, (x + 760, 500 - 260 * take), (x, 700 - 260 * take), 92, ("#262936", .72))
    vignette(c, .60)


def harta(c, t, d, A):
    a = "s06"
    t1, tn = A.w(a, "Masa") - .14, A.w(a, "atas") - .1
    if t < t1:
        cx, cy, z = face_push(t, t1, 720, 1.13, (2.2, 2.32), 900, seed=35)
        cy += 86
        m, s = di_sofa(LEMBUT, ex(eye=.85, lid=.3, ly=.4, ba=.7, mc=-.3, mw=.23, blush=.2, well=.4))
        s.body(-2, -1, nod=.25)
        duduk(c, t, (cx, cy, z), m, s, ts=A.talk(a, t))
        vignette(c, .52)
        return
    memory(c, lambda q: surat(q, t, t - t1, d - t1, tn - t1))


def menara(c, x, y, k, s=1.0, a=1.0):
    """Rizal's company as a tower; k 0..1: half of its lights go out, 1..2: it sinks into dust."""
    fall = ss(k, 1, 2)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-600, -900, 1700, y))
    c.translate(x, y + 620 * fall * fall * s)
    c.rotate(7 * fall)
    c.scale(s, s)
    for sg, col in ((-1, "#46598a"), (1, "#5a6ea3")):
        gone = ss(k, .1, .9) if sg > 0 else 0
        r = skia.Rect.MakeLTRB(min(0, sg * 130), -560, max(0, sg * 130), 0)
        c.drawRect(r, P(shader=lin((0, -560), (0, 0), [mixc(col, "#2a2e3f", gone), mixc(shade(col, -.3), "#1e212e", gone)])))
        for i in range(9):
            for q in range(2):
                on = 1 if (gone * 9 < 9 - i or gone == 0) and sg > 0 and gone < 1 else (0 if sg > 0 else 1)
                if fall > .1:
                    on = 0
                rect(c, sg * (36 + 48 * q) - 14, -528 + i * 56, 28, 32, "#ffe2a0" if on else "#1a1d2a", r=3)
        c.drawRect(r, P(INK, 1, 7))
    rect(c, -74, -626, 148, 66, "#1b2030", r=8)
    c.drawRoundRect(skia.Rect.MakeXYWH(-74, -626, 148, 66), 8, 8, P(INK, 1, 6))
    text(c, "SYARIKAT", 0, -583, font("Poppins-Bold", 25), "#ffd766", 1 - .7 * fall)
    c.restore()


def debu(c, x, y, u, s=1.0, col="#b4aebf"):
    """The dust of a falling tower, u seconds after it began: small clouds rise at its foot, grow, roll outwards and thin out."""
    r_ = random.Random(11)
    for i in range(40):
        born, sg = i / 40 * 1.6, -1 if i % 2 else 1
        x0, far, up, big = r_.uniform(0, 130), r_.uniform(0, 210), r_.uniform(10, 150), r_.uniform(46, 100)
        q = (u - born) / r_.uniform(1.5, 2.3)
        if not 0 < q < 1:
            continue
        o = 1 - (1 - q) ** 2.2
        a = ss(q, 0, .22) * (1 - ss(q, .45, 1))
        c.drawCircle(x + sg * (x0 + far * o) * s, y - (up * o + .3 * big * o) * s, big * (.25 + .75 * o) * s, P(mixc(col, "#d8d2dc", (i % 4) / 4), .62 * a))


def separuh(c, t, d, A):
    a = "s07"
    t1, t2 = A.w(a, "Bila") - .14, A.w(a, "Syarikat", n=2) - .14

    def scene(q):
        k = smooth(t / d)
        cx, cy, z = lerp(540, 556, k), lerp(980, 990, k), lerp(1.20, 1.32, k)
        with cam(q, cx, cy, z, par=.4):
            bg(q, "s4_malam", lambda k_: (sky(k_, ["#1f2a4a", "#3c4a78", "#8a7a94"], [0, .6, 1], y1=1250), skyline(k_, 1210, 7, "#28345a", 1.0, 160, 380, wa=.4)))
        with cam(q, cx, cy, z):
            menara(q, 700, 1200, ss(t, t1 + .2, t2 - .1) + 1.0 * prog(t, t2 + .1, t2 + 2.1), 1.16)
            rect(q, -900, 1196, 3000, 1200, "#3a4058")
            q.drawLine(-900, 1196, 2100, 1196, P(INK, 1, 6))
            debu(q, 700, 1206, t - t2 - .15, 1.16)
            r = Actor("hub_rich", 330, f=1, e=CHARM).hands(-2, -1, F=(20, 112)).hands(.4, .9, F=(84, 36)).hands(1.5, 2.0, F=(14, 116))
            r.feel(t1 + .7, WORRY).feel(t2 + .3, SHOCK).body(t2 + .4, t2 + .9, hip=.86, nod=-.3)
            s = Actor("woman", 548, f=-1, e=SMILE).hands(-2, -1, F=(16, 114)).hands(.8, 1.3, F=(84, 44)).hands(1.5, 2.0, F=(30, 54))
            s.turn(t1 - .1, 1).walk(t1 + .25, t1 + 4.4, 1560).feel(t1, COLD)
            r.draw(q, t)
            s.draw(q, t)
            if t < t1 + .06:
                k_ = ss(t, 1.15, 1.45)
                x, y = (lerp(p, w, k_) for p, w in zip(r.j.hF, s.j.hF))
                letter(q, x + 8, y - 16, .52, -6)
        vignette(q, .5)
    memory(c, scene)


def bermula(c, t, d, A):
    memory(c, lambda q: satu.pawn(q, t * .92, d))
    vignette(c, .3)


def balasan(c, t, d, A):
    a = "s08"
    tm = A.w(a, "Mungkin")
    cx, cy, z = face_push(t, d, 716, 1.13, (2.35, 2.6), 880, seed=36)
    cy += 86
    m, s = di_sofa(LEMBUT, ex(eye=.85, lid=.3, ly=.4, ba=.8, mc=-.35, mw=.23, blush=.25, well=.8))
    s.feel(tm - .2, CRY).body(tm - .2, tm + .3, nod=.45).hands(tm - .5, tm, F=(40, 52))
    duduk(c, t, (cx, cy, z), m, s, ts=A.talk(a, t))
    vignette(c, .58)


def layak(c, t, d, A):
    a = "i06"
    tw = A.w(a, "Awak")
    cx, cy, z = push(t, d, (606, 606), (1.80, 1.98), feet=1360, seed=37)
    m, s = di_sofa(ex(eye=.95, by=.05, ba=.45, mc=-.1, mw=.24, well=.8, blush=.45), CRY)
    s.body(-2, -1, nod=.45).hands(-2, -1, F=Wd(628, 1080))
    m.hands(.15, .75, F=Wd(612, 1072)).body(.1, .7, lean=13)
    s.feel(tw - .2, TERGAMAM).body(tw - .3, tw + .1, nod=0)
    duduk(c, t, (cx, cy, z), m, s, tm=A.talk(a, t), u=.42, luka=1.0)
    vignette(c, .46)


def marahkah(c, t, d, A):
    a = "s09"
    cx, cy, z = face_push(t, d, 712, 1.13, (2.55, 2.75), 890, seed=38)
    cy += 86
    m, s = di_sofa(LEMBUT, ex(eye=1.0, by=.3, ba=1.0, mc=-.25, mw=.2, well=1, tear=.8, blush=.5))
    s.hands(-2, -1, F=Wd(628, 1080))
    m.hands(-2, -1, F=Wd(612, 1072)).body(-2, -1, lean=13)
    duduk(c, t, (cx, cy, z), m, s, ts=A.talk(a, t), u=.42, luka=1.0)
    vignette(c, .56)


def warna(c, t, d, A):
    a = "i07"
    t1 = A.w(a, "Tapi") - .14
    if t < t1:
        cx, cy, z = face_push(t, t1, 512, 1.10, (2.45, 2.55), 890, seed=39)
        cy += 86
        m, s = di_sofa(ex(eye=.95, ba=.4, mc=-.25, mw=.24, well=1, tear=.5, blush=.45), SEBAK)
        s.hands(-2, -1, F=Wd(628, 1080))
        m.hands(-2, -1, F=Wd(612, 1072)).body(-2, -1, lean=13)
        duduk(c, t, (cx, cy, z), m, s, tm=A.talk(a, t), u=.42, luka=1.0)
        vignette(c, .54)
        return
    u, D = t - t1, d - t1                                            # two wrists, one colour
    k = smooth(u / D)
    with cam(c, 540, 860, lerp(1.04, 1.18, k)):
        bg(c, "s4_dekat2", lambda q: q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (0, H), ["#c79aa2", "#9a7484", "#584659"]))))
        glow(c, 540, 820, 700, "#ffe2c0", .45)
        q = ss(u, -.2, .5)
        lengan(c, (1500, 1300), (lerp(690, 600, q), 830), 96, SOFEA_LENGAN, 1.0, 1.0)
        lengan(c, (-420, 1300), (lerp(390, 480, q), 852), 96, MIRA_LENGAN, 1.0)
        for i in range(3):                                           # fingers that close
            y = 800 + i * 40
            c.drawPath(quad((500, y + 10), (580, y - 14), (650, y + 6)), P(INK, q, 46))
            c.drawPath(quad((500, y + 10), (580, y - 14), (650, y + 6)), P(SKIN, q, 26))
    dust(c, t, 18, .35)
    vignette(c, .52)


# ================================================================= the afternoon
def tingkap(c, t, d, A):
    a = "n11"
    ts = A.w(a, "Shila") - .3
    k = smooth(prog(t, ts - .4, d))
    cx, cy, z = lerp(520, 330, k), lerp(camy(1.14, 1300), 900, k), lerp(1.14, 1.92, k)
    ruang(c, cx, cy, z, t, 1.0)
    with cam(c, cx, cy, z):
        sofa(c, 700, GY - 98, 470, "#c98a96")
        m = Actor(M, 610, f=1, e=SOFT).sit(-9, -8).hands(-9, -8, F=(56, 60), B=(50, 64))
        s = Actor(F_, 800, f=-1, e=LEMBUT).sit(-9, -8).hands(-9, -8, F=(50, 80), B=(42, 84))
        m.draw(c, t, **mira())
        s.draw(c, t, **sof(.42, 1))
        cawan_ = tiga.cawan
        cawan_(c, m.j.hF[0] + 14, m.j.hF[1] + 6, .55, t)
        Actor(Z, 925, f=-1, y=GY + 28, seat="sila", e=SMILE).hands(-2, -1, F=(40, 50), B=(30, 60)).draw(c, t)
        rect(c, 236, 1130, 190, 26, "#8a5a46", r=6)                  # a low bench under the window
        c.drawRoundRect(skia.Rect.MakeXYWH(236, 1130, 190, 26), 6, 6, P(INK, 1, 5))
        for x in (254, 396):
            rect(c, x, 1156, 14, 110, "#8a5a46")
            c.drawRect(skia.Rect.MakeXYWH(x, 1156, 14, 110), P(INK, 1, 4))
        g = Actor(S, 330, f=-1, y=1134, e=ex(eye=1.05, by=.2, ba=.3, mc=.05, mw=.18, blush=.6)).hands(-2, -1, F=Wd(264, 880), B=Wd(292, 896))
        tk = A.w(a, "pandang")
        g.feel(tk + .3, ex(eye=1.25, by=.6, ba=.4, mc=-.05, mw=.16, mo=.25, blush=.6)).body(tk, tk + .4, lean=6)
        g.draw(c, t, shadow=0)
    rain(c, t, .3, .0, .12, 9)
    vignette(c, .52)


def jendela_luar(k):
    """The same window from the street."""
    k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (0, H), ["#a8a297", "#8d877f", "#6b6666"])))
    bata(k, -MX, W + MX, 200, 1900, "#8f7667", "#4a403b", seed=31, miss=.88)
    r = skia.Rect.MakeXYWH(270, 480, 540, 640)
    k.drawRect(r, P(shader=lin((0, 480), (0, 1120), ["#6d5f78", "#a58d99"])))
    for x, sg in ((270, 1), (810, -1)):
        shape(k, poly([(x, 480), (x + sg * 110, 480), (x + sg * 40, 800), (x + sg * 60, 1120), (x, 1120)]), "#a8506a", INK, 6)


def jendela_depan(k):
    r = skia.Rect.MakeXYWH(270, 480, 540, 640)
    bars(k, 270, 480, 540, 640, 6, 12, curls=False)
    k.drawRect(r, P(INK, 1, 40))
    k.drawRect(r, P("#f3e8da", 1, 28))
    rect(k, 226, 1130, 628, 40, "#f3e8da")
    k.drawRect(skia.Rect.MakeXYWH(226, 1130, 628, 40), P(INK, 1, 6))
    rect(k, 230, 420, 620, 34, "#8b5b52")
    k.drawRect(skia.Rect.MakeXYWH(230, 420, 620, 34), P(INK, 1, 6))


def di_jendela(c, t, cx, cy, z, siapa):
    with cam(c, cx, cy, z):
        bg(c, "s4_jl", jendela_luar)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(270, 480, 540, 640))
        glow(c, 540, 700, 420, "#ffd9a0", .4)
        with layer(c, cf=tint(.92, .93, 1.0)):
            js = siapa(c)
        for i in range(14):                                          # drops running down the glass
            r = random.Random(i + 40)
            x, q = r.uniform(280, 800), (t * r.uniform(.12, .3) + r.random()) % 1
            y = 480 + 660 * q
            c.drawLine(x, y, x + 3, y + r.uniform(20, 60), P("#e6f1fb", .5, 5))
        c.restore()
        bg(c, "s4_jl_depan", jendela_depan)
        for h, s in js:
            rig.hand_draw(c, h, s)


def ayah(c, t, d, A):
    a = "a03"
    t2 = A.w(a, "Ayah", n=2)
    k = smooth(t / d)
    cx, cy, z = 540, lerp(850, 830, k), lerp(1.55, 1.82, k)

    def siapa(q):
        g = Actor(S, 540, f=1, y=1330, s=1.25, e=ex(eye=1.2, by=.6, ba=.6, mc=.2, mw=.22, mo=.2, well=.7, blush=.7)).feel(t2 - .1, ex(eye=1.1, by=.55, ba=.95, mc=.35, mw=.28, mo=.25, well=1, tear=.7, blush=.8))
        g.hands(-2, -1, F=Wd(608, 918), B=Wd(468, 918))
        g.draw(q, t, A.talk(a, t), shadow=0, turn=.12, nod=-.12)
        return (g.j.hF, g.j.s), (g.j.hB, g.j.s)
    di_jendela(c, t, cx, cy, z, siapa)
    rain(c, t, 1.0, .6, .12, 9)
    vignette(c, .55)


def pikul(c, t, x, gone, f=1, e=None, look=RT, nod=.45):
    """Rizal walks with a sack of cement on his shoulder."""
    p = walking(gone / SH, 10, step=60, lean=17)
    p.update(x=x, y=GY, s=SH, f=f, aF=(-62, -44), bF=-1, armtop=False, aB=(26, 84), nod=nod, wet=1)
    contact(c, x, SH * 1.2, a=.38)
    return person(c, look, p, e or TIRED, t, seed=2, mid=lambda cc, j: sack(cc, j.head[0] - 66 * SH * f, j.head[1] + 4, 1.06, (-14 + 2 * math.sin(t * 7)) * f))


def buruh(c, t, d, A):
    a = "n12"
    t1, t2 = A.w(a, "Aku") - .14, A.w(a, "Rizal") - .22
    v = 88
    if t < t1 or t >= t2:
        near = t >= t2
        x = 250 + v * t if not near else 520 + v * .6 * (t - t2)
        k = smooth(prog(t, 0, t1)) if not near else smooth(prog(t, t2, d))
        z = lerp(1.18, 1.44, k) if not near else lerp(2.35, 2.55, k)
        cx, cy = x + lerp(150, 60, k), camy(z, 1300) if not near else 860
        if near:
            cx = x + 40
        tapak(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            rain(c, t, 1.2, .5, .12, 5, near=False)
            glow(c, x + 60, 860, 460, "#dfe8f5", .32)
            with layer(c, cf=RAINY):
                j = pikul(c, t, x, v * (.6 if near else 1) * t, e=TIRED if not near else ex(eye=.8, lid=.3, ba=.8, mc=-.3, mw=.24, sweat=1, blush=.3), nod=.45 if not near else .15)
            head_wet(c, j, t, 3)
            drips_from(c, j, t, 4)
            splashes(c, t, 1262, 1420, 34, .55, 7, x - 400, x + 500)
        rain(c, t, 1.3, .85, .12, 9)
        vignette(c, .56)
        return
    u, D = t - t1, t2 - t1                                           # she knows that walk
    k = smooth(u / D)

    def siapa(q):
        m = Actor(M, 540, f=1, y=1420, s=1.5, e=TERGAMAM).feel(D * .5, RINDU).hands(-2, -1, F=Wd(660, 900), B=(30, 60))
        m.draw(q, u, shadow=0, turn=.4, **mira())
        return ((m.j.hF, m.j.s),)
    di_jendela(c, t, 560, lerp(850, 830, k), lerp(1.75, 1.95, k), siapa)
    rain(c, t, 1.0, .6, .12, 9)
    vignette(c, .58)


def miskin(c, t, d, A):
    a = "n13"
    t1 = A.w(a, "Cuma") - .14
    if t < t1:
        memory(c, lambda q: satu.share(q, t + 1.2, 9.0, Then(Dia=99)))
        vignette(c, .3)
        return
    u, D = t - t1, d - t1                                            # the same walk, the same rain, nobody beside him
    k = smooth(u / D)
    x = 520 + 62 * u
    cx, z = x + 20, lerp(1.12, .98, k)
    cy = camy(z, 1290)
    tapak(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.2, .5, .12, 5, near=False)
        with layer(c, cf=RAINY):
            j = pikul(c, t, x, 62 * u, e=ex(eye=.75, lid=.4, ba=.8, mc=-.4, mw=.24, blush=.2))
        head_wet(c, j, t, 3)
        splashes(c, t, 1262, 1480, 40, .5, 7, x - 560, x + 560)
    rain(c, t, 1.4, .85, .12, 9)
    vignette(c, .62)


def payungkan(c, t, d, A):
    """She opens the umbrella that was once held over her, and holds it over the other one."""
    a = "s10"
    tb, tp = A.w(a, "Biar") - .1, A.w(a, "payungkan") - .2
    cx, cy, z = push(t, d, (520, 500), (1.50, 1.62), feet=1310, seed=40)
    m, g, s = di_pintu(TERGAMAM, WORRY, LEMBUT, sx=640)
    op = ss(t, tb + .1, tb + .7)
    s.hands(-2, -1, F=(66, 50), B=(8, 116)).hands(tb - .4, tb + .3, F=(112, -30)).body(tb, tb + .5, lean=8).feel(tp, ex(eye=.92, by=.1, ba=.8, mc=.2, mw=.26, well=1, tear=.6, blush=.5))
    m.feel(tp + .3, MOVED)
    hold = {}

    def um(q, j):
        hold["p"] = (j.hF[0], j.hF[1], 1.34, lerp(24, -14, ss(t, tb - .3, tb + .4)))
        umbrella(q, *hold["p"], "lux", op=max(.03, op))
    ambang(c, t, (cx, cy, z), m, g, s, ts=A.talk(a, t), hujan=1.0, bag=False, u=.42, luka=1.0, sk=dict(held_f=um))
    with cam(c, cx, cy, z):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-600, -600, 500, 1900))
        rain(c, t, 1.2, .75, .12, 9, clip=[umbrella_mask(*hold["p"])] if op > .5 else None)
        splashes(c, t, 1240, 1500, 26, .5, 5, -100, 480)
        c.restore()
        if op > .6:
            umbrella_splash(c, *hold["p"], t, a=.8)
    vignette(c, .48)


def lintas(c, t, d, A):
    """Across the road, under her umbrella."""
    v = 130
    x = 150 + v * t
    k = smooth(t / d)
    cx, cy, z = lerp(400, 560, k), camy(1.30, 1300), 1.30
    tapak(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.2, .5, .12, 5, near=False)
        with layer(c, cf=RAINY):
            p = Berpayung(x).jalan(-1, d + 1, 150 - v, 150 + v * (d + 1))
            p.draw(c, t)
        umbrella_splash(c, *p.u, t)
        splashes(c, t, 1262, 1460, 36, .55)
        rain(c, t, 1.2, .85, .12, 9, clip=[umbrella_mask(*p.u)])
    vignette(c, .54)


class Berpayung:
    """Mira with Sofea's black umbrella in her far hand, Shila before her under it."""

    def __init__(self, x, em=WORRY, eg=WORRY, gap=84, ang=5):
        self.m = Actor(M, x, f=1, e=em).hands(-60, -59, F=(18, 116), B=(44, -12))
        self.g = Actor(S, x + gap, f=1, y=GY + 14, e=eg)
        self.gap, self.ang, self.u = gap, ang, None

    def jalan(self, t0, t1, x0, x1):
        self.m = Actor(M, x0, f=1, e=RINDU).hands(-60, -59, F=(18, 116), B=(44, -12)).walk(t0, t1, x1, swing=0)
        self.g = Actor(S, x0 + self.gap, f=1, y=GY + 14, e=ex(eye=1.1, by=.5, ba=.8, mc=.1, mw=.2, well=.8, blush=.7)).walk(t0, t1, x1 + self.gap, swing=20)
        return self

    def draw(self, c, t, tm=0.0, tg=0.0, mk=None, gk=None, anak=True):
        def um(q, j):
            self.u = (j.hB[0], j.hB[1], 1.42, self.ang + 1.0 * math.sin(t * 2.1))
            umbrella(q, *self.u, "lux")
        self.m.draw(c, t, tm, held_b=um, **mira(**(mk or {})))
        if anak:
            self.g.draw(c, t, tg, **(gk or {}))


# ================================================================= the building site: three people and a bangle
MX_, RX = 330, 742                                                   # where Mira and Rizal stand


def topi(c, x, y, s=1.0, ang=-8):
    """His helmet, put down."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = skia.Path()
    q.moveTo(-46, 0)
    q.cubicTo(-46, -60, 46, -60, 46, 0)
    q.close()
    shape(c, q, "#e9b93a", INK, 6)
    c.drawLine(-60, 2, 60, 2, P(INK, 1, 17))
    c.drawLine(-58, 2, 58, 2, P("#f4cb58", 1, 7))
    c.drawPath(quad((-12, -44), (0, -50), (12, -44)), P("#fff0b8", 1, 6))
    c.restore()


def riz(x=RX, e=MALU, **k):
    return Actor(R_, x, f=-1, e=e, wet=1, **k).hands(-9, -8, F=(16, 114), B=(10, 118))


def hujan_tapak(c, t, cam_, p=None, r=None, g=None, tm=0.0, tr=0.0, tg=0.0, kuat=1.2, mk=None, rk=None, gk=None, over=None, barang_=True):
    """The site in the rain with everybody who is there. p: Berpayung, r: Rizal, g: Shila outside the umbrella."""
    cx, cy, z = cam_
    tapak(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, kuat, .45, .12, 5, near=False)
        glow(c, 560, 860, 520, "#dfe8f5", .22)
        with layer(c, cf=tint(.90, .94, 1.02, sat=.90)):
            if barang_:
                sack(c, 960, GY - 26, 1.1, 4)
                topi(c, 960, GY - 66, .9)
            if r:
                r.draw(c, t, tr, **(rk or {}))
            if p:
                p.draw(c, t, tm, tg, mk=mk, gk=gk)
            if g:
                g.draw(c, t, tg, **(gk or {}))
            if over:
                over(c)
        if r:
            head_wet(c, r.j, t, 3)
            drips_from(c, r.j, t, 4)
        if g:
            head_wet(c, g.j, t, 5, .5)
        if p:
            umbrella_splash(c, *p.u, t)
        splashes(c, t, 1262, 1440, 30, .5, 7, cx - 460, cx + 460)
        rain(c, t, kuat, .75, .12, 9, clip=[umbrella_mask(*p.u)] if p else None)
    vignette(c, .52)


def besar(c, t, d, A):
    a = "r01"
    ty, tb = A.w(a, "Ya"), A.w(a, "besar")
    cx, cy, z = push(t, d, (660, 630), (1.55, 1.80), feet=1320, seed=42)
    r = riz(e=TIRED).feel(.1, TERGAMAM, .3).feel(ty - .2, RINDU).hands(ty - .2, ty + .35, F=(40, -34)).hands(ty + .9, ty + 1.4, F=(74, 58), B=(68, 66)).body(ty + .7, ty + 1.4, hip=.60, lean=10)
    g = Actor(S, 120, f=1, y=GY + 14, e=ex(eye=1.1, by=.5, ba=.9, mc=.2, mw=.24, well=1, tear=.6, blush=.8)).walk(.1, tb - .1, 560, swing=30)
    hujan_tapak(c, t, (cx, cy, z), r=r, g=g, tr=A.talk(a, t), rk=dict(nod=.25 * ss(t, ty + .8, ty + 1.3)))


def lama(c, t, d, A):
    a = "a04"
    t1 = A.w(a, "Adik") - .35
    cx, cy, z = push(t, d, (636, 642), (2.05, 2.25), feet=1400, seed=43)
    r = riz(e=RINDU).body(-3, -2, hip=.60, lean=10, nod=.25).hands(-3, -2, F=(74, 58), B=(68, 66)).feel(t1, CRY)
    g = Actor(S, 590, f=1, y=GY + 14, e=ex(eye=1.0, by=.4, ba=1.0, mc=-.35, mw=.2, well=1, tear=.8, blush=.8)).hands(-2, -1, F=(20, 100), B=(10, 110))
    g.feel(t1 + .6, CRY)

    def peluk(q):
        hug(q, t, t1, r, g, talk_b=A.talk(a, t))
    cxz = (cx, cy, z)
    tapak(c, *cxz, t)
    with cam(c, *cxz):
        rain(c, t, 1.2, .45, .12, 5, near=False)
        glow(c, 640, 960, 420, "#ffe9c8", .26)
        with layer(c, cf=tint(.92, .95, 1.02, sat=.92)):
            peluk(c)
        head_wet(c, r.j, t, 3)
        drips_from(c, r.j, t, 4)
        splashes(c, t, 1262, 1440, 24, .5, 7, cx - 400, cx + 400)
        rain(c, t, 1.2, .75, .12, 9)
    vignette(c, .54)


def bukan(c, t, d, A):
    a = "i08"
    tb = A.w(a, "bukan")
    cx, cy, z = push(t, d, (376, 372), (1.94, 2.12), feet=1360, seed=44)          # close enough that nothing of him looks in at the edge
    p = Berpayung(MX_, em=RINDU)
    p.m.feel(.1, ex(eye=.95, by=.05, ba=.6, mc=-.35, mw=.24, well=1, blush=.35)).feel(tb + .2, ex(eye=.9, lid=-.05, ba=.55, mc=-.42, mw=.24, well=1, tear=.5, blush=.35))
    r = riz()
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, tm=A.talk(a, t), gk=dict(turn=.3))


def tahu(c, t, d, A):
    a = "r02"
    tk = A.w(a, "tak")
    cx, cy, z = push(t, d, (566, 590), (1.45, 1.62), feet=1310, seed=45)
    p = Berpayung(MX_, em=ex(eye=.9, ba=.55, mc=-.35, mw=.24, well=.9, blush=.3), eg=ex(eye=1.0, by=.3, ba=.9, mc=-.2, mw=.2, well=.8, blush=.7))
    r = riz(e=ex(eye=.9, lid=.2, ba=.9, mc=-.3, mw=.24, well=.8, blush=.3)).feel(tk - .1, MALU).body(tk - .2, tk + .5, nod=.75, lean=5)
    r.walk(tk + .1, tk + .7, RX + 44, turn=False)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, tr=A.talk(a, t))


def tapak_tangan(c, x, y, r, f=1):
    """An open palm, worn by cement: cracks, plasters, grey dust."""
    for i in range(4):
        an = math.radians(-128 + i * 24 if f > 0 else -52 - i * 24)
        q = (x + math.cos(an) * r * 1.62, y + math.sin(an) * r * 1.62)
        c.drawLine(x, y, *q, P(INK, 1, r * .66))
    for i in range(4):
        an = math.radians(-128 + i * 24 if f > 0 else -52 - i * 24)
        q = (x + math.cos(an) * r * 1.62, y + math.sin(an) * r * 1.62)
        c.drawLine(x, y, *q, P(SKIN, 1, r * .40))
    th = (x + f * r * 1.25, y - r * .15)
    c.drawLine(x, y, *th, P(INK, 1, r * .70))
    c.drawCircle(x, y, r, P(SKIN))
    c.drawCircle(x, y, r, P(INK, 1, r * .28))
    c.drawCircle(x, y, r * .87, P(SKIN))
    c.drawLine(x, y, *th, P(SKIN, 1, r * .42))
    for i, (ax, ay, bx, by) in enumerate(((-.5, -.2, .1, .1), (.1, .1, .45, -.1), (-.4, .35, .2, .45), (-.1, -.55, .2, -.35))):
        c.drawPath(quad((x + ax * r, y + ay * r), (x + (ax + bx) / 2 * r, y + (ay + by) / 2 * r + r * .14), (x + bx * r, y + by * r)), P("#a4584c", .85, r * .05))
    rr = random.Random(int(x))
    for i in range(16):
        an, q = rr.uniform(0, 6.28), rr.uniform(.1, .8) * r
        c.drawCircle(x + math.cos(an) * q, y + math.sin(an) * q, rr.uniform(.03, .08) * r, P("#8f9298", .55))
    c.save()
    an = -128 + 24 if f > 0 else -52 - 24
    c.translate(x + math.cos(math.radians(an)) * r * 1.25, y + math.sin(math.radians(an)) * r * 1.25)
    c.rotate(an)
    rect(c, -r * .20, -r * .24, r * .40, r * .48, "#e8b98a", r=8)
    c.drawRoundRect(skia.Rect.MakeXYWH(-r * .20, -r * .24, r * .40, r * .48), 8, 8, P(INK, 1, r * .045))
    c.restore()


def hilang(c, t, d, A):
    a = "r03"
    t1 = A.w(a, "Abang") - .16
    if t < t1:
        cx, cy, z = face_push(t, t1, RX + 20, 1.18, (2.15, 2.35), 850, seed=46)
        r = riz(RX + 30, e=ex(eye=.85, lid=.35, ba=.9, mc=-.35, mw=.24, well=.8, blush=.2))
        hujan_tapak(c, t, (cx, cy, z), r=r, tr=A.talk(a, t), barang_=False)
        return
    u, D = t - t1, d - t1
    k = smooth(u / D)
    tapak(c, 640, 900, 2.6, t)
    full(c, "#1b2436", .44)
    with cam(c, 540, 900, lerp(1.0, 1.10, k)):
        rain(c, t, 1.0, .45, .12, 5, near=False)
        glow(c, 540, 880, 560, "#cfdcec", .35)
        o = 30 * ss(u, 0, .6)
        for f, x in ((1, 360 - o), (-1, 720 + o)):
            x += 3 * math.sin(t * 2.2 + f)
            c.drawLine(x - f * 150, 1700, x, 960, P(INK, 1, 150))
            c.drawLine(x - f * 252, 2200, x - f * 66, 1290, P(INK, 1, 250))
            c.drawLine(x - f * 252, 2200, x - f * 66, 1290, P("#dcd6c6", 1, 222))
            tapak_tangan(c, x, 920 + 5 * math.sin(t * 1.9), 112, f)
        for i in range(9):
            r_ = random.Random(i + 60)
            q = (t * 1.1 + r_.random()) % 1
            x = 300 + r_.uniform(0, 480)
            y = 900 + r_.uniform(-60, 60)
            c.drawCircle(x, y, 16 + 26 * q, P("#e6f4ff", .5 * (1 - q), 4))
    rain(c, t, 1.1, .7, .12, 9)
    vignette(c, .62)


def kedai(c, t, u, D, tb):
    """His first wage on the counter of the pawnshop, and the bangle comes back."""
    k = smooth(u / D)
    cx, cy, z = 552, lerp(940, 962, k), lerp(1.10, 1.24, k)
    ct = pawnshop(c, cx, cy, z)
    with cam(c, cx, cy, z):
        pay, got = ss(u, .25, .85), ss(u, tb - .1, tb + .45)
        hB = (lerp(lerp(40, 118, pay), 104, got), lerp(lerp(60, 92, pay), 70, got))
        e = ekf(u, (0, ex(eye=.9, lid=.2, ba=.7, mc=-.15, mw=.24, blush=.25)), (tb, TERGAMAM), (tb + .5, RINDU))
        j = person(c, R_, pose(x=400, y=1590, s=1.98, f=1, lean=4, nod=.55, turn=.55, aF=(44, 66), aB=hB, armtop=True), e, t, 2, over=lambda q, j_: arm_back_top(q, j_))
        ct(c)
        rect(c, 560, 1148, 220, 20, "#7d1f3a", r=8)
        c.drawRoundRect(skia.Rect.MakeXYWH(560, 1148, 220, 20), 8, 8, P(INK, 1, 5))
        env = 1 - ss(u, 1.5, 1.8)
        ex_, ey = lerp(j.hB[0] + 8, 690, ss(u, .7, .95)), lerp(j.hB[1] - 6, 1122, ss(u, .7, .95))
        if env > 0:
            with layer(c, env):
                envelope(c, ex_, ey, 1.05, -4)
        if u > 1.5:
            x, y = lerp(690, j.hB[0] + 8, got), lerp(1138, j.hB[1] - 26, got)
            bangle(c, x, y, lerp(50, 40, got), lerp(14, 34, got), 12, 1.1 * abs(math.sin(t * 2.4)), ss(u, 1.5, 1.8))
            rig.hand_draw(c, j.hB, j.s)
    glow(c, 540, 330, 560, "#ffd98a", .22)


GTG = (66, 30)                                                       # where he holds the bangle before his chest


def dengan_gelang(r, t0=-9, hand=GTG):
    """He takes the bangle from inside his vest at t0."""
    if t0 < -5:
        r.hands(-7, -6, F=hand)
    else:
        r.hands(t0 - .5, t0 - .05, F=(16, 34)).hands(t0 + .15, t0 + .7, F=hand)
    r.hold("F", lambda k, x, y: gelang(k, x - 2, y - 14, 1.25, -8, .5 + .5 * math.sin(r.now * 3)), t0, 1e9)
    return r


def tebus(c, t, d, A):
    a = "r04"
    t2, tg = A.w(a, "tebus") - .55, A.w(a, "gelang") - .1
    if t < t2:
        memory(c, lambda q: kedai(q, t, t, t2, max(1.7, t2 - 1.0)))
        vignette(c, .4)
        return
    u = t - t2
    cx, cy, z = push(u, d - t2, (RX - 20, RX - 34), (2.10, 2.30), feet=1400, seed=47)
    r = riz(e=ex(eye=.9, lid=.2, ba=.85, mc=-.2, mw=.24, well=.9, blush=.3)).body(-2, -1, nod=.3)
    r.now = t
    dengan_gelang(r, t2 + .62)
    r.feel(tg, RINDU)
    hujan_tapak(c, t, (cx, cy, z), r=r, tr=A.talk(a, t), barang_=False)


def simpan(c, t, d, A):
    a = "r05"
    tt = A.w(a, "tak")
    cx, cy, z = push(t, d, (548, 566), (1.56, 1.70), feet=1318, seed=48)
    p = Berpayung(MX_, em=TERGAMAM, eg=ex(eye=1.1, by=.4, ba=.7, mc=-.05, mw=.18, well=.7, blush=.7))
    p.m.feel(tt, RINDU)
    r = riz(e=ex(eye=.85, lid=.35, ly=.6, ba=.9, mc=-.1, mw=.24, well=.8, blush=.35)).body(-2, -1, nod=.5).feel(tt - .1, MALU)
    r.now = t
    dengan_gelang(r)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, tr=A.talk(a, t))


def cincin(c, t, d, A):
    """Three memories, seen through the ring."""
    a = "n14"
    t1, t2 = A.w(a, "Yang", n=1) - .16, A.w(a, "Yang", n=2) - .16
    k = smooth(t / d)
    tapak(c, 640, 900, 2.6, t)
    full(c, "#161d2e", .62)
    rain(c, t, 1.0, .4, .12, 5, near=False)
    with cam(c, 540, 760, lerp(1.0, 1.10, k)):
        glow(c, 540, 760, 700, "#ffd27a", .50)
        R1, R2 = 400, 390

        def lihat(fn, al, turun_=0):
            if al <= .01:
                return
            c.save()
            q = skia.Path()
            q.addOval(skia.Rect.MakeLTRB(540 - R1 + 18, 760 - R2 + 18, 540 + R1 - 18, 760 + R2 - 18))
            c.clipPath(q, doAntiAlias=True)
            with layer(c, al, cf=tint(1.03, .985, .93, sat=.80)):
                c.save()
                c.translate(540, 760)
                c.scale(.80, .80)
                c.translate(-540, turun_ - 960)
                fn(c)
                c.restore()
            c.restore()
        a1, a2 = ss(t, t1 - .15, t1 + .2), ss(t, t2 - .15, t2 + .2)
        lihat(nikah(t), 1)
        lihat(lambda q: satu.give(q, clamp(t - t1, 0, 9), t2 - t1), a1, 190)
        lihat(lambda q: payungan(q, t, 548, 985, 1.7), a2, 110)
        bangle(c, 540, 760, R1, R2, 62, .5 + .5 * math.sin(t * 2))
        sparkle(c, 250, 500, 80 * bump(t, .3, .6, .9, 1.4), 1)
    rain(c, t, .9, .6, .12, 9)
    vignette(c, .60)


def nikah(t):
    """The day he put it on her wrist."""
    def fn(q):
        hut(q, 540, 960, 1.55, t, True, False)
        with cam(q, 540, 960, 1.55):
            h = Actor("hub_home", 622, f=-1, e=SMILE).hands(-2, -1, F=Wd(556, 1050), B=(16, 112)).body(-2, -1, nod=.4)
            w = Actor("wife", 464, f=1, e=SHY).hands(-2, -1, F=Wd(552, 1042), B=(20, 108)).body(-2, -1, nod=.3)
            h.draw(q, t)
            w.draw(q, t)
            e, h_ = w.j.eF, w.j.hF
            x, y = seg(e, h_, .72)
            q.save()
            q.translate(x, y)
            q.rotate(math.degrees(math.atan2(h_[1] - e[1], h_[0] - e[0])))
            bangle(q, 0, 0, 7, 17, 7, .6)
            q.restore()
            rig.hand_draw(q, h.j.hF, h.j.s)
            glow(q, 540, 900, 520, "#ffbf66", .35)
    return fn


def milik(c, t, d, A):
    a = "r06"
    tc = A.w(a, "cuma") - .3
    cx, cy, z = push(t, d, (RX - 10, RX - 190), (1.98, 1.70), feet=(1390, 1330), seed=49)
    p = Berpayung(MX_, em=RINDU, eg=ex(eye=1.1, by=.4, ba=.7, mc=-.05, mw=.18, well=.7, blush=.7))
    r = riz(e=MALU).body(-2, -1, nod=.45)
    r.now = t
    dengan_gelang(r)
    r.feel(tc, ex(eye=.95, by=.15, ba=1.0, mc=-.25, mw=.26, well=1, tear=.8, blush=.4)).body(tc - .2, tc + .3, nod=.05).walk(tc + .1, tc + .8, RX - 86, turn=False).hands(tc + .5, tc + 1.2, F=(106, 34), B=(88, 48))
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, tr=A.talk(a, t))


def hulur(c, t, d, A):
    """The bangle goes from his worn hand into her bruised one; the hands do not touch."""
    a = "n15"
    tt = A.w(a, "tepat") - .2
    k = smooth(t / d)
    tapak(c, 540, 900, 2.6, t)
    full(c, "#1b2436", .46)
    with cam(c, 540, 860, lerp(1.0, 1.14, k)):
        rain(c, t, 1.0, .45, .12, 5, near=False)
        glow(c, 500, 860, 560, "#ffdf9a", .45)
        x = lerp(640, 470, ss(t, .2, tt))
        fall = ss(t, tt, tt + .45)
        y = lerp(700, 905, fall * fall)
        away = ss(t, tt + .60, tt + 2.0)
        q = ss(t, .1, 1.0)
        hx, hy = lerp(330, 470, q), lerp(1080, 980, q) + 5 * math.sin(t * 9) * (1 - .5 * fall)
        lengan(c, (-420, 1500), (hx, hy), 100, MIRA_LENGAN, 1.0)
        bangle(c, x, y, 138, lerp(112, 52, fall), 34, abs(math.sin(t * 1.8)), 1, False)
        big_hand(c, (1500 + 420 * away, 380), (x + 150 + 620 * away, lerp(690, 640, away)), 88, ("#dcd6c6", .34))
        bangle(c, x, y, 138, lerp(112, 52, fall), 34, abs(math.sin(t * 1.8)), 1, True)
        sparkle(c, x - 90, y - 40, 60 * bump(t, tt + .4, tt + .6, tt + .8, tt + 1.3), 1)
    rain(c, t, 1.0, .65, .12, 9)
    vignette(c, .60)


def sama(c, t, d, A):
    a = "a05"
    tk = A.w(a, "Kita") - .2
    cx, cy, z = push(t, d, (500, 486), (1.92, 2.08), feet=1390, seed=50)
    p = Berpayung(MX_, em=RINDU, eg=ex(eye=1.05, by=.4, ba=1.0, mc=-.15, mw=.2, well=1, tear=.4, blush=.8))
    p.g = Actor(S, MX_ + 104, f=-1, y=GY + 14, e=ex(eye=1.05, by=.4, ba=1.0, mc=-.15, mw=.2, well=1, tear=.4, blush=.8)).hands(-2, -1, F=(56, 20)).body(-2, -1, nod=-.5)
    p.g.hands(tk, tk + .5, F=(40, -20)).feel(tk + .3, ex(eye=1.1, by=.5, ba=.9, mc=.15, mw=.2, well=1, tear=.4, blush=.8))
    p.m.hands(-2, -1, F=(30, 56)).body(.2, .8, nod=.5)
    p.m.hold("F", lambda k, x, y: gelang(k, x + 2, y - 12, 1.2, -6, .4))
    r = riz(RX - 60, e=ex(eye=.9, lid=.2, ba=1.0, mc=-.2, mw=.24, well=1, tear=.6, blush=.4)).body(-2, -1, nod=.2)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, tg=A.talk(a, t))


def kehujanan(c, t, d, A):
    a = "n16"
    t1 = A.w(a, "Sekarang") - .16
    if t < t1:
        memory(c, lambda q: satu.breakdown(q, t + 1.0, 9.0, Then(payungi=99, biarkan=99)))
        vignette(c, .3)
        return
    u, D = t - t1, d - t1
    k = smooth(u / D)
    cx, cy, z = lerp(600, 566, k), camy(lerp(1.55, 1.26, k), 1300), lerp(1.55, 1.26, k)
    p = Berpayung(MX_, em=ex(eye=.95, by=.1, ba=.9, mc=-.25, mw=.24, well=1, tear=.6, blush=.4), eg=ex(eye=1.05, by=.4, ba=.9, mc=-.1, mw=.18, well=1, blush=.7))
    p.m.hands(-2, -1, F=(30, 56)).hold("F", lambda q, x, y: gelang(q, x + 2, y - 12, 1.2, -6, .4))
    r = riz(e=ex(eye=.85, lid=.35, ba=1.0, mc=-.35, mw=.24, well=1, tear=.8, blush=.3)).body(-2, -1, nod=.3)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, kuat=1.5)


def patut(c, t, d, A):
    """The question: the bangle at her heart, and a small face that looks up and waits for the answer."""
    a = "n17"
    ta = A.w(a, "atau") - .2
    cx, cy, z = face_push(t, d, MX_ + 52, 1.10, (2.15, 2.60), 660, seed=51)
    p = Berpayung(MX_, em=ex(eye=.95, by=.1, ba=.95, mc=-.2, mw=.24, well=1, tear=.5, blush=.45))
    p.g = Actor(S, MX_ + 124, f=-1, y=GY + 14, e=ex(eye=1.05, by=.4, ba=1.0, mc=-.1, mw=.18, well=1, tear=.3, blush=.7)).body(-2, -1, nod=-.5)
    p.m.hands(-2, -1, F=(26, 78)).hold("F", lambda q, x, y: gelang(q, x + 2, y - 12, 1.2, -6, .5 + .5 * math.sin(t * 2.4))).body(.2, .8, nod=.45).body(ta, ta + .6, nod=0)
    p.m.feel(ta, ex(eye=1.0, by=.15, ba=1.0, mc=-.3, mw=.24, well=1, tear=1, blush=.5, lx=.4))
    hujan_tapak(c, t, (cx, cy, z), p=p)


def endcard(c, t, d, A):
    k = smooth(prog(t, 0, d - .4))
    z = lerp(1.24, 1.02, k)
    cx, cy = 540, lerp(camy(1.24, 1290), camy(1.02, 1270), k)
    p = Berpayung(MX_ - 10, em=ex(eye=.95, by=.1, ba=.9, mc=-.2, mw=.24, well=1, tear=.6, blush=.4), eg=ex(eye=1.05, by=.4, ba=.9, mc=-.05, mw=.18, well=1, blush=.7))
    p.m.hands(-2, -1, F=(30, 56)).hold("F", lambda q, x, y: gelang(q, x + 2, y - 12, 1.2, -6, .4))
    r = riz(RX + 20, e=ex(eye=.85, lid=.35, ba=1.0, mc=-.35, mw=.24, well=1, tear=.8, blush=.3)).body(-2, -1, nod=.35)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=r, kuat=1.5)
    c.drawRect(skia.Rect.MakeWH(W, 900), P(shader=lin((0, 0), (0, 900), [C("#0a1024", .80 * ss(t, .1, .8)), C("#0a1024", .66 * ss(t, .1, .8)), C("#0a1024", 0)], [0, .60, 1])))
    for i, s in enumerate(("Dia tebus gelang itu", "dengan gaji seorang buruh.", "Tapi hati yang dia patahkan,", "boleh ditebus juga?")):
        a = ss(t, .35 + i * .32, .80 + i * .32)
        sz = 76 * min(1, 960 / font("Baloo2-ExtraBold", 76).measureText(s))
        text(c, s, 540, 262 + 92 * i + 18 * (1 - a), font("Baloo2-ExtraBold", sz), "#ffffff" if i < 2 else "#ffd766", a, stroke="#0a1024", sw=13, shadow=12)
    a = ss(t, 2.1, 2.6)
    if a > 0:                                                        # the question has two rows
        f, y = font("Poppins-SemiBold", 38), 1090 if AD else 1400
        rows = ("Kalau anda Mira: terima Rizal semula,", "atau biarkan dia terus menyesal?")
        w = max(f.measureText(s) for s in rows) + 90
        c.drawRoundRect(skia.Rect.MakeXYWH(540 - w / 2, y, w, 138), 50, 50, P("#ffffff", .94 * a))
        for i, s in enumerate(rows):
            text(c, s, 540, y + 56 + i * 52, f, "#8c2430", a)
    label(c, "BERSAMBUNG", t, 2.6, d - .75, 640)
    q = ss(t, 3.0, 3.5) * (0 if AD else 1)
    c.drawRoundRect(skia.Rect.MakeXYWH(100, 1564, 880, 68), 34, 34, P("#0a1024", .62 * q))
    text(c, "Perlu bantuan? Talian Kasih 15999 (24 jam)", 540, 1611, font("Poppins-SemiBold", 37), "#ffffff", .96 * q)
    vignette(c, .46)
    flash(c, ss(t, d - .7, d - .05), "#000000")
