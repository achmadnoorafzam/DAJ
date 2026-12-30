"""Choreography of the third part. One function per shot: shot(c, t, d, A)
   t = seconds since the shot started, d = its duration, A = audio anchors (line / word times, mouth movement).

   The umbrella goes from roof to ribs: open over the bed (their tent) -> in his hand -> in the fire -> what is left of it, open over the child.
   One line on the ground: the rail of the gate. In the morning her shoe stops before it, in the end it does not.
   The front door is shown cut open, like a doll's house: she on the dark side, the gardener on the bright one."""
import importlib.util
import os
import rig
from acting import *

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bawah_bumbung_dia", "shots.py")
_s = importlib.util.spec_from_file_location("filem_dua", _f)
before = importlib.util.module_from_spec(_s)                         # the film before this one: its places, its things and its memories
_s.loader.exec_module(before)
memory, Then, big_hand, tied, folded, kita = before.memory, before.Then, before.big_hand, before.tied, before.folded, before.kita
arch, bars, barlight, beg, beg_sekolah, gugus, gembok = before.arch, before.bars, before.barlight, before.beg, before.beg_sekolah, before.gugus, before.gembok

M, S, B, G = "wife_rumah", "girl_seragam", "bos", "tukang_kebun"     # Mira, Shila on a school day, Azli outside, the gardener
SB, SP = LOOKS[B]["size"], LOOKS[G]["size"]
LUKA = "#e0566a"                                                     # the mark on her cheek
PASRAH = ex(eye=.85, lid=.35, ba=.75, mc=-.30, mw=.22, well=.8, blush=.25)             # she holds her tears back
SENYUM_SEDIH = ex(mc=.42, mw=.30, ba=.75, eye=.92, lid=.15, well=1, blush=.45)         # a smile for the child, tears for herself
TIDUR = ex(happy=-1.2, mc=.10, mw=.18, ba=.35, blush=.35)
DENGKI = ex(eye=.80, lid=-.42, mc=-.34, mw=.28, ba=-.85, by=-.05, blush=0)             # jealous and cold


# ================================================================= small helpers
def lebam(c, j, a=1.0):
    """The mark of his hand on Mira's left cheek (always on the right for us); j = her joints."""
    if a <= .02:
        return
    tr = j.turn
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    c.scale(j.r, j.r)
    q = skia.Path()
    q.addOval(skia.Rect.MakeLTRB(tr * .24 - .84 + .10 * abs(tr), -.80, tr * .24 + .84 - .10 * abs(tr), .93))
    c.clipPath(q, doAntiAlias=True)                                  # it stays inside the opening of the scarf
    x = tr * .36 + .335 * math.cos(tr * .95) + .12
    for dx, dy, w in ((.02, .20, .15), (.0, .29, .18), (-.02, .38, .15)):
        c.drawOval(skia.Rect.MakeLTRB(x + dx - w, dy - .036, x + dx + w, dy + .036), P(LUKA, .46 * a, blur=.035))
    c.drawOval(skia.Rect.MakeLTRB(x - .21, .13, x + .21, .46), P(LUKA, .20 * a, blur=.06))
    c.restore()


def mira(luka=1.0, **k):
    """Extra drawing keywords for Mira: the mark on her cheek stays through the whole film."""
    more = k.get("over")

    def over(c, j):
        lebam(c, j, luka)
        if more:
            more(c, j)
    return dict(k, over=over)


def arang(c, x, y, r, t, seed=0, col="#ff9a3a"):
    """One ember, breathing."""
    a = .55 + .45 * noise1(t * 3 + seed, seed)
    glow(c, x, y, r * 4, col, .55 * a)
    c.drawCircle(x, y, r, P(mixc("#5a2414", "#ffd27a", a)))


def percikan(c, t, x, y, n=26, w=120, h=900, seed=1, a=1.0, speed=1.0, s=1.0):
    """Sparks that rise from a fire at (x, y) and die."""
    for i in range(n):
        r = random.Random(seed * 97 + i)
        T = r.uniform(1.1, 2.3) / speed
        k = (t / T + r.random()) % 1
        px = x + r.uniform(-w, w) * .5 + (46 * math.sin(k * 7 + i) + r.uniform(-w, w) * k) * .8
        py = y - h * k ** .85 * r.uniform(.6, 1.0)
        q = (1 - k) * a
        if q > .03:
            c.drawCircle(px, py, (1.6 + 4.2 * (1 - k)) * s, P("#ffcf70", q))
            glow(c, px, py, 20 * s, "#ff8a2a", .55 * q)


def nyala(c, x, y, w, h, t, seed=0, a=1.0, n=5):
    """A real fire: tongues of three colours that lick upwards, w wide at the foot and about h high."""
    for col, k, m in (("#e8491d", 1.0, 1.0), ("#ff8a24", .82, .84), ("#ffbf3f", .60, .64), ("#fff0b0", .34, .40)):
        q = skia.Path()
        W0 = w * m
        q.moveTo(x - W0 / 2, y)
        for i in range(n):
            u0, u1 = x - W0 / 2 + W0 * i / n, x - W0 / 2 + W0 * (i + 1) / n
            c_ = 1 - abs((i + .5) / n - .5) * 1.25
            hh = h * k * c_ * (.72 + .30 * noise1(t * 4.6 + i * 3.1 + seed, i + seed) + .16 * math.sin(t * 17 + i * 2.3 + seed))
            mx = (u0 + u1) / 2 + w * .10 * noise1(t * 3.1 + i * 1.7, i + 7 + seed)
            q.cubicTo(u0 - w * .03, y - hh * .35, mx - w * .10, y - hh * .62, mx + w * .03 * math.sin(t * 9 + i), y - hh)
            q.cubicTo(mx + w * .07, y - hh * .60, u1 + w * .04, y - hh * .34, u1, y - (0 if i == n - 1 else hh * .16))
        q.close()
        c.drawPath(q, P(col, .94 * a))


def asap(c, x, y, t, s=1.0, a=.4, n=7, seed=0, h=520, drift_=60, col="#c9ccd6"):
    """Smoke that curls up from (x, y)."""
    for i in range(n):
        r = random.Random(seed * 31 + i)
        k = (t * .17 + i / n + r.random() * .05) % 1
        px = x + drift_ * k * s + 34 * s * math.sin(k * 5.5 + i * 1.3 + seed)
        q = math.sin(math.pi * min(1, k * 1.15)) * a
        if q > .01:
            c.drawCircle(px, y - h * s * k, (16 + 74 * k) * s, P(col, q * .55, blur=(10 + 22 * k) * s))


# ================================================================= the room where the two of them sleep
BX, BY, BW, BH = 34, 404, 208, 400                                   # its barred window
PX, PY, PW, PH = 812, 520, 226, 664                                  # its door
KX, KB = 440, 1330                                                   # the bed, seen from its foot end: its middle, and the floor under it
TIANG = (440, 1000, 1.62, 0)                                         # the open umbrella behind the pillows: foot of the pole, size, tilt
TX, SX_, TY, SY_ = 366, 508, GY + 84, GY + 8                         # where Mira and Shila lie


def bilik(c, cx, cy, z, t, night=True, op=0.0, view=None, fire=0.0, blur=0):
    """The room: wall, window with bars, door. op: the door swings open and shows view(c). fire: the light of flames comes up from the yard."""
    def base(k):
        cols = ["#15173a", "#272a58", "#383d72"] if night else ["#b7c0cb", "#d5dbdf", "#e9e5da"]
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, 1184), P(shader=lin((0, -MY), (0, 1184), cols, [0, .55, 1])))
        dot = "#4a5090" if night else "#c3cbd2"
        for i in range(-6, 28):                                      # wallpaper: thin stripes and small flowers
            x = i * 52
            k.drawLine(x, 262, x, 1140, P(dot, .34 if night else .55, 3))
            for j in range(9):
                y = 300 + j * 104 + (i % 2) * 52
                for n in range(4):
                    an = n * math.pi / 2 + .78
                    k.drawCircle(x + 26 + 5.4 * math.cos(an), y + 5.4 * math.sin(an), 3.6, P(dot, .7))
        trim = "#535a94" if night else "#f3f3ee"
        rect(k, -MX, 214, W + 2 * MX, 44, trim)
        for y in (214, 258):
            k.drawLine(-MX, y, W + MX, y, P(INK, 1, 4.6))
        wn = arch(BX, BY, BW, BH)
        k.drawPath(wn, P(shader=lin((0, BY), (0, BY + BH), ["#0d1734", "#223c70", "#4c6aa2"] if night else ["#b9c9d6", "#d8e2e6", "#f1f0e6"], [0, .6, 1])))
        k.save()
        k.clipPath(wn, doAntiAlias=True)
        r = random.Random(6)
        if night:
            for _ in range(22):
                k.drawCircle(BX + r.uniform(8, BW - 8), BY + r.uniform(8, BH * .6), r.uniform(1, 2.6), P("#ffffff", .6))
            k.drawCircle(BX + 140, BY + 96, 28, P("#f6f0d4"))
            k.drawCircle(BX + 128, BY + 88, 25, P("#152750"))
        else:
            cloud(k, BX + 80, BY + 120, .6, "#ffffff", .8)
            cloud(k, BX + 180, BY + 210, .45, "#ffffff", .7)
        for x, h, s in ((BX + 26, 140, 1), (BX + 176, 180, 3)):
            palm(k, x, BY + BH + 30, h, "#1a315a" if night else "#7fa58c", "#152442" if night else "#8f8672", 14, s)
        k.restore()
        k.drawPath(wn, P(INK, 1, 30))
        k.drawPath(wn, P(trim, 1, 20))
        k.drawPath(wn, P(INK, 1, 5))
        rect(k, BX - 26, BY + BH, BW + 52, 24, trim)
        k.drawRect(skia.Rect.MakeXYWH(BX - 26, BY + BH, BW + 52, 24), P(INK, 1, 5))
        rect(k, -MX, 1140, W + 2 * MX, 44, trim)
        k.drawLine(-MX, 1140, W + MX, 1140, P(INK, 1, 5))
        fl = ["#5b5e98", "#3a3c6c", "#1c1e40"] if night else ["#c8b79c", "#b09c80", "#87745c"]       # wooden floor
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1184, W + MX, H + MY), P(shader=lin((0, 1184), (0, H), fl, [0, .35, 1])))
        for i in range(-10, 24):
            xx = i * 118 - 60
            k.drawLine(540 + (xx - 540) * .8, 1184, 540 + (xx - 540) * 1.9, H + MY, P("#000000", .18, 4))
        k.drawLine(-MX, 1184, W + MX, 1184, P(INK, 1, 5))
        rect(k, PX - 30, PY - 40, PW + 60, PH + 40, trim)            # door case
        k.drawRect(skia.Rect.MakeXYWH(PX - 30, PY - 40, PW + 60, PH + 40), P(INK, 1, 6))
        rect(k, PX, PY, PW, PH, "#0a0d20" if night else "#8d97a6")

    with cam(c, cx, cy, z):
        bg(c, ("s3_bilik", night, blur), base, blur=blur)
        if op > 0 and view:
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(PX, PY, PW, PH))
            view(c)
            c.restore()
        c.save()                                                     # one leaf, hinges on the right
        c.translate(PX + PW, 0)
        c.scale(max(.12, 1 - .88 * op), 1)
        lf = skia.Rect.MakeXYWH(-PW, PY, PW, PH)
        c.drawRect(lf, P(shader=lin((-PW, 0), (0, 0), ["#6b4334", "#4a2c23"] if night else ["#8a5a44", "#6b4334"])))
        for y0, h0 in ((PY + 34, 250), (PY + 320, 300)):
            c.drawRect(skia.Rect.MakeXYWH(-PW + 30, y0, PW - 60, h0), P("#8a5a46", .9, 8))
            c.drawRect(skia.Rect.MakeXYWH(-PW + 30, y0, PW - 60, h0), P(INK, .8, 3))
        c.drawRect(lf, P(INK, 1, 6))
        c.drawCircle(-PW + 22, PY + PH * .54, 12, P("#ffdf8a"))
        c.drawCircle(-PW + 22, PY + PH * .54, 12, P(INK, 1, 4.6))
        c.restore()
        if fire > .01:                                               # orange light behind the glass
            c.save()
            c.clipPath(arch(BX, BY, BW, BH), doAntiAlias=True)
            glow(c, BX + BW * .5, BY + BH + 20, 420, "#ff8a2a", .95 * fire)
            c.restore()
        bars(c, BX, BY, BW, BH, 5, 11)


def bantal(c, x, y, w, h, night=True, ang=0.0):
    """A pillow, (x, y) = its middle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    q = skia.Path()
    q.moveTo(-w * .48, -h * .40)
    q.cubicTo(-w * .28, -h * .56, w * .28, -h * .56, w * .48, -h * .40)
    q.cubicTo(w * .56, -h * .1, w * .56, h * .2, w * .48, h * .42)
    q.cubicTo(w * .26, h * .54, -w * .26, h * .54, -w * .48, h * .42)
    q.cubicTo(-w * .56, h * .2, -w * .56, -h * .1, -w * .48, -h * .40)
    q.close()
    shape(c, q, "#dfe2f6" if night else "#ffffff", INK, 5.4, shader=lin((0, -h / 2), (0, h / 2), ["#e9ebfa", "#b9bee2"] if night else ["#ffffff", "#dfe3ea"]))
    c.drawPath(quad((-w * .36, h * .20), (-w * .26, h * .02), (-w * .30, -h * .16)), P("#7f86b8" if night else "#aab2c4", .6, 4))
    c.drawPath(quad((w * .36, h * .20), (w * .26, h * .02), (w * .30, -h * .16)), P("#7f86b8" if night else "#aab2c4", .6, 4))
    c.restore()


def katil(c, night=True, um=TIANG, siapa=None, op=1.0):
    """The bed behind the two: the old umbrella opened over it like a tent (um = foot of its pole, size, tilt; None: it is gone), headboard, pillows.
    siapa(c) draws somebody who stands at the head of the bed."""
    wood, dark = ("#7a525a", "#4d3340") if night else ("#b27d56", "#7e5238")
    soft_shadow(c, KX, KB + 2, 400, 26, .45)
    if um:
        umbrella(c, *um, "old", op=op, pole=150)
    if siapa:
        siapa(c)
    q = skia.Path()
    q.moveTo(KX - 252, 1180)
    q.lineTo(KX - 252, 902)
    q.cubicTo(KX - 170, 902, KX - 130, 838, KX, 838)
    q.cubicTo(KX + 130, 838, KX + 170, 902, KX + 252, 902)
    q.lineTo(KX + 252, 1180)
    q.close()
    shape(c, q, wood, INK, 6, shader=lin((0, 838), (0, 1140), [shade(wood, .14), wood, dark], [0, .3, 1]))
    q = skia.Path()
    q.moveTo(KX - 214, 1180)
    q.lineTo(KX - 214, 934)
    q.cubicTo(KX - 150, 930, KX - 116, 872, KX, 872)
    q.cubicTo(KX + 116, 872, KX + 150, 930, KX + 214, 934)
    q.lineTo(KX + 214, 1180)
    c.drawPath(q, P(dark, .8, 6))
    for sg in (-1, 1):
        r = skia.Rect.MakeXYWH(KX + sg * 262 - 17, 872, 34, 330)
        c.drawRoundRect(r, 9, 9, P(shader=lin((r.left(), 0), (r.right(), 0), [shade(wood, .1), dark])))
        c.drawRoundRect(r, 9, 9, P(INK, 1, 5.4))
        c.drawCircle(KX + sg * 262, 866, 20, P(wood))
        c.drawCircle(KX + sg * 262, 866, 20, P(INK, 1, 5))
    r = skia.Rect.MakeLTRB(KX - 246, 1030, KX + 246, 1290)           # sheet
    c.drawRect(r, P("#c6cbea" if night else "#ffffff"))
    bantal(c, TX - 30, 968, 250, 176, night, -3)
    bantal(c, SX_ + 46, 1002, 232, 150, night, 3)


def tepi(t, open_=0.0):
    """Outline of the quilt; it goes up and down with their breath."""
    r1, r2 = 3.2 * math.sin(t * 1.7), 3.2 * math.sin(t * 2.2 + 1.2)
    y0 = 1096 + 96 * open_
    q = skia.Path()
    q.moveTo(KX - 250, y0 + 26)
    q.cubicTo(KX - 226, y0 - 26 - r1, TX - 70, y0 - 50 - r1, TX + 6, y0 - 48 - r1)
    q.cubicTo(TX + 74, y0 - 46, TX + 92, y0 - 10, SX_ + 4, y0 - 6 - r2)
    q.cubicTo(SX_ + 70, y0 - 8 - r2, KX + 222, y0 + 4, KX + 252, y0 + 30)
    q.cubicTo(KX + 290, 1180, KX + 292, 1240, KX + 290, 1300)
    q.lineTo(KX - 290, 1300)
    q.cubicTo(KX - 292, 1240, KX - 290, 1180, KX - 250, y0 + 26)
    q.close()
    return q


def selimut(c, t, night=True, open_=0.0):
    """The quilt over both of them down to the foot end, and the foot board. open_: thrown back (morning)."""
    rug, rug2 = ("#7a7fc4", "#9aa3e0") if night else ("#93a6dc", "#b9c8f0")
    r1, r2 = 3.2 * math.sin(t * 1.7), 3.2 * math.sin(t * 2.2 + 1.2)
    y0 = 1096 + 96 * open_
    q = tepi(t, open_)
    c.drawPath(q, P(shader=lin((0, y0 - 50), (0, 1300), [shade(rug, .20), rug, shade(rug, -.26)], [0, .4, 1])))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    for i in range(-6, 7):                                           # patchwork that runs towards us
        x0, x1 = KX + i * 40, KX + i * 52
        c.drawPath(quad((x0, y0 - 60), (lerp(x0, x1, .4), y0 + 60), (x1, 1310)), P(shade(rug, -.26), .5, 4))
    for i, y in enumerate((y0 + 50, y0 + 112, y0 + 186)):
        c.drawPath(quad((KX - 320, y - 6), (KX, y + 16), (KX + 320, y - 6)), P(shade(rug, -.26), .5, 4))
    for x, w in ((TX, 72), (SX_, 52)):                               # two bodies under it
        c.drawPath(quad((x - w, y0 - 30), (x - w - 14, y0 + 90), (x - w * .6, 1310)), P("#ffffff", .10, 26, blur=9))
        c.drawPath(quad((x + w, y0 - 30), (x + w + 14, y0 + 90), (x + w * .8, 1310)), P("#000000", .13, 26, blur=9))
    e = skia.Path()
    e.moveTo(KX - 252, y0 + 30)
    e.cubicTo(KX - 226, y0 - 26 - r1, TX - 70, y0 - 50 - r1, TX + 6, y0 - 48 - r1)
    e.cubicTo(TX + 74, y0 - 46, TX + 92, y0 - 10, SX_ + 4, y0 - 6 - r2)
    e.cubicTo(SX_ + 70, y0 - 8 - r2, KX + 222, y0 + 4, KX + 254, y0 + 34)
    c.drawPath(e, P(rug2 if night else "#ffffff", 1, 62))
    c.save()
    c.translate(0, 31)
    c.drawPath(e, P(INK, .8, 4))
    c.restore()
    c.restore()
    c.drawPath(q, P(INK, 1, 5.6))
    wood, dark = ("#7a525a", "#4d3340") if night else ("#b27d56", "#7e5238")
    r = skia.Rect.MakeLTRB(KX - 300, 1262, KX + 300, KB - 8)         # foot board
    c.drawRoundRect(r, 12, 12, P(shader=lin((0, 1262), (0, KB), [shade(wood, .12), wood, dark], [0, .3, 1])))
    c.drawRoundRect(r, 12, 12, P(INK, 1, 6))
    c.drawLine(KX - 262, 1284, KX + 262, 1284, P(dark, .8, 5))
    for sg in (-1, 1):
        r = skia.Rect.MakeXYWH(KX + sg * 306 - 18, 1232, 36, KB - 1228)
        c.drawRoundRect(r, 9, 9, P(shader=lin((r.left(), 0), (r.right(), 0), [shade(wood, .1), dark])))
        c.drawRoundRect(r, 9, 9, P(INK, 1, 5.4))
        c.drawCircle(KX + sg * 306, 1226, 19, P(wood))
        c.drawCircle(KX + sg * 306, 1226, 19, P(INK, 1, 5))


KERTAS = (462, 1166, .43, -5)                                        # the drawing on the quilt: middle, scale, angle


def lengan_atas(c, j, look, side="B", from_=.9):
    """Forearm and hand once more, on top of somebody else (the upper arm stays where it is)."""
    s = j.s
    a, e, h = (j.sB, j.eB, j.hB) if side == "B" else (j.sF, j.eF, j.hF)
    limb(c, seg(a, e, from_), e, h, s)
    rig.hand_draw(c, h, s)


def tidur(c, t, em=TIDUR, eg=TIDUR, paper=1.0, talk=0.0, usap=0.0, cari=0.0, pap=None, night=True, mm=None, gg=None, tm=0.0, pegang_=1.0):
    """Mira and Shila in bed, heads on the pillows, faces to us. usap 0..1: her hand still strokes the child's hair. cari: the sleeping child's
    hand feels for something that is not there. pap = (x, y, scale, angle) of the drawing. mm / gg: single pose values. Returns both joints."""
    look = "girl_school"
    br = 2.2 * math.sin(t * 1.7)
    pm = pose(**dict(dict(x=TX, y=TY - br * .4, s=LOOKS[M]["size"], f=1, turn=.20, tilt=9, nod=.30, aF=(16, 118)), **(mm or {})))
    pg = pose(**dict(dict(x=SX_, y=SY_ - 2.2 * math.sin(t * 2.2 + 1.2) * .4, s=SK, f=-1, turn=-.22, tilt=-13, nod=.22), **(gg or {})))
    hd = solve(pg, LOOKS[look]["headk"])
    a = math.radians(-136 + 17 * math.sin(2 * math.pi * t / 2.6))
    r = hd.r * 1.0
    up = (hd.head[0] + r * math.cos(a), hd.head[1] + r * math.sin(a))
    low = (SX_ - 30, 1076 - br * .5)                                 # asleep, her arm lies round the child
    x, y, k, an = pap or KERTAS
    here = (506, 1122)
    pg["aF"] = Wd(lerp(here[0], 482 + 26 * math.sin(t * 2.1), cari), lerp(here[1], 1128 + 9 * math.cos(t * 2.9), cari))
    pg["aB"] = Wd(SX_ - 34, 1120)
    pm["aB"] = Wd(lerp(low[0], up[0], usap), lerp(low[1], up[1], usap))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, 1262))        # nobody's feet under the bed
    jm = person(c, M, pm, em, t, LOOKS[M]["seed"], tm, over=lebam)
    jg = person(c, look, pg, eg, t, LOOKS[look]["seed"], talk)
    c.restore()
    selimut(c, t, night)
    if paper:
        kita(c, x, y, k, an, .85, paper)
    lengan_atas(c, jg, look, "F", .35)                               # her hand lies on the paper
    lengan_atas(c, jm, M, "B")
    return jm, jg


def di_katil(c, t, col, a, x0=-2, x1=5, w=38, slant=120, gap=66):
    """Light on the quilt and on the headboard only: stripes of the moon between the bars (or, with one wide stripe, the lamp of the corridor)."""
    if a <= .01:
        return
    c.save()
    hb = skia.Path()
    hb.addRect(skia.Rect.MakeLTRB(KX - 246, 940, KX + 246, 1120))
    c.clipPath(skia.Op(tepi(t), hb, skia.PathOp.kUnion_PathOp), doAntiAlias=True)
    c.clipRect(skia.Rect.MakeLTRB(-400, 0, W + 400, 1262))
    for i in range(x0, x1):
        x = 230 + i * gap
        c.drawPath(poly([(x, 930), (x + w, 930), (x + w + slant, 1262), (x + slant, 1262)]), P(shader=lin((0, 930), (0, 1262), [C(col, 0), C(col, a), C(col, a * .55)], [0, .35, 1]), blend=skia.BlendMode.kScreen, blur=2))
    c.restore()


def malam(c, a=.16):
    """Night over the whole picture."""
    full(c, "#0a1230", a)


# ================================================================= the same night: "does it still hurt?"
def dewan_kabur(c):
    baked(c, "s3_dewan_kabur", lambda q: before.dewan(q, 470, 1010, 1.9, 0, True, door=False), blur=10)
    full(c, "#070c20", .26)


def di_bawah_payung(c, t, cx, cy, z, em, eg, talk_m=0.0, talk_g=0.0, usap=0.0, blow=0.0, um=11, gnod=-.1, mnod=.2):
    """Under the old umbrella on the floor of his hall. The mother sits, the child stands beside her: so their faces are at one height.
    usap: her hand on the child's cheek. blow: the child leans to the sore cheek and blows."""
    dewan_kabur(c)
    with cam(c, cx, cy, z):
        glow(c, 480, 1040, 360, "#ff9a7a", .34)
        with layer(c, cf=tint(.97, .91, .98, sat=.98)):
            mx, gx = 408, 578
            pm = pose(x=mx, y=GY + 10, s=1.18, f=1, seat="simpuh", lean=3, nod=mnod, tilt=2 + 5 * blow, aB=(-26, 34), turn=lerp(.78, .52, blow))
            pg = pose(x=gx, y=GY + 16, s=SK, f=-1, lean=4 + 9 * blow, tilt=-2 - 2 * blow, nod=gnod, aB=(-14, 108))
            hd = solve(pg, LOOKS["girl_school"]["headk"])
            cheek, back = (hd.head[0] - 30, hd.head[1] + 30), (gx - 16, GY - 128)
            reach(pm, "F", (lerp(back[0], cheek[0], usap), lerp(back[1], cheek[1], usap)), 1)
            pg["aF"] = (66, 18)                                      # her small hand on her mother's shoulder
            contact(c, mx + 26, 1.6, GY + 10, .34, 100)
            contact(c, gx, .8, GY + 20, .30, 90)
            j = person(c, M, pm, em, t, 1, talk_m, over=lebam, held_b=lambda k, q: umbrella(k, q.hB[0], q.hB[1], 1.22, um, "old"))
            g = person(c, "girl_school", pg, eg, t, 3, talk_g, held_b=lambda k, q: kita(k, q.hB[0] + 6, q.hB[1] + 40, .30, 6, .85))
            arm_top(c, j, LOOKS[M])
            if blow > .02:                                           # her breath on the sore cheek
                x0, y0 = g.head[0] - 44, g.head[1] + 24
                x1, y1 = j.head[0] + 54, j.head[1] + 26
                for i in range(3):
                    k = (t * 1.5 + i / 3) % 1
                    q = blow * math.sin(math.pi * k)
                    u0, u1 = lerp(.05, .55, k), lerp(.45, 1.0, k)
                    o = (i - 1) * 12
                    f = lambda u, o=o: (lerp(x0, x1, u), lerp(y0, y1, u) + o * (.4 + u) + 4 * math.sin(u * 8 + i))
                    c.drawPath(spline([f(lerp(u0, u1, v / 5)) for v in range(6)]), P("#ffffff", .75 * q, 4.6))
        glow(c, 490, 930, 200, "#ffd27a", .12)
    return j, g


def dakap(c, t, x=430, em=SAD, eg=SAD, um=13, talk_m=0.0, talk_g=0.0, erat=1.0, usap=0.0, nod=.6):
    """Both on the floor, the child in her arms, the old umbrella over them. erat 0..1: how close."""
    gx = x + 118 - 9 * erat
    pg = pose(x=gx, y=GY + 22, s=SK, f=-1, seat="simpuh", lean=12 + 3 * erat, tilt=-13 - 4 * erat, nod=.35, aF=(46, 82), aB=(58, 86))
    pm = pose(x=x, y=GY + 10, s=1.18, f=1, seat="simpuh", lean=4 + 5 * erat, nod=nod, tilt=6 + 5 * erat, aF=(50, 80), aB=(-26, 34))
    reach(pm, "F", (gx + 11 + 9 * usap * math.sin(t * 2.4), GY - 80 - 4 * erat + 13 * usap * math.cos(t * 2.4)), 1)
    contact(c, x + 26, 1.6, GY + 10, .34, 100)
    contact(c, gx, 1.1, GY + 24, .30, 90)
    j = person(c, M, pm, em, t, 1, talk_m, over=lebam, held_b=lambda k, q: umbrella(k, q.hB[0], q.hB[1], 1.18, um, "old"))
    g = person(c, "girl_school", pg, eg, t, 3, talk_g, mid=lambda k, q: (kita(k, q.hF[0] - 22, q.hF[1] + 6, .33, -7, .85), arm_top(k, j, LOOKS[M])))
    return j, g


def tiup(c, t, d, A):
    a = "a02"
    tb, te = A.w(a, "Biar"), A.e(a)
    k = smooth(t / d)
    dx, dy = drift(t, .7, 201)
    blow = bump(t, te - .05, te + .30, d - .35, d + .05)
    lift = ss(t, .10, .55)
    em = ekf(t, (0, ex(eye=.80, lid=.35, ba=.85, mc=-.35, mw=.22, well=1, tear=.7, blush=.4, ly=.3)), (.75, ex(eye=.92, lid=.1, ba=.85, by=.2, mc=-.15, mw=.22, well=1, tear=.5, blush=.4)),
             (te + .10, ex(happy=-1.12, ba=.8, mc=.10, mw=.24, tear=.8, blush=.55)))
    eg = ekf(t, (0, ex(eye=.95, ba=.85, by=.2, mc=-.2, mw=.18, well=.8, blush=.5)), (tb - .1, ex(eye=1.0, ba=.7, by=.3, mc=-.05, mw=.18, well=.6, blush=.6)))
    eg = mixe(eg, ex(happy=-.9, ba=.55, by=.25, mc=0, mw=.10, mo=.34, blush=1.0), blow)
    di_bawah_payung(c, t, lerp(490, 496, k) + dx, lerp(1012, 1008, k) + dy, lerp(2.10, 2.34, k), em, eg, talk_g=A.talk(a, t), blow=blow, gnod=lerp(.25, -.12, lift), mnod=lerp(.45, .22, lift))
    vignette(c, .60)


def jawab(c, t, d, A):
    a = "i01"
    t1, ti = A.w(a, "Tidurlah") - .14, A.w(a, "ibu", n=2)
    dx, dy = drift(t, .7, 203)
    if t < t1:                                                       # she takes the small face in her hand
        k = smooth(t / t1)
        em = ekf(t, (0, ex(eye=.95, ba=.8, by=.15, mc=.10, mw=.24, well=1, tear=.4, blush=.5)), (A.w(a, "hilang") + .3, SENYUM_SEDIH))
        eg = ex(eye=1.0, ba=.6, by=.25, mc=.05, mw=.18, well=.5, blush=.6)
        di_bawah_payung(c, t, lerp(500, 504, k) + dx, lerp(1002, 998, k) + dy, lerp(2.50, 2.62, k), em, eg, talk_m=A.talk(a, t), usap=1, gnod=-.12)
        vignette(c, .60)
        return
    u, D = t - t1, d - t1
    k = smooth(u / D)
    dewan_kabur(c)
    with cam(c, lerp(486, 484, k) + dx, lerp(1056, 1066, k) + dy, lerp(1.96, 2.16, k)):
        glow(c, 480, 1060, 330, "#ff9a7a", .34)
        with layer(c, cf=tint(.97, .91, .98, sat=.98)):
            em = ekf(t, (t1, SENYUM_SEDIH), (ti - .1, ex(happy=-1.1, ba=.8, mc=.30, mw=.28, tear=.9, blush=.7)))
            eg = ekf(t, (t1, ex(eye=.75, lid=.3, ba=.5, by=.1, mc=.1, mw=.18, well=.5, blush=.6)), (ti - .3, ex(happy=-1.12, ba=.45, mc=.22, mw=.18, blush=.7)))
            dakap(c, t, 430, em, eg, talk_m=A.talk(a, t), erat=ss(u, 0, .8), usap=1)
        glow(c, 470, 940, 200, "#ffd27a", .12)
    vignette(c, .60)


# ================================================================= the old umbrella becomes a roof
def dodoi(c, t, d, A):
    a = "n05"
    ta, tt = A.w(a, "peluk"), A.w(a, "tertidur")
    k = smooth(prog(t, 0, d))
    cx, cy, z = lerp(456, 440, k), lerp(966, 1010, k), lerp(1.34, 1.80, k)
    dx, dy = drift(t, .5, 205)
    bilik(c, cx + dx, cy + dy, z, t)
    with cam(c, cx + dx, cy + dy, z):
        katil(c)
        glow(c, KX, 940, 330, "#ff9a7a", .22)
        glow(c, KX, 820, 190, "#ffd27a", .12)
        with layer(c, cf=tint(.95, .92, 1.0, sat=.97)):
            slow = 1 - ss(t, tt - .5, tt + .5)
            em = ekf(t, (0, ex(eye=.85, lid=.3, ba=.6, mc=.25, mw=.24, well=.8, blush=.5, lx=.6, ly=.5)), (ta + .5, ex(eye=.55, lid=.4, ba=.5, mc=.25, mw=.24, well=.5, blush=.5, lx=.5, ly=.6)), (tt + .10, TIDUR))
            eg = ekf(t, (0, ex(eye=.70, lid=.3, ba=.4, mc=.20, mw=.16, blush=.6)), (1.4, ex(eye=.45, lid=.35, ba=.4, mc=.2, mw=.16, blush=.6)), (ta + .1, TIDUR))
            tidur(c, t, em, eg, usap=slow, gg=dict(tilt=lerp(-7, -13, ss(t, .8, ta))), mm=dict(tilt=lerp(5, 10, ss(t, ta, tt + .4)), nod=lerp(.15, .34, ss(t, ta, tt + .4))))
    malam(c, .10)
    vignette(c, .56)


# ================================================================= he comes in
HITAM = tint(.15, .14, .21, sat=.5)                                  # only his outline against the light


def lorong(k):
    """The lit corridor behind the door of the room."""
    full(k, shader=lin((0, PY), (0, PY + PH), ["#ffe2a4", "#ffd286", "#d99a55"]))
    glow(k, PX + PW * .5, PY + 180, 330, "#ffffff", .7)


def cahaya_lorong(c, op, a=1.0):
    """The light of the corridor falls into the room, wider and wider."""
    if op <= .01:
        return
    x0, x1 = PX, PX + PW * .88 * op
    c.drawPath(poly([(x0, 1184), (x1, 1184), (lerp(x1 - 500, x1 - 90, op), 1760), (x0 - 640 * (.35 + .65 * op), 1760)]),
               P(shader=lin((0, 1184), (0, 1760), [C("#ffdc96", .62 * a), C("#ffdc96", .10 * a)])))
    glow(c, PX + 40, 1010, 420, "#ffcf80", .34 * op * a)


def di_katil_lampu(c, t, op):
    """The lamp of the corridor creeps over the quilt from the right."""
    c.save()
    c.clipPath(tepi(t), doAntiAlias=True)
    c.clipRect(skia.Rect.MakeLTRB(-400, 0, W + 400, 1262))
    c.drawPath(poly([(KX + 330, 1040), (KX + 330, KB), (KX + 330 - 330 * op, KB), (KX + 330 - 210 * op, 1040)]),
               P(shader=lin((KX + 330, 0), (KX, 0), [C("#ffd48a", .50 * op), C("#ffd48a", 0)]), blend=skia.BlendMode.kScreen))
    c.restore()


def dia(x, y=1212, f=-1, e=DENGKI, **k):
    """Azli in his black house clothes at the head of the bed."""
    return Actor("bos_rumah", x, f=f, y=y, e=e, **k)


