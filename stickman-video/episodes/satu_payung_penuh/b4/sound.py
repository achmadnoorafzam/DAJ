"""The sounds of part 4: what is heard in film 4 under the same shots; the rain of the road goes on from part 3."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import bunyi, muat  # noqa: E402

muat("b4", "sound", globals())
_effects = effects  # noqa: F821


def effects(F):
    bunyi(F, _effects)
    t1 = F.b["hujung"] + F.V["hujung"].w("p02", "Perempuan") - .16            # until we see the alley he means
    F.bed("rain", 0, t1 + .3, -21, .01, .9, seed=51)
    F.footsteps("biru", -23, hard=.4, wet=.2)                              # Shila's two new ways
    F.footsteps("bukan", -23, hard=.4, wet=.6)
