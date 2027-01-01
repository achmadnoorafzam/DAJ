"""The pictures of part 2: those of film 2, and what had to change for the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

muat("b2", "shots", globals(), [
    ("c.save()\n        c.translate(842, GY + 14)", "tanah(c, up)\n        c.save()\n        c.translate(842, GY + 14)"),                                   # his car stands on the ground,
    ("        c.drawRect(skia.Rect.MakeLTRB(100, GY + 4, 1200, GY + 400), P(shader=lin((0, GY), (0, GY + 200), [\"#dcc095\", \"#a98a5e\"])))\n", "")])   # not behind it


# ================================================================= the picture on his phone: it is Sofea
def rambut(c, j):
    """Long hair seen from behind: it covers the whole head and falls down her back."""
    hc = LOOKS["sofea"]["haircol"]
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha * .6)
    c.scale(j.r, j.r)
    q = skia.Path()
    q.moveTo(-1.07, .05)
    q.cubicTo(-1.22, -.72, -.66, -1.24, 0, -1.21)
    q.cubicTo(.66, -1.24, 1.22, -.72, 1.07, .05)
    q.cubicTo(1.34, .55, 1.02, .98, 1.24, 1.50)
    q.cubicTo(1.38, 1.96, 1.16, 2.22, .70, 2.34)
    q.cubicTo(.36, 2.52, -.18, 2.50, -.62, 2.38)
    q.cubicTo(-1.02, 2.30, -1.40, 2.02, -1.30, 1.52)
    q.cubicTo(-1.0, .98, -1.36, .55, -1.07, .05)
    q.close()
    shape(c, q, hc, INK, 6 / 46)
    for x0, x1, y0 in ((-.78, -.98, .05), (-.40, -.50, -.30), (.02, .06, -.42), (.44, .58, -.28), (.80, 1.0, .08)):
        c.drawPath(quad((x0, y0), (x0 * 1.25, 1.1), (x1, 2.05)), P(shade(hc, .26), .75, .055))
    c.drawPath(quad((-.62, -.74), (-.05, -1.02), (.55, -.76)), P(shade(hc, .34), .8, .06))
    c.restore()


def gambar_keluarga(c, w, h, t=0.0):
    """The picture behind that name: he, his wife and their little son. In the whole film this has to be Sofea, and nobody may know it yet: she stands with her back to us."""
    baked(c, "gk_bg", lambda k: (sky(k, ["#5fb4e6", "#bfe3f4", "#fbf3dc"], [0, .6, 1], y1=1150), cloud(k, 300, 560, 1.0, "#ffffff", .95), cloud(k, 860, 700, .8, "#ffffff", .9), hills(k, 1080, 90, "#a9cfa4", 3),
                                 k.drawRect(skia.Rect.MakeLTRB(-60, 1130, W + 60, H), P(shader=lin((0, 1130), (0, 1500), ["#9bcb78", "#6aa554"])))), -w * .75, -h * .62, w * 1.5, w * 1.5 * H / W)
    c.save()
    c.translate(0, 222)
    c.scale(.535, .535)
    c.translate(-556, -GY)
    with layer(c, cf=WARMT):
        b = Actor("bos", 432, f=1, e=ex(happy=1, mc=.9, mw=.36, blush=.4)).hands(-2, -1, F=(88, -20), B=(10, 116)).hold("F", held(payung, s=1.62, ang=5))
        s = Actor("sofea", 690, f=-1).hands(-2, -1, F=(84, 74), B=(-40, 92))
        a = Actor("anak_sofea", 566, f=1, y=GY + 22, e=JOY).hands(-2, -1, F=(40, 20), B=(26, 50))

        def gold(q, j):
            for i in range(4):                                       # the bangles that film 4 knows
                u = .66 + .07 * i
                x, y = lerp(j.eF[0], j.hF[0], u), lerp(j.eF[1], j.hF[1], u)
                q.save()
                q.translate(x, y)
                q.rotate(math.degrees(math.atan2(j.hF[1] - j.eF[1], j.hF[0] - j.eF[0])))
                q.drawOval(skia.Rect.MakeLTRB(-5, -15, 5, 15), P(INK, 1, 9))
                q.drawOval(skia.Rect.MakeLTRB(-5, -15, 5, 15), P("#f2c75a", 1, 5))
                q.restore()
            rambut(q, j)
        b.draw(c, 0)
        s.draw(c, 0, turn=0, over=gold)
        a.draw(c, 0)
    c.restore()


# ================================================================= years go by, and he gets a name
from kad import nama  # noqa: E402

_datang, _manis = datang, manis  # noqa: F821


def tanah(c, up):
    """The yard in front of the blurred village: it begins softly behind the car, so no line runs through the picture at the height of his shoes. up: how far the camera has risen; the village sinks
    behind the yard meanwhile, and the yard has to hide its grass."""
    y0, y1 = GY - lerp(26, 130, up), GY - lerp(2, 70, up)
    c.drawRect(skia.Rect.MakeLTRB(100, y0, 1200, y1 + 1), P(shader=lin((0, y0), (0, y1), [C("#dcc095", 0), C("#dcc095", 1)])))
    c.drawRect(skia.Rect.MakeLTRB(100, y1, 1200, GY + 400), P(shader=lin((0, GY - 20), (0, GY + 200), ["#dcc095", "#a98a5e"])))
    c.drawOval(skia.Rect.MakeLTRB(600, GY - 14, 1180, GY + 34), P("#3a2c1a", .30, blur=12))


def datang(c, t, d, A):
    """Long enough for the elegant woman to have left Rizal and to have a small son with this man: film 4 needs the years."""
    _datang(c, t, d, A)
    label(c, "BEBERAPA TAHUN KEMUDIAN", t, 0, A.w("n08", "seorang") - .72, 318)            # gone before we see him
    tb = A.w("n08", "Bukan")
    nama(c, "AZLI", 250, 1000, prog(t, tb + .25, tb + .61))


# ================================================================= the mark of his hand stays on her cheek (film 3 begins with it)
import acting  # noqa: E402

_person, TANDA = acting.person, [0.0, 0.0]


def pipi(c, j, a, lama):
    """Her cheek after the blow: first red, later (lama 1) as film 3 shows it, in the same place."""
    tr, col = j.turn, mixc("#dd3850", "#e0566a", lama)
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    c.scale(j.r, j.r)
    q = skia.Path()
    q.addOval(skia.Rect.MakeLTRB(tr * .24 - .84 + .10 * abs(tr), -.80, tr * .24 + .84 - .10 * abs(tr), .93))
    c.clipPath(q, doAntiAlias=True)
    x = tr * .36 + .335 * math.cos(tr * .95) + .12
    for dx, dy, w in ((.02, .20, .15), (.0, .29, .18), (-.02, .38, .15)):
        c.drawOval(skia.Rect.MakeLTRB(x + dx - w, dy - .036, x + dx + w, dy + .036), P(col, .46 * a, blur=.035))
    c.drawOval(skia.Rect.MakeLTRB(x - .21, .13, x + .21, .46), P(col, .20 * a, blur=.06))
    c.restore()


def person(c, look, p, *a, **k):
    if look == "wife_rumah" and TANDA[0]:
        more, (amt, lama) = k.get("over"), TANDA

        def over(q, j):
            pipi(q, j, amt, lama)
            if more:
                more(q, j)
        k["over"] = over
    return _person(c, look, p, *a, **k)


acting.person = person


def bertanda(fn, amt, lama):
    def shot(c, t, d, A):
        TANDA[:] = [amt, lama]
        try:
            fn(c, t, d, A)
        finally:
            TANDA[:] = [0.0, 0.0]
    return shot


syukur, bagi, duit, lagi = [bertanda(f, 1.0, 0.0) for f in (syukur, bagi, duit, lagi)]  # noqa: F821
mahu, teduh, rindu = bertanda(mahu, 1.0, .35), bertanda(teduh, 1.0, .6), bertanda(rindu, 1.0, 1.0)  # noqa: F821
