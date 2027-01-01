"""Choreography of the last part. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement).

   Everybody gets to be an umbrella once: Rizal with his back, Shila with both hands, Sofea with half of hers. Then another black one comes.
   In front of Sofea's house everything has its place: the green door on the left, the building site on the right, the road between.
   Azli comes from the left, Rizal from the right. The blow itself is never drawn: only what it does to the one who stands still."""
import importlib.util
import os
import rig
from acting import *

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gelang_ditebus", "shots.py")
_s = importlib.util.spec_from_file_location("filem_empat", _f)
empat_ = importlib.util.module_from_spec(_s)                         # the film before this one, and through it the first three
_s.loader.exec_module(empat_)
tiga, dua, satu = empat_.tiga, empat_.dua, empat_.satu
memory, Then, big_hand, nama, lebar, bars = empat_.memory, empat_.Then, empat_.big_hand, empat_.nama, empat_.lebar, empat_.bars
gelang, mira, sof, lengan, ruang, tapak = empat_.gelang, empat_.mira, empat_.sof, empat_.lengan, empat_.ruang, empat_.tapak
M, S, F_, Z, R_, RT, AZ = "wife_rumah", "girl_seragam", "sofea", "anak_sofea", "rizal", "rizal_topi", "bos_rumah"
TERGAMAM, DINGIN, CEMAS, SEBAK, MALU, LEMBUT, RINDU = (getattr(empat_, n) for n in "TERGAMAM DINGIN CEMAS SEBAK MALU LEMBUT RINDU".split())
DENGKI, TANGAN = tiga.DENGKI, tiga.TANGAN
MIRA_LENGAN, SOFEA_LENGAN, AZLI_LENGAN = empat_.MIRA_LENGAN, empat_.SOFEA_LENGAN, ("#262936", .72)

KIND = satu.KIND
MARAH = ex(eye=.92, lid=-.55, mc=-.45, mw=.34, mo=.15, ba=-1.0, by=-.1, blush=0)          # Azli, shouting
SINIS = ex(eye=.78, lid=-.25, mc=.05, mw=.28, ba=-.55, smirk=.8, blush=0)                 # Azli, looking down on somebody
TEGUH = ex(eye=1.0, by=-.05, ba=-.10, mc=-.18, mw=.24, blush=.15, well=.3)                # firm
SAKIT = ex(happy=-1.1, ba=.55, mc=-.35, mw=.26, mo=.1, blush=.1)                          # eyes shut against it
LEMAH = ex(eye=.72, lid=.42, ba=.85, mc=-.18, mw=.22, well=.7, blush=.1)                  # weak, in bed
SEMBAB = ex(eye=.92, lid=.15, ba=.85, mc=-.2, mw=.24, well=1, tear=.5, blush=.45)
SENYUM = ex(eye=.95, by=.12, ba=.25, mc=.55, mw=.30, blush=.55)
LEGA = ex(happy=.7, by=.2, ba=.4, mc=.45, mw=.30, blush=.6, tear=.5)
PEJAM = ex(happy=-1.2, mc=-.02, mw=.20, ba=.45, blush=.05)                                # unconscious



# ================================================================= things
def tampal(c, x, y, s, ang):
    """The yellow patch on Sofea's black umbrella; the same arguments as umbrella(...)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.translate(UR * .30, -UPOLE - 92 * .50)
    c.rotate(16)
    c.drawRect(skia.Rect.MakeXYWH(-25, -22, 50, 44), P("#ffd25e"))
    for d in (-12, 0, 12):
        c.drawLine(d, -22, d, 22, P("#f0a53a", .7, 5, "butt"))
        c.drawLine(-25, d, 25, d, P("#f0a53a", .55, 5, "butt"))
    st = P("#fff6e0", 1, 3)
    for d in range(-20, 24, 10):
        c.drawLine(d, -26, d, -17, st)
        c.drawLine(d, 17, d, 26, st)
    for d in range(-14, 18, 10):
        c.drawLine(-30, d, -20, d, st)
        c.drawLine(20, d, 30, d, st)
    c.restore()


def payung_kita(c, x, y, s=1.3, ang=0.0, op=1.0, patch=True):
    """Sofea's black umbrella; months later it has a yellow patch, sewn on like the one of the old red umbrella."""
    umbrella(c, x, y, s, ang, "lux", op=op)
    if patch and op > .9:
        tampal(c, x, y, s, ang)


def balut(c, j, a=1.0):
    """A bandage round the head."""
    r = j.r
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    q = skia.Path()
    q.addCircle(0, 0, r * 1.07)
    c.clipPath(q, doAntiAlias=True)
    b = poly([(-r * 1.2, -r * .40), (r * 1.2, -r * .62), (r * 1.2, -r * 1.0), (-r * 1.2, -r * .80)])
    c.drawPath(b, P("#fbfbf6", a))
    c.drawPath(b, P(INK, a, 4.6 * j.s))
    c.drawLine(-r * 1.1, -r * .59, r * 1.1, -r * .81, P("#c9d2d8", a, 3 * j.s))
    oval(c, r * .42, -r * .72, r * .13, r * .10, "#d9655c", .8 * a)
    c.restore()


def topi_polis(c, j):
    """A peaked cap without any badge."""
    r, tr = j.r, j.turn
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    c.scale(r, r)
    o = tr * .12
    q = skia.Path()
    q.moveTo(-1.02, -.48)
    q.cubicTo(-1.25, -.92, -1.16 + o, -1.28, -.4 + o, -1.34)
    q.cubicTo(.3 + o, -1.40, 1.20 + o, -1.28, 1.25, -.92)
    q.lineTo(1.02, -.48)
    q.quadTo(0, -.70, -1.02, -.48)
    q.close()
    shape(c, q, "#26375a", INK, .085)
    c.drawPath(quad((-1.02, -.56), (0, -.78), (1.02, -.56)), P("#11182a", 1, .17))
    c.drawPath(quad((-.5 + tr * .8, -.52), (tr * .95, -.40), (.5 + tr * .8, -.52)), P(INK, 1, .20))
    c.restore()


def polis(x, f=1, e=ex(eye=.95, ba=-.15, mc=-.1, mw=.22, blush=.1), **k):
    return Actor("polis", x, f=f, e=e, **k)


def lampu_polis(c, t, x, y, a=1.0, r=520):
    """Blue and red light that turns, over the whole picture of a scene."""
    for i, col in enumerate(("#3f7bff", "#ff4a4a")):
        q = max(0, math.sin(t * 7.5 + i * math.pi)) ** 2
        glow(c, x + (-46, 46)[i], y, r, col, .55 * q * a)


def kereta_polis(c, x, y, s, f, t, roll=0.0, a=1.0):
    """A white car with a light bar."""
    car(c, x, y, s, f, roll, .7, "#e9eef4")
    for i, col in enumerate(("#3f7bff", "#ff4a4a")):
        r = skia.Rect.MakeXYWH(x + (-66 + i * 52) * s, y - 244 * s, 50 * s, 26 * s)
        q = max(0, math.sin(t * 7.5 + i * math.pi)) ** 2
        c.drawRoundRect(r, 7, 7, P(mixc(shade(col, -.45), shade(col, .35), q * a)))
        c.drawRoundRect(r, 7, 7, P(INK, 1, 5 * s))


# ================================================================= places
HX0, HX1 = -700, 330                                                 # Sofea's house stands between them
DX0, DX1, DY0 = 60, 262, 800                                         # her green door


def hadapan(c, cx, cy, z, t, buka=0.0, blur=0, dalam=None, langit=0.0):
    """In front of Sofea's house on a wet afternoon: the green door on the left, across the road the building site. buka 0..1: the door stands open.
    dalam(c): who stands in the doorway. langit 0..1: the clouds open."""
    def far(k):
        sky(k, ["#5f7288", "#8fa1b0", "#c3cac6"], [0, .62, 1], y1=1150)
        awan(k)

    def awan(k):
        for i in range(12):
            r = random.Random(720 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(20, 620), r.uniform(1.2, 2.4), "#74859a", .8)

    def seberang(k):                                                 # the building site, small, behind the road
        con, g = "#9b9a98", 1186
        for cxx, h in ((1130, 860),):
            for dx in (-13, 13):
                k.drawLine(cxx + dx, g, cxx + dx, g - h, P("#6c5d55", 1, 8))
            for i in range(17):
                yy = lerp(g, g - h, i / 17)
                k.drawLine(cxx - 13, yy, cxx + 13, yy - h / 17, P("#6c5d55", 1, 5))
            k.drawLine(cxx - 190, g - h + 20, cxx + 620, g - h + 20, P("#6c5d55", 1, 12))
            k.drawLine(cxx, g - h - 70, cxx + 560, g - h + 14, P("#6c5d55", 1, 4))
            k.drawLine(cxx, g - h - 70, cxx - 180, g - h + 14, P("#6c5d55", 1, 4))
            k.drawLine(cxx + 470, g - h + 20, cxx + 470, g - h + 300, P("#6c5d55", 1, 4))
        for f in range(4):
            yy = g - f * 150
            for i in range(6):
                x = 760 + i * 150
                if f == 3 and i in (0, 4, 5):
                    continue
                rect(k, x, yy - 150, 24, 150, con)
                k.drawRect(skia.Rect.MakeXYWH(x, yy - 150, 24, 150), P("#4d4b55", 1, 4))
            x1 = 730, (880 if f != 3 else 500)
            rect(k, 730 if f != 3 else 880, yy - 168, x1[1], 22, con)
            k.drawRect(skia.Rect.MakeXYWH(730 if f != 3 else 880, yy - 168, x1[1], 22), P("#4d4b55", 1, 4))
        for i in range(12):                                          # a fence of sheets
            x = 560 + i * 110
            k.drawRect(skia.Rect.MakeXYWH(x, 1070, 108, 122), P("#8e9a78" if i % 2 else "#a0ab88"))
            k.drawRect(skia.Rect.MakeXYWH(x, 1070, 108, 122), P("#4d4b55", 1, 4))

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-900, 1186, 2200, 2100), P(shader=lin((0, 1186), (0, 1900), ["#8b929b", "#686f7a", "#454b57"], [0, .35, 1])))
        k.drawLine(-900, 1186, 2200, 1186, P("#4d4b55", 1, 5))
        for i in range(22):
            k.drawPath(poly([(-900 + i * 150, 1462), (-816 + i * 150, 1462), (-800 + i * 150, 1482), (-890 + i * 150, 1482)]), P("#e4e2d8", .7))
        for x, y, w in ((470, 1330, 170), (900, 1400, 220), (1300, 1300, 150), (-120, 1420, 210), (620, 1560, 260), (160, 1600, 200)):
            oval(k, x, y, w, w * .10, "#b9c9d8", .6)
            oval(k, x - w * .1, y - 2, w * .6, w * .04, "#eef5fa", .6)
        k.drawRect(skia.Rect.MakeLTRB(HX0 - 200, 520, HX1, 1214), P(shader=lin((0, 520), (0, 1214), ["#cbb99f", "#a8947a"])))    # ---- the house
        empat_.bata(k, HX0 - 200, 20, 620, 1180, "#a5846a", "#5d4c43", seed=21, miss=.86)
        shape(k, poly([(HX0 - 260, 530), (HX1 + 46, 530), (HX1 - 40, 390), (HX0 - 260, 390)]), "#7d5148", INK, 7)
        for i in range(24):
            k.drawLine(HX0 - 240 + i * 52, 526, HX0 - 240 + i * 50 - 20, 394, P("#5f3a35", .6, 4))
        k.drawLine(HX1, 530, HX1, 1214, P(INK, 1, 7))
        for x in (-210, -540):                                       # barred windows
            rect(k, x, 760, 200, 236, "#ffe2a0", .55)
            rect(k, x, 760, 200, 236, "#5b7086", .6)
            bars(k, x, 760, 200, 236, 5, 7, curls=False)
            k.drawRect(skia.Rect.MakeXYWH(x, 760, 200, 236), P(INK, 1, 22))
            k.drawRect(skia.Rect.MakeXYWH(x, 760, 200, 236), P("#f3e8da", 1, 13))
        shape(k, poly([(DX0 - 60, 752), (DX1 + 60, 752), (DX1 + 34, 700), (DX0 - 34, 700)]), "#8b5b52", INK, 6)
        rect(k, DX0 - 40, 1206, DX1 - DX0 + 80, 30, "#8f8a84")
        k.drawRect(skia.Rect.MakeXYWH(DX0 - 40, 1206, DX1 - DX0 + 80, 30), P(INK, 1, 5))
        k.drawLine(HX0 - 200, 1214, DX0 - 40, 1214, P(INK, 1, 5))
        k.drawLine(DX1 + 40, 1214, HX1, 1214, P(INK, 1, 5))

    with cam(c, cx, cy, z, par=.15):
        bg(c, ("s5_hd_langit", blur), far, blur=blur)
        if langit > 0:
            glow(c, 700, 700, 900, "#ffe2b0", .7 * langit)
    with cam(c, cx, cy, z, par=.72):
        lebar(c, ("s5_hd_seberang", blur), seberang, -300, 1900, 100, 1240, blur=blur)
    with cam(c, cx, cy, z):
        lebar(c, ("s5_hd", blur), base, -900, 2200, 380, 2100, blur=blur)
        r = skia.Rect.MakeLTRB(DX0, DY0, DX1, 1210)
        c.save()
        c.clipRect(r)
        c.drawRect(r, P(shader=lin((0, DY0), (0, 1210), ["#3d3348", "#6d5c70", "#584a5a"], [0, .7, 1])))
        glow(c, 160, 900, 240, "#ffd9a0", .45 * buka)
        if dalam:
            dalam(c)
        a = buka * math.pi / 2 * .93
        w, h = (DX1 - DX0) * math.cos(a), 30 * math.sin(a)
        q = poly([(DX0, DY0 - 2), (DX0 + w, DY0 + h * .2 - 2), (DX0 + w, 1212 - h), (DX0, 1212)])
        shape(c, q, "#2f6a5d", INK, 6, shader=lin((DX0, 0), (DX0 + w, 0), [shade("#2f6a5d", -.35 * buka), shade("#37796a", -.2 * buka)]))
        m = lambda u, v: (lerp(DX0, DX0 + w, u), lerp(lerp(DY0, DY0 + h * .2, u), lerp(1212, 1212 - h, u), v))
        for v0, v1 in ((.07, .43), (.53, .94)):
            g = poly([m(.16, v0), m(.84, v0), m(.84, v1), m(.16, v1)])
            c.drawPath(g, P("#245247"))
            c.drawPath(g, P(INK, 1, 4))
        if buka < .9:
            c.drawCircle(*m(.90, .48), 8, P("#ffd766"))
            c.drawCircle(*m(.90, .48), 8, P(INK, 1, 4))
        c.restore()
        c.drawRect(r, P(INK, 1, 22))
        c.drawRect(r, P("#245247", 1, 14))


BASAH = tint(.88, .92, 1.02, sat=.90)                                # people in that rain


def di_luar(c, t, cam_, orang, buka=1.0, kuat=1.3, basah=(), kering=None, depan=None, dalam=None, langit=0.0, v=.56):
    """A scene in front of the house in the rain: orang(c) draws the people and returns nothing. basah: Actors whose heads are wet (read after
    drawing). kering(): umbrellas as tuples, rain does not fall under them."""
    cx, cy, z = cam_
    hadapan(c, cx, cy, z, t, buka, dalam=dalam, langit=langit)
    with cam(c, cx, cy, z):
        rain(c, t, kuat, .45, .12, 5, near=False)
        with layer(c, cf=BASAH):
            orang(c)
        for i, a in enumerate(basah):
            if a.j:
                head_wet(c, a.j, t, 3 + i, .7)
                drips_from(c, a.j, t, 3)
        um = kering() if kering else []
        for u in um:
            umbrella_splash(c, *u, t)
        splashes(c, t, 1262, 1470, 34, .55, 7, cx - 480, cx + 480)
        rain(c, t, kuat, .78, .12, 9, clip=[umbrella_mask(*u) for u in um] or None)
        if depan:
            depan(c)
    vignette(c, v)


def baring(c, t, x, y, look=R_, e=PEJAM, tangan=None, s=None, over=None):
    """Somebody lies on his back on the wet ground, head to the left; x = the middle of the body, y = the ground. tangan: where the near hand
    lies (world point). Returns (place of the near hand, place of the head)."""
    s = s or LOOKS[look]["size"]
    L = s * (LEG + TORSO + NECK + 2 * R)
    feet, back = x + L / 2, y - 30 * s
    oval(c, x, y + 4, L * .52, 20 * s, "#2b3348", .45)
    oval(c, x - L * .1, y + 10, L * .62, 15 * s, "#cfdce8", .35)
    un = lambda q: Wd(-(q[1] - back), q[0] - feet)                   # world -> the turned canvas
    p = pose(x=0, y=0, s=s, f=1, turn=.42, breathe=.5, lean=2, aF=un(tangan) if tangan else (44, 84), aB=(4, 118), lF=(20, 0), lB=(-4, 0), wet=1, nod=.05)
    c.save()
    c.translate(feet, back)
    c.rotate(-90)
    j = person(c, look, p, e, t, LOOKS[look]["seed"], over=over)
    c.restore()
    world = lambda q: (feet + q[1], back - q[0])
    return world(j.hF), world(j.head), j


