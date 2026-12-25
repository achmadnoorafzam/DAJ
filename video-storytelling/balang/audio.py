#!/usr/bin/env python3
"""Balang Cahaya - muzik + kesan bunyi asli.  python3 audio.py keluar.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from synth import *
DUR = 60.0; N = int(SR*DUR); T = np.arange(N)/SR; mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))
win = lambda a, b, f: ss(a, a+f, T)*(1-ss(b-f, b, T))
C, G, Am, F, Em, Dm, E, Fm = [36, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 57, 60, 65], [40, 55, 59, 64], [38, 57, 62, 65], [40, 56, 59, 64], [41, 56, 60, 65]
D, A, Bm, G2 = [38, 57, 62, 66], [45, 57, 61, 64], [47, 59, 62, 66], [43, 59, 62, 67]
def pad(t0, ch, d, v, hi=0):
    for m in ch[1:]+([ch[2]+12, ch[3]+12] if hi else []): add(mus, t0, strings(m, d+.5, v*(1 if m < 70 else .5)), (m % 5-2)*.18)
    add(mus, t0, strings(ch[0]+(12 if ch[0] < 38 else 0), d+.4, v*1.2, 3))
def waltz(t0, ch, d, v, f=pluck):
    for i, k in enumerate([0, 2, 3, 1, 3, 2]): add(mus, t0+i*d/6+rng.uniform(0, .01), f(ch[k]+(12 if k == 0 else 0), 2, v*(1 if i % 3 == 0 else .65)), -.3+.1*i)
theme = [(0, 76, 1), (.67, 79, .8), (1, 77, .8), (1.67, 76, .7), (2, 74, 1), (2.67, 71, .7), (3, 67, .8), (4, 72, 1), (4.67, 76, .8), (5, 74, .8), (5.67, 72, .7), (6, 69, 1), (6.67, 72, .8), (7, 74, .8)]
def play(t0, f, v, tr=0, z=8, st=1.): [add(mus, t0+q*st, f(m+tr, 3, v*w), .1) for q, m, w in theme if q < z]
for b, ch in enumerate([C, G, Am, F]): waltz(b*2, ch, 2, .5); pad(b*2, ch, 2, [.2, .35, .5, .5][b])           # rumah bahagia
play(0, piano, .5, 0, 7.5)
for b, ch in enumerate([Am, Em, Fm]): pad(8+b*1.67, ch, 1.67, .4)                                              # telefon: harmoni goyah
for q, m in [(8.3, 76), (9.2, 75), (10.2, 71), (11.4, 68)]: add(mus, q, piano(m, 3, .4))
bass = [45, 45, 48, 47, 44, 45, 41, 40]                                                                        # menyelinap
for i, q in enumerate(np.arange(13.2, 19.2, .4)): add(mus, q, pluck(bass[i % 8], 1, .75 if i % 2 == 0 else .45), -.1)
for q, m in [(14, 72), (15.6, 71), (16.4, 68), (17.2, 69), (18, 64)]: add(mus, q, strings(m, .9, .5, 6, .08), .3)
low = lambda t: float(1-ss(20.9, 28.5, t))                                                                     # kafe: swing lembut; rumah: tema makin pudar
for i, q in enumerate(np.arange(19.6, 34.3, .5)): add(mus, q, pluck([33+12, 48, 52, 55, 50, 53, 57, 53][i % 8], .8, .55), -.25)
for b, ch in enumerate([Am, Dm, G, C, F, Dm, E]):
    q = 19.6+b*2
    for o in (.33, 1.33): [add(mus, q+o, pluck(m+12, .5, .26), .3) for m in ch[1:]]
    pad(q, ch, 2, .22+.05*b)
for i, (q, m, w) in enumerate(theme[:12]): add(mus, 20+q*1.35, bell(m+12, .16*w*(.15+.85*low(20+q*1.35)), 2.5), -.4)
for i, q in enumerate(np.arange(31.4, 34.4, .25)): add(mus, q, strings(64+(i//4), .24, .35+.06*i, 6, .02), .1)     # tegang
hi = tt(2.8); add(mus, 34.6, np.sin(2*np.pi*2350*hi)*np.exp(-hi*1.1)*.035)
for q, m, v in [(37.2, 69, .5), (38.2, 72, .45), (39.2, 71, .5), (40.2, 64, .5), (41.1, 65, .6), (42.2, 64, .5), (43.2, 60, .5), (44.4, 57, .5)]: add(mus, q, piano(m, 3.6, v), .05)
for q, ch in [(37, Am), (39.2, Em), (41.2, F), (43.2, Dm)]: pad(q, ch, 2.2, .55)
for q, m, d in [(41.2, 72, 1.2), (42.3, 71, 1), (43.2, 69, 1.3), (44.4, 65, 1.4)]: add(mus, q, strings(m, d+.4, .8, 7, .25), -.2)
for q, m, v in [(46, 57, .34), (47.4, 60, .3), (48.6, 59, .32), (49.9, 64, .36), (50.8, 63, .3), (51.8, 56, .3)]: add(mus, q, piano(m, 4, v))
pad(46, Am, 3.4, .22); pad(49.6, E, 3, .26)
for b, ch in enumerate([D, A, Bm]): waltz(53+b*2, ch, 2, .6); pad(53+b*2, ch, 2, .7+.2*b, 1)                       # permulaan baharu
pad(59, D, 1, .9, 1); play(53, piano, .62, 2, 6.2)
for q, m, w in theme:
    if q < 6.2: add(mus, 53+q, strings(m+2, .9, 1.05*w, 6, .12), -.1)
reverb(mus)
cut = 1-.93*ss(34.48, 34.52, T)*(1-ss(35.4, 37, T)); mus *= cut[:, None]
# ---- kesan bunyi ----
def chime(q, up=1, v=.1, p=0): [add(sfx, q+i*.06, bell(m, v, 2), p) for i, m in enumerate((84, 88, 91) if up else (79, 75, 72))]
for q in (1.75, 2.95, 4.05, 50.0, 54.65, 55.55): chime(q)
for q in (15.7, 16.3, 16.9, 17.4): add(sfx, q, bell(86, .06, 1.2), .1); add(sfx, q+.1, whoosh(.4, 1500, 7000), .2, .06)
for q in (20.9, 23.2, 25.5, 27.6):
    chime(q+.65, 1, .06, .3)
    t = tt(.8); add(sfx, q+.7, np.sin(2*np.pi*(190*t-70*t*t))*np.exp(-t*5), -.3, .28)                            # lampu rumah malap
for i in range(5): add(sfx, 8.3+i*.9, np.sin(2*np.pi*150*tt(.22))*np.sign(np.sin(2*np.pi*31*tt(.22)))*np.hanning(int(.22*SR)), -.4, .10)
add(sfx, 14.75, bell(100, .10, 1.5), -.1); add(sfx, 41.25, bell(98, .14, 2), 0); add(sfx, 44.4, bell(96, .05, 1))
tick = lambda v: filt(noise(.03), 1800, 6000)*np.exp(-tt(.03)*160)*v
for q in np.arange(5, 13, 1.): add(sfx, q, tick(.10), .1)
for i, q in enumerate(np.arange(13, 30, .5)): add(sfx, q, tick(.16 if i % 2 else .12), .1)
for q in np.arange(46, 53, 1.): add(sfx, q, tick(.3), .1)
step = lambda v: filt(noise(.12), 200, 2600)*np.exp(-tt(.12)*42)*v
for a, b, d in ((17.9, 19.2, .24), (31.4, 32.8, .26), (36.9, 38.3, .2), (42.2, 45.4, .27)): [add(sfx, q, step(.15), .2) for q in np.arange(a, b, d)]
add(sfx, 19.2, whoosh(.7, 300, 4000), 0, .2); add(sfx, 34.05, whoosh(.45, 300, 2500), 0, .3)
for i in range(60):                                                                                           # kaca pecah
    q = 34.5+abs(rng.normal(0, .16))+(.0 if i < 20 else rng.uniform(0, .7)); d = rng.uniform(.15, .7); t = tt(d); f = rng.uniform(2200, 9000)
    add(sfx, q, (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*rng.uniform(7, 20)), rng.uniform(-.7, .7), .11)
add(sfx, 34.5, filt(noise(.5), 900, 12000)*np.exp(-tt(.5)*12), 0, .9); add(sfx, 34.5, np.sin(2*np.pi*62*tt(.6))*np.exp(-tt(.6)*7), 0, .6)
for i in range(14): add(sfx, 46.7+i*.13, bell(rng.uniform(94, 104), .03, .5), rng.uniform(-.3, .3))
for c in (0, 1):
    sfx[:, c] += filt(noise(DUR), 900, 8500)*(.05*win(36.8, 45.6, .4)+.014*win(19.2, 36.8, .6)+.012*win(45.6, 53, .5))+filt(noise(DUR), 70, 300)*(.05*win(36.8, 53, .8))
hb = tt(.4); beat = np.sin(2*np.pi*(50*hb+.6*(1-np.exp(-hb*22))))*np.exp(-hb*10)
for q in (33, 33.7, 34.2, 35.2, 36.1): add(sfx, q, beat, 0, .5); add(sfx, q+.2, beat, 0, .3)
for q in (53.6, 55.2, 57.0, 58.2):
    for k in range(3): t = tt(.1); add(sfx, q+k*.15, np.sin(2*np.pi*(2800*t+rng.uniform(2, 6)*1e3*t*t))*np.hanning(len(t)), .5, .03)
out = mus/np.abs(mus).max()*.8+sfx*.9
out *= (np.minimum(T/.04, 1)*(1-ss(58.9, 59.95, T)))[:, None]
save(sys.argv[1], out)
