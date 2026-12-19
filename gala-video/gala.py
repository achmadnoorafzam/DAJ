"""Edit decision list for the WCQA charity gala highlight (19 Dec 2026), 16:9 and 9:16.

Music: 88 BPM, 4/4 -> one bar = 2.7273 s.  Scene boundaries sit on bar lines (see compose.py).
"""
import os

import numpy as np

from engine import KB, Assets, decode_clip, gold_gradient, ornament, text_layer, Layer, GOLD
from scenes import CardScene, Caption, ClipScene, Full, PortraitCard, Split, Timeline, gradient_bg

BPM = 88
BAR = 240.0 / BPM


def B(bar):
    return (bar - 1) * BAR


HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('GALA_SRC', os.path.join(HERE, 'media'))
FONTDIR = os.environ.get('GALA_FONTS', os.path.join(HERE, 'fonts'))
CLIP = os.path.join(SRC, 'VID-20261219-WA0052.mp4')
F = {
    'cinzel': f'{FONTDIR}/Cinzel[wght].ttf',
    'serif': f'{FONTDIR}/CormorantGaramond[wght].ttf',
    'serif_italic': f'{FONTDIR}/CormorantGaramond-Italic[wght].ttf',
    'sans_semibold': '/usr/share/fonts/opentype/montserrat/Montserrat-SemiBold.otf',
    'sans_medium': '/usr/share/fonts/opentype/montserrat/Montserrat-Medium.otf',
    'cjk': '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',
}
CJK_SC = 2
END = B(49) + 7.1          # final chord at bar 49 rings ~7 s

T_ZH = '慈善有爱 · 荣耀绽放'
TAG_ZH = '以爱同行 · 共襄善举 · 携手点亮希望'
TAG_EN = 'Together for Love · Together for a Brighter Tomorrow'
NAME1, NAME2 = 'DATUK MOHD AZIS', 'BIN HJ JAMMAN'


def assets():
    return Assets(lambda k: os.path.join(SRC, f'IMG-20261219-WA{k}.jpg'))


def clip_loader(start, w, h, vf='', gamma=1.10):
    eq = f'eq=brightness=0.03:contrast=1.07:saturation=1.12:gamma={gamma}'
    return lambda dur: decode_clip(CLIP, start, dur, w, h, vf_extra=(vf + ',' if vf else '') + eq)


def T(text, key, size, **kw):
    idx = CJK_SC if key == 'cjk' else 0
    return text_layer(text, F[key], size, index=idx, **kw)


def title_elements(W, H, t0, cx=None, scale=1.0, y0=None):
    cx = W / 2 if cx is None else cx
    s = scale
    y = (H / 2 - 222 * s) if y0 is None else y0
    zh = T(T_ZH, 'cjk', int(118 * s), fill='gold', glow=0.30)
    v2 = T('2.0', 'cinzel', int(46 * s), wght=700, fill='gold', glow=0.2)
    out = [
        dict(layer=T('MAJLIS MAKAN MALAM AMAL', 'sans_semibold', int(30 * s), tracking=int(12 * s), fill='gold'),
             x=cx, y=y, t_in=t0 + 1.0, dur=0.9),
        dict(layer=zh, x=cx - 26 * s, y=y + 112 * s, t_in=t0 + 1.8, dur=1.1, kind='scale', s0=1.10, blur0=12, sweep_at=t0 + 3.6),
        dict(layer=v2, x=cx - 26 * s + (zh.w - 2 * zh.padx) / 2 + 42 * s, y=y + 88 * s, t_in=t0 + 2.6, dur=0.8),
        dict(layer=T('Charity with Love · Glory in Bloom', 'serif_italic', int(52 * s), wght=500, fill='#f5ecd9'),
             x=cx, y=y + 228 * s, t_in=t0 + 2.9, dur=1.0),
        dict(layer=ornament(int(440 * s)), x=cx, y=y + 292 * s, t_in=t0 + 3.4, dur=0.9, kind='grow'),
        dict(layer=T('SEMPENA SAMBUTAN HARI LAHIR YM TENGKU PUTERI ROSMAWINI', 'sans_medium', int(24 * s), tracking=int(4 * s),
                     fill='#f5ecd9'), x=cx, y=y + 350 * s, t_in=t0 + 3.8, dur=0.9),
        dict(layer=T('& MAJLIS ANUGERAH KEHORMATAN ANTARABANGSA', 'sans_medium', int(24 * s), tracking=int(4 * s),
                     fill='#f5ecd9'), x=cx, y=y + 390 * s, t_in=t0 + 4.0, dur=0.9),
        dict(layer=T('19 DISEMBER 2026   ·   HXC GRAND BALLROOM, UNITED POINT KL', 'sans_semibold', int(22 * s),
                     tracking=int(6 * s), fill='gold'), x=cx, y=y + 470 * s, t_in=t0 + 4.6, dur=0.9),
    ]
    return out