# ================================================================= the hook
def rebah(c, t, d, A):
    a = "n01"
    t1, t2 = A.w(a, "akhirnya") - .22, A.w(a, "melindungi") - .22
    if t < t1:                                                       # she, in the rain, years ago
        memory(c, lambda q: satu.breakdown(q, t + 1.2, 9.0, Then(payungi=99, biarkan=99)))
        vignette(c, .35)
        return
    if t < t2:                                                       # he, in the same rain
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        cx, cy, z = lerp(610, 560, k), lerp(1120, 1130, k), lerp(1.28, 1.62, k)

        def orang(q):
            baring(q, t, 640, 1330)
        di_luar(c, t, (cx, cy, z), orang, kuat=1.5, v=.66)
        return
    u, D = t - t2, d - t2                                            # how it came to that
    k = smooth(u / D)
    cx, cy, z = lerp(672, 664, k), lerp(1000, 985, k), lerp(1.90, 2.15, k)
    r, g = lindungan(t, -5)

    def orang(q):
        with layer(q, cf=tint(.20, .20, .30, sat=.4)):               # whose hand it was: only a shadow yet
            Actor(AZ, 448, f=1, e=NEUTRAL).draw(q, t)
        peluk(q, t, r, g, -4)
    di_luar(c, t, (cx, cy, z), orang, basah=(r,), kuat=1.5, v=.62)
    flash(c, .8 * bump(u, 0, .03, .07, .35), "#e6efff")


def lindungan(t, t0, e=SAKIT, eg=ex(happy=-1, ba=.9, mc=-.35, mw=.2, tear=.8, blush=.6)):
    """Rizal with his back to the danger, Shila in his arms from t0."""
    r = Actor(R_, 610, f=1, e=e, wet=1).body(t0 - .6, t0, hip=.62, lean=13, nod=.45)
    g = Actor(S, 742, f=-1, y=GY + 14, e=eg, wet=.7).hands(t0 - .5, t0, F=(30, 60), B=(24, 66))
    return r, g


def peluk(c, t, r, g, t0, talk=0.0):
    return hug(c, t, t0, r, g, talk_b=talk)


# ================================================================= the stall, months later
GX = 560                                                             # the middle of the stall


def gerai_kita(c, x, y, t, depan=False):
    """Mira's and Sofea's stall: two poles, a striped roof, a sign; depan=True draws the table in front of them."""
    if depan:
        satu.kuih_table(c, x, y)
        steam(c, x - 110, y - 214, t, .8, .4)
        return
    for sx in (-250, 250):
        c.drawLine(x + sx, y, x + sx, y - 560, P(INK, 1, 20))
        c.drawLine(x + sx, y, x + sx, y - 560, P("#a8713f", 1, 11))
    w, y0 = 300, y - 660
    for i in range(8):                                               # roof
        a, b = -w + i * w / 4, -w + (i + 1) * w / 4
        q = skia.Path()
        q.moveTo(x + a * .86, y0)
        q.lineTo(x + b * .86, y0)
        q.lineTo(x + b, y0 + 104)
        q.quadTo(x + (a + b) / 2, y0 + 150, x + a, y0 + 104)
        q.close()
        shape(c, q, "#f2a3ae" if i % 2 else "#fff3d6", INK, 5)
    r = skia.Rect.MakeXYWH(x - 196, y0 - 88, 392, 84)
    c.drawRoundRect(r, 14, 14, P("#2f6a5d"))
    c.drawRoundRect(r, 14, 14, P(INK, 1, 6))
    text(c, "KUIH MIRA & SOFEA", x, y0 - 33, font("Baloo2-ExtraBold", 41), "#ffe9b0")


def gerai_tempat(c, t, cam_, hujan=0.0, orang=None, belakang=None, depan=None, kering=None, mood=None):
    """The stall by the kampung road. belakang(c): who stands behind the table; orang(c): who stands before it. hujan 0..1."""
    cx, cy, z = cam_
    wet = mood or ("rain" if hujan > .5 else "day")
    kampung(c, wet, cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        if hujan > 0:
            rain(c, t, 1.0 * hujan, .4, .12, 5, near=False)
        gerai_kita(c, GX - 300 if orang and not belakang else GX, GY - 22, t)
        if belakang:
            belakang(c)
        gerai_kita(c, GX - 300 if orang and not belakang else GX, GY + 8, t, True)
        if orang:
            orang(c)
        um = kering() if kering else ([berempat.p] if hujan > 0 and getattr(berempat, "p", None) else [])
        if hujan > 0:
            for u in um:
                umbrella_splash(c, *u, t)
            splashes(c, t, 1262, 1430, int(30 * hujan), .5)
            rain(c, t, 1.0 * hujan, .7, .12, 9, clip=[umbrella_mask(*u) for u in um] or None)
        if depan:
            depan(c)


def berempat(c, t, x, em=SENYUM, es=SENYUM, eg=JOY, ez=JOY, tm=0.0, ts=0.0, tg=0.0, s=1.62, a=0.0):
    """Two mothers and two children under Sofea's umbrella with the yellow patch; Mira holds it in the middle."""
    hold = {}

    def um(q, xx, yy):
        hold["p"] = berempat.p = (xx, yy, s, a + 1.2 * math.sin(t * 1.9))
        payung_kita(q, *hold["p"])
    sof_ = Actor(F_, x + 124, f=-1, e=es).hands(-2, -1, F=(40, 78), B=(8, 116))
    sof_.draw(c, t, ts)
    m = Actor("wife_masak", x - 62, f=1, e=em).hands(-2, -1, F=(62, -18), B=(10, 116)).hold("F", um)
    m.draw(c, t, tm)
    g = Actor(S, x - 138, f=1, y=GY + 16, e=eg).hands(-2, -1, F=(14, 100), B=(20, 96))
    g.draw(c, t, tg)
    z = Actor(Z, x + 44, f=-1, y=GY + 20, e=ez).hands(-2, -1, F=(20, 96), B=(14, 104))
    z.draw(c, t)
    return hold["p"]


def title(c, t, d, A):
    k = smooth(t / d)
    z = lerp(1.0, 1.07, k)
    hadapan(c, 620, 940, 1.3 * z, t, 0, blur=10)
    full(c, "#0c1326", .50)
    rain(c, t, 1.0, .4, .12, 5, near=False)
    with cam(c, 540, 760, z):
        glow(c, 540, 720, 620, "#ffd27a", .62)
        payung_kita(c, 540, 850, 2.1, 0, patch=False)
        with layer(c, cf=tint(.20, .21, .30, sat=.6)):               # under it: a father who bends over his child
            c.save()
            c.translate(540, 1075)
            c.scale(.92, .92)
            c.translate(-676, -GY)
            r, g = lindungan(t, -5)
            peluk(c, t, r, g, -4)
            c.restore()
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 860), (0, 1260), [C("#0a0f20", 0), C("#0a0f20", .90)])))
    title_words(c, t, ["SATU", "PAYUNG 5"], "Payung terakhir", y=1340, t0=.10)
    rain(c, t, .8, .5, .12, 9)
    vignette(c, .55)


# ================================================================= before this, and the recording
BX = 610                                                             # the bed in Sofea's room


def bilik_sofea(c, cx, cy, z, t, blur=0):
    """Sofea's room in the evening: a lamp, a big bed, a barred window with night behind it."""
    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1184), P(shader=lin((0, -MY), (0, 1184), ["#3f3852", "#5b4e69", "#6f5d74"], [0, .55, 1])))
        for i in range(-3, 18):
            k.drawRect(skia.Rect.MakeXYWH(i * 76, 300, 34, 840), P("#ffffff", .035))
        k.drawLine(-MX, 292, W + MX, 292, P("#b18a3a", 1, 6))
        r = skia.Rect.MakeXYWH(90, 450, 270, 380)
        k.drawRect(r, P(shader=lin((0, 450), (0, 830), ["#121c38", "#2c4170"])))
        for i in range(14):
            q = random.Random(i + 90)
            k.drawCircle(q.uniform(100, 350), q.uniform(460, 700), 2.2, P("#ffffff", .7))
        k.drawCircle(290, 540, 30, P("#ffeec2"))
        bars(k, 90, 450, 270, 380, 5, 8)
        k.drawRect(r, P(INK, 1, 26))
        k.drawRect(r, P("#d9cbbd", 1, 16))
        for x, sg in ((52, 1), (398, -1)):
            q = poly([(x - sg * 30, 400), (x + sg * 62, 400), (x + sg * 20, 760), (x + sg * 34, 1120), (x - sg * 30, 1120)])
            shape(k, q, "#7c3e55", INK, 6)
        k.drawLine(0, 396, 450, 396, P(INK, 1, 18))
        k.drawLine(0, 396, 450, 396, P("#b18a3a", 1, 10))
        rect(k, -MX, 1136, W + 2 * MX, 48, "#a79aa0")
        k.drawLine(-MX, 1136, W + MX, 1136, P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1184, W + MX, H + MY), P(shader=lin((0, 1184), (0, H), ["#7d6560", "#5c4a4a", "#352b31"], [0, .35, 1])))
        k.drawLine(-MX, 1184, W + MX, 1184, P(INK, 1, 5))
        x0, x1 = BX - 330, BX + 330                                  # bed: headboard, blanket
        q = skia.Path()
        q.moveTo(x0 + 10, 1130)
        q.lineTo(x0 + 10, 900)
        q.cubicTo(x0 + 10, 790, x1 - 10, 790, x1 - 10, 900)
        q.lineTo(x1 - 10, 1130)
        q.close()
        shape(k, q, "#a8506a", INK, 7)
        for i in range(5):
            k.drawCircle(x0 + 110 + i * 110, 930, 7, P("#7c3750"))
        for sx in (x0 + 40, x1 - 40):
            k.drawLine(sx, 1230, sx, 1268, P(INK, 1, 24))
        rect(k, x0, 1108, 660, 138, "#8b6f93", r=24)
        k.drawRoundRect(skia.Rect.MakeXYWH(x0, 1108, 660, 138), 24, 24, P(INK, 1, 6))
        rect(k, x0, 1100, 660, 62, "#d9cfe0", r=26)
        k.drawRoundRect(skia.Rect.MakeXYWH(x0, 1100, 660, 62), 26, 26, P(INK, 1, 6))
        rect(k, 980, 1040, 130, 22, "#8a5a46")                       # a small table with a lamp
        k.drawRect(skia.Rect.MakeXYWH(980, 1040, 130, 22), P(INK, 1, 5))
        for sx in (998, 1092):
            k.drawLine(sx, 1062, sx, 1262, P(INK, 1, 14))
        k.drawLine(1045, 1040, 1045, 950, P(INK, 1, 14))
        shape(k, poly([(1000, 950), (1090, 950), (1072, 870), (1018, 870)]), "#ffe2a0", INK, 6)
    with cam(c, cx, cy, z):
        bg(c, ("s5_bilik", blur), base, blur=blur)
        glow(c, 1045, 920, 620, "#ffcf8a", .50)


def berdua(em=SAD, es=SAD):
    """Mira (left) and Sofea (right) on the edge of the bed."""
    m = Actor(M, 480, f=1, y=GY + 20, e=em).sit(-9, -8).hands(-9, -8, F=(50, 80), B=(44, 84))
    s = Actor(F_, 720, f=-1, y=GY + 20, e=es).sit(-9, -8).hands(-9, -8, F=(50, 80), B=(42, 84))
    return m, s


TEL = lambda k, x, y: phone(k, x - 6, y - 26, 1.05, 8, 1)
TELX, TELY = 592, 1094                                               # where it lies on the bed, between the two


def telefon_letak(q):
    """Her telephone, laid down flat: dark, seen from the side."""
    q.save()
    q.translate(TELX, TELY)
    q.scale(1, .55)
    phone(q, 0, 0, 1.05, 82, .0)
    q.restore()


def di_bilik(c, t, cam_, m, s, tm=0.0, ts=0.0, mk=None, sk=None, over=None, v=.52, bawah=None):
    cx, cy, z = cam_
    bilik_sofea(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.95, .93, .98)):
            if bawah:
                bawah(c)
            m.draw(c, t, tm, **mira(**(mk or {})))
            s.draw(c, t, ts, **sof(.42, 1.0, **(sk or {})))
            if over:
                over(c)
    vignette(c, v)


def jawapan(c, t, d, A):
    a = "n03"
    t1, t2 = A.w(a, "Semalam") - .2, A.w(a, "tapi") - .2
    if t1 <= t < t2:                                                 # yesterday
        ta = A.w(a, "Aku", n=3) - .2
        if t < ta:
            u, D = t - t1, ta - t1
            k = smooth(u / D)
            r = empat_.riz(empat_.RX - 60, e=ex(eye=.95, by=.15, ba=1.0, mc=-.25, mw=.26, well=1, tear=.6, blush=.4))
            r.now = t
            empat_.dengan_gelang(r, hand=(104, 30))
            p = empat_.Berpayung(empat_.MX_, em=RINDU, eg=ex(eye=1.1, by=.4, ba=.7, mc=-.05, mw=.18, well=.7, blush=.7))
            memory(c, lambda q: empat_.hujan_tapak(q, t, (lerp(520, 540, k), camy(1.5, 1310), lerp(1.50, 1.62, k)), p=p, r=r))
            nama(c, "RIZAL", 820, 486, prog(u, .25, .6))
            return
        memory(c, lambda q: empat_.hulur(q, 1.2 + (t - ta), 4.2, Then(tepat=1.9)))
        return
    k = smooth(t / t1) if t < t1 else smooth(prog(t, t2, d))
    m, s = berdua(SAD, SAD)
    m.hands(-7, -6, F=(54, 46), B=(50, 60)).hold("F", lambda q, x, y: gelang(q, x + 4, y - 14, 1.3, -6, .5 + .5 * math.sin(t * 2.4)))
    m.body(-7, -6, nod=.45)
    if t < t1:
        cam_ = (500, lerp(1000, 990, k), lerp(1.70, 1.85, k))
    else:
        m.feel(t2 + .2, SEMBAB)
        cam_ = (494, lerp(985, 975, k), lerp(2.35, 2.60, k))
    di_bilik(c, t, cam_, m, s)
    if t < t1:
        nama(c, "MIRA", 330, 800, prog(t, .55, .9))
    label(c, "SEBELUM INI", t, .15, 2.4, 210)


def dengar(c, t, d, A):
    a = "s01"
    cx, cy, z = push(t, d, (606, 616), (1.62, 1.76), feet=1330, seed=61)
    m, s = berdua(SAD, CEMAS)
    m.body(-7, -6, nod=.4).body(.6, 1.0, nod=0).feel(.7, TERGAMAM)
    m.hands(-7, -6, F=(54, 46), B=(50, 60)).hands(.08, .50, F=(20, 100)).hands(.78, 1.25, F=(50, 80))         # the bangle goes into her pocket

    def saku(q, x, y):
        k = ss(t, .46, .66)
        gelang(q, x + 4 * (1 - k), y - 14 + 22 * k, 1.3 - .95 * k, -6, 0)
    m.hold("F", saku, -99, .66)
    s.hands(-7, -6, F=(50, 80)).hands(.05, .40, F=(14, 104)).hands(.46, .98, F=(78, 32)).body(.4, .9, lean=8)              # and Sofea's telephone out of hers

    def keluar(q, x, y):
        k = ss(t, .40, .56)
        phone(q, x - 6 * k, y - 26 * k + 8 * (1 - k), .35 + .70 * k, 8, k)
    s.hold("F", keluar, .40)
    di_bilik(c, t, (cx, cy, z), m, s, ts=A.talk(a, t))


def rakaman(c, t, d, A):
    """The telephone plays what he once said. His voice as a line that jumps; then the two who listen."""
    a = "b01"
    t2 = A.w(a, "Anak-anak") - .25
    k = smooth(t / d)
    if t < t2:
        with cam(c, 540, 960, lerp(1.06, 1.12, k)):
            baked(c, "s5_dekat", lambda q: bilik_sofea(q, 700, 900, 2.4, 0), blur=16)
        with cam(c, 540, 900, lerp(1.0, 1.10, k)):
            full(c, "#141022", .35)
            glow(c, 540, 820, 620, "#6fa8ff", .35)
            lengan(c, (1500, 1560), (742, 1120), 96, SOFEA_LENGAN, 1.0, .8)
            c.save()
            c.translate(540, 800)
            c.rotate(-5)
            r = skia.Rect.MakeLTRB(-205, -370, 205, 370)
            c.drawRoundRect(r, 44, 44, P("#14161f"))
            c.drawRoundRect(r, 44, 44, P(INK, 1, 9))
            q = skia.Rect.MakeLTRB(-180, -336, 180, 336)
            c.drawRoundRect(q, 24, 24, P(shader=lin((0, -336), (0, 336), ["#22304f", "#151c33"])))
            text(c, "RAKAMAN", 0, -240, font("Poppins-Bold", 40), "#dbe7ff", track=4)
            on = .5 + .5 * math.sin(t * 5)
            c.drawCircle(0, -180, 11, P("#ff5a52", .4 + .6 * on))
            lv = A.talk(a, t)
            for i in range(15):
                h = 14 + 150 * lv * abs(math.sin(i * 1.7 + t * (9 + i % 4))) * (1 - abs(i - 7) / 10)
                x = -147 + i * 21
                c.drawLine(x, -h / 2 - 10, x, h / 2 - 10, P("#ff8d7e", 1, 12))
            c.drawLine(-140, 150, 140, 150, P("#50608a", 1, 9))
            c.drawLine(-140, 150, -140 + 280 * clamp((t + .4) / (d + .6)), 150, P("#ffffff", 1, 9))
            c.drawCircle(0, 236, 46, P("#ff8d7e"))
            for sx in (-13, 13):
                c.drawLine(sx, 218, sx, 254, P("#151c33", 1, 12))
            c.restore()
            big_hand(c, (1500, 1560), (752, 1060), 78, SOFEA_LENGAN)
        vignette(c, .62)
        return
    u, D = t - t2, d - t2
    k = smooth(u / D)
    m, s = berdua(TERGAMAM, MALU)
    m.feel(t2 + .5, FEAR).hands(t2 + .5, t2 + 1.0, F=(34, 30)).body(-7, -6, lean=6, nod=.2)
    s.hands(-7, -6, F=(78, 32)).hold("F", TEL).body(-7, -6, lean=8, nod=.45)
    di_bilik(c, t, (604, lerp(1000, 985, k), lerp(2.0, 2.2, k)), m, s, v=.64)


