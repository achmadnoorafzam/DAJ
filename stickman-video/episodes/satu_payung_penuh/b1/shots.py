"""The pictures of part 1: those of film 1, and what had to change for the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

muat("b1", "shots", globals())

from kad import nama  # noqa: E402

_mend, _ending = mend, ending  # noqa: F821


def mend(c, t, d, A):
    """Nobody says "Nama aku Mira" any more: in the first quiet picture everybody gets a name."""
    _mend(c, t, d, A)
    t1 = A.w("n03", "suami") - .16                                       # then the picture is the needle
    if t < t1:
        cx, cy, z = push(t, t1, (566, 540), (1.24, 1.44), feet=1236, seed=2)   # noqa: F821   the camera of mend_wide
        for s, x, y, t0 in (("RIZAL", 330, 868, .40), ("SHILA", 640, 1018, .65), ("MIRA", 838, 874, .90)):
            nama(c, s, 540 + (x - cx) * z, 960 + (y - cy) * z, prog(t, t0, t0 + .36))


def ending(c, t, d, A):
    _ending(c, t, d, A)
    full(c, "#000000", ss(t, d - .55, d - .10))