def masuk(c, t, d, A):
    a = "n06"
    t1, t2 = A.w(a, "Azli") - .16, A.e(a) - .30
    if t < t1:                                                       # the door opens without a sound
        k = smooth(t / t1)
        op = .92 * ss(t, .55, 2.35)
        cx, cy, z = lerp(566, 590, k), lerp(985, 975, k), lerp(1.34, 1.42, k)
        dx, dy = drift(t, .5, 207)

        def view(q):
            lorong(q)
            with layer(q, cf=HITAM):
                dia(PX + PW * .52, 1186, s=SB * 1.0).hands(-2, -1, F=(14, 118), B=(10, 118)).draw(q, t, shadow=0)
        bilik(c, cx + dx, cy + dy, z, t, op=op, view=view)
        with cam(c, cx + dx, cy + dy, z):
            cahaya_lorong(c, op)
            katil(c)
            tidur(c, t)
            if op > 0:                                               # it creeps over the quilt
                di_katil_lampu(c, t, op)
        malam(c, .16)
        vignette(c, .60)
    elif t < t2:                                                     # his feet, on tiptoe, past her small shoes
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        baked(c, "s3_lantai_bilik", lambda q: bilik(q, 700, 1150, 4.6, 0), blur=6)
        c.drawPath(poly([(1140, 560), (1140, H), (-260, H), (420, 1240)]), P(shader=lin((1080, 700), (0, 1700), [C("#ffd48a", .60), C("#ffd48a", .06)])))
        with cam(c, 700 - 10 * k, 1222, 5.0):
            a_ = dia(776, GY).walk(-.35, D + .25, 690).hands(-2, -1, F=(16, 116), B=(10, 118))
            x = a_._gait(u)[0]
            c.drawPath(poly([(x - 22, 1263), (x + 20, 1263), (x - 170, 1345), (x - 236, 1345)]), P("#05060f", .40, blur=4))      # his shadow comes first
            with layer(c, cf=tint(.52, .48, .58, sat=.8)):
                a_.draw(c, u, shadow=.6)
        malam(c, .12)
        vignette(c, .70)
    else:                                                            # and then he stands over them
        u, D = t - t2, d - t2
        k = smooth(u / D)
        cx, cy, z = lerp(492, 486, k), lerp(944, 936, k), lerp(1.66, 1.78, k)
        bilik(c, cx, cy, z, t, op=.92, view=lorong)
        with cam(c, cx, cy, z):
            cahaya_lorong(c, .92, .8)

            def siapa(q):
                with layer(q, cf=tint(.30, .28, .38, sat=.7)):
                    dia(800).walk(-.7, .55, 634).hands(-2, -1, F=(14, 118), B=(10, 118)).body(.35, .85, nod=.95, lean=4).draw(q, u, shadow=0)
            katil(c, siapa=siapa)
            tidur(c, t)
            c.drawPath(poly([(KX + 330, 1000), (KX + 330, KB), (KX + 60, KB), (KX - 40, 1000)]), P("#06071a", .30 * ss(u, .1, .7)))
        malam(c, .16)
        vignette(c, .66)


def lipit(c, t):
    """The quilt, very near: cloth with quilting, for close-ups of hands."""
    def base(k):
        full(k, shader=lin((0, 0), (W, H), ["#9aa0e0", "#7278bd", "#4b5096"]))
        for i in range(-3, 9):
            k.drawPath(quad((i * 210 - 60, -40), (i * 210 + 50, 900), (i * 210 - 90, H + 60)), P("#3f447f", .55, 11))
            k.drawPath(quad((i * 210 - 48, -40), (i * 210 + 62, 900), (i * 210 - 78, H + 60)), P("#c3c8f6", .30, 9))
        for j in range(-1, 9):
            k.drawPath(quad((-40, j * 260 + 60), (540, j * 260 + 130), (W + 40, j * 260 + 40)), P("#3f447f", .55, 11))
            k.drawPath(quad((-40, j * 260 + 74), (540, j * 260 + 144), (W + 40, j * 260 + 54)), P("#c3c8f6", .30, 9))
    baked(c, "s3_lipit", base)


def ambil(c, t, d, A):
    t1 = 2.55
    if t < t1:                                                       # the drawing slides out from under her hand
        lipit(c, t)
        full(c, "#0a1030", .30)
        c.drawPath(poly([(1140, -60), (1140, 1100), (240, H + 60), (-420, H + 60)]), P(shader=lin((1080, 0), (0, 1800), [C("#ffd48a", .42), C("#ffd48a", .04)])))
        z = lerp(1.0, 1.10, smooth(t / t1))
        with cam(c, 540, 930, z):
            come, pull = ss(t, .10, .72), ease_in(prog(t, .98, t1 + .10), 1.8)
            hold = bump(t, 1.05, 1.30, 1.45, 1.75)                   # for a moment her fingers do not let go
            px, py, pa = 500 + 760 * pull + 6 * hold, 900 - 560 * pull - 4 * hold, -7 + 24 * pull + 2.4 * hold
            br = 5 * math.sin(t * 1.9)
            c.save()
            c.translate(px, py)
            c.rotate(pa)
            c.drawRect(skia.Rect.MakeXYWH(-268, -336, 560, 716), P("#050818", .45, blur=20))
            c.restore()
            kita(c, px, py, 2.16, pa, .85)
            gx = 372 + 34 * hold + 26 * ss(t, 1.35, 1.75)            # the small hand is drawn along a little, then it lies there, empty
            gy = 1130 + br * .5 - 26 * hold - 10 * ss(t, 1.35, 1.75)
            soft_shadow(c, gx + 8, gy + 40, 96, 26, .45)
            big_hand(c, (-150, 1880), (gx, gy), 60, ("#ffcf3f", .46))
            a_ = math.radians(pa)
            ex_, ey_ = px + math.cos(a_) * 232 + math.sin(a_) * 250, py + math.sin(a_) * 232 - math.cos(a_) * 250
            hx, hy = lerp(1330, ex_, come), lerp(120, ey_, come)
            big_hand(c, (hx + 520, hy - 620), (hx, hy), 88, ("#3b3f52", .60))
        vignette(c, .66)
        return
    u, D = t - t1, d - t1                                            # and the roof is lifted from over their heads
    k = smooth(u / D)
    cx, cy, z = lerp(466, 446, k), lerp(910, 950, k), lerp(1.62, 1.82, k)
    up = smooth(prog(u, .30, 1.0))
    gone = ss(u, .45, 1.20)
    bilik(c, cx, cy, z, t, op=.55, view=lorong)
    with cam(c, cx, cy, z):
        cahaya_lorong(c, .55, .55)
        b = dia(588).body(-2, -1, nod=.75, lean=5).hands(-2, -1, B=(20, 96)).hands(-.35, .20, F=Wd(TIANG[0], TIANG[1] - 132)).hands(.30, 1.0, F=(106, -86))
        b.body(.5, 1.1, nod=.1, lean=0).walk(.78, D + .5, 850, turn=False)          # he lifts it beside his face and backs away with it
        hx, hy = solve(b.pose_at(u), LOOKS["bos_rumah"].get("headk", 1.0)).hF
        ua = 9 * up
        a_ = math.radians(ua)
        ux, uy = hx - math.sin(a_) * 132, hy + math.cos(a_) * 132
        if u < .20:                                                  # the pole stands still until his hand has closed round it
            ux, uy = TIANG[0], TIANG[1]

        def siapa(q):
            with layer(q, cf=tint(.36, .34, .44, sat=.75)):
                b.draw(q, u, shadow=0, held_b=lambda kk, j: kita(kk, j.hB[0] + 4, j.hB[1] - 34, .26, 8, .85))
        katil(c, um=(ux, uy, TIANG[2], ua), siapa=siapa, op=lerp(1, .12, ss(u, 1.05, 1.70)))
        em = mixe(TIDUR, ex(happy=-1.2, mc=-.05, mw=.17, ba=.55, blush=.3), gone)
        tidur(c, t, em, mixe(TIDUR, ex(happy=-1.2, mc=-.15, mw=.15, ba=.7, blush=.3), gone), paper=0)
        glow(c, KX, 900, 300, "#ff9a7a", .24 * (1 - gone))
        if gone > 0:                                                 # moonlight between bars falls on them
            di_katil(c, t, "#c4d6ff", .40 * gone)
    malam(c, .14 + .08 * gone)
    vignette(c, .64)


def mimpi(c, t, d, A):
    a = "a03"
    te = A.e(a)
    t1, t2 = te + .35, d - 1.02
    if t < t1:                                                       # she dreams of the other one
        k = smooth(t / t1)
        cx, cy, z = lerp(486, 490, k), lerp(1022, 1012, k), lerp(2.62, 2.92, k)
        dx, dy = drift(t, .5, 209)
        bilik(c, cx + dx, cy + dy, z, t, op=.40, view=lorong, blur=4)
        with cam(c, cx + dx, cy + dy, z):
            katil(c, um=None)
            tw = A.s(a)
            eg = ekf(t, (0, ex(happy=-1.2, mc=-.1, mw=.15, ba=.6, blush=.35)), (tw + .1, ex(happy=-1.2, mc=-.45, mw=.18, ba=1.05, by=.15, blush=.4, tear=.55)))
            tidur(c, t, TIDUR, eg, paper=0, talk=.62 * A.talk(a, t), cari=bump(t, tw - .35, tw + .15, te + .3, te + .9), gg=dict(tilt=-13 + 5 * math.sin(t * 2.2) * ss(t, tw - .3, tw + .2)))
            di_katil(c, t, "#c4d6ff", .36)
        malam(c, .20)
        vignette(c, .66)
    elif t < t2:                                                     # he has heard it
        u, D = t - t1, t2 - t1
        cx, cy, z = face_push(u, D, 905, SB, (2.42, 2.66), y=800, seed=211)
        baked(c, "s3_lorong", lambda q: (full(q, shader=lin((0, 0), (W, 0), ["#2a2030", "#d99a55", "#ffd286"])), glow(q, 900, 700, 700, "#ffe9b8", .7),
                                         q.drawRect(skia.Rect.MakeLTRB(-40, -40, 250, H + 40), P("#17152c")), q.drawRect(skia.Rect.MakeLTRB(250, -40, 316, H + 40), P("#4d5488"))), blur=9)
        with cam(c, cx, cy, z):
            with layer(c, cf=tint(.62, .54, .58, sat=.82)):
                look = ss(u, .42, .85)
                e = ekf(u, (0, ex(eye=.82, lid=-.2, mc=-.2, mw=.26, ba=-.5, lx=-1.0, blush=0)), (.55, ex(eye=.78, lid=-.4, mc=-.32, mw=.28, ba=-.8, ly=.6, blush=0)), (1.05, ex(eye=.70, lid=-.62, mc=-.55, mw=.32, ba=-1.1, ly=.7, blush=0)))
                grip = ss(u, .95, 1.25)
                b = dia(905, GY, f=1, e=e).hands(-2, -1, F=(46, 30), B=(20, 100)).body(.35, .85, nod=.85)
                b.draw(c, u, shadow=0, held_f=lambda kk, j: kita(kk, j.hF[0] + 18 + 1.2 * grip * math.sin(u * 52), j.hF[1] - 26, .36, 9 - 5 * grip, .85 + .15 * grip), turn=lerp(-.35, .62, look),
                       held_b=lambda kk, j: folded(kk, j.hB[0], j.hB[1], .9, 12))
        vignette(c, .60, "#140a10")
    else:                                                            # the light goes out again
        u, D = t - t2, d - t2
        op = .92 * (1 - ss(u, .10, .82)) ** 1.0
        cx, cy, z = 566, 980, lerp(1.40, 1.44, u / D)

        def view(q):
            lorong(q)
            with layer(q, cf=HITAM):
                Actor("bos_rumah", PX + PW * .66, f=1, y=1186, e=COLD).hands(-2, -1, F=(20, 100), B=(10, 118)).draw(q, u, shadow=0)
        bilik(c, cx, cy, z, t, op=op, view=view)
        with cam(c, cx, cy, z):
            cahaya_lorong(c, op, .9)
            katil(c, um=None)
            tidur(c, t, ex(happy=-1.2, mc=-.05, mw=.17, ba=.55, blush=.3), ex(happy=-1.2, mc=-.3, mw=.16, ba=.9, blush=.35), paper=0)
        malam(c, .18 + .22 * ss(u, .5, .9))
        vignette(c, lerp(.60, .78, ss(u, .4, .9)))


# ================================================================= behind the house: the bin where he burns it
TGX, TGY, TGH = 610, 1300, 226                                       # the drum: its middle, its foot, its height
RX, RY, RW, RH = 96, 286, 206, 330                                   # the window of the room above it, seen from outside
FIRE = "#ff8a2a"


def kelip(t, seed=0):
    """Flicker of a fire, .7 to 1."""
    return .86 + .10 * noise1(t * 5.2, seed) + .05 * math.sin(t * 19 + seed)


def laman(c, cx, cy, z, t, night=True, api_=0.0, blur=0, lampu=0.0, basah=1.0):
    """The yard behind the house: house wall with the barred window of the room, garden wall, palms, wet paving. api_: how much the fire lights it."""
    def far(k):
        sky(k, ["#0a1128", "#1a2850", "#3a4c80"] if night else ["#a9bac6", "#ccd6d9", "#ece6d6"], [0, .6, 1], y1=1100)
        if night:
            r = random.Random(4)
            for _ in range(70):
                k.drawCircle(r.uniform(-MX, W + MX), r.uniform(-MY, 640), r.uniform(1, 2.8), P("#ffffff", r.uniform(.2, .65)))
        for i in range(6):
            r = random.Random(20 + i)
            cloud(k, r.uniform(200, W + MX), r.uniform(120, 560), r.uniform(1, 1.8), "#26355e" if night else "#e6eaea", .8 if night else .9)

    def base(k):
        for x, y, h, s_ in ((690, 1010, 470, 2), (962, 1030, 560, 5), (1180, 1010, 440, 8)):
            palm(k, x, y, h, "#1c3a4e" if night else "#7fa884", "#1b2742" if night else "#94866f", 24, s_)
        w0, w1 = ("#343c68", "#262c50") if night else ("#cfc6b4", "#b4a994")                         # garden wall
        k.drawRect(skia.Rect.MakeLTRB(380, 930, W + MX, 1190), P(shader=lin((0, 930), (0, 1190), [w0, w1])))
        for j in range(4):
            for i in range(14):
                x = 380 + i * 92 + (j % 2) * 46
                k.drawRect(skia.Rect.MakeXYWH(x, 962 + j * 56, 92, 56), P("#1b2040" if night else "#a3977f", .55, 3))
        rect(k, 372, 916, W + MX, 40, shade(w0, .12))
        k.drawRect(skia.Rect.MakeXYWH(372, 916, W + MX, 40), P(INK, 1, 5))
        for x, s_ in ((520, .8), (840, .9), (1010, 1.1), (1190, 1.3)):
            bush(k, x, 1206, s_, "#1f3b52" if night else "#6f9a6c", int(x))
        g = ["#424a76", "#272d50", "#141830"] if night else ["#b9b4a8", "#9d978a", "#7d776b"]                # paving
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1190, W + MX, H + MY), P(shader=lin((0, 1190), (0, H), g, [0, .4, 1])))
        for y in (1236, 1310, 1424, 1600, 1860):
            k.drawLine(-MX, y, W + MX, y, P("#0b0e20" if night else "#6e685c", .38, 4))
        for i in range(-9, 22):
            x0 = 540 + (i * 150 - 600) * .8
            k.drawLine(x0, 1190, 540 + (x0 - 540) * 2.1, H + MY, P("#0b0e20" if night else "#6e685c", .30, 4))
        k.drawLine(-MX, 1190, W + MX, 1190, P(INK, 1, 5))
        a, b = ("#4a4e80", "#3a3e6c") if night else ("#e2d8c6", "#cfc3ad")                           # house wall
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, 396, 1196), P(shader=lin((-60, 0), (396, 0), [a, b])))
        for y in range(-140, 1190, 58):
            k.drawLine(-MX, y, 396, y, P("#2c3058" if night else "#b7aa92", .5, 3))
        rect(k, -MX, 1120, 396 + MX, 76, "#33375f" if night else "#a99c86")
        k.drawLine(-MX, 1120, 396, 1120, P(INK, 1, 4.6))
        k.drawLine(-MX, 1196, 396, 1196, P(INK, 1, 5))
        k.drawLine(396, -MY, 396, 1196, P(INK, 1, 6))
        r = skia.Rect.MakeLTRB(352, -MY, 380, 1130)                  # rain pipe
        k.drawRect(r, P("#6a70a4" if night else "#f0ebe0"))
        k.drawRect(r, P(INK, 1, 5))
        for y in (240, 700, 1040):
            rect(k, 344, y, 44, 16, "#565c90" if night else "#d8d0c0")
            k.drawRect(skia.Rect.MakeXYWH(344, y, 44, 16), P(INK, 1, 4))
        wn = arch(RX, RY, RW, RH)
        k.drawPath(wn, P(shader=lin((0, RY), (0, RY + RH), ["#131732", "#232a58", "#343d78"] if night else ["#7f8ea0", "#a5b1bd", "#c6ccd0"])))
        k.save()
        k.clipPath(wn, doAntiAlias=True)
        for sg in (0, 1):                                            # curtains inside
            x = RX + sg * RW
            q = poly([(x, RY), (x + (1 - 2 * sg) * 62, RY), (x + (1 - 2 * sg) * 40, RY + RH * .6), (x + (1 - 2 * sg) * 54, RY + RH), (x, RY + RH)])
            k.drawPath(q, P("#6a6fae" if night else "#d9cfe0", .8))
        k.restore()
        trim = "#6a70a4" if night else "#f5f1e8"
        k.drawPath(wn, P(INK, 1, 28))
        k.drawPath(wn, P(trim, 1, 18))
        rect(k, RX - 26, RY + RH, RW + 52, 24, trim)
        k.drawRect(skia.Rect.MakeXYWH(RX - 26, RY + RH, RW + 52, 24), P(INK, 1, 5))
        bars(k, RX, RY, RW, RH, 5, 11)
        for x, y, w in ((300, 1372, 150), (860, 1450, 190), (520, 1640, 260)):                        # puddles
            oval(k, x, y, w, w * .13, "#5a6aa8" if night else "#cfd8dc", .55 * basah)
            oval(k, x - w * .1, y - w * .02, w * .62, w * .05, "#8d9cd0" if night else "#ffffff", .45 * basah)

    f = kelip(t) * api_
    with cam(c, 540 + (cx - 540) * .5, 960 + (cy - 960) * .5, 1 + (z - 1) * .5):
        bg(c, ("s3_laman_jauh", night, blur), far, blur=blur)
    with cam(c, cx, cy, z):
        bg(c, ("s3_laman", night, blur), base, blur=blur)
        if lampu > .01:                                              # a lamp inside the room
            c.save()
            c.clipPath(arch(RX, RY, RW, RH), doAntiAlias=True)
            glow(c, RX + RW / 2, RY + RH * .6, 240, "#ffd98a", .8 * lampu)
            c.restore()
            bars(c, RX, RY, RW, RH, 5, 11)
        if f > .01:                                                  # firelight on walls, ground and glass
            glow(c, TGX, 1010, 760, FIRE, .62 * f)
            glow(c, TGX - 30, 1330, 430, "#ffb04a", .55 * f)
            c.save()
            c.clipPath(arch(RX, RY, RW, RH), doAntiAlias=True)
            glow(c, RX + RW * .7, RY + RH * .9, 220, "#ff9a3a", .95 * f)
            c.restore()
            for x, y, w in ((300, 1372, 150), (860, 1450, 190), (520, 1640, 260)):
                oval(c, lerp(x, TGX, .15), y, w * .42, w * .055, "#ffb85a", .75 * f)
            bars(c, RX, RY, RW, RH, 5, 11)


def tong_belakang(c, x=TGX, y=TGY, s=1.0, night=True, api_=0.0):
    """Back half of the old oil drum that serves as the rubbish bin: what is behind and inside. Then draw the contents, then tong_depan."""
    w, h = 92 * s, TGH * s
    soft_shadow(c, x, y + 2, 130 * s, 18 * s, .45)
    oval(c, x, y - h, w, 24 * s, "#0c0b14" if night else "#231f22")
    if api_ > 0:
        glow(c, x, y - h + 4 * s, 120 * s, FIRE, .9 * api_)
    c.drawOval(skia.Rect.MakeXYWH(x - w, y - h - 24 * s, 2 * w, 48 * s), P(INK, 1, 6 * s))


def tong_depan(c, t, x=TGX, y=TGY, s=1.0, night=True, api_=0.0):
    """Front of the drum: dents, rust, holes in which the fire is seen."""
    w, h = 92 * s, TGH * s
    q = skia.Path()
    q.moveTo(x - w, y - h)
    q.lineTo(x - w * .97, y - 14 * s)
    q.quadTo(x, y + 24 * s, x + w * .97, y - 14 * s)
    q.lineTo(x + w, y - h)
    q.quadTo(x, y - h + 48 * s, x - w, y - h)
    q.close()
    cols = ["#2b3352", "#4a5680", "#39436a", "#1f2540"] if night else ["#4f6678", "#86a0ae", "#6a8494", "#435a6b"]
    c.drawPath(q, P(shader=lin((x - w, 0), (x + w, 0), cols, [0, .3, .62, 1])))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    r = random.Random(9)
    for i in range(16):                                              # rust
        rx, ry = x + r.uniform(-w, w), y - h * r.choice((r.uniform(.0, .22), r.uniform(.72, 1), r.uniform(0, 1)))
        oval(c, rx, ry, r.uniform(8, 30) * s, r.uniform(5, 16) * s, "#7a4126" if night else "#a85a30", .62)
    for k in (.33, .66):                                             # two hoops
        for o, col, wd in ((0, INK, 12), (-1, "#6b78a6" if night else "#a7bcc8", 6)):
            c.drawPath(quad((x - w, y - h * k + o), (x, y - h * k + 44 * s + o), (x + w, y - h * k + o)), P(col, .9, wd * s))
    if api_ > 0:
        c.drawRect(skia.Rect.MakeLTRB(x - w, y - h, x + w, y), P(shader=lin((0, y - h), (0, y - h * .35), [C("#ff8a2a", .55 * api_), C("#ff8a2a", 0)])))
    c.restore()
    for i, (dx, dy, m) in enumerate(((-54, 60, 9), (-18, 46, 10), (22, 44, 10), (58, 58, 9), (-36, 104, 8), (4, 96, 8), (42, 102, 8))):
        px, py = x + dx * s, y - dy * s + 6 * s
        if api_ > 0:
            glow(c, px, py, 38 * s, FIRE, .7 * api_ * kelip(t, i))
        c.drawCircle(px, py, m * s, P(mixc("#0d0b12", "#ffc45a", min(1, api_ * 1.1))))
        c.drawCircle(px, py, m * s, P(INK, 1, 4 * s))
    c.drawPath(q, P(INK, 1, 6.5 * s))
    c.drawPath(quad((x - w, y - h), (x, y - h + 48 * s), (x + w, y - h)), P("#7d8ab6" if night else "#b9ccd6", 1, 7 * s))
    c.drawPath(quad((x - w, y - h + 5 * s), (x, y - h + 53 * s), (x + w, y - h + 5 * s)), P(INK, 1, 4 * s))


def guni(c, x, y, s=1.0, night=True):
    """A tied black rubbish bag."""
    soft_shadow(c, x, y + 2, 84 * s, 13 * s, .4)
    q = skia.Path()
    q.moveTo(x - 66 * s, y)
    q.cubicTo(x - 96 * s, y - 60 * s, x - 62 * s, y - 116 * s, x - 14 * s, y - 126 * s)
    q.lineTo(x - 26 * s, y - 158 * s)
    q.quadTo(x, y - 146 * s, x + 26 * s, y - 160 * s)
    q.lineTo(x + 14 * s, y - 126 * s)
    q.cubicTo(x + 64 * s, y - 112 * s, x + 94 * s, y - 56 * s, x + 64 * s, y)
    q.close()
    shape(c, q, "#23263c" if night else "#33353f", INK, 6 * s)
    c.drawLine(x - 17 * s, y - 128 * s, x + 17 * s, y - 128 * s, P("#c9a25c", 1, 6 * s))
    for a, b, d in (((-40, -90), (-54, -60), (-46, -26)), ((8, -108), (2, -70), (16, -40)), ((44, -84), (52, -56), (40, -30))):
        c.drawPath(quad((x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s), (x + d[0] * s, y + d[1] * s)), P("#6b7196" if night else "#7d808c", .8, 4 * s))


# ---- the drawing burns: first the father, then the grass; KITA, the mother and the girl are left
_AKHIR = [(-126, -161), (-40, -161), (22, -161), (66, -150), (96, -112), (80, -58), (90, 6), (72, 60), (84, 108), (44, 132), (8, 120), (-24, 134), (-48, 92), (-44, 34),
          (-54, -10), (-84, -40), (-126, -72)]
_TG = (-6, -50)


def _polar(pts, n=60):
    """Distance from _TG to the outline of a polygon in n directions."""
    out = []
    for i in range(n):
        a = -math.pi + 2 * math.pi * i / n
        dx, dy = math.cos(a), math.sin(a)
        best = 0
        for j, p0 in enumerate(pts):
            p1 = pts[(j + 1) % len(pts)]
            x1, y1, x2, y2 = p0[0] - _TG[0], p0[1] - _TG[1], p1[0] - _TG[0], p1[1] - _TG[1]
            den = dx * (y2 - y1) - dy * (x2 - x1)
            if abs(den) > 1e-9:
                u, v = (x1 * (y2 - y1) - y1 * (x2 - x1)) / den, (x1 * dy - y1 * dx) / den
                if u > 0 and -1e-6 <= v <= 1 + 1e-6:
                    best = max(best, u)
        out.append(best)
    return out


_R0 = _polar([(-125, -160), (125, -160), (125, 160), (-125, 160)])
_R1 = _polar(_AKHIR)


def tepi_bakar(k):
    """Outline of the sheet when the share k of the damage is done, and for every point: has the fire been there?"""
    pts, hot = [], []
    n = len(_R0)
    for i in range(n):
        a = -math.pi + 2 * math.pi * i / n
        far = (1 - math.cos(a - 2.15)) / 2                           # 0 at the lower left, where it starts
        w = clamp(k * 1.75 - far * .75)
        r = random.Random(i * 7 + 3)
        rough = 1 + (r.uniform(-.075, .045) if w > 0 and _R1[i] < .97 * _R0[i] else 0)
        d = lerp(_R0[i], _R1[i] * rough, w)
        pts.append((_TG[0] + math.cos(a) * d, _TG[1] + math.sin(a) * d))
        hot.append(w > .001 and _R1[i] < .97 * _R0[i])               # two old edges of the sheet stay as they were
    return pts, hot


def kita_hangus(c, x, y, s=1.0, ang=0.0, k=1.0, t=0.0, hot=1.0, a=1.0, ayah=1.0):
    """KITA on fire or after it. k 0..1: how much is gone (1 = the scrap that Shila finds). hot 0..1: the edge glows and small flames run along it."""
    pts, burnt = tepi_bakar(k)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = poly(pts)
    c.save()
    c.clipPath(q, doAntiAlias=True)
    kita(c, 0, 0, 1, 0, .85, a, ayah=ayah)
    if k > 0:
        n = len(pts)
        for wd, col, al, bl in ((46, "#b98a4a", .55, 9), (25, "#5a3018", .85, 5), (13, "#1d1416", 1, 2)):
            for i in range(n):
                if burnt[i] and burnt[(i + 1) % n]:
                    c.drawLine(*pts[i], *pts[(i + 1) % n], P(col, al * a, wd, blur=bl))
    c.restore()
    n = len(pts)
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]
        if burnt[i] and burnt[(i + 1) % n]:
            c.drawLine(*p0, *p1, P("#17110f", a, 5))
            if hot > 0:
                g = .55 + .45 * noise1(t * 6 + i * .7, i)
                c.drawLine(*p0, *p1, P(mixc("#ff5a1a", "#ffe08a", g), hot * g * a, 4))
                if i % 6 == 0:
                    glow(c, *p0, 34, FIRE, .55 * hot * g * a)
        else:
            c.drawLine(*p0, *p1, P("#8d8778", .8 * a, 3))
    if hot > 0:                                                      # small flames on the burning edge
        for i in range(0, n, 5):
            if burnt[i]:
                r = random.Random(i)
                nyala(c, pts[i][0], pts[i][1] + 5, 30 + 22 * r.random(), (46 + 50 * r.random()) * hot, t + i * .37, i, .95 * a, 2)
    c.restore()


def rangka(c, x, y, s=1.0, ang=0.0, op=1.0, kain=1.0, hot=0.0, t=0.0, abu=1.0):
    """What the fire leaves of the old umbrella: the sooty ribs and one rag with half of the yellow patch. Held and measured like umbrella().
    op 0 = closed. hot: embers in the rag."""
    UP, UU = 214, 158
    k = clamp(op)
    rx, ry = lerp(20, UU, k), lerp(150, 92, k)
    yb = -UP + (1 - k) * 60
    soot, lite = mixc("#8a5a33", "#1c191e", abu), mixc("#cfd3da", "#6d6a74", abu)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.drawLine(0, yb - ry * .98, 0, 26, P(INK, 1, 10))
    c.drawLine(0, yb - ry * .98, 0, 26, P(lite, 1, 4))
    hk = skia.Path()
    hk.moveTo(0, 8)
    hk.lineTo(0, 44)
    hk.cubicTo(0, 66, 30, 66, 29, 46)
    c.drawPath(hk, P(INK, 1, 17))
    c.drawPath(hk, P(soot, 1, 9))
    top = (0, yb - ry)
    ends = [(-rx, yb + 6), (-rx * .52, yb + 2), (0, yb + 4), (rx * .50, yb + 2), (rx, yb - 2)]
    bend = [(-rx * .90, yb - ry * .86), (-rx * .46, yb - ry * .78), (0, yb - ry * .5), (rx * .44, yb - ry * .78), (rx * .95, yb - ry * .80)]
    for i, (e, b) in enumerate(zip(ends, bend)):                     # five ribs, one of them bent
        if i == 0:
            e, b = (e[0] * .86, e[1] + 34 * k), (b[0] * 1.02, b[1])
        g = quad(top, b, e)
        c.drawPath(g, P(INK, 1, 9))
        c.drawPath(g, P(lite, 1, 3.6))
        c.drawCircle(*e, 5.4, P(INK))
        c.drawLine(0, yb - ry * .30, .5 * b[0] + .25 * e[0], .25 * top[1] + .5 * b[1] + .25 * e[1], P(INK, .9, 4))      # stretchers
    if kain > 0:                                                     # the rag between two ribs
        a0, a1 = ends[2], ends[3]
        g = skia.Path()
        g.moveTo(*top)
        g.quadTo(bend[2][0] - 2, yb - ry * .7, a0[0] - 3, yb - ry * .12)
        r = random.Random(5)
        N = 9
        for i in range(1, N + 1):                                    # torn, burnt lower edge
            u = i / N
            g.lineTo(lerp(a0[0], a1[0] * .97, u), yb - ry * lerp(.14, .20, u) + r.uniform(-15, 15) * (.4 + .6 * k))
        g.quadTo(bend[3][0] * .97, bend[3][1] + 4, *top)
        g.close()
        c.drawPath(g, P("#b8343b"))
        c.save()
        c.clipPath(g, doAntiAlias=True)
        c.translate(rx * .27, yb - ry * .46)
        c.rotate(16)
        c.scale(lerp(.45, 1, k), 1)
        c.drawRect(skia.Rect.MakeXYWH(-25, -22, 50, 44), P("#f0bd4c"))
        for d in (-12, 0, 12):
            c.drawLine(d, -22, d, 22, P("#d98a2c", .7, 5, "butt"))
            c.drawLine(-25, d, 25, d, P("#d98a2c", .55, 5, "butt"))
        st = P("#4b2a1e", 1, 3)
        for d in range(-20, 24, 10):
            c.drawLine(d, -26, d, -17, st)
            c.drawLine(d, 17, d, 26, st)
        for d in range(-14, 18, 10):
            c.drawLine(-30, d, -20, d, st)
            c.drawLine(20, d, 30, d, st)
        c.restore()
        c.save()
        c.clipPath(g, doAntiAlias=True)
        c.drawPath(g, P("#1d1416", .95, 13, blur=2.4))
        c.drawPath(g, P("#1d1416", .45, 34, blur=8))
        c.restore()
        c.drawPath(g, P("#17110f", 1, 5.4))
        if hot > 0:
            for i in range(7):
                u = i / 6
                arang(c, lerp(a0[0], a1[0], u), yb - ry * .16 + r.uniform(-8, 8), 3.6 * hot, t, i)
    c.restore()




def sinar(c, x, y, r, a, col="#ff9a3c"):
    """Inside a layer: firelight from (x, y) on whatever has been drawn in it."""
    if a > .01:
        c.drawRect(skia.Rect.MakeXYWH(-900, -900, W + 1800, H + 1800), P(shader=rad(x, y, r, [C(col, a), C(col, a * .5), C(col, 0)], [0, .45, 1]), blend=skia.BlendMode.kSrcATop))


def payung_api(c, t, x, y, s, ang, op, k):
    """The old umbrella burns away from its lower edge upwards (k 0..1); its ribs are left."""
    rangka(c, x, y, s, ang, op, kain=ss(k, .15, .4), hot=1, t=t, abu=ss(k, .1, .6))
    yb, ry = -214 + (1 - clamp(op)) * 60, lerp(150, 92, clamp(op))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if k < 1:
        line_ = [(-190 + 38 * i, lerp(yb + 26, yb - ry - 24, k) + 16 * noise1(t * 1.6 + i * .9, i) * (k > .02) - 22 * math.sin(i * 1.9) * (k > .02)) for i in range(11)]
        c.save()
        c.clipPath(poly([(-230, -700)] + [(-230, line_[0][1])] + line_ + [(230, line_[-1][1]), (230, -700)]), doAntiAlias=True)
        if op < .10:
            folded(c, 0, -98, 1, 180)
        else:
            umbrella(c, 0, 0, 1, 0, "old", op=op)
        c.restore()
        half = lerp(16, 158, clamp(op))
        for i, (px, py) in enumerate(line_):
            if k > .02 and abs(px) < half:
                nyala(c, px, py + 14, 46, 92 * (1 - .35 * k), t + i * .31, i, .92, 2)
    c.restore()


def bersama_api(c, t, api_=1.0, op=.62, k=.1, paper=None, ang=9, h=300, um=True, n=26):
    """The burning bin: drum, umbrella, fire, sparks."""
    asap(c, TGX + 10, TGY - TGH - 210, t, 1.1, .42 * api_, 7, 2, 640, 130, "#5b5f86")
    tong_belakang(c, api_=api_)
    nyala(c, TGX, TGY - TGH + 16, 172, h * api_, t, 2)
    if um:
        payung_api(c, t, TGX + 16, TGY - 130, 1.15, ang, op, k)
    if paper:
        paper(c)
    nyala(c, TGX - 12, TGY - TGH + 28, 164, h * .56 * api_, t + 3, 5, .93)
    percikan(c, t, TGX, TGY - TGH - 40, n, 160, 760, a=api_)
    tong_depan(c, t, api_=api_)
    glow(c, TGX, TGY - TGH - 80, 380, FIRE, .40 * api_ * kelip(t))


