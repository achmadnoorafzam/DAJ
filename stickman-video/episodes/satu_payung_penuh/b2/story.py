"""The whole film "Satu Payung", part 2: film 2 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat, tinggal  # noqa: E402

muat("b2", "story", globals())
tinggal(globals(), ("janji", "sorok", "title", "dulu", "adik", "endcard"), ("black", .95))
