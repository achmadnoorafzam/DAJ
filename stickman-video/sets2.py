"""Story-specific sets: stall / shop / company, pawn shop, endless dining table, ironing room, kitchen."""
from sets import *


# ------------------------------------------------------------------ business growth
def stall(c, x, y, t=0.0):
    """Little fritter stall; the family's old red umbrella is its only roof."""
    umbrella(c, x + 96, y - 212, 1.72, 4 + 1.2 * math.sin(t * 1.3), "old", pole=196)
    c.drawLine(x + 96, y - 230, x + 92, y, P(INK, 1, 14))
    c.drawLine(x + 96, y - 230, x + 92, y, P("#cfd3da", 1, 7))
    for wx in (x - 128, x + 128):
        c.drawCircle(wx, y - 22, 24, P(INK))
        c.drawCircle(wx, y - 22, 14, P("#b98a4c"))
    b = skia.Rect.MakeXYWH(x - 172, y - 168, 344, 130)
    c.drawRect(b, P(shader=lin((0, y - 168), (0, y - 38), ["#c98f56", "#a26c3d"])))
    for i in range(1, 9):
        c.drawLine(x - 172 + i * 38, y - 168, x - 172 + i * 38, y - 38, P("#000000", .2, 3))
    c.drawRect(b, P(INK, 1, 6))
    rect(c, x - 118, y - 142, 236, 72, "#fff3d6", r=8)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 118, y - 142, 236, 72), 8, 8, P(INK, 1, 5))
    text(c, "GERAI", x, y - 90, font("Baloo2-ExtraBold", 54), "#c5333c")
    rect(c, x - 186, y - 184, 372, 20, "#8a5a33")
    c.drawRect(skia.Rect.MakeXYWH(x - 186, y - 184, 372, 20), P(INK, 1, 5))
    # wok + fritters
    k = skia.Path()
    k.moveTo(x - 150, y - 206)
    k.quadTo(x - 100, y - 166, x - 50, y - 206)
    k.close()
    shape(c, k, "#3c4048", INK, 5)
    for i in range(4):
        oval(c, x - 128 + i * 19, y - 208 - (i % 2) * 5, 13, 7, "#e9a63c")
        c.drawOval(skia.Rect.MakeLTRB(x - 141 + i * 19, y - 215 - (i % 2) * 5, x - 115 + i * 19, y - 201 - (i % 2) * 5), P(INK, 1, 3))
    steam(c, x - 100, y - 226, t, 1.1, .55)
    plate(c, x + 26, y - 192, .62, None)
    for i in range(3):
        oval(c, x + 10 + i * 16, y - 200, 11, 6, "#e9a63c")


