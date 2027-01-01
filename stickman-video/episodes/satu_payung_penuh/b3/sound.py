"""The sounds of part 3: what is heard in film 3 under the same shots; at the end somebody comes running through the rain."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import bunyi, muat  # noqa: E402

muat("b3", "sound", globals(), [
    ("run(s0 + .15, total - .8, .74, -23, .4, .9, -.1, .1, 30)", "run(s0 + .15, s0 + A.e(\"a10\") + 1.20, .74, -23, .4, .9, -.1, .1, 30)"),       # they stop
    ("hit(fx.thunder(3.6, 18, .3), b[\"endcard\"] + 3.4, -19)", "pass")])
_effects = effects  # noqa: F821


def effects(F):
    bunyi(F, _effects)
    t0, t1, k = F.b["jalan"] + F.V["jalan"].e("a10") + 1.05, F.tl.total, 0   # noqa: F821   wet shoes, far away on the left, quickly nearer
    t = t0
    while t < t1 - .02:
        u = (t - t0) / (t1 - t0)
        F.hit(fx.steps(.1, 9, 700 + k, .5, .9), t, -31 + 10 * u, -.75 + .2 * u, "open", .3 - .1 * u)   # noqa: F821
        t += .29
        k += 1