def name_elements(W, H, t0, cx=None, scale=1.0, y0=None, intro='ANTARA TETAMU JEMPUTAN YANG HADIR'):
    cx = W / 2 if cx is None else cx
    s = scale
    y = (H / 2 - 160 * s) if y0 is None else y0
    return [
        dict(layer=T(intro, 'sans_semibold', int(28 * s), tracking=int(10 * s), fill='#f5ecd9'),
             x=cx, y=y, t_in=t0 + 0.35, dur=0.9),
        dict(layer=T(NAME1, 'cinzel', int(112 * s), wght=700, fill='gold', glow=0.38), x=cx, y=y + 118 * s,
             t_in=t0 - 0.06, dur=0.7, kind='scale', s0=1.16, blur0=12, sweep_at=t0 + 1.25),
        dict(layer=T(NAME2, 'cinzel', int(112 * s), wght=700, fill='gold', glow=0.38), x=cx, y=y + 248 * s,
             t_in=t0 + 0.10, dur=0.7, kind='scale', s0=1.16, blur0=12, sweep_at=t0 + 1.45),
        dict(layer=ornament(int(560 * s)), x=cx, y=y + 342 * s, t_in=t0 + 0.6, dur=0.9, kind='grow'),
    ]


def closing_elements(W, H, t0, cx=None, scale=1.0, y0=None):
    cx = W / 2 if cx is None else cx
    s = scale
    y = (H / 2 - 212 * s) if y0 is None else y0
    t_out = B(49) - 0.5
    els = [
        dict(layer=T('Bersama memeriahkan malam penuh bermakna', 'serif_italic', int(50 * s), wght=500, fill='#f5ecd9'),
             x=cx, y=y, t_in=t0 + 0.6, dur=1.0, t_out=t_out),
        dict(layer=T(NAME1, 'cinzel', int(100 * s), wght=700, fill='gold', glow=0.35), x=cx, y=y + 116 * s,
             t_in=t0 + 1.1, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.6, t_out=t_out),
        dict(layer=T(NAME2, 'cinzel', int(100 * s), wght=700, fill='gold', glow=0.35), x=cx, y=y + 232 * s,
             t_in=t0 + 1.3, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.8, t_out=t_out),
        dict(layer=ornament(int(480 * s)), x=cx, y=y + 318 * s, t_in=t0 + 1.9, dur=0.9, kind='grow', t_out=t_out),
        dict(layer=T(T_ZH + ' 2.0', 'cjk', int(46 * s), fill='gold', glow=0.2), x=cx, y=y + 388 * s,
             t_in=t0 + 2.4, dur=0.9, t_out=t_out),
        dict(layer=T('19.12.2026   ·   HXC GRAND BALLROOM, UNITED POINT KL', 'sans_medium', int(22 * s), tracking=int(6 * s),
                     fill='#f5ecd9'), x=cx, y=y + 452 * s, t_in=t0 + 2.8, dur=0.9, t_out=t_out),
        # final tagline on the last chord
        dict(layer=T(TAG_ZH, 'cjk', int(52 * s), fill='gold', glow=0.25), x=cx, y=H / 2 - 50 * s,
             t_in=B(49) + 0.2, dur=1.2, t_out=END - 3.2, out_dur=1.0),
        dict(layer=T(TAG_EN, 'serif_italic', int(46 * s) if W > H else int(40 * s), wght=500, fill='#f5ecd9'),
             x=cx, y=H / 2 + 40 * s, t_in=B(49) + 0.7, dur=1.2, t_out=END - 3.2, out_dur=1.0),
    ]
    return els


