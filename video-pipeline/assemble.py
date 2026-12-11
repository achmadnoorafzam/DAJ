"""Stage 2: join the corrected clips into one video.

- 0.4 s cross-dissolve between clips (video xfade + equal-power audio crossfade, identical lengths -> A/V stay in sync)
- fade in from black at the start, fade out at the end
- audio clean-up: 80 Hz high-pass (handling/wind rumble), narrow cut at 100 Hz (lamp/fan hum),
  mild FFT noise reduction, two-pass EBU R128 loudness normalisation (-14 LUFS, -1.5 dBTP)
- final encode: H.264 High 8-bit 4:2:0 (dithered from 10-bit), BT.709, CFR 30 fps, AAC 192k, +faststart

- optional title card: OVERLAY_PNG=title.png (transparent 1080x1920, e.g. from title_overlay.py) shown with
  0.6 s alpha fades between the times in OVERLAY_T (default "0.6,5.5" seconds)

usage: assemble.py WORKDIR OUT.mp4 ID [ID ...]
"""
import json, os, subprocess, sys

work, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
FPS, XF, FIN, FOUT = 30, 0.4, 0.6, 1.0

def frames(path):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True,
                              check=True).stdout.strip())

durs = [frames(f"{work}/c_{i}.mkv") / FPS for i in ids]
total = sum(durs) - XF * (len(ids) - 1)
print("clip durations:", [round(d, 3) for d in durs], "total:", round(total, 3))

# ---------------- audio ----------------
ain = sum([["-i", f"{work}/c_{i}.wav"] for i in ids], [])
chain, prev = [], "0:a"
for k in range(1, len(ids)):
    lab = f"a{k}"
    chain.append(f"[{prev}][{k}:a]acrossfade=d={XF}:c1=qsin:c2=qsin[{lab}]")
    prev = lab
clean = "highpass=f=80,equalizer=f=100:t=q:w=10:g=-12,afftdn=nr=10:nf=-40:tn=1"
base = ";".join(chain) + f";[{prev}]{clean}"

REUSE = os.environ.get("REUSE_AUDIO") == "1" and os.path.exists(f"{work}/program.wav")
if REUSE:
    print("reusing", f"{work}/program.wav")
else:
  meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *ain, "-filter_complex",
                         base + ",loudnorm=I=-14:TP=-1.5:LRA=10:print_format=json[aout]",
                         "-map", "[aout]", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
  m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
  print("loudness pass 1:", {k: m[k] for k in ("input_i", "input_lra", "input_tp", "input_thresh")})
  ln = (f"loudnorm=I=-14:TP=-1.5:LRA=10:measured_I={m['input_i']}:measured_LRA={m['input_lra']}:"
        f"measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
  afades = f"afade=t=in:d={FIN},afade=t=out:st={total - FOUT:.3f}:d={FOUT}"
  subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ain, "-filter_complex",
                  base + f",{ln},aresample=48000,{afades},atrim=end={total:.6f}[aout]",
                  "-map", "[aout]", "-c:a", "pcm_s24le", f"{work}/program.wav"], check=True)

# ---------------- video ----------------
# Only the 12-frame overlaps go through xfade (which works in 4:4:4); clip bodies stay 10-bit 4:2:0 and are
# joined with concat, so there is a single dither to 8-bit at the very end.
vin = sum([["-i", f"{work}/c_{i}.mkv"] for i in ids], [])
F = int(round(XF * FPS))
nfr = [int(round(d * FPS)) for d in durs]
K = len(ids)
v, segs = [], []
for k in range(K):
    parts = (["h"] if k > 0 else []) + ["b"] + (["t"] if k < K - 1 else [])
    v.append(f"[{k}:v]settb=1/{FPS},setpts=N,format=yuv420p10le,split={len(parts)}" + "".join(f"[{p}{k}in]" for p in parts))
    if k > 0:
        v.append(f"[h{k}in]trim=start_frame=0:end_frame={F},setpts=PTS-STARTPTS[h{k}]")
    b0, b1 = (F if k > 0 else 0), (nfr[k] - F if k < K - 1 else nfr[k])
    v.append(f"[b{k}in]trim=start_frame={b0}:end_frame={b1},setpts=PTS-STARTPTS[b{k}]")
    if k < K - 1:
        v.append(f"[t{k}in]trim=start_frame={nfr[k] - F}:end_frame={nfr[k]},setpts=PTS-STARTPTS[t{k}]")
for k in range(K - 1):
    v.append(f"[t{k}][h{k + 1}]xfade=transition=fade:duration={F / FPS:.6f}:offset=0,format=yuv420p10le[x{k}]")
for k in range(K):
    segs.append(f"[b{k}]")
    if k < K - 1:
        segs.append(f"[x{k}]")
OV = os.environ.get("OVERLAY_PNG")
ov_in = []
fades = (f"fade=t=in:st=0:d={FIN},fade=t=out:st={total - FOUT:.3f}:d={FOUT},"
         "zscale=rangein=limited:range=limited:dither=error_diffusion,format=yuv420p[vout]")
if OV:
    t0, t1 = map(float, os.environ.get("OVERLAY_T", "0.6,5.5").split(","))
    ov_in = ["-loop", "1", "-framerate", str(FPS), "-t", f"{t1 + 0.7:.3f}", "-i", OV]
    v.append("".join(segs) + f"concat=n={len(segs)}:v=1:a=0[cat]")
    v.append(f"[{K + 1}:v]format=rgba,fade=t=in:st={t0}:d=0.6:alpha=1,fade=t=out:st={t1}:d=0.6:alpha=1[ov]")
    v.append("[cat][ov]overlay=0:0:format=yuv420p10:eof_action=pass," + fades)
else:
    v.append("".join(segs) + f"concat=n={len(segs)}:v=1:a=0," + fades)
na = K
VBR = os.environ.get("VBITRATE")          # e.g. "6500k" -> two-pass encode to a predictable file size
CRF = os.environ.get("CRF", "21"); MAXR = os.environ.get("MAXRATE", "12M")   # single pass: quality + bitrate cap
rc = (["-b:v", VBR, "-maxrate", "10M", "-bufsize", "20M"] if VBR else
      ["-crf", CRF, "-maxrate", MAXR, "-bufsize", f"{2 * float(MAXR.rstrip('Mk')):g}{MAXR[-1]}"])
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-stats", "-y", *vin, "-i", f"{work}/program.wav", *ov_in,
       "-filter_complex", ";".join(v), "-map", "[vout]", "-map", f"{na}:a",
       "-c:v", "libx264", "-preset", "slow", *rc, "-profile:v", "high", "-level:v", "4.1",
       "-g", "60", "-pix_fmt", "yuv420p",
       "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-movflags", "+faststart", "-metadata", "title=" + os.environ.get("TITLE", "Video gabungan (dibaiki)"),
       "-t", f"{total:.6f}", out]
if VBR:
    plog = ["-passlogfile", f"{work}/x264_2pass"]
    head = cmd[:cmd.index("-map")]                              # inputs + filter graph
    vopts = cmd[cmd.index("-c:v"):cmd.index("-c:a")]            # video encoder options only
    subprocess.run(head + ["-map", "[vout]"] + vopts + ["-pass", "1", *plog, "-an", "-f", "null", "/dev/null"], check=True)
    cmd = cmd[:-1] + ["-pass", "2", *plog, cmd[-1]]
subprocess.run(cmd, check=True)
print("wrote", out)