def dia_api(c, t, a, api_=1.0, gelap=tint(.34, .30, .42, sat=.8), x=None, y=None, **k):
    """Azli in the light of the fire: dark on the back, orange on the side of the flames."""
    with layer(c, cf=gelap):
        a.draw(c, t, shadow=.7, **k)
    j = a.j
    with layer(c, .92 * api_ * kelip(t, 3), cf=tint(1.0, .60, .34, sat=.9)):
        a.draw(c, t, shadow=0, **k)
        c.drawRect(skia.Rect.MakeXYWH(-900, -900, W + 1800, H + 1800),
                   P(shader=rad(x or TGX, y or (TGY - TGH - 40), 330, [C("#000000", 1), C("#000000", .78), C("#000000", 0)], [0, .4, 1]), blend=skia.BlendMode.kDstIn))
    return j


# ================================================================= the hook
def bakar(c, t, d, A):
    a = "n01"
    t1 = A.w(a, "satu-satunya") - .26                                # he burns - and in the silence after that word: what he burns
    if t < t1:                                                       # above, behind the bars, they sleep. Below he feeds the fire
        k = smooth(t / t1)
        cx, cy, z = lerp(540, 552, k), lerp(936, 952, k), lerp(1.12, 1.23, k)
        laman(c, cx, cy, z, t, True, .95)
        with cam(c, cx, cy, z):
            guni(c, 446, 1290, .82)
            b = dia(862, 1276).hands(-2, -1, F=(20, 104), B=(12, 116)).body(-2, -1, nod=.35)
            dia_api(c, t, b)
            bersama_api(c, t + 2, op=.66, k=lerp(.10, .34, k), h=330, paper=lambda q: kita_hangus(q, TGX - 44, TGY - TGH - 62, .52, -9, lerp(.10, .30, k), t))
        vignette(c, .55, "#0a0508")
        return
    u, D = t - t1, d - t1
    k = u / D
    laman(c, 620, 940, 2.4, t, True, .95, blur=9)
    full(c, "#1a0a08", .30)
    glow(c, 540, 1180, 1050, FIRE, .60 * kelip(t))
    z = lerp(1.0, 1.10, smooth(k))
    with cam(c, 540, 900, z):
        nyala(c, 540, 1900, 1220, 1240, t * .8, 3, .62, 6)
        burn = lerp(.16, .86, k)
        kita_hangus(c, 548 + 7 * math.sin(t * 1.3), 850, 2.40, -5 + 2.2 * math.sin(t * 1.1), burn, t)
        nyala(c, 480, 1960, 1260, 900, t * .9 + 4, 8, .95, 6)
        percikan(c, t, 540, 1500, 34, 900, 1500, 7, s=2.2)
    glow(c, 540, 1750, 900, "#ffb04a", .45 * kelip(t, 2))
    vignette(c, .56, "#0a0508")


# ================================================================= the night: he throws them away
def dalam_tong(c, t, hot=0.0):
    """Looking down into the drum: rim, dark inside, embers."""
    baked(c, "s3_lantai_laman", lambda q: laman(q, 300, 1560, 2.4, 0, True, 0), blur=7)
    c.drawCircle(540, 900, 566, P("#05060f", .45, blur=26))
    c.drawCircle(540, 900, 520, P("#3f4a72"))
    c.drawCircle(540, 900, 520, P(INK, 1, 13))
    c.drawPath(spline([(540 + 497 * math.cos(q), 900 + 497 * math.sin(q)) for q in [math.radians(v) for v in range(188, 300, 8)]]), P("#8d9ac8", .9, 13))
    c.drawCircle(540, 900, 470, P(shader=rad(540, 940, 470, ["#2c2436", "#17131f", "#0b0a12"])))
    c.drawCircle(540, 900, 470, P(INK, 1, 13))
    c.save()
    c.clipPath(skia.Path().addCircle(540, 900, 464), doAntiAlias=True)
    r = random.Random(3)
    for i in range(26):                                              # rubbish and ash
        x, y, w = 540 + r.uniform(-420, 420), 900 + r.uniform(-420, 420), r.uniform(24, 70)
        c.save()
        c.translate(x, y)
        c.rotate(r.uniform(0, 360))
        rect(c, -w, -w * .3, 2 * w, w * .6, r.choice(["#3a3144", "#2a2434", "#4a3a3c"]), .8, 8)
        c.restore()
        if hot > 0 and i % 2:
            arang(c, x, y, r.uniform(5, 13) * hot, t, i)
    c.restore()


def korek(c, x, y, ang, k, t):
    """A match held at (x, y): stick with a head; k = how high it burns."""
    a = math.radians(ang)
    x1, y1 = x + math.sin(a) * 176, y - math.cos(a) * 176
    c.drawLine(x, y, x1, y1, P(INK, 1, 24))
    c.drawLine(x, y, x1, y1, P("#e8cfa0", 1, 13))
    c.drawCircle(x1, y1, 16, P("#8f2a26" if k < .1 else "#2a1a18"))
    c.drawCircle(x1, y1, 16, P(INK, 1, 5))
    if k > .02:
        glow(c, x1, y1 - 40, 620 * k, "#ffb45a", .75 * kelip(t, 5))
        nyala(c, x1, y1 + 14, 62 * k ** .5, 200 * k, t, 4, 1, 2)
    return x1, y1


def tong(c, t, d, A):
    t1, t2 = 1.75, 3.0
    if t < t1:                                                       # the umbrella first, then the paper
        k = smooth(t / t1)
        cx, cy, z = lerp(612, 624, k), lerp(985, 996, k), lerp(1.42, 1.54, k)
        laman(c, cx, cy, z, t, True, 0)
        full(c, "#060a1c", .20)
        with cam(c, cx, cy, z):
            guni(c, 446, 1290, .82)
            t_u, t_p = .40, 1.00                                     # he opens his hand
            x0, y0, x1, y1 = TGX + 30, TGY - 206, TGX + 16, TGY - 130   # the umbrella: handle down in the bin
            hit = t_u + math.sqrt((y1 - y0) / 900)
            q_ = clamp((t - t_u) / (hit - t_u))
            tl = lerp(3, 9, q_) + 3.2 * math.sin((t - hit) * 26) * math.exp(-6 * max(0, t - hit)) * (t > hit)
            px, py = TGX + 66, TGY - TGH - 104
            tong_belakang(c)
            c.save()
            c.translate(lerp(x0, x1, q_), lerp(y0, y1, q_ * q_))
            c.rotate(tl)
            folded(c, 0, -98 * 1.15, 1.15, 180)
            c.restore()
            if t > t_p:                                              # it rocks down like a leaf
                q = prog(t, t_p, t1 + .10)
                kita(c, px - 60 * q + 34 * math.sin(q * 8), py + 118 * q ** 1.5, .36, 8 - 40 * q + 20 * math.sin(q * 8), .85)
            tong_depan(c, t)
            with layer(c, cf=tint(.44, .44, .62, sat=.82)):
                b = dia(764, 1276).hands(-2, -1, F=Wd(x0 + 14, y0 - 226), B=(30, 70)).hands(t_u + .06, t_u + .46, F=(26, 96)).hands(t_u + .02, t_p - .12, B=Wd(px, py)).hands(t_p + .05, t_p + .5, B=(12, 112)).body(-2, -1, nod=.45, lean=3)
                b.draw(c, t, held_b=(lambda q, j: kita(q, j.hB[0], j.hB[1], .36, 8, .85)) if t <= t_p else None)
        vignette(c, .62)
    elif t < t2:                                                     # they lie on each other in the dirt; the drawing smiles
        u, D = t - t1, t2 - t1
        with cam(c, 540, 900, lerp(1.06, 1.16, smooth(u / D))):
            dalam_tong(c, t)
            c.save()
            c.clipPath(skia.Path().addCircle(540, 900, 464), doAntiAlias=True)
            folded(c, 636, 1130, 2.7, 212)                           # the closed umbrella leans across
            fall = ease_out(prog(u, 0, .55), 2)
            ang = lerp(26, -9, fall) + 5 * math.sin(u * 7) * math.exp(-3.4 * u)
            c.drawRect(skia.Rect.MakeXYWH(216, 660, 490, 550), P("#000000", .35 * fall, blur=26))
            kita(c, lerp(560, 456, fall), lerp(620, 920, fall), lerp(2.35, 1.66, fall), ang, .85)
            c.restore()
        full(c, "#060a1c", .18)
        vignette(c, .66)
    else:                                                            # one match
        u, D = t - t2, d - t2
        baked(c, "s3_laman_kabur", lambda q: laman(q, 700, 900, 2.2, 0, True, 0), blur=12)
        full(c, "#060a1c", .34)
        strike = ss(u, .22, .46)
        on = back_out(prog(u, .42, .72), 1.6)
        drop = max(0, u - 1.16)
        glow(c, 560, 760, 900, "#ff9a3c", .40 * on)
        bx, by = 420, 1010
        hx, hy = lerp(300, 700, strike) - 60 * ss(u, .5, .95), lerp(1010, 880, strike) + 10 * ss(u, .5, .95)
        ang = lerp(34, -14, ss(u, .35, .9))
        with layer(c, cf=tint(lerp(.55, 1.0, on), lerp(.55, .86, on), lerp(.75, .72, on))):
            c.save()                                                 # match box in his other hand
            c.translate(bx, by)
            c.rotate(-14)
            r_ = skia.Rect.MakeXYWH(-160, -84, 330, 176)
            c.drawRoundRect(r_, 12, 12, P("#d8b24a"))
            rect(c, -160, -84, 330, 44, "#7a3b2c")
            c.drawRoundRect(r_, 12, 12, P(INK, 1, 11))
            c.drawLine(-160, -40, 170, -40, P(INK, 1, 8))
            c.drawCircle(6, 26, 42, P("#b8343b"))
            c.drawCircle(6, 26, 42, P(INK, 1, 7))
            c.restore()
            big_hand(c, (-120, 1700), (bx - 120, by + 104), 92, ("#3b3f52", .60))
        if drop <= 0:
            korek(c, hx, hy, ang, on, t)
        else:                                                        # he lets it fall
            korek(c, hx + 30 * drop, hy + 2600 * drop * drop, ang - 260 * drop, max(.5, on - drop), t)
        with layer(c, cf=tint(lerp(.55, 1.0, on), lerp(.55, .86, on), lerp(.75, .72, on))):
            big_hand(c, (1220, 1620), (hx + 14, hy + 18), 92, ("#3b3f52", .60))
        flash(c, bump(u, D - .16, D, D + 1, D + 2) * .55, "#ff9a3c")
        vignette(c, .62, "#0a0508")


# ================================================================= the night: "I am your husband now"
def api_muka(c, t, a, talk, cx, cy, z, h=330, e=None, s=1.0):
    """His face over the flames."""
    laman(c, cx, cy, z, t, True, .85, blur=9)
    full(c, "#0a0710", .30)
    with cam(c, cx, cy, z):
        with layer(c, cf=tint(.40, .34, .44, sat=.8)):
            a.draw(c, t, talk, shadow=0)
        fx, fy = a.j.head[0] - 60, a.j.head[1] + 190
        with layer(c, .95 * kelip(t, 3), cf=tint(1.0, .66, .40, sat=.95)):
            a.draw(c, t, talk, shadow=0)
            c.drawRect(skia.Rect.MakeXYWH(-900, -900, W + 1800, H + 1800), P(shader=rad(fx, fy, 300, [C("#000000", 1), C("#000000", .85), C("#000000", 0)], [0, .5, 1]), blend=skia.BlendMode.kDstIn))


def api(c, t, d, A):
    a = "b01"
    tm = A.w(a, "Mira")
    x = 860
    cx, cy, z = face_push(t, d, x - 14, SB, (3.05, 3.50), y=770, seed=221)
    e = ekf(t, (0, ex(eye=.80, lid=-.35, mc=-.30, mw=.28, ba=-.8, ly=.75, lx=.4, blush=0)), (tm - .35, ex(eye=.86, lid=-.42, mc=-.38, mw=.30, ba=-.95, ly=-.55, lx=.7, blush=0)))
    b = dia(x, GY, e=e).hands(-2, -1, F=(14, 118), B=(10, 118)).body(-2, -1, nod=.55, lean=2).body(tm - .45, tm + .05, nod=-.25)
    api_muka(c, t, b, A.talk(a, t), cx, cy, z)
    nyala(c, 420, 2060, 1500, 760, t * .85, 3, .95, 7)
    percikan(c, t, 480, 1700, 34, 1000, 1500, 9, s=2.0)
    glow(c, 480, 1900, 900, "#ffb04a", .50 * kelip(t, 2))
    vignette(c, .60, "#0a0508")


def hangus(c, t, d, A):
    a = "b02"
    t1 = A.w(a, "dalam") - .40
    if t < t1:                                                       # the father in the drawing burns first
        k = t / t1
        with cam(c, 540 + 6 * math.sin(t * .8), lerp(930, 870, smooth(k)), lerp(1.10, 1.34, smooth(k))):
            dalam_tong(c, t, 1)
            c.save()
            c.clipPath(skia.Path().addCircle(540, 900, 464), doAntiAlias=True)
            glow(c, 540, 950, 620, FIRE, .60 * kelip(t))
            folded(c, 636, 1130, 2.7, 212)
            for i, (x, y, w, h) in enumerate(((800, 700, 150, 230), (770, 900, 190, 300), (720, 1150, 220, 290), (300, 1260, 240, 230))):
                nyala(c, x, y + 60, w, h, t + i, i, .92, 3)
            kita_hangus(c, 456, 920, 1.66, -9 + 3 * k, lerp(.05, .80, k), t)
            nyala(c, 420, 1420, 700, 330, t + 2, 6, .92, 5)
            c.restore()
            percikan(c, t, 540, 1100, 26, 600, 900, 11, s=1.8)
        vignette(c, .62, "#0a0508")
        return
    u, D = t - t1, d - t1                                            # he turns his back on it
    k = smooth(u / D)
    cx, cy, z = lerp(640, 600, k), lerp(976, 966, k), lerp(1.42, 1.30, k)
    te = A.e(a) - t1
    laman(c, cx, cy, z, t, True, .95)
    with cam(c, cx, cy, z):
        guni(c, 446, 1290, .82)
        b = dia(812, 1276).hands(-2, -1, F=(20, 104), B=(12, 116)).body(-2, -1, nod=.3).walk(te + .28, te + 2.6, 1150)
        dia_api(c, u, b, talk=A.talk(a, t))
        bersama_api(c, t, op=lerp(.05, .92, back_out(prog(u, te - .1, te + .7), 1.4)), k=lerp(.28, .80, smooth(prog(u, .2, D))), h=lerp(330, 280, k), n=34)
    vignette(c, .58, "#0a0508")


def cahaya(c, t, d, A):
    """Orange light moves over the ceiling and over two sleeping faces. Nobody wakes."""
    t1 = 2.45
    if t < t1:
        k = smooth(t / t1)
        cx, cy, z = lerp(300, 372, k), lerp(760, 900, k), lerp(1.42, 1.50, k)
        bilik(c, cx, cy, z, t, fire=.9 * kelip(t))
        with cam(c, cx, cy, z):
            f = kelip(t)
            c.save()                                                 # sparks drift past the glass
            c.clipPath(arch(BX, BY, BW, BH), doAntiAlias=True)
            asap(c, BX + 90, BY + BH + 40, t, .9, .5, 6, 3, 460, 40, "#8a6a68")
            percikan(c, t, BX + 110, BY + BH + 20, 16, 160, 430, 5)
            c.restore()
            bars(c, BX, BY, BW, BH, 5, 11)
            for i in range(5):                                       # shadows of the bars, thrown up on wall and ceiling
                x = BX + BW + 60 + i * 74
                c.drawPath(poly([(x, 262), (x + 40, 262), (x - 60 + 8 * f, 800), (x - 84 + 8 * f, 800)]), P(shader=lin((0, 262), (0, 800), [C("#ff9a4a", .30 * f), C("#ff9a4a", 0)]), blend=ADD))
            katil(c, um=None)
            tidur(c, t, ex(happy=-1.2, mc=-.05, mw=.17, ba=.55, blush=.3), ex(happy=-1.2, mc=-.3, mw=.16, ba=.9, blush=.35), paper=0)
            glow(c, 190, 1050, 460, FIRE, .34 * f)
        vignette(c, .62)
        return
    u, D = t - t1, d - t1                                            # her hand closes on nothing
    lipit(c, t)
    full(c, "#0a1030", .42)
    f = kelip(t, 2)
    glow(c, 120, 500, 1100, FIRE, .46 * f)
    with cam(c, 540, 960, lerp(1.0, 1.10, smooth(u / D))):
        for i in range(4):
            x = 120 + i * 230
            c.drawPath(poly([(x, -80), (x + 120, -80), (x + 520, 2000), (x + 330, 2000)]), P("#0a0d24", .26, blur=8))
        g = ss(u, .55, 1.15)
        hx, hy = 520 - 34 * g, 1040 + 26 * g + 5 * math.sin(t * 1.9)
        c.save()                                                     # the print of the sheet that lay here
        c.translate(500, 900)
        c.rotate(-7)
        c.drawRoundRect(skia.Rect.MakeXYWH(-268, -340, 536, 690), 16, 16, P("#20254f", .30, blur=16))
        c.drawRoundRect(skia.Rect.MakeXYWH(-262, -334, 524, 678), 14, 14, P("#c3c8f6", .22, 6, blur=3))
        c.restore()
        soft_shadow(c, hx + 8, hy + 42, 96, 26, .45)
        big_hand(c, (-60, 1880), (hx, hy), 60 - 5 * g, ("#ffcf3f", .46))
    vignette(c, .64)


# ================================================================= the garden from the side: from the house (left) to the big gate (right)
REL = 940                                                            # the iron rail of the gate on the ground: the line between his place and the world
G0, G1 = -1500, 2300


def lebar(c, key, fn, x0, x1, y0=-160, y1=2060, blur=0):
    """Like bg(), for a wide strip of the world."""
    def f(k):
        k.translate(-x0, -y0)
        fn(k)
    baked(c, key, f, x0, y0, x1 - x0, y1 - y0, blur=blur)


def daun(k, seed, x0, x1, cols, y=1262, n=40, s=1.0):
    """Tufts of grass along a line."""
    for i in range(n):
        r = random.Random(seed * 77 + i)
        x = r.uniform(x0, x1)
        for j in range(4):
            dx = r.uniform(-14, 14) * s
            k.drawPath(quad((x + j * 7 * s, y), (x + j * 7 * s + dx * .4, y - 16 * s), (x + j * 7 * s + dx, y - r.uniform(20, 38) * s)), P(r.choice(cols), 1, 5 * s))


def taman(c, cx, cy, z, t, buka=1.0, depan=True, blur=0, sorong=True, langit=0.0):
    """Side view of the garden with five depths. buka: the leaf of the gate, 0 shut .. 1 open. langit 0..1: darker, rain is coming.
    Everything in front of the walkers is drawn by taman_depan()."""
    key = blur

    def far(k):
        sky(k, ["#a9c0d2", "#cfdce0", "#f3ead4"], [0, .6, 1], y1=1150)
        glow(k, 1080, 760, 900, "#fff0c0", .26)
        for i in range(8):
            r = random.Random(60 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(60, 640), r.uniform(1, 2), "#eef1ef", .9)

    def hill(k):
        for h, hh, col, sd in ((980, 90, "#a9c3b4", 4), (1050, 70, "#8fb39a", 9)):
            pts = [(-900, 1500)] + [(-900 + i * 120, h - hh * (.5 + .5 * math.sin(i * 1.3 + sd)) - 18 * math.sin(i * 2.9)) for i in range(26)] + [(2200, 1500)]
            k.drawPath(poly(pts), P(col))
        for i in range(12):
            r = random.Random(200 + i)
            palm(k, -760 + i * 250 + r.uniform(-60, 60), 1130, r.uniform(260, 430), "#86ab8c", "#8d8a76", r.uniform(-30, 40), i)

    def mid(k):                                                      # wall of the garden, hedge, his palms
        for i in range(7):
            r = random.Random(500 + i)
            palm(k, -1300 + i * 330 + r.uniform(-50, 50), 1130, r.uniform(430, 640), "#6f9f72", "#8a765c", r.uniform(-40, 40), i + 3)
        k.drawRect(skia.Rect.MakeLTRB(G0, 900, REL - 40, 1190), P(shader=lin((0, 900), (0, 1190), ["#d8cdb8", "#b9ac95"])))
        for j in range(4):
            for i in range(26):
                x = G0 + i * 98 + (j % 2) * 49
                if x + 98 < REL - 30:
                    k.drawRect(skia.Rect.MakeXYWH(x, 940 + j * 60, 98, 60), P("#a3977f", .5, 3))
        k.drawRect(skia.Rect.MakeLTRB(G0, 880, REL - 40, 916), P("#e9e0cd"))
        k.drawRect(skia.Rect.MakeLTRB(G0, 880, REL - 40, 916), P(INK, 1, 5))
        for i in range(26):
            r = random.Random(700 + i)
            x = G0 + 40 + i * 96
            if x < REL - 200:
                bush(k, x, 1206, r.uniform(1.0, 1.5), r.choice(["#5f9a5e", "#6ba868", "#548e56"]), i + 31)

    def ground(k):
        k.drawRect(skia.Rect.MakeLTRB(G0, 1190, REL, 2060), P(shader=lin((0, 1190), (0, 2060), ["#8cb673", "#6f9d5a", "#557f45"], [0, .25, 1])))
        k.drawRect(skia.Rect.MakeLTRB(REL, 1190, G1, 2060), P(shader=lin((0, 1190), (0, 2060), ["#b9bcc0", "#8f949b", "#6a7078"], [0, .3, 1])))
        k.drawPath(poly([(G0, 1232), (REL, 1232), (REL + 40, 1480), (G0, 1480)]), P(shader=lin((0, 1232), (0, 1480), ["#ece2cd", "#cdbfa4"])))       # the paved way
        for i in range(30):
            x = G0 + i * 118
            if x < REL - 20:
                k.drawPath(poly([(x, 1232), (x + 40 * (x - 0) / 3000 + 24, 1480)], False), P("#a89a7f", .75, 5))
        for y in (1232, 1318, 1480):
            k.drawLine(G0, y, REL + (y - 1232) * .16, y, P("#a89a7f", .9, 5))
        k.drawLine(G0, 1190, G1, 1190, P(INK, .8, 4))
        for i in range(16):                                          # road outside: marks
            k.drawPath(poly([(REL + 130 + i * 240, 1560), (REL + 270 + i * 240, 1560), (REL + 290 + i * 240, 1586), (REL + 140 + i * 240, 1586)]), P("#f3f0e4", .85))
        k.drawRect(skia.Rect.MakeLTRB(REL + 30, 1190, G1, 1246), P("#cfd0cb"))
        k.drawLine(REL + 30, 1246, G1, 1246, P("#7d828a", 1, 5))
        for x, y, w in ((-900, 1360, 120), (-300, 1400, 150), (300, 1350, 110), (1240, 1420, 200), (640, 1640, 200), (1500, 1330, 120)):      # what is left of the rain
            oval(k, x, y, w, w * .11, "#dfeaf0", .75)
            oval(k, x - w * .1, y - 2, w * .6, w * .045, "#ffffff", .8)

    with cam(c, cx, cy, z, par=.12):
        bg(c, ("s3_tm_langit", key), far, blur=blur)
    with cam(c, cx, cy, z, par=.35):
        lebar(c, ("s3_tm_bukit", key), hill, -760, 2000, 500, 1500, blur=blur)
    with cam(c, cx, cy, z, par=.86):
        lebar(c, ("s3_tm_tembok", key), mid, G0, REL + 420, 160, 1300, blur=blur)
    with cam(c, cx, cy, z):
        lebar(c, ("s3_tm_tanah", key), ground, G0, G1, 1180, 2060, blur=blur)
        pagar(c, t, buka, blur, key, sorong)
    if langit > 0:
        full(c, "#2a3a52", .30 * langit)


def pagar(c, t, buka, blur, key, sorong):
    """The big gate seen from the side: far pillar, one leaf folded back along the path, the rail in the ground, the gardener's barrow."""
    def rel(k):
        q = poly([(REL - 12, 1190), (REL + 14, 1190), (REL + 62, 1500), (REL + 14, 1500)])
        k.drawPath(q, P("#59606e"))
        k.drawPath(q, P(INK, 1, 6))
        k.drawPath(poly([(REL + 1, 1192), (REL + 36, 1498)], False), P("#c4ccd8", 1, 7))
        for i in range(6):
            y = 1214 + i * 52
            x = REL + (y - 1190) * .155
            k.drawCircle(x + 14, y, 4, P(INK, .8))

    def tiang(k):                                                    # far pillar with its lamp
        x = REL - 6
        k.drawRect(skia.Rect.MakeXYWH(x - 46, 700, 92, 496), P(shader=lin((x - 46, 0), (x + 46, 0), ["#f1e8d6", "#d7cab2", "#b8aa90"])))
        for j in range(5):
            k.drawLine(x - 46, 790 + j * 84, x + 46, 790 + j * 84, P("#a3977f", .7, 4))
        k.drawRect(skia.Rect.MakeXYWH(x - 46, 700, 92, 496), P(INK, 1, 6))
        rect(k, x - 62, 668, 124, 36, "#f5eddc")
        k.drawRect(skia.Rect.MakeXYWH(x - 62, 668, 124, 36), P(INK, 1, 6))
        k.drawCircle(x, 638, 32, P("#fff2c8"))
        k.drawCircle(x, 638, 32, P(INK, 1, 6))

    def daun_(k):                                                    # the iron leaf
        w = 330
        for i in range(8):
            x = 14 + i * (w - 28) / 7
            top = -470 - 60 * math.sin(math.pi * .5 * (1 - i / 7))
            k.drawLine(x, -8, x, top, P("#1b1c26", 1, 13))
            k.drawLine(x - 3, -8, x - 3, top, P("#5a5f78", .8, 3))
            for col, wd in (("#d9ac45", None), (INK, 4)):
                k.drawPath(poly([(x - 12, top + 2), (x, top - 36), (x + 12, top + 2)]), P(col, 1, wd))
        for yy in (-26, -240, -430):
            k.drawLine(4, yy, w - 4, yy, P("#1b1c26", 1, 15))
        for i in range(7):
            k.drawCircle(14 + (i + .5) * (w - 28) / 7, -336, 16, P("#1b1c26", 1, 7))
    q_ = dict(blur=blur)
    lebar(c, ("s3_rel", key), rel, REL - 60, REL + 120, 1170, 1520, **q_)
    c.save()                                                         # folded back to the left of the pillar
    c.translate(REL - 50, 1196)
    c.scale(-lerp(.10, 1, buka), 1)
    lebar(c, ("s3_daun", key), daun_, -20, 360, -600, 30, **q_)
    c.restore()
    lebar(c, ("s3_tiang", key), tiang, REL - 90, REL + 80, 590, 1210, **q_)


def taman_depan(c, cx, cy, z, t):
    """What passes between us and the walkers: leaves out of focus."""
    def near(k):
        for i in range(7):
            r = random.Random(900 + i)
            x = -1500 + i * 520 + r.uniform(-90, 90)
            for j in range(9):
                a = -math.pi / 2 + (j - 4) * .30 + r.uniform(-.1, .1)
                ln = r.uniform(230, 380)
                tip = (x + math.cos(a) * ln, 1960 + math.sin(a) * ln)
                k.drawPath(quad((x, 1990), (x + math.cos(a) * ln * .5 - 40 * math.sin(a), 1960 + math.sin(a) * ln * .62), tip), P("#3f6f45", .95, 44))
    with cam(c, cx, cy, z, par=1.45):
        lebar(c, "s3_tm_depan", near, -1700, 2300, 1480, 2080, blur=9)


def sorong_(c, x, y, s=1.0, f=1):
    """The gardener's wheelbarrow with cut grass, the wheel in front (f = direction)."""
    c.save()
    c.translate(x, y)
    c.scale(f * s, s)
    soft_shadow(c, 0, 2, 120, 12, .35)
    c.drawLine(-150, -92, 60, -40, P(INK, 1, 17))
    c.drawLine(-150, -92, 60, -40, P("#8a5a33", 1, 9))
    c.drawLine(-60, -66, -74, 0, P(INK, 1, 13))
    for i in range(16):
        r = random.Random(i)
        a = r.uniform(-1.1, 1.1)
        c.drawPath(quad((r.uniform(-50, 60), -104), (r.uniform(-60, 60), -150), (r.uniform(-86, 86), -128 - 42 * math.cos(a) - r.uniform(0, 20))), P(r.choice(["#6ba868", "#8cc070", "#548e56"]), 1, 11))
    q = poly([(-92, -124), (104, -124), (62, -46), (-46, -46)])
    shape(c, q, "#4f8a8b", INK, 7)
    c.drawLine(-84, -112, 96, -112, P("#8cc0bf", 1, 6))
    c.drawCircle(78, -32, 33, P("#33353f"))
    c.drawCircle(78, -32, 33, P(INK, 1, 7))
    c.drawCircle(78, -32, 13, P("#b9bfc8"))
    c.drawCircle(78, -32, 13, P(INK, 1, 5))
    c.restore()


TANGAN = (-54, 94)                                                   # where Mira's far hand meets the child's


class Dua:
    """Mira in front, Shila behind her, hand in hand; Mira carries their only bag, Shila her school bag. They run (or walk) to x between t0 and t1
    and stand there. draw() draws the pair; m and g are the two Actors, for faces and postures."""

    def __init__(self, x, y=GY, gap=92, f=1, em=FEAR, eg=FEAR, bag=True, school=True, luka=1.0):
        self.m = Actor(M, x, f=f, y=y, e=em).hands(-60, -59, B=TANGAN)
        self.g = Actor(S, x - f * gap, f=f, y=y + 14, e=eg)
        self.f, self.gap, self.bag, self.school, self.luka = f, gap, bag, school, luka
        self.pegang = [(-60, -59, 1.0)]                              # when they hold hands
        if bag:
            self.m.hands(-60, -59, F=(22, 116)).hold("F", lambda k, x, y: beg(k, x, y - 4, .84))
        self.g.hands(-60, -59, F=lambda t: Wd(*self.m.j.hB))

    def lari(self, t0, t1, x, lean=12, swing=30):
        self.m.walk(t0, t1, x, swing=swing).body(t0 - .1, t0 + .25, lean=lean).body(t1 - .30, t1 + .12, lean=0)
        self.g.walk(t0 + .02, t1 + .02, x - self.f * self.gap, swing=swing).body(t0 - .1, t0 + .25, lean=lean).body(t1 - .28, t1 + .14, lean=0)
        return self

    def draw(self, c, t, tm=0.0, tg=0.0, **k):
        self.m.draw(c, t, tm, **mira(self.luka, **k))

        def pack(q, j):                                              # the school bag on her back
            q.save()
            q.translate(j.sh[0] - self.f * 25, j.sh[1] - 2)
            q.rotate(self.f * 7)
            beg_sekolah(q, 0, 0, .56)
            q.restore()
        self.g.draw(c, t, tg, under=pack if self.school else None)
        return self


# ================================================================= the hook, second half
def terhenti(c, t, d, A):
    a = "n02"
    t1, tb = A.w(a, "Tapi") - .14, A.w(a, "aku", n=2)
    if t < t1:                                                       # she runs
        x0, v = -620, 345
        p = Dua(x0 - v).lari(-1.0, 9.0, x0 + 9 * v)
        x = x0 + v * t
        cx, cy, z = x + lerp(60, 96, smooth(t / t1)), 968 + 5 * math.sin(t * 13), lerp(1.36, 1.50, smooth(t / t1))
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            p.draw(c, t)
        taman_depan(c, cx, cy, z, t)
        vignette(c, .42)
        return
    t2 = tb - .12
    ts = max(.9, A.w(a, "bebas") - t1 - .05)
    p = Dua(REL - 372, gap=100).lari(-.30, ts, REL - 52)
    u, D = t - t1, d - t1
    if t < t2:                                                       # one shoe before the rail
        z = lerp(4.7, 5.3, smooth(u / (t2 - t1)))
        cx, cy = lerp(REL - 72, REL - 56, smooth(u / (t2 - t1))), 1243
        taman(c, cx, cy, z, t, blur=0)
        with cam(c, cx, cy, z):
            p.draw(c, u)
            for i in range(11):                                      # drops where the shoe stops
                r = random.Random(i + 5)
                k = prog(u, ts - .06, ts + .4 + .2 * r.random())
                if 0 < k < 1:
                    c.drawCircle(REL - 14 + r.uniform(-10, 34) * k, 1262 - 34 * r.uniform(.4, 1) * math.sin(math.pi * k), 2.6 * (1 - .5 * k), P("#e8f3f8", .95))
        vignette(c, .52)
        return
    v, D = t - t2, d - t2                                            # she looks at the road, and cannot
    k = smooth(v / D)
    z = lerp(2.05, 2.30, k)
    cx, cy = lerp(REL - 74, REL - 66, k), lerp(985, 955, k)
    taman(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        p.m.feel(ts + .1, ex(eye=1.15, by=.45, ba=.75, mc=-.2, mo=.20, mw=.22, well=.7, blush=.3)).feel(tb - t1 + .35, ex(eye=.95, by=.2, ba=.95, mc=-.45, mw=.24, well=1, tear=.6, blush=.3, ly=.4)).body(tb - t1 + .3, tb - t1 + 1.0, nod=.4)
        p.g.body(tb - t1 + .1, tb - t1 + .6, nod=-.55, tilt=5)
        p.draw(c, u)
    vignette(c, .46)


# ================================================================= title
def title(c, t, d, A):
    """From the street: the gate stands open, two people stand on the line and do not cross it."""
    k = smooth(t / d)
    z, cy = lerp(1.00, 1.10, k), lerp(1420, 1412, k)
    before.halaman(c, 540, cy, z, t, "rain", 0, rainy=0)
    with cam(c, 540, cy, z, par=1.06):
        c.drawRect(skia.Rect.MakeLTRB(-300, 1452, W + 300, H + 700), P(shader=lin((0, 1452), (0, 1900), ["#4a5568", "#1a2130"])))
        c.drawPath(poly([(190, 1440), (890, 1440), (906, 1466), (174, 1466)]), P("#6b7484"))
        c.drawPath(poly([(190, 1440), (890, 1440), (906, 1466), (174, 1466)]), P(INK, 1, 5))
        c.drawLine(186, 1452, 896, 1452, P("#b9c4d4", 1, 6))
        glow(c, 540, 1240, 420, "#dfe8f5", .30)
        before.gate(c, .13, 1452, 1.04)
        with layer(c, cf=tint(.20, .20, .28, sat=.8)):
            m = pose(x=520, y=1444, s=.98, f=1, turn=.12, nod=.3, aF=(16, 118), aB=(46, 98))
            g = pose(x=616, y=1450, s=.66, f=-1, turn=-.2, nod=-.4, aB=(14, 118))
            j = solve(m, LOOKS[M].get("headk", 1))
            g["aF"] = Wd(*j.hB)
            person(c, M, m, NEUTRAL, t, 1)
            person(c, S, g, NEUTRAL, t, 3)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=lin((0, 940), (0, 1300), [C("#0a0f20", 0), C("#0a0f20", .90)])))
    title_words(c, t, ["SATU", "PAYUNG 3"], "Selangkah lagi", y=1320, t0=.10)
    vignette(c, .50)


# ================================================================= what happened before
def nama(c, s, x, y, k, col="#ffffff"):
    """A name on a small card under a person, k = 0..1 pops in. (x, y) = the middle of the card."""
    if k <= .01:
        return
    q = back_out(k, 1.5)
    f = font("Fredoka-SemiBold", 40)
    w = f.measureText(s) / 2 + 24
    c.save()
    c.translate(x, y)
    c.scale(q, q)
    r = skia.Rect.MakeLTRB(-w, -29, w, 27)
    c.drawRoundRect(skia.Rect.MakeLTRB(-w, -23, w, 34), 18, 18, P("#000000", .30, blur=5))
    c.drawRoundRect(r, 18, 18, P("#fffaf0", min(1, k * 2)))
    c.drawRoundRect(r, 18, 18, P(INK, min(1, k * 2), 4.6))
    text(c, s, 0, 14, f, "#2b2440", min(1, k * 2))
    c.restore()


