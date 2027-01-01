"""Apa yang dilihat dalam "Satu Jam". Setiap babak ada dua gambar: atas (A) dan bawah (B), dengan orang yang sama. Yang satu bergerak dahulu, kemudian
yang satu lagi, dan ayatnya keluar bersama gerakan itu. Masa dikira dalam ketukan muzik (K = .6 saat)."""
from contextlib import contextmanager

from acting import *
from split import *
from story import BEAT as K

Z, CX, SEAT = 1.36, 560, 450                                              # zum biasa, tengah kamera, tempat duduknya
CLOCK = (855, 930)
LOOKS["man_kedai"] = dict(LOOKS["man"], seed=52, col="#2f8f83", collar="#dff5ee")          # orang yang sama, tiga tahun kemudian: baju kedainya sendiri
CONCENTRATE = ex(eye=.85, ly=.9, lx=.35, by=-.05, ba=-.25, mc=.05, mw=.17, blush=.3)
BORED = ex(eye=.72, lid=.38, ly=.55, lx=.4, ba=.18, mc=-.32, mw=.22, blush=.15)
DULL = ex(eye=.7, lid=.42, ly=.6, lx=.4, ba=.35, mc=-.25, mw=.2, blush=.08)
COLDA = tint(.86, .87, .94, sat=.80)                                      # rumah A tiga tahun kemudian


# ================================================================= tempat
def ruang(c, cx, cy, z, t, jam):
    """Ruang tamu waktu malam, dengan jam dinding."""
    living(c, cx, cy, z, t, night=True)
    with cam(c, cx, cy, z):
        clock_face(c, *CLOCK, 50, jam)


def sofa_dia(c, tua=0.0):
    """Sofa A. tua 1 = tiga tahun kemudian: pudar dan bertampal."""
    sofa(c, 560, GY - 98, 500, mixc("#5f8f8a", "#70847f", tua))
    if tua:
        for x, y, s, a in ((690, GY - 146, 1.0, 8), (620, GY - 52, .9, -6)):
            tampal(c, x, y, s, a)


def tampal(c, x, y, s=1.0, ang=0.0):
    """Tampalan pada sofa."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    rect(c, -26, -20, 52, 40, "#8a7a55", r=4)
    c.drawRoundRect(skia.Rect.MakeXYWH(-26, -20, 52, 40), 4, 4, P(INK, 1, 3.6))
    for i in range(-2, 3):
        c.drawLine(i * 11, -26, i * 11, -14, P(INK, 1, 3))
        c.drawLine(i * 11, 14, i * 11, 26, P(INK, 1, 3))
    c.restore()


# ================================================================= barang
def tel(s=1.6, dx=4, dy=-26, ang=8, lit=1.0, crack=0.0):
    """Telefon di tangan, untuk Actor.hold."""
    return lambda k, x, y: hp(k, x + dx, y + dy, s, ang, lit, crack)


def hp(c, x, y, s=1.0, ang=0.0, lit=1.0, crack=0.0):
    """Telefon; crack 0..1 = kacanya retak."""
    phone(c, x, y, s, ang, lit)
    if crack:
        c.save()
        c.translate(x, y)
        c.rotate(ang)
        c.scale(s, s)
        for a, b in (((-9, -12), (1, -2)), ((1, -2), (9, -10)), ((1, -2), (-4, 12)), ((1, -2), (8, 9)), ((-4, 12), (-9, 15))):
            c.drawLine(*a, *b, P("#ffffff", .95 * crack, 1.7))
        c.restore()


def hearts(c, x, y, t, n=3, a=1.0):
    for i in range(n):
        u = (t * .45 + i / n) % 1
        heart(c, x + 26 * math.sin(u * 5 + i * 2), y - 120 * u, 20 - 6 * u, "#ff5d73", a * min(1, u * 8) * (1 - u), INK)


def popcorn(c, x, y, s=1.0, full_=1.0, ang=0.0):
    """Baldi bertih jagung, y = dasarnya; full_ 0..1 = berapa banyak lagi di dalam."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    r = random.Random(4)
    for i in range(11):
        a = r.uniform(-34, 34)
        b = -62 - r.uniform(0, 26) * (1 - abs(a) / 40)
        if i < 11 * full_:
            c.drawCircle(a, b, 12, P("#fff3cf"))
            c.drawCircle(a, b, 12, P(INK, 1, 3.6))
    q = poly([(-42, -58), (42, -58), (31, 0), (-31, 0)])
    c.drawPath(q, P("#ffffff"))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    for i in (-2, 0, 2):
        c.drawPath(poly([(i * 15 - 8, -60), (i * 15 + 8, -60), (i * 12 + 6, 2), (i * 12 - 6, 2)]), P("#e2474d"))
    c.restore()
    c.drawPath(q, P(INK, 1, 5))
    c.restore()


def spark(c, x, y, k):
    """Percikan api kecil, k 0..1."""
    if not 0 < k < 1:
        return
    for i in range(9):
        a = i * math.tau / 9 + .2
        r0, r1 = 10 + 34 * ease_out(k), 10 + (52 if i % 2 else 36) * ease_out(min(1, k * 1.5))
        if r1 > r0:
            c.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1, P("#ffd23f", 1, 6 * (1 - .5 * k)))
    glow(c, x, y, 130, "#ffe08a", .8 * (1 - k))


def driver(c, x, y, ang=0.0, turn=0.0):
    """Pemutar skru kecil; turn = pusingannya."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.drawLine(0, 0, 0, 44, P(INK, 1, 9))
    c.drawLine(0, 0, 0, 43, P("#d5dde2", 1, 4))
    r = skia.Rect.MakeXYWH(-9, -36, 18, 40)
    c.drawRoundRect(r, 7, 7, P("#e2474d"))
    u = (turn * .5) % 1
    c.drawLine(-7 + 14 * u, -31, -7 + 14 * u, -2, P("#ffb3a8", .9 * math.sin(math.pi * u), 3.4))
    c.drawRoundRect(r, 7, 7, P(INK, 1, 4.4))
    c.restore()


def parts(c, x, y, board=True):
    """Telefon yang dibuka di atas meja, skru dan alat gantinya."""
    for dx, w, col in ((-64, 74, "#3a4254"), (30, 60, "#4f9f78"))[:2 if board else 1]:
        r = skia.Rect.MakeXYWH(x + dx, y - 13, w, 13)
        c.drawRoundRect(r, 4, 4, P(col))
        c.drawRoundRect(r, 4, 4, P(INK, 1, 4.4))
    for dx in (-88, -76, 104, 118):
        c.drawCircle(x + dx, y - 5, 5, P("#cfd8de"))
        c.drawCircle(x + dx, y - 5, 5, P(INK, 1, 3))


def screen_play(c, x, y, s=1.0, ang=0.0, a=.5):
    """Telefon melintang yang memainkan video belajar; (x, y) = tengah bawahnya."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    glow(c, 0, -32, 120, "#8fc6ff", a)
    r = skia.Rect.MakeXYWH(-46, -62, 92, 58)
    c.drawRoundRect(r, 8, 8, P("#101018"))
    c.drawRoundRect(r, 8, 8, P(INK, 1, 5))
    c.drawRect(skia.Rect.MakeXYWH(-38, -55, 76, 44), P("#bfe0ff"))
    c.drawPath(poly([(-9, -46), (-9, -20), (14, -33)]), P("#e2474d"))
    c.restore()


# ================================================================= skrin telefon dari dekat: dua video yang sama
def kucing(c, w, h, t, k=1.0):
    """Video lucu: kucing yang ketawa sampai menangis. Dilukis di sekeliling (0, 0), sebesar w x h."""
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P("#ffc94d"))
    for i in range(12):
        a = i * math.tau / 12 + t * .25
        c.drawPath(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + .26), 900 * math.sin(a + .26))]), P("#ffdd80"))
    c.save()
    b = abs(math.sin(t * math.pi / K))
    c.translate(0, 16 - 14 * b)
    c.rotate(7 * math.sin(t * math.pi / K))
    c.scale(k, k * (1 + .03 * b))
    fur, dark = "#f2913f", "#d9742a"
    for sd in (-1, 1):
        shape(c, poly([(sd * 84, -32), (sd * 78, -112), (sd * 24, -70)]), fur, INK, 7)
        c.drawPath(poly([(sd * 73, -50), (sd * 70, -92), (sd * 42, -68)]), P("#ffc9b0"))
    oval(c, 0, 0, 96, 82, fur)
    for x, a in ((-22, -4), (0, 0), (22, 4)):
        c.drawLine(x, -78 + abs(x) * .12, x - a, -52, P(dark, 1, 9))
    c.drawOval(skia.Rect.MakeLTRB(-96, -82, 96, 82), P(INK, 1, 7))
    for sd in (-1, 1):
        q = skia.Path()
        q.moveTo(sd * 62, -8)
        q.quadTo(sd * 42, -36, sd * 22, -8)
        c.drawPath(q, P(INK, 1, 8))
        oval(c, sd * 62, 22, 17, 11, "#ff9f8a")
        for j in (0, 1):
            c.drawLine(sd * 82, 14 + 16 * j, sd * 126, 6 + 24 * j, P(INK, 1, 4.6))
        u = (t * 1.5 + (sd > 0) * .5) % 1                                 # air mata ketawa
        q = skia.Path()
        x, y = sd * (82 + 46 * u), -12 - 30 * math.sin(math.pi * min(1, u * 1.1)) + 40 * u * u
        q.moveTo(x, y - 15)
        q.quadTo(x + 12, y + 2, x, y + 8)
        q.quadTo(x - 12, y + 2, x, y - 15)
        c.drawPath(q, P("#7cc8ff", 1 - u ** 3))
        c.drawPath(q, P(INK, 1 - u ** 3, 3.6))
    m = skia.Path()
    op = 30 + 14 * abs(math.sin(t * 9))
    m.moveTo(-36, 16)
    m.quadTo(0, 26, 36, 16)
    m.cubicTo(34, 20 + op, 18, 30 + op, 0, 30 + op)
    m.cubicTo(-18, 30 + op, -34, 20 + op, -36, 16)
    c.drawPath(m, P("#8c2f35"))
    c.save()
    c.clipPath(m, doAntiAlias=True)
    oval(c, 0, 32 + op, 22, 16, "#ff8f94")
    c.restore()
    c.drawPath(m, P(INK, 1, 6.5))
    oval(c, 0, 8, 9, 6.5, INK)
    c.restore()


