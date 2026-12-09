#!/usr/bin/env python3
"""Peringkat A: potong, stabilkan, ubah tempo dan gred warna setiap syot dalam garis masa.

usage: shots.py CONFIG.json SRC.mp4 WORKDIR [shot_id ...]

Bagi setiap syot:
  1. vid.stab dua laluan (pilihan) pada julat sumber (60 fps)
  2. peta masa output 30 fps -> masa sumber (laju tetap atau ramp laju); jika kedudukan
     jatuh di antara dua frame sumber, kedua-duanya diadun (tiada sentakan semasa ramp)
  3. gred (float32): dedahan adaptif per-frame (keluk sama seperti video-pipeline/tonemap.py),
     kontras S lembut, ketepuan terpilih (dinding hijau neon diredakan, kulit dilindungi), sedikit hangat
  4. zum perlahan "push-in" (pilihan) dengan interpolasi bikubik
  5. simpan perantaraan 720x1280 yuv444p10le (x264 hampir tanpa-rugi) + metadata handle (.json)
"""
import json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgops  # noqa: E402

cfg_path, src, work = sys.argv[1], sys.argv[2], sys.argv[3]
only = set(sys.argv[4:])
cfg = json.load(open(cfg_path))
FPS = cfg["fps"]
BEAT = 60.0 / cfg["bpm"]
FPB = int(round(BEAT * FPS))                 # frame per rentak (18)
HANDLE = cfg.get("handle_frames", 9)
GR = cfg["grade"]
CUTS = sorted(cfg.get("scene_cuts", []))
os.makedirs(f"{work}/shots", exist_ok=True)

# ---------- maklumat sumber ----------
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height,r_frame_rate:format=duration", "-of", "json", src],
                               capture_output=True, text=True, check=True).stdout)
SW, SH = pr["streams"][0]["width"], pr["streams"][0]["height"]
num, den = map(int, pr["streams"][0]["r_frame_rate"].split("/"))
SFPS = num / den
SDUR = float(pr["format"]["duration"])

# ---------- statistik kecerahan sumber (untuk dedahan adaptif) ----------
luma_json = f"{work}/luma_src.json"
if not os.path.exists(luma_json):
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "..", "video-pipeline", "luma_stats.py"), src, luma_json],
                   check=True)
rows = json.load(open(luma_json))
lt = np.array([r["t"] for r in rows], dtype=np.float64)
lm = np.array([r["p50"] for r in rows], dtype=np.float64)
order = np.argsort(lt)
lt, lm = lt[order], lm[order]
lm = np.clip((lm - 16.0) * 255.0 / 219.0, 4.0, 255.0)    # sumber julat TV -> luma julat penuh 0..255


def smooth_log_median(t_q, lo, hi):
    """Median luma yang dilicinkan pada masa sumber t_q, hanya dalam babak yang sama [lo, hi]
    (median bergerak 0.5 s, kemudian Gaussian 0.35 s dalam domain log)."""
    sel = (lt >= lo) & (lt <= hi)
    ts, ms = lt[sel], np.log(lm[sel])
    med = np.array([np.median(ms[np.abs(ts - t) <= 0.25]) for t in ts])
    sig = 0.35
    out = np.empty_like(t_q)
    for i, t in enumerate(t_q):
        m = np.abs(ts - t) < 3 * sig
        if not m.any():
            m = np.abs(ts - t) == np.abs(ts - t).min()
        w = np.exp(-0.5 * ((ts[m] - t) / sig) ** 2)
        out[i] = np.exp(np.sum(w * med[m]) / np.sum(w))
    return out


X0 = 0.12


def curve(x, G):
    """R(x) = Gx / (1 + (G-1)x) dengan 'toe' supaya hitam kekal hitam (sama seperti tonemap.py)."""
    R = G * x / (1.0 + (G - 1.0) * x)
    u = np.clip(x / X0, 0.0, 1.0)
    return x + (R - x) * (u * u * (3.0 - 2.0 * u))