def vline(h, w=2):
    a = np.zeros((h, w, 1), np.float32) + 1
    a[..., 0] *= np.clip(1 - np.abs(np.linspace(-1, 1, h, dtype=np.float32))[:, None] ** 4, 0, 1)
    return Layer(a * GOLD, a)


# ===================================================================== 16:9
def build_169(W=1920, H=1080):
    A = assets()
    S = []

    S.append(CardScene(B(1), B(5), W, H, particles=130, bokeh=16, seed=2, elements=title_elements(W, H, B(1)),
                       dust=1.0))
    for e in S[-1].elements:
        e['t_out'] = B(5) - 0.9
        e['out_dur'] = 0.7
    S.append(ClipScene(B(5), B(7), clip_loader(20.9, 608, 1080), W, H))
    S.append(Full(B(7), B(9), A, '0073', KB(0.5, 0.5, 1.0, 1.10), W, H))

    # poster + practical info
    poster = A.photo('0091')
    import cv2
    ph = 860
    pw = int(round(poster.shape[1] * ph / poster.shape[0]))
    from engine import card_layer, unsharp
    pimg = unsharp(cv2.resize(poster, (pw, ph), interpolation=cv2.INTER_AREA), 0.8, 0.25)
    pcard = card_layer(pimg)
    t0 = B(9)

    def poster_card(frame, t, t0=t0):
        from engine import ease_out, lerp
        p = ease_out((t - (t0 - 0.35)) / 0.9)
        pcard.draw(frame, 560 - (1 - p) * 60, 540, opacity=min(1.0, p * 1.5), scale=lerp(1.0, 1.035, (t - t0) / 6))

    xl = 990
    info = [
        dict(layer=T(T_ZH + ' 2.0', 'cjk', 44, fill='gold', glow=0.15), x=xl, y=232, t_in=t0 + 0.3, align='left'),
        dict(layer=T('TARIKH', 'sans_semibold', 22, tracking=8, fill='gold'), x=xl, y=338, t_in=t0 + 0.55, align='left'),
        dict(layer=T('19 Disember 2026', 'serif', 62, wght=600, fill='#f5ecd9'), x=xl, y=394, t_in=t0 + 0.7, align='left'),
        dict(layer=T('MASA', 'sans_semibold', 22, tracking=8, fill='gold'), x=xl, y=496, t_in=t0 + 0.95, align='left'),
        dict(layer=T('6.00 petang', 'serif', 62, wght=600, fill='#f5ecd9'), x=xl, y=552, t_in=t0 + 1.1, align='left'),
        dict(layer=T('TEMPAT', 'sans_semibold', 22, tracking=8, fill='gold'), x=xl, y=654, t_in=t0 + 1.35, align='left'),
        dict(layer=T('HXC Grand Ballroom', 'serif', 62, wght=600, fill='#f5ecd9'), x=xl, y=710, t_in=t0 + 1.5, align='left'),
        dict(layer=T('United Point KL', 'serif', 46, wght=500, fill='#e9dcc0'), x=xl, y=768, t_in=t0 + 1.65, align='left'),
        dict(layer=vline(600), x=930, y=520, t_in=t0 + 0.2, dur=1.0, kind='fade'),
    ]
    sc = CardScene(t0, B(11), W, H, bg=lambda: A.blurred_cover('0091', W, H, dark=0.30, desat=0.15), particles=60, bokeh=8, seed=4,
                   elements=info, dust=0.7)
    sc.photo_card = poster_card
    S.append(sc)

    # name card on the impact (bar 11)
    S.append(CardScene(B(11), B(13), W, H, bg=lambda: A.blurred_cover('0090', W, H, dark=0.30), particles=120, bokeh=14, seed=6,
                       elements=name_elements(W, H, B(11)), burst_at=B(11), dust=1.0))
    for e in S[-1].elements:                     # name gone before the next photo dissolves in
        e['t_out'] = B(13) - 1.05
        e['out_dur'] = 0.55

    S.append(Full(B(13), B(15), A, '0075', KB(0.5, 0.52, 1.10, 1.0, 0.05, 0), W, H))
    S.append(Split(B(15), B(17), A, ['0076', '0083'], [KB(0.5, 0.47, 1.0, 1.08), KB(0.55, 0.45, 1.08, 1.0)], W, H))
    S.append(Full(B(17), B(19), A, '0079', KB(0.45, 0.55, 1.0, 1.10, 0.05, 0), W, H))
    S.append(Split(B(19), B(21), A, ['0084', '0087', '0085'],
                   [KB(0.47, 0.55, 1.0, 1.07), KB(0.42, 0.58, 1.07, 1.0), KB(0.5, 0.6, 1.0, 1.07)], W, H, dirs=[1, -1, 1]))
    S.append(Full(B(21), B(23), A, '0082', KB(0.48, 0.55, 1.0, 1.09), W, H))
    S.append(Split(B(23), B(25), A, ['0054', '0074'], [KB(0.45, 0.47, 1.0, 1.08), KB(0.55, 0.45, 1.08, 1.0)], W, H))
    S.append(Full(B(25), B(27), A, '0100', KB(0.62, 0.45, 1.10, 1.0, -0.04, 0), W, H))
    S.append(Split(B(27), B(29), A, ['0078', '0086'], [KB(0.62, 0.5, 1.0, 1.08), KB(0.5, 0.5, 1.08, 1.0)], W, H))

    t0 = B(29)
    lion = [
        dict(layer=T('PERSEMBAHAN', 'sans_semibold', 30, tracking=12, fill='gold'), x=1130, y=456, t_in=t0 + 0.35, align='left'),
        dict(layer=T('Tarian Singa', 'serif_italic', 118, wght=600, fill='#f5ecd9'), x=1122, y=560, t_in=t0 + 0.55,
             align='left', dur=1.0),
        dict(layer=ornament(300), x=1130 + 150, y=650, t_in=t0 + 0.9, kind='grow'),
    ]
    S.append(PortraitCard(t0, B(31), A, '0081', KB(0.40, 0.5, 1.0, 1.08), W, H, card_h=930, cx=620, cy=540,
                          elements=lion, seed=8))
    S.append(Split(B(31), B(33), A, ['0088', '0090'], [KB(0.5, 0.36, 1.0, 1.08), KB(0.5, 0.45, 1.08, 1.0)], W, H))
    S.append(ClipScene(B(33), B(35), clip_loader(8.0, 608, 1080, gamma=1.22), W, H, zoom=(1.04, 1.0)))
    S.append(Full(B(35), B(36), A, '0110', KB(0.5, 0.55, 1.0, 1.07, 0.03, 0), W, H))
    S.append(Full(B(36), B(37), A, '0095', KB(0.5, 0.5, 1.07, 1.0, -0.03, 0), W, H))
    S.append(Full(B(37), B(39), A, '0103', KB(0.5, 0.42, 1.0, 1.10), W, H))
    S.append(PortraitCard(B(39), B(41), A, '0089', KB(0.45, 0.55, 1.0, 1.06), W, H, card_h=960, cx=960, cy=540, seed=9,
                          particles=50))
    S.append(Full(B(41), B(43), A, '0105', KB(0.5, 0.45, 1.10, 1.0, 0.03, 0), W, H))
    S.append(Full(B(43), B(45), A, '0109', KB(0.40, 0.45, 1.0, 1.10, 0.03, 0), W, H))
    S.append(CardScene(B(45), END, W, H, bg=lambda: A.blurred_cover('0077', W, H, dark=0.28), bg_zoom=(1.0, 1.10), particles=120,
                       bokeh=14, seed=12, elements=closing_elements(W, H, B(45))))

    TR = {1: ('leak', 1.2), 2: ('dissolve', 0.8), 3: ('push', 0.7), 4: ('flash', 0.45), 5: ('leak', 0.9), 6: ('reveal', 0.85),
          7: ('dissolve', 0.7), 8: ('reveal', 0.95), 9: ('leak', 0.8), 10: ('reveal', 0.85), 11: ('dissolve', 0.7),
          12: ('reveal', 0.85), 13: ('zoom', 0.6), 14: ('reveal', 0.7), 15: ('zoom', 0.5), 16: ('cut', 0), 17: ('cut', 0),
          18: ('flash', 0.45), 19: ('dissolve', 0.6), 20: ('zoom', 0.5), 21: ('leak', 0.8), 22: ('dissolve', 1.4)}
    caps = [
        Caption(B(5) + 0.7, B(7) - 0.6, 'HXC GRAND BALLROOM', 'United Point KL', W=W, H=H, fonts=F),
        Caption(B(21) + 0.6, B(23) - 0.6, 'SEMPENA HARI LAHIR', 'YM Tengku Puteri Rosmawini', W=W, H=H, fonts=F),
        Caption(B(37) + 0.6, B(39) - 0.6, 'MAJLIS ANUGERAH KEHORMATAN ANTARABANGSA', 'International Honour Awards Ceremony',
                W=W, H=H, fonts=F),
    ]
    return Timeline(W, H, S, TR, caps, end=END)


