"""Kesan bunyi dan suasana - semuanya disintesis dengan numpy/scipy (tiada sampel luar, jadi tiada isu hak cipta)."""
import glob, numpy as np
from scipy.signal import butter, sosfilt, oaconvolve, lfilter, resample_poly
SR = 48000; PI2 = 2 * np.pi; rng = np.random.default_rng(1112)
N = lambda d: int(round(d * SR)); T = lambda d: np.arange(N(d)) / SR; nz = lambda n: rng.standard_normal(n); U = lambda a, b, n=None: rng.uniform(a, b, n)
def _f(x, w, kind, o=2): return sosfilt(butter(o, w, kind, fs=SR, output="sos"), x, axis=0)
bp = lambda x, a, b, o=2: _f(x, [a, b], "bandpass", o); lp = lambda x, f, o=2: _f(x, f, "lowpass", o); hp = lambda x, f, o=2: _f(x, f, "highpass", o)
def res(x, f, q):  # two-pole resonator, unity-ish peak gain
    w = PI2 * f / SR; r = np.exp(-w / (2 * q)); return lfilter([(1 - r) * 2], [1, -2 * r * np.cos(w), r * r], x)
def ad(d, a, dec): t = T(d); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / dec)
def slow(n, f):  # smooth random curve 0..1 with rate f Hz
    k = max(4, int(n / SR * f) + 4); p = U(0, 1, k); x = np.linspace(0, k - 3.001, n); i = x.astype(int); u = x - i; u = u * u * (3 - 2 * u); return p[i] * (1 - u) + p[i + 1] * u
def st(m, pan=0.0): a = (pan + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], 1) * 1.414
def norm(x, p=1.0): return x * (p / (np.abs(x).max() + 1e-9))
class Mix:
    def __init__(s, d): s.x = np.zeros((N(d), 2))
    def add(s, t, y, g=1.0, pan=0.0):
        if y.ndim == 1: y = st(y, pan)
        i = N(t); y = y[-i:] if i < 0 else y; i = max(0, i); e = min(len(s.x), i + len(y))
        if e > i: s.x[i:e] += y[:e - i] * g
        return s
def sine(f, d, ph=0): return np.sin(PI2 * f * T(d) + ph)
def sweep(f): return np.sin(PI2 * np.cumsum(f) / SR)
def ir(rt=1.8, pre=.02, hf=.45, seed=5):  # exponentially decaying noise, highs die first
    r = np.random.default_rng(seed); n = N(rt * 1.15); t = np.arange(n) / SR; lo = r.standard_normal((n, 2)); hi = hp(lo, 2600, 1); body = lp(lo, 2600, 1); y = body * np.exp(-6.9 * t / rt)[:, None] + hi * np.exp(-6.9 * t / (rt * hf))[:, None] * .7; y[:N(.004)] *= np.linspace(0, 1, N(.004))[:, None]; y = hp(y, 170, 1); y /= np.sqrt((y ** 2).sum(0)); return np.concatenate([np.zeros((N(pre), 2)), y])
def rev(x, h): return np.stack([oaconvolve(x[:, c], h[:, c]) for c in (0, 1)], 1)
partial = lambda fs, ds, gs, d: sum(g * sine(f, d, U(0, 6)) * np.exp(-T(d) / q) for f, q, g in zip(fs, ds, gs))

# ---------------------------------------------------------------- one-shots: fn(d, k, o) -> stereo
def thunder(d=None, k=1, o=0):
    m = Mix(5.4); env = np.exp(-T(5.2) / 1.35) * (.35 + .9 * slow(N(5.2), 5.5) ** 1.5) * np.minimum(1, T(5.2) / .05)
    for c in (-1, 1): r = lp(np.cumsum(nz(N(5.2))) * .02, 105, 2); r = hp(r, 26, 2); m.add(0, np.tanh(norm(r * env) * 2.4) * .8, .8, c * .8); m.add(0, norm(bp(nz(N(5.2)), 70, 380, 1) * env ** 1.4), .5, c * .7)
    for i in range(9): a = U(0, .42) if i else 0; q = U(.05, .2); b = bp(nz(N(q * 4)), 260, U(2200, 6500), 1) * np.exp(-T(q * 4) / q); m.add(a, norm(b), .55 * (1 - a), U(-.7, .7))
    return norm(m.x)
