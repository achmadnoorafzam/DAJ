#!/usr/bin/env python3
"""Payung Merah - muzik + kesan bunyi asli (NumPy sahaja).  python3 audio.py keluar.wav"""
import sys, wave, numpy as np
SR, DUR, BAR = 48000, 62.0, 2.0
N = int(SR*DUR); T = np.arange(N)/SR; rng = np.random.default_rng(11)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2)); hz = lambda m: 440*2**((m-69)/12)
def ss(a, b, t): k = np.clip((t-a)/(b-a), 0, 1); return k*k*(3-2*k)
def win(a, b, f): return ss(a, a+f, T)*(1-ss(b-f, b, T))
def add(buf, t0, x, pan=0., g=1.):
    i = int(t0*SR)
    if i >= N or i < 0: return
    x = x[:N-i]; buf[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2); buf[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)
def filt(x, lo, hi):
    n = 2**int(np.ceil(np.log2(len(x)))); f = np.fft.rfftfreq(n, 1/SR)
    H = 1/np.sqrt(1+(f/hi)**6)*(1/np.sqrt(1+(lo/np.maximum(f, 1e-3))**6) if lo else 1)
    return np.fft.irfft(np.fft.rfft(x, n)*H, n)[:len(x)]
noise = lambda d: rng.standard_normal(int(d*SR)); tt = lambda d: np.arange(int(d*SR))/SR
def env(t, d, a, r): return np.minimum(t/a, 1)*np.minimum((d-t)/r, 1)
def piano(m, d=2.8, v=1.):
    t = tt(d); f = hz(m); x = 0
    for k in range(1, 9):
        fk = f*k*np.sqrt(1+.0004*k*k)
        if fk < 9000: x = x+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.9+.55*k)*(f/262)**.35)*.55**(k-1)
    return x*env(t, d, .004, .15)*v*.5
def box(m, v=1.):  # kotak muzik = zaman kanak-kanak
    t = tt(2.2); f = hz(m); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*a for r, q, a in ((1, 2.4, 1), (3.0, 5, .28), (5.42, 9, .16), (8.9, 16, .06)))*np.minimum(t/.002, 1)*v*.34
def strings(m, d, v=1., br=5, a=.6):
    t = tt(d); x = 0
    for det in (-.07, 0, .08):
        ph = 2*np.pi*hz(m+det)*t+.28*np.sin(2*np.pi*5.1*t+det*40)*np.minimum(t/1.1, 1)
        for k in range(1, br+1): x = x+np.sin(k*ph+k*det*9)/k**1.6
    return x*env(t, d, a, min(.7, d*.4))*v*.16
F, C, Dm, Bb, Am, Gm, A = [41, 57, 60, 65], [48, 55, 60, 64], [50, 57, 62, 65], [46, 58, 62, 65], [45, 57, 60, 64], [43, 55, 58, 62], [45, 57, 61, 64]
prog = [F, C, Dm, Bb, F,  Dm, A, Dm, Gm, A,  Bb, Am, Gm, C,  F, C, Dm, Bb, Gm,  Dm, F, C, Dm, C,  F, C, Dm, Bb, F, C, F]
# tema 8 s (4 bar): (masa dalam bar 2 s, nota, kuat)
theme = [(0, 72, 1), (.67, 69, .8), (1, 72, .9), (1.67, 74, .8), (2, 72, 1), (2.67, 67, .8), (3, 70, .8), (3.67, 69, .7), (4, 69, 1), (4.67, 65, .8), (5, 69, .9), (5.67, 72, .8), (6, 74, 1), (6.67, 70, .8), (7, 72, .7), (7.67, 67, .7)]
for b, ch in enumerate(prog):
    t0 = b*BAR; act = 0 if b < 5 else 1 if b < 10 else 2 if b < 14 else 3 if b < 19 else 4 if b < 24 else 5
    sv = [.28, .75, .35, .45, .3, 1.15][act]*(1.6 if b == 23 else 1)
    if act == 5: sv *= [.55, .8, 1, 1.1, 1.2, 1.15, .9][b-24]
    for m in ch[1:]: add(mus, t0, strings(m, BAR+.5, sv), (m % 5-2)*.18)
    add(mus, t0, strings(ch[0]-(12 if ch[0] > 45 else 0), BAR+.4, sv*1.25, 3))
    if act == 1: # ribut: ostinato gesek
        for i in range(12): add(mus, t0+i*BAR/12, strings([ch[0], ch[1], ch[2]][i % 3], .2, .62*(1.25 if i % 3 == 0 else .8)*(1.3 if 6.4 <= b < 8 else 1), 7, .02), -.3)
    if act in (0, 3, 5) and b < 30:
        for i, m in enumerate([ch[0], ch[1], ch[2], ch[3], ch[2], ch[1]]): add(mus, t0+i*BAR/6+rng.uniform(0, .01), piano(m, 2.4, [.32, 0, 0, .34, 0, .5][act]*(1 if i == 0 else .72)), -.25+i*.08)
    if act in (2, 4): add(mus, t0, piano(ch[1], 3, .34), -.1); add(mus, t0+1, piano(ch[3], 2.6, .22), .15)