def shop(c, x, y, t=0.0):
    """Two-storey shophouse."""
    w = 560
    b = skia.Rect.MakeXYWH(x - w / 2, y - 640, w, 640)
    c.drawRect(b, P(shader=lin((x - w / 2, 0), (x + w / 2, 0), ["#f3d9a4", "#e9c583", "#c99a5a"], [0, .6, 1])))
    c.drawRect(b, P(INK, 1, 7))
    for wx in (-168, 0, 168):
        rect(c, x + wx - 52, y - 590, 104, 150, "#7fb6cf")
        c.drawPath(poly([(x + wx - 30, y - 440), (x + wx + 10, y - 590), (x + wx + 34, y - 590), (x + wx - 6, y - 440)]), P("#ffffff", .3))
        c.drawRect(skia.Rect.MakeXYWH(x + wx - 52, y - 590, 104, 150), P(INK, 1, 6))
        c.drawLine(x + wx, y - 590, x + wx, y - 440, P(INK, 1, 5))
        for sg in (-1, 1):
            rect(c, x + wx + (52 if sg > 0 else -78), y - 590, 26, 150, "#4f8a6b")
            c.drawRect(skia.Rect.MakeXYWH(x + wx + (52 if sg > 0 else -78), y - 590, 26, 150), P(INK, 1, 5))
    rect(c, x - w / 2 - 14, y - 664, w + 28, 32, "#b0503a")
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 - 14, y - 664, w + 28, 32), P(INK, 1, 6))
    rect(c, x - 236, y - 418, 472, 88, "#c5333c", r=10)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 236, y - 418, 472, 88), 10, 10, P(INK, 1, 6))
    text(c, "KEDAI", x, y - 350, font("Baloo2-ExtraBold", 74), "#fff3d6", track=8)
    n = 9
    for i in range(n):
        a = x - w / 2 - 20 + i * (w + 40) / n
        q = skia.Path()
        q.moveTo(a + 8, y - 318)
        q.lineTo(a + (w + 40) / n + (0 if i == n - 1 else 8), y - 318)
        q.lineTo(a + (w + 40) / n, y - 256)
        q.quadTo(a + (w + 40) / n / 2, y - 226, a, y - 256)
        q.close()
        shape(c, q, "#e2474d" if i % 2 == 0 else "#fff7e6", INK, 4.6)
    rect(c, x - 250, y - 232, 500, 232, "#5a3b2b")
    rect(c, x - 244, y - 226, 488, 226, None, paint=P(shader=lin((0, y - 226), (0, y), ["#ffe0a0", "#e7ab5f"])))
    for i in range(4):
        rect(c, x - 220 + i * 114, y - 206, 92, 10, "#8a5a33")
        for j in range(4):
            oval(c, x - 206 + i * 114 + j * 21, y - 216, 8, 10, ["#ef6a5a", "#6e9a7d", "#d9b45a", "#4f93c9"][(i + j) % 4])
    c.drawRect(skia.Rect.MakeXYWH(x - 250, y - 232, 500, 232), P(INK, 1, 6))
    glow(c, x, y - 120, 300, "#ffcf87", .28)


def tower(c, x, y, h=1700, w=600):
    b = skia.Rect.MakeXYWH(x - w / 2, y - h, w, h)
    c.drawRect(b, P(shader=lin((x - w / 2, 0), (x + w / 2, 0), ["#6d8fc7", "#4569a6", "#2c4678"], [0, .5, 1])))
    r = random.Random(3)
    rows, cols = int((h - 330) // 92), 6
    for j in range(rows):
        for i in range(cols):
            xx, yy = x - w / 2 + 26 + i * (w - 40) / cols, y - h + 150 + j * 92
            ww = (w - 40) / cols - 14
            lit = r.random() < .22
            c.drawRect(skia.Rect.MakeXYWH(xx, yy, ww, 72), P(shader=lin((xx, yy), (xx + ww, yy + 72), ["#ffe7ad", "#f0c273"] if lit else ["#cfe6ff", "#7fa9da"])))
            c.drawPath(poly([(xx + 10, yy + 72), (xx + 36, yy), (xx + 54, yy), (xx + 28, yy + 72)]), P("#ffffff", .28))
            c.drawRect(skia.Rect.MakeXYWH(xx, yy, ww, 72), P("#1d3157", 1, 4.6))
    c.drawRect(b, P(INK, 1, 8))
    rect(c, x - w / 2 + 40, y - h + 34, w - 80, 92, "#1c2440", r=10)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 + 40, y - h + 34, w - 80, 92), 10, 10, P(INK, 1, 6))
    text(c, "SYARIKAT", x, y - h + 104, font("Baloo2-ExtraBold", 74), "#ffd766", track=7)
    # entrance
    rect(c, x - 200, y - 172, 400, 172, None, paint=P(shader=lin((0, y - 172), (0, y), ["#ffe7b5", "#f3c57e"])))
    for xx in (-200, -100, 0, 100, 200):
        rect(c, x + xx - 6, y - 172, 12, 172, "#26304f")
    rect(c, x - 230, y - 196, 460, 28, "#1c2440")
    c.drawRect(skia.Rect.MakeXYWH(x - 230, y - 196, 460, 28), P(INK, 1, 5))


def puff(c, x, y, k, s=1.0, col="#fff4df", n=9):
    """Cartoon dust puff, k 0..1."""
    if not 0 < k < 1:
        return
    for i in range(n):
        a = math.pi * i / (n - 1)
        d = 330 * s * ease_out(k)
        rr = 74 * s * (1 - k) * (1 + .3 * (i % 3)) + 6
        c.drawCircle(x - math.cos(a) * d, y - math.sin(a) * d * .34 - 20 * s, rr, P(col, .9 * (1 - k)))


