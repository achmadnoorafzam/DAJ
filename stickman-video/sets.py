"""Backgrounds. Static art is baked once per layer (with margins, so the camera can move) and drawn with parallax."""
import math
import random
import skia
from gfx import *
from props import *

MX, MY = 230, 130          # baked margins around the 1080x1920 frame


def bg(c, key, fn, blur=0, a=1.0, blend=None):
    def f(k):
        k.translate(MX, MY)
        fn(k)
    baked(c, key, f, -MX, -MY, W + 2 * MX, H + 2 * MY, blur=blur, a=a, blend=blend)


def sky(c, cols, pos=None, y0=-MY, y1=1250):
    c.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, y0), (0, y1), cols, pos)))


def cloud(c, x, y, s, col="#ffffff", a=.8):
    r = random.Random(int(x * 13 + y))
    for i in range(7):
        dx = (i - 3) * 38 * s
        rr = (62 - abs(i - 3) * 13 + r.uniform(-6, 8)) * s
        c.drawCircle(x + dx, y - rr * .35, rr, P(col, a, blur=5 * s))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 150 * s, y - 22 * s, x + 150 * s, y + 24 * s), 24 * s, 24 * s, P(col, a, blur=5 * s))


def hills(c, y, amp, col, seed=1, n=9):
    r = random.Random(seed)
    pts = [(-MX - 60 + i * (W + 2 * MX + 120) / n, y - r.uniform(0, amp)) for i in range(n + 1)]
    p = spline(pts)
    p.lineTo(W + MX + 60, H + MY)
    p.lineTo(-MX - 60, H + MY)
    p.close()
    c.drawPath(p, P(col))


def palm(c, x, y, h, leaf="#3f7f4e", trunk="#7a5a3e", lean=20, seed=1, ink=None):
    r = random.Random(seed)
    tx, ty = x + lean, y - h
    p = quad((x, y), (x + lean * .2, y - h * .5), (tx, ty))
    w = h * .055
    if ink:
        c.drawPath(p, P(ink, 1, w + 6))
    c.drawPath(p, P(trunk, 1, w))
    for i in range(1, 12):
        u = i / 12
        px = (1 - u) ** 2 * x + 2 * (1 - u) * u * (x + lean * .2) + u * u * tx
        py = (1 - u) ** 2 * y + 2 * (1 - u) * u * (y - h * .5) + u * u * ty
        c.drawLine(px - w * .5, py, px + w * .5, py + 3, P("#000000", .16, 3))
    L = h * .42
    for i, an in enumerate((-172, -150, -122, -95, -62, -34, -10, 12, 192)):
        an += r.uniform(-7, 7)
        a = math.radians(an)
        ln = L * r.uniform(.85, 1.1)
        ex_, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * .62 + ln * .34
        mx_, my = tx + math.cos(a) * ln * .58, ty + math.sin(a) * ln * .82 - ln * .10
        q = skia.Path()
        n = 13
        up, dn = [], []
        for k in range(n + 1):
            u = k / n
            bx = (1 - u) ** 2 * tx + 2 * (1 - u) * u * mx_ + u * u * ex_
            by = (1 - u) ** 2 * ty + 2 * (1 - u) * u * my + u * u * ey
            ww = L * .15 * math.sin(math.pi * min(1, u * .92 + .10)) * (1 if k % 2 else .55)
            up.append((bx, by - ww * .5))
            dn.append((bx, by + ww))
        q = poly(up + dn[::-1])
        if ink:
            c.drawPath(q, P(ink, 1, 5))
        c.drawPath(q, P(shade(leaf, r.uniform(-.14, .14))))
    for dx in (-8, 6):
        c.drawCircle(tx + dx * h / 300, ty + 9 * h / 300, 8 * h / 300, P("#6b4a2f"))


def bush(c, x, y, s, col, seed=0):
    r = random.Random(seed)
    for i in range(6):
        c.drawCircle(x + (i - 2.5) * 34 * s, y - r.uniform(8, 30) * s, r.uniform(28, 42) * s, P(shade(col, r.uniform(-.12, .1))))


