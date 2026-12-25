#!/usr/bin/env python3
"""Bangku - muzik + kesan bunyi asli.  python3 audio.py keluar.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from synth import *
DUR, BAR = 60.0, 2.0; N = int(SR*DUR); T = np.arange(N)/SR; mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))
win = lambda a, b, f: ss(a, a+f, T)*(1-ss(b-f, b, T))
D, G, A, Bm, Fm, Em, Gm = [38, 57, 62, 66], [43, 59, 62, 67], [45, 57, 61, 64], [47, 59, 62, 66], [42, 57, 61, 66], [40, 59, 64, 67], [43, 58, 62, 67]
prog = [D, A, Bm, G,  D, Fm, G, A,  D, A, Bm, G,  D, Bm, Em, G,  Gm, 0, 0, Bm, 0, G,  D, A, G, A,  D, A, Bm, G]
theme = [(0, 78, 1), (.67, 76, .7), (1, 74, .9), (1.67, 73, .7), (2, 76, 1), (2.67, 73, .7), (3, 69, .9), (4, 74, 1), (4.67, 73, .7), (5, 71, .9), (5.67, 69, .7), (6, 71, 1), (6.67, 74, .8), (7, 73, .9), (7.67, 76, .7)]
for b, ch in enumerate(prog):
    if not ch: continue
    t0 = b*BAR; ev = 0 if b < 4 else 1 if b < 7 else 2 if b < 12 else 3 if b < 17 else 4 if b < 22 else 5 if b < 25 else 6
    sv = [.22, .4, .5, .45, .16, .45, 1.15][ev]*(1.9 if b == 25 else 1.5 if b == 24 else 1)
    for m in ch[1:]: add(mus, t0, strings(m, BAR+.5, sv), (m % 5-2)*.18)
    add(mus, t0, strings(ch[0], BAR+.4, sv*1.2, 3))
    if ev in (0, 1, 2, 5, 6):   # petikan gitar 6/8
        n = 12 if ev == 1 else 6; sq = [ch[0]+12, ch[1], ch[2], ch[3], ch[2], ch[1]]
        for i in range(n): add(mus, t0+i*BAR/n+rng.uniform(0, .012), pluck(sq[i % 6]+(12 if ev == 1 and i >= 6 else 0), 2, [.5, .5, .45, 0, 0, .34, .6][ev]*(1 if i % 6 == 0 else .7)), -.35+.1*(i % 6))
    if ev == 3: add(mus, t0, piano(ch[1], 3, .34), -.1); add(mus, t0+.67, piano(ch[2], 3, .24)); add(mus, t0+1.33, piano(ch[3], 3, .24), .1)
def play(t0, f, v, tr=0, a=0, z=8, st=1.): [add(mus, t0+q*st, f(m+tr, 3, v*w), .12) for q, m, w in theme if a <= q < z]
play(0, piano, .42); play(16, piano, .5, 0, 0, 5)
for q, m in [(24, 74), (25.3, 73), (26, 71), (27.3, 69), (28, 71), (29.3, 74), (30, 73), (31.2, 69)]: add(mus, q, piano(m, 3.4, .5), .1)
for q, m, d in [(24, 66, 2), (26, 62, 2), (28, 64, 2), (30, 62, 1.6), (31.6, 62, 1.6), (33, 58, 2.2)]: add(mus, q, strings(m, d+.5, .8, 7, .3), -.2)
for i, m in enumerate([86, 85, 81, 78, 74, 73, 69, 66]): add(mus, 31.6+i*.4, bell(m, .13), .3-.07*i)              # pergi
for q, m, v in [(36.6, 66, .3), (38.5, 64, .3), (40.2, 62, .32), (41.6, 59, .28), (43.2, 61, .24)]: add(mus, q, piano(m, 4, v), 0)   # sunyi
for q, m, w in theme[:7]: add(mus, 44.2+q*1.35, pluck(m, 2.6, .5*w), .15)                                                # si kecil: tema teragak-agak
for i, m in enumerate([62, 66, 69, 74, 78, 81, 86]): add(mus, 49.6+i*.3, piano(m, 3, .3+.05*i), -.2+.07*i); add(mus, 49.6+i*.3, strings(m, 2.6-i*.2, .5, 5, .3), .1)
play(52, piano, .62); 
for q, m, w in theme:
    n = 1.05 if q in (3,) else .8; add(mus, 52+q, strings(m, n, 1.25*w, 6, .12), -.1); add(mus, 52+q, strings(m-12, n, .6*w, 5, .12), .25)
reverb(mus)
# ---- kesan bunyi ----
storm = .0
for c in (0, 1):
    sfx[:, c] += filt(noise(DUR), 150, 700)*(.5+.5*np.sin(2*np.pi*T/6.3+c))*(.025+.11*win(33.5, 50, 2.5)) + filt(noise(DUR), 80, 420)*.02*(.6+.4*np.sin(2*np.pi*T/3.9+c))
    sfx[:, c] += filt(noise(DUR), 1300, 8000)*.05*win(10.4, 12.7, .4)
def chirp(q, p, v=.03):
    for k in range(3): t = tt(.1); add(sfx, q+k*.15, np.sin(2*np.pi*(2800*t+rng.uniform(2, 6)*1e3*t*t))*np.hanning(len(t)), p, v)
for q in (.4, 2.2, 4.6, 6.3, 15.2, 18.6, 50.6, 52.9, 54.6, 57.1, 58.4): chirp(q, rng.uniform(-.6, .6))
def blip(f): t = tt(.07); return np.sin(2*np.pi*(f*t+f*3*t*t))*np.hanning(len(t))
for a, b in ((.2, 2.4), (53.2, 55.8)):
    for q in np.arange(a, b, .055): add(sfx, q, blip(rng.uniform(700, 1900)), rng.uniform(-.2, .3), .05)
for q in (.8, 54.0): [add(sfx, q+i*.07, bell(m, .07)) for i, m in enumerate((81, 86, 90))]
t = tt(6); cr = sum(np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*r*t) > .55) for f, r in ((4300, 17), (4650, 21)))
for a, b, v in ((8.0, 9.6, .008), (12.6, 14, .008), (32, 37.5, .010)): d = b-a; n = int(d*SR); add(sfx, a, filt(cr[:n], 2500, 9000)*np.hanning(n), .3, v)
def step(v): t = tt(.13); return filt(noise(.13), 300, 3200)*np.exp(-t*40)*v
for i, q in enumerate(np.arange(3.7, 5.2, .25)): add(sfx, q, step(.10), -.1)
for a, b in ((42.9, 44), (44.9, 46.7)): [add(sfx, q, step(.13), -.3) for q in np.arange(a, b, .225)]
def creak(d, f): t = tt(d); p = np.cumsum(f*(1+.4*t/d)*(1+.12*np.sin(2*np.pi*8*t)))/SR; return filt(p % 1-.5, 250, 2400)*np.hanning(len(t))
for q in (5.5, 28.8, 47.25): add(sfx, q, creak(.4, 150), 0, .07)
for q in (8.1, 9.2): add(sfx, q, bell(98, .02, 1), .4)
add(sfx, 42.1, whoosh(1.7, 300, 2200), -.2, .22); add(sfx, 31.5, whoosh(3.2, 1200, 7000), .2, .07)
for i in range(26): add(sfx, 49.8+i*.085+rng.uniform(0, .04), bell(rng.choice([74, 78, 81, 86, 90, 93]), .028, 2), rng.uniform(-.7, .7))
add(sfx, 51.4, whoosh(2., 400, 6000), 0, .22)
hb = tt(.4); beat = np.sin(2*np.pi*(50*hb+.6*(1-np.exp(-hb*22))))*np.exp(-hb*10)
for q in (29.8, 30.8, 31.9, 33.2): add(sfx, q, beat, 0, .28*(1-(q-29.8)/5)); add(sfx, q+.22, beat, 0, .17*(1-(q-29.8)/5))   # degupan makin perlahan
for i, m in enumerate((74, 78, 81, 86, 90)): add(sfx, 56.4+i*.14, bell(m, .05), -.3+.15*i)
out = mus/np.abs(mus).max()*.85+sfx*.9
out *= (np.minimum(T/.05, 1)*(1-ss(58.8, 59.95, T)))[:, None]
save(sys.argv[1], out)