# ------------------------------------------------------------------ pawn shop
def pawnshop(c, cx=W / 2, cy=H / 2, z=1.0):
    def back(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (0, H), ["#3b4a3e", "#5b6b52", "#39473b"], [0, .6, 1])))
        for i in range(-3, 18):
            k.drawLine(i * 84, -MY, i * 84, H + MY, P("#2b362d", .45, 5))
        for y in (470, 680, 890):
            rect(k, -MX, y, W + 2 * MX, 18, "#6b4a30")
            k.drawLine(-MX, y, W + MX, y, P(INK, 1, 4))
            k.drawLine(-MX, y + 18, W + MX, y + 18, P(INK, 1, 4))
            r = random.Random(y)
            x = -MX + 20
            while x < W + MX:
                w, h = r.uniform(40, 96), r.uniform(56, 140)
                kind = r.randint(0, 3)
                if kind == 0:       # clock
                    k.drawCircle(x + 40, y - 42, 40, P("#d9b45a"))
                    k.drawCircle(x + 40, y - 42, 31, P("#fff7e6"))
                    k.drawCircle(x + 40, y - 42, 40, P(INK, 1, 4))
                    k.drawLine(x + 40, y - 42, x + 40, y - 64, P(INK, 1, 4))
                    k.drawLine(x + 40, y - 42, x + 54, y - 36, P(INK, 1, 4))
                    w = 80
                elif kind == 1:     # vase
                    q = spline([(x + 14, y), (x, y - 44), (x + 18, y - 84), (x + 10, y - 104), (x + 46, y - 104), (x + 38, y - 84), (x + 56, y - 44), (x + 42, y)])
                    q.close()
                    shape(k, q, ["#4f8a9b", "#a8574b", "#7f6fa6"][r.randint(0, 2)], INK, 4)
                    w = 56
                else:
                    rect(k, x, y - h * .7, w, h * .7, ["#8a6a4a", "#6d7f8c", "#a5803f", "#7a4f4f"][r.randint(0, 3)], r=5)
                    k.drawRoundRect(skia.Rect.MakeXYWH(x, y - h * .7, w, h * .7), 5, 5, P(INK, 1, 4))
                x += w + r.uniform(16, 50)

    def front(k):
        # sign
        for sx in (330, 750):
            k.drawLine(sx, -MY, sx, 230, P(INK, 1, 6))
        rect(k, 210, 214, 660, 128, "#a3262e", r=14)
        k.drawRoundRect(skia.Rect.MakeXYWH(210, 214, 660, 128), 14, 14, P("#ffd766", 1, 7))
        k.drawRoundRect(skia.Rect.MakeXYWH(203, 207, 674, 142), 18, 18, P(INK, 1, 6))
        text(k, "PAJAK GADAI", 540, 304, font("Baloo2-ExtraBold", 86), "#ffe9a8", track=4)

    def counter(k):
        rect(k, -MX, 1190, W + 2 * MX, H, None, paint=P(shader=lin((0, 1190), (0, H), ["#7a4f30", "#4d301d"])))
        rect(k, -MX, 1160, W + 2 * MX, 44, "#a8713f")
        k.drawLine(-MX, 1160, W + MX, 1160, P(INK, 1, 6))
        k.drawLine(-MX, 1204, W + MX, 1204, P(INK, 1, 6))
        for i in range(-2, 9):
            k.drawRoundRect(skia.Rect.MakeXYWH(i * 190, 1250, 160, 420), 10, 10, P("#2d1b10", .6, 6))

    with cam(c, cx, cy, z, par=.6):
        bg(c, "pawnb", back, blur=2.6)
    with cam(c, cx, cy, z, par=.85):
        bg(c, "pawnf", front)
    return counter