def heart(d=5, k=1.45, o=0):
    m = Mix(d + .5); t = .06
    def b(f0, f1, q, g): e = T(.34); y = sweep(f1 + (f0 - f1) * np.exp(-e / .035)) * np.exp(-e / q) * np.minimum(1, e / .006); y = np.tanh(y * 2.6); return (y + .35 * bp(nz(len(y)), 90, 260, 1) * np.exp(-e / .03) * 3) * g
    while t < d - .3: m.add(t, b(118, 52, .085, 1)); m.add(t + .24, b(138, 62, .06, .68)); t += 1 / k
    return norm(m.x)
def boom(d=2.4, k=1, o=0): t = T(2.4); y = np.tanh(sweep(38 + 70 * np.exp(-t / .09)) * np.exp(-t / .62) * 2.2); m = Mix(2.6).add(0, y, .9); m.add(0, norm(bp(nz(N(.5)), 80, 900, 1) * ad(.5, .003, .07)), .5); return norm(m.x)
def titleHit(d=None, k=1, o=0): m = Mix(4).add(0, boom(), .75); m.add(0, norm(hp(nz(N(3.4)), 3800, 1) * ad(3.4, .012, .75)), .11, -.4); m.add(.01, norm(hp(nz(N(3.4)), 4500, 1) * ad(3.4, .02, .8)), .11, .4); return m.x
def engine(rate, body=(108, 236, 455, 1050), g=(1, .8, .5, .22), jit=.16):  # firing pulses into an exhaust
    n = len(rate); ph = np.cumsum(rate) / SR; ticks = np.where(np.diff(np.floor(ph), prepend=0) > 0)[0]; x = np.zeros(n); x[ticks] = 1 + jit * nz(len(ticks)); x = lfilter([1], [1, -.975], x); x = x + .10 * nz(n) * lfilter([1], [1, -.9968], np.abs(np.diff(x, prepend=0))) ; return norm(sum(a * res(x, f, 3.2) for f, a in zip(body, g)))
def kapcai(d=4, k=1, o=0):
    t = T(d); gear = np.interp(t, [0, d * .22, d * .27, d * .62, d * .67, d], [27, 39, 30, 41, 33, 24]); y = engine(gear + 1.6 * slow(len(t), 3), (118, 262, 540, 1180, 2100), (.5, .8, 1, .7, .35)); y = hp(y, 90, 1); e = np.minimum(1, t / .8) * np.minimum(1, (d - t) / .7); return st(y * e, .1)
def kapcaiOff(d=None, k=1, o=0): t = T(1.15); r = np.interp(t, [0, .55, .8, 1.15], [17, 13, 7, 3]); y = engine(r, (118, 262, 540, 1180, 2100), (.5, .8, 1, .7, .35)) * np.interp(t, [0, .6, .85, 1.0], [1, .8, .35, 0]); m = Mix(1.6).add(0, hp(y, 80, 1)); m.add(.93, norm(partial([1900, 3300], [.02, .012], [1, .6], .12)), .16); return m.x
def car(d=2.4, k=1, o=0): # tyres on a wet road, then a soft stop
    t = T(d); e = np.interp(t, [0, d * .25, d * .62, d * .8, d], [.25, 1, .55, .12, 0]); y = norm(bp(nz(len(t)), 320, 2600, 1) * e) * .6 + norm(engine(np.interp(t, [0, d * .8, d], [62, 27, 24]), (70, 140, 260, 520), (1, .7, .3, .1), .05) * np.interp(t, [0, d * .8, d], [1, .6, .3])) * .5; m = Mix(d + 1); m.add(0, y, 1, .35); m.add(d * .84, norm(partial([820, 1650], [.03, .02], [1, .5], .15)), .1, .3); return m.x
