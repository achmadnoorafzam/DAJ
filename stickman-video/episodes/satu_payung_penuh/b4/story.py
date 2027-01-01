"""The whole film "Satu Payung", part 4: film 4 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat, tinggal  # noqa: E402

muat("b4", "story", globals())
tinggal(globals(), ("kenal", "pulangan", "title", "semalam", "endcard"), ("cut", 0))
