"""Original piano + ambience, synthesised with numpy. usage: audio.py out.wav"""
import numpy as np, sys, wave
SR=44100; T=60; n=SR*T; rng=np.random.default_rng(3); t=np.arange(n)/SR; L=np.zeros(n+SR*8); R=L.copy()
def note(m, at, dur, v, pan=0):
    f=440*2**((m-69)/12); k=np.arange(int(SR*(dur+1.6)))/SR; y=np.zeros_like(k)
    for h in range(1,9):
        fh=f*h*(1+.0004*h*h)
        if fh>9000: break
        for d in (-.35,.35): y+=np.sin(2*np.pi*(fh+d*.5)*k+h)*np.exp(-k*(.55+.42*h*(f/260)**.5))/h**1.75
    y*=np.minimum(1,k/.006)*np.minimum(1,np.maximum(0,(dur+1.6-k)/1.5)); y*=v*.16; i=int(at*SR); e=min(len(L),i+len(y))
    L[i:e]+=y[:e-i]*(1-pan); R[i:e]+=y[:e-i]*(1+pan)
B=60/64  # beat; one bar = 4 beats = 3.75 s, 16 bars = 60 s
ch=[(45,'Am'),(41,'F'),(48,'C'),(43,'G')]; tri={'Am':(57,60,64),'F':(53,57,60),'C':(55,60,64),'G':(55,59,62),'Dm':(53,57,62),'E':(56,59,64)}
prog=[(45,'Am'),(41,'F'),(48,'C'),(43,'G'),(45,'Am'),(41,'F'),(38,'Dm'),(40,'E'),(45,'Am'),(41,'F'),(38,'Dm'),(40,'E'),(41,'F'),(43,'G'),(48,'C'),(48,'C')]
mel=[[(0,76,2),(2,74,1),(3,72,1)],[(0,72,3),(3,69,1)],[(0,67,2),(2,72,1),(3,76,1)],[(0,74,4)],
     [(0,76,2),(2,81,1),(3,79,1)],[(0,77,2),(2,76,1),(3,72,1)],[(0,74,2),(2,77,2)],[(0,76,1.5),(1.5,71,2.5)],
     [(0,72,4)],[(1,69,3)],[(0,74,3),(3,72,1)],[(0,71,4)],[(0,69,2),(2,72,2)],[(0,74,2),(2,79,2)],[(0,76,3),(3,74,1)],[(0,72,4)]]
for b,(bass,c) in enumerate(prog):
    s=b*4*B; soft=.72 if b in (8,9,10,11) else 1; a=tri[c]
    note(bass,s,3.7,.75*soft,-.25)
    pat=[a[0],a[1],a[2],a[1]]*2 if b<15 else [a[0],a[1],a[2],a[2]+8]
    for i,m in enumerate(pat): note(m,s+(i+.0)*B/2+rng.normal(0,.008)+(.0 if b<15 else i*.15),1.4,(.36 if i else .28)*soft*rng.uniform(.85,1.1),-.12)
    for at,m,d in mel[b]: note(m,s+at*B+rng.normal(0,.01),d*B,.85*soft*rng.uniform(.92,1.05),.15)
# strings pad
for b,(bass,c) in enumerate(prog):
    i=int(b*4*B*SR); k=np.arange(int(SR*5))/SR; env=np.clip(k/1.6,0,1)*np.clip((5-k)/1.3,0,1); g=.010+.012*(b>=12)+.006*(4<=b<8)
    for m in tri[c]:
        f=440*2**((m-69)/12)
        for q,d in ((L,.997),(R,1.003)): q[i:i+len(k)]+=g*env*sum(np.sin(2*np.pi*f*d*h*k+.6*np.sin(2*np.pi*4.7*k)*.3)/h**1.6 for h in (1,2,3,4))
# reverb: decaying noise convolution
N=len(L); F=2*N
def verb(x, seed):
    r=np.random.default_rng(seed); k=np.arange(int(SR*2.8))/SR; ir=r.normal(size=len(k))*np.exp(-k*2.3)*np.clip(k/.02,0,1); ir=np.convolve(ir,np.ones(6)/6,'same'); ir/=np.sqrt((ir**2).sum())
    return np.fft.irfft(np.fft.rfft(x,F)*np.fft.rfft(ir,F),F)[:N]
L,R=L+.38*verb(L,1),R+.38*verb(R,2); L,R=L[:n],R[:n]
def band(seed,lo,hi):
    X=np.fft.rfft(np.random.default_rng(seed).normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=1/(1+(f/hi)**4)*(f/lo)**2/(1+(f/lo)**2); y=np.fft.irfft(X,n); return y/y.std()
def gate(a,b,fi,fo): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
g=gate(31.2,41.2,1.0,1.6)*.030
L+=g*band(5,500,7000); R+=g*band(6,500,7000)
th=np.exp(-np.maximum(0,t-37.75)*.95)*np.clip((t-37.6)/.15,0,1)*.13; b=band(8,30,110); L+=th*b; R+=th*b      # thunder after the flash
wd=(.006+.004*np.sin(t*.7))*(gate(0,31.5,2,1.5)+gate(40.5,60,2,2)); L+=wd*band(9,150,700); R+=wd*band(10,150,700)
for s0,s1 in ((15,23.5),(24,30)):                 # morning birds
    at=s0+.6
    while at<s1:
        base=rng.uniform(2600,3900); p=rng.uniform(.2,.8)
        for c in range(rng.integers(2,5)):
            k=np.arange(int(SR*.09))/SR; y=.013*np.sin(2*np.pi*(base*k+rng.uniform(2000,6000)*k*k))*np.hanning(len(k)); i=int((at+c*.13)*SR); L[i:i+len(k)]+=y*p; R[i:i+len(k)]+=y*(1-p)
        at+=rng.uniform(1.0,2.2)
for a in np.arange(52,59,.9):                     # crickets
    for c in range(4):
        k=np.arange(int(SR*.04))/SR; y=.005*np.sin(2*np.pi*4300*k)*np.hanning(len(k)); i=int((a+c*.06)*SR); L[i:i+len(k)]+=y; R[i:i+len(k)]+=y*.6
x=np.stack([L,R],1)*gate(0,60,.05,2.2)[:,None]; x*=.80/np.abs(x).max(); x=np.tanh(x*1.25)/np.tanh(1.25)*.89
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
