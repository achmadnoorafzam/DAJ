"""Adunan akhir: dialog + muzik + kesan + suasana -> satu WAV (-14 LUFS, puncak sebenar <= -1.5 dBTP).
guna: python audio/mix.py work/cues.json work/stems <folder-suara> work/mix.wav [folder-take (gumam pasar)]"""
import json, os, sys, time
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import lfilter, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sfx as F
SR = 48000; cue = json.load(open(sys.argv[1])); stems, vdir, out = sys.argv[2:5]; takes = sys.argv[5] if len(sys.argv) > 5 else None; NN = F.N(cue["dur"]); db = lambda x: 10 ** (x / 20); t_ = time.time()
SH = {s["id"]: s for s in cue["shots"]}; ids = list(SH); a = lambda i: SH[i]["t0"]; z = lambda i: SH[i]["t1"]
# ---- measuring (ITU-R BS.1770)
def kw(x): y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def lufs(x, gate=True):
    x = x if x.ndim == 2 else np.stack([x, x], 1) * .7071; p = (kw(x) ** 2).sum(1); w = N4 = int(.4 * SR); h = N4 // 4
    if len(p) < w: return -.691 + 10 * np.log10(p.mean() + 1e-12)
    c = np.concatenate([[0], np.cumsum(p)]); m = (c[w:] - c[:-w])[::h] / w; l = -.691 + 10 * np.log10(m + 1e-12)
    if not gate: return l
    m = m[l > -70]; 
    if not len(m): return -70.
    r = -.691 + 10 * np.log10(m.mean()) - 10; q = m[-.691 + 10 * np.log10(m) > r]; return float(-.691 + 10 * np.log10(q.mean()))
def curve(pts, n=NN): t, v = zip(*sorted(pts)); return np.interp(np.arange(0, n, 48) / SR, t, v)  # 1 kHz control rate
def up(c, n=NN): return np.interp(np.arange(n), np.arange(len(c)) * 48, c).astype(np.float32)
def smooth(x, at, rl):  # one-pole attack / release on a 1 kHz control signal
    y = np.empty_like(x); v = x[0]; ka, kr = np.exp(-1 / (at * 1000)), np.exp(-1 / (rl * 1000))
    for i, q in enumerate(x): v = q + (v - q) * (ka if q > v else kr); y[i] = v
    return y
def comp(x, th, ratio, att=.008, rel=.12):
    p = np.sqrt(uniform_filter1d((x ** 2) if x.ndim == 1 else (x ** 2).mean(1), int(.012 * SR))[::48] + 1e-12); e = smooth(20 * np.log10(p), att, rel); g = -np.maximum(0, e - th) * (1 - 1 / ratio); g = up(db(g), len(x)); return x * (g if x.ndim == 1 else g[:, None])
def shelf(x, f, g, kind="low"): b = F.lp(x, f, 1) if kind == "low" else F.hp(x, f, 1); return x + b * (db(g) - 1)
def bell(x, a_, b_, g): return x + F.bp(x, a_, b_, 1) * (db(g) - 1)
# ---- dialogue
FEM = {"narr", "aisyah", "alya", "aisyahOld", "aisyah_old"}; LV = dict(L05=1, L06=-1, L12=0, L17=-2.5, L21=-.5, L22=-1, L23=-1.5, L31=3.5, L01=.5, L28=0, L29=1, L30=.5)
SP = {"storm": (.55, .13), "stormDim": (.55, .06), "stormIn": (.42, .12), "hush": (.6, .13), "tender": (.6, .13), "market": (.35, .09), "marketDark": (.4, .1), "dusk": (.5, .10), "kitchen": (.4, .1), "home": (.42, .1), "morning": (.42, .09)}; bed_at = lambda t: next((b["bed"] for b in cue["beds"] if b["t0"] <= t < b["t1"]), "")
vox = np.zeros((NN + SR * 3, 2), np.float32)
def line(l):
    y, sr = sf.read(f"{vdir}/{l['id']}.wav"); y = y if y.ndim == 1 else y[:, 0]; y = y if sr == SR else resample_poly(y, SR, sr); w = l["who"]; nar = w == "narr"
    y = F.hp(y, 95 if w in FEM else 62, 2); y = bell(y, 240, 480, -2.0); y = bell(y, 2600, 5200, 2.2); y = shelf(y, 9000, 1.5, "high")
    if w == "haris": y = shelf(y, 150, 2.5)
    y *= db(-20 - lufs(y)); y = comp(y, -24, 2.6); y = comp(y, -12, 4, .002, .06); y *= db(-16 + LV.get(l["id"], 0) - lufs(y)); rt, wet = (1.3, .055) if nar else SP.get(bed_at(l["at"] + .05), (.5, .1)); s = F.st(y, 0) * .7071 * 1.0; r = F.rev(np.concatenate([s, np.zeros((F.N(1.2), 2))]), F.ir(rt, .018 if nar else .011, .45, 21)); return l, s, r * wet * 3.2