# ===================================================================== 9:16
def fit(text, key, size, max_w, tracking=0, wght=None):
    """Largest size <= size whose rendered width fits max_w."""
    from engine import font
    idx = CJK_SC if key == 'cjk' else 0
    while size > 10:
        f = font(F[key], size, wght, idx)
        w = (sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)) if tracking else f.getlength(text)
        if w <= max_w:
            return size
        size -= 2
    return size


def title_elements_v(W, H, t0):
    cx, y = W / 2, 640
    zs = fit(T_ZH, 'cjk', 100, 840)
    zh = T(T_ZH, 'cjk', zs, fill='gold', glow=0.30)
    v2 = T('2.0', 'cinzel', int(zs * 0.4), wght=700, fill='gold', glow=0.2)
    lines = ['SEMPENA SAMBUTAN HARI LAHIR', 'YM TENGKU PUTERI ROSMAWINI', '& MAJLIS ANUGERAH KEHORMATAN ANTARABANGSA']
    ls = min(fit(l, 'sans_medium', 26, 960, tracking=3) for l in lines)
    out = [
        dict(layer=T('MAJLIS MAKAN MALAM AMAL', 'sans_semibold', 30, tracking=10, fill='gold'), x=cx, y=y, t_in=t0 + 1.0, dur=0.9),
        dict(layer=zh, x=cx - 22, y=y + 118, t_in=t0 + 1.8, dur=1.1, kind='scale', s0=1.10, blur0=12, sweep_at=t0 + 3.6),
        dict(layer=v2, x=cx - 22 + (zh.w - 2 * zh.padx) / 2 + 36, y=y + 96, t_in=t0 + 2.6, dur=0.8),
        dict(layer=T('Charity with Love · Glory in Bloom', 'serif_italic', fit('Charity with Love · Glory in Bloom', 'serif_italic', 54, 900, wght=500),
                     wght=500, fill='#f5ecd9'), x=cx, y=y + 236, t_in=t0 + 2.9, dur=1.0),
        dict(layer=ornament(420), x=cx, y=y + 306, t_in=t0 + 3.4, dur=0.9, kind='grow'),
    ]
    for k, l in enumerate(lines):
        out.append(dict(layer=T(l, 'sans_medium', ls, tracking=3, fill='#f5ecd9'), x=cx, y=y + 366 + k * 44, t_in=t0 + 3.8 + 0.15 * k, dur=0.9))
    out += [
        dict(layer=T('19 DISEMBER 2026', 'sans_semibold', 28, tracking=7, fill='gold'), x=cx, y=y + 548, t_in=t0 + 4.5, dur=0.9),
        dict(layer=T('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_semibold', fit('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_semibold', 24, 940, tracking=5),
                     tracking=5, fill='gold'), x=cx, y=y + 594, t_in=t0 + 4.65, dur=0.9),
    ]
    return out