def carIdle(d=4.5, k=1, o=0): t = T(d); y = engine(24 + 1.2 * slow(len(t), 2), (62, 124, 250, 480), (1, .7, .3, .1), .05) * np.minimum(1, (d - t) / 1.4) * np.minimum(1, t / .05); return st(y, -.1)
def _step(kind):
    if kind == "wet": q = U(.05, .085); y = norm(bp(nz(N(.4)), 130, 520, 1) * ad(.4, .002, .032)) * .85 + norm(bp(nz(N(.4)), 1100, 6800, 1) * ad(.4, .010, q)) * .55; m = Mix(.6).add(0, y); [m.add(U(.03, .22), sweep(np.linspace(U(700, 1500), U(1500, 2600), N(.03))) * np.exp(-T(.03) / .01), .10 * U(.4, 1), U(-.5, .5)) for _ in range(6)]; return m.x
    if kind == "leather": y = norm(partial([1180, 1720, 2540, 3900], [.012, .010, .007, .004], [1, .8, .6, .35], .12)) * .55; m = Mix(.4).add(0, y).add(0, norm(bp(nz(N(.2)), 90, 420, 1) * ad(.2, .001, .02)), .7).add(.052, norm(bp(nz(N(.12)), 500, 3000, 1) * ad(.12, .001, .012)), .24); return m.x
    if kind == "heavy": y = norm(bp(nz(N(.35)), 60, 300, 1) * ad(.35, .003, .045)) + norm(bp(nz(N(.35)), 1400, 5200, 1) * ad(.35, .012, .04)) * .2; return st(y)
    y = norm(bp(nz(N(.2)), 180, 900, 1) * ad(.2, .002, .018)) + .3 * norm(bp(nz(N(.2)), 2000, 6000, 1) * ad(.2, .004, .016)); return st(y)
def steps(kind, jit=.012):
    def f(d=2, k=2, o=.02):
        m = Mix(d + .6); t, i = (o or .02), 0
        while t < d: m.add(t + U(-jit, jit) * .5, _step(kind), U(.78, 1), .12 * (-1) ** i); t += 1 / k; i += 1
        return norm(m.x)
    return f
def runKid(d=.95, k=6, o=.02): return steps("kid")(.95, 6.2, .02)
def cloth(d=.7, k=1, o=0): e = np.sin(np.pi * np.clip(T(.7) / .55, 0, 1)) ** 2 * (.5 + .7 * slow(N(.7), 14)); return st(norm(bp(nz(N(.7)), 500, 3400, 1) * e)) * .8
def gurgle(d, dens, lo, hi, seed):  # stomach growl = a chain of rising bubbles over a low moan
    r = np.random.default_rng(seed); m = np.zeros(N(d + .3)); t = 0.0; e = lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .6
    while t < d:
        u = t / d; q = r.uniform(.022, .05); f = r.uniform(lo, hi) * (1 + .5 * np.sin(u * 9)); L = N(q * 4); tt = np.arange(L) / SR; y = np.sin(PI2 * np.cumsum(f * (1 + .55 * tt / (q * 4))) / SR) * np.exp(-tt / q) * np.minimum(1, tt / .003); i = N(t); m[i:i + L] += (y * e(u) * r.uniform(.5, 1))[:len(m) - i]; t += r.exponential(1 / dens) * (.6 + .8 * abs(np.sin(u * 5)))
    moan = np.sin(PI2 * np.cumsum(92 + 34 * np.sin(PI2 * 2.1 * T(d)) + 16 * np.sin(PI2 * 7.3 * T(d))) / SR) * e(T(d) / d) * (.4 + .6 * slow(N(d), 16)); m[:len(moan)] += np.tanh(moan * 2) * .55; return norm(np.tanh(norm(res(m, 210, 1.4) + .8 * res(m, 430, 2) + .5 * m) * 1.8))
