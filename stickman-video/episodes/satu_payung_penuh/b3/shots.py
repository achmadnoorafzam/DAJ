"""The pictures of part 3: those of film 3, and what had to change for the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

muat("b3", "shots", globals())


# ================================================================= the road: film 3 ends here, in the whole film they hear feet behind them and look round
def beg_ikut(q, j):
    """Shila's school bag; it swings round with her instead of jumping to her other side."""
    k = clamp(j.turn / .55, -1, 1)
    q.save()
    q.translate(j.sh[0] - k * 25, j.sh[1] - 2)
    q.rotate(k * 7)
    beg_sekolah(q, 0, 0, .56)
    q.restore()


def cebis(q, j):
    """The scrap of the drawing against her chest."""
    k = clamp(j.turn / .55, -1, 1)
    kita_hangus(q, j.sh[0] + 6 * k, j.sh[1] + 50, .20, -6 * k, 1, 0, 0)


def masa_jalan(A):
    """-> she stops walking, she turns."""
    te = A.e("a10")
    return te + 1.22, te + 1.36


def jalan(c, t, d, A):
    a = "a10"
    te, v = A.e(a), 46
    ts, tt = masa_jalan(A)
    k = smooth(min(1, t / ts))
    xs = 520 + v * ts
    em = ex(eye=.95, by=.2, ba=.75, mc=-.1, mw=.22, well=.9, blush=.45)
    m = Actor(M, 520 - 20 * v, f=1, e=em).walk(-20, ts, xs, swing=0).hands(-60, -59, F=(24, 112), B=(-20, 26)).body(-60, -59, nod=.15)
    m.feel(te - .1, ex(eye=.95, by=.35, ba=1.0, mc=-.25, mw=.22, well=1, tear=.4, blush=.5, lx=-.5, ly=.3)).feel(te + .55, ex(eye=.92, by=.2, ba=.9, mc=.30, mw=.24, well=1, tear=.8, blush=.6, lx=-.3))
    m.turn(tt, -1, .42).hands(tt, tt + .46, B=(-16, 112), F=(34, -14)).body(tt, tt + .4, nod=0).feel(tt + .05, WORRY, .35)

    def payung_(q, x, y):
        rangka(q, x, y, 1.22, lerp(-7, 5, ss(t, tt, tt + .42)) + 1.2 * math.sin(t * 2.1), .97, t=t)
    m.hold("F", lambda q, x, y: beg(q, x, y - 4, .84)).hold("B", payung_)
    eg = ex(eye=1.05, by=.45, ba=.75, mc=-.05, mw=.18, well=.8, blush=.6, ly=-.5, lx=.4)
    g = Actor(S, 520 - 98 - 20 * v, f=1, y=GY + 14, e=eg).walk(-19.97, ts + .04, xs - 98, swing=0).hands(-60, -59, F=(28, 34), B=(24, 40)).body(-60, -59, nod=-.45, lean=2)
    g.turn(tt - .10, -1, .40).body(tt - .1, tt + .3, nod=-.3, lean=0).feel(tt, WORRY, .35)
    x = m.pose_at(t)["x"]
    cx, cy, z = x - lerp(54, 40, k) - 34 * ss(t, tt, d + .3), lerp(958, 950, k), lerp(1.70, 1.86, k)
    jalan_besar(c, cx, cy, z, t)
    with cam(c, cx, cy, z):
        kw = mira()
        if t < tt + .42:                                             # she looks at the child while it asks; from there her head leads the turn
            kw["turn"] = ekf(t, (0, dict(k=.62)), (te - .15, dict(k=.62)), (te + .2, dict(k=-.10)), (tt, dict(k=-.10)), (tt + .42, dict(k=-.78)))["k"]
        m.draw(c, t, 0, **kw)
        g.draw(c, t, A.talk(a, t), under=beg_ikut, mid=cebis)
        splashes(c, t, 1262, 1420, 26, .55, 7, x - 420, x + 420)
    rain(c, t, .75, .55, .10, 9, clip=None)
    vignette(c, .46)