def name_elements_v(W, H, t0):
    cx, y = W / 2, 720
    intro = 'ANTARA TETAMU JEMPUTAN YANG HADIR'
    ns = min(fit(NAME1, 'cinzel', 104, 960, wght=700), fit(NAME2, 'cinzel', 104, 960, wght=700))
    return [
        dict(layer=T(intro, 'sans_semibold', fit(intro, 'sans_semibold', 28, 940, tracking=8), tracking=8, fill='#f5ecd9'),
             x=cx, y=y, t_in=t0 + 0.35, dur=0.9),
        dict(layer=T(NAME1, 'cinzel', ns, wght=700, fill='gold', glow=0.38), x=cx, y=y + 40 + ns * 0.95,
             t_in=t0 - 0.06, dur=0.7, kind='scale', s0=1.16, blur0=12, sweep_at=t0 + 1.25),
        dict(layer=T(NAME2, 'cinzel', ns, wght=700, fill='gold', glow=0.38), x=cx, y=y + 40 + ns * 2.1,
             t_in=t0 + 0.10, dur=0.7, kind='scale', s0=1.16, blur0=12, sweep_at=t0 + 1.45),
        dict(layer=ornament(520), x=cx, y=y + 40 + ns * 2.95, t_in=t0 + 0.6, dur=0.9, kind='grow'),
    ]