def growl(d=None, k=1, o=0): m = Mix(2.1); m.add(0, gurgle(1.05, 34, 95, 270, 3), 1); m.add(1.12, gurgle(.5, 30, 120, 330, 8), .62); return m.x
def growlSmall(d=None, k=1, o=0): return st(gurgle(.6, 30, 120, 300, 5))
def gulp(d=None, k=1, o=0): t = T(.16); y = sweep(np.interp(t, [0, .045, .1, .16], [360, 170, 240, 420])) * np.interp(t, [0, .008, .05, .1, .16], [0, 1, .45, .6, 0]); y = norm(res(y, 330, 2.2) + .5 * y); m = Mix(.5).add(0, y); m.add(0, norm(bp(nz(N(.08)), 700, 2600, 1) * ad(.08, .002, .012)), .18); m.add(.17, norm(lp(nz(N(.12)), 420) * ad(.12, .004, .02)), .3); return m.x
def hammer(d=2.4, k=1.6, o=.12):
    m = Mix(d + .8); t = .14
    while t < d - .1: f = U(.97, 1.03); m.add(t, norm(partial([2140 * f, 3390 * f, 5180 * f, 6920 * f, 8800 * f], [.13, .09, .06, .04, .02], [1, .8, .6, .35, .2], .7)), .5 * U(.7, 1), .35); m.add(t, norm(bp(nz(N(.1)), 180, 1500, 1) * ad(.1, .001, .014)), .7, .35); t += .62
    return m.x
def scrub(d=2, k=1, o=0): t = T(d); e = np.abs(np.sin(PI2 * 2.1 * t)) ** 1.6 * (.7 + .5 * slow(len(t), 6)); y = norm(bp(nz(len(t)), 1700, 6400, 1) * e) * .55 + norm(bp(nz(len(t)), 350, 1100, 1) * e) * .4; m = Mix(d + .3).add(0, y); [m.add(U(0, d), gurgle(.12, 40, 500, 1100, int(i + 40)), .16, U(-.6, .6)) for i in range(int(d * 5))]; return m.x
def clink(f=2600): r = U(.94, 1.07); return norm(partial([f * r, f * 1.52 * r, f * 2.31 * r, f * 3.12 * r], [.10, .07, .045, .02], [1, .7, .55, .3], .6) + 0)
def plates(d=None, k=1, o=0): m = Mix(2.2); [m.add(t, clink(f), g, p) for t, f, g, p in [(0, 1950, .7, -.3), (.09, 2450, .45, .1), (.62, 1720, .55, .3), (1.24, 2230, .5, -.1), (1.33, 2850, .3, .2)]]; return m.x
def hop(d=None, k=1, o=0): m = Mix(.5).add(0, norm(bp(nz(N(.14)), 220, 1500, 1) * ad(.14, .002, .018)), .7); t = T(.13); m.add(0, sweep(420 + 420 * (t / .13)) * np.exp(-t / .045) * np.minimum(1, t / .006), .3); return m.x
def sparkle(d=None, k=1, o=0): m = Mix(2.2); [m.add(i * .062 + U(0, .02), norm(partial([f, f * 2.76], [.42, .16], [1, .22], 1.3)), .34 * (1 - i * .06), U(-.7, .7)) for i, f in enumerate([1568, 2093, 2637, 3136, 4186, 5274])]; return m.x
def glint(d=None, k=1, o=0): m = Mix(1.8); [m.add(a, norm(partial([f, f * 1.48, f * 2.1], [.34, .2, .1], [1, .5, .3], 1.4)), g, p) for a, f, g, p in [(0, 3520, .5, .3), (.05, 5270, .36, -.2)]]; return m.x
def sting(d=None, k=1, o=0): m = Mix(2.6).add(0, boom(), .8); m.add(0, norm(sum(np.tanh(2 * sine(f, 1.6)) for f in (73.4, 103.8, 155.6)) * ad(1.6, .01, .4)), .3); return m.x
def cash(d=None, k=1, o=0):
    m = Mix(1.4); [m.add(.02 + i * .052, norm(bp(nz(N(.06)), 1400, 7200, 1) * ad(.06, .004, .012)), .38 * U(.6, 1), U(-.3, .3)) for i in range(9)]; m.add(.52, norm(bp(nz(N(.2)), 160, 900, 1) * ad(.2, .002, .03)), .6); [m.add(.56 + a, clink(f), .22, p) for a, f, p in [(0, 3300, .2), (.07, 3950, -.2)]]; return m.x
