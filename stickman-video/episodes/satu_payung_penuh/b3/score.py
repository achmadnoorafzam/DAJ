"""The music of part 3: what film 3 plays under the same shots."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import aras, lagu, muat  # noqa: E402

muat("b3", "score", globals())
_compose, _level = compose, level  # noqa: F821


def compose(tl):
    return lagu(tl, _compose)


def level(tl):
    return aras(tl, _level)
