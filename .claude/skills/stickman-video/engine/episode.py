"""Finds the story the engine is working on. studio.py sets EPISODE=/path/to/episode; without it the current folder is used.

An episode folder holds only story: story.py (words, voices, shot list), shots.py (what happens in the picture),
score.py (which music cue goes where) and sound.py (which noise is heard when). work/ and output/ are made next to them."""
import os
import sys

ENGINE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.abspath(os.environ.get("EPISODE") or os.getcwd())
WORK = os.path.join(DIR, "work")
for _p in (DIR, os.path.join(ENGINE, "audio"), ENGINE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
if not os.path.exists(os.path.join(DIR, "story.py")):
    raise SystemExit(f"no story.py in {DIR}: give the episode folder, or make one with  studio.py new <folder>")
import story                                                              # noqa: E402

NAME = os.path.basename(DIR).replace("_", "-")
LINES = story.LINES
TEXT = {l[0]: l[3] for l in LINES}
WHO = {l[0]: l[1] for l in LINES}
NARR = {l[0]: bool(l[2]) for l in LINES}
for _l in LINES:                                                          # catch typing slips before anything slow runs
    assert _l[1] in story.VOICES, f"{_l[0]}: no voice called {_l[1]!r} in VOICES"
for _k, _v in getattr(story, "CAPS", {}).items():
    assert " ".join(_v).replace("/ ", "").split() == TEXT[_k].split(), f"CAPS[{_k!r}] does not repeat the words of the line exactly"
for _s in story.PLAN:
    assert _s[1] is None or _s[1] in TEXT, f"PLAN: shot {_s[0]!r} uses unknown line {_s[1]!r}"
_used = [s[1] for s in story.PLAN if s[1]]
assert sorted(_used) == sorted(TEXT), f"PLAN and LINES differ: {sorted(set(_used) ^ set(TEXT)) or 'a line is used twice'}"