def simpan(c, t, d, A):
    a = "s02"
    tp = A.w(a, "Tapi") - .2
    cx, cy, z = push(t, d, (704, 712), (2.25, 2.55), feet=(1400, 1420), seed=62)
    m, s = berdua(SAD, MALU)
    tl = A.e(a) - .15                                                # she lays it down
    s.hands(-7, -6, F=(78, 32)).hold("F", TEL, -99, tl + .42).body(-7, -6, lean=6, nod=.4).hands(tp - .4, tp + .1, F=(46, 62)).feel(tp, SEBAK).body(tp, tp + .5, nod=.1)
    s.hands(tl, tl + .40, F=Wd(TELX + 16, TELY - 4)).hands(tl + .46, tl + .9, F=(92, 60))
    di_bilik(c, t, (cx, cy, z), m, s, ts=A.talk(a, t), v=.56, bawah=telefon_letak if t >= tl + .42 else None)


def seorang(c, t, d, A):
    a = "i01"
    tk = A.w(a, "Kita") - .2
    cx, cy, z = push(t, d, (604, 600), (1.70, 1.90), feet=1345, seed=63)
    m, s = berdua(LEMBUT, SEBAK)
    s.hands(-7, -6, F=(92, 60)).body(-7, -6, nod=.35)
    s.body(tk - .2, tk + .3, nod=-.05).feel(tk + .4, ex(eye=1.0, by=.1, ba=.6, mc=.2, mw=.25, well=1, tear=.4, blush=.5))

    sh = solve(s.pose_at(t)).hF                                      # she is drawn after Mira: her hand has to be known before
    m.hands(-7, -6, F=(50, 80)).hands(.15, .75, F=Wd(sh[0] - 6, sh[1] - 7)).body(.1, .7, lean=13).feel(tk, TEGUH)

    def over(q):
        arm(q, m.j.sF, m.j.eF, m.j.hF, m.s, LOOKS[M], True)
    di_bilik(c, t, (cx, cy, z), m, s, tm=A.talk(a, t), over=over, bawah=telefon_letak)


# ================================================================= the police station, and the man who hears of it
def balai_luar(c, cx, cy, z, t):
    """A small police station in the morning, without any real emblem."""
    def far(k):
        sky(k, ["#8fc3e0", "#cfe5ea", "#fff0d2"], [0, .6, 1], y1=1150)
        glow(k, 300, 980, 700, "#fff0c0", .7)
        for i in range(7):
            r = random.Random(760 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(40, 520), r.uniform(1.0, 1.9), "#ffffff", .8)

    def base(k):
        for i in range(16):
            r = random.Random(780 + i)
            bush(k, -300 + i * 112, 1196, r.uniform(1.0, 1.6), r.choice(["#6ba36a", "#5b9160", "#7fb37a"]), i)
        k.drawRect(skia.Rect.MakeLTRB(360, 560, 1500, 1196), P(shader=lin((0, 560), (0, 1196), ["#f1f4f7", "#d3dbe3"])))
        k.drawRect(skia.Rect.MakeLTRB(360, 560, 1500, 1196), P(INK, 1, 7))
        rect(k, 360, 1060, 1140, 136, "#31578f")
        k.drawLine(360, 1060, 1500, 1060, P(INK, 1, 5))
        shape(k, poly([(310, 566), (1550, 566), (1500, 470), (400, 470)]), "#31578f", INK, 7)
        rect(k, 560, 600, 470, 96, "#31578f", r=12)
        k.drawRoundRect(skia.Rect.MakeXYWH(560, 600, 470, 96), 12, 12, P(INK, 1, 6))
        text(k, "BALAI POLIS", 795, 672, font("Baloo2-ExtraBold", 68), "#ffffff", track=4)
        rect(k, 700, 800, 190, 396, "#fff0c4")                       # an open, lit door
        glow(k, 795, 980, 300, "#ffe6a8", .7)
        k.drawRect(skia.Rect.MakeXYWH(700, 800, 190, 396), P(INK, 1, 16))
        k.drawRect(skia.Rect.MakeXYWH(700, 800, 190, 396), P("#31578f", 1, 8))
        for x in (440, 980):
            rect(k, x, 800, 170, 170, "#9fc3dc")
            k.drawLine(x + 30, 960, x + 110, 810, P("#ffffff", .5, 14))
            k.drawLine(x + 85, 800, x + 85, 970, P(INK, 1, 6))
            k.drawRect(skia.Rect.MakeXYWH(x, 800, 170, 170), P(INK, 1, 7))
        rect(k, 640, 1196, 320, 22, "#b9bfc6")
        rect(k, 610, 1216, 380, 24, "#a7aeb6")
        for y, x, w in ((1196, 640, 320), (1216, 610, 380)):
            k.drawRect(skia.Rect.MakeXYWH(x, y, w, 23), P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(-900, 1236, 2200, 2100), P(shader=lin((0, 1236), (0, 1900), ["#c8c4ba", "#a9a59d", "#7c7a78"], [0, .35, 1])))
        k.drawLine(-900, 1236, 2200, 1236, P(INK, 1, 5))
        for i in range(9):
            k.drawLine(-800 + i * 340, 1236, -1000 + i * 420, 2100, P("#8f8b85", .6, 5))
        for x, y, w in ((200, 1380, 150), (760, 1440, 190)):
            oval(k, x, y, w, w * .1, "#dfeaf0", .7)
    with cam(c, cx, cy, z, par=.15):
        bg(c, "s5_balai_langit", far)
    with cam(c, cx, cy, z):
        lebar(c, "s5_balai", base, -900, 2200, 380, 2100)
        lamp = 300
        c.drawLine(lamp, 1236, lamp, 620, P(INK, 1, 18))
        c.drawLine(lamp, 1236, lamp, 620, P("#8a95a0", 1, 9))
        w = 6 * math.sin(t * 2)
        q = skia.Path()                                              # a plain blue flag
        q.moveTo(lamp, 630)
        q.cubicTo(lamp + 50, 610 + w, lamp + 90, 660 - w, lamp + 140, 636)
        q.lineTo(lamp + 140, 716)
        q.cubicTo(lamp + 90, 740 - w, lamp + 50, 690 + w, lamp, 712)
        q.close()
        shape(c, q, "#4b78ba", INK, 5)


def seiring(x0, x1, t0, t1, em=TEGUH, es=TEGUH, eg=SOFT, ez=SOFT):
    """Shila, Mira, Sofea and the boy, hand in hand, walking to the right; x = where Mira is."""
    w = dict(swing=0)
    z = Actor(Z, x0 + 246, f=1, y=GY + 16, e=ez).walk(t0, t1, x1 + 246, **w).hands(-9, -8, F=(-26, 60), B=(20, 96))
    s = Actor(F_, x0 + 148, f=1, e=es).walk(t0, t1, x1 + 148, **w).hands(-9, -8, F=(-58, 96), B=lambda q: Wd(*z.j.hF) if z.j else (40, 110))
    m = Actor(M, x0, f=1, e=em).walk(t0, t1, x1, **w).hands(-9, -8, B=lambda q: Wd(*s.j.hF) if s.j else (50, 90), F=(-54, 94))
    g = Actor(S, x0 - 112, f=1, y=GY + 14, e=eg).walk(t0, t1, x1 - 112, **w).hands(-9, -8, F=lambda q: Wd(*m.j.hF) if m.j else (40, 20), B=(10, 110))
    return z, s, m, g


def balai(c, t, d, A):
    a = "n04"
    th = A.w(a, "berpegangan") - .22
    if t < th:
        k = smooth(t / th)
        cx, cy, z = lerp(470, 560, k), camy(1.12, 1300), lerp(1.12, 1.20, k)
        balai_luar(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            z_, s, m, g = seiring(250, 560, -.5, th + .6)
            z_.draw(c, t)
            s.draw(c, t, **sof(.42, 1.0))
            m.draw(c, t, **mira())
            g.draw(c, t)
        vignette(c, .36)
        return
    u, D = t - th, d - th                                            # the two hands
    k = smooth(u / D)
    with cam(c, 540, 960, lerp(1.06, 1.12, k)):
        baked(c, "s5_balai_dekat", lambda q: balai_luar(q, 760, 900, 2.0, 0), blur=18)
    with cam(c, 540, 900, lerp(1.04, 1.16, k)):
        glow(c, 540, 860, 560, "#fff3cf", .45)
        q = ss(u, 0, .4)
        y = 880 + 7 * math.sin(t * 3.1)
        lengan(c, (1500, 400), (lerp(650, 596, q), y - 10), 96, SOFEA_LENGAN, 1.0, 1.0)
        lengan(c, (-420, 400), (lerp(430, 484, q), y + 10), 96, MIRA_LENGAN, 1.0)
        for i in range(3):                                           # fingers that close
            yy = y - 44 + i * 42
            g = quad((500, yy + 12), (575, yy - 14), (648, yy + 8))
            c.drawPath(g, P(INK, q, 46))
            c.drawPath(g, P(SKIN, q, 26))
    dust(c, t, 16, .35)
    vignette(c, .46)


def laporan(c, t, d, A):
    a = "n05"
    t1 = A.w(a, "Tapi") - .2
    if t < t1:                                                       # the report
        hit = max(.9, A.e(a) * 0 + A.w(a, "dibuat") + .18)
        k = smooth(t / t1)
        jolt = 9 * bump(t, hit, hit + .03, hit + .06, hit + .25)
        with cam(c, 540, 900 + jolt, lerp(1.0, 1.08, k)):
            def meja(q):
                q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, H), ["#b98f63", "#9c744c", "#7b5a3c"])))
                for i in range(9):
                    q.drawPath(quad((-MX, 80 + i * 240), (540, 40 + i * 240 + 30 * (i % 3)), (W + MX, 100 + i * 240)), P("#6d4d33", .45, 7))
            bg(c, "s5_meja", meja)
            glow(c, 400, 600, 700, "#fff3cf", .35)
            c.save()
            c.rotate(-3, 540, 860)
            c.drawRect(skia.Rect.MakeXYWH(214, 414, 680, 900), P("#000000", .3, blur=22))
            rect(c, 200, 390, 680, 900, "#fffdf6", r=10)
            c.drawRoundRect(skia.Rect.MakeXYWH(200, 390, 680, 900), 10, 10, P(INK, 1, 8))
            text(c, "LAPORAN", 540, 500, font("Baloo2-ExtraBold", 84), "#31578f", track=6)
            c.drawLine(270, 540, 810, 540, P("#31578f", 1, 6))
            for i in range(8):
                rect(c, 270, 600 + i * 54, (540, 500, 540, 460, 540, 520, 540, 300)[i], 13, "#b9c0ca", r=6)
            for i, x in enumerate((290, 560)):                       # two signatures, side by side
                sg = clamp(prog(t, .0 + .35 * i, .45 + .35 * i))
                q = spline([(x, 1136), (x + 30, 1080), (x + 50, 1146), (x + 84, 1084), (x + 100, 1140), (x + 140, 1100), (x + 190, 1130)])
                ms, dst = skia.PathMeasure(q, False), skia.Path()
                ms.getSegment(0, ms.getLength() * sg, dst, True)
                c.drawPath(dst, P(("#8a4d7a", "#2f6a5d")[i], 1, 8))
                c.drawLine(x - 10, 1164, x + 210, 1164, P("#6c6478", 1, 5))
            if t >= hit:                                             # the stamp
                c.save()
                c.translate(640, 800)
                c.rotate(-12)
                r = skia.Rect.MakeLTRB(-190, -62, 190, 62)
                c.drawRoundRect(r, 14, 14, P("#c5333c", .92, 10))
                text(c, "DITERIMA", 0, 24, font("Baloo2-ExtraBold", 74), "#c5333c", .92, track=3)
                c.restore()
            c.restore()
            up = ss(t, hit - .55, hit - .25) * (1 - ss(t, hit + .25, hit + .7))
            if up > 0:
                yy = lerp(-500, 0, up) + lerp(-150, 0, ss(t, hit - .12, hit)) - 150 * ss(t, hit + .1, hit + .3)
                rect(c, 470, 650 + yy, 330, 84, "#5d3a2e", r=14)
                c.drawRoundRect(skia.Rect.MakeXYWH(470, 650 + yy, 330, 84), 14, 14, P(INK, 1, 8))
                big_hand(c, (1120, 60 + yy), (640, 610 + yy), 84, ("#40598a", .6))
        vignette(c, .46)
        return
    u, D = t - t1, d - t1                                            # he reads it on his telephone
    k = smooth(u / D)
    tt = A.w(a, "tahu") - t1
    full(c, "#0b0c14")
    with cam(c, 540, lerp(900, 880, k), lerp(1.0, 1.10, k)):
        for i in range(6):
            c.drawLine(-200 + i * 300, -200, -200 + i * 300, 2100, P("#1a1c2a", 1, 30))
        b = Actor(AZ, 540, f=-1, y=1990, s=3.4, e=ex(eye=.85, lid=-.2, mc=-.15, mw=.26, ba=-.3, blush=0)).feel(tt - .3, MARAH).hands(-2, -1, F=(74, 46), B=(64, 66)).body(-2, -1, nod=.35).body(tt - .1, tt + .4, nod=-.1)
        with layer(c, cf=tint(.62, .70, .98, sat=.7)):
            b.draw(c, u, turn=-.55, shadow=0)
        x, y = b.j.hF
        phone(c, x - 10, y - 70, 2.8, 12, 1)
        glow(c, x + 30, y - 120, 420, "#8fc0ff", .50 + .05 * math.sin(t * 9))
        rig.hand_draw(c, b.j.hF, b.j.s)
    vignette(c, .74)


# ================================================================= the afternoon
def kereta(c, t, d, A):
    a = "n06"
    t1 = A.w(a, "Sebuah") - .2
    ts = A.w(a, "mengejut")                                          # it stands still at this moment
    q_ = 1 - clamp((t - t1) / (ts - t1))
    x = -400 + 2460 * q_ ** 2.2                                      # comes from the right, past the door, and brakes hard; there no later picture looks for it
    jolt = 11 * bump(t, ts - .25, ts - .02, ts + .03, ts + .28)
    k, kk = smooth(t / t1), ss(t, t1 + .25, ts + .45)                # one picture without a cut: first the house, then along with the car
    cx, cy, z = lerp(lerp(300, 260, k), -235, kk), lerp(lerp(900, 930, k), camy(1.0, 1320), kk), lerp(lerp(1.02, 1.07, k), 1.0, kk)
    hadapan(c, cx + jolt, cy, z, t, 0)
    with cam(c, cx + jolt, cy, z):
        rain(c, t, 1.5, .45, .12, 5, near=False)
        with layer(c, cf=BASAH):
            c.save()
            c.rotate(-1.5 * jolt / 11, x - 200, 1330)
            car(c, x, 1352, 1.02, -1, -x / 46, .95, "#3a2b33")
            c.restore()
            wave = bump(t, ts - .55, ts - .1, ts + .05, ts + .5)     # water from the tyres
            for i in range(16):
                r = random.Random(i + 3)
                an = math.radians(r.uniform(100, 172))
                L = r.uniform(60, 210) * wave
                for wx in (x - 204, x + 202):
                    c.drawCircle(wx - 30 + math.cos(an) * L, 1340 - math.sin(an) * L * .8, r.uniform(4, 11), P("#dcecfb", .8 * wave))
        splashes(c, t, 1262, 1480, 40, .6, 7, cx - 480, cx + 480)
        rain(c, t, 1.5, .8, .12, 9)
    vignette(c, .56)


def gegar(c, t, d, A):
    """The door cut open: he hammers on one side, they stand still on the other."""
    a = "b02"
    hits = [.25, .55, .85] + [A.w(a, "Buka") + .05, A.w(a, "Buka") + .40]
    hit = max(bump(t, h - .12, h, h + .02, h + .17) for h in hits)
    cx, cy, z = push(t, d, (566, 560), (1.24, 1.34), feet=1310, seed=64)
    cx += 5 * hit
    empat_.pintu(c, cx, cy, z, t, 0, 1.0)
    with cam(c, cx, cy, z):
        empat_.daun(c, 0)
        rain_clip = skia.Rect.MakeLTRB(-600, -600, 505, 1900)
        b = Actor(AZ, 372, f=1, e=MARAH, wet=1, lean=6).hands(-2, -1, F=lambda q: Wd(lerp(452, 500, hit), lerp(880, 905, hit)), B=(44, -20))
        b.draw(c, t, A.talk(a, t))
        kx = [Actor(F_, 704, f=-1, e=TERGAMAM).hands(-2, -1, F=(40, 20), B=(34, 30)), Actor(M, 868, f=-1, e=FEAR).hands(-2, -1, F=(54, 86), B=(20, 100))]
        kx[0].walk(.55, 1.2, 722, turn=False)
        kx[1].walk(.60, 1.2, 884, turn=False)
        kids = [Actor(Z, 790, f=-1, y=GY + 18, e=FEAR).hands(-2, -1, F=(30, 50), B=(24, 60)).walk(.55, 1.2, 806, turn=False),
                Actor(S, 950, f=-1, y=GY + 16, e=FEAR).hands(-2, -1, F=(40, 30), B=(30, 40)).walk(.6, 1.2, 968, turn=False)]
        kx[0].draw(c, t, **sof(.42, 1.0))
        kx[1].draw(c, t, **mira())
        te = A.e(a) - .10                                            # and back, away from the door; the next picture goes on with this step
        for q, x1, w in ((kx[0], 806, 0), (kx[1], 980, 0), (kids[0], 900, 30), (kids[1], 1072, 30)):
            q.walk(te, d + .5, x1, swing=w, turn=False)
        for q in kids:
            q.draw(c, t)
        c.save()
        c.clipRect(rain_clip)
        head_wet(c, b.j, t, 3)
        drips_from(c, b.j, t, 4)
        splashes(c, t, 1240, 1500, 26, .5, 5, -100, 480)
        rain(c, t, 1.4, .8, .12, 9)
        c.restore()
        for h in hits:                                               # the door answers
            q = prog(t, h, h + .3)
            if 0 < q < 1:
                for i in range(5):
                    an = -.9 + i * .45
                    c.drawLine(566 + math.cos(an) * (16 + 40 * q), 905 + math.sin(an) * (16 + 40 * q), 566 + math.cos(an) * (30 + 62 * q), 905 + math.sin(an) * (30 + 62 * q), P("#fff3d0", 1 - q, 6))
    vignette(c, .56)


