"""The music of part 5: what film 5 plays under the same shots; the first picture has the bangle's music from its beginning."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import aras, lagu, muat, penuh  # noqa: E402

MULA = [0.0]
muat("b5", "score", globals(), [('gold(s, B("jawapan"), W("n03", "gelang") - .1, W("n03", "tapi") - .2, False)', 'gold(s, MULA[0] + .10, MULA[0] + .75, W("n03", "tapi") - .2, False)')])
_compose, _level = compose, level  # noqa: F821


def compose(tl):
    MULA[0] = penuh(tl)[1]
    return lagu(tl, _compose)


def level(tl):
    return aras(tl, _level, hujung=0)