# ------------------------------------------------------------------ endless dining table (one-point perspective)
def longhall(c, z=1.0, t=0.0, cy=H / 2):
    """Looking down a very long table. Seat of the lonely person: (540, 818) at scale ~.62."""
    vx, vy = 540, 760

    def f(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P("#1c2644"))
        def L(x0, y0, u):        # interpolate toward the vanishing point
            return (lerp(x0, vx, u), lerp(y0, vy, u))
        far = .70
        # ceiling, walls, floor
        c0, c1 = (-MX, -460), (W + MX, -460)
        f0, f1 = (-MX, 2000), (W + MX, 2000)
        k.drawPath(poly([c0, c1, L(*c1, far), L(*c0, far)]), P(shader=lin((0, -100), (0, 420), ["#1a2341", "#3a4b7a"])))
        k.drawPath(poly([f0, f1, L(*f1, far), L(*f0, far)]), P(shader=lin((0, 1100), (0, H), ["#8292bd", "#2b3660"])))
        for sx in (0, 1):
            a, b = (c0, f0) if sx == 0 else (c1, f1)
            k.drawPath(poly([a, b, L(*b, far), L(*a, far)]), P(shader=lin((a[0], 0), (L(*a, far)[0], 0), ["#222e55", "#46598c"])))
        # floor tiles
        for i in range(-10, 31):
            x = -MX + i * 130
            k.drawLine(x, 2000, *L(x, 2000, far), P("#e7ecfa", .16, 4))
        for u in (.10, .22, .34, .45, .55, .63):
            k.drawLine(*L(*f0, u), *L(*f1, u), P("#e7ecfa", .16, 3))
        # side windows
        for u0, u1 in ((.06, .22), (.28, .42), (.47, .58), (.61, .68)):
            for a, b in ((c0, f0), (c1, f1)):
                p0, p1 = L(a[0], 120, u0), L(a[0], 120, u1)
                q1, q0 = L(a[0], 1250, u1), L(a[0], 1250, u0)
                w = poly([p0, p1, q1, q0])
                k.drawPath(w, P(shader=lin((0, p0[1]), (0, q0[1]), ["#0f1a38", "#4f70a8"])))
                k.drawPath(w, P("#dfe6f5", 1, 9 * (1 - u0)))
                m0, m1 = L(a[0], 120, (u0 + u1) / 2), L(a[0], 1250, (u0 + u1) / 2)
                k.drawLine(*m0, *m1, P("#dfe6f5", 1, 6 * (1 - u0)))
                n0, n1 = L(a[0], 620, u0), L(a[0], 620, u1)
                k.drawLine(*n0, *n1, P("#dfe6f5", 1, 6 * (1 - u0)))
        # far wall
        a, b = L(*c0, far), L(*f1, far)
        fw = skia.Rect.MakeLTRB(a[0], a[1], b[0], b[1])
        k.drawRect(fw, P(shader=lin((0, a[1]), (0, b[1]), ["#33436c", "#4d6093"])))
        k.drawRect(fw, P(INK, 1, 5))
        rect(k, 452, 470, 176, 128, "#d9ac45", r=3)
        rect(k, 462, 480, 156, 108, None, paint=P(shader=lin((0, 480), (0, 588), ["#89a7d8", "#c6b58e"])))
        k.drawPath(poly([(462, 588), (510, 526), (548, 566), (578, 520), (618, 588)]), P("#3f5a7c"))
        k.drawRect(skia.Rect.MakeXYWH(452, 470, 176, 128), P(INK, 1, 4))
        # clock
        k.drawCircle(540, 652, 30, P("#f7f1df"))
        k.drawCircle(540, 652, 30, P("#d9ac45", 1, 7))
        k.drawCircle(540, 652, 34, P(INK, 1, 3))

    def table(k):
        # high-backed chairs + table, back to front
        def Lp(x0, y0, u):
            return (lerp(x0, vx, u), lerp(y0, vy, u))
        for u in (.55, .47, .37, .25, .10):
            for sg in (-1, 1):
                s_ = 1 - u
                bx, by = Lp(540 + sg * 640, 1900, u)
                w_, h_ = 175 * s_, 560 * s_
                r_ = skia.Path()
                r_.addRoundRect(skia.Rect.MakeXYWH(bx - w_ / 2, by - h_, w_, h_ * .78), 40 * s_, 40 * s_)
                shape(k, r_, "#5a2a45", INK, 7 * s_ + 1)
                r2 = skia.Path()
                r2.addRoundRect(skia.Rect.MakeXYWH(bx - w_ * .34, by - h_ + 34 * s_, w_ * .68, h_ * .54), 26 * s_, 26 * s_)
                shape(k, r2, "#7d3d5f", "#d9ac45", 4 * s_ + .6)
        t0, t1 = .655, -.12
        top = [Lp(540 - 470, 1560, t0), Lp(540 + 470, 1560, t0), Lp(540 + 470, 1560, t1), Lp(540 - 470, 1560, t1)]
        fr = poly([(top[3][0], top[3][1]), (top[2][0], top[2][1]), (top[2][0] - 14, top[2][1] + 330), (top[3][0] + 14, top[3][1] + 330)])
        k.drawPath(fr, P(shader=lin((0, 1650), (0, 1990), ["#a9b6d6", "#7e8db5"])))
        k.drawPath(fr, P(INK, 1, 6))
        tp = poly(top)
        k.drawPath(tp, P(shader=lin((0, 1030), (0, 1700), ["#ffffff", "#dfe6f6", "#b9c5e2"], [0, .4, 1])))
        run = poly([Lp(540 - 120, 1560, t0), Lp(540 + 120, 1560, t0), Lp(540 + 120, 1560, t1), Lp(540 - 120, 1560, t1)])
        k.drawPath(run, P("#7d3d5f"))
        for sg in (-1, 1):
            k.drawLine(*Lp(540 + sg * 120, 1560, t0), *Lp(540 + sg * 120, 1560, t1), P("#d9ac45", 1, 5))
        k.drawPath(tp, P(INK, 1, 6))
        # place settings all the way down (empty)
        for u in (.56, .47, .36, .22, .05):
            for sg in (-1, 1):
                px, py = Lp(540 + sg * 300, 1560, u)
                plate(k, px, py, 1.5 * (1 - u), None, rim="#d9ac45")

    with cam(c, W / 2, cy, z, par=.9):
        bg(c, "lh0", f)
    return table


