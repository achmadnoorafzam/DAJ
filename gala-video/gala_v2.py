"""9:16 v2 edit: the whole evening, the award ceremony and Datuk's speech (WCQA charity gala, 19 Dec 2026).

Landscape photos are never cropped: they sit whole inside gold-framed cards (Gallery / QuoteCard).
Portrait photos from the first folder (1920x2560) and the vertical clips fill the frame.
Bar map and speech text live in story_v2.py.
"""
import os

import cv2

import gala
from engine import KB, Assets, card_layer, decode_clip, ease_out, lerp, ornament, paragraph_layers, unsharp
from gala import (CJK_SC, F, NAME1, NAME2, TAG_EN, TAG_ZH, T, T_ZH, clip_loader, fit, name_elements_v,
                  title_elements_v)
from scenes import CardScene, Caption, ClipScene, Full, Gallery, Overlay, QuoteCard, Timeline, stack
from story_v2 import (AWARD, B, CLOSE, END, HASHTAGS, LAST, REVEAL, SPEECH, SPEECH_CARDS, SPEECH_INTRO,
                      speech_spans)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC2 = os.environ.get('GALA_SRC2', os.path.join(HERE, 'media2'))
F.update(speech=os.path.join(gala.FONTDIR, 'PlayfairDisplay-Italic[wght].ttf'),   # shared with gala.T()
         display=os.path.join(gala.FONTDIR, 'PlayfairDisplay[wght].ttf'))
CREAM = '#f5ecd9'
W, H = 1080, 1920


def photo_path(k):
    p2 = os.path.join(SRC2, f'IMG-20261219-WA{k}.jpg')
    return p2 if os.path.exists(p2) else os.path.join(gala.SRC, f'IMG-20261219-WA{k}.jpg')


def clip2(name, start, gamma=1.10):
    path = os.path.join(SRC2, f'VID-20261219-WA{name}.mp4')
    eq = f'eq=brightness=0.03:contrast=1.07:saturation=1.12:gamma={gamma}'
    return lambda dur: decode_clip(path, start, dur, 576, 1024, vf_extra=eq)


def label(title, sub, y, t0, t1):
    """Two-line label set in the gap between gallery cards."""
    els = [dict(layer=T(title, 'sans_semibold', fit(title, 'sans_semibold', 30, 900, tracking=8), tracking=8, fill=CREAM),
                x=W / 2, y=y - 26, t_in=t0 + 0.45, dur=0.8, t_out=t1 - 0.55, out_dur=0.45)]
    if sub:
        els.append(dict(layer=T(sub, 'serif_italic', fit(sub, 'serif_italic', 44, 940, wght=600), wght=600, fill='gold'),
                        x=W / 2, y=y + 28, t_in=t0 + 0.62, dur=0.8, t_out=t1 - 0.55, out_dur=0.45))
    return els


def fade_all(els, t_out, out_dur=0.5):
    for e in els:
        e['t_out'], e['out_dur'] = t_out, out_dur
    return els


# ------------------------------------------------------------------ typographic cards
def reveal_elements(t0, t1):
    cx = W / 2
    ns = min(fit(NAME1, 'cinzel', 98, 960, wght=700), fit(NAME2, 'cinzel', 98, 960, wght=700))
    a1, a2 = 'International Supreme', 'Compassion Honour Award'
    asz = min(fit(a1, 'serif_italic', 66, 940, wght=600), fit(a2, 'serif_italic', 66, 940, wght=600))
    zh = '国际至尊大爱荣耀奖'
    els = [
        dict(layer=T('TAHNIAH', 'cinzel', 60, wght=700, tracking=22, fill='gold', glow=0.35), x=cx + 11, y=505,
             t_in=t0 - 0.05, dur=0.7, kind='scale', s0=1.25, blur0=10, sweep_at=t0 + 0.9),
        dict(layer=T(NAME1, 'cinzel', ns, wght=700, fill='gold', glow=0.38), x=cx, y=505 + 40 + ns * 0.95,
             t_in=t0 + 0.22, dur=0.75, kind='scale', s0=1.14, blur0=12, sweep_at=t0 + 1.45),
        dict(layer=T(NAME2, 'cinzel', ns, wght=700, fill='gold', glow=0.38), x=cx, y=505 + 40 + ns * 2.1,
             t_in=t0 + 0.38, dur=0.75, kind='scale', s0=1.14, blur0=12, sweep_at=t0 + 1.65),
        dict(layer=ornament(520), x=cx, y=505 + 40 + ns * 2.95, t_in=t0 + 0.9, dur=0.9, kind='grow'),
        dict(layer=T('PENERIMA', 'sans_semibold', 26, tracking=10, fill=CREAM), x=cx + 5, y=505 + 40 + ns * 3.75,
             t_in=t0 + 1.55, dur=0.8),
        dict(layer=T(a1, 'serif_italic', asz, wght=600, fill='gold', glow=0.18), x=cx, y=505 + 40 + ns * 3.75 + 84,
             t_in=t0 + 1.8, dur=0.9),
        dict(layer=T(a2, 'serif_italic', asz, wght=600, fill='gold', glow=0.18), x=cx, y=505 + 40 + ns * 3.75 + 84 + asz * 1.08,
             t_in=t0 + 1.95, dur=0.9),
        dict(layer=T(zh, 'cjk', 54, fill='gold', glow=0.2), x=cx, y=505 + 40 + ns * 3.75 + 84 + asz * 2.16 + 34,
             t_in=t0 + 2.6, dur=0.9),
    ]
    return fade_all(els, t1 - 0.6)


