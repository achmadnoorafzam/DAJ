"""Pilih take terbaik bagi setiap dialog, jajar perkataan (untuk sari kata) dan bina timeline.json.
guna: python voice/pick.py <folder-take> <folder-seed> <folder-output> <model-whisper>
Skor: ketepatan sebutan (WER/CER Whisper) > kualiti audio (DNSMOS) > keserupaan suara watak (resemblyzer)."""
import glob, json, os, re, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, librosa, jiwer
from faster_whisper import WhisperModel
from speechmos import dnsmos
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{here}/script.json")); takes, seeds, out, wm = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().replace("-", " "))).strip()
cache = f"{out}/scores.json"; C = json.load(open(cache)) if os.path.exists(cache) else {}
W = None; ENC = None; SEED = {}
def enc(y16):
    global ENC
    if ENC is None:
        from resemblyzer import VoiceEncoder; ENC = VoiceEncoder("cpu", verbose=False)
    return ENC.embed_utterance(y16)
for L in S["lines"]:
    for f in sorted(glob.glob(f"{takes}/{L['id']}_*.wav")):
        k = os.path.basename(f)[:-4]
        if k in C: continue
        if W is None: W = WhisperModel(wm, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", 4)))
        y, sr = sf.read(f); y16 = librosa.resample(y, orig_sr=sr, target_sr=16000).astype(np.float32); y16 = y16 / max(1e-6, np.abs(y16).max()) * .95
        pad = np.concatenate([np.zeros(4800, np.float32), y16, np.zeros(8000, np.float32)])
        seg, _ = W.transcribe(pad, language="ms", beam_size=5, word_timestamps=True, condition_on_previous_text=False, initial_prompt=None); ws = [dict(w=w.word.strip(), s=round(w.start - .3, 3), e=round(w.end - .3, 3)) for s in seg for w in s.words]; txt = " ".join(w["w"] for w in ws)
        ref = norm(L["text"]); mos = dnsmos.run(y16 if len(y16) > 16000 * 1.2 else np.tile(y16, 4), 16000); who = L["who"]
        if who not in SEED: s, r = sf.read(f"{seeds}/{S['voices'][who]['seed']}.wav"); SEED[who] = enc(librosa.resample(s, orig_sr=r, target_sr=16000).astype(np.float32))
        sim = float(np.dot(enc(np.tile(y16, 3) if len(y16) < 16000 * 1.6 else y16), SEED[who])); f0, _, _ = librosa.pyin(y16, fmin=60, fmax=600, sr=16000, frame_length=1024); f0 = f0[~np.isnan(f0)]
        C[k] = dict(wer=round(jiwer.wer(ref, norm(txt) or "-"), 3), cer=round(jiwer.cer(ref.replace(" ", ""), norm(txt).replace(" ", "") or "-"), 3), mos=round(float(mos["ovrl_mos"]), 2), sig=round(float(mos["sig_mos"]), 2), sim=round(sim, 3), dur=round(len(y) / sr, 2), f0=round(float(np.median(f0))) if len(f0) else 0, f0sd=round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 1) if len(f0) else 0, words=ws, txt=txt)
        c = C[k]; print(f"{k} {c['dur']:5.2f}s cer {c['cer']:.2f} mos {c['mos']:.2f}/{c['sig']:.2f} sim {c['sim']:.2f} f0 {c['f0']}±{c['f0sd']} | {txt[:90]}", flush=True); json.dump(C, open(cache, "w"), ensure_ascii=False)
# ---- choose (choice.json: {"L09": "L09_p0*1.08"} = paksa take ini, tempo 1.08)
FORCE = json.load(open(f"{here}/choice.json")) if os.path.exists(f"{here}/choice.json") else {}
score = lambda c: -6 * c["cer"] - 1.2 * c["wer"] + .55 * c["mos"] + .35 * c["sig"] + 2.2 * c["sim"] + .05 * min(c["f0sd"], 5)
TL = {}
def tempo(y, sr, sp):  # change pace, keep pitch
    import subprocess; r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={sp}:formant=preserved:pitchq=quality:transients=smooth", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True); return np.frombuffer(r.stdout, np.float32).astype(float).copy()