def play(t0, inst, v, tr=0, n=16, pan=.1):
    for q, m, w in theme[:n]: add(mus, t0+q, inst(m+tr, v=v*w), pan)
play(0, box, .62, 12); 
for q, m, w in [(8, 77, 1), (8.67, 76, .8), (9, 72, .8)]: add(mus, q, box(m+12, .55*w), .1)
for q, m in [(20, 70), (21.3, 69), (22, 67), (24.2, 65), (25.3, 64), (26, 67), (27.2, 64)]: add(mus, q, piano(m, 3, .5), .1)   # remaja: jarang & sepi
def cello(m, d, v=1.): return strings(m, d, v, 7, .25)
for q, m, d in [(28, 60, 1.4), (29.3, 57, .8), (30, 60, 1.4), (31.3, 62, .8), (32, 60, 1.4), (33.3, 57, .8), (34, 58, 1.2), (35, 57, 1.2), (36, 53, 1.2), (37, 50, 1.3)]: add(mus, q, cello(m, d+.4, .95), -.15)
play(40.8, box, .6, 12, 12, 0)                                                         # ingatan kembali
for i, m in enumerate([60, 62, 64, 65, 67, 69, 70, 72]): add(mus, 46.2+i*.22, strings(m, .5, .9+i*.1, 6, .04), .1)
for q, m in [(48.2, 69), (49, 67), (50, 65)]: add(mus, q, piano(m, 3, .5), .1)
for q, m, w in theme:                                                                     # klimaks: tema penuh
    add(mus, 51+q*1., piano(m, 2.6, .5*w), .15); add(mus, 51+q, strings(m, .95, 1.35*w, 6, .12), -.1)
    if q >= 4: add(mus, 51+q, strings(m+12, .95, .55*w, 5, .12), .25)
for i, m in enumerate([77, 81, 84, 81, 84, 89]): add(mus, 59+i*.333, box(m, .5), .1)
for i, m in enumerate([41, 53, 57, 60, 65, 72]): add(mus, 60+i*.1, piano(m, 2, .4), 0)
n = int(2.6*SR); t = np.arange(n)/SR; L = 2**int(np.ceil(np.log2(N+n)))
for c in (0, 1):
    ir = filt(rng.standard_normal(n), 180, 5500)*np.exp(-t*2.4); ir /= np.sqrt((ir**2).sum())
    mus[:, c] += np.fft.irfft(np.fft.rfft(mus[:, c], L)*np.fft.rfft(ir, L), L)[:N]*.42
# ---- kesan bunyi ----
rn = (.75+.6*win(12.4, 17.4, 1)-.25*win(40.9, 46.4, .8))*(1-ss(56.8, 59.8, T))*np.minimum(T/.3+.3, 1); wd = .15+win(12.3, 17.2, .8)
umbr = np.clip(win(.6, 13.1, .3)+win(16, 23.2, .3)+win(26, 33.5, .3)+win(38, 48, .3)+win(51, 58, .3), 0, 1)
for c in (0, 1):
    sfx[:, c] += filt(noise(DUR), 1100, 8500)*.055*rn+filt(noise(DUR), 180, 650)*.10*wd*(.6+.4*np.sin(2*np.pi*T/1.9+c))*(1-.7*ss(57, 60, T))
    sp = np.zeros(N); ix = rng.integers(0, N, 1700); sp[ix] = rng.uniform(.3, 1, 1700); k = tt(.03)   # titis atas payung
    pat = np.fft.irfft(np.fft.rfft(sp, L)*np.fft.rfft(np.sin(2*np.pi*430*k)*np.exp(-k*170), L), L)[:N]
    sfx[:, c] += pat*.10*umbr*rn