def gain_for(med):
    """Gandaan G supaya curve(median) == sasaran; G=1 jika sudah cukup terang."""
    x = med / 255.0
    tgt = GR["target_median"] / 255.0
    lo, hi = np.ones_like(x), np.full_like(x, 8.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        below = curve(x, mid) < tgt
        lo = np.where(below, mid, lo)
        hi = np.where(below, hi, mid)
    G = np.clip((lo + hi) / 2, 1.0, GR["gmax"])
    return np.where(x >= tgt, 1.0, G)


# ---------- gred ----------
LW = np.array([0.2126, 0.7152, 0.0722], np.float32)


def band(h, centre, width):
    """Tetingkap kosinus pada sudut rona (darjah)."""
    d = np.abs((h - centre + 180.0) % 360.0 - 180.0)
    return np.where(d < width, 0.5 + 0.5 * np.cos(np.pi * d / width), 0.0).astype(np.float32)


def grade(rgb, G):
    Y = rgb @ LW
    Y2 = curve(Y, np.float32(G)) if G > 1.001 else Y
    c = np.float32(GR["contrast"])
    Y3 = Y2 + c * Y2 * (1 - Y2) * (2 * Y2 - 1)
    Y3 = np.clip(Y3, 0.0, 1.0)
    C = rgb - Y[..., None]
    k = (np.maximum(Y3, 1e-4) / np.maximum(Y, 1e-4)) ** np.float32(GR["chroma_exp"])
    k = np.minimum(k, 3.0)
    # rona daripada (Cb, Cr): kulit ~125 darjah, hijau ~ -139, biru/sian ~ -40..-80
    cb = C[..., 2] / 1.8556
    cr = C[..., 0] / 1.5748
    hue = np.degrees(np.arctan2(cr, cb))
    sat = np.float32(GR["saturation"])
    s = sat * (1.0 - (1.0 - GR["green_sat"]) * band(hue, -139.0, 45.0)
               - (1.0 - GR["cyan_sat"]) * band(hue, -60.0, 40.0))
    out = Y3[..., None] + C * (k * s)[..., None]
    w = np.float32(GR["warmth"])
    out[..., 0] *= 1 + w
    out[..., 2] *= 1 - w
    return np.clip(out, 0.0, 1.0)


# ---------- peta masa ----------
def timemap(shot):
    T = shot["beats"] * BEAT
    sp = shot.get("speed", 1.0)
    if isinstance(sp, (int, float)):
        kt, kv = np.array([0.0, T]), np.array([float(sp), float(sp)])
    else:
        kt = np.array([b * BEAT for b, _ in sp])
        kv = np.array([float(v) for _, v in sp])

    def src_offset(t_out):          # kamiran laju dari 0 hingga t_out (saat)
        t_out = np.asarray(t_out, dtype=np.float64)
        lo, hi = min(0.0, t_out.min()) - 0.1, max(T, t_out.max()) + 0.1
        g = np.arange(lo, hi, 1.0 / 2400.0)
        v = np.interp(g, kt, kv)
        cum = np.concatenate([[0.0], np.cumsum((v[1:] + v[:-1]) * 0.5 * np.diff(g))])
        return np.interp(t_out, g, cum) - np.interp(0.0, g, cum)
    return src_offset


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def process(shot):
    sid = shot["id"]
    n = shot["beats"] * FPB
    src_in = round(shot["src_in"] * SFPS) / SFPS            # jajarkan ke grid frame sumber
    off = timemap(shot)
    src_out = src_in + float(off(np.array([n / FPS]))[0])
    # had handle: jangan melintasi potongan babak atau hujung fail
    lo_lim = max([c for c in CUTS if c <= src_in + 1e-6] + [0.0]) + 0.5 / SFPS
    hi_lim = min([c for c in CUTS if c >= src_out - 1e-6] + [SDUR]) - 1.5 / SFPS
    for c in CUTS:
        if src_in + 1e-6 < c < src_out - 1e-6:
            print(f"AMARAN {sid}: syot melintasi potongan babak pada {c}s", file=sys.stderr)
    pre = post = HANDLE
    while pre > 0 and src_in + off(np.array([-pre / FPS]))[0] < lo_lim:
        pre -= 1
    while post > 0 and src_in + off(np.array([(n + post - 1) / FPS]))[0] > hi_lim:
        post -= 1
    taus = np.arange(-pre, n + post)
    t_src = src_in + off(taus / FPS)
    pos = t_src * SFPS                                        # kedudukan frame sumber (pecahan)
    pos = np.where(np.abs(pos - np.round(pos)) < 0.02, np.round(pos), pos)
    k_first = int(math.floor(pos.min()))
    k_last = int(math.ceil(pos.max()))
    nsrc = k_last - k_first + 1
    ss = max(0.0, (k_first - 0.5) / SFPS)
    # dedahan per-frame output
    G = gain_for(smooth_log_median(t_src, lo_lim, hi_lim))
    if len(G) > 5:
        kern = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)
        kern /= kern.sum()
        G = np.convolve(np.pad(G, 6, mode="edge"), kern, mode="valid")
    print(f"{sid}: src {src_in:.3f}->{src_out:.3f}s  frame output {n} (+{pre} sebelum, +{post} selepas)  "
          f"G min/maks {G.min():.2f}/{G.max():.2f}", file=sys.stderr)

    seek = ["-ss", f"{ss:.6f}", "-i", src, "-frames:v", str(nsrc), "-fps_mode", "passthrough"]
    # cap masa dinormalkan ke CFR sempurna: elak cap masa berlanggar selepas 'seek' pecahan
    norm = f"setpts=N/({SFPS:.6f}*TB)"
    vf = [norm]
    if shot.get("stabilize"):
        trf = f"{work}/shots/{sid}.trf"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", *seek, "-vf",
             f"{norm},vidstabdetect=shakiness=6:accuracy=15:stepsize=6:mincontrast=0.2:result={trf}",
             "-f", "null", "-"])
        smooth = shot.get("smoothing", 24)
        vf.append(f"vidstabtransform=input={trf}:smoothing={smooth}:optzoom=1:zoomspeed=0.2:"
                  f"interpol=bicubic:crop=black")
    vf.append("zscale=matrixin=709:rangein=limited:range=full,format=rgb48le")
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", *seek, "-vf", ",".join(vf),
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    out_path = f"{work}/shots/{sid}.mkv"
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le",
                            "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-", "-vf",
                            "zscale=rangein=full:range=limited:matrix=709:transferin=709:transfer=709:"
                            "primariesin=709:primaries=709:dither=error_diffusion,format=yuv444p10le",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "6", "-g", "30",
                            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", out_path], stdin=subprocess.PIPE)
    fbytes = SW * SH * 6
    cache = {}
    next_k = k_first

    def frame(k):
        nonlocal next_k
        k = min(max(k, k_first), k_last)
        while next_k <= k:
            buf = dec.stdout.read(fbytes)
            if len(buf) < fbytes:           # hujung strim: guna frame terakhir yang ada
                if next_k - 1 not in cache:
                    sys.exit(f"{sid}: penyahkod tidak mengeluarkan frame (semak fail sumber / FFmpeg)")
                cache[next_k] = cache[next_k - 1]
            else:
                cache[next_k] = np.frombuffer(buf, "<u2").reshape(SH, SW, 3).astype(np.float32) / 65535.0
            for old in [j for j in cache if j < next_k - 2]:
                del cache[old]
            next_k += 1
        return cache[k]

    push = shot.get("push")
    for i, (p, g) in enumerate(zip(pos, G)):
        k0 = int(math.floor(p))
        w = p - k0
        img = frame(k0) if w < 1e-3 else frame(k0) * (1 - w) + frame(k0 + 1) * w
        img = grade(img, float(g))
        if push:
            # zum linear (laju malar) sepanjang syot; handle diteruskan pada kadar yang sama
            u = (i - pre) / max(n - 1, 1)
            z = max(1.0, push[0] + (push[1] - push[0]) * u)
            if z > 1.0005:
                img = imgops.zoom(img, z)
        enc.stdin.write(np.clip(np.rint(img * 65535.0), 0, 65535).astype("<u2").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit(f"{sid}: pengekodan gagal (ffmpeg kod {enc.returncode})")
    dec.stdout.close()
    dec.wait()
    meta = dict(id=sid, frames=len(taus), pre=pre, post=post, n=n, src_in=src_in, src_out=src_out,
                width=SW, height=SH, gain_max=float(G.max()))
    json.dump(meta, open(f"{work}/shots/{sid}.json", "w"), indent=1)


for shot in cfg["shots"]:
    if only and shot["id"] not in only:
        continue
    process(shot)