def dulu(c, t, d, A):
    a = "n03"

    def scene(k):
        before.janji(k, t, d, Then(anak=A.w(a, "anak"), berteduh=A.w(a, "berteduh")))
    memory(c, scene)
    cx, cy, z = push(t, d, (556, 540), (1.40, 1.62), feet=(1322, 1316), shake=.5, seed=41)
    with cam(c, cx, cy, z):
        for s, word, x in (("MIRA", "Mira", 700), ("AZLI", "Azli", 372), ("SHILA", "Shila", 562)):
            t0 = A.w(a, word)
            nama(c, s, x, 1196 if s != "SHILA" else 1236, prog(t, t0, t0 + .36) * (1 - ss(t, d - .3, d - .05)))
    label(c, "SEBELUM INI", t, .15, 2.6, 210)


def kurung(c, t, d, A):
    a = "n04"
    tc, th = A.w(a, "Dan") - .14, A.w(a, "pukul")
    if t < tc:
        memory(c, lambda k: before.luar_pintu(k, t + .3, tc + .3, ss(t, A.w(a, "luar") - .2, A.w(a, "luar") + .5)))
        return
    u = t - tc
    hit = th - tc
    v = .84 * clamp(u / hit) if u < hit else .84 + (u - hit)         # the shadow moves on the word; then only the glass is seen
    memory(c, lambda k: before.pukul(k, v, 9.0, A))


def rindu(c, t, d, A):
    memory(c, lambda k: before.bawah_payung(k, t, d, A, "a01", A.e("a01")))


# ================================================================= morning: the place above the bed is empty
def cahaya_pagi(c, t, a=.5):
    """Morning light through the bars, on the bed."""
    di_katil(c, t, "#fff0c4", a, -1, 5, w=42, slant=150, gap=74)


def duduk_katil(c, t, um=0.0, ug=0.0, em=TIDUR, eg=TIDUR, tm=0.0, tg=0.0, mm=None, gg=None, mF=None, mB=None, gF=None, gB=None, over=None):
    """Both in bed in the morning; um / ug 0..1: Mira / Shila sits up. Hands are points of the scene."""
    look = "girl_school"
    br = 2.2 * math.sin(t * 1.7)
    pm = pose(**dict(dict(x=TX - 10 * um, y=TY - br * .4 - 104 * um, s=LOOKS[M]["size"], f=1, turn=.20, tilt=lerp(9, 1, um), nod=lerp(.30, 0, um)), **(mm or {})))
    pg = pose(**dict(dict(x=SX_ + 14 * ug, y=SY_ - 2.2 * math.sin(t * 2.2 + 1.2) * .4 - 64 * ug, s=SK, f=-1, turn=-.22, tilt=lerp(-13, 0, ug), nod=lerp(.22, 0, ug)), **(gg or {})))
    open_ = .10 * max(um, ug)
    y0 = 1096 + 96 * open_
    pm["aF"], pm["aB"] = Wd(*(mF or (TX - 46, lerp(1110, 1036, um)))), Wd(*(mB or (lerp(SX_ - 30, TX + 58, um), lerp(1076, 1034, um))))
    pg["aF"], pg["aB"] = Wd(*(gF or (lerp(506, 486, ug), lerp(1122, 1062, ug)))), Wd(*(gB or (SX_ - 34 + 88 * ug, lerp(1120, 1062, ug))))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, 1262))
    jm = person(c, M, pm, em, t, LOOKS[M]["seed"], tm, over=lebam)
    jg = person(c, look, pg, eg, t, LOOKS[look]["seed"], tg)
    c.restore()
    selimut(c, t, False, open_)
    if ug < .5:
        lengan_atas(c, jg, look, "F", .35)
    if um < .5 or mB:
        lengan_atas(c, jm, M, "B", .9 if um < .5 else .35)
    if over:
        over(c, jm, jg)
    return jm, jg


def kosong(c, t, d, A):
    a = "a04"
    s_, tp, tl = A.s(a), A.w(a, "payung"), A.w(a, "Lukisan")
    k = smooth(t / d)
    dx, dy = drift(t, .6, 231)
    cx, cy, z = lerp(452, 478, k) + dx, lerp(905, 968, k) + dy, lerp(1.42, 1.86, k)
    bilik(c, cx, cy, z, t, False)
    with cam(c, cx, cy, z):
        katil(c, False, um=None)
        cahaya_pagi(c, t, .30)
        ug, um = ss(t, .55, 1.15), ss(t, s_ + .55, s_ + 1.25)
        up = bump(t, tp - .45, tp - .05, tl - .35, tl + .05)          # she looks up: there was a roof
        cari = bump(t, tl - .20, tl + .15, A.e(a), A.e(a) + .4)      # and her hand looks for the paper
        eg = ekf(t, (0, TIDUR), (.30, ex(eye=.55, lid=.4, ba=.3, mc=-.05, mw=.16, blush=.4)), (.95, ex(eye=1.0, ba=.55, by=.2, mc=-.15, mw=.16, blush=.4, ly=.5)), (tp - .3, ex(eye=1.15, by=.55, ba=.75, mc=-.2, mw=.17, well=.5, blush=.4, ly=-.6)),
                 (tl - .1, ex(eye=1.05, by=.3, ba=.95, mc=-.45, mw=.18, well=1, blush=.4, ly=.6)), (A.e(a) + .1, ex(eye=1.0, by=.3, ba=1, mc=-.55, mw=.18, well=1, tear=.8, blush=.5)))
        em = ekf(t, (0, TIDUR), (s_ + .15, ex(eye=.6, lid=.4, ba=.5, mc=-.05, mw=.2, blush=.4, lx=.6)), (s_ + 1.0, ex(eye=.98, ba=.7, by=.2, mc=-.15, mw=.2, blush=.4, lx=.7)), (tp + .5, ex(eye=1.2, by=.6, ba=.7, mc=-.25, mw=.2, mo=.12, well=.5, ly=-.6)),
                 (tl + .5, ex(eye=1.05, by=.35, ba=.9, mc=-.4, mw=.22, well=1, lx=.7, ly=.3)))
        hand = (lerp(486, 470 + 24 * math.sin(t * 5.2), cari), lerp(1062, 1066, cari))
        duduk_katil(c, t, um, ug, em, eg, tg=A.talk(a, t), gg=dict(nod=lerp(lerp(.35, -.75, up), .55, cari), tilt=-4 * up), mm=dict(nod=-.5 * bump(t, tp + .35, tp + .8, tl, tl + .5), turn=lerp(.20, .45, um)),
                    gF=(lerp(506, hand[0], ug), lerp(1122, hand[1], ug)))
    glow(c, 60, 640, 760, "#fff3cf", .30)
    vignette(c, .30)


def nanti(c, t, d, A):
    a = "i02"
    te = A.e(a)
    k = smooth(t / d)
    cx, cy, z = lerp(456, 446, k), lerp(972, 946, k), lerp(2.42, 2.66, k)
    dx, dy = drift(t, .5, 233)
    bilik(c, cx + dx, cy + dy, z, t, False, blur=3)
    with cam(c, cx + dx, cy + dy, z):
        katil(c, False, um=None)
        cahaya_pagi(c, t, .26)
        fall = ss(t, te + .10, te + .70)
        ts = A.w(a, "Shila")
        em = ekf(t, (0, ex(eye=.98, ba=.8, by=.2, mc=-.1, mw=.24, well=1, lx=.6, ly=.3)), (.40, ex(eye=.9, lid=.1, ba=.7, by=.1, mc=.45, mw=.30, well=1, blush=.6, lx=.6, ly=.3)), (te + .55, ex(eye=.95, by=.25, ba=.9, mc=-.40, mw=.24, well=1, blush=.4, lx=.1, ly=-.55)))
        eg = ekf(t, (0, ex(eye=1.0, by=.3, ba=1, mc=-.5, mw=.18, well=1, tear=.6, blush=.5, lx=.5, ly=-.3)), (ts, ex(eye=.95, by=.2, ba=.8, mc=-.15, mw=.18, well=.8, blush=.5, lx=.5, ly=-.3)), (te - .1, ex(eye=.80, lid=.25, ba=.8, mc=-.2, mw=.17, well=.8, blush=.5, ly=.6)))
        nodg = lerp(-.35, .35, ss(t, te - .25, te + .10)) + .25 * bump(t, te - .1, te + .1, te + .15, te + .35)
        reach_ = ss(t, .05, .55) * (1 - ss(t, te + .15, te + .65))
        duduk_katil(c, t, 1, 1, em, eg, tm=A.talk(a, t), mm=dict(turn=lerp(.62, .10, fall), nod=lerp(.25, -.45, fall), lean=3), gg=dict(turn=-.45, nod=nodg, x=SX_ + 26),
                    mB=(lerp(TX + 58, 482, reach_), lerp(1034, 944, reach_)), gF=(494, 1062))
    glow(c, 20, 620, 760, "#fff3cf", .26)
    vignette(c, .36)


# ================================================================= her morning: hands that go on
def corak(c, x0=-60, y0=-60, x1=W + 60, y1=H + 60, base="#7b8198", k=3.0, seed=2):
    """The cloth of her house dress, very near."""
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(shader=lin((x0, 0), (x1, 0), [shade(base, -.18), base, shade(base, .10), shade(base, -.14)], [0, .35, .65, 1])))
    r = random.Random(seed)
    for i in range(46):
        x, y, a = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0, 90)
        c.save()
        c.translate(x, y)
        c.rotate(a)
        for n in range(4):
            c.rotate(90)
            oval(c, 0, -8 * k, 5 * k, 8 * k, "#e8eaf4", .85)
        c.drawCircle(0, 0, 3.6 * k, P("#f3c9d2"))
        c.restore()


def ikat(c, t, d):
    """Apron strings: a bow behind her back, pulled tight."""
    baked(c, "s3_ikat", lambda q: corak(q))
    for x in (-40, 1120):
        c.drawLine(x, -60, x + (90 if x < 0 else -90), H + 60, P("#000000", .22, 150, blur=40))
    k = ss(t, .10, .75)
    with cam(c, 540, 900, lerp(1.04, 1.14, smooth(t / d))):
        c.drawPath(quad((-80, 850), (540, 930), (1160, 850)), P(INK, 1, 84))
        c.drawPath(quad((-80, 850), (540, 930), (1160, 850)), P("#f3ede0", 1, 66))
        c.drawPath(quad((-80, 838), (540, 918), (1160, 838)), P("#ffffff", .8, 9))
        L = lerp(330, 236, k)
        for sg in (-1, 1):                                           # tails and loops
            c.drawPath(quad((540, 900), (540 + sg * 90, 1100), (540 + sg * (110 + 40 * k), 1290 - 60 * k)), P(INK, 1, 62))
            c.drawPath(quad((540, 900), (540 + sg * 90, 1100), (540 + sg * (110 + 40 * k), 1290 - 60 * k)), P("#f3ede0", 1, 44))
            q = skia.Path()
            q.moveTo(540, 900)
            q.cubicTo(540 + sg * L * .5, 900 - 190, 540 + sg * L * 1.25, 900 - 140, 540 + sg * L * 1.12, 900 + 10)
            q.cubicTo(540 + sg * L * 1.0, 900 + 110, 540 + sg * L * .4, 900 + 70, 540, 900)
            c.drawPath(q, P("#d8cfbd", .9))
            c.drawPath(q, P(INK, 1, 58))
            c.drawPath(q, P("#f3ede0", 1, 40))
        c.drawRoundRect(skia.Rect.MakeXYWH(484, 850, 112, 100), 30, 30, P("#f3ede0"))
        c.drawRoundRect(skia.Rect.MakeXYWH(484, 850, 112, 100), 30, 30, P(INK, 1, 10))
        for sg in (-1, 1):
            hx = 540 + sg * (lerp(300, 372, k) + 7 * math.sin(t * 6) * (1 - k))
            hy = 880 - 20 * k
            big_hand(c, (540 + sg * 940, 1500), (hx, hy), 78, ("#7b8198", .50))
    glow(c, 120, 260, 900, "#fff0c8", .28)
    vignette(c, .42)


def telur(c, t, d):
    """An egg falls into the pan."""
    full(c, shader=lin((0, 0), (0, H), ["#5f6672", "#8a8f98", "#6b6f78"]))
    with cam(c, 540, 960, lerp(1.0, 1.08, smooth(t / d)), rot=lerp(-1.2, 1.0, t / d)):
        for i in range(20):                                          # blue flames all round
            a = i * math.pi / 10
            f = 1 + .10 * math.sin(t * 21 + i * 2)
            x, y = 540 + 392 * math.cos(a), 960 + 392 * math.sin(a)
            glow(c, x, y, 92, "#5fa8ff", .55)
            c.save()
            c.translate(x, y)
            c.rotate(math.degrees(a) + 90)
            q = poly([(-20, 10), (0, -62 * f), (20, 10)])
            c.drawPath(q, P("#6fb4ff", .85))
            c.restore()
        c.save()                                                     # handle
        c.translate(540, 960)
        c.rotate(38)
        r = skia.Rect.MakeXYWH(300, -48, 640, 96)
        c.drawRoundRect(r, 40, 40, P("#2b2c36"))
        c.drawRoundRect(r, 40, 40, P(INK, 1, 12))
        c.restore()
        c.drawCircle(540, 960, 372, P("#34353f"))
        c.drawCircle(540, 960, 372, P(INK, 1, 13))
        c.drawCircle(540, 960, 330, P(shader=rad(470, 880, 430, ["#5a5c69", "#3d3f4a", "#2d2e38"])))
        hit = .62
        k = back_out(prog(t, hit, hit + .42), 1.3) if t > hit else 0
        if k:
            q = spline([(540 + (206 + 26 * math.sin(i * 2.3)) * k * math.cos(i * math.pi / 6), 970 + (176 + 24 * math.cos(i * 1.7)) * k * math.sin(i * math.pi / 6)) for i in range(12)], True)
            c.drawPath(q, P("#fffdf6"))
            c.drawPath(q, P("#e6c78a", .8, 13))
            c.drawPath(q, P(INK, 1, 8))
            c.drawCircle(552, 950, 74 * k, P("#ffb92e"))
            c.drawCircle(552, 950, 74 * k, P(INK, 1, 8))
            c.drawCircle(528, 924, 22 * k, P("#fff3c4", .95))
            for i in range(26):                                      # it sizzles
                r = random.Random(i + int(t * 9) * 31)
                a = r.uniform(0, 6.28)
                c.drawCircle(540 + 236 * math.cos(a), 968 + 204 * math.sin(a), r.uniform(4, 11), P("#fff3d0", .85))
        else:
            y = lerp(440, 950, (t / hit) ** 2)
            oval(c, 540, y, 46, 62, "#ffb92e")
            c.drawOval(skia.Rect.MakeLTRB(494, y - 62, 586, y + 62), P(INK, 1, 8))
        o = ss(t, .02, .30)                                          # the shell opens
        out = ss(t, .85, 1.25)
        for sg in (-1, 1):
            hx, hy = 540 + sg * (58 + 92 * o + 420 * out), 420 - 60 * out
            c.save()
            c.translate(hx, hy)
            c.rotate(sg * (24 + 46 * o))
            c.scale(1.55, 1.55)
            q2 = skia.Path()
            q2.moveTo(-60, 0)
            q2.cubicTo(-62, -110, 62, -110, 62, -10)
            for x, y_ in ((34, 16), (10, -4), (-14, 20), (-38, -2)):
                q2.lineTo(x, y_)
            q2.close()
            shape(c, q2, "#f2dcc0", INK, 10)
            c.restore()
            big_hand(c, (540 + sg * 900, -160), (hx + sg * 74, hy - 66), 82, ("#7b8198", .46))
        for i in range(4):
            steam(c, 420 + i * 80, 760, t + i * .7, 2.6, .5 * k, seed=i)
    glow(c, 160, 160, 800, "#fff0c8", .25)
    vignette(c, .44)


def reben(c, t, d, talk=0.0):
    """She ties the ribbon of the child's hair. In front of the child she smiles; behind her back she does not."""
    k = smooth(t / d)
    cx, cy, z = lerp(520, 528, k), lerp(980, 968, k), lerp(2.02, 2.20, k)
    before.rumah_siang(c, cx, cy, z, t, 0)
    full(c, "#e9eef2", .10)
    with cam(c, cx, cy, z):
        gx = 590
        pg = pose(x=gx, y=GY + 14, s=SK, f=1, turn=.42, nod=-.05, aF=(30, 60), aB=(36, 64))
        hd = solve(pg, LOOKS[S]["headk"])
        pull = 5 * math.sin(t * 7) * (1 - ss(t, d - .8, d - .4))
        knot = (hd.head[0] - 40, hd.head[1] - 22)
        e = ekf(t, (0, ex(eye=.72, lid=.35, ba=.7, mc=-.22, mw=.22, well=.7, lx=.6, ly=.3, blush=.3)), (d - .55, ex(eye=.72, lid=.35, ba=.75, mc=-.32, mw=.22, well=1, lx=.2, ly=.55, blush=.3)))
        w = Actor("wife_masak", 452, f=1, y=GY, e=e, nod=.35, lean=5).hands(-2, -1, F=Wd(knot[0] - 8 + pull, knot[1] + 6), B=Wd(knot[0] + 10 - pull, knot[1] - 8))
        w.draw(c, t, **mira())
        person(c, S, pg, ekf(t, (0, ex(eye=.95, mc=.25, mw=.18, ba=.3, blush=.6)), (d * .5, ex(happy=1, mc=.5, mw=.2, ba=.2, blush=.7))), t, 3)
        lengan_atas(c, w.j, "wife_masak", "F", .2)
        lengan_atas(c, w.j, "wife_masak", "B", .6)
    glow(c, 60, 500, 760, "#fff3cf", .26)
    vignette(c, .36)


def tirai(c, t, d):
    """She pulls the heavy curtain aside: the sun comes in, and with it the shadow of the bars."""
    k = ss(t, .15, .95)
    z = lerp(1.0, 1.08, smooth(t / d))

    def luar(q):
        sky(q, ["#9fcbe4", "#d8ebef", "#fbf1d6"], [0, .6, 1], y1=1700)
        cloud(q, 700, 420, 2.2, "#ffffff", .95)
        glow(q, 760, 700, 760, "#fff3c0", .8)
        hills(q, 1500, 130, "#a7cbb0", 3)
        palm(q, 880, 1700, 760, "#74a878", "#8f8672", 30, 6)
    with cam(c, 540, 960, z):
        bg(c, "s3_tirai_luar", luar, blur=4)
        for i in range(6):
            x = 40 + i * 200
            c.drawLine(x, -80, x, H + 80, P(INK, 1, 46))
            c.drawLine(x - 7, -80, x - 7, H + 80, P("#565b74", 1, 12))
        for y in (420, 1190):
            c.drawLine(-80, y, W + 80, y, P(INK, 1, 40))
            c.drawLine(-80, y - 6, W + 80, y - 6, P("#565b74", 1, 10))
        for sg in (-1, 1):                                           # two halves of the curtain
            edge = 540 + sg * lerp(10, 500, k) + sg * 10 * math.sin(t * 5) * (1 - k)
            out = 540 + sg * 760
            x0, x1 = min(edge, out), max(edge, out)
            c.drawRect(skia.Rect.MakeLTRB(x0, -80, x1, H + 80), P(shader=lin((x0, 0), (x1, 0), ["#9c3650", "#7a2740"])))
            n = 9
            for i in range(n + 1):
                x = lerp(edge, out, (i / n) ** (1 + .5 * k))
                c.drawLine(x, -80, x + sg * 12, H + 80, P("#54172b", .62, 26))
                c.drawLine(x + sg * 20, -80, x + sg * 32, H + 80, P("#c8627c", .40, 13))
            c.drawLine(edge, -80, edge, H + 80, P(INK, 1, 13))
            big_hand(c, (540 + sg * 900, 1560), (edge + sg * 30, 1010), 84, ("#7b8198", .46))
        for i in range(5):                                           # light between the bars
            x = 140 + i * 200
            c.drawPath(poly([(x - 60, -60), (x + 60, -60), (x - 160, H + 60), (x - 340, H + 60)]), P("#fff6d2", .16 * k, blur=10))
    full(c, "#1a0c14", .34 * (1 - k))
    flash(c, bump(t, .35, .8, .85, 1.5) * .34, "#fff6dc")
    vignette(c, .44)


def pagi(c, t, d, A):
    a = "n07"
    t0, t1, t2 = A.w(a, "aku") - .16, A.w(a, "Masak") - .22, A.w(a, "siapkan") - .16
    if t < t0:
        tirai(c, t, t0)
    elif t < t1:
        ikat(c, t - t0, t1 - t0)
    elif t < t2:
        telur(c, t - t1 + .10, t2 - t1 + .10)
    else:
        reben(c, t - t2, d - t2)


# ================================================================= what she does not say
def cermin(c, t, d, A):
    """The mirror is misted over; she wipes it, tries a smile, and the smile breaks."""
    a = "n08"
    tp, tj, th = A.w(a, "penuh"), A.w(a, "tidak"), A.w(a, "hidupku")
    baked(c, "s3_dinding_cermin", lambda q: (full(q, shader=lin((0, 0), (W, H), ["#93a3b4", "#b4c1cc", "#8b9aab"])),
                                             [q.drawLine(0, 180 + i * 190, W, 180 + i * 190, P("#ffffff", .28, 6)) for i in range(10)],
                                             [q.drawLine(90 + i * 190 + (0), 0, 90 + i * 190, H, P("#ffffff", .20, 6)) for i in range(6)]))
    z = lerp(1.0, 1.12, smooth(t / d))
    with cam(c, 540, 900, z):
        fr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(104, 214, 976, 1590), 420, 420)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(120, 246, 1004, 1626), 420, 420), P("#000000", .35, blur=22))
        c.save()
        c.clipRRect(fr, doAntiAlias=True)
        baked(c, "s3_cermin_dalam", lambda q: before.dewan(q, 640, 1010, 1.5, 0, False, door=True), blur=11)
        full(c, "#8fa3b8", .30)
        e = ekf(t, (0, ex(eye=.86, lid=.3, ba=.75, mc=-.25, mw=.22, well=.7, blush=.3)), (.85, ex(eye=.9, lid=.15, ba=.65, mc=.40, mw=.30, well=.8, blush=.45)), (tp - .05, ex(eye=.92, lid=.1, ba=.8, mc=.18, mw=.30, well=1, blush=.45)),
                (tp + .9, ex(eye=.85, lid=.2, ba=1.0, by=.1, mc=-.42, mw=.26, well=1, tear=.35, blush=.4)), (tj + .5, ex(eye=.95, by=.25, ba=1.0, mc=-.5, mw=.24, well=1, tear=.8, blush=.5, lx=-.2)), (th - .1, ex(happy=-1.15, ba=1.0, mc=-.6, mw=.28, tear=1, blush=.6)))
        shake_ = 1.6 * math.sin(t * 23) * ss(t, th - .3, th + .3)
        with cam(c, 540 - 0, 906, 2.75, ox=540, oy=900):
            w = Actor(M, 540, f=-1, y=GY, e=e).hands(-2, -1, F=(14, 118), B=(20, 116)).body(tp, tp + 1.0, nod=.25).body(th - .3, th + .4, nod=.6)
            touch = tj - .35                                         # her fingers find the sore place
            w.hands(touch, touch + .60, F=(-31, -52)).hands(touch + .85, touch + 1.35, F=(-38, -38))
            w.draw(c, t, shadow=0, turn=-.16, hipx=shake_, **mira())
        # mist, wiped away by the hand
        wipe = [(300 + 470 * u + 40 * math.sin(u * 9), 640 + 110 * math.sin(u * 13) + 300 * u) for u in [i / 24 for i in range(25)]]
        k = prog(t, .05, .95)
        n = max(2, int(1 + 24 * k))
        c.saveLayer(None, None)
        full(c, "#e8eef3", .80)
        c.drawPath(spline(wipe[:n]) if n > 2 else poly(wipe[:n], False), P("#000000", 1, 470, blend=skia.BlendMode.kDstOut, blur=26))
        c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", ss(t, .5, 1.6) * .82, blend=skia.BlendMode.kDstOut))
        c.restore()
        for i in range(7):                                           # drops run down the glass
            r = random.Random(i + 3)
            x, y0 = r.uniform(200, 880), r.uniform(300, 700)
            y = y0 + 210 * ((t * r.uniform(.12, .3) + r.random()) % 1)
            c.drawLine(x, y0, x, y, P("#ffffff", .20, 5))
            oval(c, x, y, 6, 9, "#ffffff", .5)
        c.drawPath(poly([(180, 200), (420, 200), (90, 1000), (40, 860)]), P("#ffffff", .10))
        c.restore()
        c.drawRRect(fr, P(INK, 1, 62))
        c.drawRRect(fr, P("#d9ac45", 1, 44))
        c.drawRRect(fr, P("#ffe9a8", .8, 9))
        if t < 1.25:
            o = ss(t, .85, 1.2)
            x, y = wipe[min(24, int(24 * k))]
            big_hand(c, (x + 620, y + 1150), (x + 60 + 420 * o, y + 40 + 900 * o), 92, ("#7b8198", .52))
    glow(c, 120, 240, 800, "#fff0c8", .16)
    vignette(c, .52)


def burung_(c, x, y, s, t, fly=0.0, f=1):
    """A small brown sparrow on the sill; fly 0..1: it is in the air (wings beat)."""
    c.save()
    c.translate(x, y)
    c.scale(f * s, s)
    if fly > 0:
        c.rotate(-24 * min(1, fly * 3))
    hop = 0 if fly > 0 else 2.4 * abs(math.sin(t * 5))
    c.translate(0, -hop)
    if fly <= 0:
        for lx in (-5, 7):
            c.drawLine(lx, -10, lx, 0, P(INK, 1, 4))
    tail = poly([(-26, -26), (-64, -20 + 3 * math.sin(t * 9)), (-60, -8), (-22, -14)])
    shape(c, tail, "#6d4c36", INK, 5)
    q = spline([(-30, -22), (-20, -42), (4, -48), (24, -36), (24, -18), (4, -8), (-18, -10)], True)
    shape(c, q, "#a5764f", INK, 5.4)
    oval(c, 8, -18, 15, 9, "#f0dfc4")
    c.drawCircle(26, -50, 17, P("#8a5d3c"))
    c.drawCircle(26, -50, 17, P(INK, 1, 5))
    shape(c, poly([(41, -54), (56, -48), (41, -44)]), "#f3b94a", INK, 4)
    c.drawCircle(31, -53, 3.4, P(INK))
    w = math.sin(t * 34) if fly > 0 else -.6
    wing = poly([(-10, -36), (12, -34), (-6 - 10 * abs(w), -36 - 44 * w), (-34, -30 - 34 * w)])
    shape(c, wing, "#6d4c36", INK, 5)
    c.restore()


def burung(c, t, d, A):
    a = "n09"
    tl, tb, tk = A.w(a, "lari"), A.w(a, "Tapi") - .14, A.w(a, "dikunci")
    if t < tb:                                                       # outside: it can go. Inside: she
        k = smooth(t / tb)
        z = lerp(1.0, 1.10, k)

        def luar(q):
            sky(q, ["#8fc3e2", "#cfe6ee", "#f6efd8"], [0, .6, 1], y1=1500)
            cloud(q, 300, 420, 2.0, "#ffffff", .95)
            cloud(q, 860, 760, 1.5, "#ffffff", .9)
            hills(q, 1360, 130, "#a7cbb0", 3)
            for x, h, s_ in ((150, 640, 3), (930, 820, 6)):
                palm(q, x, 1560, h, "#74a878", "#8f8672", 30, s_)
        with cam(c, 560, 930, z, par=.6):
            bg(c, "s3_burung_luar", luar, blur=5)
        with cam(c, 560, 930, z):
            fly = prog(t, tl + .02, tl + 1.05)
            bx, by = 640, 1290
            if fly > 0:
                e_ = ease_in(fly, 1.5)
                burung_(c, bx + 420 * e_, by - 1250 * e_, 3.0 * (1 - .55 * fly), t, fly)
            rect(c, -80, 1290, W + 160, 60, "#e9e4d8")
            c.drawRect(skia.Rect.MakeXYWH(-80, 1290, W + 160, 60), P(INK, 1, 10))
            if fly <= 0:
                burung_(c, bx, by + 2, 3.0, t)
            for i in range(6):                                       # his bars between them
                x = 60 + i * 200
                c.drawLine(x, -80, x, 1300, P(INK, 1, 46))
                c.drawLine(x - 7, -80, x - 7, 1300, P("#565b74", 1, 12))
            for y in (330, 860):
                c.drawLine(-80, y, W + 80, y, P(INK, 1, 40))
                c.drawLine(-80, y - 6, W + 80, y - 6, P("#565b74", 1, 10))
            rect(c, -80, 1350, W + 160, 800, "#c5cfd8")
            c.drawLine(-80, 1350, W + 80, 1350, P(INK, 1, 9))
        look = ss(t, tl + .05, tl + .7)                              # she stands on this side of them, out of focus, and looks after it
        with layer(c, imf=skia.ImageFilters.Blur(3.2, 3.2)):
            with cam(c, 540, 1010, 3.05, ox=300, oy=1250):
                w = Actor("wife_masak", 540, f=1, y=GY + 78, e=ex(eye=.98, by=.3, ba=.85, mc=-.25, mw=.2, well=.8, lx=.8, ly=-.4)).hands(-2, -1, F=(30, 60), B=(34, 66)).body(tl + .05, tl + .7, nod=-.55)
                w.draw(c, t, shadow=0, turn=.88, **mira())
        glow(c, 820, 420, 700, "#fff6d8", .22)
        vignette(c, .44)
        return
    u, D = t - tb, d - tb                                            # his keys, beside the plate
    z = lerp(1.0, 1.10, smooth(u / D))

    def kain(q):
        full(q, shader=lin((0, 0), (0, H), ["#eef1f4", "#dfe4ea", "#c4ccd6"]))
        for i in range(-3, 14):
            q.drawLine(i * 130 - 300, -40, i * 130 + 260, H + 40, P("#ffffff", .55, 26))
            q.drawLine(i * 130 - 288, -40, i * 130 + 272, H + 40, P("#a9b4c2", .20, 5))
        q.drawCircle(150, 380, 330, P("#000000", .16, blur=24))
        for r_, col in ((330, "#fbfbf6"), (250, "#eef0ee")):
            q.drawCircle(130, 350, r_, P(col))
            q.drawCircle(130, 350, r_, P(INK, 1, 11 if r_ == 330 else 5))
        q.drawCircle(130, 350, 292, P("#5b8fc0", 1, 9))
    with cam(c, 540, 960, z):
        baked(c, "s3_kain_meja", kain)
        tk_ = max(tk - tb + .05, D - .95)
        grab = ss(u, tk_ - .42, tk_)
        lift = ease_in(prog(u, tk_ + .16, tk_ + 1.05), 2)
        kx, ky = 560 + 150 * lift, 700 - 1500 * lift
        soft_shadow(c, kx + 30, ky + 330 + 40 * lift, 250, 90, .34 * (1 - lift))
        gugus(c, kx, ky, 4.6, 3 * math.sin(u * 2) * (1 - grab), .95 - .5 * grab)
        hx, hy = lerp(1340, kx + 20, grab), lerp(-60, ky + 60, grab)
        big_hand(c, (hx + 620, hy - 760), (hx, hy), 104, ("#f7edd6", .50))
    glow(c, 900, 200, 760, "#fff6dc", .20)
    vignette(c, .46)


# ================================================================= breakfast
KS, KRX = GY - 98, 806                                               # his chair: height of the seat, place


