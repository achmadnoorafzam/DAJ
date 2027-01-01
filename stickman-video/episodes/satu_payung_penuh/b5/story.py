"""The whole film "Satu Payung", part 5: film 5 of the series without its hook, title and "before this". Its closing word TAMAT closes the whole film."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import muat, tinggal  # noqa: E402

muat("b5", "story", globals())
tinggal(globals(), ("rebah", "title"), ("cut", 0))
# film 4 has just ended with "should I take it?": from the line that told the story so far only the answer stays (potong.py cuts it out of the approved recording)
PLAN[0] = ("jawapan", "n03b", 1.70, .80, ("cut", 0))  # noqa: F821
LINES = [("n03b", "isteri", 1, "Aku ambil... tapi hati aku belum ada jawapan.", "quiet, sad, intimate storytelling, slow")] + [q for q in LINES if q[0] != "n03"]  # noqa: F821
CAPS["n03b"] = ["Aku ambil...", "tapi hati aku / belum ada jawapan."]  # noqa: F821
CAPS.pop("n03", None)  # noqa: F821
