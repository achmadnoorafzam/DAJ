"""Per-frame luma statistics for a video (downscaled gray frames piped from ffmpeg)."""
import json, subprocess, sys
import numpy as np

src, out = sys.argv[1], sys.argv[2]
W, H = 135, 240  # portrait after autorotate
cmd = ["ffmpeg", "-v", "error", "-i", src, "-an",
       "-vf", f"scale={W}:{H}:flags=area,format=gray", "-fps_mode", "passthrough",
       "-f", "rawvideo", "-"]
# timestamps
pts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                      "-show_entries", "frame=best_effort_timestamp_time", "-of", "csv=p=0", src],
                     capture_output=True, text=True).stdout.split()
pts = [float(x.strip(",")) for x in pts if x.strip(",") and x.strip(",") != "N/A"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
rows = []
fs = W * H
i = 0
while True:
    buf = p.stdout.read(fs)
    if len(buf) < fs:
        break
    y = np.frombuffer(buf, np.uint8).astype(np.float32)
    q = np.percentile(y, [5, 25, 50, 75, 95])
    rows.append(dict(t=pts[i] if i < len(pts) else None, mean=float(y.mean()),
                     p5=float(q[0]), p25=float(q[1]), p50=float(q[2]), p75=float(q[3]), p95=float(q[4]),
                     clip=float((y >= 250).mean()), dark=float((y <= 40).mean())))
    i += 1
p.wait()
json.dump(rows, open(out, "w"))
print(src, "frames", len(rows))