def speech_intro_elements(t0, t1):
    cx = W / 2
    nm = 'Datuk Mohd Azis Bin Hj Jamman'
    els = [
        dict(layer=T('\u201c', 'display', 320, wght=700, fill='gold', glow=0.3), x=cx, y=690, t_in=t0 + 0.05, dur=1.0,
             kind='scale', s0=1.12, blur0=8),
        dict(layer=T('UCAPAN PENGHARGAAN', 'sans_semibold', 34, tracking=12, fill='gold'), x=cx + 6, y=840,
             t_in=t0 + 0.4, dur=0.9, sweep_at=None),
        dict(layer=ornament(460), x=cx, y=900, t_in=t0 + 0.7, dur=0.9, kind='grow'),
        dict(layer=T(nm, 'serif_italic', fit(nm, 'serif_italic', 64, 960, wght=600), wght=600, fill=CREAM), x=cx, y=975,
             t_in=t0 + 0.95, dur=1.0),
    ]
    return fade_all(els, t1 - 0.65, 0.55)


def closing_elements(t0):
    cx = W / 2
    t_out = B(LAST) - 0.5
    l1 = 'Bersama memeriahkan malam penuh bermakna'
    aw = 'International Supreme Compassion Honour Award'
    ns = min(fit(NAME1, 'cinzel', 96, 940, wght=700), fit(NAME2, 'cinzel', 96, 940, wght=700))
    y = 600
    els = [
        dict(layer=T(l1, 'serif_italic', fit(l1, 'serif_italic', 50, 940, wght=500), wght=500, fill=CREAM),
             x=cx, y=y, t_in=t0 + 0.6, dur=1.0),
        dict(layer=T(NAME1, 'cinzel', ns, wght=700, fill='gold', glow=0.35), x=cx, y=y + 40 + ns * 0.95,
             t_in=t0 + 1.1, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.6),
        dict(layer=T(NAME2, 'cinzel', ns, wght=700, fill='gold', glow=0.35), x=cx, y=y + 40 + ns * 2.1,
             t_in=t0 + 1.3, dur=1.0, kind='scale', s0=1.08, blur0=8, sweep_at=t0 + 2.8),
        dict(layer=ornament(460), x=cx, y=y + 40 + ns * 2.95, t_in=t0 + 1.9, dur=0.9, kind='grow'),
        dict(layer=T(aw, 'serif_italic', fit(aw, 'serif_italic', 46, 940, wght=600), wght=600, fill='gold'),
             x=cx, y=y + 105 + ns * 3.2, t_in=t0 + 2.3, dur=0.9),
        dict(layer=T(T_ZH + ' 2.0', 'cjk', 44, fill='gold', glow=0.2), x=cx, y=y + 180 + ns * 3.2, t_in=t0 + 2.7, dur=0.9),
        dict(layer=T('19.12.2026', 'sans_semibold', 26, tracking=7, fill=CREAM), x=cx, y=y + 248 + ns * 3.2,
             t_in=t0 + 3.0, dur=0.9),
        dict(layer=T('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_medium',
                     fit('HXC GRAND BALLROOM · UNITED POINT KL', 'sans_medium', 24, 940, tracking=5), tracking=5, fill=CREAM),
             x=cx, y=y + 290 + ns * 3.2, t_in=t0 + 3.15, dur=0.9),
    ]
    fade_all(els, t_out, 0.6)
    fin = B(LAST)
    ends = dict(t_out=END - 3.2, out_dur=1.0)
    els += [
        dict(layer=T(TAG_ZH, 'cjk', fit(TAG_ZH, 'cjk', 56, 900), fill='gold', glow=0.25), x=cx, y=H / 2 - 120,
             t_in=fin + 0.2, dur=1.2, **ends),
        dict(layer=T('Together for Love', 'serif_italic', 52, wght=500, fill=CREAM), x=cx, y=H / 2 - 30,
             t_in=fin + 0.7, dur=1.2, **ends),
        dict(layer=T('Together for a Brighter Tomorrow', 'serif_italic', 52, wght=500, fill=CREAM), x=cx, y=H / 2 + 38,
             t_in=fin + 0.9, dur=1.2, **ends),
        dict(layer=ornament(300), x=cx, y=H / 2 + 112, t_in=fin + 1.3, dur=0.9, kind='grow', **ends),
    ]
    for k, h in enumerate(HASHTAGS):
        els.append(dict(layer=T(h, 'sans_semibold', fit(h, 'sans_semibold', 28, 900, tracking=2), tracking=2, fill='gold'),
                        x=cx, y=H / 2 + 175 + 48 * k, t_in=fin + 1.5 + 0.15 * k, dur=1.0, **ends))
    return els


