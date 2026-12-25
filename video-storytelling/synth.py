"""Alat sintesis bunyi (NumPy sahaja): piano, gesek, petik, loceng, penapis, gema."""
import wave, numpy as np
SR = 48000; rng = np.random.default_rng(5)
hz = lambda m: 440*2**((m-69)/12)
tt = lambda d: np.arange(int(d*SR))/SR
noise = lambda d: rng.standard_normal(int(d*SR))
def ss(a, b, t): k = np.clip((t-a)/(b-a), 0, 1); return k*k*(3-2*k)
def env(t, d, a, r): return np.minimum(t/a, 1)*np.minimum(np.maximum(d-t, 0)/r, 1)
def filt(x, lo, hi):
    n = 2**int(np.ceil(np.log2(len(x)))); f = np.fft.rfftfreq(n, 1/SR)
    H = 1/np.sqrt(1+(f/hi)**6)*(1/np.sqrt(1+(lo/np.maximum(f, 1e-3))**6) if lo else 1)
    return np.fft.irfft(np.fft.rfft(x, n)*H, n)[:len(x)]
def add(buf, t0, x, pan=0., g=1.):
    i = int(t0*SR)
    if i < 0 or i >= len(buf): return
    x = x[:len(buf)-i]; buf[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2); buf[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)
def piano(m, d=2.8, v=1.):
    t = tt(d); f = hz(m); x = 0
    for k in range(1, 9):
        fk = f*k*np.sqrt(1+.0004*k*k)
        if fk < 9000: x = x+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.9+.55*k)*(f/262)**.35)*(.4+.18*min(v, 1))**(k-1)
    return x*env(t, d, .005, .2)*v*.5
def pluck(m, d=2.2, v=1.):  # gitar nilon
    t = tt(d); f = hz(m); x = sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.6+1.5*k))*abs(np.sin(k*.62))/k for k in range(1, 12) if f*k < 9000)
    return x*env(t, d, .003, .2)*v*.85
def strings(m, d, v=1., br=5, a=.6):
    t = tt(d); x = 0
    for det in (-.07, 0, .08):
        ph = 2*np.pi*hz(m+det)*t+.28*np.sin(2*np.pi*5.1*t+det*40)*np.minimum(t/1.1, 1)
        for k in range(1, br+1): x = x+np.sin(k*ph+k*det*9)/k**1.6
    return x*env(t, d, a, min(.8, d*.4))*v*.16
def bell(m, v=1., d=3.): t = tt(d); return sum(np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*(1.6+r))*a for r, a in ((1, 1), (2.76, .4), (5.4, .15)))*np.minimum(t/.003, 1)*v
def whoosh(d, lo, hi): return filt(noise(d), lo, hi)*np.hanning(int(d*SR))
def reverb(buf, wet=.42, dec=2.3, d=2.8):
    n = int(d*SR); t = np.arange(n)/SR; N = len(buf); L = 2**int(np.ceil(np.log2(N+n)))
    for c in (0, 1):
        ir = filt(rng.standard_normal(n), 180, 5200)*np.exp(-t*dec); ir /= np.sqrt((ir**2).sum())
        buf[:, c] += np.fft.irfft(np.fft.rfft(buf[:, c], L)*np.fft.rfft(ir, L), L)[:N]*wet
def save(path, out):
    out = np.tanh(out*1.1); out /= np.abs(out).max()/.9
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