def kampung_house(c, x, y, s=1.0, lit=.8, col="#a9774f", roof="#8f9aa3"):
    """Small wooden house on stilts; (x, y) = ground centre."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sx in (-170, -60, 60, 170):
        rect(c, sx - 9, -78, 18, 78, "#5a3f2b")
        c.drawRect(skia.Rect.MakeXYWH(sx - 9, -78, 18, 78), P(INK, 1, 4))
    b = skia.Rect.MakeXYWH(-196, -262, 392, 188)
    c.drawRect(b, P(shader=lin((-196, 0), (196, 0), [shade(col, .1), col, shade(col, -.22)], [0, .5, 1])))
    for i in range(1, 20):
        c.drawLine(-196 + i * 20, -262, -196 + i * 20, -74, P("#000000", .20, 2.4))
    c.drawRect(b, P(INK, 1, 5.5))
    # door + window
    rect(c, -30, -214, 74, 140, "#5f3f2a")
    rect(c, -24, -208, 62, 134, mixc("#3a2a20", "#ffd37a", lit))
    c.drawRect(skia.Rect.MakeXYWH(-30, -214, 74, 140), P(INK, 1, 4.6))
    for wx in (-138, 98):
        rect(c, wx - 34, -212, 68, 64, mixc("#31404a", "#ffd37a", lit))
        c.drawLine(wx, -212, wx, -148, P(INK, 1, 4))
        c.drawLine(wx - 34, -180, wx + 34, -180, P(INK, 1, 4))
        c.drawRect(skia.Rect.MakeXYWH(wx - 34, -212, 68, 64), P(INK, 1, 4.6))
        for sg in (-1, 1):
            sh = poly([(wx + sg * 34, -214), (wx + sg * 58, -206), (wx + sg * 58, -152), (wx + sg * 34, -146)])
            shape(c, sh, "#6f4c33", INK, 4)
    # roof
    rf = poly([(-236, -254), (-150, -366), (150, -366), (236, -254)])
    c.drawPath(rf, P(shader=lin((0, -366), (0, -254), [shade(roof, .2), roof, shade(roof, -.2)], [0, .6, 1])))
    c.save()
    c.clipPath(rf, doAntiAlias=True)
    for i in range(-12, 13):
        c.drawLine(i * 13, -366, i * 20, -250, P("#000000", .20, 3))
    rect(c, 60, -326, 58, 44, "#a7602f", .85)
    rect(c, -140, -306, 46, 40, "#b98a56", .8)
    c.restore()
    c.drawPath(rf, P(INK, 1, 5.5))
    # stairs
    for i in range(4):
        rect(c, -30 - i * 3, -74 + i * 18, 74 + i * 6, 12, "#7a5638")
        c.drawRect(skia.Rect.MakeXYWH(-30 - i * 3, -74 + i * 18, 74 + i * 6, 12), P(INK, 1, 3.4))
    c.restore()


MOODS = {
    "day": dict(sky=["#9fd3ee", "#d8eef0", "#f6f3dc"], cloud=("#ffffff", .85), hill=["#a9cfc0", "#86b89a"], leaf="#4d9458",
                grass=["#8fc06a", "#6ea653"], road=["#e2c69a", "#cda876"], trunk="#8a6646", bush="#5c9f58", lit=.12),
    "rain": dict(sky=["#5f7387", "#8ea0ab", "#b4bfbf"], cloud=("#7d8d9b", .8), hill=["#7f959b", "#688283"], leaf="#3f6f54",
                 grass=["#6d9165", "#547a55"], road=["#a99478", "#8f7a60"], trunk="#64503f", bush="#4a7658", lit=.75),
    "dusk": dict(sky=["#4d4479", "#c76b75", "#ffb877"], cloud=("#f2a07e", .7), hill=["#8d5f7c", "#6a4a68"], leaf="#3d4f55",
                 grass=["#7c7b52", "#5f6547"], road=["#c79468", "#a87852"], trunk="#553c38", bush="#4b5a4c", lit=.95),
    "night": dict(sky=["#0f1836", "#22345f", "#3e5584"], cloud=("#33466f", .7), hill=["#263a60", "#1f3052"], leaf="#24465a",
                  grass=["#36566a", "#2a465b"], road=["#5d6681", "#4b5470"], trunk="#33394f", bush="#28495a", lit=1.0),
    "dawn": dict(sky=["#6fa3cf", "#f6c79a", "#fff0c9"], cloud=("#ffe3c0", .85), hill=["#b9b6ae", "#94a68c"], leaf="#4f8a5a",
                 grass=["#a4bf72", "#7fa75c"], road=["#eccb98", "#d6ad78"], trunk="#86644a", bush="#6c9f5d", lit=.3),
}


def kampung(c, mood, cx=W / 2, cy=H / 2, z=1.0, t=0.0, house=True, rot=0.0, lamp=None):
    """Kampung road; characters stand at y ~ 1262."""
    m = MOODS[mood]

    def far(k):
        sky(k, m["sky"], [0, .62, 1], y1=1150)
        if mood == "night":
            r = random.Random(4)
            for _ in range(90):
                k.drawCircle(r.uniform(-MX, W + MX), r.uniform(-MY, 760), r.uniform(1, 2.8), P("#ffffff", r.uniform(.2, .8)))
        if mood == "dawn":
            glow(k, 560, 1000, 760, "#fff0b8", .85)
            k.drawCircle(560, 1000, 86, P("#fffbe6"))
        if mood == "dusk":
            glow(k, 820, 1010, 560, "#ffc070", .8)
            k.drawCircle(820, 1010, 74, P("#ffe9b0"))

    def clouds(k):
        r = random.Random(11)
        cc, ca = m["cloud"]
        for i in range(8 if mood == "rain" else 5):
            cloud(k, r.uniform(-MX, W + MX), r.uniform(120, 720), r.uniform(.9, 1.9), cc, ca * r.uniform(.5, 1))

    def hl(k):
        hills(k, 1080, 190, m["hill"][0], 3)
        hills(k, 1130, 120, m["hill"][1], 8)

    def mid(k):
        for x, h, l, s in ((-150, 640, 60, 1), (70, 760, -46, 2), (1010, 700, -70, 3), (1210, 560, -30, 5)):
            palm(k, x, 1176, h, m["leaf"], m["trunk"], l, s)
        for x, s in ((-60, 1.3), (250, .9), (930, 1.25), (1180, 1.4)):
            bush(k, x, 1180, s, m["bush"], int(x))
        if house:
            kampung_house(k, 560, 1184, 1.02, m["lit"], mixc("#a9774f", m["sky"][1], .18 if mood != "night" else .45),
                          mixc("#8f9aa3", m["sky"][0], .25))
            if m["lit"] > .5:
                glow(k, 560, 1050, 330, "#ffc873", .42)

    def near(k):
        g = spline([(-MX - 40, 1186), (120, 1172), (430, 1184), (760, 1174), (1100, 1186), (W + MX + 40, 1176)])
        g.lineTo(W + MX + 40, H + MY)
        g.lineTo(-MX - 40, H + MY)
        g.close()
        k.drawPath(g, P(shader=lin((0, 1172), (0, 1500), m["grass"])))
        r = random.Random(6)
        for i in range(170):
            x, y = r.uniform(-MX, W + MX), r.uniform(1180, 1205)
            k.drawLine(x, y, x + r.uniform(-7, 7), y - r.uniform(8, 20), P(shade(m["grass"][r.randint(0, 1)], r.uniform(-.2, .15)), 1, 3))
        rd = spline([(-MX - 40, 1226), (200, 1218), (560, 1226), (900, 1218), (W + MX + 40, 1228)])
        rd2 = [(W + MX + 40, 1400), (900, 1388), (560, 1398), (200, 1386), (-MX - 40, 1400)]
        for q in rd2:
            rd.lineTo(*q)
        rd.close()
        k.drawPath(rd, P(shader=lin((0, 1218), (0, 1400), m["road"])))
        for i in range(60):
            x, y = r.uniform(-MX, W + MX), r.uniform(1236, 1384)
            oval(k, x, y, r.uniform(5, 18), r.uniform(2, 5), shade(m["road"][1], r.uniform(-.2, .22)), .7)
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1392, W + MX, H + MY), P(shader=lin((0, 1392), (0, H + MY), [C(m["grass"][1]), C(shade(m["grass"][1], -.45))])))
        for i in range(420):
            x, y = r.uniform(-MX, W + MX), r.uniform(1400, H + MY)
            u = (y - 1400) / 650
            k.drawLine(x, y, x + r.uniform(-12, 12), y - r.uniform(14, 34) * (1 + u), P(shade(m["grass"][1], r.uniform(-.42, .06) - u * .2), 1, 3 + 2 * u))
        if mood in ("rain", "night"):
            for x, y, rx in ((190, 1330, 120), (690, 1352, 150), (980, 1300, 84), (-90, 1340, 100)):
                oval(k, x, y, rx, rx * .13, shade(m["sky"][1], .12), .55)
                oval(k, x - rx * .2, y - 2, rx * .5, rx * .05, "#ffffff", .22)

    with cam(c, cx, cy, z, rot, .12):
        bg(c, ("kf", mood), far)
    with cam(c, cx - t * 5, cy, z, rot, .25):
        bg(c, ("kc", mood), clouds)
    with cam(c, cx, cy, z, rot, .35):
        bg(c, ("kh", mood), hl)
    with cam(c, cx, cy, z, rot, .72):
        bg(c, ("km", mood, house), mid)
    with cam(c, cx, cy, z, rot):
        bg(c, ("kn", mood), near)


def street_lamp(c, x, y, h=620, on=1.0, f=1, col="#3a4256", glowc="#ffd98a"):
    c.drawLine(x, y, x, y - h, P(INK, 1, 20))
    c.drawLine(x, y, x, y - h, P(col, 1, 11))
    c.drawPath(quad((x, y - h), (x + f * 10, y - h - 60), (x + f * 92, y - h - 58)), P(INK, 1, 17))
    c.drawPath(quad((x, y - h), (x + f * 10, y - h - 60), (x + f * 92, y - h - 58)), P(col, 1, 9))
    hd = poly([(x + f * 74, y - h - 68), (x + f * 158, y - h - 60), (x + f * 150, y - h - 36), (x + f * 84, y - h - 38)])
    shape(c, hd, col, INK, 5)
    rect(c, min(x + f * 88, x + f * 146), y - h - 40, 58, 9, mixc("#8a90a0", "#fff4cf", on), r=4)


def lamp_light(c, x, y, h=620, on=1.0, f=1, glowc="#ffd98a", spread=270):
    lx, ly = x + f * 117, y - h - 34
    glow(c, lx, ly, 230, glowc, .85 * on)
    cone = poly([(lx - 26, ly), (lx + 26, ly), (lx + spread, y + 26), (lx - spread, y + 26)])
    c.drawPath(cone, P(shader=lin((0, ly), (0, y + 26), [C(glowc, .40 * on), C(glowc, .06 * on)]), blend=ADD, blur=14))
    glow(c, lx, y + 14, spread * 1.05, glowc, .34 * on, sy=.16)


# ------------------------------------------------------------------ poor house interior
def hut(c, cx=W / 2, cy=H / 2, z=1.0, t=0.0, night=True, rain_out=True, rot=0.0):
    """Leaking wooden house. Wall/floor line y=1120, characters at ~1250."""
    wall, floor = ("#8c6343", "#a87a52")

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1130), P(shader=lin((0, 100), (0, 1130), ["#6d4a33", wall, "#7a5439"], [0, .55, 1])))
        r = random.Random(2)
        x = -MX
        while x < W + MX:
            w = r.uniform(58, 86)
            rect(k, x, 330, w, 800, shade(wall, r.uniform(-.16, .12)), .75)
            k.drawLine(x, 330, x, 1130, P("#2e1e15", .85, 5))
            for _ in range(3):
                yy = r.uniform(380, 1080)
                k.drawPath(spline([(x + w * .3, yy), (x + w * .5, yy + 26), (x + w * .42, yy + 60)]), P("#3f2a1c", .35, 3))
            if r.random() < .5:
                yy = r.uniform(420, 1050)
                k.drawOval(skia.Rect.MakeLTRB(x + w * .5 - 7, yy - 10, x + w * .5 + 7, yy + 10), P("#3a2619", .65))
            for yy in (356, 1096):
                k.drawCircle(x + w / 2, yy, 3, P("#2a1b12", .8))
            x += w
        # roof: zinc sheets on rafters
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 300), P(shader=lin((0, -MY), (0, 300), ["#3c4650", "#6f7d88"])))
        for i in range(-10, 50):
            xx = i * 34 - 120
            k.drawLine(540 + (xx - 540) * 1.5, -MY, xx, 300, P("#2b343c", .55, 6))
            k.drawLine(540 + (xx - 528) * 1.5, -MY, xx + 12, 300, P("#a7b4bd", .30, 4))
        for px, py, pw, ph, pc in ((140, 60, 170, 120, "#93582f"), (700, 130, 190, 110, "#a06a3a"), (430, -40, 130, 90, "#7f8c96")):
            rect(k, px, py, pw, ph, pc, .72)
        for y, hh in ((292, 40), (120, 26)):
            rect(k, -MX, y, W + 2 * MX, hh, "#54382a")
            k.drawLine(-MX, y, W + MX, y, P(INK, 1, 5))
            k.drawLine(-MX, y + hh, W + MX, y + hh, P(INK, 1, 5))
        for x_ in (-40, 1100):
            rect(k, x_, 300, 42, 830, "#5f412f")
            k.drawLine(x_, 300, x_, 1130, P(INK, 1, 5))
            k.drawLine(x_ + 42, 300, x_ + 42, 1130, P(INK, 1, 5))
        # floor
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1126, W + MX, H + MY), P(shader=lin((0, 1126), (0, H), [shade(floor, -.12), floor, "#5f412c"], [0, .3, 1])))
        for i in range(-16, 30):
            xx = i * 92 - 150
            k.drawLine(540 + (xx - 540) * .82, 1128, 540 + (xx - 540) * 1.7, H + MY, P("#3a2618", .6, 5))
        for yy in (1196, 1300, 1444, 1640):
            k.drawLine(-MX, yy, W + MX, yy, P("#3a2618", .20, 4))
        rect(k, -MX, 1112, W + 2 * MX, 18, "#54382a")
        k.drawLine(-MX, 1130, W + MX, 1130, P(INK, 1, 6))
        # calendar, wedding photo, shelf, hanging clothes
        k.save()
        k.translate(338, 560)
        k.rotate(-2)
        shp = skia.Rect.MakeXYWH(-52, -66, 104, 132)
        k.drawRect(shp, P("#f6efdd"))
        rect(k, -52, -66, 104, 30, "#c5473d")
        for i in range(20):
            rect(k, -42 + (i % 5) * 19, -26 + (i // 5) * 21, 10, 10, "#8a8478" if i % 7 else "#c5473d", .8)
        k.drawRect(shp, P(INK, 1, 4))
        k.restore()
        rect(k, 720, 640, 270, 16, "#5b3c29")
        k.drawRect(skia.Rect.MakeXYWH(720, 640, 270, 16), P(INK, 1, 4))
        for i, (cc, ww, hh) in enumerate((("#c96b4a", 38, 62), ("#d9b45a", 44, 48), ("#6e9a7d", 34, 70), ("#b8c3cb", 46, 40))):
            xx = 736 + i * 62
            rect(k, xx, 640 - hh, ww, hh, cc, r=6)
            k.drawRoundRect(skia.Rect.MakeXYWH(xx, 640 - hh, ww, hh), 6, 6, P(INK, 1, 4))
        photo(k, 860, 500, 1.0)

    def window(k):
        rect(k, 96, 470, 160, 200, "#1d2c4c" if night else "#9fb7c4")
        if night:
            k.drawRect(skia.Rect.MakeXYWH(96, 470, 160, 200), P(shader=lin((0, 470), (0, 670), ["#16233f", "#3c5580"])))

    with cam(c, cx, cy, z, rot):
        bg(c, "hut", base)
        window(c)
        if rain_out:
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(96, 470, 160, 200))
            rain(c, t, 1.3, .8, .14, 9, y1=900)
            c.restore()
        c.drawLine(176, 470, 176, 670, P("#4a3122", 1, 9))
        c.drawLine(96, 570, 256, 570, P("#4a3122", 1, 9))
        c.drawRect(skia.Rect.MakeXYWH(96, 470, 160, 200), P(INK, 1, 16))
        c.drawRect(skia.Rect.MakeXYWH(96, 470, 160, 200), P("#6f4c33", 1, 9))


def photo(k, x, y, s=1.0, dim=0.0):
    """Framed wedding photo (two tiny stick heads + heart)."""
    k.save()
    k.translate(x, y)
    k.scale(s, s)
    rect(k, -60, -48, 120, 96, "#c89b4a", r=4)
    rect(k, -49, -38, 98, 76, "#f3e3c8")
    k.drawCircle(-18, -4, 14, P(SKINP))
    k.drawCircle(-18, -4, 14, P(INK, 1, 3.4))
    k.drawPath(quad((-31, -6), (-18, -26), (-5, -6)), P("#2b2421", 1, 7))
    k.drawCircle(18, 0, 16, P("#f2a3ae"))
    k.drawCircle(18, 0, 16, P(INK, 1, 3.4))
    k.drawCircle(18, 1, 10, P(SKINP))
    rect(k, -30, 12, 24, 26, "#ffffff")
    rect(k, 6, 16, 24, 22, "#f8d9de")
    for hx, sm in ((-18, 1), (18, 1)):
        k.drawPath(quad((hx - 5, 3), (hx, 8), (hx + 5, 3)), P(INK, 1, 2))
        k.drawCircle(hx - 4, -3, 1.5, P(INK))
        k.drawCircle(hx + 4, -3, 1.5, P(INK))
    heart(k, 0, -26, 6)
    k.drawRect(skia.Rect.MakeXYWH(-60, -48, 120, 96), P(INK, 1, 4.6))
    k.restore()


SKINP = "#fff7ec"


def bulb(c, x, y, L=230, t=0.0, on=1.0, sw=1.0):
    """Hanging bulb; returns bulb position."""
    a = math.radians(2.6 * sw * math.sin(t * 1.25))
    bx, by = x + math.sin(a) * L, y + math.cos(a) * L
    c.drawLine(x, y, bx, by, P(INK, 1, 5))
    rect(c, bx - 11, by - 4, 22, 22, "#3a3a42", r=4)
    p = skia.Path()
    p.moveTo(bx - 10, by + 18)
    p.cubicTo(bx - 32, by + 42, bx - 18, by + 74, bx, by + 74)
    p.cubicTo(bx + 18, by + 74, bx + 32, by + 42, bx + 10, by + 18)
    p.close()
    shape(c, p, mixc("#8c8a80", "#fff1b0", on), INK, 4.5)
    return bx, by + 48


def bulb_light(c, bx, by, on=1.0, r=760, col="#ffbf66"):
    glow(c, bx, by, r, col, .42 * on)
    glow(c, bx, by, 150, "#fff0b8", .85 * on)


def mat(c, x, y, w, h):
    """Woven mat in perspective."""
    p = poly([(x - w * .43, y - h / 2), (x + w * .43, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)])
    c.drawPath(p, P("#d8b26a"))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    for i in range(-12, 13):
        c.drawLine(x + i * w * .036, y - h / 2, x + i * w * .042, y + h / 2, P("#b0504a" if i % 4 == 0 else "#bb9149", .75, 5))
    for j in range(1, 6):
        yy = y - h / 2 + h * (j / 6) ** 1.15
        c.drawLine(x - w / 2, yy, x + w / 2, yy, P("#4f8a6b" if j % 2 else "#bb9149", .55, 4))
    c.restore()
    c.drawPath(p, P(INK, 1, 5))


# ------------------------------------------------------------------ construction site
def site(c, cx=W / 2, cy=H / 2, z=1.0, t=0.0):
    def far(k):
        sky(k, ["#ff9a52", "#ffc67a", "#fff0c4"], [0, .55, 1], y1=1120)
        glow(k, 760, 470, 700, "#fff3b0", .9)
        k.drawCircle(760, 470, 104, P("#fffceb"))
        r = random.Random(5)
        x = -MX
        while x < W + MX:
            w, h = r.uniform(70, 150), r.uniform(120, 420)
            rect(k, x, 1130 - h, w, h + 60, "#e79b63", .75)
            x += w + r.uniform(0, 24)

    def crane(k):
        cc = "#9c5a3a"
        for a, b in (((250, 1140), (250, 250)), ((290, 1140), (290, 250))):
            k.drawLine(*a, *b, P(cc, 1, 7))
        for i in range(22):
            y = 1140 - i * 41
            k.drawLine(250, y, 290, y - 41, P(cc, 1, 4))
            k.drawLine(290, y, 250, y - 41, P(cc, 1, 4))
        k.drawLine(60, 250, 800, 250, P(cc, 1, 8))
        k.drawLine(110, 212, 740, 236, P(cc, 1, 4))
        for i in range(18):
            k.drawLine(80 + i * 40, 250, 100 + i * 40, 230, P(cc, 1, 3.4))
        k.drawLine(270, 160, 270, 250, P(cc, 1, 9))
        k.drawLine(270, 160, 740, 240, P(cc, 1, 3.4))
        k.drawLine(270, 160, 80, 248, P(cc, 1, 3.4))
        rect(k, 62, 250, 74, 48, cc)
        k.drawLine(660, 250, 660, 520, P(cc, 1, 3))
        rect(k, 610, 520, 100, 16, cc)

    def build(k):
        con, dk = "#c9b8a4", "#9b8a78"
        for f in range(4):
            y = 1130 - f * 210
            for x in (690, 880, 1070, 1250):
                rect(k, x, y - 210, 42, 210, con)
                rect(k, x + 27, y - 210, 15, 210, dk)
                k.drawRect(skia.Rect.MakeXYWH(x, y - 210, 42, 210), P(INK, 1, 5))
            rect(k, 640, y - 228, 720, 34, con)
            rect(k, 640, y - 206, 720, 12, dk)
            k.drawRect(skia.Rect.MakeXYWH(640, y - 228, 720, 34), P(INK, 1, 5))
        for x in range(700, 1330, 24):
            k.drawLine(x, 292, x + (x % 3 - 1) * 4, 236, P("#8b4a30", 1, 5))
        # scaffolding
        for x in (560, 640):
            k.drawLine(x, 1140, x, 300, P(INK, 1, 13))
            k.drawLine(x, 1140, x, 300, P("#5b9a8f", 1, 6))
        for y in range(360, 1140, 130):
            k.drawLine(540, y, 670, y, P(INK, 1, 17))
            k.drawLine(540, y, 670, y, P("#b98a4c", 1, 10))
            k.drawLine(560, y + 130 if y < 1010 else 1140, 640, y, P("#5b9a8f", 1, 5))

    def near(k):
        g = spline([(-MX - 40, 1140), (120, 1124), (420, 1140), (760, 1126), (1100, 1140), (W + MX + 40, 1130)])
        g.lineTo(W + MX + 40, H + MY)
        g.lineTo(-MX - 40, H + MY)
        g.close()
        k.drawPath(g, P(shader=lin((0, 1124), (0, H), ["#e7bf82", "#cf9c5f", "#8f6238"], [0, .35, 1])))
        r = random.Random(3)
        for i in range(260):
            x, y = r.uniform(-MX, W + MX), r.uniform(1150, H + MY)
            u = (y - 1150) / 800
            oval(k, x, y, r.uniform(4, 13) * (1 + u), r.uniform(2, 5) * (1 + u), "#8d5f36" if i % 2 else "#f2d3a0", .55)
        # bricks + sacks
        for row in range(4):
            for i in range(5 - row):
                x = -30 + i * 66 + row * 33
                rect(k, x, 1172 - row * 34, 62, 31, "#c8643f" if (i + row) % 2 else "#b45533")
                k.drawRect(skia.Rect.MakeXYWH(x, 1172 - row * 34, 62, 31), P(INK, 1, 4))
        for sx, sy, a in ((930, 1190, 0), (1060, 1196, 2), (990, 1146, -2)):
            sack(k, sx, sy, .92, a)

    with cam(c, cx, cy, z, 0, .12):
        bg(c, "sitef", far)
    with cam(c, cx, cy, z, 0, .3):
        bg(c, "sitec", crane)
    with cam(c, cx, cy, z, 0, .62):
        bg(c, "siteb", build)
    with cam(c, cx, cy, z):
        bg(c, "siten", near)


# ------------------------------------------------------------------ city
def skyline(k, y, seed, col, lit, hmin, hmax, win="#ffd98a", wa=.8, ww=(90, 170)):
    r = random.Random(seed)
    x = -MX - 20
    while x < W + MX:
        w, h = r.uniform(*ww), r.uniform(hmin, hmax)
        rect(k, x, y - h, w, h + 40, shade(col, r.uniform(-.12, .08)))
        if r.random() < .4:
            rect(k, x + w * .3, y - h - 26, w * .3, 28, shade(col, -.06))
            k.drawLine(x + w * .45, y - h - 26, x + w * .45, y - h - 70, P(shade(col, -.06), 1, 4))
        n = int((w - 20) // 24)
        for i in range(n):
            for j in range(int((h - 24) // 34)):
                if r.random() < lit:
                    rect(k, x + 14 + i * 24, y - h + 18 + j * 34, 12, 18, win, wa * r.uniform(.45, 1))
        x += w + r.uniform(-4, 10)


def city(c, cx=W / 2, cy=H / 2, z=1.0, t=0.0, rot=0.0, mode="rain"):
    """Wet street in front of the husband's company. Characters at y ~ 1262."""
    cl = dict(rain=dict(sky=["#1c2747", "#3a4d78", "#6d7ea3"], a="#2f4169", b="#263659", side=["#7f8dab", "#5e6b8c"], road=["#39435f", "#252d45"]),
              end=dict(sky=["#4d6693", "#c79a9d", "#ffd9a6"], a="#6c7899", b="#59658a", side=["#a9a8b6", "#8a8aa2"], road=["#6a6c86", "#474a66"]))[mode]

    def far(k):
        sky(k, cl["sky"], [0, .6, 1], y1=1150)
        r = random.Random(8)
        for i in range(8):
            cloud(k, r.uniform(-MX, W + MX), r.uniform(60, 620), r.uniform(1.1, 2.1), mixc(cl["sky"][0], cl["sky"][1], .7), .55)

    def s1(k):
        skyline(k, 1160, 4, cl["a"], .30, 320, 800, wa=.6)

    def s2(k):
        skyline(k, 1170, 9, cl["b"], .42, 180, 520)

    def office(k):
        # glass office on the right half
        x0, y0 = 560, -MY
        k.drawRect(skia.Rect.MakeLTRB(x0, y0, W + MX, 1186), P(shader=lin((x0, 0), (W + MX, 0), ["#4a5f8c", "#33456e", "#2a395c"], [0, .5, 1])))
        r = random.Random(12)
        for j in range(8):
            for i in range(6):
                xx, yy = x0 + 26 + i * 124, y0 + 20 + j * 118
                on = r.random() < .42
                k.drawRect(skia.Rect.MakeXYWH(xx, yy, 108, 98), P(shader=lin((xx, yy), (xx + 108, yy + 98),
                           ["#ffe0a0", "#e9b96a"] if on else ["#6d86b5", "#3d5282"])))
                if not on:
                    k.drawPath(poly([(xx + 14, yy + 98), (xx + 58, yy), (xx + 82, yy), (xx + 38, yy + 98)]), P("#ffffff", .13))
                k.drawRect(skia.Rect.MakeXYWH(xx, yy, 108, 98), P("#1a2440", 1, 5))
        # sign + canopy
        rect(k, x0 - 34, 812, W + MX - x0 + 34, 86, "#1c2440")
        k.drawRect(skia.Rect.MakeLTRB(x0 - 34, 812, W + MX, 898), P(INK, 1, 6))
        rect(k, x0 - 34, 892, W + MX - x0 + 34, 8, "#d9ac45")
        text(k, "SYARIKAT", 822, 868, font("Poppins-Bold", 35), "#ffe2a0")
        # lobby
        k.drawRect(skia.Rect.MakeLTRB(x0 + 10, 902, W + MX, 1186), P(shader=lin((0, 902), (0, 1186), ["#ffe7b5", "#f3c57e"])))
        for xx in (x0 + 10, x0 + 160, x0 + 310, x0 + 460, x0 + 610):
            rect(k, xx - 8, 902, 16, 284, "#26304f")
        for xx in (x0 + 160, x0 + 310):
            rect(k, xx + 12, 1030, 8, 70, "#d9ac45", r=4)
        rect(k, x0 + 176, 912, 120, 266, "#ffffff", .18)
        k.drawLine(x0, y0, x0, 1186, P(INK, 1, 7))

    def near(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1178, W + MX, 1330), P(shader=lin((0, 1178), (0, 1330), cl["side"])))
        for i in range(-12, 26):
            xx = i * 96
            k.drawLine(540 + (xx - 540) * .92, 1180, 540 + (xx - 540) * 1.14, 1330, P("#2a3350", .35, 4))
        k.drawLine(-MX, 1246, W + MX, 1246, P("#2a3350", .28, 4))
        rect(k, -MX, 1326, W + 2 * MX, 26, "#b9c0d2")
        k.drawLine(-MX, 1326, W + MX, 1326, P(INK, .8, 4))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1350, W + MX, H + MY), P(shader=lin((0, 1350), (0, H), cl["road"])))
        k.drawLine(-MX, 1352, W + MX, 1352, P(INK, .8, 5))
        r = random.Random(2)
        for i in range(26):
            x, y = r.uniform(-MX, W + MX), r.uniform(1380, H + 60)
            rx = r.uniform(60, 190)
            oval(k, x, y, rx, rx * .12, "#8fa3cf", .13)
        for i in range(-3, 9):
            k.drawPath(poly([(i * 230, 1640), (i * 230 + 130, 1640), (i * 230 + 118, 1664), (i * 230 - 16, 1664)]), P("#e8e4cf", .5))

    with cam(c, cx, cy, z, rot, .10):
        bg(c, ("cf", mode), far)
    with cam(c, cx, cy, z, rot, .28):
        bg(c, ("c1", mode), s1, blur=2.2)
    with cam(c, cx, cy, z, rot, .5):
        bg(c, ("c2", mode), s2)
    with cam(c, cx, cy, z, rot):
        bg(c, "coff", office)
        bg(c, ("cn", mode), near)


