"""The pictures of part 5: those of film 5; the first one follows straight on from the building site of film 4."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

muat("b5", "shots", globals())


def jawapan(c, t, d, A):
    """That night: the bangle turns in her hand, Sofea beside her has seen it. No look back any more: the whole film has just shown it."""
    a = "n03b"
    t2 = A.w(a, "tapi") - .2
    m, s = berdua(SAD, SAD)  # noqa: F821
    m.hands(-7, -6, F=(54, 46), B=(50, 60)).hands(.9, 1.6, F=(56, 34)).hands(t2 + .1, t2 + .8, F=(50, 52))
    m.hold("F", lambda q, x, y: gelang(q, x + 4, y - 14, 1.3, -6 + 16 * math.sin(t * 1.3), .5 + .5 * math.sin(t * 2.4)))  # noqa: F821
    m.body(-7, -6, nod=.45).body(t2, t2 + .6, nod=.55).feel(t2 + .2, SEMBAB)  # noqa: F821
    s.hands(-7, -6, F=(50, 80)).body(.7, 1.2, lean=5, nod=.25)
    k = glide(t / d, .25)  # noqa: F821
    cam_ = (lerp(598, 520, k), lerp(1012, 986, k), lerp(1.55, 2.30, k))  # noqa: F821
    di_bilik(c, t, cam_, m, s)  # noqa: F821
    label(c, "MALAM TU", t, .55, 3.0, 318)  # noqa: F821