def bilik(c, t, d, A):
    """Mira takes the children further in; Sofea stays between them and the door."""
    a = "s03"
    tc = A.w(a, "Cepat") - .15
    cx, cy, z = push(t, d, (560, 590), (1.36, 1.46), feet=1310, seed=65)
    ruang(c, cx, cy, z, t, 1.0)
    with cam(c, cx, cy, z):
        s = Actor(F_, 306, f=1, e=FEAR).hands(-2, -1, F=(40, 30), B=(30, 40)).walk(-.55, .50, 400, swing=0).hands(.20, .60, F=(112, 10)).body(.2, .6, lean=7)
        s.hands(tc + .25, tc + .70, F=(10, 104), B=(4, 106)).turn(tc + .75, -1).hands(tc + 1.1, tc + 1.55, F=(50, 40), B=(44, 52)).feel(tc + .8, TEGUH)
        m = Actor(M, 566, f=-1, e=FEAR).hands(-2, -1, F=(30, 60), B=(-44, 92)).walk(-.55, .40, 648, swing=0, turn=False)
        t0 = A.s(a) + .55
        g = Actor(S, 658, f=-1, y=GY + 14, e=FEAR).hands(-2, -1, F=lambda q: Wd(*m.j.hB) if q < t0 - .05 else (40, 70), B=(24, 50)).walk(-.55, .40, 740, swing=24, turn=False)
        k = Actor(Z, 482, f=-1, y=GY + 20, e=FEAR).hands(-2, -1, F=(34, 50), B=(30, 60)).walk(-.55, .40, 560, swing=24, turn=False)
        k.walk(t0 - .1, d + .5, 1160, swing=30).body(t0, t0 + .3, lean=8)
        m.hands(t0 - .4, t0 - .1, F=(20, 110), B=(8, 116)).walk(t0, d + .6, 1270, swing=20).body(t0, t0 + .3, lean=9)
        g.hands(t0 - .4, t0 - .1, F=(20, 100), B=(8, 110)).walk(t0 + .1, d + .7, 1370, swing=34).body(t0, t0 + .3, lean=9)
        s.draw(c, t, A.talk(a, t), **sof(.42, 1.0))
        m.draw(c, t, **mira())
        k.draw(c, t)
        g.draw(c, t)
    vignette(c, .56)


def hentak(c, t, d, A):
    """The hall from inside: the door, a pause, and then no door any more."""
    a = "n07"
    hit = A.s(a) - .62
    pre = [hit - .78]
    jolt = 26 * math.exp(-7 * max(0, t - hit)) * (t >= hit) + sum(7 * math.exp(-12 * max(0, t - h)) * (t >= h) for h in pre)
    k = smooth(prog(t, hit, d))
    z = lerp(1.22, 1.42, k)
    cx, cy = 540 + jolt * math.sin(t * 71), lerp(950, 930, k) + jolt * math.cos(t * 83)
    x0, x1, y0, y1 = 350, 730, 560, 1216
    o = ss(t, hit, hit + .14)
    kilat = bump(t, hit, hit + .04, hit + .10, hit + .5) + .7 * bump(t, hit + .75, hit + .78, hit + .84, hit + 1.2)

    def dinding(q):
        q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1190), P(shader=lin((0, -MY), (0, 1190), ["#352d40", "#4b4055", "#594b60"], [0, .55, 1])))
        for i in range(-3, 20):
            q.drawRect(skia.Rect.MakeXYWH(i * 66, 300, 30, 840), P("#ffffff", .03))
        q.drawLine(-MX, 300, W + MX, 300, P("#8c6c2e", 1, 6))
        rect(q, -MX, 1142, W + 2 * MX, 48, "#6b5d6b")
        q.drawLine(-MX, 1142, W + MX, 1142, P(INK, 1, 5))
        q.drawRect(skia.Rect.MakeLTRB(-MX, 1190, W + MX, H + MY), P(shader=lin((0, 1190), (0, H), ["#5b4a48", "#3f3437", "#1f1a20"], [0, .35, 1])))
        for i in range(-8, 9):
            q.drawLine(540 + i * 110, 1190, 540 + i * 270, H + MY, P("#000000", .22, 4))
        q.drawLine(-MX, 1190, W + MX, 1190, P(INK, 1, 5))
        for x in (70, 850):
            rect(q, x, 600, 160, 210, "#54707a")
            q.drawRect(skia.Rect.MakeXYWH(x, 600, 160, 210), P(INK, 1, 20))
            q.drawRect(skia.Rect.MakeXYWH(x, 600, 160, 210), P("#9a7833", 1, 11))
    with cam(c, cx, cy, z):
        bg(c, "s5_hentak", dinding)
        r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        c.save()
        c.clipRect(r)
        c.drawRect(r, P(shader=lin((0, y0), (0, y1), [mixc("#54677e", "#eef5ff", min(1, kilat)), mixc("#8296a8", "#ffffff", min(1, kilat))])))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1130, x1, y1), P("#4c5562"))
        if o > 0:
            with layer(c, cf=tint(.14, .14, .20, sat=.3)):
                b = Actor(AZ, 540, f=-1, y=1206, e=MARAH, wet=1, lean=3).hands(-2, -1, F=(40, 84), B=(-40, 86))
                b.draw(c, t, turn=.05, shadow=0)
            c.save()
            c.clipRect(r)
            rain(c, t, 1.5, .8, .12, 9)
            c.restore()
        c.restore()
        w = (x1 - x0) * (1 - o)
        if o < 1:                                                    # shut, or flying open towards us
            g = .5 * jolt if t < hit else 0
            q = poly([(x0 + g, y0), (x0 + w + g, y0 - 60 * o), (x0 + w + g, y1 + 90 * o), (x0 + g, y1)])
            shape(c, q, "#245247", INK, 8)
            for v0, v1 in ((.07, .43), (.53, .94)):
                e = skia.Rect.MakeLTRB(x0 + g + w * .14, lerp(y0, y1, v0), x0 + g + w * .86, lerp(y0, y1, v1))
                c.drawRect(e, P("#1c4138"))
                c.drawRect(e, P(INK, 1, 6))
            c.drawCircle(x0 + g + w * .9, 900, 12, P("#d9ac45"))
        else:
            q = poly([(x0, y0), (x0 - 74, y0 - 52), (x0 - 74, y1 + 76), (x0, y1)])
            shape(c, q, "#1c4138", INK, 8)
        c.drawRect(r, P(INK, 1, 34))
        c.drawRect(r, P("#1f473d", 1, 22))
        if t > hit:                                                  # his shadow falls into the house
            q = poly([(x0 + 20, 1216), (x1 - 20, 1216), (x1 + 220, 1900), (x0 - 220, 1900)])
            c.drawPath(q, P(shader=lin((0, 1216), (0, 1800), [C("#b9cbe2", .30 + .5 * min(1, kilat)), C("#b9cbe2", 0)])))
            q = poly([(500, 1216), (580, 1216), (660, 1760), (420, 1760)])
            c.drawPath(q, P("#0c0a12", .55, blur=10))
            u = prog(t, hit, hit + .9)
            for i in range(22):                                      # splinters
                rr = random.Random(i + 70)
                an, sp = rr.uniform(-2.9, -.25), rr.uniform(260, 620)
                x, y = 545 + math.cos(an) * sp * u, 900 + math.sin(an) * sp * u + 900 * u * u
                if u < 1:
                    c.save()
                    c.translate(x, y)
                    c.rotate(rr.uniform(0, 360) + 500 * u)
                    rect(c, -rr.uniform(8, 22), -4, rr.uniform(16, 44), 8, "#3f7a6b")
                    c.restore()
    flash(c, .75 * bump(t, hit, hit + .03, hit + .07, hit + .30), "#e6efff")
    vignette(c, .68)


def berani(c, t, d, A):
    a = "b03"
    t1 = A.w(a, "Aku", n=1) - .2
    if t < t1:
        cx, cy, z = push(t, t1, (500, 540), (1.46, 1.60), feet=1310, seed=66)
        ruang(c, cx, cy, z, t, 1.0, lampu=.3)
        with cam(c, cx, cy, z):
            b = Actor(AZ, 190, f=1, e=MARAH, wet=1, lean=5).walk(-.6, t1 - .4, 470, swing=16).hands(A.s(a) + .2, A.s(a) + .6, F=(78, 20))
            s = Actor(F_, 660, f=-1, e=FEAR).hands(-2, -1, F=(44, 24), B=(38, 36)).walk(.5, t1 - .2, 770, turn=False)
            s.draw(c, t, **sof(.42, 1.0))
            b.draw(c, t, A.talk(a, t))
            drips_from(c, b.j, t, 4)
        full(c, "#141a30", .16)
        vignette(c, .60)
        return
    u, D = t - t1, d - t1
    cx, cy, z = face_push(u, D, 486, 1.19, (2.30, 2.75), 800, seed=67)
    ruang(c, cx, cy, z, t, 1.0, lampu=.3)
    with cam(c, cx, cy, z):
        b = Actor(AZ, 470, f=1, e=MARAH, wet=1, lean=6).hands(-2, -1, F=(78, 20)).hands(.9, 1.3, F=(20, 110))
        b.feel(A.w(a, "rumah") - t1 - .2, DENGKI)
        b.draw(c, u, A.talk(a, t))
        drips_from(c, b.j, t, 4)
    full(c, "#141a30", .18)
    vignette(c, .68)


def rempuh(c, t, d, A):
    """How they get out: Sofea hangs on his arm with both hands, and behind his back Mira runs with Shila through the door into the rain."""
    k = smooth(prog(t, .55, d - .25))
    z = lerp(1.46, 1.32, k)
    dx, dy = drift(t, .8, 90)
    cx, cy = lerp(790, 486, k) + dx, camy(z, 1310) + dy
    empat_.pintu(c, cx, cy, z, t, 1.0, 1.0)
    with cam(c, cx, cy, z):
        empat_.daun(c, 1.0)
        tl = 1.55                                                    # they are behind him now
        b = Actor(AZ, 690, f=1, e=MARAH, wet=1, lean=6, y=GY + 4).hands(-9, -8, F=(92, 24), B=(-30, 96))
        b.turn(tl, -1).feel(tl, DENGKI).hands(tl, tl + .40, F=(66, 34), B=(-84, 44)).body(tl - .40, tl - .02, lean=0).body(tl + .32, tl + .85, lean=15).walk(tl + .55, d + .3, 640, swing=0, turn=False)

        def lengannya(q, u):                                         # a place on the arm she holds, u: 0 wrist .. 1 elbow
            n = "F" if b.j.f > 0 else "B"
            h, e = getattr(b.j, "h" + n), getattr(b.j, "e" + n)
            return Wd(lerp(h[0], e[0], u), lerp(h[1], e[1], u))
        s = Actor(F_, 900, f=-1, e=TERGAMAM, y=GY + 4).walk(-.45, .30, 850, swing=0).hands(-9, -8, F=(40, 20), B=(34, 30)).hands(-.1, .30, F=lambda q: lengannya(q, .12), B=lambda q: lengannya(q, .55))
        s.feel(.2, ex(eye=1.0, by=.2, ba=.9, mc=-.35, mw=.30, mo=.5, well=1, tear=.4, blush=.2)).body(.2, .6, lean=-7).walk(tl + .1, d + .3, 776, swing=0, turn=False).body(tl + .3, d, lean=-12, hip=.74)
        p = tiga.Dua(1165, y=GY - 20, bag=False, school=False, gap=96, f=-1, em=FEAR, eg=FEAR).lari(.10, 4.0, -180, lean=13, swing=17)
        k_ = Actor(Z, 1052, f=-1, y=GY - 6, e=FEAR).hands(-9, -8, F=(22, 14), B=(16, 18))
        k_.draw(c, t)
        p.draw(c, t)
        b.draw(c, t)
        s.draw(c, t, **sof(.42, 1.0))
        drips_from(c, b.j, t, 4)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-600, -600, 505, 1900))
        splashes(c, t, 1240, 1500, 30, .55, 5, -160, 480)
        rain(c, t, 1.5, .8, .12, 9)
        c.restore()
    full(c, "#141a30", .12)
    vignette(c, .60)


def ke_depan(q, x, k, jauh=74, kecil=.86):
    """Somebody comes out of the door towards us: everything drawn inside is a little higher and smaller while k (0..1) is small."""
    k = clamp(k)
    s_ = lerp(kecil, 1, k)
    q.translate(x, GY - jauh * (1 - k))
    q.scale(s_, s_)
    q.translate(-x, -GY)


def lari(c, t, d, A):
    """Out of the door, hand in hand. Mira slips, Shila comes back to her; then he stands in the door. The last picture is the first one of the next shot."""
    tf, tb, tw = 2.30, 2.95, 3.55                                    # she falls; he is there; he comes
    q_ = ss(t, tb + .1, d - .05)
    k = smooth(t / tb)
    z = lerp(lerp(1.20, 1.05, k), 1.42, q_)
    dx, dy = drift(t, .8 * (1 - q_), 91)
    cx, cy = lerp(lerp(420, 522, k), 590, q_) + dx, camy(z, 1310) + dy
    m = Actor(M, 168, f=1, e=FEAR, wet=1).hands(-60, -59, F=(20, 110), B=TANGAN).walk(-.30, tf, MX_, swing=30).body(-.5, -.2, lean=12)
    m.feel(tf - .15, SHOCK).body(tf - .12, tf + .36, hip=.50, lean=24).hands(tf - .15, tf + .32, F=(76, 96), B=(84, 88))
    m.body(tf + .60, tf + .98, hip=.90, lean=10).turn(tf + 1.0, -1).body(tf + 1.30, tf + 1.80, hip=.52, lean=14).hands(tf + 1.0, tf + 1.55, F=(66, 40), B=(50, 96)).feel(tf + 1.15, FEAR)
    g = Actor(S, 168 - 94, f=1, y=GY + 14, e=FEAR, wet=1).hands(-60, -59, F=lambda q: Wd(*m.j.hB), B=(10, 100)).walk(-.28, tf + .06, MX_ - 94, swing=30).body(-.5, -.2, lean=11)
    g.hands(tf - .06, tf + .42, F=(54, 52), B=(40, 66)).body(tf - .05, tf + .35, lean=7, nod=.4).feel(tf + .1, SHOCK)
    g.turn(tf + 1.05, -1).body(tf + 1.0, tf + 1.4, lean=0, nod=0).feel(tf + 1.1, TERGAMAM).hands(tf + 1.1, tf + 1.6, F=(24, 96), B=(10, 104)).walk(tf + 1.45, tf + 2.25, SX_, swing=0)
    g.feel(tf + 2.0, ex(eye=1.1, by=.3, ba=.8, mc=-.3, mw=.2, well=.6, blush=.4))
    b = Actor(AZ, 84, f=1, e=MARAH, wet=1).walk(tb - .45, tb + .15, 152, swing=10).walk(tw, d - .75, 340, swing=12).walk(d - .4, d + .5, 455, swing=10)      # the same last step as in angkat
    bx = b._gait(t)[0]
    terang = ss(t, tw - .15, tw + .8)
    keluar = prog(m._gait(t)[0], 190, 430)

    def dia(q):
        with layer(q, cf=tint(*(lerp(v, 1, terang) for v in (.24, .24, .34)), sat=lerp(.45, 1, terang))):
            q.save()
            ke_depan(q, bx, (bx - 152) / 188, 92, .70)
            b.draw(q, t, shadow=terang)
            q.restore()

    def orang(q):
        q.save()
        ke_depan(q, m._gait(t)[0] - 40, keluar)
        m.draw(q, t, **mira())
        g.draw(q, t)
        q.restore()
        u = prog(t, tf + .18, tf + .80)
        if 0 < u < 1:
            for i in range(11):
                r = random.Random(i)
                an = math.radians(r.uniform(20, 160))
                q.drawCircle(MX_ + 46 + math.cos(an) * 140 * u, 1268 - math.sin(an) * 100 * u + 100 * u * u, 7.5 * (1 - u) + 2, P("#dcecfb", 1 - u))
        if t >= tw:
            dia(q)
    di_luar(c, t, (cx, cy, z), orang, basah=((m, g) if keluar >= 1 else ()) + ((b,) if terang >= 1 else ()), dalam=dia if tb - .5 < t < tw else None, kuat=1.5, v=.62)
    flash(c, .42 * bump(t, tb + .10, tb + .13, tb + .18, tb + .50), "#e6efff")


