"""The sounds of part 2: what is heard in film 2 under the same shots."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import bunyi, muat  # noqa: E402

muat("b2", "sound", globals())
_effects = effects  # noqa: F821


def effects(F):
    bunyi(F, _effects)