def alat(c, w, h, t, k=1.0):
    """Video belajar: telefon yang dibuka, dan pemutar skru yang berpusing."""
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P(shader=lin((0, -h / 2), (0, h / 2), ["#3f86c9", "#27588f"])))
    for i in range(-6, 7):
        c.drawLine(i * 62, -h / 2, i * 62, h / 2, P("#ffffff", .07, 3))
        c.drawLine(-w / 2, i * 62, w / 2, i * 62, P("#ffffff", .07, 3))
    c.save()
    c.scale(k, k)
    c.translate(-14, 30)
    c.rotate(-7)
    r = skia.Rect.MakeXYWH(-150, -58, 300, 128)
    c.drawRoundRect(r, 22, 22, P("#1d2130"))
    c.drawRoundRect(r, 22, 22, P(INK, 1, 7))
    for x, y, a, b, col in ((-132, -40, 118, 92, "#4f9f78"), (-4, -40, 62, 92, "#3c6f9f"), (68, -40, 64, 42, "#e9b93a"), (68, 12, 64, 40, "#8b93a8")):
        q = skia.Rect.MakeXYWH(x, y, a, b)
        c.drawRoundRect(q, 7, 7, P(col))
        c.drawRoundRect(q, 7, 7, P(INK, 1, 4.6))
    c.drawPath(poly([(-64, -34), (-92, 10), (-74, 10), (-84, 44), (-52, -4), (-70, -4)]), P("#ffe27a"))      # bateri
    for i in range(3):
        c.drawLine(8 + i * 18, -26, 8 + i * 18, 38, P("#bcd9f2", .9, 4))
    u = (t / (2 * K)) % 1                                                 # skru naik, kemudian masuk semula
    up = 15 * math.sin(math.pi * u)
    sx, sy = 100, 32
    c.drawCircle(sx, sy, 13, P("#cfd8de"))
    c.drawCircle(sx, sy, 13, P(INK, 1, 4.4))
    c.rotate(7)
    c.translate(sx - 2, sy - 12 - up)
    c.rotate(24)
    pemutar(c, t * 1.6)
    c.restore()


def pemutar(c, turn, k=1.0):
    """Pemutar skru dari dekat, hujungnya pada (0, 0), pemegangnya ke atas."""
    c.save()
    c.scale(k, k)
    c.drawLine(0, 0, 0, -66, P(INK, 1, 17))
    c.drawLine(0, 0, 0, -66, P("#dfe6ea", 1, 8))
    q = skia.Rect.MakeXYWH(-20, -152, 40, 88)
    c.drawRoundRect(q, 15, 15, P("#e2474d"))
    for j in range(2):
        v = (turn + j / 2) % 1
        c.drawLine(-15 + 30 * v, -140, -15 + 30 * v, -76, P("#ffb3a8", .9 * math.sin(math.pi * v), 6))
    c.drawRoundRect(q, 15, 15, P(INK, 1, 7))
    c.restore()


CARD, FULL = (500, 280), (500, 600)
CAT_Y, TOOL_Y, FULL_Y = 224, 520, 384                                     # tengah kad, dikira dari atas telefon


def skrin(c, x, y, t, pick=None, tp=9.0, lit=1.0, col=None):
    """Telefon besar, (x, y) = tengah atasnya, dengan dua video yang sama. pick "A" = kucing, "B" = belajar, ditekan pada saat tp: kad itu membesar.
    col = warna bingkainya, kalau bukan warna biasa."""
    c.save()
    c.translate(x, y)
    glow(c, 0, 380, 760, "#8fc6ff", .26 * lit)
    body = skia.Rect.MakeXYWH(-292, 0, 584, 1240)
    c.drawRoundRect(body, 64, 64, P("#000000", .45, blur=24))
    c.drawRoundRect(body, 64, 64, P("#0d0d14"))
    c.drawRoundRect(body, 64, 64, P(INK, 1, 13))
    c.drawRoundRect(body, 64, 64, P("#8a93a8", .8, 4))
    scr = skia.Path()
    scr.addRoundRect(skia.Rect.MakeXYWH(-270, 22, 540, 1196), 46, 46)
    c.save()
    c.clipPath(scr, doAntiAlias=True)
    c.drawPath(scr, P("#eef1f6"))
    text(c, "10:00", -214, 66, font("Poppins-Bold", 30), "#3a4254")
    for i in range(3):
        rect(c, 176 + i * 15, 62 - 7 * i, 9, 6 + 7 * i, "#3a4254", r=2)
    c.drawRoundRect(skia.Rect.MakeXYWH(-46, 34, 92, 26), 13, 13, P("#0d0d14"))
    rect(c, -250, 676, 500, 280, "#d3d9e4", r=26)                          # video seterusnya, belum dimuatkan
    c.drawCircle(-204, 992, 24, P("#d3d9e4"))
    rect(c, -166, 980, 260, 24, "#d3d9e4", r=12)
    press = bump(t, tp - .07, tp, tp + .05, tp + .16)
    k = ease_out(prog(t, tp + .12, tp + .52), 3)
    order = [("B", alat, TOOL_Y), ("A", kucing, CAT_Y)]
    if pick == "B":
        order.reverse()
    for who, fn, cy in order:
        on = k if who == pick else 0.0
        w, h, yy = lerp(CARD[0], FULL[0], on), lerp(CARD[1], FULL[1], on), lerp(cy, FULL_Y, on)
        z = 1 - .05 * press * (who == pick)
        c.save()
        c.translate(0, yy)
        c.scale(z, z)
        q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 28, 28)
        c.save()
        c.clipRRect(q, True)
        fn(c, w, h, t, lerp(1.0, 1.66 if who == "A" else 1.42, on))
        if who != pick and pick:
            full_ = prog(t, tp, tp + .3)
            c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P("#eef1f6", .72 * full_))
        c.restore()
        c.drawRRect(q, P(INK, 1, 6))
        if on < 1:                                                        # tanda main
            c.save()
            c.translate(-w / 2 + 50, h / 2 - 48)
            a = 1 - on
            c.drawCircle(0, 0, 30, P("#ffffff", .95 * a))
            c.drawCircle(0, 0, 30, P(INK, a, 5))
            c.drawPath(poly([(-9, -15), (-9, 15), (16, 0)]), P("#e2474d", a))
            c.restore()
        if who == pick and t > tp:                                        # bingkai warna pilihannya
            c.drawRRect(q, P(col or (RED if pick == "A" else GREEN), prog(t, tp, tp + .1), 14))
        c.restore()
    c.restore()
    c.restore()


def jari(c, x, y, t, tp, t_in, way=1, r=54, dulu=None):
    """Tangan yang masuk dari bucu kanan bawah, berhenti, menekan pada saat tp, dan pergi semula. (x, y) = tempat ia menekan.
    dulu = (x0, y0, saat): ia singgah di situ dahulu, teragak-agak, dan beralih pada saat itu."""
    tiba = dulu[2] - .5 if dulu else tp - .28
    k = ss(t, t_in, tiba) * (1 - ss(t, tp + .30, tp + .85))
    if k <= 0:
        return
    if dulu:
        u = ss(t, dulu[2], tp - .28)
        x, y = lerp(dulu[0], x, u) + 26 * math.sin(math.pi * u), lerp(dulu[1], y, u) + 5 * math.sin(t * 8) * (1 - u) * k
    press = bump(t, tp - .14, tp, tp + .05, tp + .22)
    bx, by = lerp(x + 560 * way, x, k), lerp(y + 620, y, k) + 10 * (1 - press)
    ax, ay = bx + 430 * way, by + 560
    w = r * 1.42
    c.drawLine(ax, ay, bx, by, P(INK, 1, w))
    c.drawCircle(bx, by, r * (1 - .06 * press), P("#fff7ec"))
    c.drawCircle(bx, by, r * (1 - .06 * press), P(INK, 1, r * .36))


def riak(c, x, y, k, col):
    """Gelang yang mengembang dari tempat jari menekan."""
    if 0 < k < 1:
        c.drawCircle(x, y, 40 + 130 * ease_out(k), P(col, 1 - k, 14 * (1 - k) + 2))


# ================================================================= 1. mula: semuanya sama
def mula(c, t, d, A):
    def dia(feet):
        def f(q):
            cx, cy, z = push(t, d, CX, (1.34, 1.42), feet, seed=3)
            with layer(q, cf=WARMT):
                ruang(q, cx, cy, z, t, 10)
                with cam(q, cx, cy, z):
                    sofa_dia(q)
                    m = Actor("man", SEAT, f=1, e=NEUTRAL, nod=.30).sit(-3, -2).hands(-2, -1, F=(62, 32), B=(50, 76)).hold("F", tel())
                    m.body(1.5 * K, 2.3 * K, nod=-.30, tilt=-3).body(3.6 * K, 4.4 * K, nod=.30, tilt=0)
                    m.draw(q, t)
        return f
    halves(c, dia(FA), dia(FB))
    k, two = 1 - prog(t, 4.9 * K, 5.6 * K), back_out(prog(t, 1.35 * K, 1.9 * K), 1.2)
    board(c, [("Satu jam setiap malam.", lerp(24, -24, two), 68, "#ffffff"), ("TELEFON SAMA. HIDUP BERBEZA.", 60, 78, YELLOW, 1.5 * K)], k, "MALAM 1", lerp(150, 236, two), t)
    badges(c, t, gap=lerp(92, lerp(118, 146, two), smooth(k)))


