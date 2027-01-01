"""The whole film "Satu Payung", part 4: film 4 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import kl, lembut, muat, tinggal  # noqa: E402

muat("b4", "story", globals())
PLAN = [q if q[0] != "biru" else ("biru", "a02", 1.05, .70, ("cut", 0)) for q in PLAN]  # noqa: F821   Shila comes forward before she speaks (shots.py)
lembut(globals(), kenapa=.35)                                            # they sit down
tinggal(globals(), ("kenal", "pulangan", "title", "semalam", "endcard"), ("cut", 0))
kl(globals(), "i07", "n12", "n15", "a05")
