"""Puts voice, music and effects together against the timeline: -14 LUFS, true peak below -1 dBTP.

The episode only says which mood plays where (score.py) and what is heard (sound.py); levels, ducking and mastering are
always done here in the same way, so every film sounds equally loud and every word stays clear."""
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import ndimage, signal

from episode import WORK, story
import foley
import music
import score
import sfx as fx
import sound
import timeline
from sfx import SR, pan, put, verb
from voices import DEFAULT

M = pyln.Meter(SR)
db = lambda g: 10 ** (g / 20)


def lufs(x):
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    if len(x) < SR * .45:
        x = np.concatenate([x, np.zeros((int(SR * .45) - len(x), 2))])
    return M.integrated_loudness(x)


def shelf(x, f, g, high=True):
    """First-order shelf by band split."""
    b = fx.hp(x, f, 1) if high else fx.lp(x, f, 1)
    return x + b * (db(g) - 1)


def follow(x, att, rel, hop=48):
    """Peak-ish envelope at 1 kHz with separate attack / release."""
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    e = np.sqrt(np.mean(m[:len(m) // hop * hop].reshape(-1, hop) ** 2, 1))
    a, r = np.exp(-1 / (att * SR / hop)), np.exp(-1 / (rel * SR / hop))
    out, y = np.empty(len(e)), 0.0
    for i, v in enumerate(e):
        y = v + (a if v > y else r) * (y - v)
        out[i] = y
    return out


def up(g, n, hop=48):
    return np.interp(np.arange(n), np.arange(len(g)) * hop + hop / 2, g)


def curve(n, *pts):
    ts, vs = zip(*pts)
    return db(np.interp(np.arange(n) / SR, ts, vs))


# ------------------------------------------------------------------ voices
def treat(w):
    """Clean-up, presence, gentle compression and de-essing; ends at -20 LUFS."""
    w = fx.hp(np.asarray(w, float), 78)
    w = w + fx.bp(w, 210, 420, 1) * (db(-2.0) - 1) + fx.bp(w, 2600, 5200, 1) * (db(2.2) - 1)
    w *= db(-20 - lufs(w))
    e = 20 * np.log10(follow(w, .006, .11) + 1e-6)
    w *= db(up(-np.maximum(0, e + 21) * .55, len(w)))
    s = fx.bp(w, 5600, 9800, 2)
    r = 20 * np.log10(follow(s, .002, .05) + 1e-6)
    w = w + s * (db(up(-np.maximum(0, r + 36) * .7, len(w))) - 1)
    for _ in range(3):                                    # tame single peaks here, so the master limiter never dips the music for them
        w *= db(-20 - lufs(w))
        q = ndimage.minimum_filter1d(np.minimum(1, db(-9.5) / np.maximum(np.abs(w), 1e-9)), 193)
        w = w * ndimage.uniform_filter1d(ndimage.minimum_filter1d(q, 97), 97)
    return w


def limiter(x, ceil=-1.6, target=-14.0, look=.004):
    """Loudness to target, with a look-ahead limiter that works on the 4x oversampled peak."""
    pk = np.zeros(len(x))
    blk = 20 * SR
    for i in range(0, len(x), blk):                       # in blocks: less memory
        a, b = max(0, i - 512), min(len(x), i + blk + 512)
        u = np.abs(signal.resample_poly(x[a:b], 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
        pk[i:min(len(x), i + blk)] = u[i - a:i - a + min(len(x), i + blk) - i]
    k, r = int(look * SR) | 1, int(.03 * SR)
    g = target - lufs(x)
    for _ in range(3):
        need = np.minimum(1, db(ceil - g) / np.maximum(pk, 1e-9))
        q = ndimage.minimum_filter1d(need, 2 * k + 1)
        q = np.minimum(q, ndimage.uniform_filter1d(ndimage.minimum_filter1d(need, r), r))
        q = ndimage.uniform_filter1d(ndimage.minimum_filter1d(q, k), k)
        out = x * (db(g) * q)[:, None]
        e = target - lufs(out)
        g += e
        if abs(e) < .05:
            break
    return out, q, g


def ride(tl, voice, back):
    """Level automation the way a mixing engineer rides the fader: one steady dip per line, no pumping between words."""
    n = len(voice)
    band = lambda x: fx.bp(x.mean(1), 300, 4000, 1)
    v, o = band(voice), band(back)
    pts = []
    for lid, L in tl.lines.items():
        if L.guess:
            continue
        i, j = int(tl.at[lid] * SR), int((tl.at[lid] + L.dur) * SR)
        q = np.abs(ndimage.uniform_filter1d(np.abs(v[i:j]), 2400)) > .006
        r = 20 * np.log10(np.sqrt((v[i:j][q] ** 2).mean()) / np.sqrt((o[i:j] ** 2).mean() + 1e-12))
        pts.append((tl.at[lid], tl.at[lid] + L.dur, float(np.clip(r - {**DEFAULT, **story.VOICES[L.who]}["over"], -16, 0))))
    t = np.arange(0, n / SR + .02, .01)
    g = np.zeros(len(t))
    for (_, b, x), (a, _, y) in zip(pts, pts[1:]):       # between lines the music may rise, but not jump
        lift = 8.0 if a - b < 2.2 else 13.0
        g = np.minimum(g, np.where((t > b - .2) & (t < a + .2), min(0, max(x, y) + lift), 0))
    for a, b, x in pts:
        g = np.minimum(g, x * np.interp(t, (a - .45, a - .05, b + .10, b + .85), (0, 1, 1, 0)))
    g = ndimage.uniform_filter1d(g, 35)
    return db(np.interp(np.arange(n) / SR, t, g))[:, None]


def _voices(tl):
    n = int(round(tl.total * SR))
    IR = dict(hall=fx.room(2.4, 5000, .022, 9), open=fx.room(1.0, 3200, .02, 3), room=fx.room(.38, 6500, .005, 5))
    voice = np.zeros((n, 2))
    for lid, L in tl.lines.items():
        if L.guess:
            continue
        assert L.sr == SR
        p, r, wet = getattr(story, "PLACE", {}).get(lid, (0.0, "room", .07))
        x = treat(L.wav)
        if lid in getattr(story, "PHONE", ()):                # a voice from a small loudspeaker: PHONE = ("b01",) in story.py
            x = fx.bp(x, 380, 3300, 2)
            x = np.tanh(x * 5) / 5
            x *= db(-20 - lufs(x))
        put(voice, verb(pan(fx.fade(x, .004, .02), p), IR[r], wet), tl.at[lid])
    return voice


def _music(tl, work):
    n = int(round(tl.total * SR))
    hall = fx.room(2.4, 5000, .022, 9)
    st = music.render(score.compose(tl), os.path.join(work, "music"), tl.total)
    keys, strs = [np.asarray(st[k], float) for k in ("keys", "strings")]
    keys *= db(-23.5 - lufs(keys))
    strs *= db(-25.0 - lufs(strs))
    mus = verb(keys, hall, .16)[:n] + verb(fx.hp(strs, 45), hall, .22)[:n]
    return mus * curve(n, *score.level(tl))[:, None]


def _effects(tl):
    F = foley.Board(tl)
    sound.effects(F)
    return F.amb, F.one


def build(tl, work, verbose=True):
    n = int(round(tl.total * SR))
    with ProcessPoolExecutor(3) as ex:
        a, b, c = ex.submit(_voices, tl), ex.submit(_music, tl, work), ex.submit(_effects, tl)
        voice, mus, (amb, one) = a.result(), b.result(), c.result()
    amb *= db(3.0)
    g = ride(tl, voice, mus + amb + one)
    mus, amb, one = mus * g, amb * g ** .75, one * g ** .4
    bus = dict(voice=voice, music=mus, ambience=amb, effects=one)
    mix = fx.hp(sum(bus.values()), 28)
    e = 20 * np.log10(follow(mix, .015, .18) + 1e-6)          # glue
    mix *= db(up(-np.maximum(0, e + 17) * .30, n))[:, None]
    mix *= np.interp(np.arange(n) / SR, (0, .01, tl.total - .9, tl.total - .03, tl.total), (0, 1, 1, 0, 0))[:, None]
    out, red, gain = limiter(mix)
    if verbose:
        print("bus loudness (LUFS):", {k: round(float(lufs(v)), 1) for k, v in bus.items()}, "master gain", round(float(gain), 1), "dB")
        w = np.where(red < db(-3))[0] / SR
        print("limiter deeper than 3 dB at:", sorted({round(float(x), 1) for x in w})[:40], "max", round(float(20 * np.log10(red.min())), 1))
        tp = max(20 * np.log10(np.abs(signal.resample_poly(out[i:i + 10 * SR], 4, 1, axis=0)).max()) for i in range(0, n, 10 * SR))
        print(f"master {lufs(out):.2f} LUFS, true peak {tp:.2f} dBTP, {len(out) / SR:.2f} s")
        band = lambda x: fx.bp(x.mean(1), 300, 4000, 1)
        v, m, a, o = [band(x) for x in (voice, mus, amb, one)]
        for lid, L in tl.lines.items():
            if L.guess:
                continue
            i, j = int(tl.at[lid] * SR), int((tl.at[lid] + L.dur) * SR)
            q = np.abs(ndimage.uniform_filter1d(np.abs(v[i:j]), 2400)) > .006
            lv = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
            print(f"  {lid} speech over background {lv(v[i:j][q]) - lv((m + a + o)[i:j]):5.1f} dB   (dip {20 * np.log10(g[(i + j) // 2, 0]):5.1f}, music {lv(m[i:j]):.0f}, ambience {lv(a[i:j]):.0f}, effects {lv(o[i:j]):.0f})")
    return out, bus


def main(out, stems=None):
    TL = timeline.Timeline()
    os.makedirs(WORK, exist_ok=True)
    x, bus = build(TL, WORK)
    sf.write(out, x, SR, subtype="PCM_24")
    if stems:
        os.makedirs(stems, exist_ok=True)
        for k, v in bus.items():
            sf.write(os.path.join(stems, k + ".wav"), v.astype("float32"), SR)