# ================================================================= 2. pilih: skrin yang sama, jari yang memilih berbeza
def kabur(c, t):
    """Ruang tamu di belakang telefon, kabur."""
    with layer(c, cf=WARMT):
        with cam(c, 540 + 6 * math.sin(t * .7), 960, 1.03):
            baked(c, "kabur", lambda k: ruang(k, 600, 900, 1.5, 0, 10), blur=15)


def pilih(c, t, d, A):
    ta, tb = 3 * K, 6 * K
    hov = 3 * math.sin(t * 2.1)

    def atas(q):
        kabur(q, t)
        skrin(q, 556, 52 + hov, t, "A", ta)
        riak(q, 620, 300, prog(t, ta, ta + .45), RED)
        jari(q, 620, 306, t, ta, .8 * K)

    def bawah(q):
        kabur(q, t)
        skrin(q, 556, 1066 + hov, t, "B", tb)
        riak(q, 620, 1600, prog(t, tb, tb + .45), GREEN)
        jari(q, 620, 1606, t, tb, 3.6 * K)
    halves(c, atas, bawah, dim=(0, .5 * bump(t, 1.4 * K, 2.2 * K, 3.4 * K, 4.0 * K)))
    words(c, "Tengok video lucu.", "A", t, ta + .1, 99)
    words(c, "Belajar baiki telefon.", "B", t, tb + .1, 99)
    pill(c, "MALAM 1")
    badges(c, t, ta, tb)


# ================================================================= 3. ulang: malam demi malam, selang seketukan
def malam_a(c, t, jam, feet=FA, hot=1.0, sapu=0.0, jagung=1.0, k=1.0, cam_=None, **post):
    """A di sofa, ketawa dengan telefonnya. sapu = detik dia menampar lutut; jagung = baki bertih jagung."""
    cx, cy, z = cam_ or (CX, camy(Z, feet), Z)
    with layer(c, cf=WARMT):
        ruang(c, cx, cy, z, t, jam)
        with cam(c, cx, cy, z):
            sofa_dia(c)
            popcorn(c, 652, GY - 96, .95, jagung)
            ha = math.sin(t * math.tau * 4.4) * (.35 + .65 * max(0, math.sin(t * 2.6)))       # ketawa datang bergelombang
            m = Actor("man", SEAT, f=1, e=LAUGH).sit(-3, -2).hands(-2, -1, F=(64, 26), B=(48, 74)).hold("F", tel(lit=.86 + .14 * math.sin(t * 7)))
            m.draw(c, t, lean=post.get("lean", -9) + 1.5 * ha, tilt=post.get("tilt", -4) + 1.2 * ha, nod=post.get("nod", 0))
            if hot:
                hearts(c, 590, GY - 300, t, 3, hot)
    return m


def meja(c):
    """Meja belajar B: telefon yang dibuka di tengah, video belajar di hujung."""
    desk(c, 650, GY - 164, 480)
    screen_play(c, 806, GY - 164, 1.1)


def malam_b(c, t, jam, feet=FB, cam_=None, draw=None):
    """B di meja. draw(c) melukis orang, meja dan kerjanya."""
    cx, cy, z = cam_ or (CX, camy(Z, feet), Z)
    with layer(c, cf=WARMT):
        ruang(c, cx, cy, z, t, jam)
        with cam(c, cx, cy, z):
            chair(c, 410, GY - 98)
            draw(c)


def kerja(c, t, e, F, B, tool=True, nod=.45, look="man", d_ang=-36, **post):
    """Seseorang yang bekerja di meja, dengan pemutar skru di tangan dekat."""
    m = Actor(look, 410, f=1, e=e, nod=nod, **post).sit(-3, -2).hands(-2, -1, F=F, B=B)
    m.draw(c, t)
    meja(c)
    parts(c, 604, GY - 164)
    if tool:
        driver(c, m.j.hF[0] + 8, m.j.hF[1] + 2, d_ang, t * 2)
    arm_top(c, m.j, LOOKS[look])
    return m


def ulang(c, n, u, t):
    """Empat ketukan: pada ketukan 1 dan 3 gambar A bertukar, pada 2 dan 4 gambar B. u = detik sejak montaj bermula."""
    jam = 10 + (u / K * .5) % 1
    dekat_a, dekat_b = (500, camy(1.86, 905), 1.86), (520, camy(1.72, 1842), 1.72)

    def atas(q):
        if n < 3:
            malam_a(q, u + 1.1, jam, lean=-13, tilt=-7, jagung=.9)
        else:
            malam_a(q, u + 3.2, jam, lean=7, tilt=5, nod=.15, jagung=.45, cam_=dekat_a)

    def bawah(q):
        if n < 2:                                                         # malam pertama di meja: tak faham langsung
            malam_b(q, u, jam, draw=lambda k: kerja(k, u, ex(eye=1.1, by=.5, ba=.3, mc=-.15, mw=.16, lx=.9, ly=.2), (88, 40), (-16, -66), nod=.1, tilt=6))
        elif n < 4:                                                       # skru melompat keluar
            v = u - K

            def skru(k):
                kerja(k, u, ekf(v, (0, CONCENTRATE), (.10, CONCENTRATE), (.18, SHOCK)), (104, 34), (84, 64), lean=lerp(3, -6, ss(v, .08, .28)))
                w = prog(v, .04, .80)
                if 0 < w < 1:
                    x, y = lerp(590, 760, w), GY - 190 - 250 * math.sin(math.pi * min(1, w * .80 + .02))
                    k.save()
                    k.translate(x, y)
                    k.rotate(w * 760)
                    k.scale(1.5, 1.5)
                    k.drawLine(-9, 0, 9, 0, P(INK, 1, 15))
                    k.drawLine(-9, 0, 9, 0, P("#cfd8de", 1, 7))
                    k.drawLine(-10, -4, -10, 4, P(INK, 1, 13))
                    k.restore()
            malam_b(q, u, jam, draw=skru, cam_=dekat_b)
        else:                                                             # tertidur di atas meja
            malam_b(q, u, jam, cam_=(540, camy(1.60, 1800), 1.60), draw=lambda k: kerja(k, u, SLEEP, (96, 44), (88, 62), nod=1.0, lean=17, tilt=9))
    halves(c, atas, bawah)
    pill(c, f"MALAM {round(2 + 95 * ease_in(u / (4 * K), 1.7))}", 1 + .05 * math.sin(u * 30), counts=True)
    badges(c, t, 0 if n in (1, 3) else None, 0 if n in (2, 4) else None)


def _ulang(n):
    return lambda c, t, d, A: ulang(c, n, A.since("ulang1", t), t)


ulang1, ulang2, ulang3, ulang4 = (_ulang(i) for i in (1, 2, 3, 4))


# ================================================================= 4. seratus: yang seronok, dan yang gagal lagi
def seratus(c, t, d, A):
    tz, tc = 2.0 * K, 5.5 * K                                             # litar pintas; dia mencuba lagi
    jam = 10.5 + t / 40

    def atas(q):
        cx, cy, z = push(t, d, CX, (1.36, 1.42), FA, seed=5)
        malam_a(q, t + 5, jam, cam_=(cx, cy, z), jagung=.3, hot=1 - .6 * ss(t, tz, tz + .4))

    def bawah(q):
        cx, cy, z = push(t, d, CX, (1.36, 1.44), FB, seed=5)

        def dia(k):
            e = ekf(t, (0, CONCENTRATE), (tz, CONCENTRATE), (tz + .07, SHOCK), (tz + .45, SHOCK), (tz + .9, mixe(WORRY, TIRED, .5)), (tc - .3, mixe(SAD, TIRED, .4)), (tc + .15, ex(mc=.05, mw=.2, ba=-.25, by=0, eye=1)),
                    (tc + .8, CONCENTRATE))
            work = lambda q_: (106 + 2.5 * math.sin(q_ * 11), 30 + 2 * math.sin(q_ * 7))
            m = Actor("man", 410, f=1, e=e, nod=.45).sit(-3, -2).hands(-2, -1, F=work, B=(84, 64))
            m.hands(tz - .02, tz + .20, F=(84, -6), B=(60, 50)).body(tz - .02, tz + .2, lean=-9, nod=-.1)                # terkejut, tangan ditarik
            m.hands(tz + .75, tz + 1.3, F=(92, 46), B=(78, 66)).body(tz + .7, tz + 1.4, lean=8, nod=.95, tilt=4)         # bahunya jatuh
            m.body(tc - .25, tc + .3, lean=2, nod=.1, tilt=0).hands(tc + .1, tc + .6, F=work, B=(84, 64)).body(tc + .5, tc + 1.0, lean=4, nod=.45)
            m.draw(k, t)
            meja(k)
            parts(k, 604, GY - 164)
            driver(k, m.j.hF[0] + 8, m.j.hF[1] + 2, -36, t * 2 if t < tz or t > tc + .6 else 0)
            arm_top(k, m.j, LOOKS["man"])
            spark(k, 556, GY - 176, prog(t, tz, tz + .42))
            if t > tz + .12:
                steam(k, 562, GY - 172, t, 1.0, .85 * ss(t, tz + .12, tz + .5) * (1 - ss(t, tc, tc + 1.0)), 3, 1, 130)
        malam_b(q, t, jam, cam_=(cx, cy, z), draw=dia)
    halves(c, atas, bawah, dim=(.45 * bump(t, tz, tz + .3, d + 1, d + 2), 0))
    words(c, "Seronok!", "A", t, .05, 4.6 * K)
    words(c, "Gagal lagi...", "B", t, tz + .35, tc - .1)
    words(c, "Cuba lagi.", "B", t, tc, 99)
    pill(c, "MALAM 100", lerp(.8, 1, back_out(prog(t, 0, .22), 2.4)))
    badges(c, t, 0, (tz + .3, tc))


