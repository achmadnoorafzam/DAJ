"""Draws any moment of the film and renders it to video.
  render.py sheet out.png shot [shot ...]    contact sheet (8 moments of each shot)
  render.py at out.png t [t ...]             single moments
  render.py seg i n out.mkv                  part i of n, visually lossless intermediate"""
import os
import subprocess
import sys
import time
import skia
from gfx import *
import shots
import timeline

T = None


def tl():
    global T
    T = T or timeline.Timeline()
    return T


def shot(c, s, t):
    getattr(shots, s.name)(c, t, s.d, tl().view(s))


def frame(c, t, caps=True):
    """Complete picture for absolute time t."""
    TL = tl()
    s = TL.find(t)
    u = t - s.t0
    kind, x = s.tr
    if kind == "fade" and u < x and s.i:
        p = TL.shots[s.i - 1]
        shot(c, p, t - p.t0)
        with layer(c, smooth(u / x)):
            shot(c, s, u)
    else:
        shot(c, s, u)
    if kind in ("black", "white") and u < x * .6:
        full(c, "#000000" if kind == "black" else "#fff6de", 1 - smooth(u / (x * .6)))
    if s.i + 1 < len(TL.shots):
        kind, x = TL.shots[s.i + 1].tr
        left = s.d - u
        if kind in ("black", "white") and left < x * .4:
            full(c, "#000000" if kind == "black" else "#fff6de", 1 - smooth(left / (x * .4)))
    if caps:
        import captions
        captions.draw(c, TL, t)


def image(t, caps=True):
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.clear(0xFF000000)
    frame(c, t, caps)
    return s.makeImageSnapshot()


def sheet(out, times, cols=8, w=270, caps=True):
    h = w * 16 // 9
    rows = (len(times) + cols - 1) // cols
    S = skia.Surface(cols * w, rows * h)
    c = S.getCanvas()
    f = font("Poppins-Bold", 17)
    for i, t in enumerate(times):
        x, y = (i % cols) * w, (i // cols) * h
        c.drawImageRect(image(t, caps), skia.Rect.MakeXYWH(x, y, w - 2, h - 2), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
        text(c, f"{t:.2f}", x + 6, y + 18, f, "#ffff00", 1, "left", stroke="#000000", sw=4)
    S.makeImageSnapshot().save(out, skia.kPNG)


def segment(i, n, out):
    TL = tl()
    N = round(TL.total * FPS)
    a, b = N * i // n, N * (i + 1) // n
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "6", "-threads", "1",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out], stdin=subprocess.PIPE)
    info = skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
    s = skia.Surface.MakeRaster(info)
    c = s.getCanvas()
    t0 = time.time()
    for k in range(a, b):
        c.clear(0xFF000000)
        frame(c, k / FPS)
        p.stdin.write(s.makeImageSnapshot().tobytes())
        if (k - a) % 150 == 0:
            print(f"seg {i}: {k - a}/{b - a} {time.time() - t0:.0f}s", flush=True)
    p.stdin.close()
    p.wait()
    print(f"seg {i}: done {b - a} frames {time.time() - t0:.0f}s rc={p.returncode}", flush=True)


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "sheet":
        TL = tl()
        ts = []
        for a in sys.argv[3:]:
            nm, _, k = a.partition(":")
            k = int(k or 8)
            s = TL.byname[nm]
            ts += [s.t0 + s.d * (i + .5) / k for i in range(k)]
        sheet(sys.argv[2], ts, caps=os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "captions.py")))
    elif m == "at":
        sheet(sys.argv[2], [float(x) for x in sys.argv[3:]], cols=min(6, len(sys.argv) - 3), w=360, caps=os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "captions.py")))
    elif m == "seg":
        segment(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