# ------------------------------------------------------------------ ironing room + kitchen (rich house)
def iron_room(c, cx=W / 2, cy=H / 2, z=1.0):
    def f(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1180), P(shader=lin((0, 0), (0, 1180), ["#34436b", "#52668f"])))
        for i in range(-3, 14):
            rect(k, i * 110, -MY, 55, 1180 + MY, "#ffffff", .035)
        # wardrobe with shirts
        rect(k, 560, 300, 620, 790, "#e9edf7")
        rect(k, 584, 326, 640, 740, "#2a3557")
        rect(k, 584, 356, 640, 12, "#d9ac45")
        for i, cc in enumerate(["#ffffff", "#c9d7f2", "#ffffff", "#2c3654", "#ffffff", "#aebfe3", "#ffffff"]):
            x = 640 + i * 78
            k.drawPath(quad((x, 362), (x + 8, 372), (x, 388)), P("#cfd5e2", 1, 4))
            q = poly([(x - 34, 402), (x - 10, 386), (x + 10, 386), (x + 34, 402), (x + 38, 680), (x - 38, 680)])
            shape(k, q, cc, INK, 4)
            k.drawLine(x, 396, x, 680, P("#000000", .18, 3))
        k.drawRect(skia.Rect.MakeXYWH(560, 300, 620, 790), P(INK, 1, 6))
        # window
        rect(k, 90, 380, 270, 380, None, paint=P(shader=lin((0, 380), (0, 760), ["#0f1a38", "#4a699f"])))
        k.drawLine(225, 380, 225, 760, P("#e9edf7", 1, 9))
        k.drawLine(90, 570, 360, 570, P("#e9edf7", 1, 9))
        k.drawRect(skia.Rect.MakeXYWH(90, 380, 270, 380), P("#e9edf7", 1, 18))
        k.drawRect(skia.Rect.MakeXYWH(80, 370, 290, 400), P(INK, 1, 4))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1180, W + MX, H + MY), P(shader=lin((0, 1180), (0, H), ["#8d9ac0", "#38446e"])))
        k.drawLine(-MX, 1180, W + MX, 1180, P(INK, 1, 5))
        rect(k, -MX, 1140, W + 2 * MX, 40, "#dfe4f1")
        k.drawLine(-MX, 1140, W + MX, 1140, P(INK, 1, 4))
    with cam(c, cx, cy, z):
        bg(c, "ironr", f)


