"""The pictures of part 4: those of film 4, and what had to change for the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat  # noqa: E402

# her marks were missing in three pictures of film 4 (on the road and where she kneels down in the alley); part 3 has just shown them
muat("b4", "shots", globals(), [
    ("    m.draw(c, t, tm, held_f=pole, **k)\n    g.draw(c, t, tg, under=pek(-1)", "    m.draw(c, t, tm, held_f=pole, **(k if \"over\" in k else mira(**k)))\n    g.draw(c, t, tg, under=pek(-1)"),
    ("            g.draw(c, t, under=pek(), mid=tiga._kutip)\n            m.draw(c, t, A.talk(a, t))\n", "            g.draw(c, t, under=pek(), mid=tiga._kutip)\n            m.draw(c, t, A.talk(a, t), **mira())\n")])
