"""The whole film "Satu Payung", part 3: film 3 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat, tinggal  # noqa: E402

muat("b3", "story", globals())
PLAN = [q if q[0] != "jalan" else ("jalan", "a10", 1.30, 2.35, ("fade", .40)) for q in PLAN]  # noqa: F821   somebody comes running: they look round (part 4)
tinggal(globals(), ("bakar", "terhenti", "title", "dulu", "kurung", "rindu", "endcard"), ("cut", 0))