with ThreadPoolExecutor(4) as ex:
    for l, s, r in ex.map(line, cue["lines"]):
        i = F.N(l["at"]); vox[i:i + len(s)] += s[:len(vox) - i]; vox[i:i + len(r)] += r[:max(0, len(vox) - i)]
vox = vox[:NN]; act = np.zeros(NN // 48 + 1); [act.__setitem__(slice(max(0, int(l["at"] * 1000) - 90), int((l["at"] + l["dur"]) * 1000) + 60), 1) for l in cue["lines"]]; duck = smooth(act[:len(curve([(0, 0), (1, 0)]))], .07, .42)
print(f"dialog {time.time() - t_:.0f}s", flush=True)
# ---- music: stem balance, hall, per-section target loudness, ducking (deeper in the speech band)
BAL = dict(piano=(0, 0, .26), guitar=(-1, -.22, .2), bass=(-2, 0, .05), cello=(0, .22, .3), pizz=(-2, .2, .3), harp=(-2, -.35, .35), timp=(-2, 0, .3), pad=(-4, 0, .3), strings=(0, -.1, .34), choir=(-3, 0, .45), flute=(-3, .15, .42), clar=(-2, -.12, .3), cel=(-6, .3, .45), box=(-1, .1, .45), vibes=(-7, .28, .35), trem=(-2, 0, .3), horn=(-2, .2, .4), violin=(-3, -.2, .42))
def stem(k):
    f = f"{stems}/{k}.wav"
    if not os.path.exists(f): return None
    y, sr = sf.read(f, dtype="float32"); y = y[:NN + SR * 2]; y = np.concatenate([y, np.zeros((max(0, NN + SR * 2 - len(y)), 2), np.float32)]); g, pan, wet = BAL[k]; y = F.hp(y, 40 if k in ("bass", "timp", "cello", "piano") else 110, 1) * db(g); y = y * np.array([np.sqrt(1 - pan), np.sqrt(1 + pan)]); return y.astype(np.float32), (y * wet).astype(np.float32)
with ThreadPoolExecutor(4) as ex: got = [g for g in ex.map(stem, BAL) if g]
dry = sum(g[0] for g in got); snd = sum(g[1] for g in got); mus = (dry + F.rev(F.hp(snd, 200, 1), F.ir(2.3, .026, .5, 7))[:len(dry)] * 1.1)[:NN].astype(np.float32); del got, dry, snd
SEC = [("s1a", "s1b", -20), ("s1c", "s1d", -20.5), ("title", "title", -15.5), ("s2a", "s2e", -19), ("s2f", "s2f", -21.5), ("s3a", "s3c", -17.5), ("s4a", "s4h", -18.5), ("s4i", "s4j", -18.5), ("s5a", "s5c", -19), ("s5d", "s5d", -24), ("s5e", "s5g", -18), ("s5h", "s5h", -23.5), ("s6a", "s6a", -17.5), ("s6b", "s6e", -14.4), ("s6f", "s6f", -19), ("s6g", "s6g", -15), ("s6h", "s6k", -21), ("s6l", "s7b", -17), ("s7c", "s7c", -18.5), ("s8a", "s8b", -19), ("s8c", "s8c", -22), ("s9a", "s9e", -18.5), ("s10a", "s10c", -16.5), ("s10d", "s10d", -16)]
pts = []
for x, y, tg in SEC: q = mus[F.N(a(x)):F.N(z(y))]; g = float(np.clip(tg - lufs(q), -30, 30)); pts += [(a(x) + .12, g), (z(y) - .12, g)]; print(f"{x}-{y}:{g:+.1f}", end=" ")
print(); ride = curve(pts); dk = [(s["t"], s["d"], s["g"]) for s in cue["sfx"] if s["n"] == "duck"]; dip = np.zeros(len(ride)); [dip.__setitem__(slice(int(t * 1000), int((t + d) * 1000)), g) for t, d, g in dk]; dip = smooth(dip, .05, .5)
mid = F.bp(mus, 900, 4800, 1); mus = mus - mid; d = duck[:len(ride)]; mus = mus * up(db(ride - 5.5 * d - 9 * dip))[:, None] + mid * up(db(ride - 9.5 * d - 9 * dip))[:, None]; del mid
print(f"muzik {time.time() - t_:.0f}s", flush=True)
# ---- beds: long layers, one gain curve per bed
LAY = {"storm": dict(rain=1, wind=.8), "stormDim": dict(rainLo=.8, wind=.5), "stormIn": dict(tin=.8, rainLo=.45, wind=.35), "title": dict(rainLo=.5, wind=.35), "dusk": dict(cri=1.4, wind=.3, birdsLo=1.5), "night": dict(cri=2.3, frog=2.0, wind=.2), "site": dict(hum=.9, wind=.8, birdsLo=.8), "kitchen": dict(bab=.75, cri=.6), "market": dict(bab=1.25, wind=.1, birdsLo=.5), "marketDark": dict(babLo=.9, hum=.6), "hush": dict(rainLo=.85, wind=.2, rain=.18), "tender": dict(rain=.34, rainLo=.45), "home": dict(cri=1.5, tin=.16, frog=.8), "mansion": dict(hum=.8, rainLo=.5), "morning": dict(wind=.12, birdsLo=1.6), "finale": dict(cri=1.4, wind=.3, frog=.8)}
GEN = dict(rain=F.rain, tin=lambda d: F.rain(d, 1), wind=F.wind, cri=F.crickets, frog=F.frogs, bab=lambda d: F.babble(d, takes), hum=F.hum, birdsLo=lambda d: F.birds(d)[:F.N(d)] * .22)
amt = {}
for b in cue["beds"]:
    for k, g in LAY[b["bed"]].items(): amt.setdefault(k, []).append((b["t0"], b["t1"], g))
def layer(k):
    c = np.zeros(NN // 48 + 1); [c.__setitem__(slice(int(x * 1000), int(y * 1000) + 1), g) for x, y, g in amt[k]]; c = uniform_filter1d(c, 260, mode="nearest")[:len(ride)]; on = np.where(c > 0)[0]; i, j = on[0] * 48, min(NN, on[-1] * 48 + 48); base = k.replace("Lo", "") if k != "birdsLo" else k; F.rng = np.random.default_rng(sum(map(ord, base))); y = GEN[base]((j - i) / SR + .05)[:j - i]; y = F.lp(y, 620, 1) * 1.5 if k.endswith("Lo") and k != "birdsLo" else y; full = np.zeros((NN, 2), np.float32); full[i:i + len(y)] = y; return full * up(c)[:, None]
bed = np.zeros((NN, 2), np.float32)
for k in amt: bed += layer(k) # sequential: the generator is shared
mid = F.bp(bed, 900, 6000, 1); bed = bed - mid; bed = bed * up(db(-3 * d))[:, None] + mid * up(db(-7 * d))[:, None]; bed *= db(-24 - lufs(bed[F.N(a("s6c")):F.N(z("s6e"))]))
print(f"suasana {time.time() - t_:.0f}s", flush=True)
# ---- one-shots
G = dict(thunder=-1, carIdle=-15, heartbeat=-7, titleHit=-3, kapcai=1.5, kapcaiOff=0, runKid=-1, hug=-6, growlSmall=-7, growl=-5.5, gulp=-6, hammer=-6, stepHeavy=-2, scrub=-9, plates=-8, hop=-7, sparkle=-7, carArrive=-5, sting=-6, stepLeather=-6, glint=-7, cash=-4, whoosh=-6, lowHit=-4, clockFast=-3, runWet=-7, paper=-3.5, rustle=-3, swell=-10, pant=-13, musicPeak=-9, slip=-11, bodySplash=-4, sob=-20, umbrella=-7, clockSlow=-6.5, cutlery=-10, birds=-8.5, laugh=-4.5)
fx = np.zeros((NN + SR * 8, 2), np.float32); F.rng = np.random.default_rng(77)
for s in cue["sfx"]:
    if s["n"] == "duck": continue
    if s["n"] == "laugh":
        m = F.Mix(2.1)  # three synthetic laughs: (take, skip, start, gain, pan)
        for k, cut, at, g, pan in [("X1_0", .20, 0, 1.0, -.35), ("X3_1", .33, .05, .75, .0), ("X2_1", 1.52, .16, .55, .35)]:
            f = f"{takes}/{k}.wav"
            if takes and os.path.exists(f): q, _ = sf.read(f); q = F.norm(F.hp(q[F.N(cut):], 110, 1)); q[:240] *= np.linspace(0, 1, 240); m.add(at, q, g, pan)
        y = m.x * np.interp(F.T(2.1), [0, 1.15, 2.05], [1, .85, 0])[:len(m.x), None]
    else: y = F.FX[s["n"]](**{k: v for k, v in dict(d=s.get("d"), k=s.get("k"), o=s.get("o")).items() if v is not None})
    i = F.N(s["t"]); fx[i:i + len(y)] += (y * db(G[s["n"]]) * s["g"])[:len(fx) - i]
r = F.rev(F.hp(fx, 260, 1), F.ir(1.1, .02, .45, 13))[:len(fx)] * .16; fx = (fx + r)[:NN].astype(np.float32); f2 = fx * up(db(-2.5 * d))[:, None]
print(f"kesan {time.time() - t_:.0f}s", flush=True)
# ---- master
bus = dict(vox=vox, mus=mus, bed=bed, fx=f2); mix = sum(bus.values()); mix = F.hp(mix, 28, 2); fade = np.interp(np.arange(NN) / SR, [0, .01, cue["dur"] - .55, cue["dur"] - .02], [0, 1, 1, 0]).astype(np.float32); mix *= fade[:, None]
def limit(x, ceil):
    for win, c in ((.06, ceil * db(1.2)), (.004, ceil)):
        pk = np.maximum(*[np.abs(resample_poly(x[:, q], 4, 1))[:len(x) * 4].reshape(-1, 4).max(1) for q in (0, 1)]); g = np.minimum(1, c / (pk + 1e-9)); L = int(win * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * L + 1), 2 * L + 1); x = x * g[:, None]
    return x
mix = comp(mix, -15, 1.7, .02, .25)
for _ in range(3): mix = limit(mix * db(-14 - lufs(mix)), db(-1.9))
tp = max(np.abs(resample_poly(mix[:, q], 4, 1)).max() for q in (0, 1)); os.makedirs(os.path.dirname(out) or ".", exist_ok=True); sf.write(out, mix, SR, subtype="PCM_24"); print(f"JADI {out}: {len(mix) / SR:.2f}s {lufs(mix):.2f} LUFS, puncak {20 * np.log10(tp):.2f} dBTP, {time.time() - t_:.0f}s")
# ---- report: loudness of every bus per shot, so balance can be judged by numbers
m = lambda x, i: (lambda q: -.691 + 10 * np.log10((kw(q) ** 2).sum(1).mean() + 1e-9))(x[F.N(a(i)):F.N(z(i))]); print("shot   " + " ".join(f"{k:>6}" for k in [*bus, "mix"]))
for i in ids: print(f"{i:6} " + " ".join(f"{m(x, i):6.1f}" for x in [*bus.values(), mix]))
if os.environ.get("BUS"): [sf.write(f"{os.path.dirname(out)}/bus_{k}.wav", v, SR, subtype="PCM_16") for k, v in bus.items()]