def whoosh(d, lo, hi): return filt(noise(d), lo, hi)*np.hanning(int(d*SR))
def pop(v=1): t = tt(.35); return (np.sin(2*np.pi*(95*t+30*(1-np.exp(-t*30))/30))*np.exp(-t*16)*1.2+filt(noise(.35), 300, 3500)*np.exp(-t*26)*.5)*v
add(sfx, .38, whoosh(.25, 500, 4000), 0, .2); add(sfx, .5, pop(.5)); add(sfx, 13.1, whoosh(.7, 250, 2500), .2, .5); add(sfx, 13.25, pop(.6), .2); add(sfx, 15.8, pop(.5), .2); add(sfx, 33.6, whoosh(.3, 400, 3000), .3, .15)
def thunder(v): t = tt(3.); return (filt(noise(3.), 25, 230)*np.exp(-t*1.5)*1.3+filt(noise(3.), 300, 3500)*np.exp(-t*12)*.5)*np.minimum(t/.01, 1)*v
add(sfx, 13.2, thunder(.55), -.2); add(sfx, 17.65, thunder(.3), .4); add(sfx, 38.3, thunder(.14), .4); add(sfx, 23.3, thunder(.16), .3)
def splash(v): t = tt(.6); return (filt(noise(.6), 500, 6000)*np.exp(-t*9)+filt(noise(.6), 80, 500)*np.exp(-t*12))*np.minimum(t/.005, 1)*v
add(sfx, 6.7, splash(.36), .2); add(sfx, 8.7, splash(.32), .2)
def step(v): t = tt(.14); return filt(noise(.14), 250, 2600)*np.exp(-t*38)*v
for a, b, dt, v in [(3.8, 5.8, .5, .13), (10.6, 13, .42, .13), (16.6, 19.6, .42, .13), (20.4, 23, .33, .14), (23.8, 24.8, .4, .1), (24.8, 26.2, .24, .2), (26.2, 27.7, .34, .13), (32.8, 33.8, .36, .15), (38.6, 40.5, .45, .16), (46.6, 48, .2, .28), (48.2, 50.4, .95, .08), (49.2, 50.8, .2, .24), (55.2, 61, .62, .08), (55.7, 57, .19, .12)]:
    for i, q in enumerate(np.arange(a, b, dt)): add(sfx, q, step(v), .15*(-1)**i)
for q in np.arange(49, 50.6, .95): add(sfx, q+.3, pop(.10), -.1)                        # tongkat
rev = 34+16*ss(35.2, 37.5, T); ph = 2*np.pi*np.cumsum(rev)/SR; e = (np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3.5*ph))*(win(27.6, 38.2, .8)*.5+win(35, 38, .8)*.8); sfx += np.stack([e*.7, e*1.2], 1)*.055
for q in (34.0, 35.0): add(sfx, q, whoosh(.55, 1500, 9000), .5, .13)                      # pintu/brek bas
hb = tt(.4); beat = np.sin(2*np.pi*(50*hb+.6*(1-np.exp(-hb*22))))*np.exp(-hb*10)
for q in (44.4, 45.1, 45.7, 46.2): add(sfx, q, beat, 0, .5); add(sfx, q+.2, beat, 0, .3)
def bell(m): t = tt(3); return sum(np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*(1.6+r))*a for r, a in ((1, 1), (2.76, .4), (5.4, .15)))
for i, m in enumerate([77, 81, 84, 89]): add(sfx, 40.9+i*.1, bell(m), -.4+.2*i, .05)
for i, m in enumerate([72, 77, 81, 84, 89, 93]): add(sfx, 58.6+i*.12, bell(m), -.4+.15*i, .045)
for q in (57.9, 58.8, 59.9, 60.7):
    for k in range(3): t = tt(.1); add(sfx, q+k*.15, np.sin(2*np.pi*(2900*t+rng.uniform(2, 6)*1e3*t*t))*np.hanning(len(t)), .5, .03)
out = mus/np.abs(mus).max()*.8+sfx*.9
out *= (np.minimum(T/.04, 1)*(1-ss(60.6, 61.98, T)))[:, None]
out = np.tanh(out*1.1); out /= np.abs(out).max()/.9
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
