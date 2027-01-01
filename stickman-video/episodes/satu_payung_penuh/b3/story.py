"""The whole film "Satu Payung", part 3: film 3 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import kl, lembut, muat, sebutan, tinggal  # noqa: E402

muat("b3", "story", globals())
PLAN = [q if q[0] != "jalan" else ("jalan", "a10", 1.30, 2.35, ("fade", .40)) for q in PLAN]  # noqa: F821   somebody comes running: they look round (part 4)
lembut(globals(), sedap=.35, tunggu=.30, balik=.35)                      # Shila sits in his chair; runs to the door; Mira kneels before her
tinggal(globals(), ("bakar", "terhenti", "title", "dulu", "kurung", "rindu", "endcard"), ("cut", 0))
sebutan(globals(), a08=dict(sounds={"kita": "kite"}))                     # understood here; in other lines it was not
kl(globals(), "i02", "n09", "n11", "a08")