def pinggan(c, x, y, s=1.0, makan=0.0):
    """Nasi lemak with an egg on a plate, seen from the side and a little from above; makan 0..1: how much of it is eaten."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    q = skia.Path()
    q.moveTo(-74, -6)
    q.quadTo(-54, 14, -26, 15)
    q.lineTo(26, 15)
    q.quadTo(54, 14, 74, -6)
    q.close()
    shape(c, q, "#eef1f6", INK, 4.6)
    oval(c, 0, -7, 74, 13, "#fbfbf6")
    c.drawOval(skia.Rect.MakeLTRB(-74, -20, 74, 6), P(INK, 1, 4.6))
    c.drawOval(skia.Rect.MakeLTRB(-60, -17, 60, 3), P("#5b8fc0", .9, 3))
    k = 1 - .86 * clamp(makan)
    if k > .2:
        r = skia.Path()
        r.moveTo(-46 * k, -4)
        r.cubicTo(-42 * k, -58 * k, 22 * k, -60 * k, 28 * k, -4)
        r.close()
        shape(c, r, "#ffffff", INK, 4)
        oval(c, 34 * k, -10, 20 * k, 8 * k, "#c23a2b")                # sambal
        c.drawOval(skia.Rect.MakeLTRB(34 * k - 20 * k, -10 - 8 * k, 34 * k + 20 * k, -10 + 8 * k), P(INK, .9, 3))
        oval(c, -10 * k, -46 * k, 26 * k, 10 * k, "#fffdf2")          # egg on top
        c.drawOval(skia.Rect.MakeLTRB(-36 * k, -56 * k, 16 * k, -36 * k), P(INK, 1, 3.4))
        oval(c, -10 * k, -50 * k, 11 * k, 7 * k, "#ffb92e")
        c.drawOval(skia.Rect.MakeLTRB(-21 * k, -57 * k, 1 * k, -43 * k), P(INK, .9, 2.8))
        for i in range(3):
            oval(c, -50 * k + i * 9, -8 + i * 1.6, 8, 5, "#8ec56b")
            c.drawOval(skia.Rect.MakeLTRB(-58 * k + i * 9, -13 + i * 1.6, -42 * k + i * 9, -3 + i * 1.6), P("#4d8a3f", 1, 2.4))
    c.restore()


def cawan(c, x, y, s=1.0, t=0.0, asap_=.5):
    """A cup of coffee on its saucer."""
    oval(c, x, y, 40 * s, 8 * s, "#fbfbf6")
    c.drawOval(skia.Rect.MakeLTRB(x - 40 * s, y - 8 * s, x + 40 * s, y + 8 * s), P(INK, 1, 4 * s))
    c.drawPath(spline([(x + 20 * s, y - 34 * s), (x + 40 * s, y - 34 * s), (x + 36 * s, y - 14 * s), (x + 18 * s, y - 14 * s)]), P(INK, 1, 9 * s))
    c.drawPath(spline([(x + 20 * s, y - 34 * s), (x + 40 * s, y - 34 * s), (x + 36 * s, y - 14 * s), (x + 18 * s, y - 14 * s)]), P("#fbfbf6", 1, 4 * s))
    q = poly([(x - 25 * s, y - 44 * s), (x + 25 * s, y - 44 * s), (x + 17 * s, y - 2 * s), (x - 17 * s, y - 2 * s)])
    shape(c, q, "#fbfbf6", INK, 4.6 * s)
    oval(c, x, y - 44 * s, 25 * s, 6 * s, "#5a3420")
    c.drawOval(skia.Rect.MakeLTRB(x - 25 * s, y - 50 * s, x + 25 * s, y - 38 * s), P(INK, 1, 4 * s))
    if asap_:
        steam(c, x, y - 52 * s, t, 1.1 * s, asap_, seed=3)


def meja_makan(c, t, x=520, dish=None, makan=0.0, w=400, cup=True, hot=.5):
    """The breakfast table (top at GY - 170); dish = (x, y) of the plate, None: it is somewhere else."""
    y = GY - 170
    dining_table(c, x, y, w, "#f4f6fa")
    if cup:
        cawan(c, x + w / 2 - 74, y - 8, .92, t, hot)
    for i, col in enumerate(("#8fbf6a", "#f7c948", "#f2a3ae")):      # a small bowl of sweets: she has made them too
        c.drawCircle(x - w / 2 + 52 + i * 21, y - 30 - 7 * (i == 1), 12, P(col))
        c.drawCircle(x - w / 2 + 52 + i * 21, y - 30 - 7 * (i == 1), 12, P(INK, 1, 4))
    bowl(c, x - w / 2 + 73, y - 6, .82)
    if dish:
        pinggan(c, dish[0], dish[1], .92, makan)
        if hot and makan < .5:
            steam(c, dish[0] - 6, dish[1] - 58, t, 1.2, hot, seed=5)


def dewan_pagi(c, cx, cy, z, t, blur=0, **k):
    """His hall in the morning."""
    if blur:
        with layer(c, imf=skia.ImageFilters.Blur(blur, blur)):
            before.dewan(c, cx, cy, z, t, False, **k)
            with cam(c, cx, cy, z):
                barlight(c, before.WX + 6, 1186, before.WW, 330, 210, col="#fff4cf", a=.55)
                before.langsir(c, 0)
        return
    before.dewan(c, cx, cy, z, t, False, **k)
    with cam(c, cx, cy, z):
        barlight(c, before.WX + 6, 1186, before.WW, 330, 210, col="#fff4cf", a=.55)
        before.langsir(c, 0)


DINGIN = ex(eye=.74, lid=.30, mc=-.18, mw=.26, ba=-.35, blush=0)     # he does not look up


def meja(c, t, d, A):
    a = "i03"
    ts = A.w(a, "Saya")
    cx, cy, z = push(t, d, (552, 566), (1.52, 1.66), feet=1330, seed=241)
    dewan_pagi(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        put = .72
        px, py = 640, GY - 182
        w = Actor("wife_masak", 440, f=1, y=GY - 6, e=WORRY, lean=2).hands(-2, -1, F=(72, 28), B=(62, 38)).hands(.06, put, F=Wd(px - 82, py - 8), B=Wd(px - 100, py + 2)).body(.02, put - .04, lean=25)
        w.hands(put + .12, put + .66, F=(46, 62), B=(38, 68)).body(put + .1, put + .72, lean=2).feel(put - .1, ex(eye=.95, by=.25, ba=.65, mc=.30, mw=.26, well=.4, blush=.4)).body(ts - .1, ts + .25, nod=.4).body(ts + .7, ts + 1.1, nod=0)
        w.feel(A.e(a) + .05, ex(eye=1.0, by=.3, ba=.85, mc=-.1, mw=.22, well=.7, blush=.35))
        w.draw(c, t, A.talk(a, t), **mira())
        before.kerusi(c, KRX, KS)
        b = Actor("bos", KRX, f=-1, e=DINGIN).sit(-3, -2).hands(-2, -1, F=(58, 30), B=(46, 84)).hold("F", lambda k, x, y: phone(k, x - 4, y - 22, 1.15, -8)).body(-2, -1, nod=.55)
        b.draw(c, t)
        hand = w.j.hF
        dish = (hand[0] + 82, min(py, hand[1] + 8)) if t < put else (px, py)
        meja_makan(c, t, dish=dish)
        if t < put + .4:                                             # her hands are on this side of the plate
            lengan_atas(c, w.j, "wife_masak", "F", .75)
    vignette(c, .36)


def suap(c, t, d, A):
    a = "n10"
    t1 = A.w(a, "Terima") - .16
    if t < t1:                                                       # the plate, still steaming, is pushed away
        k = smooth(t / t1)
        baked(c, "s3_suap_bg", lambda q: before.dewan(q, 520, 880, 2.1, 0, False, door=False), blur=12)
        z = lerp(1.0, 1.09, k)
        with cam(c, 540, 1000, z):
            top = 1040
            c.drawPath(poly([(-60, top), (1140, top), (1260, H + 80), (-180, H + 80)]), P(shader=lin((0, top), (0, H), ["#fbfcff", "#c9d0dd"])))
            c.drawLine(-60, top, 1140, top, P(INK, 1, 9))
            for x in (150, 940):
                c.drawLine(x, top, x + (x - 540) * .30, H, P("#aeb7cf", .7, 7))
            go = A.w(a, "pun") + .05
            push_ = ease_out(prog(t, go, go + .75), 2.2)
            px, py = 590 - 250 * push_, 1296 - 30 * push_
            soft_shadow(c, px, py + 60, 340, 40, .30)
            pinggan(c, px, py, 4.1)
            steam(c, px - 60, py - 240, t, 4.4, .55, seed=4)
            come = ss(t, go - .55, go)
            back = ss(t, go + .95, go + 1.5)
            hx, hy = lerp(1320, px + 356, come) + 420 * back, 1262 - 26 * push_ + 60 * back
            big_hand(c, (hx + 900, hy + 330), (hx, hy), 104, ("#f7edd6", .36))
        glow(c, 200, 240, 800, "#fff3cf", .20)
        vignette(c, .44)
        return
    u, D = t - t1, d - t1                                            # he gets up and goes; she looks at the full plate
    cx, cy, z = push(u, D, (548, 536), (1.66, 1.78), feet=1336, seed=243)
    tj = A.w(a, "jauh") - t1
    dewan_pagi(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        before.kerusi(c, KRX, KS)
        b = Actor("bos", KRX, f=-1, e=DINGIN).sit(-3, -2).hands(-2, -1, F=(40, 70), B=(46, 84)).sit(.05, .60, down=False).turn(.72, 1).walk(.95, 3.4, 1230).hands(.75, 1.15, F=(34, 58), B=(20, 100))
        w = Actor("wife_masak", 372, f=1, y=GY - 6, e=ex(eye=1.0, by=.3, ba=.85, mc=-.1, mw=.22, well=.7, blush=.35)).hands(-2, -1, F=(46, 62), B=(38, 68))
        w.feel(tj - .2, ex(eye=.85, lid=.25, ba=.95, mc=-.45, mw=.24, well=1, tear=.5, blush=.4, ly=.6)).body(tj - .1, tj + .6, nod=.65)
        w.draw(c, t - t1, **mira())
        b.draw(c, u)
        meja_makan(c, t, dish=(486, GY - 182), hot=.35)
    vignette(c, .40)


KUNYAH = ex(eye=.95, ba=.3, by=.2, mc=.35, mw=.16, blush=1.0)


def sedap(c, t, d, A):
    """The big chair, a small girl, and the food nobody wanted."""
    a = "a05"
    tb, te = A.w(a, "Biar"), A.e(a)
    k = smooth(t / d)
    dx, dy = drift(t, .5, 245)
    cx, cy, z = lerp(640, 650, k) + dx, lerp(1016, 1004, k) + dy, lerp(1.96, 2.16, k)
    dewan_pagi(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        before.kerusi(c, KRX - 24, KS)
        px, py = 664, GY - 182
        spoon = lambda q: Wd(lerp(px + 34, 752, .5 - .5 * math.cos(2 * math.pi * clamp(q, 0, 9))), lerp(py - 14, 1030, .5 - .5 * math.cos(2 * math.pi * clamp(q, 0, 9))))
        phase = lambda q: (min(q, .52) / .52 * .5 if q < .52 else .5 if q < .60 else .5 + .5 * ss(q, .60, .95) if q < tb + .1 else 1 + .5 * ss(q, te + .02, te + .50))
        eg = ekf(t, (0, ex(eye=1.0, ba=.3, by=.3, mc=.2, mo=.5, mw=.22, blush=.7)), (.55, KUNYAH), (A.s(a) - .05, ex(happy=1, ba=.2, mc=.6, mw=.24, blush=1.0)), (tb, ex(eye=1.0, by=.3, ba=.35, mc=.45, mw=.22, blush=1.0, lx=-.4, ly=-.2)), (te + .4, KUNYAH))
        g = Actor(S, KRX - 40, f=-1, y=GY - 30, e=eg).sit(-3, -2).hands(-2, -1, F=lambda q: spoon(phase(q)), B=(40, 62))

        def sudu(q, x, y):
            q.drawLine(x, y, x - 26, y - 5, P(INK, 1, 9))
            q.drawLine(x, y, x - 26, y - 5, P("#d9dee8", 1, 4))
            oval(q, x - 34, y - 6, 10, 6, "#ffffff")
            q.drawOval(skia.Rect.MakeLTRB(x - 44, y - 12, x - 24, y), P(INK, 1, 3.4))
        g.hold("F", sudu)
        em = ekf(t, (0, ex(eye=.85, lid=.25, ba=.95, mc=-.40, mw=.24, well=1, tear=.4, blush=.4, lx=.6, ly=.3)), (A.w(a, "ibu") + .2, ex(eye=.92, lid=.1, ba=.75, mc=.40, mw=.30, well=1, tear=.7, blush=.6, lx=.6, ly=.3)), (te, ex(happy=-1.1, ba=.8, mc=.45, mw=.30, tear=1, blush=.7)))
        w = Actor("wife_masak", 500, f=1, y=GY - 6, e=em).hands(-2, -1, F=(46, 62), B=(38, 68)).body(-2, -1, nod=.4, lean=3).hands(te - .3, te + .3, F=(30, 34))
        w.draw(c, t, **mira())
        g.draw(c, t, A.talk(a, t))
        meja_makan(c, t, x=520, dish=(px, py), makan=lerp(.05, .45, ss(t, 0, d)), hot=.25)
        lengan_atas(c, g.j, S, "F", .55)
        sudu(c, *g.j.hF)
    glow(c, 80, 420, 760, "#fff3cf", .22)
    vignette(c, .38)


# ================================================================= he goes, and turns the key
def pandang_luar(k):
    """What is seen through the front door by day: garden, sky, light."""
    sky(k, ["#a9cbe0", "#dcebee", "#fbf3dc"], [0, .6, 1], y1=1200)
    cloud(k, 760, 700, .8, "#ffffff", .9)
    glow(k, 850, 860, 420, "#fff6d8", .8)
    k.drawRect(skia.Rect.MakeLTRB(500, 1090, 1200, 1300), P("#8cb673"))
    k.drawPath(poly([(770, 1090), (880, 1090), (1010, 1300), (690, 1300)]), P("#ece2cd"))
    for x in (690, 960):
        bush(k, x, 1110, .8, "#5f9a5e", x)
    palm(k, 930, 1100, 300, "#6f9f72", "#8a765c", 16, 4)


def tunggu(c, t, d, A):
    a = "a06"
    tk, tg = A.s(a), A.w(a, "Adik")
    stop = tk + .75
    cx, cy, z = push(t, d, (520, 640), (1.50, 1.62), feet=1322, seed=251)
    dewan_pagi(c, cx, cy, z, t, op=1.0, view=pandang_luar)
    with cam(c, cx, cy, z):
        c.drawPath(poly([(694, 1186), (842, 1186), (760, 1520), (380, 1520)]), P(shader=lin((0, 1186), (0, 1520), [C("#fff3cf", .60), C("#fff3cf", 0)])))
        b = Actor("bos", 640, f=1, y=GY - 20, e=DINGIN).walk(-1.6, tk + .55, 772).hands(-2, -1, F=(46, 60)).hold("F", lambda k, x, y: gugus(k, x, y, .58, 12 * math.sin(t * 6)))
        b.turn(tg - .55, -1).feel(tg - .3, ex(eye=.70, lid=.05, mc=-.30, mw=.26, ba=-.65, ly=.5, blush=0)).body(tg - .3, tg + .1, nod=.45)
        g = Actor(S, 120, f=1, y=GY + 16, e=ex(eye=1.1, by=.4, ba=.5, mo=.3, mc=.1, mw=.2, blush=.6), s=SK).walk(-.45, stop, 556, swing=32).body(-.5, -.2, lean=11).body(stop - .3, stop + .1, lean=2)
        g.hands(stop, stop + .4, F=(62, 10)).feel(tg + .1, ex(eye=1.1, by=.5, ba=.8, mc=-.1, mw=.2, well=.6, blush=.6)).body(stop, stop + .4, nod=-.5)

        def pack(q, j):
            q.save()
            q.translate(j.sh[0] - 25, j.sh[1] - 2)
            q.rotate(7)
            beg_sekolah(q, 0, 0, .56)
            q.restore()
        b.draw(c, t)
        g.draw(c, t, A.talk(a, t), under=pack)
    glow(c, 900, 700, 620, "#fff6dc", .20)
    vignette(c, .38)


def lambat(c, t, d, A):
    """Her height, her eyes: his face in the gap, and then no gap."""
    a = "b03"
    te = A.e(a)
    z0 = lerp(3.55, 3.85, smooth(t / d))
    baked(c, "s3_lambat_bg", lambda q: (sky(q, ["#a9cbe0", "#dcebee", "#fbf3dc"], [0, .6, 1], y1=1700), cloud(q, 300, 520, 2.4, "#ffffff", .95), cloud(q, 860, 900, 1.8, "#ffffff", .9),
                                        hills(q, 1700, 120, "#a7cbb0", 3)), blur=7)
    glow(c, 540, 900, 900, "#fff8e0", .5)
    with cam(c, 540, GY - SB * 370, z0, ox=548, oy=690):
        with layer(c, cf=tint(.74, .72, .78, sat=.9)):
            b = Actor("bos", 540, f=-1, e=ex(eye=.72, lid=.10, mc=-.28, mw=.27, ba=-.6, ly=.75, blush=0)).hands(-2, -1, F=(70, 60), B=(-30, 80)).body(-2, -1, nod=.55).body(te, te + .3, nod=.15)
            b.draw(c, t, A.talk(a, t), shadow=0, turn=-.12)
    shut = ease_in(prog(t, te + .10, min(d - .12, te + .62)), 1.7)
    g = lerp(330, 0, shut)
    hit = min(d - .12, te + .62)
    sh = 13 * math.exp(-9 * max(0, t - hit)) * (t > hit)
    c.save()
    c.translate(sh * math.sin(t * 88), 0)
    for sg in (-1, 1):
        x0, x1 = (540 - g - 700, 540 - g) if sg < 0 else (540 + g, 540 + g + 700)
        r = skia.Rect.MakeLTRB(x0, -60, x1, H + 60)
        c.drawRect(r, P(shader=lin((x0, 0), (x1, 0), ["#3a211a", "#5b382b", "#2f1b15"] if sg < 0 else ["#2f1b15", "#5b382b", "#3a211a"], [0, .5, 1])))
        c.drawRect(skia.Rect.MakeLTRB(x0 + 96, 120, x1 - 96, 900), P("#1b2233"))
        for i in range(1, 5):
            xx = lerp(x0 + 96, x1 - 96, i / 5)
            c.drawLine(xx, 120, xx, 900, P("#0e0f16", 1, 26, "butt"))
        c.drawRect(skia.Rect.MakeLTRB(x0 + 96, 120, x1 - 96, 900), P(INK, 1, 12))
        c.drawRect(skia.Rect.MakeLTRB(x0 + 96, 1040, x1 - 96, H + 100), P("#6d4535", .8, 16))
        c.drawRect(r, P(INK, 1, 13))
        ex_ = x1 if sg < 0 else x0                                   # daylight on the edges
        c.drawLine(ex_, -60, ex_, H + 60, P("#fff3cf", .75 * (1 - shut), 12))
    c.restore()
    full(c, "#05070f", .55 * shut)
    vignette(c, .55)


def hasp(c, x, y, s=1.0, buka=0.0):
    """The iron hasp over the gap of the door; (x, y) = its staple. buka 0..1: it swings up."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.save()
    c.rotate(-78 * buka)
    r = skia.Rect.MakeXYWH(-250, -40, 290, 80)
    c.drawRoundRect(r, 14, 14, P(shader=lin((0, -40), (0, 40), ["#d3dae6", "#9aa5b8", "#6b7588"], [0, .5, 1])))
    c.drawRoundRect(r, 14, 14, P(INK, 1, 12))
    for x_ in (-212, -150):
        c.drawCircle(x_, 0, 13, P("#4b5364"))
        c.drawCircle(x_, 0, 13, P(INK, 1, 5))
    c.restore()
    c.drawCircle(0, 0, 27, P(INK))
    c.drawCircle(0, 0, 14, P("#c9d2e0"))
    c.restore()


def pintu_dekat(c, blur=0):
    """The outside of the front door, very near: two dark leaves and the gap between them."""
    def base(k):
        for x0, x1 in ((-60, 560), (572, 1140)):
            r = skia.Rect.MakeLTRB(x0, -60, x1, H + 60)
            k.drawRect(r, P(shader=lin((x0, 0), (x1, 0), ["#5b382b", "#7a4d3b", "#4f3024"], [0, .55, 1])))
            for i in range(9):
                rr = random.Random(i + int(x0))
                x = rr.uniform(x0 + 20, x1 - 20)
                k.drawPath(quad((x, -60), (x + rr.uniform(-26, 26), 900), (x + rr.uniform(-14, 14), H + 60)), P("#3a211a", .35, 6))
            k.drawRect(skia.Rect.MakeLTRB(x0 + 90, -80, x1 - 90, 520), P("#8a5a46", 1, 18))
            k.drawRect(skia.Rect.MakeLTRB(x0 + 90, -80, x1 - 90, 520), P(INK, .85, 6))
            k.drawRect(skia.Rect.MakeLTRB(x0 + 90, 1390, x1 - 90, H + 100), P("#8a5a46", 1, 18))
            k.drawRect(skia.Rect.MakeLTRB(x0 + 90, 1390, x1 - 90, H + 100), P(INK, .85, 6))
            k.drawRect(r, P(INK, 1, 13))
        k.drawRect(skia.Rect.MakeLTRB(560, -60, 572, H + 60), P("#120c0b"))
    baked(c, "s3_pintu_dekat", base, blur=blur)


def pejabat(c, t, d, A):
    a = "n11"
    t1 = A.w(a, "terus") - .20
    if t < t1:                                                       # click
        z = lerp(1.0, 1.12, smooth(t / t1))
        click = max(.55, A.w(a, "kunci") + .22)
        with cam(c, 560, 940, z):
            pintu_dekat(c)
            c.drawPath(poly([(1140, -60), (1140, 900), (300, H + 60), (-60, H + 60), (-60, 1500)]), P("#fff3cf", .12))
            down = ease_in(prog(t, click - .16, click), 2)
            j = math.exp(-8 * max(0, t - click)) * math.sin((t - click) * 40) if t > click else 0
            hasp(c, 640, 900, 1.25)
            c.save()
            c.translate(640, 900)
            c.rotate(4 * j)
            gembok(c, 0, 226, 1.45, 1 - down)
            c.restore()
            c.drawCircle(640, 900, 26, P(INK))
            c.drawCircle(640, 900, 14, P("#c9d2e0"))
            off = ss(t, click + .28, click + .85)
            hx, hy = 700 + 620 * off, 1236 + 40 * off - 46 * (1 - down) * (t < click)
            big_hand(c, (hx + 640, hy + 700), (hx, hy), 104, ("#f7edd6", .44))
        glow(c, 980, 160, 800, "#fff6dc", .20)
        vignette(c, .46)
        return
    u, D = t - t1, d - t1                                            # the car leaves; the gardener waits outside with his barrow
    k = smooth(u / D)
    cx, cy, z = lerp(REL - 40, REL + 30, k), lerp(985, 978, k), lerp(1.16, 1.24, k)
    taman(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        x = REL - 420 + 610 * u + 130 * u * u
        g = Actor(G, REL + 300, f=-1, y=GY - 10, e=SMILE).hands(-2, -1, F=(56, 88), B=(50, 92)).body(-2, -1, lean=5)
        g.hands(.35, .75, F=(30, 44)).body(.45, .8, nod=.8, lean=10).body(1.25, 1.6, nod=0, lean=5).feel(1.2, NEUTRAL)
        sorong_(c, REL + 204, GY + 2, .92, -1)
        g.draw(c, u)
        car(c, x, GY + 62, .92, 1, x / 38, 0, "#f7f5f0")
        for i in range(6):                                           # water from the puddles
            r = random.Random(i + int(u * 8) * 7)
            c.drawCircle(x - 230 - r.uniform(0, 90), GY + 50 - r.uniform(0, 50), r.uniform(3, 7), P("#e8f3f8", .7))
    taman_depan(c, cx, cy, z, t)
    vignette(c, .40)


def nakal(c, t, d, A):
    """The hardest question of the film."""
    a = "a07"
    s_, tk, te = A.s(a), A.w(a, "Kenapa"), A.e(a)
    t1 = max(.55, s_ - .10)
    if t < t1:                                                       # a big door, a small girl
        cx, cy, z = push(t, t1, (700, 712), (1.34, 1.42), feet=1300, seed=261)
        dewan_pagi(c, cx, cy, z, t)
        full(c, "#27344e", .20)
        with cam(c, cx, cy, z):
            g = Actor(S, 748, f=1, y=GY - 24, e=SAD).hands(-2, -1, F=(56, -8), B=(50, 4)).body(-2, -1, nod=-.4)
            g.draw(c, t, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
        vignette(c, .52)
        return
    if t < te + .12:                                                 # her face
        u, D = t - t1, te + .12 - t1
        cx, cy, z = face_push(u, D, 700, SK, (3.15, 3.55), y=850, seed=263)
        dewan_pagi(c, cx, cy, z, t, blur=6)
        full(c, "#27344e", .18)
        with cam(c, cx, cy, z):
            e = ekf(t, (t1, ex(eye=1.02, by=.35, ba=.85, mc=-.35, mw=.19, well=.8, blush=.5, ly=-.4)), (A.w(a, "nakal") - .1, ex(eye=1.05, by=.45, ba=1.0, mc=-.45, mw=.19, well=1, tear=.35, blush=.6, ly=-.4)),
                    (tk - .2, ex(eye=.9, by=.2, ba=1.0, mc=-.5, mw=.19, well=1, tear=.8, blush=.6, ly=.4)), (tk + .3, ex(eye=1.02, by=.5, ba=1.05, mc=-.5, mw=.19, well=1, tear=1, blush=.7, ly=-.4)))
            g = Actor(S, 700, f=-1, y=GY, e=e).hands(-2, -1, F=(20, 60), B=(26, 62)).body(-2, -1, nod=-.35).body(tk - .3, tk + .1, nod=-.1).body(tk + .1, tk + .5, nod=-.45)

            def tali(q, j):                                          # she holds the straps of her school bag
                for sg in (-1, 1):
                    q.drawPath(quad((j.sh[0] + sg * 15, j.sh[1] + 4), (j.sh[0] + sg * 20, j.sh[1] + 26), (j.sh[0] + sg * 17, j.sh[1] + 50)), P(INK, 1, 10))
                    q.drawPath(quad((j.sh[0] + sg * 15, j.sh[1] + 4), (j.sh[0] + sg * 20, j.sh[1] + 26), (j.sh[0] + sg * 17, j.sh[1] + 50)), P("#3f9fd6", 1, 5))
            g.draw(c, t, A.talk(a, t), turn=-.24, mid=tali)
        vignette(c, .50)
        return
    u, D = t - te - .12, d - te - .12                                # no answer, only arms
    k = smooth(u / D)
    cx, cy, z = lerp(600, 596, k), lerp(1030, 1044, k), lerp(1.95, 2.16, k)
    dewan_pagi(c, cx, cy, z, t)
    full(c, "#27344e", .18)
    with cam(c, cx, cy, z):
        close = ss(u, .05, .75)
        gx = 650 - 22 * close
        pg = pose(x=gx, y=GY + 14, s=SK, f=-1, lean=4 + 8 * close, tilt=-12 * close, nod=.35 * close, aF=(lerp(20, 50, close), lerp(70, 30, close)), aB=(lerp(16, 46, close), lerp(90, 22, close)))
        pm = pose(x=528, y=GY + 8, s=1.18, f=1, seat="simpuh", lean=4 + 5 * close, nod=.25 + .35 * close, tilt=3 + 6 * close, aF=(56, 60), aB=(62, 44))
        reach(pm, "F", (gx + 18, GY - 116 + 10 * math.sin(t * 2.4) * close), close)
        reach(pm, "B", (gx + 4, GY - 190), close)
        contact(c, 552, 1.6, GY + 10, .30, 100)
        contact(c, gx, .8, GY + 18, .28, 90)
        em = ekf(u, (0, ex(eye=.95, by=.3, ba=1, mc=-.5, mw=.26, well=1, tear=.7, blush=.5, lx=.5)), (.55, ex(happy=-1.15, ba=1.05, mc=-.65, mw=.30, tear=1, blush=.7)))
        eg = ekf(u, (0, ex(eye=.95, by=.4, ba=1, mc=-.5, mw=.19, well=1, tear=1, blush=.6)), (.6, ex(happy=-1.15, ba=1, mc=-.45, mw=.18, tear=1, blush=.8)))

        def pack(q, j):
            q.save()
            q.translate(j.sh[0] + 25, j.sh[1] - 2)
            q.rotate(-10)
            beg_sekolah(q, 0, 0, .56)
            q.restore()
        jm = person(c, "wife_masak", pm, em, t, 1, over=lebam)
        person(c, S, pg, eg, t, 3, under=pack)
        arm_top(c, jm, LOOKS["wife_masak"])
    vignette(c, .52)


# ================================================================= one bag, one child
def beg_buka(c, x, y, s=1.0):
    """The old bag from above, wide open; clothes can be drawn between its two halves: returns nothing, call beg_bibir() afterwards."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    soft_shadow(c, 0, 250, 420, 60, .40)
    r = skia.Rect.MakeLTRB(-330, -210, 330, 230)
    c.drawRoundRect(r, 90, 90, P("#9c7650"))
    c.drawRoundRect(r, 90, 90, P(INK, 1, 13))
    r = skia.Rect.MakeLTRB(-284, -166, 284, 186)
    c.drawRoundRect(r, 74, 74, P(shader=lin((0, -166), (0, 186), ["#3a271c", "#5a3d2a"])))
    c.drawRoundRect(r, 74, 74, P(INK, 1, 9))
    c.restore()


def beg_bibir(c, x, y, s=1.0):
    """The front edge of the open bag with its handle and the blue patch, in front of the clothes."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    q = skia.Path()
    q.moveTo(-330, 40)
    q.cubicTo(-200, 104, 200, 104, 330, 40)
    q.lineTo(330, 150)
    q.quadTo(326, 246, 232, 250)
    q.lineTo(-232, 250)
    q.quadTo(-326, 246, -330, 150)
    q.close()
    shape(c, q, "#a37c55", INK, 13, shader=lin((0, 60), (0, 250), ["#b08860", "#84603f"]))
    for x_ in (-190, 190):
        c.drawLine(x_, 88, x_ * 1.02, 246, P("#7a5236", 1, 42, "butt"))
        c.drawLine(x_ - 21, 88, x_ * 1.02 - 21, 246, P(INK, .7, 5))
        c.drawLine(x_ + 21, 88, x_ * 1.02 + 21, 246, P(INK, .7, 5))
    hd = spline([(-190, 104), (-150, 190), (0, 226), (150, 190), (190, 104)])
    c.drawPath(hd, P(INK, 1, 40))
    c.drawPath(hd, P("#8f623f", 1, 23))
    rect(c, 226, 116, 74, 70, "#6f8fae")
    for i in range(6):
        c.drawLine(230 + i * 13, 108, 230 + i * 13, 124, P("#f4ead6", 1, 5))
        c.drawLine(230 + i * 13, 178, 230 + i * 13, 194, P("#f4ead6", 1, 5))
    c.restore()


def lipatan(c, x, y, w, h, col, ang=0.0, corak_=None):
    """A folded piece of clothing."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    for i, dy in enumerate((h * .26, 0)):
        r = skia.Rect.MakeXYWH(-w / 2 + i * 3, -h / 2 + dy, w - i * 6, h * .8)
        c.drawRoundRect(r, 20, 20, P(shade(col, -.12 + .12 * i)))
        if corak_ and i:
            c.save()
            c.clipRect(r)
            rr = random.Random(int(w))
            for _ in range(16):
                c.drawCircle(rr.uniform(-w / 2, w / 2), rr.uniform(-h / 2, h / 2), 7, P(corak_, .8))
            c.restore()
        c.drawRoundRect(r, 20, 20, P(INK, 1, 9))
    c.drawPath(quad((-w * .36, -h * .10), (0, h * .02), (w * .34, -h * .12)), P(shade(col, -.35), .6, 6))
    c.restore()


def selimut_dekat(c):
    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80), P(shader=lin((0, 0), (W, H), ["#aebcec", "#8c9ed6"])))
        for i in range(-2, 9):
            k.drawPath(quad((i * 190, -80), (i * 190 + 40, 900), (i * 190 - 30, H + 80)), P("#6f80bc", .45, 8))
            k.drawPath(quad((-80, i * 260), (500, i * 260 + 36), (W + 80, i * 260 - 20)), P("#6f80bc", .45, 8))
    baked(c, "s3_selimut_dekat", base)


def beg_isi(c, t, d):
    """Into the bag: clothes for the child, the school shoes. The gold he gave her stays on the bed."""
    k = smooth(t / d)
    z = lerp(1.0, 1.08, k)
    with cam(c, 540, 960, z):
        selimut_dekat(c)
        soft_shadow(c, 830, 500, 170, 90, .28)
        before.rantai(c, 700, 420, 960, 110, 1, 17)                  # left behind
        c.drawPath(spline([(700, 420), (720, 330), (840, 290), (950, 330), (960, 420)]), P(INK, 1, 32))
        c.drawPath(spline([(700, 420), (720, 330), (840, 290), (950, 330), (960, 420)]), P("#ffcf4d", 1, 17))
        c.drawPath(spline([(700, 420), (720, 330), (840, 290), (950, 330), (960, 420)]), P("#fff3c4", .8, 5))
        sparkle(c, 760, 350, 26 * bump(t, .1, .4, .5, .9), .9)
        beg_buka(c, 500, 1010, 1.16)
        lipatan(c, 420, 960, 300, 200, "#7b8198", -4, "#cfd4e6")
        put = min(.62, d * .42)
        a = ease_out(prog(t, 0, put), 2)
        for (x, y, w, h, col, an, dot), t0 in (((590, 980, 270, 190, "#ffbe4f", 7, None), 0.0),):
            yy = lerp(420, y, a)
            lipatan(c, lerp(x + 60, x, a), yy, w, h, col, an + 14 * (1 - a), dot)
            off = ss(t, put + .10, put + .60)
            hx, hy = lerp(lerp(x + 60, x, a) + 120, 1340, off), lerp(yy + 10, 700, off)
            big_hand(c, (hx + 720, hy - 640), (hx, hy), 84, ("#7b8198", .44))
            hx, hy = lerp(lerp(x + 60, x, a) - 120, -260, off), lerp(yy + 16, 560, off)
            big_hand(c, (hx - 760, hy - 560), (hx, hy), 84, ("#7b8198", .44))
        beg_bibir(c, 500, 1010, 1.16)
    vignette(c, .40)


def dua_tangan(c, t, d):
    """A small hand slips into a big one."""
    k = smooth(t / d)
    z = lerp(1.0, 1.10, k)
    baked(c, "s3_tangan_bg", lambda q: before.dewan(q, 640, 980, 1.9, 0, False, door=False), blur=14)
    full(c, "#3a4560", .22)
    with cam(c, 540, 940, z):
        go = min(.55, d * .45)
        a = ease_out(prog(t, 0, go), 2.4)
        grip = bump(t, go, go + .18, go + .30, go + .60)
        x0, y0 = 600, 900                                            # her open hand waits
        c.drawLine(1010, -160, x0 + 60, y0 - 80, P(INK, 1, 170))
        c.drawLine(1010, -160, x0 + 190, y0 - 300, P("#7b8198", 1, 146))
        c.drawLine(x0 + 150, y0 - 236, x0 + 60, y0 - 80, P(INK, 1, 118))
        c.drawCircle(x0, y0, 118 + 4 * grip, P(INK))
        c.drawCircle(x0, y0, 94 + 4 * grip, P(SKIN))
        x1, y1 = lerp(120, x0 - 74 + 8 * grip, a), lerp(1660, y0 + 84 - 9 * grip, a)                      # the child's hand comes from below
        big_hand(c, (x1 - 360, y1 + 860), (x1, y1), 72 - 3 * grip, ("#f4f6fb", .34))
    vignette(c, .46)


def tiang_kosong(c, t, d, hilang):
    """The bed by day. Yesterday the umbrella stood over it."""
    k = smooth(t / d)
    cx, cy, z = lerp(604, 616, k), lerp(1010, 1000, k), lerp(1.26, 1.36, k)
    bilik(c, cx, cy, z, t, False)
    with cam(c, cx, cy, z):
        cahaya_pagi(c, t, .8)
        katil(c, False, None)
        selimut(c, 0, False, 0)
        a = .55 * (1 - ss(t, .15, 1.0))                              # what the eye still expects to see there
        if a > .02:
            with layer(c, a, cf=tint(.9, .9, 1.0, sat=.35, add=(.10, .10, .12))):
                c.save()
                c.clipRect(skia.Rect.MakeLTRB(-300, -300, W + 300, 900))
                umbrella(c, *TIANG, "old", op=1, pole=150)
                c.restore()
        w = Actor(M, 838, f=-1, y=GY + 34, e=ex(eye=1.05, by=.3, ba=.8, mc=-.2, mw=.22, well=.6, lx=.3, blush=.3)).hands(-2, -1, B=(18, 116), F=Wd(716, 906))
        w.hold("B", lambda q, x, y: beg(q, x, y - 4, .84))
        w.feel(hilang, ex(eye=.86, by=.1, ba=.95, mc=-.45, mw=.24, well=1, tear=.4, lx=.3, ly=.5, blush=.35)).body(hilang, hilang + .6, nod=.45)
        g = Actor(S, 902, f=-1, y=GY + 56, e=ex(eye=1.0, by=.2, ba=.9, mc=-.35, mw=.18, well=.8, blush=.4, ly=-.2)).hands(-2, -1, F=(26, 66), B=(20, 70)).body(-2, -1, nod=-.2)
        w.draw(c, t, **mira())
        g.draw(c, t, under=lambda q, j: (q.save(), q.translate(j.sh[0] + 25, j.sh[1] - 2), q.rotate(-7), beg_sekolah(q, 0, 0, .56), q.restore()))
    vignette(c, .46)


def kemas(c, t, d, A):
    a = "n12"
    t1, t2, t3 = A.w(a, "Satu") - .16, A.w(a, "seorang") - .16, A.w(a, "tapi") - .16
    if t < t1:                                                       # the tears stop
        cx, cy, z = face_push(t, t1, 540, 1.1, (2.75, 3.15), y=820, seed=271)
        dewan_pagi(c, cx, cy, z, t, blur=7)
        full(c, "#27344e", .18)
        with cam(c, cx, cy, z):
            tn = A.w(a, "aku") - .1
            w = Actor("wife_masak", 540, f=1, e=ex(happy=-1.0, ba=1.0, mc=-.55, mw=.28, tear=1, blush=.6)).hands(-2, -1, F=(20, 90), B=(24, 92)).body(-2, -1, nod=.6).body(tn - .4, tn + .2, nod=-.05)
            w.feel(tn - .35, ex(eye=1.0, lid=-.10, ba=-.15, by=.05, mc=-.12, mw=.22, well=.9, blush=.35), .5)
            w.draw(c, t, shadow=0, turn=.10, **mira())
        vignette(c, .50)
    elif t < t2:
        beg_isi(c, t - t1, t2 - t1)
    elif t < t3:
        dua_tangan(c, t - t2, t3 - t2)
    else:
        tiang_kosong(c, t - t3, d - t3, A.w(a, "hilang") - t3 - .1)


# ================================================================= the front door, cut open like a doll's house
DL, DR, DTOP, DBOT = 520, 556, 690, 1298                             # the door seen from its edge


def ambang(c, cx, cy, z, t, terang=0.0, blur=0):
    """Left: his hall, dim. Right: the porch and the garden. Between them the wall, cut through. terang 0..1: daylight falls in."""
    def far(k):
        sky(k, ["#a9c0d2", "#cfdce0", "#f3ead4"], [0, .6, 1], y1=1150)
        glow(k, 900, 700, 800, "#fff0c0", .40)
        for i in range(7):
            r = random.Random(80 + i)
            cloud(k, r.uniform(300, W + MX), r.uniform(60, 620), r.uniform(.8, 1.7), "#f4f5f2", .95)
        hills(k, 1080, 110, "#a9c3b4", 5)
        for i in range(4):
            palm(k, 620 + i * 190, 1150, 330 + 60 * (i % 2), "#86ab8c", "#8d8a76", 20 - i * 9, i + 2)

    def base(k):
        x0 = 538                                                     # ---- outside
        for i in range(8):
            r = random.Random(820 + i)
            bush(k, 640 + i * 96, 1204, r.uniform(1.0, 1.4), r.choice(["#5f9a5e", "#6ba868", "#548e56"]), i + 50)
        k.drawRect(skia.Rect.MakeLTRB(x0, 1190, W + MX, H + MY), P(shader=lin((0, 1190), (0, H), ["#8cb673", "#6f9d5a", "#557f45"], [0, .3, 1])))
        k.drawPath(poly([(x0, 1190), (1010, 1190), (1190, H + MY), (x0, H + MY)]), P(shader=lin((0, 1190), (0, H), ["#efe6d3", "#cdbfa4", "#a3957a"], [0, .35, 1])))   # porch floor
        for i in range(1, 7):
            k.drawLine(540 + i * 78, 1190, 540 + i * 108, H + MY, P("#a89a7f", .7, 4))
        for y in (1236, 1310, 1424, 1600, 1860):
            k.drawLine(x0, y, 1010 + (y - 1190) * .22, y, P("#a89a7f", .7, 4))
        k.drawLine(x0, 1190, W + MX, 1190, P(INK, .8, 4))
        k.drawLine(1010, 1190, 1190, H + MY, P(INK, .8, 5))
        x = 1000                                                     # a pillar of the porch, and its beam
        k.drawRect(skia.Rect.MakeXYWH(x - 34, 330, 68, 866), P(shader=lin((x - 34, 0), (x + 34, 0), ["#f3ead8", "#dccfb8", "#b5a88e"])))
        k.drawRect(skia.Rect.MakeXYWH(x - 34, 330, 68, 866), P(INK, 1, 6))
        for y, h, w in ((1150, 48, 96), (330, 34, 96)):
            rect(k, x - w / 2, y, w, h, "#f3ecde")
            k.drawRect(skia.Rect.MakeXYWH(x - w / 2, y, w, h), P(INK, 1, 6))
        rect(k, x0, 190, 700, 140, "#ece3d1")
        k.drawRect(skia.Rect.MakeLTRB(x0, -MY, x0 + 740, 190), P(shader=lin((0, -MY), (0, 190), ["#8a6a5a", "#a88270"])))
        for i in range(9):
            k.drawLine(x0 + i * 84, -MY, x0 + 30 + i * 84, 190, P("#6d5145", .6, 5))
        k.drawRect(skia.Rect.MakeLTRB(x0, 190, x0 + 740, 330), P(INK, 1, 6))
        for x, s_ in ((640, 1.0),):                                  # a pot with a plant beside the door
            q = poly([(x - 34, 1120), (x + 34, 1120), (x + 24, 1194), (x - 24, 1194)])
            for i in range(9):
                an = -math.pi / 2 + (i - 4) * .27
                k.drawPath(quad((x, 1122), (x + math.cos(an) * 60, 1122 + math.sin(an) * 80), (x + math.cos(an) * 96, 1122 + math.sin(an) * 104)), P("#4d8a4f" if i % 2 else "#69a562", 1, 13))
            shape(k, q, "#c9704a", INK, 6)
        x1 = 538                                                     # ---- inside
        k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, x1, 1184), P(shader=lin((0, -MY), (0, 1184), ["#66738c", "#8390a6", "#95a1b3"], [0, .55, 1])))
        for x, w in ((-MX, 330), (118, 190), (326, 190)):
            for y0, h0 in ((330, 560), (930, 206)):
                r0 = skia.Rect.MakeXYWH(x + 14, y0, w - 28, h0)
                k.drawRect(r0, P("#5d697f", .8, 11))
                k.drawRect(r0, P("#b9c3d2", .7, 4))
        rect(k, -MX, 218, x1 + MX, 52, "#a9b4c5")
        for y in (218, 246, 270):
            k.drawLine(-MX, y, x1, y, P(INK, 1, 4.6 if y != 246 else 2.6))
        rect(k, -MX, 1140, x1 + MX, 44, "#a9b4c5")
        k.drawLine(-MX, 1140, x1, 1140, P(INK, 1, 5))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1184, x1, H + MY), P(shader=lin((0, 1184), (0, H), ["#8f9bb0", "#75819a", "#4d566c"], [0, .35, 1])))
        for i in range(1, 11):
            k.drawLine(540 - i * 82, 1184, 540 - i * 150, H + MY, P("#ffffff", .20, 4))
        for y in (1236, 1310, 1424, 1600, 1860):
            k.drawLine(-MX, y, x1, y, P("#ffffff", .20, 4))
        k.drawLine(-MX, 1184, x1, 1184, P(INK, 1, 5))
        w0, w1 = 506, 570                                            # ---- the wall between them, cut
        k.drawRect(skia.Rect.MakeLTRB(w0, -MY, w1, DTOP), P(shader=lin((w0, 0), (w1, 0), ["#cfc4b0", "#e5dcc9", "#bdb19a"])))
        k.save()
        k.clipRect(skia.Rect.MakeLTRB(w0, -MY, w1, DTOP))
        for i in range(26):
            y = -MY + 6 + i * 32
            k.drawLine(w0, y, w1, y, P("#a3957c", .9, 5))
            x_ = lerp(w0, w1, .36 if i % 2 else .68)
            k.drawLine(x_, y, x_, y + 32, P("#a3957c", .9, 5))
        k.restore()
        k.drawRect(skia.Rect.MakeLTRB(w0, -MY, w1, DTOP), P(INK, 1, 7))
        rect(k, w0 - 8, DTOP - 30, w1 - w0 + 16, 32, "#8a5a46")
        k.drawRect(skia.Rect.MakeXYWH(w0 - 8, DTOP - 30, w1 - w0 + 16, 32), P(INK, 1, 6))
        q = poly([(512, 1184), (564, 1184), (572, H + MY), (504, H + MY)])          # threshold
        k.drawPath(q, P("#6b4334"))
        k.drawPath(q, P(INK, 1, 6))

    with cam(c, cx, cy, z, par=.35):
        bg(c, ("s3_ambang_jauh", blur), far, blur=blur)
    with cam(c, cx, cy, z):
        bg(c, ("s3_ambang", blur), base, blur=blur)
        if terang > .01:
            c.drawPath(poly([(512, 700), (512, 1290), (120, 1560), (-260, 1560), (-260, 1184), (180, 1184)]), P(shader=lin((512, 0), (-200, 0), [C("#fff2cc", .75 * terang), C("#fff2cc", 0)])))


def daun_pintu(c, t, buka=0.0, jolt=0.0, kunci=True, goyang=0.0, slot=1.0):
    """The door of the cut house. buka 0..1: it swings out into the light; jolt: px it gives way under a blow; kunci: hasp and padlock are on it."""
    if buka > .02:
        a = buka * math.pi / 2 * .97
        w = 236
        x1 = DR - 6 + w * math.sin(a)
        ya, yb = lerp(DTOP, DTOP + 24, math.sin(a)), lerp(DBOT, 1226, math.sin(a))
        q = poly([(DL + 14, DTOP + 24), (x1, ya), (x1, yb), (DL + 14, 1226)])
        shape(c, q, "#6b4334", INK, 6, shader=lin((DL, 0), (x1, 0), ["#4a2c23", "#7a4d3b"]))
        for y0, y1 in ((.07, .50), (.60, .93)):
            m = lambda u, v: (lerp(DL + 14, x1, u), lerp(lerp(DTOP + 24, ya, u), lerp(1226, yb, u), v))
            g = poly([m(.16, y0), m(.84, y0), m(.84, y1), m(.16, y1)])
            c.drawPath(g, P("#cfe3ee" if y0 < .3 else "#865441", 1))
            if y0 < .3:
                for i in range(1, 4):
                    c.drawLine(*m(.16 + .17 * i, y0), *m(.16 + .17 * i, y1), P("#1a1b24", 1, 7))
            c.drawPath(g, P(INK, 1, 5))
        return
    x = jolt
    r = skia.Rect.MakeLTRB(DL + x, DTOP, DR + x, DBOT)
    c.drawRect(r, P(shader=lin((DL + x, 0), (DR + x, 0), ["#5b382b", "#8a5a46", "#6b4334"], [0, .5, 1])))
    for y in (760, 900, 1080, 1210):
        c.drawLine(DL + x + 7, y, DL + x + 10, y + 70, P("#3a211a", .5, 3))
    c.drawRect(r, P(INK, 1, 6.5))
    c.drawPath(spline([(DL + x - 2, 992), (DL + x - 20, 990), (DL + x - 22, 1012)]), P(INK, 1, 13))              # handle, inside
    c.drawPath(spline([(DL + x - 2, 992), (DL + x - 20, 990), (DL + x - 22, 1012)]), P("#f0c95c", 1, 6))
    if kunci:                                                        # hasp and padlock, outside
        rect(c, DR + x, 962, 12, 56, "#aab4c6", r=4)
        c.drawRoundRect(skia.Rect.MakeXYWH(DR + x, 962, 12, 56), 4, 4, P(INK, 1, 5))
        c.drawPath(spline([(DR + x + 10, 978), (DR + x + 26, 978), (DR + x + 26, 996), (DR + x + 10, 996)]), P(INK, 1, 10))
        c.drawPath(spline([(DR + x + 10, 978), (DR + x + 26, 978), (DR + x + 26, 996), (DR + x + 10, 996)]), P("#c9d2e0", 1, 4.4))
        c.save()
        c.translate(DR + x + 22, 988)
        c.rotate(goyang)
        gembok(c, 0, 36, .27)
        c.restore()


GELAP = tint(.80, .82, .94, sat=.90)                                 # people on the dark side of the door


def bangku(c, x, y, s=1.0, ang=0.0, kaki=3):
    """A heavy wooden stool, (x, y) = the middle of its seat, legs down. kaki: how many legs it still has."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for i, (a, b) in enumerate(((-38, -50), (38, 50), (0, 4))[:kaki]):
        c.drawLine(a, 10, b, 104, P(INK, 1, 21))
        c.drawLine(a, 10, b, 104, P("#a8703f", 1, 11))
    if kaki > 2:
        c.drawLine(-44, 62, 44, 62, P(INK, 1, 14))
        c.drawLine(-44, 62, 44, 62, P("#8a5a33", 1, 6))
    r = skia.Rect.MakeLTRB(-64, -14, 64, 16)
    c.drawRoundRect(r, 9, 9, P(shader=lin((0, -14), (0, 16), ["#d39a5e", "#a8703f"])))
    c.drawRoundRect(r, 9, 9, P(INK, 1, 6))
    c.restore()


def habuk(c, t, t0, x, y, n=16, w=60, seed=0):
    """Dust that a blow shakes out of the wall at (x, y)."""
    for i in range(n):
        r = random.Random(seed * 53 + i)
        u = t - t0 - r.uniform(0, .12)
        if 0 < u < 1.5:
            px, py = x + r.uniform(-w, w) + 16 * math.sin(u * 5 + i), y + 240 * u * u + r.uniform(0, 30) * u
            c.drawCircle(px, py, r.uniform(2.5, 6), P("#efe6d3", .85 * (1 - u / 1.5)))


def ketuk(c, t, d, t0):
    """Her fist on the wood, from very near."""
    hits = [t0 + i * .27 for i in range(4)]
    sh = sum(9 * math.exp(-16 * (t - h)) * (t > h) for h in hits)
    z = lerp(1.0, 1.06, smooth(t / d))
    with cam(c, 540 + sh, 960 + sh * .6, z):
        def base(k):
            k.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80), P(shader=lin((0, 0), (W, 0), ["#4a2c23", "#6b4334", "#3f251d"], [0, .5, 1])))
            for i in range(9):
                x = i * 140 - 40
                k.drawLine(x, -80, x, H + 80, P("#2b1812", .9, 8))
                rr = random.Random(i)
                for j in range(3):
                    xx = x + rr.uniform(24, 116)
                    k.drawPath(quad((xx, -80), (xx + rr.uniform(-20, 20), 900), (xx + rr.uniform(-12, 12), H + 80)), P("#38201a", .6, 5))
            r = skia.Rect.MakeLTRB(150, -100, 930, 560)
            k.drawRect(r, P("#7a4d3b", 1, 22))
            k.drawRect(r, P(INK, .9, 7))
            r = skia.Rect.MakeLTRB(150, 1400, 930, H + 100)
            k.drawRect(r, P("#7a4d3b", 1, 22))
            k.drawRect(r, P(INK, .9, 7))
        baked(c, "s3_ketuk", base)
        glow(c, 160, 700, 700, "#9fb0d6", .22)
        x, y = 560, 940
        near = max([math.exp(-((t - h) / .055) ** 2) for h in hits] + [0])
        for h in hits:
            u = t - h
            if 0 < u < .34:
                for i in range(8):
                    a = i * math.pi / 4 + .3
                    r0, r1 = 120 + 260 * u, 150 + 420 * u
                    c.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), P("#ffe9c0", .8 * (1 - u / .34), 11))
        hx, hy = x - 90 * (1 - near), y + 70 * (1 - near)
        soft_shadow(c, x + 20, y + 60, 130, 60, .22 + .3 * near)
        big_hand(c, (hx - 700, hy + 900), (hx, hy), 116, ("#7b8198", .42))
    vignette(c, .55)


