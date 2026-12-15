#!/usr/bin/env python3
"""Asingkan SUARA MANUSIA daripada rakaman panjang (perakam suara / telefon).

Semua bunyi suara dikekalkan — percakapan, "emmm"/gumam, ketawa, batuk, berdehem, bisikan,
nyanyian, tangisan ... — manakala hingar (desis, dengung, enjin/kipas, hentakan, bunyi pintu,
muzik di luar segmen suara) dibuang dan bahagian tanpa suara dijadikan senyap.

  1. nyahkod -> 48 kHz mono float32
  2. MossFormer2_SE_48K (aras dinormalkan, tetingkap 19.5 s)          -> versi "bersih"
  3. pengesanan suara setiap 10 ms pada versi ASAL dan versi BERSIH:
     PANNs/AudioSet (8 kelas ucapan + 43 kelas vokal bukan perkataan) + Silero VAD
  4. segmen = histeresis (ambang tinggi untuk mula, rendah untuk sambung) + lapik + cantum.
     Pengawal suara palsu (model pembersih boleh "mencipta" suara daripada desis/enjin):
     - bunyi yang HANYA dikesan pada versi bersih diterima jika <= 8 s dari suara yang disahkan
       pada rakaman asal DAN PANNs pada versi bersih pasti (ucapan >= 0.30 / vokal lain >= 0.15)
     - segmen ditolak jika versi bersih langsung tiada tanda suara (cth. bunyi klik)
  5. get: luar segmen = senyap (fade lembut); dalam segmen = versi bersih
     (segmen yang hanya vokal bukan-perkataan dicampur 30 % isyarat asal supaya batuk/ketawa
     tidak "dimakan" oleh model pembersih - hanya jika latar belakang senyap dan tiada muzik/TV)
  6. EQ jalur suara (HPF 80 Hz, LPF 9 kHz) + aras setiap segmen: suara perlahan dikuatkan
     hingga +40 dB, diukur pada bingkai bersuara sahaja, dan dihadkan supaya hingar baki
     dalam segmen tidak melebihi -40 dBFS
  7. kenyaringan BS.1770 -16 LUFS, had puncak -2 dBFS, AAC 96 kbps
  8. senarai masa (txt + csv) dan versi "ringkas" (segmen suara sahaja, disambung); setiap segmen
     diuji lebar jalurnya pada rakaman asal (jalur terhad <= 4 kHz = mungkin dari pembesar suara
     telefon/TV atau dari jauh, bukan bercakap dekat perakam)
  9. --bisikan: fail khas bisikan - segmen dalam +-60 s dari bisikan (PANNs "Whispering"),
     diseragamkan penuh + pemampatan ke atas 8:1 supaya bisikan hampir sekuat suara biasa

guna:  python isolate_voice.py INPUT OUTDIR [--name NAMA] [--start auto|"YYYY-mm-dd HH:MM:SS"|none]
                              [--bisikan]
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt, sosfiltfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_models as vm  # noqa: E402

SR = vm.SR
FPS = 100  # kadar bingkai pengesanan (10 ms)

# ---- ambang pengesanan (kebarangkalian). Garis dasar di kawasan tanpa suara < 0.01.
SP_HI, SP_LO = 0.15, 0.06       # PANNs: ucapan (kelas 0-7)
NV_HI, NV_LO = 0.08, 0.04       # PANNs: vokal bukan perkataan (kelas 8-50: hmm, ketawa, batuk ...)
VAD_HI, VAD_LO = 0.50, 0.30     # Silero pada isyarat asal
VADE_HI = 0.70                  # Silero pada versi bersih (lebih ketat: model boleh cipta artifak)
PROX = 8.0                      # pengesanan versi bersih sahaja diterima jika <= 8 s dari suara yang
                                # disahkan pada rakaman ASAL (model pembersih boleh "mencipta" suara
                                # daripada desis yang dikuatkan; ini menghalang suara palsu)
SPE_MIN, NVE_MIN = 0.30, 0.15   # bukti minimum PANNs pada versi bersih bagi segmen yang tidak
                                # disahkan pada rakaman asal (halusinasi diukur: ucapan <= 0.37,
                                # tetapi hanya jauh dari suara sebenar; VAD sahaja tidak mencukupi)
LABEL_MIN = 0.15                # kebarangkalian minimum untuk dinamakan dalam laporan
PRE, POST, GAP, MIN_LEN = 0.30, 0.45, 0.80, 0.10  # saat
NONVERBAL_KEEP = 0.30           # campuran isyarat asal dalam segmen vokal bukan-perkataan ...
QUIET_DB = -50.0                # ... hanya jika latar belakang asal lebih senyap daripada ini
TARGET_DB, MAX_GAIN, MIN_GAIN = -16.0, 40.0, -12.0   # persentil-95 RMS 50 ms bingkai bersuara
FLOOR_MAX = -40.0               # had hingar baki (persentil-10) dalam segmen selepas gandaan
TARGET_LUFS, PEAK_DB = -16.0, -2.0
# ---- lebar jalur & pilihan --bisikan
BANDS = [(300, 1000), (1000, 2500), (2500, 4000), (4000, 5500), (5500, 8000)]  # Hz
WH_O, WH_E = 0.03, 0.05         # PANNs "Whispering" (asal, bersih): ambang menanda bisikan
WH_CTX = 60.0                   # segmen dalam +-60 s dari bisikan dimasukkan ke fail bisikan
WH_GAIN_MAX = 45.0              # had gandaan aras fail bisikan (tanpa had hingar baki)
UP_THR, UP_RATIO, UP_MAX = 2.0, 8.0, 30.0  # pemampatan ke atas: bahagian perlahan ditarik ke
                                # (p95 - 2 dB) dengan nisbah 8:1, maks +30 dB; hingar baki tidak
NARROW_LP = 4500                # LPF fail bisikan untuk segmen berjalur terhad (buang desis sahaja)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def hms(t, ms=False):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:04.1f}" if ms else f"{int(h):02d}:{int(m):02d}:{int(s):02d}"


# ----------------------------------------------------------------------------- I/O
def decode(path):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-map", "0:a:0", "-ac", "1",
           "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout,
                         np.float32).copy()


def encode(y, path, title):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
           "-i", "-", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
           "-metadata", f"title={title}", path]
    subprocess.run(cmd, input=y.astype(np.float32).tobytes(), check=True)


def cached(work, name, key, fn):
    """Simpan hasil langkah berat (MF2, pengesanan) supaya boleh disambung semula."""
    npz, meta = os.path.join(work, name + ".npz"), os.path.join(work, name + ".json")
    if os.path.isfile(npz) and os.path.isfile(meta) and json.load(open(meta)) == key:
        log(f"guna semula {name} (cache)")
        return dict(np.load(npz))
    out = fn()
    np.savez(npz, **out)
    json.dump(key, open(meta, "w"))
    return out


# ----------------------------------------------------------------------------- loudness
def loudness_lufs(y):
    """Kenyaringan bersepadu ITU-R BS.1770-4 (pemberat K, get -70 LUFS & -10 LU), 48 kHz."""
    # pemberat K: penapis rak (shelf) + RLB high-pass, pekali standard untuk 48 kHz
    sos = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285,
                     1.0, -1.69065929318241, 0.73248077421585],
                    [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]])
    k = sosfilt(sos, y.astype(np.float64))
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    n = 1 + (len(k) - blk) // hop if len(k) >= blk else 0
    if n <= 0:
        return -70.0
    c = np.concatenate([[0.0], np.cumsum(k * k)])
    ms = (c[np.arange(n) * hop + blk] - c[np.arange(n) * hop]) / blk
    lk = -0.691 + 10 * np.log10(ms + 1e-20)
    g = ms[lk > -70]
    if len(g) == 0:
        return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g = ms[(lk > -70) & (lk > rel)]
    return float(-0.691 + 10 * np.log10(g.mean()))


def peak_limit(y, ceiling_db, attack=0.005):
    """Penghad puncak luar talian (tiada lengah): gandaan <= ceiling/|y| di setiap sampel."""
    thr = 10 ** (ceiling_db / 20)
    need = np.minimum(1.0, thr / np.maximum(np.abs(y), 1e-12))
    w = max(1, int(attack * SR))
    g = minimum_filter1d(need, size=2 * w + 1)
    g = uniform_filter1d(g, size=w)  # licin; masih <= keperluan kerana tetingkap min 2x lebih lebar
    return (y * g).astype(np.float32)


def finalize(y):
    """Kenyaringan -> TARGET_LUFS + had puncak (penghad kurangkan kenyaringan -> ulang)."""
    lufs0 = lufs = loudness_lufs(y)
    for _ in range(4):
        y = peak_limit(y * np.float32(10 ** ((TARGET_LUFS - lufs) / 20)), PEAK_DB)
        lufs = loudness_lufs(y)
        if abs(lufs - TARGET_LUFS) < 0.3:
            break
    return y, lufs0, lufs


FR = int(0.05 * SR)  # bingkai aras 50 ms


def frame_db(sig):
    """RMS setiap 50 ms (dB)."""
    m = len(sig) // FR
    if m == 0:
        return np.array([20 * np.log10(np.sqrt(np.mean(sig.astype(np.float64) ** 2)) + 1e-9)])
    return 20 * np.log10(np.sqrt((sig[:m * FR].astype(np.float64).reshape(m, FR) ** 2).mean(1)) + 1e-9)


# ----------------------------------------------------------------------------- lebar jalur
def band_db(x):
    """Kuasa purata setiap jalur BANDS (dB), bingkai 10 ms, dilicinkan 50 ms."""
    nfft, hop = 1024, SR // FPS
    m = (len(x) - nfft) // hop + 1
    if m < 1:
        return np.zeros((0, len(BANDS)), np.float32)
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    sel = [(freqs >= lo) & (freqs < hi) for lo, hi in BANDS]
    out = np.empty((m, len(BANDS)), np.float32)
    for c0 in range(0, m, 2048):
        c1 = min(m, c0 + 2048)
        S = np.abs(np.fft.rfft(x[np.arange(nfft)[None, :] + hop * np.arange(c0, c1)[:, None]] * win, axis=1)) ** 2
        out[c0:c1] = np.stack([10 * np.log10(S[:, b].mean(1) + 1e-14) for b in sel], 1)
    return uniform_filter1d(out, 5, axis=0)


def narrowband(x, a, b):
    """Adakah bunyi segmen [a, b] pada rakaman ASAL terhad <= ~4 kHz?
    True  = tenaga jelas pada 2.5-4 kHz tetapi tiada di atas 5.5 kHz (ciri audio telefon / pembesar
            suara kecil / bunyi dari jauh atau di sebalik dinding);
    False = jalur penuh (biasa bagi suara dekat perakam);  None = tidak dapat dipastikan."""
    c0, c1 = max(0, int((a - 20) * SR)), min(len(x), int((b + 20) * SR))
    P = band_db(x[c0:c1])
    s0, s1 = int((a * SR - c0) * FPS // SR), int((b * SR - c0) * FPS // SR)
    if len(P) < 100 or s1 - s0 < 10:
        return None
    e = P[s0:s1] - np.percentile(P, 20, axis=0)        # lebihan atas lantai hingar setempat
    act = np.maximum(e[:, 1], e[:, 2]) > 6
    if act.sum() < 10:
        return None
    v = 10 * np.log10(np.mean(10 ** (e[act] / 10), 0))
    if v[2] < 5:
        return None
    return bool(v[4] <= 1.5 and v[2] - max(v[3], v[4]) >= 4)


# ----------------------------------------------------------------------------- bisikan
def peaking_sos(f0, gain_db, q):
    """Penapis puncak (RBJ) sebagai satu baris sos."""
    A, w = 10 ** (gain_db / 40), 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return np.r_[b / a[0], a / a[0]][None, :]


def upward_compress(seg, i0, voiced):
    """Naikkan bahagian perlahan (bisikan) ke arah aras suara terkuat segmen. Bingkai 30 ms / 10 ms;
    bingkai yang hampir dengan lantai hingar baki tidak dinaikkan (get 4-12 dB di atas lantai)."""
    hop, win = SR // FPS, 3 * SR // FPS
    n = len(seg)
    nf = max(1, (n - win) // hop + 1)
    idx = np.minimum(np.arange(win)[None, :] + hop * np.arange(nf)[:, None], n - 1)
    L = 10 * np.log10((seg[idx].astype(np.float64) ** 2).mean(1) + 1e-12)
    act = voiced[np.minimum((i0 + np.arange(nf) * hop + win // 2) * FPS // SR, len(voiced) - 1)]
    floor = np.percentile(L, 10)
    thr = np.percentile(L[act] if act.sum() >= 10 else L, 95) - UP_THR
    G = np.minimum(np.clip(thr - L, 0, None) * (1 - 1 / UP_RATIO), UP_MAX)
    G *= np.clip((L - floor - 4.0) / 8.0, 0, 1)
    G = uniform_filter1d(minimum_filter1d(G, 3), 6)   # turun cepat sebelum bunyi kuat, licin 60 ms
    g = np.interp(np.arange(n), np.arange(nf) * hop + win / 2, G)
    return (seg * 10 ** (g / 20)).astype(np.float32)


def fade_env(n):
    """Sampul get: naik 60 ms, turun 150 ms (kosinus)."""
    g = np.ones(n, np.float32)
    k_in, k_out = min(int(0.06 * SR), n // 2), min(int(0.15 * SR), n // 2)
    if k_in:
        g[:k_in] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k_in))
    if k_out:
        g[-k_out:] = np.minimum(g[-k_out:], 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k_out)))
    return g


def find_whispers(det):
    """Kejadian bisikan (PANNs Whispering) - dicantum jika jarak < 1 s, minimum 0.2 s."""
    k = vm.VOCAL_LABELS_MS.index("Bisikan")
    po, pe = det["sed_orig"], det["sed_enh"]
    n = min(len(po), len(pe))
    w = (po[:n, k] >= WH_O) | (pe[:n, k] >= WH_E)
    d = np.diff(np.r_[0, w.astype(np.int8), 0])
    ev = []
    for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        if ev and s - ev[-1][1] < FPS:
            ev[-1][1] = e
        else:
            ev.append([s, e])
    return [(s / FPS, e / FPS, float(po[s:e, k].max()), float(pe[s:e, k].max()))
            for s, e in ev if e - s >= 0.2 * FPS]


# ----------------------------------------------------------------------------- detection -> segments
def to_100hz(v, n):
    idx = np.minimum((np.arange(n) * 0.01 / 0.032).astype(int), len(v) - 1)
    return v[idx]


def find_segments(det, dur):
    po, pe = det["sed_orig"], det["sed_enh"]
    n = min(len(po), len(pe))
    po, pe = po[:n], pe[:n]
    vo, ve = to_100hz(det["vad_orig"], n), to_100hz(det["vad_enh"], n)
    ns = vm.N_SPEECH
    sp_o, sp_e = po[:, :ns].max(1), pe[:, :ns].max(1)
    nv_o, nv_e = po[:, ns:vm.N_VOCAL].max(1), pe[:, ns:vm.N_VOCAL].max(1)
    sp, nv = np.maximum(sp_o, sp_e), np.maximum(nv_o, nv_e)
    hi_o = (sp_o >= SP_HI) | (nv_o >= NV_HI) | (vo >= VAD_HI)     # bukti pada rakaman asal
    hi_e = (sp_e >= SP_HI) | (nv_e >= NV_HI) | (ve >= VADE_HI)    # bukti pada versi bersih
    lo = hi_o | hi_e | (sp >= SP_LO) | (nv >= NV_LO) | (np.maximum(vo, ve) >= VAD_LO)
    d = np.diff(np.r_[0, lo.astype(np.int8), 0])
    runs = [(s, e) for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0])
            if (hi_o[s:e].any() or hi_e[s:e].any()) and (e - s) / FPS >= MIN_LEN]
    confirmed = [(s, e) for s, e in runs if hi_o[s:e].any()]
    near = lambda s, e: any(max(s2 - e, s - e2, 0) <= PROX * FPS for s2, e2 in confirmed)
    runs = [(s, e, hi_o[s:e].any()) for s, e in runs if hi_o[s:e].any() or near(s, e)]
    segs = []  # [mula, tamat, disahkan_asal]
    for s, e, conf_o in runs:
        a, b = max(0.0, s / FPS - PRE), min(dur, e / FPS + POST)
        if segs and a - segs[-1][1] < GAP:
            segs[-1][1] = b
            segs[-1][2] = segs[-1][2] or conf_o
        else:
            segs.append([a, b, conf_o])

    both = np.maximum(po, pe)
    out, rejected = [], 0
    for a, b, conf_o in segs:
        f0, f1 = int(a * FPS), max(int(a * FPS) + 1, min(n, int(b * FPS)))
        # versi bersih (yang didengar) mesti ada tanda suara; segmen yang tidak disahkan pada
        # rakaman asal pula perlu PANNs yang pasti pada versi bersih (bukan VAD sahaja)
        has_e = sp_e[f0:f1].max() >= SP_LO or nv_e[f0:f1].max() >= NV_LO or ve[f0:f1].max() >= VAD_LO
        strong_e = sp_e[f0:f1].max() >= SPE_MIN or nv_e[f0:f1].max() >= NVE_MIN
        if not has_e or not (conf_o or strong_e):
            rejected += 1
            continue
        cls = both[f0:f1, :vm.N_VOCAL].max(0)
        ctx = both[f0:f1, vm.N_VOCAL:].max(0)
        s_max, n_max = float(sp[f0:f1].max()), float(nv[f0:f1].max())
        v_max = float(max(vo[f0:f1].max(), ve[f0:f1].max()))
        order = [i for i in np.argsort(cls)[::-1] if cls[i] >= LABEL_MIN]
        labels = []
        for i in order:
            lab = vm.VOCAL_LABELS_MS[i]
            if lab not in labels:
                labels.append(lab)
        if not labels:  # dikesan tetapi samar: namakan ikut kelas terkuat
            i = int(np.argmax(cls))
            labels = [vm.VOCAL_LABELS_MS[i] + " (samar)" if cls[i] >= min(SP_LO, NV_LO)
                      else "Percakapan (VAD)"]
        notes = []
        ctxd = {}
        for (_, name), p in zip(vm.CONTEXT, ctx):
            ctxd[name] = max(ctxd.get(name, 0.0), float(p))
        media = [k for k in ("Muzik", "TV", "Radio", "Telefon") if ctxd.get(k, 0) >= 0.25]
        if media:
            notes.append("ada " + "/".join(media) + " serentak - mungkin suara dari TV/telefon/radio")
        if ctxd.get("Kucing", 0) >= 0.25:
            notes.append("mungkin bunyi kucing")
        conf = ("tinggi" if (s_max >= 0.5 or n_max >= 0.3 or v_max >= 0.8) else
                "sederhana" if (s_max >= 0.25 or n_max >= 0.15 or v_max >= 0.5) else "rendah")
        if not conf_o:  # hanya kelihatan selepas pembersihan: turunkan satu tahap
            conf = {"tinggi": "sederhana", "sederhana": "rendah"}.get(conf, "rendah")
            notes.insert(0, "hanya jelas selepas dibersihkan")
        out.append(dict(start=a, end=b, speech=s_max, nonverbal=n_max, vad=v_max, orig=bool(conf_o),
                        labels=labels[:3], conf=conf, notes="; ".join(notes), media=bool(media),
                        nonverbal_only=(n_max > s_max and v_max < VAD_HI and s_max < SP_HI)))
    return out, lo, rejected


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("outdir")
    ap.add_argument("--name", help="nama asas fail output (lalai: nama fail input)")
    ap.add_argument("--start", default="auto",
                    help='jam mula rakaman: "auto" (dari nama fail RYYYYMMDD-HHMMSS), '
                         '"YYYY-mm-dd HH:MM:SS", atau "none"')
    ap.add_argument("--work", help="folder kerja/cache (lalai: OUTDIR/kerja)")
    ap.add_argument("--bisikan", action="store_true",
                    help="hasilkan juga NAMA_bisikan_dikuatkan.m4a + NAMA_senarai_bisikan.txt")
    a = ap.parse_args()

    base = a.name or re.sub(r"\s+", "_", os.path.splitext(os.path.basename(a.input))[0]).strip("_")
    work = a.work or os.path.join(a.outdir, "kerja")
    os.makedirs(work, exist_ok=True)
    start_clock = None
    if a.start == "auto":
        m = re.search(r"(\d{8})[-_](\d{6})", os.path.basename(a.input))
        if m:
            start_clock = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
    elif a.start != "none":
        start_clock = dt.datetime.strptime(a.start, "%Y-%m-%d %H:%M:%S")

    st = os.stat(a.input)
    key = {"input": os.path.abspath(a.input), "size": st.st_size, "mtime": int(st.st_mtime), "v": 1}

    log("nyahkod audio")
    x = decode(a.input)
    dur = len(x) / SR
    log(f"tempoh {hms(dur)} ({len(x)} sampel)")
    x_hp = sosfiltfilt(butter(2, 60, "highpass", fs=SR, output="sos"), x).astype(np.float32)

    def run_enh():
        log("MossFormer2_SE_48K: membersihkan suara (lebih kurang 0.3 x tempoh rakaman pada 4 teras)")
        return {"enh": vm.MossFormer2SE()(x_hp)}
    enh = cached(work, "enh", key, run_enh)["enh"]

    def run_det():
        log("PANNs: mengesan bunyi suara manusia (asal + bersih)")
        sed = vm.VocalSED()
        so, se = sed(x), sed(enh)
        log("Silero VAD (asal + bersih)")
        vad = vm.SpeechVAD()
        return {"sed_orig": so, "sed_enh": se, "vad_orig": vad(x), "vad_enh": vad(enh)}
    det = cached(work, "det", key, run_det)

    segs, voiced, rejected = find_segments(det, dur)
    tot = sum(s["end"] - s["start"] for s in segs)
    log(f"{len(segs)} segmen suara, jumlah {hms(tot)} ({rejected} calon ditolak sebagai suara palsu)")
    for s in segs:  # lebar jalur pada rakaman asal: petunjuk sumber suara
        s["narrow"] = narrowband(x, s["start"], s["end"])
        if s["narrow"]:
            s["notes"] = "; ".join(filter(None, [s["notes"], "jalur terhad <=4 kHz - mungkin dari "
                                                 "pembesar suara telefon/TV atau dari jauh"]))
    log(f"jalur terhad <= 4 kHz: {sum(1 for s in segs if s['narrow'])} segmen, "
        f"jalur penuh: {sum(1 for s in segs if s['narrow'] is False)} segmen")

    # ---- get + campuran + EQ
    eq = np.vstack([butter(2, 80, "highpass", fs=SR, output="sos"),
                    butter(4, 9000, "lowpass", fs=SR, output="sos")])
    clean = sosfiltfilt(eq, enh).astype(np.float32)
    raw = sosfiltfilt(eq, x_hp).astype(np.float32)
    y = np.zeros_like(clean)
    for s in segs:
        i0, i1 = int(s["start"] * SR), min(len(y), int(s["end"] * SR))
        seg = clean[i0:i1]
        if s["nonverbal_only"] and not s["media"]:
            # latar belakang asal sekitar segmen (persentil-20, +-5 s): campur hanya jika senyap
            bg = np.percentile(frame_db(raw[max(0, i0 - 5 * SR):min(len(raw), i1 + 5 * SR)]), 20)
            if bg < QUIET_DB:
                seg = seg + NONVERBAL_KEEP * (raw[i0:i1] - seg)
        g = fade_env(i1 - i0)
        # ---- aras: blok ~4 s, persentil-95 RMS 50 ms bingkai BERSUARA -> TARGET_DB, gandaan
        #      diinterpolasi linear. Persentil tinggi: bunyi pendek seperti "emmm" tidak membuat
        #      hingar dikuatkan berlebihan; bingkai bersuara sahaja: jeda dalam segmen panjang tidak
        #      dikuatkan seperti suara; FLOOR_MAX: segmen yang bising tidak menjadi hingar yang kuat.
        db = frame_db(seg)
        fc = (i0 + np.arange(len(db)) * FR + FR // 2) * FPS // SR
        act = voiced[np.minimum(fc, len(voiced) - 1)]
        gmax = max(MIN_GAIN, min(MAX_GAIN, FLOOR_MAX - np.percentile(db, 10)))
        lvl_seg = np.percentile(db[act] if act.sum() >= 4 else db, 95)
        nb = max(1, int(round(len(db) * FR / (4 * SR))))
        edges = np.linspace(0, len(db), nb + 1).astype(int)
        cen, gains = [], []
        for b0, b1 in zip(edges[:-1], edges[1:]):
            sel = act[b0:b1]
            lvl = np.percentile(db[b0:b1][sel], 95) if sel.sum() >= 6 else lvl_seg
            gains.append(np.clip(TARGET_DB - lvl, MIN_GAIN, gmax))
            cen.append((b0 + b1) / 2 * FR)
        gdb = np.interp(np.arange(len(seg)), cen, gains)
        s["gain_db"] = float(np.mean(gains))
        y[i0:i1] = seg * g * (10 ** (gdb / 20)).astype(np.float32)

    # ---- kenyaringan akhir + had puncak
    y, lufs0, lufs = finalize(y)
    log(f"kenyaringan {lufs0:.1f} -> {lufs:.1f} LUFS, puncak {20*np.log10(np.abs(y).max()+1e-12):.1f} dBFS")

    os.makedirs(a.outdir, exist_ok=True)
    f_full = os.path.join(a.outdir, f"{base}_suara_sahaja.m4a")
    f_short = os.path.join(a.outdir, f"{base}_suara_ringkas.m4a")
    f_txt = os.path.join(a.outdir, f"{base}_senarai_suara.txt")
    f_csv = os.path.join(a.outdir, f"{base}_senarai_suara.csv")
    log("tulis " + f_full)
    encode(y, f_full, "Suara sahaja (hingar dibuang)")

    # ---- versi ringkas: segmen disambung dengan jeda 0.8 s
    gap = np.zeros(int(0.8 * SR), np.float32)
    parts, pos = [], 0.0
    for s in segs:
        i0, i1 = int(s["start"] * SR), min(len(y), int(s["end"] * SR))
        s["short_start"] = pos
        parts += [y[i0:i1], gap]
        pos += (i1 - i0) / SR + len(gap) / SR
        s["short_end"] = pos - len(gap) / SR
    if parts:
        log("tulis " + f_short)
        encode(np.concatenate(parts), f_short, "Suara sahaja - ringkas (segmen suara disambung)")

    # ---- laporan
    rows = []
    for i, s in enumerate(segs, 1):
        clock = (start_clock + dt.timedelta(seconds=s["start"])).strftime("%H:%M:%S") if start_clock else ""
        rows.append({
            "no": i, "mula": hms(s["start"], True), "tamat": hms(s["end"], True),
            "tempoh_s": round(s["end"] - s["start"], 1), "jam_anggaran": clock,
            "mula_ringkas": hms(s["short_start"]), "jenis": ", ".join(s["labels"]),
            "keyakinan": s["conf"], "disahkan_asal": "ya" if s["orig"] else "tidak",
            "p_ucapan": round(s["speech"], 2),
            "p_vokal_lain": round(s["nonverbal"], 2), "p_vad": round(s["vad"], 2),
            "gandaan_db": round(s["gain_db"], 1),
            "jalur": {True: "terhad<=4kHz", False: "penuh", None: ""}[s["narrow"]],
            "catatan": s["notes"],
        })
    with open(f_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["no"])
        w.writeheader()
        w.writerows(rows)
    with open(f_txt, "w", encoding="utf-8") as f:
        f.write("SENARAI BUNYI SUARA MANUSIA YANG DIKESAN\n")
        f.write(f"Fail asal  : {os.path.basename(a.input)}  (tempoh {hms(dur)})\n")
        if start_clock:
            f.write(f"Mula rakam : {start_clock:%Y-%m-%d %H:%M:%S} (dari nama fail - anggaran)\n")
        f.write(f"Segmen     : {len(segs)}, jumlah {hms(tot)} suara daripada {hms(dur)}\n\n")
        f.write("Masa 'mula/tamat' ikut rakaman asal dan fail *_suara_sahaja.m4a (garis masa sama).\n")
        f.write("Lajur 'ringkas' = kedudukan dalam fail *_suara_ringkas.m4a.\n\n")
        hdr = f"{'No':>3}  {'Mula':>10} - {'Tamat':<10} {'Tempoh':>7}  {'Jam':8}  {'Ringkas':8}  {'Keyakinan':9}  Jenis bunyi / catatan\n"
        f.write(hdr + "-" * (len(hdr) + 30) + "\n")
        for r in rows:
            note = f"  [{r['catatan']}]" if r["catatan"] else ""
            f.write(f"{r['no']:>3}  {r['mula']:>10} - {r['tamat']:<10} {r['tempoh_s']:>6.1f}s  "
                    f"{r['jam_anggaran']:8}  {r['mula_ringkas']:8}  {r['keyakinan']:9}  {r['jenis']}{note}\n")
        f.write("\nKeyakinan: tinggi = pengesan sangat pasti ada suara manusia; sederhana = mungkin;\n"
                "rendah = lemah/samar - sila dengar sendiri. Pengesan tidak boleh membezakan suara orang\n"
                "di lokasi dengan suara dari TV/telefon/radio; lihat lajur catatan.\n"
                "Label 'Suara lelaki/perempuan/kanak-kanak' hanya anggaran lemah pengesan (dinamakan\n"
                f"apabila kebarangkalian >= {LABEL_MIN}); ia tidak cukup untuk menentukan jantina penutur.\n")
    done = [f_full, f_short, f_txt, f_csv]
    if a.bisikan:
        done += whisper_outputs(os.path.join(a.outdir, base), segs, voiced, det, enh, start_clock, a.input)
    log("siap: " + ", ".join(os.path.basename(p) for p in done))


def whisper_outputs(path_base, segs, voiced, det, enh, start_clock, src):
    """Fail bisikan: segmen dalam +-WH_CTX s dari bisikan, aras penuh + pemampatan ke atas."""
    ev = []
    for t0, t1, p_o, p_e in find_whispers(det):
        k = next((i for i, s in enumerate(segs) if t0 < s["end"] and t1 > s["start"]), None)
        if k is not None:  # hanya bisikan dalam segmen yang diterima
            ev.append((t0, t1, p_o, p_e, k))
    if not ev:
        log("tiada bisikan dikesan - fail bisikan tidak dihasilkan")
        return []
    win = []  # tetingkap +-WH_CTX sekitar bisikan, dicantum jika jaraknya < WH_CTX
    for t0, t1, *_ in ev:
        if win and t0 - WH_CTX - win[-1][1] < WH_CTX:
            win[-1][1] = t1 + WH_CTX
        else:
            win.append([t0 - WH_CTX, t1 + WH_CTX])
    sel = [i for i, s in enumerate(segs) if any(s["end"] > w0 and s["start"] < w1 for w0, w1 in win)]
    rng, r0 = [], sel[0]   # julat nombor segmen, cth. "2-48" atau "2-18, 30-48"
    for i, j in zip(sel, sel[1:] + [None]):
        if j != i + 1:
            rng.append(f"{r0 + 1}" if r0 == i else f"{r0 + 1}-{i + 1}")
            r0 = j
    hp = butter(2, 150, "highpass", fs=SR, output="sos")
    lp = butter(6, NARROW_LP, "lowpass", fs=SR, output="sos")
    pk = peaking_sos(2500, 4.0, 0.7)   # jalur kejelasan bisikan
    gap = np.zeros(int(0.8 * SR), np.float32)
    parts, pos, where = [], 0.0, {}
    for i in sel:
        s = segs[i]
        i0, i1 = int(s["start"] * SR), min(len(enh), int(s["end"] * SR))
        eq = np.vstack([hp, pk] + ([lp] if s["narrow"] else []))
        seg = sosfiltfilt(eq, enh[i0:i1].astype(np.float64)).astype(np.float32)
        db = frame_db(seg)  # aras penuh: persentil-95 bingkai bersuara -> TARGET_DB (tanpa FLOOR_MAX)
        act = voiced[np.minimum((i0 + np.arange(len(db)) * FR + FR // 2) * FPS // SR, len(voiced) - 1)]
        lvl = np.percentile(db[act] if act.sum() >= 4 else db, 95)
        seg = seg * np.float32(10 ** (np.clip(TARGET_DB - lvl, MIN_GAIN, WH_GAIN_MAX) / 20))
        seg = upward_compress(seg, i0, voiced) * fade_env(len(seg))
        where[i] = pos
        parts += [seg, gap]
        pos += (len(seg) + len(gap)) / SR
    z, _, lufs = finalize(np.concatenate(parts))
    f_wav, f_txt = path_base + "_bisikan_dikuatkan.m4a", path_base + "_senarai_bisikan.txt"
    log(f"tulis {f_wav} ({len(sel)} segmen, {hms(len(z) / SR)}, {lufs:.1f} LUFS)")
    encode(z, f_wav, "Bisikan dikuatkan")
    with open(f_txt, "w", encoding="utf-8") as f:
        f.write("SENARAI BISIKAN YANG DIKESAN\n")
        f.write(f"Fail asal  : {os.path.basename(src)}\n")
        f.write(f"Bisikan    : {len(ev)} kejadian, {hms(ev[0][0])} - {hms(ev[-1][1])}\n")
        f.write(f"Fail audio : {os.path.basename(f_wav)} = {len(sel)} segmen suara dalam +-{WH_CTX:.0f} s dari\n"
                f"             bisikan (segmen {', '.join(rng)} dalam senarai suara), disambung dengan\n"
                "             jeda 0.8 s; setiap segmen diseragamkan dan bahagian perlahan dinaikkan.\n\n")
        hdr = f"{'No':>3}  {'Mula':>10} - {'Tamat':<10} {'Tempoh':>6}  {'Jam':8}  {'Dlm fail':8}  {'Segmen':>6}  p(asal/bersih)  Catatan segmen\n"
        f.write(hdr + "-" * (len(hdr) + 20) + "\n")
        for j, (t0, t1, p_o, p_e, k) in enumerate(ev, 1):
            s = segs[k]
            clock = (start_clock + dt.timedelta(seconds=t0)).strftime("%H:%M:%S") if start_clock else ""
            f.write(f"{j:>3}  {hms(t0, True):>10} - {hms(t1, True):<10} {t1 - t0:5.1f}s  {clock:8}  "
                    f"{hms(where[k] + max(0.0, t0 - s['start'])):8}  {k + 1:>6}  {p_o:4.2f} / {p_e:4.2f}     "
                    f"{s['notes']}\n")
        f.write("\nBisikan dikesan oleh PANNs (kelas AudioSet 'Whispering'); kebarangkalian rendah adalah biasa\n"
                "bagi bisikan. Pengesan TIDAK dapat mengenal pasti siapa yang berbisik atau jantinanya (bisikan\n"
                "tiada nada suara). Bahagian perlahan dikuatkan - hingar dalam segmen turut menjadi lebih jelas.\n"
                "Dengar sendiri sebelum membuat kesimpulan.\n")
    return [f_wav, f_txt]


if __name__ == "__main__":
    main()
