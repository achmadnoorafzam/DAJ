#!/usr/bin/env python3
"""Muzik + kesan bunyi asli (NumPy sahaja, tiada sampel/lagu berhak cipta).  python3 audio.py keluar.wav"""
import sys, wave, numpy as np
SR, DUR, BAR = 48000, 59.5, 3.5
N = int(SR*DUR); T = np.arange(N)/SR; rng = np.random.default_rng(7)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))
hz = lambda m: 440*2**((m-69)/12)
def ss(a, b, t): k = np.clip((t-a)/(b-a), 0, 1); return k*k*(3-2*k)
def add(buf, t0, x, pan=0., g=1.):
    i = int(t0*SR)
    if i >= N: return
    x = x[:N-i]; buf[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2); buf[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)
def filt(x, lo, hi):
    n = 2**int(np.ceil(np.log2(len(x)))); f = np.fft.rfftfreq(n, 1/SR)
    H = 1/np.sqrt(1+(f/hi)**6) * (1/np.sqrt(1+(lo/np.maximum(f, 1e-3))**6) if lo else 1)
    return np.fft.irfft(np.fft.rfft(x, n)*H, n)[:len(x)]
noise = lambda d: rng.standard_normal(int(d*SR))
def piano(m, d=3.2, v=1.):
    t = np.arange(int(d*SR))/SR; f = hz(m); x = 0
    for k in range(1, 9):
        fk = f*k*np.sqrt(1+.0004*k*k)
        if fk < 9000: x = x+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.9+.55*k)*(f/262)**.35)*(.55**(k-1))*(1 if k < 4 else v)
    x = x*np.minimum(t/.004, 1)*np.minimum((d-t)/.15, 1)
    return x*v*.5
def strings(m, d, v=1., bright=5):
    t = np.arange(int(d*SR))/SR; x = 0
    for det in (-.07, .0, .08):
        ph = 2*np.pi*hz(m+det)*t + .10*np.sin(2*np.pi*5.1*t+det*40)*np.minimum(t/1.2, 1)*3
        for k in range(1, bright+1): x = x+np.sin(k*ph+k*det*9)/k**1.6
    return x*np.minimum(t/.7, 1)*np.minimum((d-t)/.8, 1)*v*.16
# ---- akord ikut bar (3.5 s): malam -> ribut -> cahaya ----
Dm, Bb, F, C, Gm, A = [50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64], [43, 55, 58, 62], [45, 52, 57, 61]
prog = [Dm, Bb, F, C, Dm, Gm, Bb, A, Dm, Bb, F, C, F, C, Dm, Bb, F]
lvl = [.5, .5, .55, .6, .45, .45, .6, .95, .5, .65, .8, .95, 1.1, 1.0, .9, .8, .7]
for b, (ch, v) in enumerate(zip(prog, lvl)):
    t0 = b*BAR; tense = b in (4, 5, 6); last = b == 16
    for m in ch[1:]: add(mus, t0, strings(m, BAR+.8, v*(.8 if b < 9 else 1.1)), (m % 5-2)*.18)
    add(mus, t0, strings(ch[0]-(12 if ch[0] > 45 else 0), BAR+.6, v*1.3, 3))
    if b >= 9: [add(mus, t0, strings(m+12, BAR+.8, v*.55, 4), .3) for m in ch[2:]]
    if last: [add(mus, t0+i*.16, piano(m, 3.4, .7), 0) for i, m in enumerate([41, 53, 57, 60, 65, 69])]; continue
    arp = [ch[0], ch[1], ch[2], ch[3], ch[2]+12, ch[3], ch[2], ch[1]]
    step = BAR/8
    for i, m in enumerate(arp):
        if tense and i % 2: continue
        add(mus, t0+i*step+rng.uniform(0, .012), piano(m+(0 if tense else 12 if b >= 9 else 0), 2.8, (.42 if i else .6)*(.7+.4*v)), -.2+.05*i)
# melodi
mel = [(0, 74, 1.2), (1.75, 77, .9), (2.62, 76, .9), (3.5, 74, 1), (5.25, 70, 1), (7, 72, 1), (8.75, 69, .9), (10.5, 67, 1), (12.25, 64, .8),
       (21, 70, .8), (22.75, 74, .8), (24.5, 73, 1), (28, 69, .8), (29.75, 74, .9), (31.5, 77, 1.1), (33.25, 74, .8), (35, 72, 1), (35.9, 74, 1), (36.75, 77, 1.1), (38.5, 79, 1.1), (40.25, 76, 1),
       (42, 81, 1.3), (43.75, 77, 1), (44.6, 79, 1), (45.5, 76, 1.1), (47.25, 72, 1), (49, 74, 1.1), (50.75, 77, 1), (51.6, 76, .9), (52.5, 74, 1.1), (54.2, 72, 1), (56, 77, 1.1)]
for t, m, v in mel:
    add(mus, t, piano(m, 3.4, v*.62), .15)
    if t >= 35: add(mus, t, strings(m, 1.9, v*.8, 6), -.1)
