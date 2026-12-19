"""Shared bar map for the 9:16 v2 edit (video, score and sound design all read this file).

88 BPM, 4/4: one bar = 2.7273 s.  Bars are 1-based, as in the score.

The speech text is NOT kept in this public repo.  It is read from a local JSON file
(default media2/ucapan_v2.json, or set GALA_UCAPAN), the same way photos and clips stay out of git:

    {"kad": [{"foto": "0137", "separuh_bar": 3, "teks": "Ayat pertama *ditonjolkan*.\\nBaris kedua ..."}, ...],
     "hashtag": ["#Satu  #Dua", "#Tiga"]}

foto = photo number shown above the passage, separuh_bar = length in half-bars (1.36 s each),
teks = the passage word for word; *...* = gold highlight, \\n = line break.
The passages must add up to 36 bars (72 half-bars): the score's speech section is written to that length.
"""
import json
import os

BPM = 88
BAR = 240.0 / BPM


def B(bar):
    return (bar - 1) * BAR


A_SEC, B_SEC, C_SEC = 5, 13, 29     # section starts (same music as v1 up to bar 36)
AWARD = 37                          # award-ceremony build (new)
REVEAL = 45                         # climax: award reveal, certificate, plaque
SPEECH_INTRO = 52
SPEECH = 54

HERE = os.path.dirname(os.path.abspath(__file__))
UCAPAN = os.environ.get('GALA_UCAPAN', os.path.join(HERE, 'media2', 'ucapan_v2.json'))


def _load(path):
    if not os.path.exists(path):
        raise SystemExit(f'Fail teks ucapan tidak dijumpai: {path}\n'
                         'Sediakan fail JSON itu (format dalam story_v2.py / README) atau set GALA_UCAPAN.')
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    return [(c['foto'], int(c['separuh_bar']), c['teks']) for c in d['kad']], list(d.get('hashtag', []))


SPEECH_CARDS, HASHTAGS = _load(UCAPAN)
_HALF = sum(hb for _, hb, _ in SPEECH_CARDS)
if _HALF != 72:
    raise SystemExit(f'Jumlah separuh_bar dalam {UCAPAN} ialah {_HALF}; mesti 72 (36 bar), '
                     'kerana muzik bahagian ucapan ditulis untuk panjang itu.')


def speech_spans():
    """[(start_bar, end_bar)] of every speech card (half-bar resolution)."""
    out, b = [], float(SPEECH)
    for _, hb, _ in SPEECH_CARDS:
        out.append((b, b + hb / 2))
        b += hb / 2
    return out


CLOSE = int(round(speech_spans()[-1][1]))    # closing card
LAST = CLOSE + 4                             # final chord
END = B(LAST) + 7.1
assert abs(speech_spans()[-1][1] - CLOSE) < 1e-9, 'speech must end on a bar line'