def closing_elements_v(W, H, t0):
    cx, y = W / 2, 700
    t_out = B(49) - 0.5
    l1 = 'Bersama memeriahkan malam penuh bermakna'
    ns = min(fit(NAME1, 'cinzel', 96, 940, wght=700), fit(NAME2, 'cinzel', 96, 940, wght=700))
    tag_en = TAG_EN
    return [
        dict(layer=T(l1, 'serif_italic', fit(l1, 'serif_italic', 50, 940, wght=500), wght=500, fill='#f5ecd9'),
             x=cx, y=y, t_in=t0 + 0.6, dur=1.0, t_out=t_out),
        dict(layer=T(NAME1, 'cinzel', ns, wght=700, fill='gold', glow=0.35), x=cx, y=y + 40 + ns * 0.95,
             t_in=t0 + 1.1, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.6, t_out=t_out),
        dict(layer=T(NAME2, 'cinzel', ns, wght=700, fill='gold', glow=0.35), x=cx, y=y + 40 + ns * 2.1,
             t_in=t0 + 1.3, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.8, t_out=t_out),
        dict(layer=ornament(460), x=cx, y=y + 40 + ns * 2.95, t_in=t0 + 1.9, dur=0.9, kind='grow', t_out=t_out),
        dict(layer=T(T_ZH + ' 2.0', 'cjk', 48, fill='gold', glow=0.2), x=cx, y=y + 110 + ns * 3.2,
             t_in=t0 + 2.4, dur=0.9, t_out=t_out),
        dict(layer=T('19.12.2026', 'sans_semibold', 26, tracking=7, fill='#f5ecd9'), x=cx, y=y + 180 + ns * 3.2,
             t_in=t0 + 2.8, dur=0.9, t_out=t_out),
        dict(layer=T('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_medium', fit('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_medium', 24, 940, tracking=5),
                     tracking=5, fill='#f5ecd9'), x=cx, y=y + 222 + ns * 3.2, t_in=t0 + 2.95, dur=0.9, t_out=t_out),
        dict(layer=T(TAG_ZH, 'cjk', fit(TAG_ZH, 'cjk', 56, 900), fill='gold', glow=0.25), x=cx, y=H / 2 - 70,
             t_in=B(49) + 0.2, dur=1.2, t_out=END - 3.2, out_dur=1.0),
        dict(layer=T('Together for Love', 'serif_italic', 52, wght=500, fill='#f5ecd9'), x=cx, y=H / 2 + 20,
             t_in=B(49) + 0.7, dur=1.2, t_out=END - 3.2, out_dur=1.0),
        dict(layer=T('Together for a Brighter Tomorrow', 'serif_italic', 52, wght=500, fill='#f5ecd9'), x=cx, y=H / 2 + 88,
             t_in=B(49) + 0.9, dur=1.2, t_out=END - 3.2, out_dur=1.0),
    ]