def whoosh(d=None, k=1, o=0): t = T(.7); e = np.sin(np.pi * np.clip(t / .62, 0, 1)) ** 2.2; a = bp(nz(len(t)), 260, 900, 1) * e; b = bp(nz(len(t)), 900, 3600, 1) * np.roll(e, N(.03)) ** 1.5; p = np.linspace(-.7, .7, len(t)); y = norm(a * .9 + b * .6); an = (p + 1) * np.pi / 4; return np.stack([y * np.cos(an), y * np.sin(an)], 1) * 1.3
def clockFast(d=2.6, k=1, o=0):
    m = Mix(d + .4); t, i = .02, 0
    while t < d - .02: y = norm(partial([2350, 3900, 6100] if i % 2 else [1900, 3200, 5200], [.012, .008, .004], [1, .7, .4], .09)); m.add(t, y, .55, .15 * (-1) ** i); m.add(t, norm(bp(nz(N(.05)), 300, 900, 1) * ad(.05, .001, .008)), .3); t += np.interp(t / d, [0, .5, 1], [.17, .085, .11]); i += 1
    return m.x
def clockSlow(d=5.5, k=1, o=0): m = Mix(d + 1.4); h = ir(1.5, .012, .5, 9); [m.add(t, _tock(i), .9, -.25) for i, t in enumerate(np.arange(.12, d - .25, .86))]; return norm(m.x + rev(m.x, h)[:len(m.x)] * .75)
def _tock(i): return norm(partial([1650, 2700, 4400] if i % 2 else [1250, 2100, 3500], [.018, .012, .006], [1, .6, .3], .12)) + .5 * norm(bp(nz(N(.12)), 160, 520, 1) * ad(.12, .001, .02))
def paper(d=None, k=1, o=0): d = 1.7; t = T(d); e = np.zeros(len(t)); [np.add.at(e, slice(N(a), N(a) + N(.09)), ad(.09, .006, .02) * g) for a, g in zip(np.sort(rng.beta(1.2, 2.6, 34)) * 1.5, U(.3, 1, 34))]; m = Mix(d + .1).add(0, norm(bp(nz(len(t)), 1500, 8200, 1) * e), .8, -.25); m.add(.012, norm(bp(nz(len(t)), 1200, 6500, 1) * np.roll(e, N(.02))), .6, .35); return m.x
def rustle(d=None, k=1, o=0): d = .8; e = np.zeros(N(d)); [np.add.at(e, slice(N(a), N(a) + N(.05)), ad(.05, .002, .009) * g) for a, g in zip(U(0, .62, 30), U(.2, 1, 30))]; return st(norm(bp(nz(N(d)), 2600, 9500, 1) * e)) * .7
def swell(d=None, k=1, o=0): d = 2.3; t = T(d); e = (t / 2.2) ** 2.6 * (t < 2.2) + (t >= 2.2) * np.exp(-(t - 2.2) / .03); return np.stack([norm(hp(nz(len(t)), 2400, 1) * e), norm(hp(nz(len(t)), 2400, 1) * e)], 1) * .8
def crash(d=None, k=1, o=0): d = 4; m = Mix(d); [m.add(0, norm(hp(nz(N(3.8)), 2900, 1) * ad(3.8, .004, .95)), .34, p) for p in (-.8, .8)]; m.add(0, boom(), .9); return m.x
def pant(d=4, k=1, o=0):
    m = Mix(d + .5); t, i = .10, 0
    while t < d - .2: q = .21 if i % 2 else .17; e = np.sin(np.pi * np.clip(T(q + .05) / q, 0, 1)) ** 1.3; x = nz(len(e)); y = bp(x, 520, 1150, 1) * .9 + bp(x, 1500, 2700, 1) * .5 if i % 2 else bp(x, 1100, 3600, 1) * .7; m.add(t, norm(y * e), .8 if i % 2 else .5); t += .30; i += 1
    return m.x