def iron_board(c, x, y, w=520):
    for a, b in (((x - 150, y + 12), (x + 90, y + 240)), ((x + 150, y + 12), (x - 90, y + 240))):
        c.drawLine(*a, *b, P(INK, 1, 17))
        c.drawLine(*a, *b, P("#cfd5e2", 1, 9))
    q = skia.Path()
    q.moveTo(x - w / 2, y)
    q.quadTo(x - w / 2 - 40, y + 12, x - w / 2, y + 24)
    q.lineTo(x + w / 2, y + 24)
    q.lineTo(x + w / 2, y)
    q.close()
    shape(c, q, "#7fa6d6", INK, 6)


def shirt_flat(c, x, y, s=1.0):
    """White shirt lying on the board (side view fold)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    q = spline([(-190, 0), (-196, -14), (-120, -22), (0, -18), (120, -24), (196, -14), (190, 0)])
    q.close()
    shape(c, q, "#ffffff", INK, 5)
    d = skia.Path()
    d.moveTo(-150, -2)
    d.lineTo(-160, 86)
    d.quadTo(-110, 100, -60, 84)
    d.lineTo(-54, -2)
    shape(c, d, "#f3f5fb", INK, 5)
    c.drawLine(-108, 6, -110, 86, P("#aab4cd", 1, 3))
    c.restore()


def iron_tool(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    q = skia.Path()
    q.moveTo(-56, 0)
    q.lineTo(62, 0)
    q.cubicTo(46, -26, 20, -38, -20, -38)
    q.lineTo(-50, -38)
    q.close()
    shape(c, q, "#e2574d", INK, 5)
    rect(c, -58, -7, 122, 9, "#cfd5e2")
    c.drawRect(skia.Rect.MakeXYWH(-58, -7, 122, 9), P(INK, 1, 3.4))
    c.drawPath(quad((-44, -40), (-40, -72), (24, -62)), P(INK, 1, 17))
    c.drawPath(quad((-44, -40), (-40, -72), (24, -62)), P("#39405a", 1, 9))
    c.restore()


def collar_closeup(c, t, k):
    """Insert: shirt collar with the lipstick mark. k = reveal 0..1."""
    def f(q):
        q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, H), ["#7fa6d6", "#5c82b5"])))
        body = poly([(-300, 760), (150, 520), (930, 520), (1400, 760), (1400, 2200), (-300, 2200)])
        q.drawPath(body, P(shader=lin((0, 520), (0, 1900), ["#ffffff", "#eef2fb", "#ccd6ea"], [0, .5, 1])))
        q.drawPath(body, P(INK, 1, 12))
        for a, b in (((240, 900), (120, 1500)), ((860, 860), (960, 1480)), ((700, 1200), (760, 1700))):
            q.drawPath(quad(a, ((a[0] + b[0]) / 2 + 40, (a[1] + b[1]) / 2), b), P("#9fb0d0", .55, 9, blur=5))
        inn = poly([(300, 470), (780, 470), (560, 880)])
        q.drawPath(inn, P(shader=lin((0, 470), (0, 880), ["#c3cee4", "#e6ecf7"])))
        q.drawPath(inn, P(INK, 1, 10))
        q.drawRoundRect(skia.Rect.MakeXYWH(446, 500, 188, 74), 8, 8, P("#2c3654"))
        text(q, "XL", 540, 556, font("Poppins-Bold", 46), "#ffffff")
        for pts in ([(300, 440), (120, 640), (330, 1010), (566, 876)], [(780, 440), (962, 640), (800, 1010), (556, 876)]):
            cl = poly(pts)
            q.drawPath(cl, P(shader=lin((0, 440), (0, 1010), ["#ffffff", "#e2e9f6"])))
            q.drawPath(cl, P(INK, 1, 11))
        q.drawLine(560, 890, 566, 2200, P("#b4c1dc", 1, 6))
        for y in (1060, 1330, 1600):
            q.drawCircle(588, y, 22, P("#ffffff"))
            q.drawCircle(588, y, 22, P(INK, 1, 6))
            q.drawLine(582, y - 6, 594, y + 6, P(INK, 1, 4))
            q.drawLine(594, y - 6, 582, y + 6, P(INK, 1, 4))
    z = lerp(1.0, 1.22, smooth(k))
    with cam(c, lerp(540, 690, smooth(k)), lerp(960, 850, smooth(k)), z):
        bg(c, "collar", f)
        a = ss(k, .05, .30)
        c.save()
        c.translate(772, 748)
        c.rotate(24)
        c.scale(1.55, 1.55)
        lip = "#d8203f"
        u = skia.Path()
        u.moveTo(-74, 2)
        u.cubicTo(-48, -20, -26, -44, -12, -36)
        u.quadTo(0, -28, 12, -36)
        u.cubicTo(26, -44, 48, -20, 74, 2)
        u.quadTo(0, -10, -74, 2)
        c.drawPath(u, P(lip, .92 * a))
        d = skia.Path()
        d.moveTo(-70, 8)
        d.quadTo(0, 0, 70, 8)
        d.cubicTo(44, 40, 22, 46, 0, 46)
        d.cubicTo(-22, 46, -44, 40, -70, 8)
        c.drawPath(d, P(lip, .90 * a))
        for i in range(-6, 7):
            c.drawLine(i * 10, -26 + abs(i) * 3, i * 10.5, -4, P("#ffffff", .30 * a, 2.4))
            c.drawLine(i * 10, 10, i * 9, 40 - abs(i) * 4, P("#ffffff", .30 * a, 2.4))
        c.restore()


def clock_face(c, x, y, r, hour):
    """Wall clock with moving hands (hour as float)."""
    c.drawCircle(x, y, r, P("#d9ac45"))
    c.drawCircle(x, y, r * .82, P("#fffaf0"))
    c.drawCircle(x, y, r, P(INK, 1, r * .08))
    for i in range(12):
        a = i * math.pi / 6
        c.drawLine(x + math.sin(a) * r * .66, y - math.cos(a) * r * .66, x + math.sin(a) * r * .76, y - math.cos(a) * r * .76, P(INK, 1, r * .05))
    h, m = hour * math.pi / 6, (hour % 1) * 2 * math.pi
    c.drawLine(x, y, x + math.sin(h) * r * .42, y - math.cos(h) * r * .42, P(INK, 1, r * .11))
    c.drawLine(x, y, x + math.sin(m) * r * .62, y - math.cos(m) * r * .62, P(INK, 1, r * .07))
    c.drawCircle(x, y, r * .07, P("#c5333c"))


def dining_table(c, x, y, w=640, cloth="#eef2fb"):
    """Side view of a rich dining table; top at y."""
    q = poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 14, y + 96), (x - w / 2 + 14, y + 96)])
    for sx in (-w / 2 + 46, w / 2 - 46):
        c.drawLine(x + sx, y + 60, x + sx, y + 226, P(INK, 1, 24))
        c.drawLine(x + sx, y + 60, x + sx, y + 226, P("#d9ac45", 1, 14))
    c.drawPath(q, P(shader=lin((0, y), (0, y + 96), [cloth, shade(cloth, -.16)])))
    n = 9
    for i in range(n):
        a = x - w / 2 + 14 + i * (w - 28) / n
        c.drawPath(quad((a, y + 96), (a + (w - 28) / n / 2, y + 116), (a + (w - 28) / n, y + 96)), P(INK, 1, 5))
    c.drawPath(q, P(INK, 1, 6))
    rect(c, x - w / 2 - 8, y - 9, w + 16, 16, "#ffffff", r=6)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 - 8, y - 9, w + 16, 16), 6, 6, P(INK, 1, 5))
