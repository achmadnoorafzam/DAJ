"""The pictures of part 4: those of film 4, and what had to change for the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

# her marks were missing in three pictures of film 4 (on the road and where she kneels down in the alley); part 3 has just shown them
muat("b4", "shots", globals(), [
    ("    m.draw(c, t, tm, held_f=pole, **k)\n    g.draw(c, t, tg, under=pek(-1)", "    m.draw(c, t, tm, held_f=pole, **(k if \"over\" in k else mira(**k)))\n    g.draw(c, t, tg, under=pek(-1)"),
    ("            g.draw(c, t, under=pek(), mid=tiga._kutip)\n            m.draw(c, t, A.talk(a, t))\n", "            g.draw(c, t, under=pek(), mid=tiga._kutip)\n            m.draw(c, t, A.talk(a, t), **mira())\n")])


# ================================================================= two ways that film 4 left to a cut: suddenly Shila stood somewhere else
def biru(c, t, d, A):
    """Shila comes out from behind her mother, and then she sees the arm."""
    a = "a02"
    tt = A.w(a, "tangan", n=1) - .2
    ti = A.w(a, "Sama") - .2
    k = smooth(t / d)
    z = lerp(1.95, 2.12, k)
    cx, cy = lerp(430, 446, k), lerp(1010, 985, k)
    m, g, s = di_pintu(HURT, WORRY, CEMAS, mx=318, gx=262, sx=696)
    s.hands(-2, -1, F=NAIK)
    g.walk(.06, .84, 440, swing=0).hands(-1.5, -1, F=(24, 60), B=(28, 40)).hands(tt, tt + .45, F=(118, -30)).body(.50, .95, nod=-.45).body(tt - .2, tt + .3, nod=-.55)
    g.feel(tt, ex(eye=1.1, by=.4, ba=.95, mc=-.2, mw=.18, well=.6, blush=.6, ly=-.5))
    m.feel(tt + .7, TERGAMAM).body(ti, ti + .5, nod=.3).hands(ti, ti + .5, F=(44, 74))
    ambang(c, t, (cx, cy, z), m, g, s, tg=A.talk(a, t), u=.40, luka=1.0)
    vignette(c, .48)


def bukan(c, t, d, A):
    """Out of her father's arms Shila goes back under the umbrella; then her mother speaks."""
    a = "i08"
    tb = A.w(a, "bukan")
    cx, cy, z = push(t, d, (376, 372), (1.94, 2.12), feet=1360, seed=44)
    p = Berpayung(MX_, em=RINDU)
    p.m.feel(.1, ex(eye=.95, by=.05, ba=.6, mc=-.35, mw=.24, well=1, blush=.35)).feel(tb + .2, ex(eye=.9, lid=-.05, ba=.55, mc=-.42, mw=.24, well=1, tear=.5, blush=.35))
    p.g = Actor(S, 640, f=-1, y=GY + 14, e=WORRY).walk(-.30, .72, MX_ + 84, swing=16).turn(.80, 1)
    hujan_tapak(c, t, (cx, cy, z), p=p, r=riz(), tm=A.talk(a, t), gk=dict(turn=lerp(.78, .30, ss(t, 1.14, 1.6))) if t > 1.14 else {})
