"""Copy the chosen take of every line to work/voice, with silence trimmed off both ends.
usage: pick.py <tts out dir> [id=take[:seconds] ...] [default take]      ":seconds" keeps only the first part of a take"""
import json
import os
import sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES, TAKES                                                     # noqa: E402

DST = os.path.join(HERE, "..", "work", "voice")


def pick(src, choice, default="take0"):
    os.makedirs(DST, exist_ok=True)
    miss = []
    for lid, *_ in LINES:
        take, _, until = choice.get(lid, default).partition(":")
        if take == "film" and not until:            # recordings made by tts.py follow the film's own recipe
            until = TAKES[lid].get("cut", "")
        f = os.path.join(src, take, lid)
        if not os.path.exists(f + ".json"):
            miss.append(lid)
            continue
        m = json.load(open(f + ".json"))
        x, sr = sf.read(f + ".wav", dtype="float32")
        if until:
            x = x[:int(float(until) * sr)]
            m["words"] = [w for w in m["words"] if w[1] < float(until)]
        h = sr // 100
        e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, axis=1))
        on = np.where(e > e.max() * .02)[0]
        a, b = max(0, (on[0] - 3) * h), min(len(x), (on[-1] + 14) * h)
        y = x[a:b].copy()
        n0, n1 = int(.008 * sr), int(.09 * sr)
        y[:n0] *= np.linspace(0, 1, n0)
        y[-n1:] *= np.linspace(1, 0, n1) ** 1.5
        sf.write(os.path.join(DST, lid + ".wav"), y, sr, subtype="PCM_24")
        m["cut"], m["take"] = a / sr, take
        json.dump(m, open(os.path.join(DST, lid + ".json"), "w"), ensure_ascii=False)
    return miss


if __name__ == "__main__":
    ch = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    rest = [a for a in sys.argv[2:] if "=" not in a]
    print("missing:", pick(sys.argv[1], ch, rest[0] if rest else "take0"))
