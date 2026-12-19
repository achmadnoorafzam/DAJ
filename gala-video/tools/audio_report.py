import subprocess, sys, re
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
wav, out = sys.argv[1], sys.argv[2]
marks = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", wav, "-af", "ebur128=framelog=verbose", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
t, M, S = [], [], []
for line in r.splitlines():
    m = re.search(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*([-\d.]+)\s+S:\s*([-\d.]+)", line)
    if m:
        t.append(float(m.group(1))); M.append(float(m.group(2))); S.append(float(m.group(3)))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
fig, ax = plt.subplots(2, 1, figsize=(16, 7), sharex=True)
ax[0].plot(t, M, lw=0.6, label="momentary"); ax[0].plot(t, S, lw=1.5, label="short-term")
ax[0].set_ylim(-45, -5); ax[0].legend(); ax[0].grid(alpha=.3); ax[0].set_ylabel("LUFS")
ax[1].specgram(x, NFFT=2048, Fs=16000, noverlap=1024, cmap="magma", vmin=-120, vmax=-20)
ax[1].set_ylabel("Hz")
for a in ax:
    for mk in marks: a.axvline(mk, color="cyan", lw=0.6, alpha=0.7)
plt.tight_layout(); plt.savefig(out, dpi=70)