# ================================================================= a hand in the air, and somebody who stands before it
AX, SX_, MX_ = 400, 700, 850                                         # Azli, Shila, Mira (on the ground)


def mira_jatuh(e=FEAR, x=MX_):
    return Actor(M, x, f=-1, e=e, wet=1).body(-9, -8, hip=.52, lean=14).hands(-9, -8, F=(66, 40), B=(50, 96))


def shila_berdiri(e=FEAR, x=SX_):
    return Actor(S, x, f=-1, y=GY + 14, e=e, wet=1).hands(-9, -8, F=(24, 96), B=(10, 104))


def angkat(c, t, d, A):
    a = "n08"
    t1, t2, t3 = A.w(a, "Dan") - .15, A.w(a, "Rizal") - .25, A.w(a, "berdiri") - .25
    if t < t1 or t1 <= t < t2:                                       # Shila stands before her mother; he lifts his hand
        k = smooth(t / t2)
        z = lerp(1.42, 1.66, k)
        cx, cy = lerp(590, 540, k), lerp(camy(1.42, 1310), 1020, k)
        up = A.w(a, "angkat") - .1
        b = Actor(AZ, 340, f=1, e=MARAH, wet=1).walk(-.4, .5, 455, swing=10).hands(up, up + .75, F=(106, -60)).body(up, up + .7, lean=7)
        g = shila_berdiri(ex(eye=1.1, by=.3, ba=.8, mc=-.3, mw=.2, well=.6, blush=.4)).hands(.1, .4, F=(56, 6), B=(-50, 20)).hands(up + .5, up + .9, F=(34, -44), B=(28, -36)).feel(up + .4, ex(happy=-1.2, ba=.9, mc=-.4, mw=.2, tear=.5, blush=.4)).body(up + .4, up + .9, hip=.86, lean=-6, nod=.3)
        m = mira_jatuh()
        m.feel(up + .3, SHOCK).hands(up + .2, up + .7, F=(104, 10))

        def orang(q):
            m.draw(q, t, **mira())
            g.draw(q, t)
            b.draw(q, t)
        di_luar(c, t, (cx, cy, z), orang, basah=(b, g, m), kuat=1.5, v=.62)
        return
    if t < t3:                                                       # across the road a sack of cement falls
        u, D = t - t2, t3 - t2
        tl = min(.9, D * .28)
        x0 = 560
        cx, cy, z = lerp(600, 300, smooth(prog(u, tl, D))), camy(1.40, 1300), 1.40
        tapak(c, cx, cy, z, t)
        r = Actor(R_, x0, f=-1, e=TERGAMAM, wet=1).body(-2, -1, lean=6).hands(-2, -1, F=(20, 60), B=(40, 70))
        r.feel(tl - .1, FEAR).walk(tl + .1, D + .1, -190, swing=38).body(tl, tl + .25, lean=16).rest(tl, tl + .3)
        with cam(c, cx, cy, z):
            rain(c, t, 1.3, .45, .12, 5, near=False)
            f = prog(u, tl * .3, tl * .3 + .34)
            with layer(c, cf=RAINY):
                r.draw(c, u, mid=(lambda q, j: sack(q, j.head[0] + 66 * SH, j.head[1] + 4, 1.06, 14)) if f <= 0 else None)
                if f > 0:
                    sack(c, x0 + 78 + 46 * f, lerp(868, GY - 30, f * f), 1.06, 14 - 40 * f)
            empat_.debu(c, x0 + 124, GY + 6, 2.2 * (u - tl * .3 - .30), .34, "#a9aeb6")
            head_wet(c, r.j, u, 3)
            splashes(c, t, 1262, 1440, 30, .55, 7, cx - 420, cx + 420)
        rain(c, t, 1.4, .85, .12, 9)
        vignette(c, .56)
        return
    u, D = t - t3, d - t3                                            # and there he is
    k = smooth(u / D)
    cx, cy, z = lerp(600, 566, k), camy(lerp(1.42, 1.56, k), 1310), lerp(1.42, 1.56, k)
    b, r, g, m = berhadapan(-9)
    b.feel(.5, TERGAMAM)
    r.x = 900
    r.walk(-.55, .42, RX_, swing=30).body(-.5, -.3, lean=12).body(.3, .6, lean=0).hands(.35, .75, F=(30, 86), B=(-62, 62))
    g.hands(-9, -8, F=(34, -44), B=(28, -36)).hands(.8, 1.3, F=(40, 30), B=(30, 50)).body(-9, -8, hip=.86, nod=.3).body(.8, 1.3, hip=1.0, nod=-.35)
    g.feel(.9, ex(eye=1.15, by=.5, ba=.9, mc=-.05, mw=.18, well=.8, blush=.6))
    pentas(c, u, t, (cx, cy, z), b, r, g, m, turun=1.1)


RX_ = 556                                                            # where Rizal stands between them


def berhadapan(t0=-9):
    """Azli with his hand in the air, Rizal before him, Shila behind Rizal, Mira on the ground."""
    b = Actor(AZ, AX - 58, f=1, e=MARAH, wet=1, lean=5).hands(-20, -19, F=(106, -60))
    r = Actor(R_, RX_, f=-1, e=TEGUH, wet=1)
    return b, r, shila_berdiri(x=SX_ - 24), mira_jatuh(TERGAMAM, MX_ + 10)


def pentas(c, u, t, cam_, b, r, g, m, turun=None, tb=0.0, tr=0.0, v=.60):
    """The four of them in the rain. turun: when his raised hand comes down."""
    if turun is not None:
        b.hands(turun, turun + .7, F=(22, 108))

    def orang(q):
        m.draw(q, u, **mira())
        g.draw(q, u)
        r.draw(q, u, tr)
        b.draw(q, u, tb)
    di_luar(c, t, cam_, orang, basah=(b, r, g, m), kuat=1.5, v=v)


def depan_dia(turun=True):
    """The same a moment later: his hand is down, Rizal's arm keeps the child behind him."""
    b, r, g, m = berhadapan()
    if turun:
        b.hands(-7, -6, F=(22, 108))
    r.hands(-7, -6, F=(30, 86), B=(-62, 62))
    g.hands(-7, -6, F=(40, 30), B=(30, 50)).body(-7, -6, nod=-.35).feel(-7, ex(eye=1.15, by=.5, ba=.9, mc=-.05, mw=.18, well=.8, blush=.6))
    return b, r, g, m


def jangan(c, t, d, A):
    a = "r01"
    cx, cy, z = face_push(t, d, RX_ + 14, 1.18, (2.45, 2.75), 830, seed=68)
    b, r, g, m = depan_dia()
    pentas(c, t, t, (cx, cy, z), b, r, g, m, tr=A.talk(a, t), v=.60)


def buruh(c, t, d, A):
    a = "b04"
    tb = A.w(a, "Buruh") - .2
    cx, cy, z = face_push(t, d, AX - 46, 1.19, (2.35, 2.55), 830, seed=69)
    b, r, g, m = depan_dia()
    b.feel(.1, SINIS).body(tb - .1, tb + .3, nod=-.35, lean=-2)
    pentas(c, t, t, (cx, cy, z), b, r, g, m, tb=A.talk(a, t), v=.62)


def ayahnya(c, t, d, A):
    a = "r02"
    ti = A.w(a, "Itu") - .2
    cx, cy, z = push(t, d, (604, 616), (1.95, 2.25), feet=(1390, 1420), seed=70)
    b, r, g, m = depan_dia()
    r.feel(ti, ex(eye=.95, by=.1, ba=.75, mc=-.12, mw=.24, well=1, tear=.4, blush=.3))
    g.hands(ti, ti + .5, F=(56, 2)).feel(ti + .2, ex(eye=1.1, by=.5, ba=1.0, mc=.1, mw=.2, well=1, tear=.6, blush=.8))
    pentas(c, t, t, (cx, cy, z), b, r, g, m, tr=A.talk(a, t), v=.56)


def t1_(A):
    return A.w("n09", "Rizal")


def payung(c, t, d, A):
    """No blow is drawn. Mira sees it; then his feet, which do not move; then he turns his back to it and becomes a roof."""
    a = "n09"
    h1, h2 = A.w(a, "Sekali") + .02, A.w(a, "Dua") + .02
    t1, t2, t3 = A.w(a, "Rizal") - .2, A.w(a, "Dia", n=2 if A.w(a, "Dia", n=1) < t1_(A) else 1) - .25, A.w(a, "jadi") - .15
    kena = lambda h: bump(t, h, h + .03, h + .07, h + .34)
    hit = max(kena(h1), kena(h2))
    if t < t1:
        cx, cy, z = push(t, t1, (MX_ + 6, MX_), (2.0, 2.3), feet=(1400, 1440), seed=71)
        cx += 12 * hit * math.sin(t * 90)
        m = mira_jatuh(FEAR).feel(h1 - .05, SHOCK, .12).feel(h1 + .45, ex(eye=1.0, by=.3, ba=1, mc=-.45, mw=.22, well=1, tear=.7, blush=.3)).feel(h2 - .02, SAKIT, .12).hands(h1 - .4, h1 + .05, F=(104, 6)).hands(h2, h2 + .35, F=(34, -26), B=(30, -20)).body(h2, h2 + .3, nod=.5)

        def orang(q):
            m.draw(q, t, **mira())
        di_luar(c, t, (cx, cy, z), orang, basah=(m,), kuat=1.6, v=.66)
        flash(c, .80 * hit, "#eef4ff")
        return
    if t < t2:                                                       # he does not run
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        b, r, g, m = depan_dia()
        r.feel(-5, SAKIT).body(-7, -6, lean=-7, hip=.95).body(.1, .6, lean=0, hip=1.0).feel(.35, TEGUH)
        g.feel(-5, CRY).hands(-5, -4, F=(52, 4), B=(46, 20))
        pentas(c, u, t, (lerp(590, 600, k), camy(1.85, 1380), lerp(1.80, 1.92, k)), b, r, g, m, v=.60)
        return
    u, D = t - t2, d - t2
    k = smooth(u / D)
    tj = t3 - t2
    r = Actor(R_, RX_, f=-1, e=TEGUH, wet=1).hands(-7, -6, F=(12, 108), B=(-8, 110)).turn(0, 1).feel(.1, LEMBUT).feel(.9, SAKIT).body(.2, .75, hip=.62, lean=13, nod=.45)
    g = Actor(S, SX_ - 24, f=-1, y=GY + 14, e=CRY, wet=1).hands(-7, -6, F=(52, 4), B=(46, 20)).feel(1.2, ex(happy=-1, ba=.9, mc=-.3, mw=.2, tear=.8, blush=.6))
    z = lerp(1.75, 1.60, ss(u, .2, D))
    cx, cy = lerp(620, 622, k), lerp(1030, 960, k)
    hadapan(c, cx, cy, z, t, 1.0)
    full(c, "#101830", .34 * ss(u, .6, tj + .5))
    o = ss(u, tj - .2, tj + .8)
    jolt = max(bump(u, h, h + .05, h + .1, h + .4) for h in (1.15, 2.0))
    with cam(c, cx, cy, z):
        rain(c, t, 1.6, .5, .12, 5, near=False)
        if o > 0:                                                    # what he is, for her
            glow(c, 630, 760, 480, "#ffcf87", .55 * o)
            with layer(c, .80 * o):
                umbrella(c, 628, 1010, 1.85, 2, "old", op=lerp(.35, 1, o))
        with layer(c, cf=BASAH):
            if u < 1.2:
                with layer(c, (1 - ss(u, .6, 1.2)), cf=tint(.30, .30, .40, sat=.5)):
                    Actor(AZ, AX - 58, f=1, e=MARAH, wet=1, lean=5).hands(-20, -19, F=(22, 108)).draw(c, t, shadow=0)
            c.save()
            c.translate(7 * jolt, 3 * jolt)
            peluk(c, u, r, g, .45)
            c.restore()
        if r.j:
            head_wet(c, r.j, t, 3, .8 * (1 - o))
            drips_from(c, r.j, t, 4)
        if o > .4:
            umbrella_splash(c, 628, 1010, 1.85, 2, t, a=.8 * o)
        splashes(c, t, 1262, 1470, 34, .55, 7, cx - 480, cx + 480)
        clip = [umbrella_mask(628, 1010, 1.85, 2)]
        rain(c, t, 1.6, .85 * o, .12, 9, clip=clip) if o > 0 else None
        rain(c, t, 1.6, .85 * (1 - o), .12, 9) if o < 1 else None
    vignette(c, .62)
    flash(c, .35 * jolt * (1 - o), "#eef4ff")


def di_depan_muka(a, q, t, talk=0.0):
    """Draw somebody whose front arm, and what it holds, always lies before the face: otherwise the stick of an umbrella jumps behind the head when the hand sinks."""
    p = a.pose_at(t)
    p["armtop"] = True
    return a.draw(q, t, talk, p=p)


def siren(c, t, d, A):
    """First the sound and the light. Then his arms let go."""
    a = "n10"
    t1 = A.w(a, "Tapi") - .2
    if t < t1:
        k = smooth(t / t1)
        cx, cy, z = lerp(640, 600, k), lerp(985, 1000, k), lerp(1.75, 1.55, k)
        ts = t1 - 1.0
        r, g = lindungan(t, -5)
        r.feel(.9, ex(eye=.7, lid=.5, ba=.7, mc=-.1, mw=.22, well=.6)).feel(ts + .1, PEJAM).body(ts, t1 + .3, hip=.50, lean=24, nod=.85)
        g.feel(.9, ex(eye=1.15, by=.5, ba=.9, mc=-.1, mw=.2, well=1, tear=.7, blush=.6)).feel(ts + .4, SHOCK)

        def orang(q):
            with layer(q, cf=tint(.40, .40, .50, sat=.6)):
                b = Actor(AZ, AX - 10, f=1, e=MARAH, wet=1).feel(.2, TERGAMAM).turn(.9, -1).walk(1.1, 3.4, -260, swing=34).body(1.1, 1.4, lean=9)
                b.draw(q, t)
            peluk(q, t, r, g, -4)
        di_luar(c, t, (cx, cy, z), orang, basah=(r, g), kuat=1.4, v=.60)
        with cam(c, cx, cy, z):
            lampu_polis(c, t, cx - 360, 900, ss(t, .1, .7), 620)
            lampu_polis(c, t + .1, cx + 380, 1180, .6 * ss(t, .1, .7), 420)
        return
    u, D = t - t1, d - t1                                            # he is led away, and out of the same door comes Sofea with her boy and her umbrella
    k = smooth(u / D)
    cx, cy, z = lerp(480, 600, k), lerp(1060, 1130, k), lerp(1.02, 1.40, k)     # the camera ends where the next shot begins
    u0, tk = 1.75, D - .95                                           # she comes out; the umbrella goes from her hand into the child's
    TP = Wd(464, 1132)
    s = Actor(F_, 150, f=1, e=CRY, wet=1).hands(-9, -8, F=(70, 70), B=(-36, 112)).walk(u0, tk - .80, 352, swing=0).body(u0 - .1, u0 + .2, lean=9).body(tk - .90, tk - .35, lean=18, hip=.52, nod=.35)

    def um(q, x, y):
        payung_kita(q, x, y, 1.46, lerp(66, 1, ss(u, tk - .95, tk + .10)), op=.03, patch=False)
    s.hands(tk - .75, tk - .15, F=TP).hold("F", um, -99, tk).hands(tk + .12, tk + .70, F=(40, 66), B=(30, 74)).body(tk + .02, tk + .62, lean=1)
    n = Actor(Z, 98, f=1, y=GY + 12, e=CRY, wet=1).hands(-9, -8, F=lambda q: Wd(s.j.hB[0] - 9, s.j.hB[1] + 10), B=(16, 70)).walk(u0 + .03, tk - .74, 294, swing=24).body(u0 - .05, u0 + .25, lean=9).body(tk - .9, tk - .5, lean=3, nod=.3)
    n.hands(tk - .95, tk - .45, F=lambda q: Wd(s.j.pF[0] - 22, s.j.pF[1] - 24))
    sx = s._gait(u)[0]
    b = Actor(AZ, 214, f=-1, e=MALU, wet=1, y=GY + 2).hands(-9, -8, F=(-24, 96), B=(-30, 92)).body(-9, -8, nod=.6).walk(.45, 2.5, -260, swing=0)
    p = polis(316, -1).hands(-9, -8, F=(56, 34), B=(50, 44)).walk(.45, 2.5, -158, swing=0)
    g = Actor(S, 560, f=-1, y=1316, e=CRY, wet=1).body(-9, -8, hip=.58, lean=18, nod=.6).hands(-9, -8, F=(54, 70), B=(66, 84))
    g.hands(tk - .5, tk - .05, F=TP).body(tk - .6, tk - .1, nod=.1).hold("F", um, tk, 99).hands(tk + .15, tk + .75, F=(94, 50)).body(tk + .15, tk + .80, hip=.84, lean=16, nod=.5)
    m = Actor(M, 960, f=-1, y=1318, e=FEAR, wet=1).walk(-.2, .9, 810, swing=0).hands(-9, -8, F=(40, -20), B=(34, -10)).body(.5, 1.1, hip=.58, lean=18, nod=.5)
    m.hands(2.2, 2.9, F=(74, 74), B=(66, 82)).feel(2.1, CRY)

    def orang(q):
        if u > u0 - .05:
            q.save()
            if sx < 262:                                             # still in the doorway
                q.clipRect(skia.Rect.MakeLTRB(DX0 + 7, 400, 2000, 1900))
            ke_depan(q, sx, (sx - 150) / 190, 88, .78)
            s.draw(q, u, **sof(.42, 1.0))
            n.draw(q, u)
            q.restore()
        kereta_polis(q, -44, 1246, .92, 1, t)
        b.draw(q, u)
        p.draw(q, u, over=topi_polis)
        m.draw(q, u, **mira())
        di_depan_muka(g, q, u) if u >= tk - .5 else g.draw(q, u)
        baring(q, t, 660, 1356, tangan=Wd(712, 1352))
    di_luar(c, t, (cx, cy, z), orang, kuat=1.5, v=.60)
    with cam(c, cx, cy, z):
        lampu_polis(c, t, 0, 1010, lerp(1, .8, k), 640)