def slip(d=None, k=1, o=0): t = T(.34); y = np.tanh(3 * sweep(np.interp(t, [0, .12, .34], [900, 1500, 640]) + 60 * nz(len(t)))) * np.sin(np.pi * t / .34) ** 1.2; m = Mix(1).add(0, norm(bp(y, 500, 3400, 1)), .22); m.add(.02, norm(bp(nz(N(.5)), 700, 5200, 1) * np.sin(np.pi * T(.5) / .5) ** 2), .5); return m.x
def bodySplash(d=None, k=1, o=0):
    m = Mix(2.4).add(0, norm(lp(nz(N(.6)), 170, 2) * ad(.6, .002, .09)), 1); m.add(.0, boom(), .5); [m.add(U(0, .05), norm(bp(nz(N(1.3)), 600, 7800, 1) * ad(1.3, .012, U(.16, .3))), .55, p) for p in (-.7, .7)]
    for i in range(46): a = .1 + rng.exponential(.28); m.add(min(a, 2.2), sweep(np.linspace(U(500, 1300), U(1400, 3000), N(.035))) * np.exp(-T(.035) / .012), .16 * U(.2, 1), U(-.9, .9))
    return m.x
def sob(d=None, k=1, o=0): m = Mix(1.5); [m.add(a, norm(bp(nz(N(q)), 1500, 4300, 1) * (T(q) / q) ** 1.4 * np.minimum(1, (q - T(q)) / .03)), g) for a, q, g in [(.0, .20, .55), (.27, .17, .42), (.62, .34, .6)]]; return m.x * .8
def umbrella(d=None, k=1, o=0): m = Mix(1.8).add(0, norm(bp(nz(N(.5)), 150, 1100, 1) * ad(.5, .03, .09)), .8, -.4); [m.add(a, norm(partial([1420, 2380, 3700], [.03, .02, .01], [1, .6, .3], .2)), g, -.4) for a, g in [(.13, .3), (.34, .2), (.47, .12)]]; m.add(.12, norm(bp(nz(N(.5)), 900, 5200, 1) * ad(.5, .01, .1)), .35, -.4); return m.x
def cutlery(d=None, k=1, o=0): m = Mix(2.4); [m.add(a, clink(f), g, -.3) for a, f, g in [(0, 2900, .5), (.03, 4300, .3), (.55, 2650, .3)]]; h = ir(1.6, .01, .5, 4); return m.x + rev(m.x, h)[:len(m.x)] * .7
def birds(d=9, k=1, o=0):
    m = Mix(d + .6); t = .15
    while t < d - .6:
        p = U(-.85, .85); f0 = U(2700, 4600); g = U(.2, .7); kind = rng.integers(0, 3)
        for i in range(rng.integers(2, 6)):
            q = U(.05, .13); tt = T(q); f = f0 * (1 + [.28, -.22, .12][kind] * tt / q + .035 * np.sin(PI2 * U(20, 36) * tt)); y = sweep(f) * np.sin(np.pi * tt / q) ** .8; m.add(t, y, g, p); t += q + U(.02, .08)
        t += U(.12, .75)
    e = np.ones(len(m.x)); e[-N(1.2):] = np.linspace(1, 0, N(1.2)); h = ir(1.2, .03, .5, 6); return (m.x + rev(m.x, h)[:len(m.x)] * .5) * e[:, None] * .7
FX = dict(thunder=thunder, carIdle=carIdle, heartbeat=heart, titleHit=titleHit, kapcai=kapcai, kapcaiOff=kapcaiOff, runKid=runKid, hug=cloth, growlSmall=growlSmall, growl=growl, gulp=gulp, hammer=hammer, stepHeavy=steps("heavy"), stepLeather=steps("leather"), runWet=steps("wet"), scrub=scrub, plates=plates, hop=hop, sparkle=sparkle, glint=glint, carArrive=car, sting=sting, cash=cash, whoosh=whoosh, lowHit=boom, clockFast=clockFast, clockSlow=clockSlow, paper=paper, rustle=rustle, swell=swell, musicPeak=crash, pant=pant, slip=slip, bodySplash=bodySplash, sob=sob, umbrella=umbrella, cutlery=cutlery, birds=birds)

