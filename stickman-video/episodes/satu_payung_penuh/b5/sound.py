"""The sounds of part 5: what is heard in film 5 under the same shots; in the first picture only the room (film 5 looked back into the rain there)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import bunyi, muat  # noqa: E402

muat("b5", "sound", globals(), [('rumah(b["jawapan"], ta, 10)', 'rumah(b["jawapan"] - 2, b["rakaman"], 10)'), ("rain(ta, tp, -24, 12)", "pass"), ('rumah(tp, b["rakaman"], 14)', "pass")])
_effects = effects  # noqa: F821


def effects(F):
    bunyi(F, _effects)