def bangun(c, t, d, A):
    """Once he held an umbrella over somebody else. Now his daughter holds one over him."""
    a = "a01"
    tp, tl = A.w(a, "Adik") - .25, A.w(a, "ayah", n=2) - .1
    te = A.e(a)
    k = smooth(t / d)
    cx, cy, z = lerp(600, 580, k), lerp(1130, 1138, k), lerp(1.40, 1.58, k)
    op = ss(t, tp - .1, tp + .5)
    hold = {}
    gerak = ss(t, te + .55, te + 1.1)                                # one finger, then the hand

    def um(q, x, y):
        hold["p"] = (x, y, 1.46, lerp(1, 2, ss(t, tp - .2, tp + .5)))
        payung_kita(q, *hold["p"], op=max(.03, op), patch=False)
    g = Actor(S, 560, f=-1, y=1316, e=CRY, wet=1).body(-9, -8, hip=.84, lean=16, nod=.5).hands(-9, -8, F=(94, 50), B=(66, 84))
    g.hands(tp - .6, tp + .2, F=(98, -6)).hold("F", um).body(tp - .3, tp + .3, lean=10, nod=.45)
    g.feel(tl, SOB).feel(te + .9, ex(eye=1.15, by=.5, ba=.9, mc=-.05, mw=.2, well=1, tear=.7, blush=.6))
    m = Actor(M, 810, f=-1, y=1318, e=CRY, wet=1).body(-9, -8, hip=.58, lean=18, nod=.5).hands(-9, -8, F=(74, 74), B=(66, 82))

    def orang(q):
        s = Actor(F_, 352, f=1, e=CRY, wet=1).hands(-9, -8, F=(40, 66), B=(30, 74)).body(-9, -8, hip=.52, lean=1, nod=.35).hands(te + .2, te + .9, F=(26, -20), B=(20, -12))
        b = Actor(Z, 294, f=1, y=GY + 12, e=CRY, wet=1).hands(-9, -8, F=lambda q_: Wd(s.j.pF[0] - 22, s.j.pF[1] - 24), B=(16, 70)).body(-9, -8, lean=3, nod=.3)
        s.draw(q, t, **sof(.42, 1.0))
        b.draw(q, t)
        kereta_polis(q, -44, 1246, .92, 1, t)                        # as in the picture before
        m.draw(q, t, **mira())
        di_depan_muka(g, q, t, A.talk(a, t))
        baring(q, t, 660, 1356, tangan=Wd(lerp(712, 690, gerak), lerp(1352, 1316, gerak)))

    def kering():
        return [hold["p"]] if op > .5 else []
    di_luar(c, t, (cx, cy, z), orang, basah=(g, m) if op < .5 else (m,), kering=kering, kuat=1.3, v=.58)
    with cam(c, cx, cy, z):
        lampu_polis(c, t, 0, 1010, lerp(.8, .55, ss(t, 0, 2.5)), 640)


# ================================================================= the same hospital
def hospital(c, t, d, A):
    a = "n11"
    t1 = A.w(a, "tempat") - .2
    if t < t1:
        k = smooth(t / t1)
        cx, cy, z = lerp(600, 680, k), lerp(900, 950, k), lerp(1.04, 1.22, k)
        kampung(c, "night", cx, cy, z, t, house=False)
        with cam(c, cx, cy, z):
            satu.emergency(c, 760, 1230)
            rain(c, t, .8, .5, .12, 5, near=False)
            with layer(c, cf=NIGHT):
                m = Actor(M, 360, f=1, e=SEMBAB, wet=.6).walk(-.5, t1 + 1.6, 700, swing=0).hands(-9, -8, B=(44, -12), F=(-50, 94)).hold("B", lambda q, x, y: payung_kita(q, x, y, 1.42, 5, patch=False))
                g = Actor(S, 262, f=1, y=GY + 14, e=SEMBAB, wet=.6).walk(-.5, t1 + 1.6, 602, swing=0).hands(-9, -8, F=lambda q: Wd(*m.j.hF) if m.j else (40, 10))
                m.draw(c, t, **mira())
                g.draw(c, t)
            splashes(c, t, 1262, 1420, 26, .5)
        rain(c, t, .9, .7, .12, 9)
        vignette(c, .60)
        return
    memory(c, lambda q: satu.ward_wide(q, t - t1, max(3.0, d - t1)))  # the night of the fever: he stood here, too
    vignette(c, .34)


def doktor(c, t, d, A):
    a = "d01"
    tt = A.w(a, "Dia") - .2
    cx, cy, z = push(t, d, (430, 440), (1.62, 1.78), feet=1320, seed=73)
    satu.hall(c, cx, cy, z, True)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.96, .97, 1.02)):
            o = Actor("doctor", 590, f=-1, e=ex(ba=.4, mc=-.1, mw=.22, eye=.95)).hands(-2, -1, F=(30, 84), B=(24, 98)).hands(.3, .8, F=(62, 46)).hands(tt, tt + .5, F=(40, 88)).feel(tt, ex(by=.15, ba=.35, mc=.12, mw=.24, eye=.95))
            m = Actor(M, 372, f=1, e=SEMBAB, wet=.3).hands(-2, -1, F=(38, 40), B=(32, 50)).feel(.9, ex(eye=1.05, by=.3, ba=1, mc=-.35, mw=.22, well=1, tear=.6, blush=.3)).feel(tt + .5, ex(eye=.95, by=.1, ba=.9, mc=.02, mw=.22, well=1, tear=.4, blush=.4))
            g = Actor(S, 268, f=1, y=GY + 14, e=SEMBAB, wet=.3).hands(-2, -1, F=(46, 30), B=(30, 44)).body(-2, -1, nod=-.3)
            o.draw(c, t, A.talk(a, t))
            m.draw(c, t, **mira())
            g.draw(c, t)
    vignette(c, .52)


KX_, KY = 500, GY + 26                                               # his bed


def gelang_di_tangan(c, x, y):
    """The bangle round his closed fingers."""
    c.save()
    c.translate(x + 2, y - 2)
    c.rotate(-16)
    bangle(c, 0, 0, 23, 11, 5.5, front=False)
    c.drawCircle(0, 0, 11, P(SKIN))
    c.drawCircle(0, 0, 11, P(INK, 1, 4.5))
    bangle(c, 0, 0, 23, 11, 5.5, front=True)
    c.restore()


def katil(c, t, cam_, e=LEMAH, er=None, em=LEMBUT, tr=0.0, tm=0.0, m=None, shila=True, tangan=True, pagi=0.0, v=.50, turn=None, genggam_=False):
    """His room: Rizal in bed, bandaged; Mira behind the bed at his side, Shila asleep with her head on the blanket. pagi 0..1: day breaks.
    genggam_: he holds the bangle in his fist."""
    cx, cy, z = cam_
    ward(c, cx, cy, z, t, night=True)
    if pagi > 0:
        with layer(c, pagi):
            ward(c, cx, cy, z, t, night=False)
    with cam(c, cx, cy, z):
        glow(c, 470, 690, 420, "#ffe2a0", .22)
        with layer(c, cf=tint(.95, .96, 1.02)):
            drip_stand(c, 150, GY + 4, t)
            m = m or Actor(M, 480, f=-1, y=GY - 8, e=em).body(-9, -8, lean=7, nod=.35).hands(-9, -8, F=(66, 70), B=(50, 76))
            chair(c, 490, GY - 106)
            m.hip = None
            m.draw(c, t, tm, **mira())
            if shila:
                g = Actor(S, 724, f=-1, y=GY - 4, e=SLEEP).body(-9, -8, lean=52, nod=.35, hip=.80).hands(-9, -8, F=Wd(640, 1118), B=Wd(628, 1124))
                g.draw(c, t, breathe=.7)
            er = er or e
            air = er.get("tear", 0)

            def kepala(q, j):
                balut(q, j)
                if air > .05:                                        # lying down, tears run to the pillow, not to the chin
                    for ex_, L in ((-.30, .62), (.46, .30)):
                        x0, y0 = j.head[0] + ex_ * j.r, j.head[1] + .16 * j.r
                        q.drawPath(quad((x0, y0), (x0 - L * .5 * j.r * air, y0 + .05 * j.r), (x0 - L * j.r * air, y0 - .02 * j.r)), P("#8fd0f2", .85, 6 * j.s))
                        f = (t * .5 + ex_) % 1
                        q.drawCircle(x0 - L * j.r * air * f, y0 + .03 * j.r, 6 * j.s, P("#bfe6fb", 1 - f))
            katil.hp = bed(c, t, "rizal_sakit", KX_, KY, dict(er, tear=0), tr, over=kepala, hand=tangan, rug="#9cc3d6")
            if genggam_:
                gelang_di_tangan(c, *katil.hp)
            if shila:                                                # her head and arms lie on the blanket
                arm(c, g.j.sF, g.j.eF, g.j.hF, g.s, LOOKS[S], True)
            katil.m = m
    vignette(c, v)


def di_sisi(em=LEMBUT, **k):
    """Mira on a chair behind his bed, turned to his face."""
    return Actor(M, 452, f=-1, y=GY - 30, e=em, **k).body(-9, -8, lean=8, nod=.45).hands(-9, -8, F=(60, 78), B=(46, 84))


def apa(c, t, d, A):
    a = "r03"
    ts = A.s(a)
    cx, cy, z = push(t, d, (430, 400), (1.66, 1.90), feet=1330, seed=74)
    m = di_sisi(SEMBAB).feel(ts - .4, TERGAMAM).body(ts - .5, ts, lean=14)
    o = ss(t, ts - .85, ts - .35)
    katil(c, t, (cx, cy, z), er=mixe(PEJAM, LEMAH, o), tr=A.talk(a, t), m=m)


def selamat(c, t, d, A):
    a = "i02"
    tb = A.w(a, "Sebab") - .15
    cx, cy, z = push(t, d, (470, 462), (2.25, 2.50), feet=(1440, 1460), seed=75)
    m = di_sisi(LEMBUT).body(tb - .1, tb + .4, nod=.55).feel(tb, ex(eye=.95, by=.15, ba=.95, mc=.22, mw=.26, well=1, tear=.8, blush=.5))
    katil(c, t, (cx, cy, z), er=LEMAH, tm=A.talk(a, t), m=m)


def sempat(c, t, d, A):
    a = "r04"
    t1, t2 = A.w(a, "Sekurang-kurangnya") - .2, A.w(a, "sempat") - .2
    er = ekf(t, (0, LEMAH), (t1, ex(eye=.75, lid=.35, ba=1, mc=-.3, mw=.24, well=1, tear=.6, blush=.1)), (t2, ex(eye=.78, lid=.3, by=.1, ba=.9, mc=.35, mw=.26, well=1, tear=.9, blush=.25)))
    k = smooth(t / d)
    m = di_sisi(SEMBAB)
    katil(c, t, (lerp(330, 300, k), lerp(1085, 1100, k), lerp(2.35, 2.75, k)), er=er, tr=A.talk(a, t), m=m, v=.56)


def genggam(c, t, d, A):
    """Her hand opens; the bangle moves from her palm into his; his fingers close."""
    a = "n12"
    t1, t2 = A.w(a, "Gelang") - .2, A.w(a, "tapak") - .25
    te = A.e(a)
    k = smooth(t / d)
    with cam(c, 540, 960, lerp(1.06, 1.12, k)):
        baked(c, "s5_ward_dekat", lambda q: ward(q, 540, 960, 1.9, 0, night=True), blur=18)
    with cam(c, 540, 880, lerp(1.0, 1.14, k)):
        rect(c, -MX, 1090, W + 2 * MX, 1100, "#9cc3d6")
        c.drawLine(-MX, 1090, W + MX, 1090, P(INK, 1, 8))
        for x in (120, 520, 900):
            c.drawPath(quad((x, 1120), (x - 40, 1300), (x + 30, 1560)), P("#7ba6bb", .6, 10))
        glow(c, 540, 820, 600, "#ffe2a0", .45)
        buka_ = ss(t, .15, .75)
        give = ss(t, t2 - .35, t2 + .35)
        away = ss(t, t2 + .9, t2 + 2.0)
        x, y = lerp(700, 420, give), lerp(700, 965, give)
        tutup = ss(t, te + .05, te + .65)
        lengan(c, (-460, 1260), (400, 1030 + 4 * math.sin(t * 1.8)), 104, ("#b9dbe4", .44))
        bangle(c, x, y, 128, lerp(100, 50, give), 32, abs(math.sin(t * 1.7)), 1, False)
        hx, hy = x + 130 + 560 * away, y + 10 - 260 * away
        if give < .02:
            hx, hy = 740, 740
        big_hand(c, (1560, 420 if give < 1 else 360), (lerp(760, hx, ss(t, t2 - .4, t2 - .3)), lerp(760, hy, ss(t, t2 - .4, t2 - .3))), 92, MIRA_LENGAN)
        bangle(c, x, y, 128, lerp(100, 50, give), 32, abs(math.sin(t * 1.7)), 1, True)
        if buka_ < 1:                                                # her fingers still hide it
            for i in range(4):
                yy = 660 + i * 42
                q = 1 - smooth(buka_)                                # the fingers draw back, one length, no fading
                g = quad((786 - 146 * q, yy), (790 - 70 * q, yy - 34 * q), (790, yy + 6))
                f = min(1, q * 6)
                c.drawPath(g, P(INK, 1, 48 * f))
                c.drawPath(g, P(SKIN, 1, 28 * f))
        if tutup > 0:                                                # and his close over it
            for i in range(4):
                xx = 330 + i * 46
                q = smooth(tutup)
                g = quad((xx, 1034), (xx + 8 * q, 1034 - 112 * q), (xx + 42 * q, 1034 - 48 * q))
                f = min(1, q * 6)
                c.drawPath(g, P(INK, 1, 48 * f))
                c.drawPath(g, P(SKIN, 1, 28 * f))
        sparkle(c, x - 80, y - 46, 60 * bump(t, t2 + .35, t2 + .55, t2 + .75, t2 + 1.2), 1)
    dust(c, t, 16, .3)
    vignette(c, .56)


def kahwin(c, t, d, A):
    a = "i03"
    tb = A.w(a, "bila") - .2
    cx, cy, z = push(t, d, (500, 525), (1.66, 1.80), feet=1340, seed=76)
    m = di_sisi(LEMBUT).body(-7, -6, lean=0, nod=.2)               # upright: the head must not swing round with the turn
    look = ss(t, .1, .55) * (1 - ss(t, tb + .2, tb + .7))
    m.feel(tb, ex(eye=.95, by=.1, ba=.8, mc=.35, mw=.28, well=1, tear=.5, blush=.5))
    m.turn(.05, 1).turn(tb + .2, -1)
    katil(c, t, (cx, cy, z), er=LEMAH, tm=A.talk(a, t), m=m, genggam_=True)


def kembali(c, t, d, A):
    a = "r05"
    tk = A.w(a, "takkan") - .2
    k = smooth(t / d)
    er = ekf(t, (0, LEMAH), (tk, ex(eye=.85, lid=.15, by=.25, ba=1.1, mc=-.15, mw=.24, well=1, tear=.7, blush=.15)))
    katil(c, t, (lerp(318, 300, k), lerp(1090, 1100, k), lerp(2.55, 2.85, k)), er=er, tr=A.talk(a, t), m=di_sisi(SEMBAB), v=.58, genggam_=True)


def berdiri(c, t, d, A):
    """She says it standing."""
    a = "i04"
    t1, t2 = A.w(a, "Tapi") - .25, A.w(a, "tanpa") - .2
    k = smooth(t / d)
    naik = ss(t, t1, t1 + .9)
    z = lerp(2.0, 2.2, k)
    cx, cy = lerp(400, 420, k), lerp(1035, 1000, naik)
    m = Actor(M, 462, f=-1, y=GY - 30, e=LEMBUT).body(-9, -8, lean=8, nod=.45, hip=.80).hands(-9, -8, F=(60, 78), B=(46, 84))
    m.hands(t1 - .2, t1 + .4, F=(20, 112), B=(6, 118)).body(t1, t1 + .9, hip=1.0, lean=0, nod=.05).feel(t1 + .2, ex(eye=1.0, by=.1, ba=.45, mc=-.02, mw=.24, well=1, tear=.4, blush=.4)).feel(t2, ex(eye=1.0, by=.12, ba=.35, mc=.18, mw=.26, well=1, tear=.7, blush=.45))
    katil(c, t, (cx, cy, z), er=ex(eye=.8, lid=.25, ba=1, mc=-.2, mw=.24, well=1, tear=.5, blush=.15), tm=A.talk(a, t), m=m, v=.52, genggam_=True)