def hentam(c, t, d, A):
    a = "n13"
    k1, k2, k3 = A.w(a, "ketuk"), A.w(a, "hentam"), A.w(a, "Pintu")
    t1, t2, t3 = A.w(a, "Aku", n=2) - .14, A.w(a, "Aku", n=3) - .14, k3 - .16
    if t < t1:                                                       # she pushes with all her weight
        k = smooth(t / t1)
        cx, cy, z = lerp(452, 462, k), 1010, lerp(1.80, 1.92, k)
        p = .5 + .5 * math.sin(t * 7.5)
        ambang(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            with layer(c, cf=GELAP):
                w = Actor(M, 396, f=1, y=GY, e=ex(happy=-1.1, ba=-.5, mc=-.5, mw=.30, sweat=.6, blush=.5)).body(-2, -1, lean=15, nod=.55)
                w.hands(-2, -1, F=Wd(DL - 7 + 1.6 * p, 988), B=Wd(DL - 7 + 1.6 * p, 942))
                g = Actor(S, 262, f=1, y=GY + 14, e=FEAR).hands(-2, -1, F=(44, 22), B=(38, 28))
                g.draw(c, t, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
                beg(c, 196, 1118, .84)
                w.draw(c, t, lean=14 + 3 * p, **mira())
            daun_pintu(c, t, jolt=1.6 * p, goyang=4 * math.sin(t * 15))
        vignette(c, .46)
    elif t < t2:
        ketuk(c, t - t1, t2 - t1, max(.10, k1 - t1 - .12))
    elif t < t3:                                                     # and then with a stool
        u, D = t - t2, t3 - t2
        h1, h2 = max(.42, k2 - t2 + .10), A.w(a, "hati") - t2 + .10
        blow = lambda h: 15 * math.exp(-9 * (u - h)) * (u > h)
        sh = blow(h1) + 1.5 * blow(h2)
        cx, cy, z = lerp(424, 438, smooth(u / D)) + sh * math.sin(u * 83), 985 + sh * math.cos(u * 71), lerp(1.50, 1.62, smooth(u / D))
        ambang(c, cx, cy, z, t)

        def ayun(q):                                                 # 0 = drawn back, 1 = on the door
            v = 0
            for h in (h1, h2):
                v = max(v, ease_in(prog(q, h - .26, h), 1.6) * (1 - ss(q, h + .10, h + .46)))
            return v
        with cam(c, cx, cy, z):
            with layer(c, cf=GELAP):
                v = ayun(u)
                e = ex(eye=1.0, lid=-.25, ba=-.75, mc=-.55, mw=.32, mo=.55 * v, well=.8, tear=.5, blush=.55)
                w = Actor(M, 388, f=1, y=GY, e=e)
                fa = lambda q: (lerp(-34, 94, ayun(q)), lerp(100, 82, ayun(q)))    # at the height of her waist: her face stays free
                fb = lambda q: (lerp(-24, 100, ayun(q)), lerp(40, 22, ayun(q)))
                w.hands(-2, -1, F=fa, B=fb)
                left = 3 if u < h2 else 2
                w.draw(c, u, lean=lerp(-11, 15, v), nod=lerp(-.1, .35, v), over=lambda q, j: (lebam(q, j), bangku(q, (j.hF[0] + j.hB[0]) / 2 + 4, (j.hF[1] + j.hB[1]) / 2, .86, lerp(97, 90, v), left)))
                rig.hand_draw(c, w.j.hF, w.j.s)
                rig.hand_draw(c, w.j.hB, w.j.s)
                g = Actor(S, 158, f=1, y=GY + 18, e=ex(happy=-1.2, ba=1, mc=-.5, mw=.2, blush=.4)).hands(-2, -1, F=(12, -56), B=(-10, -58)).body(-2, -1, nod=.5)
                g.draw(c, u, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
            if u > h2:                                               # one leg of the stool flies back into the room
                q = u - h2
                c.save()
                c.translate(DL - 70 - 400 * q, min(GY + 30, 1036 - 120 * q + 1200 * q * q))
                c.rotate(-620 * min(q, .62))
                c.drawLine(-44, 0, 44, 0, P(INK, 1, 19))
                c.drawLine(-44, 0, 44, 0, P("#a8703f", 1, 10))
                c.restore()
            for i, h in enumerate((h1, h2)):
                habuk(c, u, h, 538, DTOP - 20, 16, 46, i)
                q = u - h
                if 0 < q < .26:
                    for m in range(7):
                        an = math.pi * (.70 + m * .075)
                        r0, r1 = 26 + 190 * q, 50 + 330 * q
                        c.drawLine(DL + r0 * math.cos(an), 1002 + r0 * math.sin(an), DL + r1 * math.cos(an), 1002 + r1 * math.sin(an), P("#fff0cf", .9 * (1 - q / .26), 8))
            daun_pintu(c, t, jolt=.35 * sh, goyang=16 * sh / 15 * math.sin(u * 30))
        vignette(c, .48)
    else:                                                            # the door has not moved
        u, D = t - t3, d - t3
        k = smooth(u / D)
        cx, cy, z = lerp(480, 470, k), lerp(1000, 960, k), lerp(1.62, 1.30, k)
        ambang(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            with layer(c, cf=GELAP):
                bangku(c, 170, GY + 6, .86, 96, 2)
                pm = pose(x=404, y=GY + 8, s=1.18, f=1, seat="simpuh", lean=12, nod=.75, tilt=6, aF=(52, 70), aB=(56, 40))
                reach(pm, "F", (DL - 9, GY - 150), 1)
                reach(pm, "B", (DL - 9, GY - 214), 1)
                gx = 290
                pg = pose(x=gx, y=GY + 18, s=SK, f=1, lean=6, nod=.1, tilt=5, aF=(60, 40), aB=(30, 60))
                reach(pg, "F", (360, GY - 176), 1)
                contact(c, 428, 1.6, GY + 10, .34, 100)
                contact(c, gx, .8, GY + 20, .28, 90)
                sob = 2.2 * abs(math.sin(u * 6.4)) * ss(u, .1, .5)
                pm["y"] += sob
                person(c, M, pm, ex(happy=-1.15, ba=1.05, mc=-.6, mw=.28, tear=1, blush=.6), t, 1, over=lebam)
                person(c, S, pg, ex(eye=.95, by=.25, ba=1.0, mc=-.45, mw=.19, well=1, tear=.7, blush=.5, ly=.4), t, 3,
                       under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
            daun_pintu(c, t, goyang=2.5 * math.sin(u * 3) * math.exp(-u))
        vignette(c, .56)


# ================================================================= somebody hears her
def pagar_pokok(c, key, x0, x1, y0, y1, blur=0):
    """A clipped hedge."""
    def f(k):
        k.translate(-x0 + 60, -y0 + 60)
        r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        rr = random.Random(int(x1 - x0))
        n = int((x1 - x0) * (y1 - y0) / 900)
        out = skia.Path()
        out.addRoundRect(r, 34, 34)
        for i in range(int((x1 - x0) / 26)):                         # small leaves break the outline
            out.addCircle(x0 + 16 + i * 26, y0 + 4 + rr.uniform(-4, 4), 15)
        out = skia.Simplify(out)
        k.drawPath(out, P(shader=lin((0, y0), (0, y1), ["#7dba6f", "#548e56", "#3c6e48"], [0, .45, 1])))
        k.save()
        k.clipPath(out, doAntiAlias=True)
        for i in range(n):
            x, y = rr.uniform(x0, x1), rr.uniform(y0 - 10, y1)
            q = (y - y0) / (y1 - y0)
            col = mixc(rr.choice(["#94cf7c", "#7dba6f", "#a7da86"]), rr.choice(["#3f744b", "#35633f"]), clamp(q * .9 + rr.uniform(-.2, .3)))
            k.save()
            k.translate(x, y)
            k.rotate(rr.uniform(0, 180))
            oval(k, 0, 0, 13, 7, col, .85)
            k.restore()
        k.restore()
        k.drawPath(out, P(INK, 1, 7))
    baked(c, key, f, x0 - 60, y0 - 60, x1 - x0 + 120, y1 - y0 + 120, blur=blur)


def gunting(c, x, y, s=1.0, ang=0.0, buka=.5):
    """Hedge shears; (x, y) = the pivot, the blades point to the left at ang 0, handles to the right. buka 0..1: how far open."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (-1, 1):
        c.save()
        c.rotate(sg * lerp(2.5, 19, buka))
        q = poly([(8, -8), (-120, -3 if sg > 0 else -12), (-128, 4 if sg > 0 else -4), (8, 10)])
        shape(c, q, "#dfe5ee", INK, 4.6)
        c.drawLine(0, 0, 56, 0, P(INK, 1, 13))
        c.drawLine(0, 0, 56, 0, P("#8f9bb2", 1, 6))
        c.drawLine(54, 0, 108, 0, P(INK, 1, 21))
        c.drawLine(54, 0, 108, 0, P("#d98a3a", 1, 12))
        c.restore()
    c.drawCircle(0, 0, 9, P("#c9d2e0"))
    c.drawCircle(0, 0, 9, P(INK, 1, 4.4))
    c.restore()


def cangkul(c, x, y, s=1.0, ang=0.0, a=0.0):
    """A hoe; (x, y) = a point on its shaft 90 px below the upper end, blade at the lower end (ang 0 = upright)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.drawLine(0, -90, 0, 236, P(INK, 1, 17))
    c.drawLine(0, -90, 0, 236, P("#b98350", 1, 9))
    q = poly([(-13, 222), (12, 216), (66, 252), (52, 268), (-10, 250)])
    shape(c, q, "#a9b3c3", INK, 5.4)
    c.drawLine(22, 232, 58, 257, P("#eef2f8", .9, 4))
    c.restore()


JERIT = ex(eye=1.0, by=.15, ba=.95, mc=-.45, mw=.34, mo=.55, well=1, tear=.8, blush=.6)


def tingkap_luar(k):
    """The barred window of the hall, seen from the garden; the sill at y = 1012."""
    k.drawRect(skia.Rect.MakeLTRB(-MX, -MY, W + MX, H + MY), P(shader=lin((0, -MY), (0, H), ["#cfc5b2", "#eee6d6", "#d9cfbb"], [0, .5, 1])))
    for i in range(24):
        y = -MY + i * 96
        k.drawLine(-MX, y, W + MX, y, P("#b9ad95", .8, 5))
        for j in range(8):
            x = -MX + j * 220 + (i % 2) * 110
            k.drawLine(x, y, x, y + 96, P("#b9ad95", .7, 5))
    q = arch(300, 470, 480, 542)
    k.drawPath(q, P("#ffffff", .9, 60))
    k.drawPath(q, P(shader=lin((0, 470), (0, 1012), ["#2a3350", "#46536f", "#5c6a86"], [0, .5, 1])))
    k.save()
    k.clipPath(q, doAntiAlias=True)
    for sg in (0, 1):                                                # the red curtain inside
        x = 300 + sg * 480
        w = (1 - 2 * sg)
        k.drawPath(poly([(x, 440), (x + w * 92, 440), (x + w * 70, 760), (x + w * 84, 1020), (x, 1020)]), P("#7a2740"))
        for m in (22, 48, 70):
            k.drawLine(x + w * m, 440, x + w * (m - 6), 1020, P("#4f1629", .7, 7))
    k.restore()


def jeriji_depan(c):
    """The bars in front of the faces, frame and sill."""
    q = arch(300, 470, 480, 542)
    c.save()
    c.clipPath(q, doAntiAlias=True)
    for i in range(1, 6):
        x = 300 + i * 80
        c.drawLine(x, 440, x, 1016, P(INK, 1, 15))
        c.drawLine(x - 3, 440, x - 3, 1016, P("#5c617a", 1, 4.6))
    for y in (640, 850):
        c.drawLine(290, y, 790, y, P(INK, 1, 14))
        c.drawLine(290, y - 3, 790, y - 3, P("#5c617a", 1, 4))
    c.restore()
    c.drawPath(q, P(INK, 1, 12))
    c.drawPath(arch(270, 440, 540, 572), P(INK, .9, 6))
    rect(c, 246, 1012, 588, 42, "#ffffff")
    c.drawRect(skia.Rect.MakeXYWH(246, 1012, 588, 42), P(INK, 1, 6.5))
    c.drawRect(skia.Rect.MakeXYWH(246, 1040, 588, 14), P("#000000", .12))


def tolong(c, t, d, A):
    a = "i04"
    t1 = A.w(a, "Sesiapa") - .14
    if t < t1:                                                       # behind bars
        k = smooth(t / t1)
        cx, cy, z = 540, lerp(880, 870, k), lerp(1.95, 2.16, k)
        cx += 1.6 * math.sin(t * 40) * bump(t, A.s(a), A.s(a) + .1, A.e(a) - .1, A.e(a))
        s0 = A.s(a)
        with cam(c, cx, cy, z):
            bg(c, "s3_tingkap_luar", tingkap_luar)
            c.save()
            c.clipPath(arch(300, 470, 480, 542), doAntiAlias=True)
            pull = bump(t, s0 - .10, s0 + .06, s0 + .30, s0 + .6)
            w = Actor(M, 528, f=1, y=GY, e=ex(eye=1.05, by=.4, ba=.95, mc=-.3, mw=.24, well=1, tear=.6, blush=.5)).feel(s0 - .3, JERIT, .28)
            w.hands(-2, -1, F=Wd(620, 926), B=Wd(460, 918)).body(-2, -1, nod=-.2)
            with layer(c, cf=tint(.90, .92, 1.0)):
                w.draw(c, t, A.talk(a, t), shadow=0, turn=.10, nod=-.2 - .45 * pull, hipx=1.5 * math.sin(t * 34) * pull, **mira())
                g = Actor(S, 672, f=-1, y=GY - 6, e=ex(eye=1.05, by=.4, ba=1, mc=-.4, mw=.19, well=1, tear=.6, blush=.5)).hands(-2, -1, F=Wd(622, 1000), B=Wd(702, 1002)).body(-2, -1, nod=-.3)
                g.draw(c, t, shadow=0, turn=-.18)
            c.restore()
            jeriji_depan(c)
            for h, s_ in ((w.j.hF, w.j.s), (w.j.hB, w.j.s), (g.j.hF, g.j.s), (g.j.hB, g.j.s)):              # fingers round the iron
                rig.hand_draw(c, h, s_)
        vignette(c, .48)
        return
    u, D = t - t1, d - t1                                            # a big house, a small voice
    k = smooth(u / D)
    cx, cy, z = lerp(300, 336, k), lerp(1050, 1030, k), lerp(1.62, 1.34, k)
    with layer(c, cf=tint(.94, .95, .98, sat=.72)):
        before.halaman(c, cx, cy, z, t, "day", 0)
        with cam(c, cx, cy, z):
            q = arch(130, 1020, 150, 216, .5)
            c.save()
            c.clipPath(q, doAntiAlias=True)
            c.drawRect(skia.Rect.MakeXYWH(120, 1010, 170, 236), P(shader=lin((0, 1010), (0, 1240), ["#333d5a", "#55627e"])))
            e = ex(eye=1.0, by=.3, ba=1.0, mc=-.4, mw=.34, mo=.5, well=1, blush=.6)
            wave = lambda q: (30 + 26 * math.sin(q * 9), -96 + 5 * math.sin(q * 18))
            w = Actor(M, 200, f=1, y=1296, s=.50, e=e).hands(-2, -1, F=wave, B=(26, 6))
            w.draw(c, t, A.talk(a, t), shadow=0)
            g = Actor(S, 246, f=-1, y=1296, s=.36, e=FEAR).hands(-2, -1, F=(20, 10), B=(26, 8))
            g.draw(c, t, shadow=0)
            c.restore()
            c.drawPath(q, P(INK, 1, 17))
            c.drawPath(q, P("#ffffff", 1, 11))
            bars(c, 130, 1020, 150, 216, 5, 5.5, curls=False)
            for i, r_ in enumerate((0, .28, .56)):                   # the voice, on its way
                q_ = (u * .9 + r_) % .84 / .84
                a_ = .55 * (1 - q_) * ss(u, 0, .3)
                R_ = 50 + 250 * q_
                c.drawArc(skia.Rect.MakeLTRB(205 - R_, 1120 - R_, 205 + R_, 1120 + R_), -38, 76, False, P("#ffffff", a_, 6))
    hx = lerp(860, 835, k)                                           # in front, out of focus: a straw hat over the hedge
    up = ss(u, D - .95, D - .45)
    with layer(c, imf=skia.ImageFilters.Blur(6, 6)):
        y0 = 1420 - 90 * up
        c.drawRoundRect(skia.Rect.MakeLTRB(hx - 170, y0 + 96, hx + 170, y0 + 520), 90, 90, P("#7f9c63"))
        c.drawRoundRect(skia.Rect.MakeLTRB(hx - 170, y0 + 96, hx + 170, y0 + 520), 90, 90, P(INK, 1, 14))
        c.drawCircle(hx, y0, 118, P("#d8d4cc"))
        c.drawCircle(hx, y0, 118, P(INK, 1, 14))
        oval(c, hx, y0 - 46, 236, 52, "#d9b368")
        c.drawOval(skia.Rect.MakeLTRB(hx - 236, y0 - 98, hx + 236, y0 + 6), P(INK, 1, 14))
        cr = skia.Path()
        cr.moveTo(hx - 118, y0 - 66)
        cr.cubicTo(hx - 112, y0 - 226, hx + 112, y0 - 226, hx + 118, y0 - 66)
        cr.quadTo(hx, y0 - 36, hx - 118, y0 - 66)
        shape(c, cr, "#e6c27a", INK, 14)
        c.drawPath(quad((hx - 116, y0 - 84), (hx, y0 - 52), (hx + 116, y0 - 84)), P("#8a5a33", 1, 20))
    pagar_pokok(c, "s3_pokok_depan", 480, 1200, 1600, 2050, blur=7)
    vignette(c, .44)


TERKEJUT = ex(eye=1.15, by=.55, ba=.45, mc=-.15, mo=.35, mw=.20, blush=.1)


def kebun(c, t, d, A):
    a = "p01"
    t1 = A.w(a, "Puan") - .52
    if t < t1:                                                       # the shears stop in the middle of a cut
        s0 = A.s(a)
        cx, cy, z = push(t, t1, (470, 500), (1.72, 1.90), feet=1300, seed=281)
        ambang_luar(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            stop = max(.36, s0 - .10)
            cut = (.5 + .5 * math.cos(t * 17)) if t < stop else lerp(.5 + .5 * math.cos(stop * 17), .82, ss(t, stop, stop + .12))
            g = Actor(G, 640, f=-1, y=GY, e=SMILE).body(-2, -1, nod=.55, lean=7)
            px, py = 510, 938
            tip = lambda sg: (lambda q: Wd(px + 100 * math.cos(math.radians(lerp(2.5, 19, .5 + .5 * math.cos(min(q, stop) * 17)))), py + sg * 100 * math.sin(math.radians(lerp(2.5, 19, .5 + .5 * math.cos(min(q, stop) * 17))))))
            low = ss(t, stop + .55, stop + 1.0)
            g.hands(-2, -1, F=tip(1), B=tip(-1))
            g.body(stop + .04, stop + .34, nod=-.15, lean=-1).feel(stop + .02, TERKEJUT, .25)
            g.draw(c, t, A.talk(a, t), turn=ekf(t, (0, dict(k=-.62)), (stop, dict(k=-.62)), (stop + .3, dict(k=-.25)))["k"])
            pagar_pokok(c, "s3_pokok", 250, 520, 966, 1312)
            gunting(c, px, py, 1.0, 0, lerp(.5 + .5 * math.cos(min(t, stop) * 17), .5 + .5 * math.cos(stop * 17), 0))
            rig.hand_draw(c, g.j.hF, g.j.s)
            for i in range(14):                                      # clippings
                r = random.Random(i + 70)
                T = .7
                u = (t - r.random() * T) % T
                born = t - u
                if 0 <= born < stop:
                    c.save()
                    c.translate(430 + r.uniform(-50, 40) + r.uniform(-120, 90) * u, 950 - r.uniform(40, 170) * u + 560 * u * u)
                    c.rotate(u * 500 + i * 40)
                    oval(c, 0, 0, 11, 5.5, r.choice(["#7dba6f", "#94cf7c", "#548e56"]))
                    c.restore()
        vignette(c, .40)
        return
    u, D = t - t1, d - t1                                            # he comes to the door and finds the lock
    tk = A.w(a, "dikunci") - t1
    cx, cy, z = lerp(610, 588, smooth(u / D)), lerp(1000, 988, smooth(u / D)), lerp(1.66, 2.02, smooth(u / D))
    ambang(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=GELAP):
            w = Actor(M, 414, f=1, y=GY, e=JERIT).hands(-2, -1, F=Wd(DL - 9, 968), B=Wd(DL - 9, 912)).body(-2, -1, lean=6)
            w.feel(.5, ex(eye=1.1, by=.5, ba=.9, mc=-.1, mo=.2, mw=.22, well=1, tear=.6, blush=.5)).body(.4, .8, nod=-.1)
            w.draw(c, u, **mira())
            g = Actor(S, 316, f=1, y=GY + 14, e=ex(eye=1.05, by=.4, ba=1, mc=-.4, mw=.19, well=1, tear=.6, blush=.5)).hands(-2, -1, F=(56, 10), B=(48, 24))
            g.draw(c, u, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
        o = Actor(G, 872, f=-1, y=GY + 2, e=TERKEJUT).walk(-.55, .62, 668, swing=26).body(-.6, -.3, lean=7).body(.45, .8, lean=1)
        o.hands(max(.70, tk - .35), max(1.10, tk + .10), F=Wd(DR + 34, 1026)).feel(tk + .15, ex(eye=1.0, by=.3, ba=.95, mc=-.45, mw=.24, blush=.1, sweat=.5)).body(tk - .3, tk + .1, nod=.35).body(tk + .55, tk + .95, nod=0)
        o.draw(c, u, A.talk(a, t))
        lift = ss(u, tk + .05, tk + .35)
        daun_pintu(c, t, goyang=-14 * lift + 5 * math.sin(u * 14) * bump(u, tk - .1, tk, tk + .1, tk + .5))
        rig.hand_draw(c, o.j.hF, o.j.s)
    vignette(c, .42)


def ambang_luar(c, cx, cy, z, t):
    """The garden near the house, where he works."""
    taman(c, cx - 900, cy, z, t)


def rayu(c, t, d, A):
    """Two faces, one door between them."""
    a = "i05"
    ta, te = A.w(a, "Anak"), A.e(a)
    k = smooth(t / d)
    cx, cy, z = lerp(536, 526, k), lerp(948, 958, k), lerp(2.15, 2.42, k)
    ambang(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        with layer(c, cf=GELAP):
            g = Actor(S, 330, f=1, y=GY + 14, e=ex(eye=1.0, by=.4, ba=1.0, mc=-.5, mw=.19, well=1, tear=.7, blush=.5)).hands(-2, -1, F=(52, 6), B=(46, 18)).body(-2, -1, lean=5, nod=-.2).body(ta, ta + .4, nod=.35, tilt=8)
            w = Actor(M, 414, f=1, y=GY, e=ex(eye=1.0, by=.45, ba=1.0, mc=-.3, mw=.26, well=1, tear=.7, blush=.5)).hands(-2, -1, F=Wd(DL - 9, 972), B=Wd(DL - 9, 904)).body(-2, -1, lean=5, nod=.05)
            w.body(ta - .15, ta + .25, nod=.45).body(ta + .9, ta + 1.3, nod=0).feel(te - .1, ex(happy=-1.0, ba=1.0, mc=-.5, mw=.25, tear=1, blush=.5))
            g.draw(c, t, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
            w.draw(c, t, A.talk(a, t), **mira())
        o = Actor(G, 668, f=-1, y=GY + 2, e=ex(eye=.95, by=.25, ba=.95, mc=-.40, mw=.23, blush=.1, sweat=.5)).hands(-2, -1, F=Wd(DR + 34, 1026), B=(30, 60)).body(-2, -1, nod=.15, lean=3)
        look = ta + .35                                              # one look back at the gate, then at the lock
        o.feel(look, ex(eye=1.05, by=.35, ba=.85, mc=-.3, mw=.2, lx=-.9, sweat=.8, blush=.1), .3).feel(te - .15, ex(eye=.9, by=.1, ba=.75, mc=-.35, mw=.24, well=.5, ly=.4, blush=.1), .4).body(te - .15, te + .25, nod=.45)
        o.draw(c, t, turn=ekf(t, (0, dict(k=-.62)), (look - .05, dict(k=-.62)), (look + .25, dict(k=.25)), (te - .25, dict(k=.25)), (te + .1, dict(k=-.62)))["k"])
        daun_pintu(c, t, goyang=-14 + 1.5 * math.sin(t * 3))
        rig.hand_draw(c, o.j.hF, o.j.s)
    vignette(c, .46)


# ================================================================= the lock breaks
def pecah(c, t, d, A):
    t1, t2, t3 = 1.30, 3.20, 4.05
    if t < t1:                                                       # he thinks of his job, then of the child
        k = smooth(t / t1)
        cx, cy, z = lerp(742, 734, k), lerp(872, 868, k), lerp(2.75, 3.05, k)
        ambang(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            o = Actor(G, 730, f=-1, y=GY + 2, e=ex(eye=1.05, by=.35, ba=.85, mc=-.3, mw=.2, lx=-.9, sweat=.8, blush=.1)).hands(-2, -1, F=(40, 60), B=(34, 34)).body(-2, -1, nod=0)
            o.hold("F", lambda q, x, y: cangkul(q, x, y, 1.0, 12), where="over")
            o.feel(.52, ex(eye=.95, lid=-.12, ba=-.45, mc=-.22, mw=.24, blush=.1), .3).body(.5, .8, nod=.25)
            o.draw(c, t, turn=ekf(t, (0, dict(k=.35)), (.46, dict(k=.35)), (.78, dict(k=-.62)))["k"])
        vignette(c, .44)
        return
    if t < t2:                                                       # the hoe behind the iron
        u = t - t1
        hit = 1.18
        w1, w2 = bump(u, .34, .50, .56, .74), ease_in(prog(u, .86, hit), 2)
        strain = 26 * w1 + 40 * w2 * (u < hit)
        sh = 22 * math.exp(-7 * max(0, u - hit)) * (u > hit) + 3 * w1
        z = lerp(1.0, 1.10, smooth(u / (t2 - t1)))
        with cam(c, 540 + sh * math.sin(u * 90), 950 + sh * math.cos(u * 77), z):
            pintu_dekat(c)
            c.drawPath(poly([(1140, -60), (1140, 900), (300, H + 60), (-60, H + 60), (-60, 1500)]), P("#fff3cf", .12))
            come = ease_out(prog(u, 0, .28), 2)
            out = u > hit
            fall = max(0, u - hit)
            bx, by = lerp(1200, 470, come), lerp(620, 868, come) + strain * .5
            tilt_ = lerp(-20, -34, come) - strain * .30 - 18 * ss(u, hit, hit + .2)

            def cangkul_besar():
                c.save()
                c.translate(bx, by)
                c.rotate(tilt_)
                c.drawLine(40, 0, 1500, 0, P(INK, 1, 92))
                c.drawLine(40, 0, 1500, 0, P(shader=lin((0, -34), (0, 34), ["#d9a56c", "#a8703f"]), w=66))
                q = poly([(70, -58), (70, 58), (-150, 96), (-172, -70)])
                shape(c, q, "#a9b3c3", INK, 13, shader=lin((-172, 0), (70, 0), ["#e6ebf3", "#8c97a9"]))
                c.drawRoundRect(skia.Rect.MakeLTRB(40, -58, 112, 58), 12, 12, P("#6b7588"))
                c.drawRoundRect(skia.Rect.MakeLTRB(40, -58, 112, 58), 12, 12, P(INK, 1, 11))
                c.restore()
            cangkul_besar()                                          # behind the plate
            c.save()
            c.translate(640 - 30 * fall, 900 + 40 * fall + 2100 * fall * fall)
            c.rotate(-3.2 * strain / 40 - 150 * fall)
            c.translate(0, -strain * .32)
            hasp(c, 0, 0, 1.25)
            gembok(c, 0, 226, 1.45, 0)
            c.drawCircle(0, 0, 26, P(INK))
            c.drawCircle(0, 0, 14, P("#c9d2e0"))
            c.restore()
            if out:
                for i, (x, vx, vy) in enumerate(((375, -520, -900), (453, 160, -1150))):                       # two screws
                    x_, y_ = x + vx * fall, 900 + vy * fall + 2600 * fall * fall
                    c.save()
                    c.translate(x_, y_)
                    c.rotate(fall * 900 + i * 60)
                    c.drawLine(0, 0, 44, 0, P(INK, 1, 24))
                    c.drawLine(0, 0, 44, 0, P("#c9d2e0", 1, 12))
                    c.drawCircle(0, 0, 21, P(INK))
                    c.drawCircle(0, 0, 13, P("#aab4c6"))
                    c.restore()
                for x in (375, 453):                                 # what they leave in the wood
                    c.drawCircle(x, 900, 19, P("#1c1210"))
                    c.drawPath(poly([(x - 34, 908), (x, 884), (x + 30, 912), (x + 4, 926)]), P("#c99a6a", .9))
                    c.drawCircle(x, 902, 13, P("#1c1210"))
            if abs(u - hit) < .30:
                q = u - hit
                if q > 0:
                    for i in range(12):
                        an = i * math.pi / 6 + .2
                        r0, r1 = 90 + 900 * q, 130 + 1500 * q
                        c.drawLine(420 + r0 * math.cos(an), 900 + r0 * math.sin(an), 420 + r1 * math.cos(an), 900 + r1 * math.sin(an), P("#fff3cf", .9 * (1 - q / .30), 13))
            hold = (bx + 760 * math.cos(math.radians(tilt_)), by + 760 * math.sin(math.radians(tilt_)))
            big_hand(c, (hold[0] + 500, hold[1] + 1100), hold, 104, ("#6f8a55", .50))
        flash(c, .5 * math.exp(-10 * max(0, u - hit)) * (u > hit), "#fff3cf")
        vignette(c, .46)
        return
    if t < t3:                                                       # it lies on the step
        u, D = t - t2, t3 - t2
        hit = .20
        z = lerp(1.0, 1.05, u / D)
        sh = 16 * math.exp(-9 * max(0, u - hit)) * (u > hit)
        with cam(c, 540, 960 + sh * math.sin(u * 80), z):
            def lantai(k):
                k.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80), P(shader=lin((0, 0), (0, H), ["#cfc3aa", "#efe6d3", "#bdb097"], [0, .55, 1])))
                for i in range(-3, 10):
                    k.drawLine(540 + (i - 3) * 260, 700, 540 + (i - 3) * 560, H + 80, P("#a3957a", .7, 8))
                for y in (700, 960, 1360):
                    k.drawLine(-80, y, W + 80, y, P("#a3957a", .7, 8))
                k.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, 560), P(shader=lin((0, -80), (0, 560), ["#4a2c23", "#6b4334"])))
                k.drawLine(540, -80, 540, 560, P("#160e0c", 1, 14))
                k.drawLine(-80, 560, W + 80, 560, P(INK, 1, 14))
            baked(c, "s3_lantai", lantai)
            y = 1160 - 1400 * max(0, hit - u) * 1.2
            hop = 120 * math.sin(math.pi * prog(u, hit, hit + .34)) * (u > hit) + 26 * math.sin(math.pi * prog(u, hit + .34, hit + .52))
            oval(c, 545, 1330, 240 - hop * .5, 44, "#000000", .30)
            c.save()
            c.translate(540 + 60 * ss(u, hit, hit + .5), y - hop)
            c.rotate(lerp(-40, 82, ease_out(prog(u, .0, hit + .5), 2)))
            hasp(c, 0, -150, .9)
            gembok(c, 0, 20, 1.5, 0)
            c.restore()
            for i in range(18):                                      # dust
                r = random.Random(i + 3)
                q = u - hit
                if 0 < q < .7:
                    an = r.uniform(math.pi, 2 * math.pi)
                    v = r.uniform(200, 620)
                    c.drawCircle(545 + v * q * math.cos(an), 1320 + .35 * v * q * math.sin(an), r.uniform(8, 22) * (1 + q), P("#fff6e2", .6 * (1 - q / .7), blur=5))
        vignette(c, .48)
        return
    u, D = t - t3, d - t3                                            # the door that fell shut before her eyes opens again
    o = ease_out(prog(u, .04, D), 1.7)
    cahaya_buka(c, t, o)


def cahaya_buka(c, t, o):
    """From inside: two dark leaves and more and more light, the gardener stands in it. o 0..1."""
    full(c, "#fffaf0")
    glow(c, 540, 860, 900, "#fff1c4", .9)
    with cam(c, 540, GY - 320, 2.3, ox=540, oy=800):
        with layer(c, cf=tint(.42, .40, .46, sat=.7)):
            g = Actor(G, 540, f=-1, y=GY, e=ex(eye=1.0, by=.2, ba=.6, mc=.15, mw=.24, blush=.2)).hands(-2, -1, F=(74, 44), B=(24, 96))
            g.draw(c, t, shadow=0, turn=-.10)
    glow(c, 540, 800, 760, "#fffbe8", .40)
    g_ = lerp(4, 420, o)
    for sg in (-1, 1):
        x0, x1 = (540 - g_ - 700, 540 - g_) if sg < 0 else (540 + g_, 540 + g_ + 700)
        r = skia.Rect.MakeLTRB(x0, -60, x1, H + 60)
        c.drawRect(r, P(shader=lin((x0, 0), (x1, 0), ["#1d120f", "#2f1c16", "#5b382b"] if sg < 0 else ["#5b382b", "#2f1c16", "#1d120f"], [0, .7, 1] if sg < 0 else [0, .3, 1])))
        c.drawRect(skia.Rect.MakeLTRB(x0 + 96, 1040, x1 - 96, H + 100), P("#6d4535", .5, 16))
        c.drawRect(skia.Rect.MakeLTRB(x0 + 96, 120, x1 - 96, 900), P("#0e0f16", .8))
        c.drawRect(r, P(INK, 1, 13))
        e_ = x1 if sg < 0 else x0
        c.drawLine(e_, -60, e_, H + 60, P("#fff3cf", 1, 18, blur=2))
        glow(c, e_, 900, 500, "#fff3cf", .35)
    vignette(c, .35)


LEGA = ex(eye=1.0, by=.25, ba=.85, mc=.25, mw=.24, well=1, tear=.6, blush=.5)


def cepat(c, t, d, A):
    a = "p02"
    tp, tg, te = A.w(a, "Pagar"), A.w(a, "Pergi"), A.e(a)
    go = te - .25
    cx, cy, z = push(t, d, (640, 700), (1.52, 1.62), feet=1306, seed=291)
    ambang(c, cx, cy, z, t, terang=1)
    with cam(c, cx, cy, z):
        daun_pintu(c, t, buka=ss(t, -.5, .25) * .9 + .1)
        o = Actor(G, 842, f=-1, y=GY - 8, e=ex(eye=1.05, by=.3, ba=.7, mc=-.05, mw=.24, blush=.2)).hands(-2, -1, F=(74, 20), B=(26, 90))
        o.hands(.55, .95, F=(44, 50)).turn(tp - .40, 1).hands(tp - .25, tp + .20, B=(112, -14)).hands(tg - 1.04, tg - .56, B=(30, 88)).turn(tg - .45, -1)
        o.feel(tg - .3, ex(eye=1.05, by=.4, ba=.95, mc=-.35, mw=.22, sweat=.6, blush=.1))
        p = Dua(414, em=LEGA, eg=ex(eye=1.1, by=.4, ba=.6, mc=.1, mo=.2, mw=.18, well=.5, blush=.5))
        p.lari(.30, 1.55, 640, lean=4, swing=18)
        p.m.body(tg - .1, tg + .3, nod=.55, lean=5).body(tg + .6, tg + 1.0, nod=0, lean=0).feel(tg + .9, ex(eye=1.0, lid=-.08, ba=.35, mc=-.1, mw=.22, well=.8, blush=.4))
        p.lari(go, go + 2.4, 640 + 2.4 * 330, swing=20)
        o.draw(c, t, A.talk(a, t))
        p.draw(c, t)
        q = poly([(DL + 14, DTOP - 2), (DL + 14, DTOP + 24), (DR - 6, DTOP + 24), (DR - 6, DTOP - 2)])
        c.drawPath(q, P("#3a211a"))
    glow(c, 700, 500, 900, "#fff6dc", .16)
    vignette(c, .38)


# ================================================================= one step
def jalan_keluar(c, cx, cy, z, t, terang=.5):
    """The way out, as she sees it: the path, the open gate, and the road behind it."""
    def base(k):
        sky(k, ["#a9c0d2", "#cfdce0", "#f8efd8"], [0, .6, 1], y1=1000)
        for i in range(8):
            r = random.Random(160 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(120, 640), r.uniform(1, 2), "#f1f3f0", .9)
        hills(k, 1000, 120, "#a9c3b4", 3)
        hills(k, 1040, 70, "#8fb39a", 8)
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1020, W + MX, 1100), P(shader=lin((0, 1020), (0, 1100), ["#9aa0a6", "#c3c6c6"])))              # the road, across
        for i in range(12):
            k.drawRect(skia.Rect.MakeXYWH(-MX + i * 140, 1056, 80, 7), P("#f6f3e6", .9))
        k.drawRect(skia.Rect.MakeLTRB(-MX, 1100, W + MX, H + MY), P(shader=lin((0, 1100), (0, H), ["#8cb673", "#6f9d5a", "#47703d"], [0, .3, 1])))
        k.drawPath(poly([(392, 1100), (688, 1100), (1240, H + MY), (-160, H + MY)]), P(shader=lin((0, 1100), (0, H), ["#efe6d3", "#cdbfa4", "#9d8f73"], [0, .35, 1])))
        for i in range(-3, 4):
            k.drawLine(540 + i * 42, 1100, 540 + i * 200, H + MY, P("#a89a7f", .7, 5))
        for y in (1130, 1180, 1262, 1400, 1640):
            q = (y - 1100) / (H + MY - 1100)
            k.drawLine(392 - 552 * q, y, 688 + 552 * q, y, P("#a89a7f", .7, 5))
        for sg in (-1, 1):                                           # garden wall and hedge on both sides
            x0 = 540 + sg * 250
            q = poly([(x0, 800), (540 + sg * 900, 700), (540 + sg * 900, 1240), (x0, 1100)])
            k.drawPath(q, P(shader=lin((x0, 0), (540 + sg * 900, 0), ["#d8cdb8", "#a99c84"])))
            k.drawPath(q, P(INK, 1, 6))
            for i in range(4):
                bush(k, x0 + sg * (90 + i * 130), 1140 + i * 34, 1.0 + i * .3, "#5f9a5e", i + 40 + sg)
        q = poly([(384, 1096), (696, 1096), (704, 1110), (376, 1110)])
        k.drawPath(q, P("#59606e"))                                  # the rail
        k.drawPath(q, P(INK, 1, 5))
        k.drawLine(382, 1102, 698, 1102, P("#d5dce6", 1, 4))
        for sg in (-1, 1):
            c_ = 540 + sg * 196
            k.save()                                                 # a leaf of the gate, folded towards us
            for i in range(6):
                u = i / 5
                x = c_ + sg * (34 + 150 * u)
                y0, y1 = lerp(1100, 1190, u), lerp(690, 600, u)
                k.drawLine(x, y0, x, y1, P("#1b1c26", 1, 11 + 4 * u))
                k.drawPath(poly([(x - 11, y1 + 2), (x, y1 - 34), (x + 11, y1 + 2)]), P("#d9ac45"))
                k.drawPath(poly([(x - 11, y1 + 2), (x, y1 - 34), (x + 11, y1 + 2)]), P(INK, 1, 4))
            for v in (.06, .50, .92):
                k.drawLine(c_ + sg * 30, lerp(1100, 690, v), c_ + sg * 190, lerp(1190, 600, v), P("#1b1c26", 1, 14))
            k.restore()
            r = skia.Rect.MakeXYWH(c_ - 40, 640, 80, 466)
            k.drawRect(r, P(shader=lin((c_ - 40, 0), (c_ + 40, 0), ["#f1e8d6", "#d7cab2", "#b8aa90"])))
            for j in range(5):
                k.drawLine(c_ - 40, 720 + j * 78, c_ + 40, 720 + j * 78, P("#a3977f", .7, 4))
            k.drawRect(r, P(INK, 1, 6))
            rect(k, c_ - 54, 610, 108, 34, "#f5eddc")
            k.drawRect(skia.Rect.MakeXYWH(c_ - 54, 610, 108, 34), P(INK, 1, 6))
            k.drawCircle(c_, 582, 28, P("#fff2c8"))
            k.drawCircle(c_, 582, 28, P(INK, 1, 6))
    with cam(c, cx, cy, z):
        bg(c, "s3_jalan_keluar", base)
        glow(c, 540, 960, 420, "#fff6d8", terang)


def lari(c, t, d, A):
    t1, t2 = 1.25, 2.25
    if t < t1:                                                       # from the house
        v, x0 = 350, -760
        p = Dua(x0 - v, em=ex(eye=1.05, by=.2, ba=.55, mc=-.2, mo=.25, mw=.22, well=.5, blush=.5)).lari(-1.0, 9.0, x0 + 9 * v, lean=13, swing=34)
        x = x0 + v * t
        k = smooth(t / t1)
        cx, cy, z = x + lerp(20, 60, k), 990 + 5 * math.sin(t * 13), lerp(1.12, 1.24, k)
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            p.draw(c, t)
        taman_depan(c, cx, cy, z, t)
        vignette(c, .42)
    elif t < t2:                                                     # the gate comes nearer
        u, D = t - t1, t2 - t1
        q = u / D
        z = 1.05 * math.exp(.62 * q)
        jalan_keluar(c, 540 + 13 * math.sin(u * 11), 1010 + 15 * abs(math.sin(u * 11)), z, t, .45 + .2 * q)
        vignette(c, .46)
    else:                                                            # feet through the puddle
        u, D = t - t2, d - t2
        v, x0 = 360, -330
        p = Dua(x0 - v).lari(-1.0, 9.0, x0 + 9 * v, lean=12, swing=32)
        x = x0 + v * u
        cx, cy, z = x - 22, 1240, 4.3
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            p.draw(c, u)
            for i in range(26):                                      # splashes behind every step
                r = random.Random(i * 13 + 1)
                T = .42
                k = ((u + r.random() * T) % T) / T
                born = u - k * T
                if born > 0:
                    bx = x0 + v * born + r.uniform(-110, 40)
                    c.drawCircle(bx + r.uniform(-60, 20) * k, 1290 - 62 * r.uniform(.4, 1) * math.sin(math.pi * k), 4.4 * (1 - .5 * k), P("#eef6fa", .95))
        vignette(c, .46)


def selangkah(c, t, d, A):
    a = "n14"
    tb = A.w(a, "aku") - .20
    if t < tb:                                                       # the light behind the gate, slowly now
        k = smooth(t / tb)
        z = lerp(1.75, 2.25, k)
        jalan_keluar(c, 540 + 5 * math.sin(t * 5), lerp(1010, 1000, k), z, t, lerp(.55, .85, k))
        vignette(c, .44)
        return
    u, D = t - tb, d - tb                                            # her shoe is already over the rail, and does not come down
    k = smooth(u / D)
    z = lerp(5.0, 5.5, k)
    cx, cy = lerp(REL - 30, REL - 40, k), 1238
    taman(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        glow(c, REL + 90, 1200, 190, "#fff3cf", .30)
        up = ss(u, 0, .45) * (1 - ss(u, D - .55, D - .05))
        kaki_ragu(c, u, Dua(REL - 50, gap=100), 50 * up, 24 * up + 2.2 * math.sin(u * 9) * up)                 # the foot in the air trembles
    vignette(c, .52)


def kaki_ragu(c, t, p, ahead, high):
    """The pair at the rail while one of Mira's feet hangs in the air, so far ahead of the other and so high above the ground."""
    st = p.m.pose_at(t)
    st["lF"] = (st["lF"][0] + ahead, st["lF"][1] - high)
    p.m.draw(c, t, 0, p=st, **mira())
    p.g.draw(c, t, 0, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))


# ================================================================= what holds her back
TELANJUR = ex(eye=1.05, by=.35, ba=.95, mc=-.35, mw=.23, well=.9, blush=.35)


def sah(c, t, d, A):
    a = "i06"
    t1, t2 = A.w(a, "isterinya") - .18, A.w(a, "Apakah") - .24
    if t1 <= t < t2:                                                 # the ring
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        taman(c, REL + 60, 1010, 1.5, t, blur=9)
        full(c, "#2a3a52", .16)
        with cam(c, 540, 940, lerp(1.0, 1.12, k)):
            glow(c, 760, 700, 640, "#fff3cf", .45)
            y = 1000 + 5 * math.sin(t * 2.1)
            tangan_ = before.tangan_jari
            tangan_(c, (-380, 1640), (300, y), -9 - 3 * k, 122, 246, ("#7b8198", .46), 1.0, 40)
            q = 300 + (122 + 26 * 40 / 19) * math.cos(math.radians(-10)), y + (122 + 26 * 40 / 19) * math.sin(math.radians(-10)) - 104
            sparkle(c, q[0] + 6, q[1], 86 * bump(u, .30, .50, .56, .95), 1, "#ffffff", 40 * u)
        vignette(c, .50)
        return
    last = t >= t2
    u, D = (t - t2, d - t2) if last else (t, t1)
    k = smooth(u / D)
    cx, cy, z = face_push(u, D, REL - 60, 1.1, (3.5, 4.2) if last else (2.75, 2.95), y=790, seed=301 + last)
    taman(c, cx, cy, z, t, blur=7)
    with cam(c, cx, cy, z):
        if last:
            e = ekf(t, (t2, ex(eye=.95, by=.1, ba=1.0, mc=-.35, mw=.22, well=1, tear=.4, ly=.55, lx=.2, blush=.35)), (t2 + .35, ex(eye=1.05, by=.45, ba=1.05, mc=-.35, mw=.22, well=1, tear=.7, blush=.4)),
                    (A.w(a, "benar") + .1, ex(eye=.95, by=.35, ba=1.1, mc=-.55, mw=.25, well=1, tear=1, blush=.45)))
        else:
            e = ekf(t, (0, ex(eye=1.12, by=.45, ba=.75, mc=-.1, mo=.25, mw=.22, well=.7, lx=.6, blush=.35)), (A.s(a) - .1, TELANJUR), (t1 - .35, ex(eye=.92, lid=.1, ba=1.0, mc=-.35, mw=.22, well=1, ly=.65, lx=.2, blush=.35)))
        w = Actor(M, REL - 60, f=1, y=GY, e=e).body(-2, -1, nod=.05 if last else .15).hands(-2, -1, F=(26, 60), B=(22, 100))
        w.draw(c, t, A.talk(a, t), shadow=0, turn=.12 if last else .30, **mira())
    glow(c, 1080, 420, 900, "#fff6dc", .30)
    vignette(c, .48)


def kain_meja(c, key="s3_kain_meja"):
    def f(k):
        k.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80), P(shader=lin((0, 0), (W, H), ["#f7f8fb", "#cfd6e4"])))
        for i in range(-4, 16):
            k.drawLine(i * 130 - 200, -80, i * 130 + 160, H + 80, P("#ffffff", .7, 9))
        for i in range(-2, 18):
            k.drawLine(-80, i * 130, W + 80, i * 130 - 70, P("#bcc6da", .35, 4))
    baked(c, key, f)


def nafkah(c, t, d):
    """Every month the same: money on the table, counted, correct."""
    z = lerp(1.0, 1.08, smooth(t / d))
    with cam(c, 540, 960, z):
        kain_meja(c)
        go, n = min(1.35, d * .62), 5
        q = ease_out(prog(t, .05, go), 1.5)
        place = lambda i: (264 + i * 128, 960 - 34 * math.sin(math.pi * i / (n - 1)), -18 + i * 9)
        hx, hy = lerp(200, 800, q), lerp(930, 940, q) - 40 * math.sin(math.pi * q)
        out = ss(t, go + .12, go + .7)
        for i in range(n):                                           # laid out like cards
            x, y, an = place(i)
            if hx + 20 >= x or q >= 1:
                soft_shadow(c, x + 10, y + 70, 190, 46, .22)
                before.wang(c, x, y, 1.35, an, 1, "#86b78f" if i % 2 else "#93b3cf")
        if q < 1:
            before.wang(c, hx, hy, 1.35, lerp(-18, 18, q), 1, "#86b78f")
        hx, hy = hx + 500 * out + 40, hy - 420 * out + 10
        soft_shadow(c, hx + 24, hy + 70, 150, 60, .24)
        big_hand(c, (hx + 700, hy - 1000), (hx, hy), 104, ("#f7edd6", .46))
    vignette(c, .42)


def meja_dekat(c, key, seedling=0):
    """A table top at eye level in front of his blurred hall; its edge at y = 1080."""
    baked(c, key + "_bg", lambda q: before.dewan(q, 520, 880, 2.1, 0, False, door=False), blur=13)
    glow(c, 200, 300, 900, "#ffe9bc", .35)


def papan(c, top=1080):
    c.drawPath(poly([(-900, top), (2100, top), (2100, H + 80), (-900, H + 80)]), P(shader=lin((0, top), (0, H), ["#fbfcff", "#c3cbdb"])))
    c.drawLine(-900, top, 2100, top, P(INK, 1, 9))


def makan_cukup(c, t, d):
    """Pan along a table where nothing is missing but somebody to eat with."""
    k = smooth(t / d)
    meja_dekat(c, "s3_mc")
    with cam(c, lerp(430, 760, k), 960, 1.06):
        papan(c)
        for x, kind, s_ in ((60, "fish", 3.4), (1190, "curry", 3.4)):
            soft_shadow(c, x, 1190, 230, 30, .24)
            plate(c, x, 1166, s_, kind)
            steam(c, x, 1080, t, 3.4, .5, seed=int(x) + 5)
        pot(c, 860, 1230, 2.3, False)
        steam(c, 860, 950, t, 4.0, .55, seed=9)
        pinggan(c, 470, 1300, 3.5)
        steam(c, 440, 1060, t, 4.0, .55, seed=2)
        bowl(c, 1420, 1310, 3.0)
    vignette(c, .42)


def belanja(c, t, d):
    """New shoes, a new bag, books: she has them all."""
    k = smooth(t / d)
    meja_dekat(c, "s3_bj")
    with cam(c, lerp(520, 560, k), 960, lerp(1.0, 1.10, k)):
        papan(c)
        c.save()
        c.translate(800, 760)
        beg_sekolah(c, 0, 0, 3.5)
        c.restore()
        for i, (w, col) in enumerate(((360, "#d9534f"), (330, "#4f8fc4"), (340, "#f0b43c"))):              # exercise books
            r = skia.Rect.MakeXYWH(250 - w / 2 + i * 8, 1184 - i * 48, w, 46)
            c.drawRoundRect(r, 8, 8, P(col))
            c.drawRect(skia.Rect.MakeXYWH(r.left() + 20, r.top() + 12, w - 26, 22), P("#fffdf4"))
            c.drawRoundRect(r, 8, 8, P(INK, 1, 9))
        for i, col in enumerate(("#f0b43c", "#e8829a", "#6ba868")):
            c.save()
            c.translate(210 + i * 34, 1070)
            c.rotate(-64 + i * 9)
            c.drawLine(0, 0, 190, 0, P(INK, 1, 30))
            c.drawLine(0, 0, 178, 0, P(col, 1, 17))
            c.restore()
        soft_shadow(c, 470, 1392, 340, 34, .26)
        before.kasut_putih(c, 560, 1330, .66, -3, 0, "#ffffff", 0)
        before.kasut_putih(c, 420, 1388, .72, 2, 0, "#ffffff", 0)
    vignette(c, .42)


def cukup(c, t, d, A):
    a = "n15"
    t1, t2 = A.w(a, "Makan") - .16, A.w(a, "Belanja") - .16
    if t < t1:
        nafkah(c, t, t1)
    elif t < t2:
        makan_cukup(c, t - t1, t2 - t1)
    else:
        belanja(c, t - t2, d - t2)


def hati_padam(c, x, y, s, k, t):
    """A heart that tries to light up and cannot."""
    f = (.5 + .5 * noise1(t * 7, 3)) * bump(t, .3, .6, .9, 1.7)
    glow(c, x, y, s * 3.4, "#ff8a9a", .8 * f * k)
    heart(c, x, y, s, mixc("#8d93a6", "#ff5d73", f), k, INK)


def cinta(c, t, d, A):
    a = "n16"
    t1 = A.w(a, "Adakah") - .22
    if t < t1:                                                       # the hall comes closer, she stays where she is
        k = smooth(t / t1)
        y0 = 1370
        zb, zf = lerp(.98, 2.05, k), 1.72
        before.dewan(c, 540, GY - (y0 - 960) / zb, zb, t, False)
        for i in range(-1, 8):                                       # and with it the shadow of the bars
            x = 540 + (i - 3) * lerp(330, 190, k)
            c.drawPath(poly([(x - 34, -20), (x + 34, -20), (x + 34 - 180, H + 20), (x - 34 - 180, H + 20)]), P("#0d1226", .46 * ss(k, .10, .9), blur=9))
        with cam(c, 540, GY - (y0 - 960) / zf, zf):
            te = A.w(a, "tertekan") - .2
            w = Actor(M, 540, f=1, e=ex(eye=.92, by=.2, ba=.9, mc=-.35, mw=.22, well=.8, blush=.3)).hands(-2, -1, F=(30, 72), B=(26, 78))
            w.hands(te - .1, te + .5, F=(14, -44), B=(-6, -50)).body(te - .1, te + .6, nod=.7, lean=3).feel(te, ex(happy=-1.1, ba=1.05, mc=-.6, mw=.26, tear=.6, blush=.4))
            w.draw(c, t, turn=.14, **mira())
        vignette(c, lerp(.45, .86, k))
        return
    u, D = t - t1, d - t1                                            # his umbrella is of gold, and it rains under it
    k = smooth(u / D)
    cx, cy, z = lerp(545, 520, k), lerp(985, 960, k), lerp(1.62, 1.92, k)
    before.majlis(c, cx, cy, z, t, blur=11)
    full(c, "#27324f", .46)
    with cam(c, cx, cy, z):
        c.drawRect(skia.Rect.MakeLTRB(-300, 1190, W + 300, H + 200), P(shader=lin((0, 1190), (0, H), ["#5c5a66", "#26283a"])))
        glow(c, 640, 760, 380, "#ffd98a", .30)
        tc, ta = A.w(a, "cinta") - t1, A.w(a, "Azli") - t1
        ux, uy, us = 566, 952, 1.42
        b = Actor(B, 664, f=1, e=DINGIN).hands(-2, -1, B=(56, 34), F=Wd(ux, uy)).hold("B", lambda q, x, y: phone(q, x + 4, y - 22, 1.1, 8)).body(-2, -1, nod=.55)
        w = Actor(M, 452, f=1, e=ex(eye=.95, by=.25, ba=.95, mc=-.3, mw=.22, well=1, tear=.5, lx=.5, blush=.35)).hands(-2, -1, F=(24, 74), B=(20, 80))
        w.hands(tc - .75, tc - .2, F=(30, 44), B=(26, 52)).body(tc - .7, tc - .1, nod=.45).feel(tc - .6, ex(eye=.86, lid=.2, ba=1.0, mc=-.4, mw=.22, well=1, tear=.7, ly=.6, blush=.35))
        w.body(ta - .1, ta + .35, nod=-.05).feel(ta - .1, ex(eye=.98, by=.35, ba=1.0, mc=-.45, mw=.22, well=1, tear=1, lx=.85, blush=.35))
        before.payung(c, ux, uy, us, 0, 1, False, t)
        b.draw(c, u)
        w.draw(c, u, **mira())
        rig.hand_draw(c, b.j.hF, b.j.s)
        c.save()                                                     # rain, on her side only
        c.clipPath(poly([(ux - 206, uy - 226 * us + 44), (ux - 30, uy - 214 * us + 30), (ux - 34, 1290), (ux - 206, 1290)]), doAntiAlias=True)
        rain(c, t, 5.2, 1.0, 0, 11)
        c.restore()
        for i in range(9):                                           # drops on her head and shoulders, rings on the ground
            r = random.Random(i + 21)
            q = (t * 1.9 + r.random()) % 1
            x = 452 + r.uniform(-58, 58)
            y = 792 + abs(x - 452) * .55
            c.drawCircle(x + r.uniform(-22, 22) * q, y - 34 * math.sin(math.pi * q), 3.2 * (1 - q), P("#e8f3fb", .9))
            q = (t * 1.3 + r.random()) % 1
            x = 452 + r.uniform(-86, 60)
            c.drawOval(skia.Rect.MakeLTRB(x - 24 * q, 1274 - 5 * q + r.uniform(0, 16), x + 24 * q, 1274 + 5 * q + r.uniform(0, 16)), P("#cfe0ee", .8 * (1 - q), 3))
        hati_padam(c, 452 + 6, 1012, 26, ss(u, tc - .25, tc), u - tc + .2)
        rig.hand_draw(c, w.j.hF, w.j.s)
    vignette(c, .56)


# ================================================================= she turns round
def tanya(c, t, d, A):
    """The small hand pulls at the big one."""
    a = "a08"
    s_ = A.s(a)
    k = smooth(t / d)
    cx, cy, z = lerp(REL - 122, REL - 116, k), lerp(1010, 1002, k), lerp(2.55, 2.85, k)
    taman(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        p = Dua(REL - 62, gap=100, em=TELANJUR, eg=ex(eye=1.05, by=.45, ba=.85, mc=-.1, mw=.18, well=.7, blush=.5, ly=-.5, lx=.5))
        tug = lambda q: bump(q, s_ - .35, s_ - .15, s_ - .10, s_ + .12) + bump(q, s_ + .22, s_ + .38, s_ + .44, s_ + .7)
        p.m.hands(-2, -1, B=lambda q: (TANGAN[0] - 13 * tug(q), TANGAN[1] + 9 * tug(q)))
        p.g.body(-2, -1, nod=-.55, tilt=4)
        p.m.body(A.w(a, "berhenti"), A.w(a, "berhenti") + .5, nod=.4)
        p.draw(c, t, 0, A.talk(a, t))
    glow(c, 1080, 460, 800, "#fff6dc", .26)
    vignette(c, .44)


def balik(c, t, d, A):
    a = "i07"
    t1 = A.w(a, "Kita") - .26
    if t < t1:                                                       # face to face, on her knees
        k = smooth(t / t1)
        cx, cy, z = lerp(REL - 116, REL - 110, k), lerp(1056, 1048, k), lerp(2.12, 2.36, k)
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            beg(c, REL + 82, 1148, .84)
            xm, xg = REL - 28, REL - 186
            contact(c, xm, 1.5, GY + 10, .32, 95)
            contact(c, xg, .8, GY + 20, .28, 90)
            pm = pose(x=xm, y=GY + 8, s=1.18, f=-1, seat="simpuh", lean=7, nod=.30, tilt=-3, aF=(56, 60), aB=(52, 50))
            pg = pose(x=xg, y=GY + 18, s=SK, f=1, lean=2, nod=-.12, tilt=3, aF=(26, 60), aB=(30, 56))
            hd = solve(pg, LOOKS[S].get("headk", 1))
            st = 5 * math.sin(t * 3.4)                               # her hand on the wet cheek
            reach(pm, "F", (hd.head[0] + hd.r * .84, hd.head[1] + hd.r * .58 + st), ss(t, -.2, .35))
            reach(pm, "B", (xg + 16, GY - 128), ss(t, -.1, .45))
            jm = person(c, M, pm, ekf(t, (0, TELANJUR), (.35, ex(eye=.92, by=.3, ba=1.05, mc=-.25, mw=.24, well=1, tear=1, blush=.5)), (A.w(a, "Shila") + .3, ex(happy=-1.05, ba=1.05, mc=-.5, mw=.26, tear=1, blush=.6))), t, 1, A.talk(a, t), over=lebam)
            person(c, S, pg, ex(eye=1.0, by=.35, ba=1.0, mc=-.35, mw=.19, well=1, tear=.5, blush=.55), t, 3, under=lambda q, j: (q.save(), q.translate(j.sh[0] - 25, j.sh[1] - 2), q.rotate(7), beg_sekolah(q, 0, 0, .56), q.restore()))
            lengan_atas(c, jm, M, "F", .985)
        glow(c, 1080, 460, 800, "#fff6dc", .22)
        vignette(c, .46)
        return
    u, D = t - t1, d - t1                                            # the open gate stays behind
    k = smooth(u / D)
    cx, cy, z = REL - 140 - 26 * k, lerp(968, 976, k), lerp(1.30, 1.22, k)
    dim = ss(u, .4, D)
    taman(c, cx, cy, z, t, langit=.55 * dim)
    with cam(c, cx, cy, z):
        glow(c, REL + 260, 900, 420, "#fff3cf", .40 * (1 - dim))
        p = Dua(REL - 160, f=-1, em=PASRAH, eg=ex(eye=.92, by=.1, ba=1.0, mc=-.4, mw=.18, well=.9, blush=.4, ly=.4))
        p.lari(.15, .15 + 6, REL - 160 - 6 * 128, lean=3, swing=12)
        p.m.body(-2, -1, nod=.55)
        p.g.body(-2, -1, nod=.45)
        p.draw(c, u, A.talk(a, t))
    taman_depan(c, cx, cy, z, t)
    vignette(c, lerp(.44, .60, dim))


# ================================================================= the ashes
def pulang(c, t, d, A):
    """Back along the same path. Behind the house something still smokes; a scrap of paper comes with the wind."""
    t1 = 2.15
    if t < t1:
        k = smooth(t / t1)
        v, x0 = 120, -260
        x = x0 - v * t
        cx, cy, z = x - lerp(30, 90, k), 962, lerp(1.34, 1.44, k)
        taman(c, cx, cy, z, t, langit=.55)
        with cam(c, cx, cy, z, par=.80):
            asap(c, -236, 905, t + 4, 1.5, .85, seed=3, n=11, h=640, drift_=150, col="#5d626e")
        with cam(c, cx, cy, z):
            p = Dua(x0 + v, f=-1, em=PASRAH, eg=ex(eye=.92, by=.1, ba=1.0, mc=-.4, mw=.18, well=.9, blush=.4, ly=.4))
            p.lari(-1.0, 7.0, x0 + v - 8 * v, lean=3, swing=12)
            p.m.body(-2, -1, nod=.55)
            p.g.body(-2, -1, nod=.45).body(1.2, 1.6, nod=-.1).feel(1.15, ex(eye=1.05, by=.4, ba=.7, mc=-.1, mw=.18, well=.6, blush=.4))
            p.draw(c, t)
        taman_depan(c, cx, cy, z, t)
        vignette(c, .54)
        return
    u, D = t - t1, d - t1                                            # it lies down before a small white shoe
    k = smooth(u / D)
    land = 1.05
    q = ease_out(prog(u, 0, land), 1.7)
    X = -720
    cx, cy, z = lerp(X - 34, X - 26, k), 1236, lerp(5.0, 5.5, k)
    taman(c, cx, cy, z, t, langit=.55)
    with cam(c, cx, cy, z):
        g = Actor(S, X + 58, f=-1, y=GY + 6, e=SAD).walk(-1.0, .55, X + 34)
        px, py = lerp(X - 260, X - 36, q), GY + 18 - 120 * (1 - q) * abs(math.sin(q * 8.5)) - 6 * (1 - q)
        sw = 1 - ss(u, land - .2, land + .15)
        soft_shadow(c, px + 4, GY + 26, 44, 6, .30)
        c.save()                                                     # it turns over and over, then lies flat
        c.translate(px, py)
        c.scale(1, lerp(.46, .55 + .45 * abs(math.cos(q * 13)), sw))
        kita_hangus(c, 0, 0, .27, -14 + 230 * (1 - q) * sw, 1, t, 0)
        c.restore()
        g.draw(c, u)
    vignette(c, .56)


ABU_ANAK = ex(eye=1.05, by=.45, ba=1.05, mc=-.5, mw=.19, well=1, tear=.7, blush=.55)


def abu(c, t, d, A):
    a = "a09"
    t1 = max(.95, A.s(a) - .28)
    if t < t1:                                                       # two small hands lift it
        k = smooth(t / t1)
        with cam(c, 540, 960, lerp(1.04, 1.12, k)):
            def lantai(q):
                q.drawRect(skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80), P(shader=lin((0, 0), (0, H), ["#b9ae98", "#8f856f"])))
                for i in range(-2, 8):
                    q.drawLine(i * 330 - 160, -80, i * 330 - 40, H + 80, P("#6f6653", .7, 11))
                    q.drawLine(-80, i * 360 + 120, W + 80, i * 360 + 90, P("#6f6653", .7, 11))
                oval(q, 860, 1560, 330, 130, "#c9d3d8", .6)
            baked(c, "s3_lantai_abu", lantai)
            up = ss(t, .42, t1)
            y = 930 - 60 * up
            soft_shadow(c, 540 + 20 * up, 1010 + 70 * up, 330 + 40 * up, 330, .34 - .10 * up)
            kita_hangus(c, 560, y, 2.55 + .16 * up, 5 - 5 * up, 1, t, 0)
            come = ease_out(prog(t, 0, .42), 2)
            for sg in (-1, 1):
                hx, hy = 540 + sg * lerp(420, 232, come), lerp(1900, 1180, come) - 60 * up
                big_hand(c, (hx + sg * 260, hy + 900), (hx, hy), 74, ("#f4f6fb", .30))
        vignette(c, .50)
        return
    u, D = t - t1, d - t1                                            # and she reads the one word that is left
    k = smooth(u / D)
    X = -720
    z = lerp(3.7, 4.2, k)
    cx, cy = lerp(X - 4, X - 2, k), 982 + 205 / z
    taman(c, cx, cy, z, t, blur=6, langit=.55)
    with cam(c, cx, cy, z):
        tk = A.w(a, "KITA")
        g = Actor(S, X, f=-1, y=GY, e=ex(eye=1.0, by=.2, ba=1.0, mc=-.4, mw=.18, well=1, tear=.4, blush=.5, ly=.75)).hands(-2, -1, F=Wd(X - 29, 1092), B=Wd(X + 33, 1090)).body(-2, -1, nod=.35)
        g.feel(A.s(a) - .1, ex(eye=1.05, by=.45, ba=1.05, mc=-.4, mw=.19, well=1, tear=.6, blush=.55, lx=.5, ly=-.4), .3).body(A.s(a) - .15, A.s(a) + .2, nod=-.2)
        g.feel(tk - .1, ABU_ANAK, .3).body(tk - .2, tk + .2, nod=.12).feel(A.e(a) + .02, ex(happy=-1.15, ba=1.1, mc=-.6, mw=.2, tear=1, blush=.75), .35).body(A.e(a), A.e(a) + .4, nod=.5)
        g.draw(c, t, A.talk(a, t), turn=-.14, shadow=0, under=lambda q, j: (q.save(), q.translate(j.sh[0] + 25, j.sh[1] - 2), q.rotate(-7), beg_sekolah(q, 0, 0, .56), q.restore()),
               over=lambda q, j: kita_hangus(q, X + 4, 1086, .27, -3, 1, t, 0))
        for h in (g.j.hF, g.j.hB):
            rig.hand_draw(c, h, g.j.s)
    vignette(c, .56)


# ================================================================= what she does with it
def hangus_siang(c, t, um=True, ang=24, dx=-30, dy=-153, op=.9):
    """The drum in the morning with what is left in it, drawn round the umbrella: call inside cam()."""
    tong_belakang(c, night=False)
    if um:
        rangka(c, TGX + dx, TGY + dy, 1.15, ang, op, hot=.6, t=t)
    asap(c, TGX - 10, TGY - 230, t, .9, .55, seed=6, n=7, h=560, drift_=70, col="#7a7f8b")
    tong_depan(c, t, night=False)


def _kutip(q, j):
    """The scrap against Shila's chest, under her hand."""
    kita_hangus(q, j.sh[0] + 6 * j.f, j.sh[1] + 50, .20, -6 * j.f, 1, 0, 0)


def pek(f=1):
    def under(q, j):
        q.save()
        q.translate(j.sh[0] - f * 25, j.sh[1] - 2)
        q.rotate(f * 7)
        beg_sekolah(q, 0, 0, .56)
        q.restore()
    return under


MARAH = ex(eye=1.0, lid=-.30, ba=-.75, by=-.04, mc=-.42, mw=.26, well=1, tear=.8, blush=.55)


def marah(c, t, d, A):
    a = "n17"
    t1, t2, tk = A.w(a, "Dia", n=2) - .16, A.w(a, "Tapi") - .16, A.w(a, "KITA")
    if t < t1:                                                       # in the yard, before the drum
        k = smooth(t / t1)
        cx, cy, z = lerp(500, 512, k), lerp(1040, 1034, k), lerp(1.55, 1.70, k)
        laman(c, cx, cy, z, t, False)
        with cam(c, cx, cy, z):
            guni(c, 806, 1296, 1.0, False)
            hangus_siang(c, t)
            w = Actor(M, 414, f=1, y=GY + 18, e=ex(eye=1.1, by=.45, ba=.9, mc=-.2, mo=.15, mw=.2, well=.9, blush=.3, ly=.4)).hands(-2, -1, F=(40, 66), B=(30, 86)).hands(.35, 1.05, F=Wd(524, 1062)).body(.3, 1.0, lean=11, nod=.45)
            w.feel(.8, ex(eye=.9, lid=.15, ba=1.0, mc=-.45, mw=.23, well=1, tear=.7, blush=.4, ly=.6))
            g = Actor(S, 296, f=1, y=GY + 30, e=ex(eye=.95, by=.25, ba=1.05, mc=-.5, mw=.19, well=1, tear=.8, blush=.6)).hands(-2, -1, F=(34, 30), B=(24, 44)).body(-2, -1, nod=.1)
            beg(c, 210, 1140, .84)
            g.draw(c, t, under=pek(), mid=_kutip)
            w.draw(c, t, **mira())
        full(c, "#2a3a52", .16)
        vignette(c, .50)
    elif t < t2:                                                     # she wipes the ash off: the yellow patch is still there
        u, D = t - t1, t2 - t1
        k = smooth(u / D)
        baked(c, "s3_tong_atas", lambda q: laman(q, 640, 900, 2.6, 0, False), blur=12)
        full(c, "#2a3a52", .22)
        with cam(c, 540, 960, lerp(1.0, 1.10, k)):
            wipe = ss(u, .30, .95)
            c.save()
            c.translate(330, 1830)
            rangka(c, 0, 0, 5.1, 9, .9, hot=.35, t=t)
            c.restore()
            for x, y, r in ((652, 520, 66), (716, 500, 62), (742, 570, 78), (690, 610, 76), (772, 640, 52)):    # ash hides the patch, until she wipes it
                c.drawCircle(x, y, r, P("#1c1719", .74 * (1 - ss(u, .34, 1.0)), blur=20))
            asap(c, 420, 1500, t, 2.6, .40, seed=8, n=6, h=560, drift_=50, col="#8b909c")
            hx, hy = lerp(1130, 742, ss(u, 0, .32)), lerp(1400, 648, ss(u, 0, .32))
            hx += 62 * wipe * math.sin(u * 9) * (1 - ss(u, .95, 1.1)) + 150 * ss(u, .95, 1.35)
            hy += 40 * wipe * math.cos(u * 9) * (1 - ss(u, .95, 1.1)) + 330 * ss(u, .95, 1.35)
            big_hand(c, (hx + 560, hy + 1180), (hx, hy), 92, ("#7b8198", .44))
            for i in range(16):                                      # ash comes off
                r = random.Random(i + 9)
                q = (u - .34 - r.uniform(0, .5)) / .9
                if 0 < q < 1:
                    c.drawCircle(735 + r.uniform(-110, 110) - 60 * q, 690 + r.uniform(-60, 60) + 640 * q * q, r.uniform(4, 11), P("#2b2629", .8 * (1 - q)))
        vignette(c, .54)
    else:                                                            # and then her face
        u, D = t - t2, d - t2
        tu = tk - t2
        z = lerp(3.1, 3.45, smooth(u / max(.1, tu - .1))) + 1.0 * ease_out(prog(u, tu - .10, tu + .30), 2)
        cx, _, z = push(u, D, 404, (z, z), feet=GY, seed=331)
        cy = GY + 18 - 1.1 * (LEG + TORSO + NECK + R) + (960 - 810) / z
        laman(c, cx, cy, z, t, False, blur=7)
        full(c, "#2a3a52", .22)
        with cam(c, cx, cy, z):
            e = ekf(t, (t2, ex(eye=.92, lid=.12, ba=1.0, mc=-.45, mw=.23, well=1, tear=.8, blush=.4, ly=.5)), (A.w(a, "bakar") - .1, ex(eye=.95, lid=.0, ba=.3, mc=-.5, mw=.24, well=1, tear=.9, blush=.5, ly=.3)),
                    (tk - .1, MARAH), (tk + .5, ex(eye=1.02, lid=-.38, ba=-.95, by=-.06, mc=-.5, mw=.28, well=1, tear=1, blush=.6)))
            w = Actor(M, 404, f=1, y=GY + 18, e=e).hands(-2, -1, F=(30, 76), B=(26, 80)).body(-2, -1, nod=.35).body(tk - .25, tk + .15, nod=-.02)
            w.draw(c, t, shadow=0, turn=.12, hipx=1.3 * math.sin(t * 31) * ss(t, tk, tk + .3), **mira())
        glow(c, 60, 1700, 900, "#ff8a3a", .16 * ss(t, tk - .1, tk + .3))
        vignette(c, lerp(.50, .70, ss(t, tk - .1, tk + .3)))


class DuaPayung(Dua):
    """The same pair after she has taken it back: the burnt umbrella in her near hand, the bag on her arm, the scrap on Shila's heart."""

    def __init__(self, x, op=.0, ang=-34, lengan=True, **k):
        super().__init__(x, bag=False, **k)
        self.op, self.ang, self.lengan = op, ang, lengan             # lengan: the bag hangs on her arm
        self.m.hands(-60, -59, F=(34, 62))
        self.g.hands(-60, -59, B=(22, 34))

    def draw(self, c, t, tm=0.0, tg=0.0, **k):
        sway = 5 * math.sin(t * 13)

        def over(q, j):
            if self.lengan:
                beg(q, j.eF[0], j.eF[1] - 6, .70)
            rangka(q, j.hF[0], j.hF[1], .98, self.f * (self.ang + sway * .6), self.op, t=t)
            rig.hand_draw(q, j.hF, j.s)
        self.m.draw(c, t, tm, **mira(self.luka, over=over, **k))
        self.g.draw(c, t, tg, under=pek(self.f), mid=_kutip)
        return self


def tekad(c, t, d, A):
    a = "i08"
    tp, tj = A.w(a, "Pegang") - .30, A.w(a, "Jangan") - .22
    if t < tp:                                                       # out of the ashes
        k = smooth(t / tp)
        cx, cy, z = lerp(530, 522, k), lerp(1006, 990, k), lerp(1.72, 1.90, k)
        laman(c, cx, cy, z, t, False)
        with cam(c, cx, cy, z):
            t0 = max(.30, A.s(a) - .05)
            up = ease_out(prog(t, t0, t0 + .55), 2.2)
            at = lambda q: (628 - 42 * ease_out(prog(q, t0, t0 + .55), 2.2), 1038 - 158 * ease_out(prog(q, t0, t0 + .55), 2.2))
            grab = at(t)
            w = Actor(M, 486, f=1, y=GY + 18, e=MARAH).hands(-2, -1, F=Wd(570, 1056), B=(30, 86)).hands(t0 - .62, t0 - .06, F=Wd(628, 1038)).body(-2, -1, lean=9, nod=.4).body(t0 - .62, t0 - .1, lean=17).body(t0, t0 + .5, lean=-1, nod=0)
            w.hands(t0 - .01, t0, F=lambda q: Wd(*at(q)))
            g = Actor(S, 356, f=1, y=GY + 30, e=ex(eye=1.05, by=.4, ba=.95, mc=-.3, mw=.18, well=1, tear=.6, blush=.6)).hands(-2, -1, F=(34, 30), B=(24, 44)).body(-2, -1, nod=-.2)
            beg(c, 262, 1150, .84)
            g.draw(c, t, under=pek(), mid=_kutip)
            tong_belakang(c, night=False)
            an = lerp(24, 6, up)
            ph = 1.15 * 104                                          # where on the pole her hand is
            base_ = (grab[0] - ph * math.sin(math.radians(an)), grab[1] + ph * math.cos(math.radians(an)))
            rangka(c, *base_, 1.15, an, .9, hot=.6 * (1 - up), t=t)
            w.draw(c, t, A.talk(a, t), **mira())                     # she stands before the ribs, her face stays free
            asap(c, TGX - 10, TGY - 230, t, .9, .55, seed=6, n=7, h=560, drift_=70, col="#7a7f8b")
            tong_depan(c, t, night=False)
            for i in range(26):                                      # ash and the last sparks
                r = random.Random(i + 31)
                q = (t - t0 - r.uniform(0, .3)) / .9
                if 0 < q < 1:
                    x, y = 612 + r.uniform(-110, 90) * (.6 + q), 1040 - r.uniform(40, 260) * q + 330 * q * q
                    c.drawCircle(x, y, r.uniform(2, 5.5), P("#ff9a3a" if i % 5 == 0 else "#2b2629", .9 * (1 - q)))
            guni(c, 806, 1296, 1.0, False)
        full(c, "#2a3a52", .14)
        vignette(c, .50)
        return
    if t < tj:                                                       # her hand, held out
        u, D = t - tp, tj - tp
        k = smooth(u / D)
        cx, cy, z = lerp(430, 436, k), lerp(1020, 1012, k), lerp(2.05, 2.25, k)
        laman(c, cx, cy, z, t, False)
        with cam(c, cx, cy, z):
            take = max(.55, A.w(a, "tangan") - tp)
            beg(c, 640, 1156, .84)
            p = DuaPayung(500, y=GY + 18, op=.12, ang=24, gap=122, lengan=False, em=ex(eye=.95, lid=-.10, ba=.05, mc=-.05, mw=.24, well=1, tear=.7, lx=-.5, blush=.5), eg=ex(eye=1.05, by=.4, ba=.9, mc=-.25, mw=.18, well=1, tear=.6, blush=.6, ly=-.4))
            p.m.hands(-59, -58, B=(-62, 74))
            p.g.hands(-59, -58, F=(20, 40)).hands(take, take + .45, F=lambda q: Wd(*p.m.j.hB)).body(-2, -1, nod=-.35)
            p.draw(c, u, A.talk(a, t), turn=-.12)
        full(c, "#2a3a52", .10)
        vignette(c, .46)
        return
    u, D = t - tj, d - tj                                            # and away
    k = smooth(u / D)
    cx, cy, z = lerp(566, 640, k), lerp(1000, 996, k), lerp(1.50, 1.60, k)
    laman(c, cx, cy, z, t, False)
    with cam(c, cx, cy, z):
        tong_belakang(c, 330, 1286, 1.0, False)
        asap(c, 320, 1060, t, .9, .50, seed=6, n=7, h=560, drift_=70, col="#7a7f8b")
        tong_depan(c, t, 330, 1286, 1.0, False)
        go = max(.35, A.w(a, "belakang") - tj - .25)
        p = DuaPayung(560, y=GY + 18, op=.10, ang=26, em=ex(eye=1.0, lid=-.22, ba=-.45, mc=-.25, mw=.24, well=.9, blush=.5), eg=ex(eye=1.05, by=.3, ba=.6, mc=-.1, mw=.18, well=.9, blush=.6))
        p.lari(go, go + 3, 560 + 3 * 360, lean=11, swing=0)
        p.g.body(go - .5, go - .2, nod=0)
        p.draw(c, u, A.talk(a, t))
    full(c, "#2a3a52", .08)
    vignette(c, .44)


# ================================================================= this time
BERANI = ex(eye=1.0, lid=-.20, ba=-.35, mc=-.12, mw=.24, well=.8, blush=.5)


def pecut(c, t, d, A):
    a = "n18"
    ts = A.w(a, "aku") - .30
    t1 = min(1.30, ts * .42)
    t2 = max(t1 + .7, ts - .05)
    if t < t1:                                                       # past everything
        v, x0 = 470, -640
        p = DuaPayung(x0 - v, op=.34, ang=-62, em=BERANI, eg=ex(eye=1.05, by=.2, ba=.3, mc=.05, mw=.18, well=.7, blush=.6)).lari(-1.0, 9.0, x0 + 9 * v, lean=15, swing=0)
        x = x0 + v * t
        k = smooth(t / t1)
        cx, cy, z = x + lerp(30, 90, k), 984 + 6 * math.sin(t * 14), lerp(1.42, 1.58, k)
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            p.draw(c, t)
        taman_depan(c, cx, cy, z, t)
        for i in range(12):                                          # wind
            r = random.Random(i)
            y = r.uniform(300, 1300)
            x_ = (1 - (t * r.uniform(1.6, 2.6) + r.random()) % 1) * 1700 - 300
            c.drawLine(x_, y, x_ + r.uniform(120, 300), y, P("#ffffff", .22, 5))
        vignette(c, .42)
        return
    if t < t2:                                                       # the gate, for the second time today
        u, D = t - t1, t2 - t1
        q = u / D
        z = 1.25 * math.exp(1.05 * q)
        jalan_keluar(c, 540 + 14 * math.sin(u * 13), 1010 + 17 * abs(math.sin(u * 13)), z, t, .55 + .35 * q)
        for i in range(16):
            an = i * math.pi / 8 + .2
            r0 = 520 + 200 * ((t * 3 + i * .37) % 1)
            c.drawLine(540 + r0 * math.cos(an), 960 + 1.5 * r0 * math.sin(an), 540 + (r0 + 260) * math.cos(an), 960 + 1.5 * (r0 + 260) * math.sin(an), P("#ffffff", .20, 7))
        vignette(c, .44)
        return
    u, D = t - t2, d - t2                                            # and over it
    cross = max(.55, A.w(a, "berhenti") - t2 - .10)
    v = 150                                                          # slow motion
    k = smooth(u / D)
    xs = lambda q: REL - 4 + v * (q - cross)
    if u < cross + .85:
        z = lerp(5.5, 5.8, k)
        cx, cy = REL - 2 + 40 * ss(u, cross - .2, cross + .9), 1245
        taman(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            glow(c, REL + 110, 1200, 220, "#fff3cf", .34)
            p = DuaPayung(xs(-6), op=.2, ang=-60).lari(-6, 8, xs(8), lean=8, swing=0)
            p.draw(c, u)
            for f0, n in ((cross + .06, 22), (cross + .62, 16)):     # water where the shoes come down outside
                for i in range(n):
                    r = random.Random(i + int(f0 * 100))
                    q = (u - f0) / .75
                    if 0 < q < 1:
                        c.drawCircle(xs(f0) + 34 + r.uniform(-46, 60) * q, 1268 - 74 * r.uniform(.4, 1) * math.sin(math.pi * q), 3.6 * (1 - .5 * q), P("#eef6fa", .95))
        flash(c, .35 * bump(u, cross, cross + .10, cross + .14, cross + .6), "#fff6dc")
        vignette(c, .48)
        return
    w_, W_ = u - cross - .85, D - cross - .85                         # out on the road
    k = smooth(w_ / max(.1, W_))
    v = 380
    x0 = REL + 90
    p = DuaPayung(x0 - v, op=.34, ang=-62, em=ex(eye=1.05, by=.15, ba=.35, mc=.25, mo=.3, mw=.24, well=1, tear=.7, blush=.6), eg=ex(eye=1.05, by=.3, ba=.4, mc=.3, mo=.25, mw=.18, well=.8, blush=.7)).lari(-1.0, 9.0, x0 + 9 * v, lean=13, swing=0)
    cx, cy, z = x0 + v * w_ - lerp(20, 60, k), 990, lerp(1.50, 1.42, k)
    taman(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        glow(c, REL + 700, 760, 700, "#fff3cf", .40)
        p.draw(c, w_)
    vignette(c, .42)


# ================================================================= the road
def jalan_besar(c, cx, cy, z, t, hujan=1.0):
    """The road outside: his wall ends on the left, everything else is wide and empty."""
    def far(k):
        sky(k, ["#7f93aa", "#b3c1cb", "#efe0c2"], [0, .62, 1], y1=1130)
        glow(k, 860, 1040, 620, "#ffe9b8", .75)
        for i in range(11):
            r = random.Random(340 + i)
            cloud(k, r.uniform(-MX, W + MX), r.uniform(40, 620), r.uniform(1.2, 2.4), "#8e9db0", .75)

    def hill(k):
        hills(k, 1090, 120, "#93aab0", 7)
        hills(k, 1130, 70, "#7f9c92", 12)

    def base(k):
        k.drawRect(skia.Rect.MakeLTRB(-900, 1170, 2200, 1236), P(shader=lin((0, 1170), (0, 1236), ["#8fb07c", "#6f955f"])))
        k.drawRect(skia.Rect.MakeLTRB(-900, 1232, 2200, 2100), P(shader=lin((0, 1232), (0, 1900), ["#a3a9b0", "#7e858e", "#555c66"], [0, .35, 1])))
        k.drawLine(-900, 1232, 2200, 1232, P("#d9dcd8", 1, 8))
        for i in range(24):
            k.drawPath(poly([(-900 + i * 150, 1392), (-816 + i * 150, 1392), (-800 + i * 150, 1410), (-890 + i * 150, 1410)]), P("#f3f0e4", .85))
        daun(k, 5, -900, 2200, ["#6f955f", "#8fb07c", "#547a4b"], 1236, 90, 1.0)
        x1 = 96                                                      # the corner of his place
        k.drawRect(skia.Rect.MakeLTRB(-900, 860, x1, 1200), P(shader=lin((0, 860), (0, 1200), ["#cfc4b0", "#a99c84"])))
        for j in range(5):
            for i in range(11):
                k.drawRect(skia.Rect.MakeXYWH(-900 + i * 98 + (j % 2) * 49, 900 + j * 60, 98, 60), P("#93876f", .5, 3))
        k.drawRect(skia.Rect.MakeLTRB(-900, 838, x1 + 10, 876), P("#ddd3bf"))
        k.drawRect(skia.Rect.MakeLTRB(-900, 838, x1 + 10, 876), P(INK, 1, 5))
        k.drawLine(x1, 876, x1, 1200, P(INK, 1, 6))
        k.drawLine(-900, 1200, x1, 1200, P(INK, 1, 5))
        for x, y, w in ((300, 1330, 170), (900, 1470, 220), (1300, 1300, 140), (-200, 1500, 220)):
            oval(k, x, y, w, w * .10, "#cfdae2", .7)
            oval(k, x - w * .1, y - 2, w * .6, w * .04, "#fff6de", .7)

    def tiang(k):                                                    # poles and wires, smaller and smaller
        px = None
        for i in range(6):
            q = 1 / (1 + i * .42)
            x, y0, h = 1040 - 560 * (1 - q) - 0, 1180, 640 * q
            x = 1130 - i * 46 - 280 * (1 - q)
            k.drawLine(x, y0, x, y0 - h, P(INK, 1, 17 * q))
            k.drawLine(x, y0, x, y0 - h, P("#6d5a4a", 1, 9 * q))
            k.drawLine(x - 62 * q, y0 - h * .92, x + 62 * q, y0 - h * .92, P(INK, 1, 13 * q))
            top = [(x - 56 * q, y0 - h * .94), (x + 56 * q, y0 - h * .94)]
            if px:
                for a_, b_ in zip(px, top):
                    k.drawPath(quad(a_, ((a_[0] + b_[0]) / 2, max(a_[1], b_[1]) + 40 * q), b_), P("#3a3f4c", .8, 3.4 * q))
            px = top

    with cam(c, cx, cy, z, par=.15):
        bg(c, "s3_jb_langit", far)
    with cam(c, cx, cy, z, par=.35):
        bg(c, "s3_jb_bukit", hill)
    with cam(c, cx, cy, z, par=.72):
        bg(c, "s3_jb_tiang", tiang)
    with cam(c, cx, cy, z):
        lebar(c, "s3_jb", base, -900, 2200, 800, 2100)


def berpayung(c, t, x, v, em, eg, tm=0.0, tg=0.0, gnod=-.45, mnod=.15, mturn=None, s=1.0):
    """Mira holds what is left of the umbrella over Shila; they walk with v px/s and reach x at t = 0."""
    m = Actor(M, x - 20 * v, f=1, e=em).walk(-20, 40, x + 40 * v, swing=0).hands(-60, -59, F=(24, 112), B=(-20, 26)).body(-60, -59, nod=mnod)
    m.hold("F", lambda k, x, y: beg(k, x, y - 4, .84))
    g = Actor(S, x - 98 - 20 * v, f=1, y=GY + 14, e=eg).walk(-19.97, 40.03, x - 98 + 40 * v, swing=0).hands(-60, -59, F=(28, 34), B=(24, 40)).body(-60, -59, nod=gnod, lean=2)
    hold = {}

    def pole(k, j):
        hold["p"] = (j.hB[0], j.hB[1], 1.22, -7 + 1.2 * math.sin(t * 2.1))
        rangka(k, *hold["p"], .97, t=t)
    m.draw(c, t, tm, held_b=pole, **dict(mira(), **({} if mturn is None else dict(turn=mturn))))
    g.draw(c, t, tg, under=pek(), mid=_kutip)
    return m, g, hold["p"]


def jalan(c, t, d, A):
    a = "a10"
    k = smooth(t / d)
    te = A.e(a)
    v = 46
    x = 520 + v * t
    cx, cy, z = x - lerp(54, 40, k), lerp(958, 950, k), lerp(1.70, 1.86, k)
    jalan_besar(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        em = ekf(t, (0, ex(eye=.95, by=.2, ba=.75, mc=-.1, mw=.22, well=.9, blush=.45)), (te - .1, ex(eye=.95, by=.35, ba=1.0, mc=-.25, mw=.22, well=1, tear=.4, blush=.5, lx=-.5, ly=.3)), (te + .55, ex(eye=.92, by=.2, ba=.9, mc=.30, mw=.24, well=1, tear=.8, blush=.6, lx=-.3)))
        eg = ex(eye=1.05, by=.45, ba=.75, mc=-.05, mw=.18, well=.8, blush=.6, ly=-.5, lx=.4)
        m, g, u = berpayung(c, t, 520, v, em, eg, 0, A.talk(a, t), mturn=ekf(t, (0, dict(k=.62)), (te - .15, dict(k=.62)), (te + .2, dict(k=-.10)))["k"])
        splashes(c, t, 1262, 1420, 26, .55, 7, x - 420, x + 420)
    rain(c, t, .75, .55, .10, 9, clip=None)
    vignette(c, .46)


def endcard(c, t, d, A):
    r = A.other("jalan")
    v = 46
    x = 520 + v * (r.shot.d + t)
    k = prog(t, 0, d - .4)
    k = k * k * (3 - 2 * k)
    z0 = 1.86
    z = math.exp(lerp(math.log(z0), math.log(.98), k))
    cx, cy = lerp(x - 40, x - 130, k), lerp(950, 900, k)
    jalan_besar(c, cx, cy, z, t + r.shot.d)
    with cam(c, cx, cy, z):
        berpayung(c, t + r.shot.d, 520, v, ex(eye=.92, by=.2, ba=.9, mc=.30, mw=.24, well=1, tear=.8, blush=.6, lx=-.3), ex(eye=1.0, by=.3, ba=.6, mc=.1, mw=.18, well=.8, blush=.6), gnod=lerp(-.45, 0, ss(t, .2, 1.0)))
        splashes(c, t + r.shot.d, 1262, 1420, 26, .55, 7, x - 420, x + 420)
    rain(c, t + r.shot.d, .75 + .5 * k, .55, .10, 9)
    c.drawRect(skia.Rect.MakeWH(W, 760), P(shader=lin((0, 0), (0, 760), [C("#0a1024", .66 * ss(t, .2, 1.0)), C("#0a1024", 0)])))
    end_words(c, t, d, ["Cukup makan,", "belum tentu cukup disayangi."], "Kalau anda Mira: patah balik, atau terus pergi?", col="#0a1024")
    label(c, "BERSAMBUNG", t, 1.5, d - .75, 604)
    q = ss(t, 2.1, 2.6) * (1 - ss(t, d - .7, d - .05))
    c.drawRoundRect(skia.Rect.MakeXYWH(100, 1544, 880, 68), 34, 34, P("#0a1024", .62 * q))
    text(c, "Perlu bantuan? Talian Kasih 15999 (24 jam)", 540, 1591, font("Poppins-SemiBold", 37), "#ffffff", .96 * q)
    vignette(c, .50)