# degup jantung semasa tali terlepas; dram lembut menuju kemuncak
def thump(f=52, d=.5): t = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22*2))*np.exp(-t*9)*np.minimum(t/.003, 1)
for t in np.arange(20.4, 28, .875): add(mus, t, thump(), 0, .55); add(mus, t+.2, thump(46), 0, .35)
for t in np.arange(35, 42, .875): add(mus, t, thump(60, .7), 0, .3+.35*(t-35)/7)
sw = filt(noise(3), 1500, 9000)*np.linspace(0, 1, 3*SR)**3; add(mus, 39, sw, 0, .16)
# gema (konvolusi)
n = int(2.8*SR); t = np.arange(n)/SR
for c in (0, 1):
    ir = filt(rng.standard_normal(n), 180, 5200)*np.exp(-t*2.3); ir /= np.sqrt((ir**2).sum())
    L = 2**int(np.ceil(np.log2(N+n))); wet = np.fft.irfft(np.fft.rfft(mus[:, c], L)*np.fft.rfft(ir, L), L)[:N]; mus[:, c] += wet*.42
# ---- kesan bunyi ----
st = .2*(ss(4.5, 6, T)+ss(6.5, 8, T)+ss(8.5, 10, T)+ss(10.5, 12, T))+.35*ss(24, 25.5, T); st = np.minimum(st, 1)*(1-ss(42, 45, T))
under = ss(27.8, 28.6, T)*(1-ss(33.6, 34.5, T))   # kamera bawah air: bunyi ribut diredam
for c in (0, 1):
    w = filt(noise(DUR), 60, 700); sea = w*(.5+.5*np.sin(2*np.pi*T/5.3+c*.6)**2)*(.05+.10*st)
    rain = filt(noise(DUR), 900, 9000)*.075*st; wind = filt(noise(DUR), 180, 620)*(.5+.5*np.sin(2*np.pi*T/3.7+c))*.10*st**2
    sfx[:, c] += sea+(rain+wind)*(1-.88*under)+filt(noise(DUR), 30, 180)*.12*under
def thunder(v):
    d = 3.2; t = np.arange(int(d*SR))/SR; x = filt(noise(d), 25, 230)*np.exp(-t*1.5)*(1+.7*np.sin(2*np.pi*3.1*t)*np.exp(-t)); return (x*1.3+filt(noise(d), 300, 3500)*np.exp(-t*12)*.5)*np.minimum(t/.01, 1)*v
for t, v, p in [(5.6, .22, -.5), (7.6, .28, 0), (9.6, .32, .5), (11.6, .36, -.4), (25.1, .7, .3), (25.65, .6, 0), (28.25, .2, 0)]: add(sfx, t, thunder(v), p)
def splash(v): t = np.arange(int(1.3*SR))/SR; return (filt(noise(1.3), 350, 6000)*np.exp(-t*4.5)+filt(noise(1.3), 60, 400)*np.exp(-t*7)*1.4)*np.minimum(t/.008, 1)*v
add(sfx, 1.2, splash(.34), .5); add(sfx, 39.35, splash(.28), .4); add(sfx, .4, filt(noise(.4), 400, 2500)*np.hanning(int(.4*SR)), .2, .09)
def blip(f): t = np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*(f*t+f*3.5*t*t))*np.hanning(len(t))
for t in np.arange(1.5, 39, .11):
    if rng.random() < (.75 if t < 4 or 28 < t < 35 else .12): add(sfx, t, blip(rng.uniform(350, 950)), rng.uniform(-.4, .4), .045)
e = np.sin(2*np.pi*46*T+2*np.sin(2*np.pi*23*T))*ss(11.8, 13.4, T)*(1-ss(23.5, 25.5, T))*(1-.6*ss(13.8, 14.3, T)*(1-ss(22.4, 22.9, T))); sfx += np.stack([e*1.2, e*.7], 1)*.05
def creak(d=.5, f=170): t = np.arange(int(d*SR))/SR; p = np.cumsum(f*(1+.5*t/d)*(1+.15*np.sin(2*np.pi*9*t)))/SR; return filt((p % 1-.5), 250, 2600)*np.hanning(len(t))
for t in list(np.arange(5, 25, 2.3))+[25.5, 25.7, 26.5, 27]+list(np.arange(35, 39.3, .6)): add(sfx, t, creak(.45, rng.uniform(120, 200)), .25, .09)
add(sfx, 25.5, filt(noise(.9), 700, 4000)*np.hanning(int(.9*SR)), .2, .2)       # tali meluncur
for a in (34.0, 34.35, 34.7): add(sfx, a-.1, creak(.18, 220), .1, .16)
for a in (5.0, 9.0): add(sfx, a, creak(.3, 260), .2, .12)
add(sfx, 31.3, creak(.6, 110), -.4, .25)
def bell(m, d=3): t = np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*(1.6+r))*a for r, a in ((1, 1), (2.76, .4), (5.4, .15)))
for i, m in enumerate([77, 81, 84, 89]): add(sfx, 31.6+i*.09, bell(m), -.3+.2*i, .07)
for i, m in enumerate([77, 81, 84, 88, 89, 93, 96]): add(sfx, 42.2+i*.08, bell(m), -.4+.13*i, .07)
for i, m in enumerate([84, 89]): add(sfx, 47.1+i*.15, bell(m), -.5, .05)
for t in np.arange(47, 58, 2.1): # burung pagi
    for k in range(3): tt = np.arange(int(.1*SR))/SR; add(sfx, t+k*.16+rng.uniform(0, .05), np.sin(2*np.pi*(2900*tt+rng.uniform(2, 6)*1e3*tt*tt))*np.hanning(len(tt)), .5, .02)
out = mus/np.abs(mus).max()*.72*(1-.25*under[:, None]) + sfx
out *= (np.minimum(T/.05, 1)*(1-ss(57.8, 59.45, T)))[:, None]
out = np.tanh(out*1.1); out /= np.abs(out).max()/.9
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