def city_glow(c, a=1.0):
    glow(c, 820, 1080, 520, "#ffcf87", .30 * a)
    glow(c, 820, 1236, 520, "#ffcf87", .30 * a, sy=.20)


# ------------------------------------------------------------------ mansion
def mansion(c, cx=W / 2, cy=H / 2, z=1.0, t=0.0, rot=0.0):
    """Cold, rich dining hall seen from the side. Characters at y ~ 1262."""
    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1180), P(shader=lin((0, -MY), (0, 1180), ["#1f2a49", "#33436c", "#3d4f7c"], [0, .5, 1])))
        for x in (-150, 250, 650, 1050):
            # tall window + curtains
            wx = x + 50
            wd = skia.Path()
            wd.moveTo(wx, 1010)
            wd.lineTo(wx, 420)
            wd.arcTo(skia.Rect.MakeXYWH(wx, 320, 200, 200), 180, 180, False)
            wd.lineTo(wx + 200, 1010)
            wd.close()
            k.drawPath(wd, P(shader=lin((0, 320), (0, 1010), ["#0f1a38", "#2b4478", "#5877ab"], [0, .6, 1])))
            r = random.Random(x + 7)
            for _ in range(14):
                k.drawCircle(wx + r.uniform(10, 190), r.uniform(360, 800), r.uniform(1, 2.4), P("#ffffff", .5))
            k.drawLine(wx + 100, 320, wx + 100, 1010, P("#d6dcec", 1, 7))
            for yy in (520, 690, 860):
                k.drawLine(wx, yy, wx + 200, yy, P("#d6dcec", 1, 6))
            k.drawPath(wd, P("#e9edf7", 1, 14))
            k.drawPath(wd, P(INK, 1, 3))
            for sg, bx in ((1, wx - 26), (-1, wx + 226)):
                cu = skia.Path()
                cu.moveTo(bx, 290)
                cu.lineTo(bx + sg * 78, 290)
                cu.cubicTo(bx + sg * 70, 520, bx + sg * 26, 640, bx + sg * 22, 740)
                cu.cubicTo(bx + sg * 40, 860, bx + sg * 46, 980, bx + sg * 48, 1090)
                cu.lineTo(bx - sg * 8, 1090)
                cu.close()
                shape(k, cu, "#6a2f4c", INK, 4.6)
                for q in (18, 40):
                    k.drawLine(bx + sg * q, 300, bx + sg * q * .45, 730, P("#3f1a30", .6, 4))
                rect(k, bx - 6 if sg > 0 else bx - 30, 728, 36, 14, "#d9ac45", r=5)
        rect(k, -MX, 262, W + 2 * MX, 34, "#e4e8f3")
        k.drawLine(-MX, 262, W + MX, 262, P(INK, 1, 4))
        k.drawLine(-MX, 296, W + MX, 296, P(INK, 1, 4))
        rect(k, -MX, 1086, W + 2 * MX, 94, "#dfe4f1")
        for i in range(-3, 12):
            k.drawRect(skia.Rect.MakeXYWH(i * 140, 1102, 116, 60), P("#aab4cd", 1, 4))
        k.drawLine(-MX, 1086, W + MX, 1086, P(INK, 1, 5))
        # marble floor
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1180, W + MX, H + MY), P(shader=lin((0, 1180), (0, H), ["#8d9ac0", "#5c6a95", "#2a3458"], [0, .35, 1])))
        for i in range(-14, 28):
            xx = i * 120 - 60
            k.drawLine(540 + (xx - 540) * .8, 1180, 540 + (xx - 540) * 1.9, H + MY, P("#e7ecfa", .20, 4))
        for yy in (1224, 1292, 1392, 1540, 1750):
            k.drawLine(-MX, yy, W + MX, yy, P("#e7ecfa", .17, 4))
        k.drawLine(-MX, 1180, W + MX, 1180, P(INK, 1, 5))
        for x in (50, 450, 850):          # moonlight on floor
            k.drawPath(poly([(x + 60, 1184), (x + 230, 1184), (x + 160, 1520), (x - 110, 1520)]), P("#bcd2ff", .10))

    with cam(c, cx, cy, z, rot):
        bg(c, "mans", base)