# ------------------------------------------------------------------ the edit
def build():
    A = Assets(photo_path)
    S, TR = [], {}

    def add(scene, tr=('dissolve', 0.7)):
        if S:
            TR[len(S)] = tr
        S.append(scene)
        return scene

    def gal(t0, t1, slots, tr=('dissolve', 0.7), **kw):
        return add(Gallery(t0, t1, A, slots, W, H, **kw), tr)

    def full(b0, b1, key, kb, tr=('dissolve', 0.6)):
        return add(Full(B(b0), B(b1), A, key, kb, W, H), tr)

    def single(b0, b1, key, tr, max_h=1080, cy=800, **kw):
        slots, _ = stack(A, [key], cy=cy, max_w=(900,), max_h=(max_h,))
        slots[0].update(ex=0, ey=46)
        return gal(B(b0), B(b1), slots, tr, **kw)

    # --- intro + section A (as the first 9:16 cut)
    sc = add(CardScene(B(1), B(5), W, H, particles=150, bokeh=14, seed=2, elements=title_elements_v(W, H, B(1))))
    fade_all(sc.elements, B(5) - 0.9, 0.7)
    add(ClipScene(B(5), B(7), clip_loader(20.9, 576, 1024), W, H, panel=False, zoom=(1.0, 1.04)), ('leak', 1.2))
    slots, _ = stack(A, ['0073', '0077'], cy=890, max_w=(940, 880), max_h=(600, 680))
    gal(B(7), B(9), slots, ('dissolve', 0.8))

    poster = A.photo('0091')
    ph = 900
    pw = int(round(poster.shape[1] * ph / poster.shape[0]))
    pcard = card_layer(unsharp(cv2.resize(poster, (pw, ph), interpolation=cv2.INTER_AREA), 0.8, 0.25))
    t0 = B(9)

    def poster_card(frame, t, t0=t0):
        p = ease_out((t - (t0 - 0.35)) / 0.9)
        pcard.draw(frame, W / 2, 700 - (1 - p) * 60, opacity=min(1.0, p * 1.5), scale=lerp(1.0, 1.03, (t - t0) / 6))

    info = [
        dict(layer=T('19 DISEMBER 2026  ·  6.00 PETANG', 'sans_semibold', 30, tracking=6, fill='gold'), x=W / 2, y=1238, t_in=t0 + 0.6),
        dict(layer=T('HXC Grand Ballroom', 'serif', 64, wght=600, fill=CREAM), x=W / 2, y=1306, t_in=t0 + 0.85),
        dict(layer=T('United Point KL', 'serif', 46, wght=500, fill='#e9dcc0'), x=W / 2, y=1366, t_in=t0 + 1.0),
    ]
    sc = add(CardScene(t0, B(11), W, H, bg=lambda: A.blurred_cover('0091', W, H, dark=0.30, desat=0.15), particles=70,
                       bokeh=8, seed=4, elements=info, dust=0.7), ('push', 0.7))
    sc.photo_card = poster_card
    sc = add(CardScene(B(11), B(13), W, H, bg=lambda: A.blurred_cover('0090', W, H, dark=0.30), particles=140, bokeh=12,
                       seed=6, elements=name_elements_v(W, H, B(11)), burst_at=B(11)), ('flash', 0.45))
    fade_all(sc.elements, B(13) - 1.05, 0.55)

    # --- section B: the evening
    slots, _ = stack(A, ['0075', '0079'], cy=890, max_w=(880, 880), max_h=(700, 700))
    gal(B(13), B(15), slots, ('leak', 0.9))
    full(15, 16, '0076', KB(0.5, 0.47, 1.0, 1.08))
    full(16, 17, '0083', KB(0.55, 0.45, 1.08, 1.0), ('dissolve', 0.5))
    single(17, 18, '0131', ('dissolve', 0.6))
    single(18, 19, '0133', ('dissolve', 0.5), lead=0.1)
    full(19, 20, '0084', KB(0.47, 0.52, 1.08, 1.0))
    full(20, 21, '0087', KB(0.5, 0.55, 1.0, 1.08), ('dissolve', 0.5))
    slots, gaps = stack(A, ['0082', '0109'], cy=890, max_w=(820, 820), max_h=(640, 640), label_gap=150)
    gal(B(21), B(23), slots, ('leak', 0.8),
        elements=label('SEMPENA HARI LAHIR', 'YM Tengku Puteri Rosmawini', gaps[0], B(21), B(23)))
    full(23, 24, '0054', KB(0.45, 0.47, 1.0, 1.08))
    full(24, 25, '0074', KB(0.55, 0.45, 1.08, 1.0), ('dissolve', 0.5))
    slots, _ = stack(A, ['0100', '0106'], cy=890, max_w=(880, 880), max_h=(700, 700))
    gal(B(25), B(27), slots)
    full(27, 28, '0078', KB(0.62, 0.5, 1.0, 1.08))
    full(28, 29, '0085', KB(0.5, 0.6, 1.08, 1.0), ('dissolve', 0.5))

    # --- section C: performances and the birthday cake
    full(29, 31, '0081', KB(0.38, 0.5, 1.0, 1.08), ('zoom', 0.6))
    full(31, 32, '0088', KB(0.5, 0.4, 1.08, 1.0), ('push', 0.5))
    full(32, 33, '0089', KB(0.42, 0.60, 1.10, 1.20), ('dissolve', 0.45))
    add(ClipScene(B(33), B(35), clip_loader(8.0, 576, 1024, gamma=1.22), W, H, panel=False, zoom=(1.04, 1.0)), ('zoom', 0.5))
    slots, gaps = stack(A, ['0125', '0139'], cy=890, max_w=(940, 860), max_h=(560, 650), label_gap=150)
    gal(B(35), B(37), slots, ('leak', 0.8),
        elements=label('MAJLIS POTONG KEK', 'Hari Lahir YM Tengku Puteri Rosmawini', gaps[0], B(35), B(37)))

    # --- award ceremony
    add(ClipScene(B(AWARD), B(AWARD + 2), clip2('0142', 0.2), W, H, panel=False, zoom=(1.0, 1.05)), ('flash', 0.45))
    add(ClipScene(B(AWARD + 2), B(AWARD + 4), clip2('0143', 8.0), W, H, panel=False, zoom=(1.05, 1.0)), ('dissolve', 0.6))
    slots, _ = stack(A, ['0103', '0105'], cy=890, max_w=(880, 880), max_h=(700, 700))
    gal(B(AWARD + 4), B(AWARD + 6), slots, ('dissolve', 0.7))
    add(ClipScene(B(AWARD + 6), B(REVEAL), clip2('0144', 74.0), W, H, panel=False, zoom=(1.0, 1.05)), ('dissolve', 0.6))

    # --- climax: the award
    sc = add(CardScene(B(REVEAL), B(REVEAL + 3), W, H, bg=lambda: A.blurred_cover('0136', W, H, dark=0.26), particles=150,
                       bokeh=12, seed=31, elements=reveal_elements(B(REVEAL), B(REVEAL + 3)), burst_at=B(REVEAL)), ('flash', 0.5))
    t0, t1 = B(REVEAL + 3), B(REVEAL + 5)
    slots, _ = stack(A, ['0128'], cy=640, max_w=(980,), max_h=(760,))
    slots[0].update(ex=0, ey=40)
    cert_txt = paragraph_layers('Sebagai pengiktirafan atas sumbangan cemerlang dan dedikasi terhadap warisan budaya '
                                'serta usaha kebajikan.', F['serif_italic'], 46, 900, wght=600)
    els = [dict(layer=T('SIJIL ANUGERAH', 'sans_semibold', 28, tracking=10, fill='gold'), x=W / 2 + 5, y=1095,
                t_in=t0 + 0.5, dur=0.8)]
    els += [dict(layer=L, x=W / 2, y=1165 + 58 * k, t_in=t0 + 0.75 + 0.15 * k, dur=0.85) for k, L in enumerate(cert_txt)]
    gal(t0, t1, slots, ('leak', 0.9), elements=fade_all(els, t1 - 0.55, 0.45), seed=33)
    t0, t1 = B(REVEAL + 5), B(SPEECH_INTRO)
    slots, _ = stack(A, ['0136'], cy=775, max_w=(900,), max_h=(1060,))
    slots[0].update(ex=0, ey=40)
    els = [dict(layer=T('WORLD CHINESE QIPAO ALLIANCE', 'sans_semibold', 24, tracking=6, fill='gold'), x=W / 2 + 3, y=1378,
                t_in=t0 + 0.55, dur=0.8),
           dict(layer=T('Gala Amal Ulang Tahun Ke-8', 'serif_italic', 46, wght=600, fill=CREAM), x=W / 2, y=1436,
                t_in=t0 + 0.75, dur=0.85)]
    gal(t0, t1, slots, ('dissolve', 0.8), elements=fade_all(els, t1 - 0.6, 0.45), seed=35)

    # --- Datuk's speech
    add(CardScene(B(SPEECH_INTRO), B(SPEECH), W, H, bg=lambda: A.blurred_cover('0130', W, H, dark=0.22), particles=80,
                  bokeh=10, seed=41, elements=speech_intro_elements(B(SPEECH_INTRO), B(SPEECH))), ('dissolve', 1.2))
    for k, ((key, _, text), (b0, b1)) in enumerate(zip(SPEECH_CARDS, speech_spans())):
        add(QuoteCard(B(b0), B(b1), A, key, W, H, text, F['speech'], size=54, wght=500, max_w=920,
                      box=(540, 665, 880, 660), text_top=1100, seed=50 + k), ('dissolve', 1.0 if k == 0 else 0.9))
    hdr = 'UCAPAN PENGHARGAAN  ·  DATUK MOHD AZIS BIN HJ JAMMAN'
    header = Overlay([
        dict(layer=T(hdr, 'sans_semibold', fit(hdr, 'sans_semibold', 22, 860, tracking=4), tracking=4, fill='gold'),
             x=W / 2, y=246, t_in=B(SPEECH) - 0.1, dur=0.9, t_out=B(CLOSE) - 0.9, out_dur=0.6),
        dict(layer=ornament(240), x=W / 2, y=280, t_in=B(SPEECH) + 0.2, dur=0.9, kind='grow', t_out=B(CLOSE) - 0.9,
             out_dur=0.6),
    ])

    # --- closing
    add(CardScene(B(CLOSE), END, W, H, bg=lambda: A.blurred_cover('0077', W, H, dark=0.28), bg_zoom=(1.0, 1.10),
                  particles=140, bokeh=12, seed=12, elements=closing_elements(B(CLOSE))), ('dissolve', 1.4))

    cy = 1330
    caps = [
        Caption(B(5) + 0.7, B(7) - 0.6, 'HXC GRAND BALLROOM', 'United Point KL', W=W, H=H, fonts=F, x=80, y=cy),
        Caption(B(17) + 0.6, B(19) - 0.6, 'KETIBAAN TETAMU', 'Karpet Merah', W=W, H=H, fonts=F, x=135, y=1428,
                shade='band'),
        Caption(B(29) + 0.6, B(31) - 0.6, 'PERSEMBAHAN', 'Tarian Singa', W=W, H=H, fonts=F, x=80, y=cy),
        Caption(B(AWARD) + 0.7, B(AWARD + 2) - 0.6, 'MAJLIS ANUGERAH', 'Kehormatan Antarabangsa', W=W, H=H, fonts=F,
                x=80, y=cy),
        header,
    ]
    return Timeline(W, H, S, TR, caps, end=END)