for L in S["lines"]:
    ks = [k for k in C if k.startswith(L["id"] + "_")]
    if not ks: continue
    b = FORCE.get(L["id"]) or max(ks, key=lambda k: score(C[k])); b, _, sp = b.partition("*"); sp = float(sp or 1); c = C[b]; y, sr = sf.read(f"{takes}/{b}.wav")
    # trim to speech, keep breaths
    hop = sr // 200; r = librosa.feature.rms(y=y, frame_length=hop * 4, hop_length=hop)[0]; on = np.where(r > max(r.max() * .035, 1e-4))[0]; a = max(0, on[0] * hop - int(.03 * sr)); z = min(len(y), on[-1] * hop + int(.12 * sr)); y = y[a:z]; off = a / sr; dur = len(y) / sr
    if sp != 1: y = tempo(y, sr, sp); dur = len(y) / sr
    fi, fo = int(.008 * sr), int(.05 * sr); y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo); sf.write(f"{out}/{L['id']}.wav", y, sr)
    # map whisper words onto the script words (dynamic time order)
    toks = L["text"].split(); hyp = [(w["w"], (w["s"] - off) / sp, (w["e"] - off) / sp) for w in c["words"]]; n, m = len(toks), len(hyp); cost = np.full((n + 1, m + 1), 1e9); cost[0, 0] = 0; back = {}
    dist = lambda a, b: jiwer.cer(norm(a).replace(" ", "") or "-", norm(b).replace(" ", "") or "-")
    for i in range(n + 1):
        for j in range(m + 1):
            for di, dj, pen in ((1, 1, None), (1, 0, .9), (0, 1, .9)):
                if i >= di and j >= dj and (di or dj):
                    p = pen if pen is not None else min(1.5, dist(toks[i - 1], hyp[j - 1][0])) ; v = cost[i - di, j - dj] + p
                    if v < cost[i, j]: cost[i, j] = v; back[i, j] = (di, dj)
    i, j, mp = n, m, {}
    while i or j:
        di, dj = back[i, j]
        if di and dj: mp[i - 1] = hyp[j - 1]
        i -= di; j -= dj
    T = [[mp[i][1], mp[i][2]] if i in mp else None for i in range(n)]
    for i in range(n):  # fill words Whisper merged
        if T[i] is None:
            p = next((T[q][1] for q in range(i - 1, -1, -1) if T[q]), 0.0); q = next((T[q][0] for q in range(i + 1, n) if T[q]), dur); T[i] = [p, max(p + .08, min(q, p + .4))]
    for i in range(n): T[i][0] = float(np.clip(T[i][0], 0, dur - .05)); T[i][1] = float(np.clip(T[i][1], T[i][0] + .05, dur))
    T[0][0] = min(T[0][0], .05)
    for i in range(1, n): T[i][0] = max(T[i][0], T[i - 1][0] + .05)
    # loudness envelope at 60 Hz for lip-sync
    yb = librosa.effects.preemphasis(y, coef=.6); h = sr // 60; e = np.array([np.sqrt(np.mean(yb[max(0, q * h - h // 2):q * h + h] ** 2) + 1e-12) for q in range(int(len(y) / h) + 1)]); e = e / (np.percentile(e, 93) + 1e-9); e = np.clip((e - .1) / .9, 0, 1.15) ** .75; e = np.convolve(np.pad(e, 1, mode="edge"), [.2, .6, .2], mode="valid")
    TL[L["id"]] = dict(take=b, tempo=sp, dur=round(dur, 3), words=[dict(w=toks[i], s=round(T[i][0], 3), e=round(T[i][1], 3)) for i in range(n)], env=[round(float(np.clip(v, 0, 1)), 3) for v in e])
json.dump(TL, open(f"{here}/timeline.json", "w"), ensure_ascii=False); tot = sum(v["dur"] for v in TL.values()); print(f"lines {len(TL)}/{len(S['lines'])}  speech {tot:.1f}s"); print(" ".join(f"{v['take']}/{v['dur']:.1f}" for v in TL.values()))