# ================================================================= 5. setahun: bosan, dan upah yang pertama
def duit(c, x, y, s=.36, ang=0.0):
    """Sekeping wang RM50; (x, y) = tengahnya."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    col = "#5fb39a"
    r = skia.Rect.MakeXYWH(-130, -62, 260, 124)
    c.drawRoundRect(r, 9, 9, P(col))
    c.drawRoundRect(skia.Rect.MakeXYWH(-115, -47, 230, 94), 6, 6, P(shade(col, -.30), 1, 6))
    c.drawCircle(68, 0, 34, P(shade(col, .45)))
    c.drawCircle(68, 0, 34, P(shade(col, -.30), 1, 6))
    text(c, "RM50", -36, 21, font("Poppins-Bold", 58), shade(col, -.55))
    c.drawRoundRect(r, 9, 9, P(INK, 1, 12))
    c.restore()


def bintang(c, x, y, k, n=5, r=120, seed=1):
    """Kilauan yang melompat keluar dari satu tempat, k 0..1."""
    if not 0 < k < 1:
        return
    for i in range(n):
        q = random.Random(seed * 7 + i)
        a = -math.pi / 2 + (i - (n - 1) / 2) * 2.6 / n + q.uniform(-.15, .15)
        d = r * ease_out(k) * q.uniform(.75, 1.15)
        sparkle(c, x + math.cos(a) * d, y + math.sin(a) * d, q.uniform(15, 25) * math.sin(math.pi * min(1, k * 1.15 + .05)), 1, "#fff0b0", 40 * k)


def setahun(c, t, d, A):
    tn, tg, tw = 4 * K, 6.4 * K, 8.5 * K                                  # telefon menyala; telefon berpindah tangan; wang berpindah tangan
    jam = 10.25 + t / 60

    def atas(q):
        cx, cy, z = push(t, d, CX, (1.36, 1.42), FA, seed=7)
        with layer(q, cf=tint(.95, .95, .99, sat=.90)):
            ruang(q, cx, cy, z, t, jam)
            with cam(q, cx, cy, z):
                sofa_dia(q)
                popcorn(q, 628, GY - 122, .95, 0, 82)                      # baldinya sudah kosong
                yawn = ex(happy=-1, ba=.5, mc=-.1, mw=.20, mo=.95, blush=.3)
                m = Actor("man", SEAT, f=1, e=BORED, nod=.35, lean=-5, tilt=3).sit(-3, -2).hands(-2, -1, F=(60, 48), B=(50, 80)).hold("F", tel(1.6, 6, -24, 14, .7 + .1 * math.sin(t * 5)))
                m.feel(1.1 * K, yawn, .35).hands(1.0 * K, 1.8 * K, B=(40, -36)).body(1.0 * K, 1.9 * K, nod=-.35, lean=-9, tilt=-5)
                m.feel(3.4 * K, BORED, .4).hands(3.3 * K, 4.2 * K, B=(50, 80)).body(3.3 * K, 4.3 * K, nod=.45, lean=-4, tilt=4)
                m.draw(q, t, nod=m.pose_at(t)["nod"])

    def bawah(q):
        cx, cy, z = push(t, d, (590, 600), (1.36, 1.44), (1748, 1768), seed=7)
        with layer(q, cf=WARMT):
            ruang(q, cx, cy, z, t, jam)
            with cam(q, cx, cy, z):
                chair(q, 410, GY - 98)
                turn = lambda u: (106 + 2.2 * math.sin(u * 12), 30 + 1.6 * math.sin(u * 9))
                m = Actor("man", 410, f=1, e=CONCENTRATE, nod=.45, lean=4).sit(-3, -2).hands(-2, -1, F=turn, B=(84, 64))
                m.hands(2.9 * K, 3.5 * K, F=(118, 62)).hands(3.5 * K, tn, F=(92, 12), B=(70, 30)).body(3.4 * K, tn, lean=0, nod=.1)      # skru terakhir, pemutar diletak
                m.feel(tn + .05, JOY, .25).body(tn + .1, tn + .6, nod=-.25, lean=-3)
                m.hands(tg - .9, tg - .15, F=Wd(566, 984), B=(56, 62)).body(tg - .9, tg - .15, lean=12, nod=.05)
                m.hands(tg + .25, tg + .85, F=(66, 56)).body(tg + .2, tg + .8, lean=2)
                m.hands(tw - .75, tw - .12, F=Wd(568, 990)).body(tw - .75, tw - .12, lean=12).feel(tw - .3, ex(eye=1.15, by=.55, mc=.35, mw=.26, blush=.7), .25)
                m.hands(tw + .22, tw + .85, F=(74, 24), B=(70, 40)).body(tw + .2, tw + .9, lean=-1, nod=.30).feel(tw + .55, MOVED, .4).feel(tw + 1.25, JOY, .35)
                n = Actor("neighbour", 715, f=-1, y=GY - 12, e=WORRY, nod=.3).hands(-2, -1, F=(32, 50), B=(26, 56))
                n.feel(tn + .15, JOY, .3).hands(tn + .1, tn + .55, F=(40, 14), B=(34, 20)).body(tn + .1, tn + .5, nod=0)
                n.hands(tg - .7, tg - .1, F=Wd(588, 988), B=(10, 90)).body(tg - .7, tg - .1, lean=5)
                n.hands(tg + .25, tg + .8, F=(50, 62)).body(tg + .2, tg + .7, lean=0, nod=.35)
                n.hands(tg + .5, tg + .95, B=(4, 118)).hands(tw - .8, tw - .15, B=Wd(596, 990)).body(tw - .8, tw - .2, lean=6, nod=.1)
                n.hands(tw + .2, tw + .8, B=(20, 70)).body(tw + .2, tw + .7, lean=0).feel(tw + .2, WARM, .3)
                m.draw(q, t)
                wang = ss(t, tw - .08, tw + .10)
                if t > tg + .95 and wang < .5:                            # wang di tangan jiran, di belakang tangannya sendiri
                    n.hold("B", lambda k, x, y: duit(k, x - 24, y - 6, .36, -8))
                n.draw(q, t)
                meja(q)
                done = t > 3.5 * K
                if done:
                    driver(q, 566, GY - 171, -90)                         # telefon sudah dicantum, alatnya diletakkan
                else:
                    parts(q, 604, GY - 164)
                hx, hy = m.j.hF
                if t < 3.5 * K:
                    driver(q, hx + 8, hy + 2, lerp(-36, -90, ss(t, 2.9 * K, 3.5 * K)), t * 2 if t < 2.9 * K else 0)
                else:
                    on, give = prog(t, tn - .03, tn + .08), ss(t, tg - .10, tg + .12)
                    x, y = (lerp(a, b, give) for a, b in zip(m.j.hF, n.j.hF))
                    hp(q, x + lerp(4, -4, give), y - 24, 1.6 * ss(t, 3.5 * K, 3.5 * K + .12), lerp(6, -6, give), on)
                    bintang(q, hx + 6, hy - 40, prog(t, tn, tn + .8), 6, 130, 3)
                if wang >= .5:
                    duit(q, m.j.hF[0] + 26, m.j.hF[1] - 12, .36, 4)
                arm_top(q, m.j, LOOKS["man"])
                if t > 3.5 * K and ss(t, tg - .10, tg + .12) > .5:
                    arm_top(q, n.j, LOOKS["neighbour"])
    f = bump(t, tn - .3, tn, d + 1, d + 2)
    halves(c, atas, bawah, dim=(.5 * f, .45 * bump(t, .6 * K, 1.2 * K, 3.3 * K, 3.9 * K)))
    words(c, "Bosan...", "A", t, 1.1 * K, 4.0 * K)
    words(c, "Berjaya!", "B", t, tn + .08, 7.4 * K)
    words(c, "Upah pertama: RM50", "B", t, 8.0 * K, 99)
    pill(c, "1 TAHUN", lerp(.7, 1, back_out(prog(t, 0, .24), 2.4)))
    badges(c, t, 1.1 * K, (tn, 8 * K))


# ================================================================= 6. tiga, 7. jatuh, 8. jumpa: jam yang sama, telefon yang jatuh, tangan yang menyambut
XP = 576                                                                  # di sini telefon itu merentas garisan (x skrin)
SHOP = 1772                                                               # lantai kedai pada skrin


def bengkel(c, cx, cy, z):
    """Kedai kecil B: dinding krim dan dua rak telefon."""
    def f(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1180), P(shader=lin((0, 560), (0, 1180), ["#f3d9a6", "#fdf0d2"])))
        for i in range(-3, 14):
            rect(k, i * 110, -MY, 55, 1180 + MY, "#ffffff", .18)
        r = random.Random(12)
        for yy in (912, 1030):
            rect(k, -40, yy, 1160, 18, "#b87a48")
            k.drawRect(skia.Rect.MakeXYWH(-40, yy, 1160, 18), P(INK, 1, 4.6))
            xx = 176
            while xx < 940:
                if 350 < xx + 30 and xx < 570:
                    xx = 570
                if r.random() < .62:
                    q = skia.Rect.MakeXYWH(xx, yy - 62, 34, 62)
                    k.drawRoundRect(q, 6, 6, P("#14151f"))
                    k.drawRoundRect(q, 6, 6, P(INK, 1, 4))
                    rect(k, xx + 5, yy - 55, 24, 46, r.choice(["#8fd0f0", "#f6b8a8", "#b9e3b0", "#f3d27a", "#c9b6ee"]), r=3)
                    xx += 54
                else:
                    w = r.choice((58, 70))
                    q = skia.Rect.MakeXYWH(xx, yy - 44, w, 44)
                    k.drawRect(q, P(r.choice(["#e9774f", "#4f93c9", "#7ec48a", "#e9b93a"])))
                    rect(k, xx + w / 2 - 7, yy - 44, 14, 44, "#ffffff", .5)
                    k.drawRect(q, P(INK, 1, 4))
                    xx += w + 18
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1180, W + MX, H + MY), P(shader=lin((0, 1180), (0, H), ["#c9996a", "#7f5533"])))
        k.drawLine(-MX, 1180, W + MX, 1180, P(INK, 1, 5))
        for i in range(-9, 22):
            k.drawLine(540 + (i - 6) * 92, 1180, 540 + (i - 6) * 232, H + MY, P(INK, .22, 4))
    with cam(c, cx, cy, z):
        bg(c, "bengkel", f)


def kaunter(c, x=560, y=GY - 176, n=8):
    """Kaunter kedai, y = atasnya, n papan lebar: hujungnya tidak pernah nampak di tepi gambar."""
    w = n * 131.33 + 32
    r = skia.Rect.MakeXYWH(x - w / 2 + 16, y + 14, w - 32, 176)
    c.drawRect(r, P(shader=lin((0, y), (0, y + 190), ["#3aa394", "#2a7c71"])))
    for i in range(1, n):
        xx = x - w / 2 + 16 + i * 131.33
        c.drawLine(xx, y + 24, xx, y + 186, P("#1f5f56", .6, 4))
    c.drawRect(r, P(INK, 1, 5.4))
    q = skia.Rect.MakeXYWH(x - w / 2, y - 6, w, 26)
    c.drawRoundRect(q, 7, 7, P("#d99a5a"))
    c.drawRoundRect(q, 7, 7, P(INK, 1, 5.4))


def papan(c, x, y, s="BAIKI TELEFON", w=320, ang=0.0):
    """Papan tanda yang tergantung."""
    c.save()
    c.translate(x, y - 200)
    c.rotate(ang)
    c.translate(-x, 200 - y)
    for sx in (-w / 2 + 40, w / 2 - 40):
        c.drawLine(x + sx, y - 260, x + sx, y - 30, P(INK, 1, 6))
    r = skia.Rect.MakeXYWH(x - w / 2, y - 34, w, 68)
    c.drawRoundRect(r, 14, 14, P("#c5333c"))
    c.drawRoundRect(r, 14, 14, P(INK, 1, 5.4))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 + 8, y - 26, w - 16, 52), 9, 9, P("#ffe2a0", .9, 2.6))
    text(c, s, x, y + 14, font("Baloo2-ExtraBold", 38), "#fff3d6", track=2)
    c.restore()


CATCH = (588, GY - 366)                                                   # di sini tangan B menyambut telefon itu


def kedai(c, u, cam_):
    """B di kedainya, satu gerakan panjang dari babak tiga hingga jumpa. u = detik sejak babak tiga bermula."""
    tg, tl, ts = 1.5 * K, 13.3 * K, 17.5 * K                              # telefon pelanggan; garisan di atasnya melentur; dia menyambut
    cx, cy, z = cam_
    with cam(c, cx, cy, z):
        papan(c, 790, 790, ang=1.2 * math.sin(u * 1.7) * math.exp(-.25 * u))
        m = Actor("man_kedai", 452, f=1, e=JOY, nod=.1).hands(-2, -1, F=(70, 30), B=(20, 92))
        m.hands(.2 * K, tg - .12, F=Wd(596, 968)).body(.2 * K, tg, lean=7).hands(tg + .25, tg + .85, F=(40, 66), B=(-30, 62)).body(tg + .2, tg + .8, lean=-2, nod=-.1)
        m.feel(2.6 * K, SMILE)
        m.body(4.4 * K, 5.3 * K, nod=-.55, tilt=-4).feel(4.5 * K, ex(happy=.9, by=.3, mc=.8, mw=.34, blush=.8))                       # memandang papan tandanya sendiri
        m.body(6.6 * K, 7.4 * K, nod=.5, tilt=0, lean=5).feel(6.6 * K, CONCENTRATE).hands(6.6 * K, 7.6 * K, F=lambda q: (70 + 2.4 * math.sin(q * 11), 97 + 2 * math.sin(q * 8)), B=(40, 112))
        m.feel(tl, ex(eye=1.25, by=.85, ba=.2, mc=-.05, mw=.16, mo=.3, ly=-.9, lx=.5), .25).body(tl + .05, tl + .55, nod=-.65, tilt=-5, lean=0)   # siling kedainya melentur
        m.hands(tl + .5, tl + 1.1, F=(66, 40), B=(40, 74))
        m.hands(16.1 * K, 17.1 * K, F=(74, -88), B=(112, -50)).body(16.1 * K, 17.1 * K, lean=3)
        m.hands(ts, ts + .22, F=(78, -46), B=(108, -14)).body(ts, ts + .22, hip=.955, nod=-.35).body(ts + .25, ts + .7, hip=1.0)     # berat telefon menolak tangannya turun
        m.hands(ts + .5, ts + 1.1, F=(62, 30), B=(70, 36)).feel(ts + .4, WORRY).body(ts + .5, ts + 1.1, nod=.45, tilt=2, lean=2)      # memandang kaca yang retak
        m.feel(19.6 * K, SOFT).body(19.3 * K, 20.0 * K, nod=-.6, tilt=-6).feel(20.3 * K, ex(eye=1.05, by=.35, ba=.15, mc=.85, mw=.38, blush=.7, ly=-.6, lx=.4))   # mendongak, nampak siapa di atas
        busy = 7.4 * K < u < tl + .3
        m.draw(c, u)
        kaunter(c)
        screen_play(c, 838, GY - 181, 1.0)
        if u < tl + 1.3:
            parts(c, 632, GY - 182)
        if u > 6.5 * K:
            hx, hy = m.j.hF
            drop = ss(u, tl + .35, tl + .75)
            if busy or drop < 1 and u < tl + .8:
                driver(c, hx + 8, hy + 2, -36, u * 2 if busy and u < tl else 0)
                arm_top(c, m.j, LOOKS["man_kedai"])
            else:
                driver(c, 604, GY - 189, -90)
        p = Actor("father", 742, f=-1, y=GY + 70, e=SOFT, nod=.1).hands(-2, -1, F=(44, 60), B=(20, 84)).hands(.3 * K, tg - .10, F=Wd(614, 972)).feel(tg, JOY)
        p.hands(tg + .15, tg + .7, F=(52, 40), B=(10, 100)).body(tg + .3, tg + .7, nod=.45).body(2.5 * K, 2.5 * K + .3, nod=0).rest(3.1 * K, 3.1 * K + .5).walk(3.9 * K, 3.9 * K + 2.3, 1230)
        if u < 9 * K:
            p.draw(c, u)
            give = ss(u, tg - .10, tg + .12)
            x, y = (lerp(a, b, give) for a, b in zip(m.j.hF, p.j.hF))
            hp(c, x, y - 22, 1.5, lerp(6, -4, give), 1)
            arm_top(c, p.j, LOOKS["father"]) if give > .5 else arm_top(c, m.j, LOOKS["man_kedai"])
    return m


def a_tua(u):
    """A tiga tahun kemudian, satu gerakan panjang: di sofa, telefonnya mati (9) dan terlepas (12), dia turun berlutut di tepi garisan (13.2) dan terjun
    meniarap apabila garisan itu putus (16). u = detik sejak babak tiga bermula."""
    td = 9 * K
    m = Actor("man", SEAT, f=1, e=DULL, nod=.45, lean=-2, tilt=3).sit(-3, -2).hands(-2, -1, F=(62, 46), B=(50, 80))
    m.feel(td + .1, ex(eye=1.1, by=.4, ba=.5, mc=-.3, mw=.2, ly=.5, lx=.4), .25).body(td + .05, td + .4, nod=.2, lean=3, tilt=0)
    m.hands(td + .35, td + .7, B=lambda q: (76 + 5 * math.sin(q * 14), 22 + 9 * max(0, math.sin(q * 14))))                     # mengetuk skrinnya
    m.hands(10.6 * K, 11.0 * K, F=lambda q: (64 + 9 * math.sin(q * 22), 26), B=(50, 80))                                     # menggoncangnya
    m.feel(11.1 * K, ex(eye=1.0, lid=.35, ba=.95, mc=-.6, mw=.26, by=.2, well=.5, ly=.7, lx=.4), .35)
    m.hands(11.3 * K, 11.9 * K, F=(96, 62)).body(11.2 * K, 12 * K, nod=.6, lean=8)                                          # tangannya lemah
    m.feel(12.2 * K, SHOCK, .15).body(12.2 * K, 12.9 * K, lean=16, nod=.55).hands(12.2 * K, 12.8 * K, F=(104, 74), B=(96, 84))
    m.body(13.15 * K, 13.9 * K, lB=(-78, 80), fp=(0, 90), hipx=10, hip=.20, lean=28, nod=.6).hands(13.2 * K, 14.2 * K, F=(80, 98), B=(58, 106))    # sebelah lutut dahulu
    m.body(13.75 * K, 14.5 * K, lF=(-66, 83), fp=(90, 90), hipx=17, hip=-.01, lean=42)
    m.body(14.5 * K, 15.9 * K, lean=56, hipx=26, nod=.75, tilt=6).hands(14.5 * K, 15.7 * K, F=lambda q: (82 + 3 * math.sin(q * 31), 90), B=lambda q: (62 + 3 * math.sin(q * 27), 100))
    m.body(16.0 * K, 16.55 * K, lean=90, hip=-.416, hipx=-43.4, tilt=70, nod=.2).body(16.0 * K, 16.42 * K, lB=(-207, 69)).body(16.14 * K, 16.56 * K, lF=(-207, 75)).hands(16.0 * K, 16.4 * K, F=(14, 118), B=(-40, 74))
    m.body(17.6 * K, 18.4 * K, tilt=61).hands(17.6 * K, 18.6 * K, F=(-72, 57), B=(-104, 52)).feel(17.5 * K, WORRY)
    return m.feel(20.6 * K, ex(eye=1.1, by=.45, ba=.5, mc=.2, mw=.24, blush=.5, well=.4))


def rumah_tua(c, u, orang=True):
    """Rumah A tiga tahun kemudian: tempat duduk yang sama. Telefonnya berkelip (8) dan padam (9)."""
    cx, cy, z = cam_ = (CX, camy(Z, FA - 12 * ss(u, 13 * K, 15.5 * K)), Z)
    flick = 1.0 if u < 8 * K else (.35 + .65 * (math.sin(u * 47) > -.2)) * (1 - prog(u, 9 * K - .02, 9 * K + .05))
    m = a_tua(u)
    with layer(c, cf=COLDA):
        ruang(c, cx, cy, z, u, 10.0 + u / 60)
        with cam(c, cx, cy, z):
            sofa_dia(c, 1)
            if orang:
                if u < 12 * K:
                    m.hold("F", tel(1.6, 4, -26, 10, flick))
                m.draw(c, u)
    return m, cam_


def di_tepi(c, u, cam_, hangat=0.0):
    """A di atas permaidani, di hadapan garisan: dilukis selepas kedua-dua dunia."""
    m = a_tua(u)
    flat, down = ss(u, 16.1 * K, 16.6 * K), ss(u, 13.2 * K, 14.4 * K)
    with layer(c, cf=suhu(hangat)):
        with cam(c, *cam_):
            oval(c, lerp(452, 432, flat), GY + lerp(6, 104, down), lerp(lerp(80, 96, down), 222, flat), lerp(13, 10, flat), "#000000", .28)
            m.draw(c, u, shadow=0)
    return m


def tiga(c, t, d, A):
    def atas(q):
        rumah_tua(q, t)

    def bawah(q):
        cam_ = (CX, camy(Z, SHOP), Z)
        bengkel(q, *cam_)
        kedai(q, t, cam_)
        glow(q, 560, 1300, 620, "#ffd58a", .08)
    f = bump(t, 2.2 * K, 2.8 * K, 5.8 * K, 6.4 * K)
    halves(c, atas, bawah, dim=(.5 * f, .5 * bump(t, 8.2 * K, 8.8 * K, d + 1, d + 2)))
    words(c, "Masih sama.", "A", t, .5 * K, 3.2 * K)
    words(c, "Kedai sendiri!", "B", t, 2.7 * K, 6.1 * K)
    words(c, "Rosak...", "A", t, 9.3 * K, 11.9 * K)
    flip_ = 6.0 * K
    if t < flip_:
        pill(c, "3 TAHUN", lerp(.7, 1, back_out(prog(t, 0, .24), 2.4)))
    else:
        pill(c, "3 TAHUN = 1,095 JAM", lerp(.7, 1.12, back_out(prog(t, flip_, flip_ + .24), 2.2)) - .12 * ss(t, flip_ + .7, flip_ + 1.1) - ss(t, 8.95 * K, 9.25 * K))
    badges(c, t, (.5 * K, 9.3 * K), 2.7 * K)


def tiarap(c, x, y, z, t, e, F=(57, 72), B=(52, 104), tilt=20, nod=.2, kick=0.0, look="man", hold=None, seed=None):
    """Seseorang yang meniarap di tepi garisan, kepala ke kanan, memandang ke bawah. (x, y) = bahunya pada skrin. Tangan dikira dari bahu: (ke bawah, ke belakang).
    kick 0..1 = sebelah kakinya terangkat."""
    s = LOOKS[look]["size"]
    oval(c, x - 163 * z, y + 29 * z, 222 * z, 10 * z, "#000000", .28)
    p = pose(x=-TORSO * s, y=6 * s, hip=0.0, s=s, f=1, breathe=.7, lean=90, tilt=tilt + 40.5, nod=nod, aF=(-F[1], F[0]), aB=(-B[1], B[0]), fp=(90, 90),
             lF=(lerp(-164, -92, kick), lerp(5, -78, kick)), lB=(-164, -1))
    with _di(c, x, y, z):
        return person(c, look, p, e, t, seed or LOOKS[look]["seed"], 0.0, held_f=hold)


@contextmanager
def _di(c, x, y, z):
    c.save()
    c.translate(x, y)
    c.scale(z, z)
    yield
    c.restore()


def cahaya(c, k, x=XP, gap=150):
    """Cahaya hangat dari dunia B yang naik melalui celah garisan ke rumah A."""
    if k <= 0:
        return
    q = poly([(x - gap, MID), (x + gap, MID), (x + gap + 250, 120), (x - gap - 250, 120)])
    c.drawPath(q, P(shader=lin((0, MID), (0, 120), [C("#ffd58a", .50 * k), C("#ffd58a", .16 * k), C("#ffd58a", 0)], [0, .5, 1]), blend=skia.BlendMode.kScreen, blur=16))
    glow(c, x, MID, 330, "#ffcf7a", .42 * k)


def _tangan_lepas():
    """Tempat telefon itu pada skrin ketika tangan A melepaskannya."""
    rec = skia.PictureRecorder()
    m, (cx, cy, z) = rumah_tua(rec.beginRecording(skia.Rect.MakeWH(W, H)), 12 * K - 1e-4)
    return (m.j.hF[0] + 4 - cx) * z + 540, (m.j.hF[1] - 26 - cy) * z + 960


def jatuh(c, t, d, A):
    u = A.since("tiga", t)
    global LEPAS
    LEPAS = globals().get("LEPAS") or _tangan_lepas()
    v = clamp((t - K) / (3 * K))                                          # garisan menahan, makin tegang, hampir putus
    bend = 0 if t < K else 30 + 120 * ease_out(v, 2.2) + 26 * math.exp(-7 * v) * math.sin(v * 34) + 5 * v ** 3 * math.sin(t * 74)
    bend *= ss(t, K - .02, K + .07)
    p = ease_in(prog(t, 0, K), 2.0)
    rest = MID - 76
    x, y = lerp(LEPAS[0], XP, smooth(prog(t, 0, K))), lerp(LEPAS[1], rest, p) if t < K else rest + bend
    ang, s = lerp(10, -14, smooth(prog(t, 0, K))) + 28 * ease_out(prog(t, K, K + .5)) + 3 * math.sin(t * 9) * v, lerp(1.6 * Z, 2.9, smooth(prog(t, 0, K)))

    cam_a = []

    def atas(q):
        cam_a.append(rumah_tua(q, u, False)[1])

    def bawah(q):
        cam_ = (CX, camy(Z, SHOP), Z)
        bengkel(q, *cam_)
        kedai(q, u, cam_)
        glow(q, 560, 1300, 620, "#ffd58a", .08)
    halves(c, atas, bawah, bend=bend, x=XP, dim=(0, .5 * (1 - ss(t, K, K + .3))))
    di_tepi(c, u, cam_a[0])
    if t < K:                                                             # laluan jatuh
        for dx, L in ((-30, 90), (-10, 140), (12, 120), (32, 80)):
            c.drawLine(x + dx, y - 70 - L * p, x + dx, y - 74, P("#ffffff", .5 * p, 7))
    hp(c, x, y, s, ang, 0, ss(t, K - .01, K + .05))
    bintang(c, x, rest + 60, prog(t, K, K + .5), 7, 170, 9)
    badges(c, t, None, K)


def jumpa(c, t, d, A):
    u = A.since("tiga", t)
    ts = 1.5 * K                                                          # B menyambutnya

    cam_a = []

    def atas(q):
        cam_a.append(rumah_tua(q, u, False)[1])
        cahaya(q, ss(t, .05, .7))

    def bawah(q):
        cam_ = (CX, camy(Z, SHOP), Z)
        bengkel(q, *cam_)
        m = kedai(q, u, cam_)
        if t >= ts:
            with cam(q, *cam_):
                x, y = (m.j.hF[0] + m.j.hB[0]) / 2, (m.j.hF[1] + m.j.hB[1]) / 2
                k = ss(t, ts + .5, ts + 1.1)
                hp(q, x + lerp(0, 6, k), y - lerp(22, 20, k), 1.6, lerp(18, 6, k), 0, 1)
                arm_top(q, m.j, LOOKS["man_kedai"])
        glow(q, 560, 1300, 620, "#ffd58a", .08)
    halves(c, atas, bawah, bend=150, x=XP, torn=t)
    if t < ts:                                                            # jatuh perlahan dalam sunyi
        p = ease_in(prog(t, 0, ts), 1.5)
        cx, cy, z = CX, camy(Z, SHOP), Z
        hp(c, lerp(XP, (CATCH[0] - cx) * z + 540, p), lerp(MID + 74, (CATCH[1] - cy) * z + 960, p), lerp(2.9, 1.6 * Z, p), lerp(14, 18, p) + 30 * math.sin(p * math.pi), 0, 1)
    di_tepi(c, u, cam_a[0], ss(t, .1, .9))
    words(c, "Aku boleh baiki.", "B", t, 4.5 * K, 99, y=MID + 152)
    badges(c, t, None, 4.5 * K, gap=(lerp(92, 150, ss(t, 0, .4)), 92))


# ================================================================= 9. baiki: dua wajah kerja yang sama. Dia menunggu, dia membaiki
def suhu(k):
    """Cahaya rumah A: 0 = dingin, 1 = hangat seperti malam pertama."""
    return tint(lerp(.86, 1.03, k), lerp(.87, .99, k), lerp(.94, .92, k), sat=lerp(.80, 1.0, k))


def retak(c, x0, x1, y0, y1):
    """Retak pada kaca besar, dari satu titik; hanya yang berada dalam kotak ini yang dilukis."""
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), doAntiAlias=True)
    r = random.Random(21)
    for i in range(8):
        a, x, y = i * math.tau / 8 + r.uniform(-.25, .25), 34, -96
        for j in range(4):
            L = r.uniform(46, 110)
            b = a + r.uniform(-.5, .5)
            nx, ny = x + math.cos(b) * L, y + math.sin(b) * L
            c.drawLine(x, y, nx, ny, P("#ffffff", .92, 7 - j))
            if j in (1, 2):
                c.drawLine(nx, ny, nx + math.cos(b + .9) * 44, ny + math.sin(b + .9) * 44, P("#ffffff", .7, 3.6))
            x, y = nx, ny
    c.restore()


def kaca(c, x, y, ang, t, sapu, on):
    """Telefon besar di atas alas kerja. sapu 0..1 = berapa jauh tangan sudah menyapu, retaknya hilang di belakang tangan; on = skrinnya menyala."""
    w, h = 352, 668
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    glow(c, 0, 0, 620, "#9fd2ff", .55 * on)
    body = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRoundRect(body, 48, 48, P("#000000", .40, blur=20))
    c.drawRoundRect(body, 48, 48, P("#0d0d14"))
    c.drawRoundRect(body, 48, 48, P(INK, 1, 13))
    c.drawRoundRect(body, 48, 48, P("#8a93a8", .8, 4))
    scr = skia.Path()
    scr.addRoundRect(skia.Rect.MakeXYWH(-w / 2 + 20, -h / 2 + 20, w - 40, h - 40), 32, 32)
    c.save()
    c.clipPath(scr, doAntiAlias=True)
    c.drawPath(scr, P("#171a26"))
    if on > 0:
        c.drawRect(skia.Rect.MakeLTRB(-w, -h, w, h), P(shader=lin((0, -h / 2), (0, h / 2), ["#ffe0a3", "#ffb98a"]), a=on))
        c.drawCircle(0, 196, 190, P("#fff3d2", .55 * on))
        text(c, "10:00", 0, -150, font("Poppins-Bold", 96), "#3a2a4a", on)
        heart(c, 0, 66, 74 * on, "#ff5d73", on, INK)
    if sapu < 1:
        retak(c, lerp(-w / 2, w / 2, sapu), w / 2, -h / 2, h / 2)
    g = lerp(-w, w * .9, sapu)                                            # kilauan yang mengikut sapuan
    if 0 < sapu < 1:
        c.drawPath(poly([(g + 90, -h), (g + 170, -h), (g - 30, h), (g - 110, h)]), P("#ffffff", .55, blur=5))
    for dx, a in ((0, .10), (54, .06)):
        c.drawPath(poly([(-140 + dx, h / 2), (-96 + dx, h / 2), (100 + dx, -h / 2), (56 + dx, -h / 2)]), P("#ffffff", a))
    c.restore()
    c.restore()


def tangan(c, bx, by, ax, ay, r=58, col="#2f8f83", cuff=.80):
    """Tangan besar dari dekat: lengan dari (ax, ay), hujung lengan bajunya berwarna."""
    c.drawLine(ax, ay, bx, by, P(INK, 1, r * 1.42))
    mx, my = lerp(bx, ax, cuff), lerp(by, ay, cuff)
    c.drawLine(mx, my, ax + (ax - bx), ay + (ay - by), P(INK, 1, r * 2.5))
    c.drawLine(mx, my, ax + (ax - bx), ay + (ay - by), P(col, 1, r * 2.5 - 16))
    c.drawCircle(bx, by, r, P("#fff7ec"))
    c.drawCircle(bx, by, r, P(INK, 1, r * .36))


@contextmanager
def zum(c, x, y, z):
    """Membesarkan gambar di sekeliling satu titik skrin."""
    c.save()
    c.translate(x, y)
    c.scale(z, z)
    c.translate(-x, -y)
    yield
    c.restore()


def alas(c):
    """Meja kerja dari atas: kayu, alas hijau berpetak, skru dalam bekas."""
    c.drawRect(skia.Rect.MakeLTRB(-MX, MID - 60, W + MX, H + MY), P(shader=lin((0, MID), (0, H), ["#dca262", "#b87a48"])))
    for i in range(7):
        c.drawLine(-MX, MID + 60 + i * 170, W + MX, MID + 60 + i * 170, P(INK, .22, 5))
    c.save()
    c.translate(540, 1420)
    c.rotate(-2)
    r = skia.Rect.MakeXYWH(-430, -400, 860, 860)
    c.drawRoundRect(r, 34, 34, P("#000000", .28, blur=12))
    c.drawRoundRect(r, 34, 34, P("#3b8f7c"))
    for i in range(-8, 9):
        c.drawLine(i * 50, -390, i * 50, 450, P("#ffffff", .10, 3))
        c.drawLine(-420, i * 50 + 20, 420, i * 50 + 20, P("#ffffff", .10, 3))
    c.drawRoundRect(r, 34, 34, P(INK, 1, 9))
    c.restore()
    for x, y in ((226, 1092), (262, 1122), (214, 1146)):
        c.drawCircle(x, y, 15, P("#cfd8de"))
        c.drawCircle(x, y, 15, P(INK, 1, 6))
        c.drawLine(x - 7, y - 4, x + 7, y + 4, P(INK, 1, 4))


def baiki(c, t, d, A):
    ts, tn = (1.45 * K, 2.35 * K), 3 * K                                  # menyapu kaca; skrin menyala
    on = prog(t, tn - .02, tn + .12)
    hope = ss(t, 1.3 * K, 2.2 * K)

    def atas(q):
        with layer(q, cf=suhu(.25 * hope)):
            with cam(q, 540 + 5 * math.sin(t * .8), 960, lerp(1.03, 1.06, t / d)):
                baked(q, "rumah_tua", lambda k: [ruang(k, 640, 1010, 2.1, 0, 10.3), _sofa_kabur(k)], blur=13)
        cahaya(q, 1, gap=300)

    def bawah(q):
        with zum(q, 556, 1400, lerp(1.0, 1.035, smooth(t / d))):
            alas(q)
            u = ss(t, *ts)
            x, y, ang = 556, 1400, 7
            kaca(q, x, y, ang, t, u, on)
            skr = (742, 1128)                                             # skru terakhir di bucunya
            kerja_, sapu_ = 1 - ss(t, ts[0] - .42, ts[0] - .02), ss(t, ts[1] - .05, ts[1] + .35)
            hx, hy = lerp(lerp(412, skr[0] + 62, kerja_), lerp(660, 800, sapu_), u), lerp(lerp(1420, skr[1] - 108, kerja_), lerp(1390, 1500, sapu_), u)
            hx += (3 * math.sin(t * 24) if kerja_ > .98 else 0)
            tangan(q, 372, 1560 + 2 * math.sin(t * 5), 40, 2040)          # tangan kirinya memegang telefon
            tn_ = ss(t, tn - .26, tn) * (1 - ss(t, tn + .12, tn + .5))    # menekan butang di tepi
            hx, hy = lerp(hx, 752, tn_), lerp(hy, 1330, tn_)
            if kerja_ > .02:
                q.save()
                q.translate(hx - 62, hy + 108)
                q.rotate(24)
                pemutar(q, t * 1.9 if kerja_ > .98 else 0, 1.15)
                q.restore()
            tangan(q, hx, hy, hx + 330, hy + 620)
            bintang(q, 556, 1330, prog(t, tn, tn + .75), 8, 330, 5)
    halves(c, atas, bawah, bend=150, x=XP, torn=9 + t, gap=300)
    e = ekf(t, (0, WORRY), (1.2 * K, WORRY), (2.0 * K, ex(eye=1.12, by=.5, ba=.45, mc=.1, mw=.2, mo=.15, blush=.5, ly=.5, lx=.5)), (tn, ex(eye=1.12, by=.55, ba=.4, mc=.15, mw=.2, mo=.2, blush=.5, ly=.5, lx=.5)),
            (tn + .22, ex(eye=1.2, by=.6, ba=.3, mc=.8, mw=.34, mo=.45, blush=.9, well=.3)))
    tiarap(c, 372, 654 - 10 * math.sin(math.pi * prog(t, tn + .02, tn + .36)), 2.5, t, e, F=(98, 18), B=(104, 34), tilt=20 + 6 * hope, nod=.2)
    glow(c, 590, MID + 10, 420, "#ffd58a", .16 + .30 * on)
    badges(c, t, None, None)


def _sofa_kabur(k):
    with cam(k, 640, 1010, 2.1):
        sofa_dia(k, 1)


# ================================================================= 10. hulur: dua tangan bertemu
def hulur(c, t, d, A):
    th = 4 * K                                                            # tangan mereka bertemu
    lantai = lerp(SHOP, 1650, smooth(prog(t, .2 * K, 2.6 * K)))
    warm = smooth(prog(t, th, th + 1.5))
    cam_ = (CX, camy(Z, lantai), Z)
    dekat = lerp(1, 1.34, smooth(prog(t, .8 * K, th - .1))) - .12 * smooth(prog(t, 5.2 * K, 7.6 * K))
    s_ = 1.6 * Z
    tangan_b = []

    def atas(q):
        cx, cy, z = CX, camy(Z, FA - 12), Z
        with layer(q, cf=suhu(warm)):
            ruang(q, cx, cy, z, t, 10.35)
            with cam(q, cx, cy, z):
                sofa_dia(q, 1)
        cahaya(q, 1 - .35 * warm)
        glow(q, 560, 480, 480, "#ffcf8a", .22 * warm)

    def bawah(q):
        bengkel(q, *cam_)
        with cam(q, *cam_):
            papan(q, 790, 790)
            m = Actor("man_kedai", 452, f=1, e=ex(eye=1.05, by=.35, ba=.15, mc=.85, mw=.38, blush=.7, ly=-.6, lx=.4), nod=-.45, tilt=-5).hands(-2, -1, F=(66, 30), B=(40, 70))
            m.hands(.9 * K, th - .15, F=(98, -84)).body(1.4 * K, th - .1, nod=-.7, tilt=-6, lean=3)
            m.hands(th + .30, th + .95, F=(74, -22)).body(th + .3, th + 1.0, lean=0, nod=-.55, tilt=-4).feel(th + .1, JOY, .3)
            m.hands(5.4 * K, 6.1 * K, F=lambda u: (82 + 15 * math.sin(u * 9), -66), B=(40, 84))
            m.draw(q, t)
            kaunter(q)
            screen_play(q, 838, GY - 181, 1.0)
            driver(q, 604, GY - 189, -90)
            tangan_b.append(((m.j.hF[0] - cam_[0]) * Z + 540, (m.j.hF[1] - cam_[1]) * Z + 960))
        glow(q, 560, 1300, 620, "#ffd58a", .08)

    with zum(c, 548, 1010, dekat):
        halves(c, atas, bawah, bend=150, x=XP, torn=9 + t)
        F = swing_to((57, 72), (142, -2), ss(t, 1.3 * K, th - .1))        # lengannya turun melalui celah, kemudian membawa telefon itu naik
        F = swing_to(F, (82, -34), ss(t, th + .32, th + 1.15))
        hope = ex(eye=1.12, by=.5, ba=.45, mc=.25, mw=.22, blush=.6, well=.3, ly=.4, lx=.4)
        e = ekf(t, (0, hope), (th, hope), (th + .35, ex(eye=1.2, by=.6, ba=.3, mc=.7, mw=.32, mo=.3, blush=.9, well=.5)), (5.6 * K, MOVED), (6.3 * K, MOVED), (7.0 * K, JOY))
        bx, by = tangan_b[0]
        pas = ss(t, th - .04, th + .20)                                   # telefon berpindah dari tangan bawah ke tangan atas
        ang = lerp(6, -8, ss(t, th + .3, th + 1.1))

        def bawa(k, j):
            hp(k, j.hF[0] - 2, j.hF[1] + 22, 1.6, ang, 1)
        if pas < .5:
            hp(c, bx + 3, by - 26 * Z, s_, ang, 1)
            c.drawCircle(bx, by, 13, P("#fff7ec"))
            c.drawCircle(bx, by, 13, P(INK, 1, 5))
        tiarap(c, 530, 822, Z, t, e, F=F, B=(52, 104), tilt=lerp(26, 20, ss(t, 1.5 * K, th)) + 8 * ss(t, th + .4, th + 1.2), nod=.2,
               kick=(.5 + .5 * math.sin(t * 5)) * ss(t, 5.8 * K, 6.4 * K), hold=bawa if pas >= .5 else None, seed=44)                                # 44: matanya tidak berkelip semasa tangan bertemu
        hx, hy = bx + 3, by - 26 * Z
        bintang(c, hx, hy, prog(t, th, th + .8), 8, 190, 11)
        glow(c, hx, hy, 260, "#ffe7a8", .55 * bump(t, th - .1, th + .08, th + .2, th + .9))
    badges(c, t, th, None, gap=(lerp(150, 84, prog(dekat, 1, 1.3)), 92))


# ================================================================= 11. semula: malam pertama sekali lagi, pilihan yang lain
def semula(c, t, d, A):
    tp = 3 * K
    hov = 3 * math.sin(t * 2.1)

    def atas(q):
        kabur(q, t)
        skrin(q, 556, 52 + hov, t, "B", tp, col=RED)
        riak(q, 620, 590, prog(t, tp, tp + .45), RED)
        jari(q, 620, 596, t, tp, -.2, dulu=(620, 306, 1.5 * K))

    def bawah(q):
        cam_ = (CX, camy(1.5, 1846), 1.5)
        bengkel(q, *cam_)
        with cam(q, *cam_):
            m = Actor("man_kedai", 470, f=1, e=ex(eye=1.15, by=.6, ba=.5, mc=.05, mw=.2, blush=.5, ly=-.8, lx=.4), nod=-.5, tilt=-5).hands(-2, -1, F=(44, 30), B=(36, 34))
            m.body(1.6 * K, 2.3 * K, lean=5, nod=-.7).feel(1.5 * K, ex(eye=1.25, by=.8, ba=.45, mc=-.05, mw=.16, mo=.25, blush=.5, ly=-.9, lx=.4), .3)   # jari itu beralih
            m.feel(tp + .08, JOY, .25).hands(tp + .06, tp + .46, F=(100, -84), B=(-106, -78)).body(tp + .06, tp + .5, lean=-2, nod=-.4, tilt=0)
            m.hands(tp + 1.25, tp + 1.9, F=(50, 26), B=(42, 30)).body(tp + 1.2, tp + 1.9, lean=2, nod=-.5, tilt=-5)
            hop = 16 * abs(math.sin(math.pi * prog(t, tp + .1, tp + 1.3) * 3)) * (1 - prog(t, tp + .9, tp + 1.3))
            m.draw(q, t, hy=m.pose_at(t)["hy"] - hop)
            kaunter(q)
            screen_play(q, 838, GY - 181, 1.0)
            parts(q, 660, GY - 182)
        glow(q, 560, 1300, 620, "#ffd58a", .08)
    cantum = ease_out(prog(t, .08, .50), 2.4)                             # garisan itu bercantum semula
    halves(c, atas, bawah, x=XP, torn=None if cantum >= 1 else 9 + t, gap=150 * (1 - cantum), dim=(0, .4 * bump(t, .8 * K, 1.3 * K, 1.6 * K, 2.1 * K)))
    glow(c, XP, MID, 300, "#ffe7a8", .7 * bump(t, .30, .48, .52, .95))
    bintang(c, XP, MID, prog(t, .46, 1.1), 7, 150, 4)
    words(c, "Belajar baiki telefon.", "A", t, tp + .1, 99)
    pill(c, "MALAM 1", back_out(prog(t, .48, .78), 1.6))
    badges(c, t, tp, None)


# ================================================================= 12. akhir: belum terlambat
def akhir(c, t, d, A):
    k = prog(t, .35 * K, 1.25 * K)

    def atas(q):
        cx, cy, z = push(t, d, CX, (1.36, 1.43), FA - 22, seed=9)
        with layer(q, cf=WARMT):
            ruang(q, cx, cy, z, t, 10.0 + t / 60)
            with cam(q, cx, cy, z):
                sofa_dia(q, 1)
                m = Actor("man", SEAT, f=1, e=CONCENTRATE, nod=.3).sit(-3, -2).hands(-2, -1, F=(66, 32), B=(58, 60))
                m.hold("F", lambda k_, x, y: screen_play(k_, x + 32, y + 18, 1.0, -6))
                m.feel(1.2 * K, SOFT).body(4.2 * K, 5.0 * K, nod=-.15, tilt=-3).feel(4.3 * K, MOVED).body(7.0 * K, 7.8 * K, nod=.3, tilt=0).feel(7.1 * K, SMILE)
                m.draw(q, t)
        glow(q, 560, 480, 480, "#ffcf8a", .22)

    def bawah(q):
        cx, cy, z = push(t, d, CX, (1.36, 1.43), (1806, 1822), seed=9)
        bengkel(q, cx, cy, z)
        with cam(q, cx, cy, z):
            m = Actor("man_kedai", 440, f=1, e=SMILE, nod=-.4, tilt=-3).hands(-2, -1, F=(66, 40), B=(40, 84))
            m.hands(1.4 * K, 2.1 * K, F=lambda u: (90 + 14 * math.sin(u * 8.5), -64)).feel(1.3 * K, JOY)
            m.hands(6.4 * K, 7.2 * K, F=(70, 44)).feel(6.6 * K, SMILE)
            m.draw(q, t)
            kaunter(q)
            screen_play(q, 838, GY - 181, 1.0)
            parts(q, 640, GY - 182)
        glow(q, 560, 1300, 620, "#ffd58a", .08)
    halves(c, atas, bawah)
    board(c, [("Belum terlambat.", -16, 98, "#ffffff"), ("Malam ni, kau A atau B?", 76, 76, YELLOW, 2.0 * K)], k, "MALAM 1", 246, t)
    badges(c, t, 2.6 * K, 3.1 * K, gap=lerp(92, 146, smooth(k)))
