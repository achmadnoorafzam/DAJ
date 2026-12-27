"""Sound effects made from scratch with numpy (no samples, therefore no licences to worry about).
Every function returns a float array: mono (n,) or stereo (n, 2) at 48 kHz, peak roughly 1."""
import numpy as np
from scipy import signal

SR = 48000


def rs(seed):
    return np.random.default_rng(seed)


def T(d):
    return np.arange(int(d * SR)) / SR


def flt(x, kind, f, order=2):
    f = np.clip(np.asarray(f, float), 15, SR / 2 - 200)
    return signal.sosfilt(signal.butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def lp(x, f, o=2):
    return flt(x, "lowpass", f, o)


def hp(x, f, o=2):
    return flt(x, "highpass", f, o)


def bp(x, a, b, o=2):
    return flt(x, "bandpass", (a, b), o)


def nz(x, peak=1.0):
    return x * (peak / (np.abs(x).max() + 1e-9))


def ad(n, a, d):
    """Attack a s, exponential decay with time constant d s."""
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def fade(x, a=.005, b=.02):
    n, i, o = len(x), int(a * SR), int(b * SR)
    e = np.ones(n)
    if i:
        e[:i] = np.linspace(0, 1, i)
    if o:
        e[-o:] *= np.linspace(1, 0, o)
    return x * (e[:, None] if x.ndim == 2 else e)


def pan(x, p):
    """p -1 (left) .. 1 (right), equal power."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.18


def put(buf, x, t, g=1.0):
    """Mix x into buf at time t (seconds)."""
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0:
        if x.ndim == 1 and buf.ndim == 2:
            x = np.stack([x, x], 1)
        buf[i:i + n] += g * x[:n]


def room(t60=1.6, bright=5200, pre=.012, seed=1, dur=None):
    """Synthetic stereo impulse response: noise whose highs die first."""
    n = int((dur or t60 * 1.15) * SR)
    t = np.arange(n) / SR
    r = rs(seed)
    out = np.zeros((n, 2))
    for lo, hi, k in ((60, 400, 1.0), (400, 1500, .95), (1500, 4000, .72), (4000, 9000, .42)):
        if lo > bright:
            break
        out += bp(r.standard_normal((n, 2)), lo, min(hi, max(bright, lo + 200))) * np.exp(-6.9 * t / (t60 * k))[:, None]
    out *= np.minimum(1, t / .004)[:, None]
    out = np.concatenate([np.zeros((int(pre * SR), 2)), out])
    return out / np.sqrt((out ** 2).sum(0)).mean()


def verb(x, ir, wet=.3, dry=1.0):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    w = np.stack([signal.fftconvolve(x[:, k], ir[:, k]) for k in (0, 1)], 1)
    w[:len(x)] = w[:len(x)] * wet + x * dry
    w[len(x):] *= wet
    return w


# ------------------------------------------------------------------ rain and weather
def _drops(n, rate, kernels, seed, sigma=.9):
    """Poisson rain: random impulses convolved with little damped resonances."""
    r = rs(seed)
    out = np.zeros(n)
    for k in kernels:
        m = r.poisson(rate / len(kernels) * n / SR)
        x = np.zeros(n)
        np.add.at(x, r.integers(0, n, m), r.lognormal(0, sigma, m) * r.choice((-1, 1), m))
        out += signal.fftconvolve(x, k)[:n]
    return out


def _res(f, d, n=2400):
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / d)


def rain(d, seed=1):
    """Open-air rain: a soft wash with separate drops on top."""
    n = int(d * SR)
    ch = []
    for c in (0, 1):
        r = rs(seed * 10 + c)
        w = r.standard_normal(n)
        wash = bp(w, 500, 7500, 1) * .55 + bp(w, 180, 700, 1) * .35
        slow = 1 + .16 * lp(r.standard_normal(n), .5, 1) / .0045
        ks = [_res(f, dd) for f, dd in ((1700, .0035), (2400, .003), (3300, .0025), (4600, .002), (6100, .0016), (900, .006))]
        dr = _drops(n, 850, ks, seed * 10 + c + 5)
        ch.append(wash / wash.std() * .75 * np.clip(slow, .7, 1.3) + dr / dr.std() * .65)
    x = np.stack(ch, 1)
    return hp(x, 140) / 9


def patter(d, seed=2, rate=70):
    """Drops drumming on umbrella cloth."""
    n = int(d * SR)
    ks = [_res(f, dd) * np.minimum(1, np.arange(2400) / 40) for f, dd in ((230, .012), (330, .010), (470, .008), (640, .006), (900, .005))]
    x = np.stack([_drops(n, rate, ks, seed * 7 + c, .7) for c in (0, 1)], 1)
    return lp(x, 2600) / (np.abs(x).max() + 1e-9) * .9


def roof(d, seed=3):
    """Rain on a tin roof heard from inside: dull wash, many small metallic taps."""
    n = int(d * SR)
    ch = []
    for c in (0, 1):
        r = rs(seed * 13 + c)
        w = bp(r.standard_normal(n), 250, 1500, 1)
        ks = [_res(f, dd) for f, dd in ((760, .010), (1130, .008), (1570, .007), (2130, .005), (2900, .004))]
        dr = _drops(n, 260, ks, seed * 13 + c + 3, .8)
        ch.append(w / w.std() * .6 + dr / dr.std() * .8)
    return lp(np.stack(ch, 1), 3400) / 8


def thunder(d=4.5, seed=1, near=.4):
    """Thunder, near 0..1."""
    n = int(d * SR)
    r = rs(seed)
    x = np.cumsum(r.standard_normal((n, 2)), 0)
    x = lp(hp(x, 28), 170 + 260 * near)
    t = np.arange(n) / SR
    e = np.zeros(n)
    for k in range(7):
        t0 = 0 if k == 0 else r.uniform(.1, d * .5)
        e += r.uniform(.35, 1) * (t >= t0) * np.minimum(1, (t - t0).clip(0) / .05) * np.exp(-(t - t0).clip(0) / r.uniform(.35, 1.1))
    x = nz(x / (np.abs(x).max(0) + 1e-9))
    mid = bp(r.standard_normal((n, 2)), 140, 900, 1) * (1 + .8 * lp(r.standard_normal((n, 1)), 14, 1) / .022).clip(.1, 3)
    x = (x + (.16 + .30 * near) * nz(mid)) * (e / e.max())[:, None]
    if near > .3:
        c = bp(r.standard_normal((int(.35 * SR), 2)), 300, 3800) * ad(int(.35 * SR), .002, .07)[:, None]
        x[:len(c)] += nz(c, .5 * near)
    return fade(nz(x), .004, .8)


def wind(d, seed=1, lo=180, hi=650):
    """Bed of wind."""
    n = int(d * SR)
    r = rs(seed)
    x = bp(r.standard_normal((n, 2)), lo, hi, 1)
    g = np.interp(np.arange(n) / SR, np.arange(0, d + 1, .7), r.uniform(.35, 1, len(np.arange(0, d + 1, .7))))
    return fade(nz(x * g[:, None]), .5, .6)


def city(d, seed=4):
    """Low hum of a city."""
    n = int(d * SR)
    x = lp(rs(seed).standard_normal((n, 2)), 220, 1)
    return fade(hp(nz(x), 45), .3, .3)


def crickets(d, seed=1):
    """Bed of crickets: night in the kampung."""
    t = T(d)
    r = rs(seed)
    out = np.zeros((len(t), 2))
    for f, per, p in ((4300, .62, -.6), (4750, .81, .5), (3950, 1.07, .1)):
        ph = r.random()
        g = ((t / per + ph) % 1 < .42) * np.sin(2 * np.pi * 27 * t).clip(0) ** .7
        out += pan(np.sin(2 * np.pi * f * t) * lp(g.astype(float), 300, 1), p) * r.uniform(.6, 1)
    return fade(nz(out), .3, .3)


def birds(d, seed=1, n=6):
    """Bird calls, n of them in d seconds: morning."""
    r = rs(seed)
    out = np.zeros((int(d * SR), 2))
    for _ in range(n):
        t0, p, base = r.uniform(0, max(.1, d - .8)), r.uniform(-.8, .8), r.uniform(2600, 4300)
        for k in range(r.integers(2, 6)):
            dd = r.uniform(.05, .12)
            t = T(dd)
            f = base * (1 + r.uniform(-.12, .22) * t / dd + .05 * np.sin(2 * np.pi * r.uniform(20, 45) * t))
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dd) ** 1.3
            put(out, pan(x, p), t0 + k * r.uniform(.10, .17), r.uniform(.4, 1))
    return nz(out)


# ------------------------------------------------------------------ objects
def modal(freqs, decays, amps, d, seed=0, hit=.0008):
    """Struck object: a sum of decaying partials."""
    t = T(d)
    r = rs(seed)
    x = np.zeros(len(t))
    for f, dd, a in zip(freqs, decays, amps):
        x += a * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t / dd)
    x *= np.minimum(1, t / hit)
    return fade(x, 0, .03)


def fwap(seed=1, big=1.0):
    """Umbrella springing open: slide, snap of the cloth, small flutter."""
    n = int(.62 * SR)
    r = rs(seed)
    x = np.zeros(n)
    sl = bp(r.standard_normal(int(.13 * SR)), 1800, 6500) * np.linspace(.1, 1, int(.13 * SR)) ** 2
    put(x, nz(sl, .28), 0)
    put(x, modal((2700, 4100, 6300), (.012, .010, .008), (1, .7, .5), .1, seed), .125, .35)
    body = bp(r.standard_normal(int(.3 * SR)), 130, 1500, 1) * ad(int(.3 * SR), .004, .05)
    put(x, nz(body), .13)
    t = T(.25)
    put(x, np.sin(2 * np.pi * (95 * t - 90 * t * t)) * np.exp(-t / .05), .13, .8 * big)
    for k, (dt, g) in enumerate(((.075, .42), (.135, .25), (.20, .14))):
        put(x, nz(bp(r.standard_normal(int(.09 * SR)), 200, 1900, 1) * ad(int(.09 * SR), .006, .02)), .13 + dt, g)
    return nz(x)


def drip(f=700, seed=0, bucket=True):
    """A drop, into a bucket or on the floor."""
    t = T(.22)
    fr = f * (1 + 1.1 * np.minimum(1, t / .035))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .028) * np.minimum(1, t / .002)
    if bucket:
        x += .5 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / .05) * np.minimum(1, t / .003)
    return nz(x)


def steps(d, rate, seed=0, hard=.3, wet=0.0, first=0.0):
    """Footsteps; rate = steps per second."""
    out = np.zeros(int(d * SR) + 9600)
    r = rs(seed)
    t0, k = first, 0
    while t0 < d:
        n = int(.16 * SR)
        a = lp(r.standard_normal(n), 240) * ad(n, .003, .028)
        b = bp(r.standard_normal(n), 900, 4200) * ad(n, .002, .02 + .02 * wet)
        x = nz(a) * .9 + nz(b) * (.20 + .35 * wet)
        if hard > .5:
            x = x * .5 + nz(modal((1250 * r.uniform(.95, 1.05), 2300, 3900), (.010, .008, .005), (1, .6, .4), .16, seed + k)[:n], .8)
        put(out, x, t0, r.uniform(.75, 1))
        t0 += 1 / rate * r.uniform(.96, 1.04)
        k += 1
    return nz(out)


def hammer(seed=0):
    """A hammer on steel."""
    r = rs(seed)
    n = int(.5 * SR)
    f = 2150 * r.uniform(.97, 1.03)
    x = modal((f, f * 1.52, f * 2.31, f * 3.2), (.07, .05, .03, .02), (1, .7, .5, .3), .5, seed)
    x[:int(.03 * SR)] += .5 * bp(r.standard_normal(int(.03 * SR)), 700, 6000) * ad(int(.03 * SR), .0008, .006)
    return nz(x[:n])


def metal(f=900, d=.9, seed=0, dull=1.0):
    """Stainless-steel cup / lid."""
    r = rs(seed)
    ra = np.array((1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.21, 6.7)) * r.uniform(.985, 1.015, 8)
    de = np.array((.34, .28, .24, .19, .13, .10, .07, .05)) * d * dull
    am = np.array((.7, 1, .85, .9, .7, .6, .45, .35)) * r.uniform(.6, 1.1, 8)
    x = modal(f * ra, de, am, d, seed, .0005)
    m = int(.012 * SR)
    x[:m] += 1.2 * hp(r.standard_normal(m), 2500) * np.exp(-np.arange(m) / SR / .003)
    return nz(x)


def clang(seed=1):
    """The food carrier hitting the wet ground: three tiers and a lid bounce apart."""
    out = np.zeros((int(2.6 * SR), 2))
    r = rs(seed)
    t = T(.4)
    put(out, np.sin(2 * np.pi * (72 * t - 45 * t * t)) * np.exp(-t / .09), 0, .8)
    for i, (dt, f, g, p) in enumerate(((0, 620, 1, 0), (.012, 910, .8, -.3), (.03, 1370, .55, .3), (.145, 760, .55, .45), (.20, 1180, .42, -.5), (.31, 690, .34, .55), (.36, 1290, .30, -.6),
                                       (.45, 990, .22, .5), (.52, 1340, .20, -.6), (.58, 1010, .15, .5), (.63, 1360, .13, -.6), (.67, 1020, .10, .5), (.71, 1370, .09, -.6), (.74, 1380, .07, -.6), (.77, 1385, .05, -.6))):
        put(out, pan(metal(f, 1.5 if i < 3 else .8, seed + i, 1.0 if i < 3 else .7), p), dt, g)
    put(out, splash(.7, seed + 40), .02, .55)
    return nz(out)


def splash(d=.6, seed=0):
    """Water splash."""
    n = int(d * SR)
    r = rs(seed)
    x = bp(r.standard_normal((n, 2)), 700, 7000, 1) * ad(n, .004, d * .16)[:, None]
    dr = np.stack([_drops(n, 160, [_res(f, .006) for f in (1500, 2300, 3100)], seed + c + 1) for c in (0, 1)], 1) * ad(n, .05, d * .3)[:, None]
    return nz(nz(x) + .5 * nz(dr))


def ring(f=2900, d=1.1, seed=0):
    """Gold bangle: a clear thin 'ting'."""
    return nz(modal((f, f * 1.003, f * 2.71, f * 2.72, f * 5.1), (.5 * d, .42 * d, .22 * d, .2 * d, .06 * d), (1, .8, .55, .4, .25), d, seed))


def coins(n=7, d=1.0, seed=0):
    """Falling coins."""
    r = rs(seed)
    out = np.zeros((int((d + .5) * SR), 2))
    for i in range(n):
        f = r.uniform(3100, 5200)
        x = modal((f, f * 1.58, f * 2.4), (.09, .06, .03), (1, .7, .4), .4, seed + i)
        put(out, pan(nz(x), r.uniform(-.6, .6)), r.uniform(0, d) if i else 0, r.uniform(.35, 1))
    return nz(out)


def sparkle(d=1.2, n=12, seed=0, up=True):
    """Magic shimmer: pentatonic glassy pings."""
    r = rs(seed)
    sc = [1046.5, 1174.7, 1318.5, 1568.0, 1760.0, 2093.0, 2349.3, 2637.0, 3136.0, 3520.0, 4186.0]
    out = np.zeros((int((d + 1.2) * SR), 2))
    for i in range(n):
        k = i / max(1, n - 1)
        f = sc[int(np.clip(round((k if up else 1 - k) * 9 + r.uniform(-1, 1)), 0, 10))]
        put(out, pan(modal((f, f * 2.01, f * 3.9), (.32, .15, .05), (1, .35, .12), 1.1, seed + i, .002), r.uniform(-.7, .7)), k * d + r.uniform(0, .03), r.uniform(.4, 1) * (.5 + .5 * k))
    return nz(out)


def clink(seed=0, f=2300):
    """Glass or porcelain."""
    r = rs(seed)
    f *= r.uniform(.94, 1.06)
    return nz(modal((f, f * 1.62, f * 2.57, f * 3.6), (.07, .05, .03, .02), (1, .75, .5, .3), .4, seed))


def whoosh(d=.4, lo=300, hi=2600, seed=0, peak=.55):
    """Fast movement, camera swing."""
    n = int(d * SR)
    x = rs(seed).standard_normal((n, 2))
    k = np.arange(n) / n
    e = np.where(k < peak, (k / peak) ** 2, ((1 - k) / (1 - peak)).clip(0) ** 1.6)
    bands = np.geomspace(lo, hi, 6)
    out = np.zeros((n, 2))
    for i in range(5):
        c = i / 4
        w = np.exp(-((np.sin(np.pi * np.clip(k / (2 * peak), 0, 1)) - c) / .28) ** 2)
        out += bp(x, bands[i], bands[i + 1], 1) * w[:, None]
    return nz(out * e[:, None])


def pop(f=420, seed=0):
    """Cartoon pop: something appears."""
    t = T(.16)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.minimum(1, t / .045))) / SR) * np.exp(-t / .032) * np.minimum(1, t / .0015)
    return nz(x)


def puff(seed=0):
    """Soft puff of dust."""
    n = int(.45 * SR)
    return nz(lp(rs(seed).standard_normal((n, 2)), 1100, 1) * ad(n, .012, .09)[:, None])


def boom(d=2.2, f=58, seed=0):
    """Deep cinematic hit."""
    t = T(d)
    x = np.sin(2 * np.pi * np.cumsum(f * (.62 + .9 * np.exp(-t / .07))) / SR) * np.exp(-t / (d * .24))
    k = lp(rs(seed).standard_normal(len(t)), 420) * np.exp(-t / .06)
    m = np.sin(2 * np.pi * np.cumsum(2.9 * f * (.75 + .5 * np.exp(-t / .05))) / SR) * np.exp(-t / .16)
    b = nz(bp(rs(seed + 1).standard_normal(len(t)), 180, 1300, 1)) * np.exp(-t / .09)
    return fade(np.tanh(1.5 * (x + .35 * nz(k) + .34 * m + .30 * b)), .002, .3)


def riser(d=1.2, seed=0, hi=6000):
    """Tension rising into a cut."""
    n = int(d * SR)
    x = rs(seed).standard_normal((n, 2))
    k = np.arange(n) / n
    out = sum(bp(x, a, b, 1) * (np.exp(-((k - c) / .3) ** 2))[:, None] for a, b, c in ((250, 700, .35), (700, 2000, .65), (2000, hi, 1.0)))
    return fade(nz(out * (k ** 2.2)[:, None]), .01, .012)


def tick(hi=True, seed=0):
    """Clock: alternate hi=True / False once a second."""
    f = 1750 if hi else 1320
    return nz(modal((f, f * 1.9, f * 3.3), (.011, .007, .004), (1, .6, .35), .08, seed, .0004))


def heartbeat(seed=0):
    """One heartbeat."""
    out = np.zeros(int(.6 * SR))
    for dt, g, f in ((0, 1, 56), (.17, .7, 66)):
        t = T(.32)
        a = np.minimum(1, t / .006)
        put(out, np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t / .02))) / SR) * np.exp(-t / .055) * a, dt, g)
        put(out, (np.sin(2 * np.pi * 172 * t) + .5 * np.sin(2 * np.pi * 263 * t)) * np.exp(-t / .032) * a, dt, .42 * g)
    return nz(np.tanh(1.6 * out))


def buzz(d=.32, seed=0):
    """Phone vibrating."""
    t = T(d)
    x = signal.square(2 * np.pi * 158 * t, .4) * (.8 + .2 * np.sin(2 * np.pi * 27 * t))
    return fade(nz(bp(x, 130, 900)), .012, .03)


def ding(seed=0):
    """A notification."""
    x = np.zeros(int(.9 * SR))
    put(x, modal((1318.5, 2637), (.16, .07), (1, .3), .7, 1, .002), 0)
    put(x, modal((1760, 3520), (.20, .08), (1, .3), .7, 2, .002), .09)
    return nz(x)


def sizzle(d, seed=0):
    """Food frying."""
    n = int(d * SR)
    r = rs(seed)
    x = hp(r.standard_normal(n), 3800) * .35
    x += _drops(n, 240, [_res(f, .0012, 480) for f in (3500, 5200, 7600)], seed, 1.0) * .22
    g = 1 + .25 * lp(r.standard_normal(n), 6, 1) / .015
    return fade(nz(x * np.clip(g, .5, 1.6)), .05, .06)


def sweep(d=.42, seed=0):
    """One stroke of a broom."""
    n = int(d * SR)
    k = np.arange(n) / n
    r = rs(seed)
    x = bp(r.standard_normal(n), 1500, 6800, 1) * np.sin(np.pi * k ** .8) ** 1.6
    return nz(x * (1 + .5 * bp(r.standard_normal(n), 20, 60, 1) / .035).clip(.2, 2))


def cloth(seed=0):
    """A sleeve, a hug, somebody sitting down."""
    n = int(.34 * SR)
    r = rs(seed)
    return nz(bp(r.standard_normal(n), 220, 2600, 1) * (ad(n, .02, .05) + .6 * np.roll(ad(n, .015, .035), int(.11 * SR)) * (np.arange(n) > .11 * SR)))


def paper(d=.4, seed=0):
    """Paper, a letter."""
    n = int(d * SR)
    r = rs(seed)
    e = np.interp(np.arange(n), np.linspace(0, n, 14), np.r_[0, r.uniform(.1, 1, 12), 0])
    return nz(bp(r.standard_normal(n), 1800, 9000, 1) * e ** 1.6)


def hiss(d=.9, seed=0):
    """Steam iron."""
    n = int(d * SR)
    k = np.arange(n) / n
    return nz(hp(rs(seed).standard_normal(n), 2600, 1) * np.minimum(1, k / .08) * (1 - k) ** 1.5)


def rumble(d=.8, seed=0):
    """An empty stomach."""
    t = T(d)
    r = rs(seed)
    f = 95 + 30 * np.sin(2 * np.pi * 3.1 * t + 1) + 18 * np.sin(2 * np.pi * 7.3 * t)
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 11 * t + 2 * np.sin(2 * np.pi * 2 * t))).clip(0) ** 2
    return fade(nz(bp(x + .1 * r.standard_normal(len(t)), 80, 420, 1)), .08, .25)


def engine(d=2.6, stop=1.9, seed=0):
    """Big car rolling up and stopping on gravel."""
    t = T(d)
    r = rs(seed)
    v = np.interp(t, (0, stop * .55, stop, d), (1, .75, .28, .24))
    x = signal.sawtooth(2 * np.pi * np.cumsum(30 + 34 * v) / SR) + .6 * signal.sawtooth(2 * np.pi * np.cumsum(60 + 68 * v) / SR, .6)
    x = nz(lp(x, 340)) * np.interp(t, (0, .4, stop, stop + .35, d), (.15, 1, .75, .35, .0))
    g = nz(bp(r.standard_normal(len(t)), 500, 4200, 1) * (1 + .7 * bp(r.standard_normal(len(t)), 25, 90, 1) / .04).clip(.1, 2.5)) * np.interp(t, (0, .3, stop - .15, stop + .1, d), (.1, .8, .9, 0, 0))
    y = pan(x, .0)
    p = np.interp(t, (0, stop), (.95, .25))
    a = (p + 1) * np.pi / 4
    m = x * .8 + g * .55
    y = np.stack([m * np.cos(a), m * np.sin(a)], 1)
    return fade(nz(y), .05, .1)


def door(seed=0):
    """A door closing."""
    r = rs(seed)
    n = int(.4 * SR)
    t = T(.4)
    x = np.sin(2 * np.pi * (88 * t - 60 * t * t)) * np.exp(-t / .05) + .6 * nz(lp(r.standard_normal(n), 700) * ad(n, .001, .02))
    put(x, modal((1450, 2380, 3300), (.012, .009, .006), (1, .7, .4), .1, seed), .03, .35)
    return nz(x)


def click(seed=0):
    """A tap on a screen, a switch."""
    return nz(modal((2100, 3400, 5200), (.007, .005, .003), (1, .7, .5), .06, seed, .0003))


def whistle(d=2.0, f=6200):
    """Ringing ears."""
    t = T(d)
    return fade(np.sin(2 * np.pi * f * t) * .6 + np.sin(2 * np.pi * (f + 37) * t) * .4, .02, d * .7)


if __name__ == "__main__":                     # quick audit: peak, loudness, brightness of every sound
    import inspect
    import sys
    for nme, fn in list(globals().items()):
        if inspect.isfunction(fn) and fn.__module__ == "__main__" and nme not in ("rs", "T", "flt", "lp", "hp", "bp", "nz", "ad", "fade", "pan", "put", "room", "verb", "_drops", "_res", "modal"):
            need = [p for p in inspect.signature(fn).parameters.values() if p.default is p.empty]
            x = fn(*[{"d": 2.0, "rate": 2.0}[p.name] for p in need])
            m = x.mean(1) if x.ndim == 2 else x
            S = np.abs(np.fft.rfft(m)) ** 2
            f = np.fft.rfftfreq(len(m), 1 / SR)
            print(f"{nme:10s} {len(x) / SR:5.2f}s ch{x.ndim} peak {np.abs(x).max():.2f} rms {np.sqrt((m ** 2).mean()):.3f} centroid {(S * f).sum() / S.sum():6.0f} Hz  end {np.abs(x[-1]).max():.3f} finite {np.isfinite(x).all()}")
