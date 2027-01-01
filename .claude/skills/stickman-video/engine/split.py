"""Two lives on one screen: A above, B below, a golden line between them. The frame of the series "Dua Pilihan" (references/series.md, 8).

Everything with letters stands close to the line, in the middle of the screen: one look reads both halves, no button of Reels covers it, and it
stays inside the safe zone of an advert, so the same file serves as post and as advert. Red is always A, green always B.

    from split import *
    def night(c, t, d, A):
        halves(c, lambda q: his_evening(q, t, FA), lambda q: his_evening(q, t, FB))      # feet on FA above, on FB below: the same picture twice
        words(c, "Seronok!", "A", t, .0, 2.4)
        words(c, "Gagal lagi...", "B", t, 1.5, 3.3)
        pill(c, "MALAM 100", back_out(prog(t, 0, .2)))
        badges(c, t, .0, 1.5)"""
from gfx import *

MID = 900                                                                 # height of the line
FA, FB = 732, 1642                                                        # where the ground lies on the screen, above and below: 910 px apart
RED, GREEN, GOLD, YELLOW, NAVY = "#ff6a63", "#4fd39a", "#ffe2a0", "#ffd766", "#0d1222"
SAFE = (65, 269, 1015, 1248)                                              # left, top, right, bottom of what Meta leaves free in an advert
SEEN = None                                                               # check.py puts a list here to hear of every text that is drawn


def _seen(s, x0, y0, x1, y1, a=1.0):
    if SEEN is not None:
        SEEN.append((s, (x0, y0, x1, y1), a))


def _edge(bend=0.0, x=540, r=190):
    """The line as a path from left to right; it gives way by `bend` px at x."""
    q = skia.Path()
    q.moveTo(-20, MID)
    if abs(bend) > .2:
        r += abs(bend) * .7
        q.lineTo(x - r, MID)
        q.cubicTo(x - r * .45, MID, x - r * .40, MID + bend, x, MID + bend)
        q.cubicTo(x + r * .40, MID + bend, x + r * .45, MID, x + r, MID)
    q.lineTo(W + 20, MID)
    return q


def _gold(c, path, a=1.0):
    c.drawPath(path, P(NAVY, a, 20))
    c.drawPath(path, P(YELLOW, a, 6))


def halves(c, top, low, bend=0.0, x=540, r=190, torn=None, gap=150, dim=(0.0, 0.0)):
    """Draws top(c) above the line and low(c) below it, both with the coordinates of the whole screen. bend: the line gives way at x (px, down is +),
    like elastic under a weight. torn: seconds since it tore at x; its two ends spring back and the way between the halves stays open, 2 * gap px wide.
    dim: how much each half steps back while the other one is acting (0..1, .5 is plenty)."""
    b = 0.0 if torn is not None else bend
    for fn, y, k in ((low, H + 20, dim[1]), (top, -20, dim[0])):
        q = _edge(b, x, r)
        q.lineTo(W + 20, y)
        q.lineTo(-20, y)
        q.close()
        c.save()
        c.clipPath(q, doAntiAlias=True)
        fn(c)
        if k > 0:
            full(c, "#0a0c18", .42 * k)
        c.restore()
    if torn is None:
        return _gold(c, _edge(b, x, r))
    e = math.exp(-3.4 * torn)
    for sd in (-1, 1):                                                    # the two ends: back at once, then they swing out
        k = ease_out(prog(torn, 0, .30))
        swing = bend * e * math.cos(torn * 17) + 12 * (1 - e) + 3 * math.sin(torn * 2.1 + sd)
        ex_, ey = x + sd * gap * k, MID + swing
        q = skia.Path()
        q.moveTo(x + sd * (gap + 330), MID)
        q.cubicTo(x + sd * (gap + 170), MID, ex_ + sd * 90, MID - swing * .55, ex_, ey)
        q.cubicTo(ex_ - sd * 20, ey + swing * .30 + 6, ex_ - sd * 24, ey + 26, ex_ - sd * 6, ey + 30)
        _gold(c, q)
        far = skia.Path()
        far.moveTo(x + sd * (gap + 326), MID)
        far.lineTo(-20 if sd < 0 else W + 20, MID)
        _gold(c, far)


