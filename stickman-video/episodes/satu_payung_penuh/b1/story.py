"""The whole film "Satu Payung", part 1: film 1 of the series without its closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import KL, lembut, muat, sebutan, tinggal  # noqa: E402

muat("b1", "story", globals())
_lain = {"mend": ("mend", "n03", 1.25, .40, ("fade", .45)),                      # a moment longer: everybody gets a name here
         "ending": ("ending", "n18", .45, 1.45, ("black", .60))}                # time for the picture to go dark before "Seminggu kemudian..."
PLAN = [_lain.get(q[0], q) for q in PLAN]  # noqa: F821
lembut(globals(), child=.40)                                             # the umbrella lay in the street and is now in the child's hand
tinggal(globals(), ("endcard",))
sebutan(globals(),
        n15=dict(style=KL + "hurt, quiet, bitter storytelling, very slow", sounds={"dia": "die"}, seeds=(120, 170, 220, 270)),
        n17=dict(style=KL + "deeply sad, soft voice, holding back tears, very slow", sounds={"selama": "selame"}))
# a01 ("Ibu... jangan menangis. Biar adik payungkan ibu.") is called Indonesian in every take: none of its words ends in the -a that Kuala Lumpur speaks differently, so nobody can hear it.
# The recording of the film stays.