def lepas(c, t, d, A):
    a = "n13"
    t1, t2, t3 = A.w(a, "Aku") - .2, A.w(a, "Bukan") - .2, A.w(a, "akhirnya") - .25
    if t < t1:                                                       # he nods
        k, ta = smooth(t / t1), A.w(a, "angguk") - .1
        er = ekf(t, (0, ex(eye=.8, lid=.3, ba=1.1, mc=-.4, mw=.24, well=1, tear=1, blush=.2)), (ta, ex(happy=-.9, ba=1, mc=.15, mw=.26, tear=1, blush=.25)))
        cy = lerp(1092, 1098, k) - 7 * (bump(t, ta, ta + .2, ta + .2, ta + .42) + .8 * bump(t, ta + .42, ta + .62, ta + .62, ta + .85))
        katil(c, t, (lerp(310, 300, k), cy, lerp(2.7, 2.9, k)), er=er, m=di_sisi(SEMBAB), v=.58, genggam_=True)
        return
    if t < t2:                                                       # so does she, in her way
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        m = Actor(M, 462, f=-1, y=GY - 30, e=ex(eye=.9, by=.1, ba=1, mc=-.25, mw=.24, well=1, tear=1, blush=.5)).hands(-9, -8, F=(20, 112), B=(6, 118)).hands(.3, .9, F=(30, -12)).body(.3, .9, nod=.3)
        katil(c, t, (420, 1000, lerp(2.15, 2.3, k)), er=LEMAH, m=m, v=.54, genggam_=True)
        return
    u, D = t - t2, d - t2                                            # a new morning: the two of them walk out of the hospital, no umbrella over them
    k = smooth(u / D)
    cx, cy, z = lerp(470, 560, k), camy(lerp(1.28, 1.08, k), 1300), lerp(1.28, 1.08, k)
    kampung(c, "dawn", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        satu.emergency(c, 120, 1230)
        full(c, "#fff3d6", .0)
        la = t3 - t2
        m = Actor(M, 250, f=1, e=SEMBAB).walk(-.4, D + .6, 700, swing=0).hands(-9, -8, F=(-52, 94), B=(10, 116))
        m.hold("B", lambda q, x, y: satu.folded(q, x + 4, y - 30, .01))
        m.feel(la - .1, LEGA).body(la - .2, la + .5, nod=-.45)
        g = Actor(S, 150, f=1, y=GY + 14, e=SOFT).walk(-.4, D + .6, 600, swing=0).hands(-9, -8, F=lambda q: Wd(*m.j.hF) if m.j else (40, 10), B=(12, 110)).feel(la + .3, SMILE)
        m.draw(c, u, **mira(.6))
        g.draw(c, u)
        for x, y, w in ((420, 1350, 120), (820, 1330, 150)):
            oval(c, x, y, w, w * .1, "#ffe9c8", .6)
    glow(c, 760, 560, 900, "#ffe9b8", .35 + .25 * ss(u, la, D))
    dust(c, t, 26, .45)
    vignette(c, .34)


# ================================================================= months later
def mahkamah(c, t, d, A):
    t1 = d
    k = smooth(t / t1)
    cx, cy, z = lerp(520, 556, k), lerp(930, 960, k), lerp(1.06, 1.22, k)

    def ruangan(q):
        q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1200), P(shader=lin((0, -MY), (0, 1200), ["#6d4c3a", "#8a6248", "#9c7355"], [0, .5, 1])))
        for i in range(-2, 11):
            r_ = skia.Rect.MakeXYWH(i * 140 - 40, 330, 118, 620)
            q.drawRect(r_, P("#5d3f30", .45))
            q.drawRect(r_, P("#4a3126", .8, 5))
        rect(q, 300, 420, 480, 96, "#3f2a22", r=12)
        q.drawRoundRect(skia.Rect.MakeXYWH(300, 420, 480, 96), 12, 12, P(INK, 1, 6))
        text(q, "MAHKAMAH", 540, 492, font("Baloo2-ExtraBold", 70), "#ffe2a0", track=6)
        rect(q, 120, 800, 840, 260, "#5d3d2e")                   # the high bench, empty: nobody is portrayed
        q.drawRect(skia.Rect.MakeXYWH(120, 800, 840, 260), P(INK, 1, 7))
        rect(q, 92, 774, 896, 34, "#7d5540")
        q.drawRect(skia.Rect.MakeXYWH(92, 774, 896, 34), P(INK, 1, 6))
        for x in (400, 540, 680):                                # three tall chairs
            q2 = skia.Path()
            q2.addRoundRect(skia.Rect.MakeXYWH(x - 48, 610, 96, 166), 30, 30)
            shape(q, q2, "#7d2f38", INK, 6)
        q.drawRect(skia.Rect.MakeLTRB(-MX, 1190, W + MX, H + MY), P(shader=lin((0, 1190), (0, H), ["#a8845f", "#7d5f45", "#4a382c"], [0, .35, 1])))
        q.drawLine(-MX, 1190, W + MX, 1190, P(INK, 1, 5))
        for i in range(-8, 9):
            q.drawLine(540 + i * 120, 1190, 540 + i * 280, H + MY, P("#000000", .14, 4))
    with cam(c, cx, cy, z):
        bg(c, "s5_mahkamah", ruangan)
        glow(c, 540, 700, 620, "#ffe2b0", .25)
        p1, p2 = polis(322, 1, y=GY - 6), polis(790, -1, y=GY - 6)
        for p in (p1, p2):
            p.hands(-9, -8, F=(6, 118), B=(-4, 118)).draw(c, t, over=topi_polis)
        b = Actor(AZ, 556, f=-1, e=DINGIN).hands(-9, -8, F=(40, 66), B=(34, 70)).body(-9, -8, nod=.25).body(.9, 1.8, nod=.85).feel(1.0, MALU)
        b.draw(c, t)
        for x in (420, 692):                                     # the dock
            c.drawLine(x, 1044, x, 1300, P(INK, 1, 30))
            c.drawLine(x, 1044, x, 1300, P("#8a5a46", 1, 18))
        for i in range(6):
            x = 458 + i * 40
            c.drawLine(x, 1070, x, 1290, P(INK, 1, 17))
            c.drawLine(x, 1070, x, 1290, P("#8a5a46", 1, 8))
        for y, h in ((1044, 34), (1282, 30)):
            rect(c, 404, y, 304, h, "#9c6a52", r=6)
            c.drawRoundRect(skia.Rect.MakeXYWH(404, y, 304, h), 6, 6, P(INK, 1, 6))
    vignette(c, .56)
    label(c, "BEBERAPA BULAN KEMUDIAN", t, .2, t1 - .5, 250)


def fasakh(c, t, d, A):
    """Two orders of the Syariah court, one for each of them. Hand in hand they went in to the police; hand in hand they come out of here, and breathe out."""
    a = "n14a"
    h1, h2 = A.w(a, "luluskan") + .10, A.w(a, "fasakh") + .06
    t2 = max(h2 + .64, A.w(a, "kami") - .05)                          # both names stay a moment: "kami berdua"
    if t < t2:
        perintah(c, t, t2, h1, h2)
        return
    u, D = t - t2, d - t2
    ts = .95                                                         # they stand still
    k = smooth(u / D)
    z = lerp(1.16, 1.55, k)
    cx, cy = lerp(800, 785, k), lerp(camy(1.16, 1310), 960, k)
    syariah_luar(c, cx, cy, z, t)
    s = Actor(F_, 1010, f=-1, e=SEBAK).walk(-.5, ts, 850, swing=0).hands(-9, -8, F=lambda q: Wd(s._gait(q)[0] - 72, 1010), B=(8, 116))
    m = Actor(M, 856, f=-1, e=SEBAK).walk(-.5, ts, 696, swing=0).hands(-9, -8, B=lambda q: Wd(*s.j.hF), F=(6, 118))
    m.turn(ts + .05, 1).hands(ts + .35, ts + .85, F=lambda q: Wd(s.j.hF[0] - 2, s.j.hF[1] + 8)).feel(ts + .1, ex(happy=-1.0, ba=.55, mc=.06, mw=.22, tear=.5, blush=.4)).body(ts + .1, ts + .7, nod=.25).body(ts + .9, ts + 1.5, nod=0).feel(ts + .95, LEGA)
    s.feel(ts + .25, ex(happy=-1.0, ba=.55, mc=.06, mw=.22, tear=.6, blush=.4)).body(ts + .2, ts + .8, nod=.35).hands(ts + .5, ts + 1.0, B=lambda q: Wd(s.j.hF[0] + 4, s.j.hF[1] - 8) if s.j else (40, 90)).body(ts + 1.0, ts + 1.6, nod=.05).feel(ts + 1.1, LEGA)
    with cam(c, cx, cy, z):
        s.draw(c, u)
        m.draw(c, u)
    dust(c, t, 22, .4)
    glow(c, 300, 300, 800, "#fff0c0", .25)
    vignette(c, .36)


def perintah(c, u, D, h1, h2):
    """Two court orders on a green table: his name is on neither, theirs are. h1, h2: when they are stamped."""
    k = smooth(u / D)
    jolt = 8 * max(bump(u, h, h + .03, h + .06, h + .22) for h in (h1, h2))
    HIJAU = "#1f5c48"
    with cam(c, 540, 930 + jolt, lerp(1.0, 1.07, k)):
        def meja(q):
            q.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, 0), (W, H), ["#8a5d3e", "#734a31", "#573524"])))
            for i in range(9):
                q.drawPath(quad((-MX, 80 + i * 240), (540, 40 + i * 240 + 30 * (i % 3)), (W + MX, 100 + i * 240)), P("#4b2d1e", .45, 7))
            r = skia.Rect.MakeLTRB(24, 130, 1056, 1560)
            q.drawRoundRect(r, 34, 34, P(shader=lin((0, 130), (W, 1560), ["#2f7a5f", "#256650", "#1b4d3d"])))
            q.drawRoundRect(r, 34, 34, P(INK, 1, 8))
            q.drawRoundRect(skia.Rect.MakeLTRB(48, 154, 1032, 1536), 24, 24, P("#d9b65a", .8, 5))
        bg(c, "s5_meja_hijau", meja)
        glow(c, 420, 560, 760, "#fff3cf", .30)
        for x, y, ang, nama_, col, h in ((452, 480, -4, "Mira", "#8a4d7a", h1), (622, 956, 3, "Sofea", "#2f6a5d", h2)):
            c.save()
            c.translate(x, y)
            c.rotate(ang)
            c.drawRect(skia.Rect.MakeXYWH(-336, -196, 700, 430), P("#000000", .32, blur=20))
            rect(c, -350, -216, 700, 430, "#fffdf6", r=10)
            c.drawRoundRect(skia.Rect.MakeXYWH(-350, -216, 700, 430), 10, 10, P(INK, 1, 8))
            text(c, "MAHKAMAH SYARIAH", 0, -144, font("Poppins-Bold", 42), HIJAU, track=5)
            c.drawLine(-290, -116, 290, -116, P("#d9b65a", 1, 5))
            text(c, "PERINTAH FASAKH", 0, -36, font("Baloo2-ExtraBold", 72), "#2b2f45", track=2)
            text(c, nama_, -292, 62, font("Baloo2-ExtraBold", 66), col, 1, "left")
            c.drawLine(-296, 84, -60, 84, P("#6c6478", 1, 4))
            for i, w in enumerate((560, 470, 300)):
                rect(c, -292, 118 + i * 30, w, 11, "#c5cad2", r=5)
            if u >= h:
                c.save()
                c.translate(132, 82)
                c.rotate(-9)
                c.drawRoundRect(skia.Rect.MakeLTRB(-196, -52, 196, 52), 13, 13, P("#1f8a5b", .94, 9))
                text(c, "DILULUSKAN", 0, 22, font("Baloo2-ExtraBold", 64), "#1f8a5b", .94, track=2)
                c.restore()
            c.restore()
        up, pergi = ss(u, h1 - .55, h1 - .22), ss(u, h2 + .20, h2 + .58)      # the same hand, twice; it leaves to the side, so that both stamps are seen
        if up > 0 and pergi < 1:
            over = ss(u, h1 + .16, h2 - .12)
            x, y = lerp(588, 746, over) + 860 * pergi, lerp(548, 1040, over) + 60 * pergi
            lift = -130 * (1 - max(bump(u, h1 - .12, h1, h1 + .05, h1 + .20), bump(u, h2 - .12, h2, h2 + .05, h2 + .22)))
            yy = lerp(-620, 0, up) + lift
            rect(c, x - 168, y - 40 + yy, 336, 84, "#5d3a2e", r=14)
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 168, y - 40 + yy, 336, 84), 14, 14, P(INK, 1, 8))
            big_hand(c, (x + 470, y - 620 + yy), (x, y - 80 + yy), 84, ("#3d3a46", .6))
    vignette(c, .46)


def syariah_luar(c, cx, cy, z, t):
    """The Syariah court in the morning sun: white arches under a green roof, no real emblem."""
    HIJAU = "#2f7a5f"

    def far(k):
        sky(k, ["#84c0e2", "#cbe6ec", "#fff2d6"], [0, .6, 1], y1=1150)
        glow(k, 260, 900, 760, "#fff0c0", .8)
        for i in range(7):
            r = random.Random(960 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(40, 480), r.uniform(1.0, 1.9), "#ffffff", .85)

    def arch(k, x, w, y0, y1, col, edge, n=13):
        q = skia.Path()
        q.moveTo(x - w / 2, y1)
        q.lineTo(x - w / 2, y0 + w * .55)
        q.quadTo(x - w / 2, y0 + w * .12, x, y0)
        q.quadTo(x + w / 2, y0 + w * .12, x + w / 2, y0 + w * .55)
        q.lineTo(x + w / 2, y1)
        q.close()
        k.drawPath(q, P(INK, 1, n + 8))
        k.drawPath(q, P(edge, 1, n))
        k.drawPath(q, P(col))
        k.drawPath(q, P(INK, 1, 5))

    def base(k):
        for i in range(18):
            r = random.Random(980 + i)
            bush(k, -420 + i * 118, 1196, r.uniform(1.0, 1.6), r.choice(["#6ba36a", "#5b9160", "#7fb37a"]), i)
        q = skia.Path()                                              # a low dome over the door
        q.moveTo(600, 470)
        q.cubicTo(606, 300, 720, 262, 790, 214)
        q.cubicTo(860, 262, 974, 300, 980, 470)
        q.close()
        shape(k, q, HIJAU, INK, 7)
        k.drawPath(quad((668, 440), (690, 340), (760, 290)), P("#ffffff", .30, 12))
        k.drawCircle(790, 206, 13, P("#d9b65a"))
        k.drawCircle(790, 206, 13, P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(200, 540, 1420, 1196), P(shader=lin((0, 540), (0, 1196), ["#fbf8ef", "#e6dfd0"])))
        k.drawRect(skia.Rect.MakeLTRB(200, 540, 1420, 1196), P(INK, 1, 7))
        rect(k, 160, 464, 1300, 84, HIJAU)
        k.drawRect(skia.Rect.MakeLTRB(160, 464, 1460, 548), P(INK, 1, 7))
        for i in range(22):
            k.drawLine(190 + i * 60, 470, 190 + i * 60, 542, P("#1f5c48", .5, 5))
        rect(k, 200, 1120, 1220, 76, "#d6cdbb")
        k.drawLine(200, 1120, 1420, 1120, P(INK, 1, 5))
        for x in (300, 470, 1110, 1280):
            arch(k, x, 112, 770, 1040, "#9fc3dc", "#ffffff")
            k.drawLine(x, 780, x, 1040, P(INK, 1, 5))
            k.drawLine(x - 56, 910, x + 56, 910, P(INK, 1, 5))
        arch(k, 790, 236, 748, 1196, "#fff0c4", HIJAU, 20)           # the open door
        glow(k, 790, 980, 260, "#ffe6a8", .6)
        for x in (610, 970):                                         # two pillars
            rect(k, x - 24, 640, 48, 556, "#fffdf6")
            k.drawRect(skia.Rect.MakeXYWH(x - 24, 640, 48, 556), P(INK, 1, 6))
            rect(k, x - 34, 1172, 68, 24, "#d6cdbb")
            k.drawRect(skia.Rect.MakeXYWH(x - 34, 1172, 68, 24), P(INK, 1, 5))
        rect(k, 452, 574, 676, 96, HIJAU, r=12)
        k.drawRoundRect(skia.Rect.MakeXYWH(452, 574, 676, 96), 12, 12, P(INK, 1, 6))
        k.drawRoundRect(skia.Rect.MakeXYWH(464, 586, 652, 72), 8, 8, P("#d9b65a", 1, 4))
        text(k, "MAHKAMAH SYARIAH", 790, 640, font("Baloo2-ExtraBold", 54), "#fff6dc", track=3)
        for y, x, w in ((1196, 600, 380), (1218, 560, 460)):
            rect(k, x, y, w, 24, "#cfc7b8")
            k.drawRect(skia.Rect.MakeXYWH(x, y, w, 24), P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(-900, 1240, 2200, 2100), P(shader=lin((0, 1240), (0, 1900), ["#d9d2c2", "#bdb5a6", "#8d877f"], [0, .35, 1])))
        k.drawLine(-900, 1240, 2200, 1240, P(INK, 1, 5))
        for i in range(9):
            k.drawLine(-800 + i * 340, 1240, -1000 + i * 420, 2100, P("#9d968a", .55, 5))
    with cam(c, cx, cy, z, par=.15):
        bg(c, "s5_syariah_langit", far)
    with cam(c, cx, cy, z):
        lebar(c, "s5_syariah", base, -900, 2200, 180, 2100)