# ---------------------------------------------------------------- beds: fn(seconds) -> stereo
def _drops(n, rate, fs, q=6): 
    y = np.zeros(n)
    for f in fs: x = np.zeros(n); m = int(n / SR * rate / len(fs)); x[rng.integers(0, n, m)] = rng.exponential(1, m) * np.sign(nz(m)); y += res(x, f, q)
    return y
def rain(d, tin=0): 
    n = N(d); w = .78 + .44 * slow(n, .5); ch = []
    for c in (0, 1): a = bp(nz(n), 1000, 9000, 1); a /= a.std(); b = bp(nz(n), 260, 1300, 1); b /= b.std(); g = _drops(n, 260, (1150, 1900, 2900, 4300, 6100)); g /= g.std(); y = (.55 * a + .42 * b + .55 * g) * w; r = _drops(n, 420, (430, 690, 1040, 1560), 9) if tin else 0; y = y if not tin else .35 * lp(y, 1500, 1) + .8 * r / r.std() * w; ch.append(y)
    return np.stack(ch, 1) * .16
def wind(d): n = N(d); y = [];  [y.append(sum(bp(nz(n), f * .8, f * 1.25, 1) * slow(n, .45) ** 2 * g for f, g in ((190, 1.5), (330, 1.2), (560, .7), (900, .3)))) for _ in (0, 1)]; return np.stack(y, 1) * .9
def crickets(d, dens=1):
    m = Mix(d); t = T(d); y = np.zeros((len(t), 2))
    for f, r, p, g in [(4350, 2.6, -.7, .5), (4720, 2.15, .6, .42), (3980, 3.1, .1, .3), (5200, 1.7, .85, .22)][:max(1, int(4 * dens))]: ph = (t * r + U(0, 1)) % 1; c = (ph < .42) * np.sin(np.pi * np.clip(ph / .42, 0, 1)) * (.5 + .5 * np.sin(PI2 * 44 * t)) ** 2; y += st(np.sin(PI2 * f * t) * c * g, p)
    return y * .16 * (.75 + .5 * slow(len(t), .3))[:, None]
def frogs(d):
    m = Mix(d + 1); t = U(.3, 1.2)
    while t < d: f = U(170, 250); [m.add(t + i * .17, norm(np.tanh(3 * sine(f, .12)) * np.sin(np.pi * T(.12) / .12) ** 2 + .0), .10, U(-.9, .9) if i == 0 else 0) for i in range(rng.integers(1, 4))]; t += U(.9, 2.4)
    return lp(m.x, 1400, 1)[:N(d)] * .8
def babble(d, voices=None, seed=2):  # murmur of a crowd, built from this film's own unused synthetic takes
    r = np.random.default_rng(seed); m = Mix(d + 1); fs = sorted(glob.glob(f"{voices}/*.wav")) if voices else []
    if fs:
        import soundfile as sf; pool = []
        for f in r.permutation(fs)[:26]: y, _ = sf.read(f); y = y if y.ndim == 1 else y[:, 0]; a, b = [(24, 23), (24, 25), (20, 21), (21, 20), (1, 1)][r.integers(0, 5)]; pool.append(norm(resample_poly(y, a, b)))
        for _ in range(int(7.5 * d)): y = pool[r.integers(0, len(pool))]; q = N(r.uniform(.8, 1.8)); i = r.integers(0, max(1, len(y) - q)); s = y[i:i + q] * np.hanning(len(y[i:i + q])); m.add(r.uniform(-1, d), s, r.uniform(.2, 1), r.uniform(-1, 1))
    else:
        for _ in range(int(16 * d)): q = r.uniform(.1, .3); m.add(r.uniform(0, d), norm(bp(nz(N(q)), 300, 1500, 1) * np.hanning(N(q))), r.uniform(.2, 1), r.uniform(-1, 1))
    y = lp(hp(m.x, 180, 1), 1900, 1); y = y + rev(y, ir(1.1, .02, .4, 3))[:len(y)] * 1.2; return y[:N(d)] / (y.std() + 1e-9) * .075
def hum(d, f=55, g=.05): t = T(d); y = sum(np.sin(PI2 * f * i * t + U(0, 6)) / i for i in (1, 2, 3, 5)) * (.8 + .3 * slow(len(t), .7)); return st(y * g)
