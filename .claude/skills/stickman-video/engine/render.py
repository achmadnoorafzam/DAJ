"""Draws any moment of the episode and renders it to video. Used through studio.py (sheet, at, render ...)."""
import os
import subprocess
import time
import skia
import episode                                                            # noqa: F401  (sets the search path)
from gfx import *
import captions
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
        captions.draw(c, TL, t)


def image(t, caps=True, k=1.0):
    s = skia.Surface(round(W * k), round(H * k))
    c = s.getCanvas()
    c.clear(0xFF000000)
    c.scale(k, k)
    frame(c, t, caps)
    return s.makeImageSnapshot()


def sheet(out, times, cols=8, w=270, caps=True, crop=None):
    """Contact sheet; crop = (x0, y0, x1, y1) in film pixels looks closely at one part."""
    x0, y0, x1, y1 = crop or (0, 0, W, H)
    h = round(w * (y1 - y0) / (x1 - x0))
    k = max(.25, min(1.0, 1.5 * w / (x1 - x0)))
    rows = (len(times) + cols - 1) // cols
    S = skia.Surface(cols * w, rows * h)
    c = S.getCanvas()
    f = font("Poppins-Bold", 17)
    for i, t in enumerate(times):
        x, y = (i % cols) * w, (i // cols) * h
        c.drawImageRect(image(t, caps, k), skia.Rect.MakeLTRB(x0 * k, y0 * k, x1 * k, y1 * k), skia.Rect.MakeXYWH(x, y, w - 2, h - 2),
                        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
        text(c, f"{t:.2f}", x + 6, y + 18, f, "#ffff00", 1, "left", stroke="#000000", sw=4)
    S.makeImageSnapshot().save(out, skia.kPNG)


def segment(i, n, out, k=1.0):
    """Part i of n as a visually lossless intermediate; k = picture scale (previews)."""
    TL = tl()
    N = round(TL.total * FPS)
    a, b = N * i // n, N * (i + 1) // n
    w, h = round(W * k / 2) * 2, round(H * k / 2) * 2
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "6", "-threads", "1",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out], stdin=subprocess.PIPE)
    info = skia.ImageInfo.Make(w, h, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
    s = skia.Surface.MakeRaster(info)
    c = s.getCanvas()
    t0 = time.time()
    for q in range(a, b):
        c.save()
        c.clear(0xFF000000)
        c.scale(k, k)
        frame(c, q / FPS)
        c.restore()
        p.stdin.write(s.makeImageSnapshot().tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"part {i}: ffmpeg failed")
    print(f"  part {i + 1}/{n}: {b - a} frames, {time.time() - t0:.0f} s", flush=True)
