"""Sound design for the 9:16 v2 edit, laid on the edit points of story_v2.py (same generators as sfx.py).
usage: sfx_v2.py OUT_SFX.f32 END_SECONDS"""
import sys

import numpy as np

from sfx import SR, boom, place, reverb, riser, shimmer, swish, whoosh
from story_v2 import AWARD, B, CLOSE, LAST, REVEAL, SPEECH_INTRO, speech_spans


def db(d):
    return 10 ** (d / 20)


def main():
    end = float(sys.argv[2])
    fx = np.zeros((int((end + 1) * SR), 2))

    def cards(t, k=2, level=-21):          # photo cards sliding in from alternating sides
        for j in range(k):
            place(fx, swish(0.34, 1.0, 900, 5000, pan=(-0.6 if j % 2 == 0 else 0.6) if k > 1 else 0.0) * db(level),
                  t - 0.30 + 0.15 * j)

    place(fx, boom(3.0, 60, 30) * db(-12), 1.8)                                 # title
    place(fx, shimmer(3.5) * db(-4), 1.9)
    place(fx, whoosh(1.3, 0.62, 200, 2600) * db(-14), B(5), 'peak')               # into the ballroom clip
    cards(B(7))
    place(fx, whoosh(0.8, 0.5, 400, 4500, pan=(-0.8, 0.8)) * db(-12), B(9), 'peak')  # push to the poster
    place(fx, riser(2.2) * db(-15), B(11), 'end')                                 # name card impact
    place(fx, boom(3.2, 75, 28) * db(-6), B(11))
    place(fx, shimmer(4.0) * db(-6), B(11) + 0.15)
    place(fx, whoosh(1.0, 0.55, 250, 2400) * db(-16), B(13), 'peak')
    cards(B(13))
    cards(B(17), 1)
    cards(B(18), 1, -23)
    place(fx, whoosh(1.0, 0.55, 250, 2400) * db(-17), B(21), 'peak')
    cards(B(21))
    cards(B(25))
    place(fx, whoosh(0.9, 0.5, 300, 5000) * db(-12), B(29), 'peak')               # zoom into the lion dance
    place(fx, boom(2.0, 70, 34) * db(-14), B(29))
    place(fx, whoosh(0.7, 0.5, 400, 4500, pan=(-0.8, 0.8)) * db(-15), B(31), 'peak')
    place(fx, whoosh(0.8, 0.5, 300, 5000) * db(-13), B(33), 'peak')
    place(fx, whoosh(1.0, 0.55, 250, 2400) * db(-17), B(35), 'peak')
    cards(B(35))
    place(fx, boom(2.6, 70, 30) * db(-11), B(AWARD))                              # award ceremony
    place(fx, shimmer(3.0) * db(-10), B(AWARD) + 0.1)
    cards(B(AWARD + 4))
    place(fx, riser(2.6) * db(-13), B(REVEAL), 'end')                             # the award reveal
    place(fx, boom(3.6, 78, 28) * db(-5), B(REVEAL))
    place(fx, shimmer(4.5) * db(-6), B(REVEAL) + 0.1)
    place(fx, whoosh(1.0, 0.55, 250, 2400) * db(-17), B(REVEAL + 3), 'peak')
    cards(B(REVEAL + 3), 1)
    cards(B(REVEAL + 5), 1)
    place(fx, whoosh(1.6, 0.7, 150, 1800) * db(-19), B(SPEECH_INTRO), 'peak')    # into the speech
    place(fx, shimmer(3.5) * db(-11), B(SPEECH_INTRO) + 0.2)
    spans = speech_spans()                                                         # speech: almost silent design
    place(fx, shimmer(3.0) * db(-15), B(spans[4][0]) + 0.3)                       # ... the award named
    place(fx, shimmer(3.5) * db(-14), B(spans[-1][0]) + 0.3)                      # ... the last line
    place(fx, whoosh(1.6, 0.7, 150, 1800) * db(-17), B(CLOSE), 'peak')            # closing
    place(fx, boom(4.0, 55, 28) * db(-14), B(LAST))
    place(fx, shimmer(5.0) * db(-8), B(LAST) + 0.2)
    fx = reverb(fx, 1.8, 0.22)
    fx.astype('<f4').tofile(sys.argv[1])
    print("sfx peak", np.abs(fx).max())


if __name__ == "__main__":
    main()