def chandelier(c, x, y, s=1.0, t=0.0, on=1.0, L=170):
    c.save()
    c.translate(x, y)
    c.rotate(.7 * math.sin(t * .8))
    c.scale(s, s)
    c.drawLine(0, -40, 0, L, P(INK, 1, 9))
    c.drawLine(0, -40, 0, L, P("#d9ac45", 1, 4))
    for r0, y0, n in ((150, L + 40, 7), (92, L - 8, 5)):
        c.drawPath(quad((-r0, y0), (0, y0 + 62), (r0, y0)), P(INK, 1, 12))
        c.drawPath(quad((-r0, y0), (0, y0 + 62), (r0, y0)), P("#d9ac45", 1, 6))
        for i in range(n):
            u = i / (n - 1) * 2 - 1
            xx, yy = u * r0, y0 + 31 * (1 - u * u)
            rect(c, xx - 6, yy - 30, 12, 28, "#fff7dd")
            c.drawRect(skia.Rect.MakeXYWH(xx - 6, yy - 30, 12, 28), P(INK, 1, 3))
            oval(c, xx, yy - 40, 6, 11, mixc("#777777", "#ffe08a", on))
            c.drawLine(xx, yy + 4, xx, yy + 26, P("#dfeaff", .9, 4))
            c.drawCircle(xx, yy + 30, 5, P("#ffffff", .95))
    c.restore()
    if on > .02:
        glow(c, x, y + (L + 20) * s, 420 * s, "#ffe2a4", .34 * on)