def badges(c, t=0.0, a=None, b=None, gap=92, x=120, k=1.0):
    """A (red) above and B (green) below the line, at the left. a and b: moments at which that half speaks; its letter beats once. gap: distance
    from the line, 92 beside a pill, 146 beside an open board; a pair gives A and B their own (A higher when somebody lies at the edge)."""
    ga, gb = gap if isinstance(gap, (tuple, list)) else (gap, gap)
    for s, y, col, hit in (("A", MID - ga, RED, a), ("B", MID + gb, GREEN, b)):
        hits = hit if isinstance(hit, (tuple, list)) else (() if hit is None else (hit,))
        z = k * (1 + .20 * max([bump(t, q - .02, q + .10, q + .14, q + .42) for q in hits] or [0]))
        if z <= .01:
            continue
        c.save()
        c.translate(x, y)
        c.scale(z, z)
        c.drawCircle(0, 5, 52, P("#000000", .35, blur=9))
        c.drawCircle(0, 0, 50, P(col))
        c.drawCircle(0, 0, 50, P(INK, 1, 7))
        text(c, s, 0, 24, font("Baloo2-ExtraBold", 72), "#ffffff", stroke=INK, sw=9)
        c.restore()


def _plate(c, w, h, rr):
    r = skia.Rect.MakeXYWH(540 - w / 2, MID - h / 2, w, h)
    c.drawRoundRect(r, rr, rr, P("#000000", .42, blur=15))
    c.drawRoundRect(r, rr, rr, P(NAVY, .975))
    c.drawRoundRect(r, rr, rr, P(YELLOW, 1, 5))


def _pill_w(s, size=50):
    return font("Poppins-Bold", size).measureText(s) + 4 * (len(s) - 1) + 92


def pill(c, s, k=1.0, size=50, counts=False, a=1.0):
    """Time on the line, in a small dark pill: "MALAM 100", "3 TAHUN". k: its size, for popping in. counts: a number that runs, nobody has to read it."""
    if k <= .01 or a <= .01:
        return
    w = _pill_w(s, size)
    with layer(c, a):
        c.save()
        c.translate(540, MID)
        c.scale(k, k)
        c.translate(-540, -MID)
        _plate(c, w, 100, 50)
        text(c, s, 540, MID + .36 * size, font("Poppins-Bold", size), GOLD, track=4)
        c.restore()
    if not counts:
        _seen(s, 540 - w / 2, MID - 50, 540 + w / 2, MID + 50, a if k > .9 else 0)


def board(c, rows, k=1.0, s="", h=236, t=None):
    """The dark plate for opening and closing words. rows: (words, baseline from the line, size, colour[, moment it pops in]). k = 1 is the open plate,
    0 the pill with s in it, so that one grows out of the other."""
    if k <= .001:
        return pill(c, s)
    u = smooth(k)
    w0 = _pill_w(s) if s else 300
    _plate(c, lerp(w0, W - 136, u), lerp(100, h, u), lerp(50, 46, u))
    if s and k < .45:
        text(c, s, 540, MID + 18, font("Poppins-Bold", 50), GOLD, 1 - k / .45, track=4)
    if k < .55:
        return
    a = (k - .55) / .45
    for q in rows:
        words_, dy, size, col = q[:4]
        t0 = q[4] if len(q) > 4 else None
        f = font("Baloo2-ExtraBold", size)
        z = min(1, (W - 206) / f.measureText(words_))
        on, pop = a, 1.0
        if t0 is not None and t is not None:
            if t < t0:
                continue
            on, pop = a * prog(t, t0, t0 + .08), lerp(.82, 1, back_out(prog(t, t0, t0 + .24)))
        f = font("Baloo2-ExtraBold", size * z)
        c.save()
        c.translate(540, MID + dy - size * .3)
        c.scale(pop, pop)
        text(c, words_, 0, size * .3, f, col, on)
        c.restore()
        hw = f.measureText(words_) / 2
        _seen(words_, 540 - hw, MID + dy - size * z * .72, 540 + hw, MID + dy + size * z * .2, on)


def words(c, s, half, t, t0, t1, size=72, y=None):
    """A few words of A (red, above the line) or B (green, below it) from t0 to t1. One half speaks at a time, five words at most."""
    if not t0 <= t < t1:
        return
    y = y or (MID - 74 if half == "A" else MID + 130)
    f = font("Baloo2-ExtraBold", size)
    w, a = f.measureText(s), min(prog(t, t0, t0 + .07), 1 - prog(t, t1 - .14, t1))
    z = lerp(.72, 1, back_out(prog(t, t0, t0 + .24), 2.0))
    with layer(c, a):
        c.save()
        c.translate(540, y - size * .3)
        c.scale(z, z)
        c.translate(-w / 2, size * .3)
        c.drawString(s, 0, 5, f, P("#000000", .55, 20, blur=5))
        c.drawString(s, 0, 0, f, P("#11131f", 1, 18))
        c.drawString(s, 0, 0, f, P(RED if half == "A" else GREEN))
        c.restore()
    _seen(s, 540 - w / 2, y - size * .72, 540 + w / 2, y + size * .2, a)
