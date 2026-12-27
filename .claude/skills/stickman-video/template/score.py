"""Which mood plays where. One cue follows the other without a gap; engine/audio/cues.py describes all 18."""
from cues import *


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e                 # B(shot) start of a shot, W(line, word) and E(line) = end of a line
    question(s, 0, W("n01", "Dan"), B("mother"))
    distance(s, B("mother"), tl.s("m01"), E("m01"), B("title"))
    motif(s, B("title"), B("silent"))
    empty(s, B("silent"), W("n02", "telefon"), B("drive"))
    hope(s, B("drive"), W("n03", "balik"), B("asleep"))
    shock(s, B("asleep"), B("sorry"))
    comfort(s, B("sorry"), W("s01", "Maafkan"), B("embrace") + .3, B("morning"))
    resolve(s, B("morning"), W("n05", "Dia") - .2, B("endcard"), tl.total)
    return s


def level(tl):
    """Extra music level, (second, dB); normally flat. The music steps back under every line by itself."""
    return [(0, 0), (tl.total, 0)]