# ------------------------------------------------------------------ theatre stage (hook)
def stage(c, spots):
    """Black stage with soft spotlights; spots = [(x, colour, intensity, radius)]."""
    def f(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (0, H), ["#0b0c18", "#171a2d", "#0a0b15"], [0, .62, 1])))
        for i in range(-3, 14):
            x = i * 110
            k.drawRect(skia.Rect.MakeXYWH(x, -MY, 110, 1310), P(shader=lin((x, 0), (x + 110, 0), [C("#20243d", .75), C("#0d0f1c", .75), C("#20243d", .75)], [0, .55, 1])))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1180, W + MX, H + MY), P(shader=lin((0, 1180), (0, 1620), ["#2b2f4c", "#12141f"])))
        for i in range(-14, 28):
            xx = i * 120
            k.drawLine(540 + (xx - 540) * .8, 1180, 540 + (xx - 540) * 1.9, H + MY, P("#000000", .35, 4))
    bg(c, "stage", f)
    for x, col, a, r in spots:
        if a <= .01:
            continue
        cone = poly([(x - 40, -80), (x + 40, -80), (x + r, 1290), (x - r, 1290)])
        c.drawPath(cone, P(shader=lin((0, -80), (0, 1290), [C(col, .30 * a), C(col, .10 * a)]), blend=ADD, blur=16))
        glow(c, x, 1276, r * 1.25, col, .75 * a, sy=.22)


# ------------------------------------------------------------------ paper grain, cinema bars
def grain(c, a=.10):
    def f(k):
        n = skia.PerlinNoiseShader.MakeFractalNoise(.75, .75, 2, 7)
        k.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=n, ColorFilter=tint(1, 1, 1, sat=0)))
    baked(c, "grain", f, a=a, blend=SOFTL)