def gerai_buka(c, t, d, A):
    """And here two women put out their first trays."""
    u, D = t, d
    k = smooth(u / D)
    cx, cy, z = lerp(540, 560, k), camy(lerp(1.10, 1.26, k), 1300), lerp(1.10, 1.26, k)

    def belakang(q):
        m = Actor("wife_masak", 470, f=1, y=GY - 18, e=SENYUM).hands(-9, -8, F=(60, 60), B=(40, 70)).hands(.6, 1.1, F=(84, 72)).hands(1.5, 2.0, F=(60, 56))
        s = Actor(F_, 660, f=-1, y=GY - 18, e=SENYUM).hands(-9, -8, F=(50, 64), B=(40, 72)).hands(.9, 1.4, F=(74, 66)).feel(1.5, LEGA)
        m.draw(q, t)
        s.draw(q, t)
    gerai_tempat(c, t, (cx, cy, z), belakang=belakang)
    dust(c, t, 22, .4)
    vignette(c, .36)


def kongsi(c, t, d, A):
    """Sofea opens the black umbrella; now it has a patch, and room for two."""
    a = "s04"
    t1, t2 = A.w(a, "Hari") - .25, A.w(a, "kita") - .2
    cx, cy, z = push(t, d, (470, 476), (1.52, 1.66), feet=1310, seed=77)
    op = ss(t, t1, t1 + .6)
    hold = {}

    def um(q, x, y):
        hold["p"] = (x, y, 1.40, lerp(-13, -7, ss(t, t1 - .1, t1 + .6)))     # closed, it leans away from her face
        payung_kita(q, *hold["p"], op=max(.03, op))
    m = Actor("wife_masak", 380, f=1, e=LEMBUT).hands(-9, -8, F=(20, 104), B=(12, 110)).feel(t1 + .4, SENYUM)
    s = Actor(F_, 716, f=-1, e=MALU).hands(-9, -8, F=(48, 62), B=(20, 104)).body(-9, -8, nod=.35).hold("F", um).walk(-.45, .62, 606, swing=0)
    s.body(t1 - .2, t1 + .2, nod=0).hands(t1 - .3, t1 + .4, F=(64, -16)).feel(t1, LEMBUT).walk(t2 - .1, t2 + .6, 560, swing=0).feel(t2 + .2, SENYUM)
    m.hands(t2 + .3, t2 + .9, F=lambda q: Wd(s.j.hF[0] - 4, s.j.hF[1] + 34) if s.j else (70, 10)).feel(t2 + .7, LEGA)
    kampung(c, "day", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        gerai_kita(c, 800, GY - 22, t)
        gerai_kita(c, 800, GY + 4, t, True)
        s.draw(c, t, A.talk(a, t))
        m.draw(c, t)
    dust(c, t, 20, .4)
    vignette(c, .40)


def hujan(c, t, d, A):
    """The first drops; and a small girl who comes running with the umbrella and a boy."""
    a = "a02"
    ts = A.s(a)
    k = smooth(t / d)
    cx, cy, z = lerp(460, 480, k), camy(1.34, 1300), lerp(1.30, 1.40, k)
    w = ss(t, .1, 1.1)
    hold = {}

    def um(q, x, y):
        hold["p"] = (x, y, 1.42, 6 + 2 * math.sin(t * 6) * (t < ts + .9))
        payung_kita(q, *hold["p"])
    g = Actor(S, -60, f=1, y=GY + 16, e=JOY).hands(-9, -8, F=(52, -32), B=(-30, 70)).hold("F", um).walk(-.2, ts + .7, 420, swing=0).body(-.3, 0, lean=7).body(ts + .6, ts + .9, lean=0)
    b = Actor(Z, -150, f=1, y=GY + 20, e=LAUGH).walk(-.15, ts + .75, 322, swing=34).body(-.3, 0, lean=6).body(ts + .6, ts + .9, lean=0)
    m = Actor("wife_masak", 660, f=1, e=SOFT).hands(-9, -8, F=(60, 60), B=(50, 66)).turn(ts - .25, -1).feel(ts, LEGA).hands(ts + .6, ts + 1.1, F=(50, 20), B=(20, 100))
    s = Actor(F_, 830, f=-1, e=SOFT).hands(-9, -8, F=(40, 70), B=(34, 78)).body(-9, -8, nod=.3).body(ts - .2, ts + .1, nod=0).feel(ts + .1, LEGA).hands(ts + .3, ts + .8, F=(36, -44))
    for mood, al in (("day", 1), ("rain", w)):
        if al > 0:
            with layer(c, al):
                kampung(c, mood, cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        gerai_kita(c, 860, GY - 24, t)
        rain(c, t, .9, .45 * w, .12, 5, near=False)
        gerai_kita(c, 900, GY - 4, t, True)
        s.draw(c, t, **sof(.42, 0))
        m.draw(c, t)
        b.draw(c, t)
        g.draw(c, t, A.talk(a, t))
        umbrella_splash(c, *hold["p"], t, a=.8 * w)
        splashes(c, t, 1262, 1430, 26, .5 * w)
        rain(c, t, .9, .7 * w, .12, 9, clip=[umbrella_mask(*hold["p"])])
    vignette(c, .42)


def empat(c, t, d, A):
    a = "n15"
    t1, t2 = A.w(a, "Sekarang") - .2, A.w(a, "dua", n=1) - .2
    if t < t1:                                                       # once: three people, one red umbrella
        def dulu(q):
            k = smooth(t / t1)
            hut(q, 540, 960, lerp(1.30, 1.42, k), t, True, False)
            with cam(q, 540, 960, lerp(1.30, 1.42, k)):
                with layer(q, cf=tint(1.0, .95, .88)):
                    family_umbrella(q, t + 1, .4, SMILE, SMILE)
                glow(q, 560, 760, 620, "#ffbf66", .35)
        memory(c, dulu)
        vignette(c, .34)
        return
    u, D = t - t1, d - t1
    k = smooth(u / D)
    z = lerp(1.46, 1.26, smooth(u / (D * .8)))
    gerai_tempat(c, t, (lerp(566, 560, k), camy(z, 1306), z), hujan=.8, orang=lambda q: berempat(q, t, 570, em=LEGA if t > t2 else SENYUM, es=LEGA))
    with cam(c, 560, 900, 1):
        glow(c, 560, 760, 620, "#ffe2a0", .22)
    vignette(c, .38)


# ================================================================= the black car
HX, MRX = 776, 376                                                   # where Hakim and Mira stand


def hakim(c, t, d, A):
    a = "n16"
    t1, t2, t3 = A.w(a, "Lelaki") - .2, A.w(a, "aku", n=1) - .2, A.w(a, "Dialah") - .2
    if t < t1:                                                       # a car that does not belong here
        k = smooth(t / t1)
        q_ = 1 - clamp(t / (t1 - .9))
        x = 1112 + 1000 * q_ ** 2
        z = lerp(1.10, 1.04, ss(t, .3, t1 - .5))
        cx, cy = lerp(540, 808, ss(t, .3, t1 - .5)), camy(z, 1310)
        gerai_tempat(c, t, (cx, cy, z), hujan=.8, mood="rain",
                     belakang=lambda q: (Actor(F_, 640, f=1, y=GY - 18, e=SOFT).feel(1.2, TERGAMAM).hands(-9, -8, F=(40, 70), B=(34, 78)).draw(q, t),
                                         Actor("wife_masak", 470, f=1, y=GY - 18, e=SOFT).feel(1.4, TERGAMAM).hands(-9, -8, F=(50, 64), B=(40, 70)).draw(q, t)),
                     kering=lambda: [],
                     depan=lambda q: car(q, x, 1300, 1.02, -1, -x / 46, .9))
        vignette(c, .46)
        return
    if t < t3:                                                       # first the umbrella, then the face
        u, D = t - t1, t3 - t1
        k = smooth(u / D)
        tk = t2 - t1
        cx, cy, z = lerp(600, 566, k), lerp(1020, 905, smooth(prog(u, 0, tk + .6))), lerp(1.55, 1.95, k)
        kampung(c, "rain", cx, cy, z, t, house=False)
        hold = {}

        def um(q, x, y):
            hold["p"] = (x, y, 1.36, lerp(-22, 0, ss(u, tk - .3, tk + .5)))
            umbrella(q, *hold["p"], "lux")
        with cam(c, cx, cy, z):
            rain(c, t, 1.0, .45, .12, 5, near=False)
            car(c, 860, 1262, 1.0, -1, .4, .5)
            r = Actor("tycoon", 600, f=-1, e=ex(eye=.9, mc=.0, mw=.24, ba=.45)).hands(-9, -8, F=(70, -6), B=(10, 116)).hold("F", um).hands(tk - .3, tk + .5, F=(66, -2)).feel(tk + .4, KIND)
            r.draw(c, t, turn=lerp(-.75, -.35, ss(u, tk - .2, tk + .5)))
            gelap = 1 - ss(u, tk - .2, tk + .6)
            if gelap > .01:
                with layer(c, gelap * .85, cf=tint(.14, .15, .22, sat=.4)):
                    r.draw(c, t, shadow=0)
            umbrella_splash(c, *hold["p"], t)
            splashes(c, t, 1262, 1420, 26, .5)
            rain(c, t, 1.0, .7, .12, 9, clip=[umbrella_mask(*hold["p"])])
            nama(c, "HAKIM", 736, 735, prog(t, A.w(a, "Hakim") - .1, A.w(a, "Hakim") + .26))
        vignette(c, .50)
        return
    u = t - t3                                                       # the night he paid
    memory(c, lambda q: satu.secret(q, u + .5, d - t3 + .6, Then(seorang=.3, bayarkan=1.3, kos=2.6)))
    vignette(c, .34)


def hadap(em=TERGAMAM, eh=KIND, ang=-4):
    """Mira under the umbrella with the patch, Hakim under his own."""
    hold = {}

    def um(q, x, y):
        hold["m"] = (x, y, 1.36, hadap.ang)
        payung_kita(q, *hold["m"])

    def uh(q, x, y):
        hold["h"] = (x, y, 1.36, 3)
        umbrella(q, *hold["h"], "lux")
    hadap.ang = ang
    m = Actor("wife_masak", MRX, f=1, e=em).hands(-9, -8, F=(68, -2), B=(8, 114)).hold("F", um)
    h = Actor("tycoon", HX, f=-1, e=eh).hands(-9, -8, F=(18, 112), B=(50, 0)).hold("B", uh)
    return m, h, hold


def berdepan(c, t, cam_, m, h, hold, tm=0.0, th=0.0, v=.48, sofea=True, kid=232):
    cx, cy, z = cam_
    kampung(c, "rain", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        rain(c, t, 1.0, .45, .12, 5, near=False)
        car(c, 1130, 1246, .96, -1, .4, .3)
        gerai_kita(c, -40, GY - 26, t)
        if sofea:
            Actor(F_, -10, f=1, y=GY - 20, e=LEMBUT).hands(-9, -8, F=(34, 50), B=(28, 60)).draw(c, t)
        gerai_kita(c, -60, GY - 2, t, True)
        if isinstance(kid, Actor):
            kid.draw(c, t)
        elif kid:
            Actor(S, kid, f=1, y=GY + 6, e=ex(eye=1.1, by=.4, ba=.5, mc=.1, mw=.18, blush=.6)).hands(-9, -8, F=(40, 30), B=(30, 40)).draw(c, t)
        h.draw(c, t, th)
        m.draw(c, t, tm)
        for u in hold.values():
            umbrella_splash(c, *u, t)
        splashes(c, t, 1262, 1430, 30, .5, 7, cx - 440, cx + 440)
        rain(c, t, 1.0, .7, .12, 9, clip=[umbrella_mask(*u) for u in hold.values()])
    vignette(c, v)


def budi(c, t, d, A):
    a = "h01"
    t1, t2 = A.w(a, "budi") - .2, A.w(a, "tapi") - .25
    if t1 <= t < t2:                                                 # what she told him then
        u = t - t1
        memory(c, lambda q: satu.refuse(q, 1.1 + u, 7.0, Then(akan=.2, Tapi=1.4, bukan=2.8)))
        vignette(c, .34)
        return
    m, h, hold = hadap(TERGAMAM, KIND)
    kid = 232
    if t < t1:
        cx, cy, z = push(t, t1, (566, 574), (1.30, 1.38), feet=1305, seed=78)
        m.x = MRX - 120                                              # she comes out from the stall to him, the child behind her
        m.walk(-.55, .85, MRX, swing=0)
        kid = Actor(S, 232 - 120, f=1, y=GY + 6, e=ex(eye=1.1, by=.4, ba=.5, mc=.1, mw=.18, blush=.6)).hands(-9, -8, F=(40, 30), B=(30, 40)).walk(-.50, .92, 232, swing=0)
    else:
        h.feel(t2, ex(eye=.9, by=.1, ba=.65, mc=.08, mw=.24, blush=.2)).body(t2, t2 + .5, nod=.25)
        u, D = t - t2, d - t2
        cx, cy, z = face_push(u, D, HX - 30, 1.20, (2.05, 2.25), 850, seed=79)
    berdepan(c, t, (cx, cy, z), m, h, hold, th=A.talk(a, t), kid=kid)


def milik(c, t, d, A):
    a = "h02"
    te = A.e(a)
    th = A.w(a, "hati") - .2
    k = smooth(t / d)
    m, h, hold = hadap(ex(eye=1.0, by=.25, ba=.6, mc=-.05, mw=.2, well=.6, blush=.5), KIND)
    h.feel(th, ex(eye=.98, by=.2, ba=.75, mc=.12, mw=.24, well=.5, blush=.3)).body(th - .1, th + .4, lean=5, nod=.1)
    cx, cy, z = face_push(t, d, HX - 24, 1.20, (2.30, 2.75), 850, seed=80)
    berdepan(c, t, (cx, cy, z), m, h, hold, th=A.talk(a, t), v=.54)


def terkaku(c, t, d, A):
    a = "n17"
    t1 = A.w(a, "Dan") - .2
    th = A.w(a, "hampir") - .1
    if t < t1:
        m, h, hold = hadap(ex(eye=1.25, by=.55, ba=.5, mc=-.1, mw=.14, mo=.2, well=.7, blush=.8), KIND)
        cx, cy, z = face_push(t, t1, MRX + 20, 1.10, (2.45, 2.70), 850, seed=81)
        berdepan(c, t, (cx, cy, z), m, h, hold, v=.58)
        return
    u, D = t - t1, d - t1                                            # the handle slides through her fingers; at the last moment they close
    k = smooth(u / D)
    slip = 150 * ss(t, th, th + .8)
    tegang = bump(t, th + .70, th + .80, th + .86, th + 1.1)
    with cam(c, 540, 960, lerp(1.06, 1.12, k)):
        baked(c, "s5_gerai_dekat", lambda q: kampung(q, "rain", 700, 900, 2.0, 0, house=False), blur=18)
    with cam(c, 540, 900, lerp(1.0, 1.12, k)):
        glow(c, 540, 860, 560, "#ffe9c8", .35)
        rain(c, t, 1.0, .4, .12, 5, near=False)
        an = 7 * ss(t, th, th + .8) - 2
        c.save()
        c.translate(560, 860)
        c.rotate(an)
        y = slip - 120
        c.drawLine(0, -1500, 0, y + 330, P(INK, 1, 50))
        c.drawLine(0, -1500, 0, y + 330, P("#d9ac45", 1, 24))
        g = skia.Path()
        g.moveTo(0, y + 250)
        g.lineTo(0, y + 430)
        g.cubicTo(0, y + 560, 190, y + 560, 184, y + 430)
        c.drawPath(g, P(INK, 1, 84))
        c.drawPath(g, P("#d9ac45", 1, 52))
        c.drawPath(g, P("#f4d27a", .8, 12))
        c.restore()
        hx, hy = 556, 880 + 6 * tegang
        big_hand(c, (-460, 1560), (hx - 40, hy), 92, ("#7f5c8c", .34))
        lo = ss(t, th - .1, th + .3) * (1 - ss(t, th + .6, th + .8))
        for i in range(4):                                           # four fingers round it: they open, they close
            yy = hy - 70 + i * 46
            q = quad((hx - 50, yy + 8), (hx + 40 + 26 * lo, yy - 20 - 18 * lo), (hx + 66 + 34 * lo, yy + 10 - 16 * lo))
            c.drawPath(q, P(INK, 1, 50))
            c.drawPath(q, P(SKIN, 1, 30))
    rain(c, t, 1.0, .6, .12, 9)
    vignette(c, .56)


def endcard(c, t, d, A):
    """The camera goes back and up; one word in the free sky and no other writing in the picture (the owner). So the sign of the stall stays outside, too."""
    k = smooth(prog(t, 0, d - .4))
    z = lerp(1.32, 1.20, k)
    m, h, hold = hadap(ex(eye=1.1, by=.35, ba=.65, mc=-.02, mw=.2, well=.8, blush=.7), ex(eye=.98, by=.2, ba=.75, mc=.12, mw=.24, well=.5, blush=.3), ang=-4)
    berdepan(c, t, (lerp(590, 618, k), camy(z, lerp(1410, 1535, k)), z), m, h, hold, kid=286)
    g = ss(t, .5, 2.0)
    c.drawRect(skia.Rect.MakeWH(W, 900), P(shader=lin((0, 0), (0, 900), [C("#0a1024", .74 * g), C("#0a1024", .50 * g), C("#0a1024", 0)], [0, .5, 1])))
    a = ss(t, 1.9, 2.7)
    text(c, "TAMAT", 540, 400 + 16 * (1 - a), font("Baloo2-ExtraBold", 180), "#ffffff", a, stroke="#0a1024", sw=20, shadow=16, track=10)
    vignette(c, .46)
    flash(c, ss(t, d - .7, d - .05), "#000000")
