"""Which mood plays where. The cues themselves live in the engine (audio/cues.py)."""
from cues import *


def compose(tl):
    s, B, W, E = Score(), tl.t, tl.w, tl.e
    question(s, 0, W("n01", "demi"), B("hook_b"))
    twist(s, B("hook_b"), W("n02", "kaya"), W("n02", "aku", 2), B("title"))
    motif(s, B("title"), B("leak"))
    home(s, B("leak"), B("arrive"))
    threat(s, B("arrive"), B("reply"))
    devotion(s, B("reply"), W("i01", "Tapi") - .22, B("walkaway"), W("i02", "asalkan"), B("care"))
    care(s, B("care"), B("pawn_give"), B("promise"), E("s01"), B("rise"))
    fortune(s, B("rise"), W("n10", "kedai") - .10, W("n10", "syarikat") - .12, B("lonely"))
    empty(s, B("lonely"), W("n11", "Tapi") - .25, B("passby"))
    distance(s, B("passby"), tl.s("s02"), E("s02"), B("ironing"))
    suspicion(s, B("ironing"), W("n12", "ada") - .55, W("n12", "gincu"), W("n12", "Bukan") - .30, B("anniversary"))
    hope(s, B("anniversary"), W("n13", "aku", 2) - .30, B("reveal"))
    discovery(s, B("reveal"), W("n14", "aku"), W("n14", "Sedang"), B("impact"))
    shock(s, B("impact"), B("confront"))
    confrontation(s, B("confront"), W("i03", "Kenapa"), B("reject"), W("s03", "Awak"), B("breakdown"))
    heartbreak(s, B("breakdown"), W("n15", "orang"), W("n15", "biarkan"), B("child"))
    comfort(s, B("child"), W("a01", "Biar"), E("a01"), B("ending"))
    resolve(s, B("ending"), W("n16", "Tapi") - .42, B("endcard"), tl.total)
    return s


def level(tl):
    """Extra music level over time: (second, dB). It ducks under the voice by itself; this is only for dramatic moments."""
    B = tl.t
    return [(0, 0), (B("title"), 0), (B("title") + .3, 0), (B("leak") + .6, 1), (B("arrive"), 0), (B("lonely"), 0), (B("lonely") + 1.5, 3), (B("anniversary") - .5, 3),
            (B("anniversary") + .5, 0), (B("impact") - .02, 1.5), (B("impact") + .06, -14), (B("impact") + 1.6, -14), (B("impact") + 2.2, 0), (B("child"), 0),
            (B("endcard"), 0), (B("endcard") + .5, -.5), (tl.total, -.5)]