def build_916(W=1080, H=1920):
    import cv2
    from engine import card_layer, unsharp, ease_out, lerp
    A = assets()
    S = []
    S.append(CardScene(B(1), B(5), W, H, particles=150, bokeh=14, seed=2, elements=title_elements_v(W, H, B(1))))
    for e in S[-1].elements:
        e['t_out'] = B(5) - 0.9
        e['out_dur'] = 0.7
    S.append(ClipScene(B(5), B(7), clip_loader(20.9, 576, 1024), W, H, panel=False, zoom=(1.0, 1.04)))
    S.append(Split(B(7), B(9), A, ['0073', '0077'], [KB(0.5, 0.5, 1.0, 1.08), KB(0.5, 0.55, 1.08, 1.0)], W, H, axis='y'))

    poster = A.photo('0091')
    ph = 900
    pw = int(round(poster.shape[1] * ph / poster.shape[0]))
    pcard = card_layer(unsharp(cv2.resize(poster, (pw, ph), interpolation=cv2.INTER_AREA), 0.8, 0.25))
    t0 = B(9)

    def poster_card(frame, t, t0=t0):
        p = ease_out((t - (t0 - 0.35)) / 0.9)
        pcard.draw(frame, W / 2, 700 - (1 - p) * 60, opacity=min(1.0, p * 1.5), scale=lerp(1.0, 1.03, (t - t0) / 6))

    cx = W / 2
    info = [
        dict(layer=T('19 DISEMBER 2026  ·  6.00 PETANG', 'sans_semibold', 30, tracking=6, fill='gold'), x=cx, y=1238, t_in=t0 + 0.6),
        dict(layer=T('HXC Grand Ballroom', 'serif', 64, wght=600, fill='#f5ecd9'), x=cx, y=1306, t_in=t0 + 0.85),
        dict(layer=T('United Point KL', 'serif', 46, wght=500, fill='#e9dcc0'), x=cx, y=1366, t_in=t0 + 1.0),
    ]
    sc = CardScene(t0, B(11), W, H, bg=lambda: A.blurred_cover('0091', W, H, dark=0.30, desat=0.15), particles=70, bokeh=8, seed=4,
                   elements=info, dust=0.7)
    sc.photo_card = poster_card
    S.append(sc)
    S.append(CardScene(B(11), B(13), W, H, bg=lambda: A.blurred_cover('0090', W, H, dark=0.30), particles=140, bokeh=12, seed=6,
                       elements=name_elements_v(W, H, B(11)), burst_at=B(11)))
    for e in S[-1].elements:
        e['t_out'] = B(13) - 1.05
        e['out_dur'] = 0.55
    S.append(Split(B(13), B(15), A, ['0075', '0079'], [KB(0.5, 0.5, 1.0, 1.08), KB(0.45, 0.55, 1.08, 1.0)], W, H, axis='y'))
    S.append(Full(B(15), B(17), A, '0076', KB(0.5, 0.47, 1.0, 1.08), W, H))
    S.append(Full(B(17), B(19), A, '0084', KB(0.47, 0.52, 1.08, 1.0), W, H))
    S.append(Full(B(19), B(21), A, '0083', KB(0.55, 0.45, 1.0, 1.08), W, H))
    S.append(Split(B(21), B(23), A, ['0082', '0109'], [KB(0.48, 0.55, 1.0, 1.08), KB(0.40, 0.45, 1.08, 1.0)], W, H, axis='y'))
    S.append(Full(B(23), B(25), A, '0074', KB(0.55, 0.45, 1.0, 1.08), W, H))
    S.append(Split(B(25), B(27), A, ['0100', '0106'], [KB(0.7, 0.45, 1.0, 1.08), KB(0.5, 0.45, 1.08, 1.0)], W, H, axis='y'))
    S.append(Full(B(27), B(29), A, '0078', KB(0.62, 0.5, 1.08, 1.0), W, H))
    S.append(Full(B(29), B(31), A, '0081', KB(0.38, 0.5, 1.0, 1.08), W, H))
    S.append(Full(B(31), B(33), A, '0088', KB(0.5, 0.4, 1.08, 1.0), W, H))
    S.append(ClipScene(B(33), B(35), clip_loader(8.0, 576, 1024, gamma=1.22), W, H, panel=False, zoom=(1.04, 1.0)))
    S.append(Split(B(35), B(37), A, ['0110', '0095'], [KB(0.5, 0.55, 1.0, 1.08), KB(0.5, 0.5, 1.08, 1.0)], W, H, axis='y'))
    S.append(Split(B(37), B(39), A, ['0103', '0105'], [KB(0.5, 0.42, 1.0, 1.08), KB(0.5, 0.45, 1.08, 1.0)], W, H, axis='y'))
    S.append(Full(B(39), B(41), A, '0089', KB(0.42, 0.60, 1.10, 1.20), W, H))
    S.append(Full(B(41), B(43), A, '0086', KB(0.5, 0.5, 1.08, 1.0), W, H))
    S.append(Full(B(43), B(45), A, '0090', KB(0.5, 0.45, 1.0, 1.10), W, H))
    S.append(CardScene(B(45), END, W, H, bg=lambda: A.blurred_cover('0077', W, H, dark=0.28), bg_zoom=(1.0, 1.10), particles=140,
                       bokeh=12, seed=12, elements=closing_elements_v(W, H, B(45))))
    TR = {1: ('leak', 1.2), 2: ('dissolve', 0.8), 3: ('push', 0.7), 4: ('flash', 0.45), 5: ('reveal', 0.85), 6: ('dissolve', 0.7),
          7: ('dissolve', 0.6), 8: ('dissolve', 0.6), 9: ('reveal', 0.85), 10: ('dissolve', 0.7), 11: ('reveal', 0.85),
          12: ('dissolve', 0.7), 13: ('zoom', 0.6), 14: ('push', 0.6), 15: ('zoom', 0.5), 16: ('reveal', 0.6),
          17: ('flash', 0.45), 18: ('dissolve', 0.6), 19: ('zoom', 0.5), 20: ('leak', 0.8), 21: ('dissolve', 1.4)}
    cy = 1330
    caps = [
        Caption(B(5) + 0.7, B(7) - 0.6, 'HXC GRAND BALLROOM', 'United Point KL', W=W, H=H, fonts=F, x=80, y=cy),
        Caption(B(21) + 0.9, B(23) - 0.6, 'SEMPENA HARI LAHIR', 'YM Tengku Puteri Rosmawini', W=W, H=H, fonts=F, x=80, y=870,
                shade='band'),
        Caption(B(29) + 0.6, B(31) - 0.6, 'PERSEMBAHAN', 'Tarian Singa', W=W, H=H, fonts=F, x=80, y=cy),
        Caption(B(37) + 0.9, B(39) - 0.6, 'MAJLIS ANUGERAH', 'Kehormatan Antarabangsa', W=W, H=H, fonts=F, x=80, y=870,
                shade='band'),
    ]
    return Timeline(W, H, S, TR, caps, end=END)
