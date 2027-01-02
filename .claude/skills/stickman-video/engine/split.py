"""Two lives on one screen: A above, B below, a golden line between them. The frame of the series "Dua Pilihan" (references/series.md, 8).

Everything with letters stands close to the line, in the middle of the screen: one look reads both halves, no button of Reels covers it, and it
stays inside the safe zone of an advert, so the same file serves as post and as advert. Red is always A, green always B.

The calm frame (`plain`, `plinth`, `waits`, `there`, `say`) came with episode 2, when the owner asked for less distraction; every new episode starts from it:

    def chooses(c, t, d, A):
        rest_a, rest_b, here = ss(t, 3.6, 4.2), 1 - ss(t, 3.6, 4.2), there(t, d)         # who waits: one acts, the other one fades a little
        halves(c, lambda q: his_choice(q, t, CA, ROSE, (rest_a, here)), lambda q: his_choice(q, t, CB, MINT, (rest_b, here)))
        badges(c, rest=(rest_a, rest_b))
        say(c, "Beli air manis.", "A", t, 1.2, 3.2)                                       # one text at a time, always in the same place

    def his_choice(c, t, feet, col, rest):
        plain(c, feet, col)                                                              # the empty place never moves, only its colour changes
        with cam(c, 540, camy(1.36, feet), 1.36), waits(c, *rest):
            ...

The busy frame of episode 1 (rooms with furniture, words above and below the line):

    from split import *
    def night(c, t, d, A):
        halves(c, lambda q: his_evening(q, t, FA), lambda q: his_evening(q, t, FB))      # feet on FA above, on FB below: the same picture twice
        words(c, "Seronok!", "A", t, .0, 2.4)
        words(c, "Gagal lagi...", "B", t, 1.5, 3.3)
        pill(c, "MALAM 100", back_out(prog(t, 0, .2)))
        badges(c, t, .0, 1.5)"""
from contextlib import contextmanager

from gfx import *

MID = 900                                                                 # height of the line
FA, FB = 732, 1642                                                        # where the ground lies on the screen, above and below: 910 px apart
RED, GREEN, GOLD, YELLOW, NAVY = "#ff6a63", "#4fd39a", "#ffe2a0", "#ffd766", "#0d1222"
CA, CB = 800, 1700                                                        # the same in the calm frame: exactly half a picture apart, and between them room for one plate
BLANK, ROSE, MINT = "#f4ead8", "#f8d2c6", "#c6ead7"                       # colour of a plain half: nobody has chosen yet, the choice of A, the choice of B
SAFE = (65, 269, 1015, 1248)                                              # left, top, right, bottom of what Meta leaves free in an advert
SEEN = None                                                               # check.py puts a list here to hear of every text that is drawn


def _seen(s, x0, y0, x1, y1, a=1.0, plate=None, whose=None):
    """whose: "A", "B" or "" (time, sums, both of them); None = by the height at which it stands."""
    if SEEN is not None:
        whose = whose if whose is not None else "A" if y1 < MID - 50 else "B" if y0 > MID + 50 else ""
        SEEN.append((s, (x0, y0, x1, y1), a, plate or s, whose))          # rows of one plate are one text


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


# ---- the calm frame
def plain(c, feet, col):
    """An empty place: one colour, and the same colour a little deeper for the floor. No walls, no furniture: what stands here counts. feet: CA or CB, also in a
    closer shot, so that the background of a whole film never moves. col: BLANK, ROSE or MINT, or a mix on the way from one to the other (mixc)."""
    full(c, col)
    c.drawRect(skia.Rect.MakeLTRB(-20, feet - 74, W + 20, H + 20), P(shade(col, -.055)))


def plinth(c, x, y, col, h=195, w=124):
    """A plain block on the ground y to show one thing on: a deeper tone of the background, no outline. -> the height of its top, where the thing stands."""
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w, h + 8), 8, 8, P(shade(col, -.15)))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 - 8, y - h - 4, w + 16, 20), 8, 8, P(shade(col, -.22)))
    return y - h - 4


def there(t, d, comes=True, goes=True):
    """How much the people and things of a shot are there (0..1): they come out of the empty place at its start and go back into it at its end. Nobody is ever seen
    double, as in a cross-fade. The shots of a calm film follow each other with ("cut", 0); comes/goes=False where the action simply goes on."""
    return (ss(t, 0, .25) if comes else 1) * (1 - ss(t, d - .2, d) if goes else 1)


@contextmanager
def waits(c, k=0.0, here=1.0):
    """with waits(c, k, there(t, d)): people and things of the half that is waiting (k 0..1). They become paler, the background stays as it is: no half of the
    screen turns dark and bright again, as `dim` of halves does it."""
    a = (1 - .62 * k) * here
    if a > .997:
        yield
        return
    with layer(c, a):
        yield


def say(c, s, half, t, t0, t1, size=76, wide=None, counts=False):
    """The words of a calm film: one text at a time, always in this one place. A plate opens out of the line, stands still and closes into it again.
    half: "A" red, "B" green, "" gold for time and sums. s may be several rows [(words, baseline from the line, size, colour[, moment it appears])].
    A number that runs: counts=True while it runs (nobody has to read it), and wide = the longest text it will show, so that the plate stands still."""
    if not t0 <= t < t1:
        return
    k = smooth(prog(t, t0, t0 + .26)) * (1 - smooth(prog(t, t1 - .22, t1)))
    col = {"A": RED, "B": GREEN}.get(half, GOLD)
    if isinstance(s, str):
        f = font("Baloo2-ExtraBold", size) if half else font("Poppins-Bold", size * .74)
        tr = 0 if half else 3
        rows, h, wide = [(s, .30 * size if half else .27 * size, f, col, None, tr)], 116, f.measureText(wide or s) + tr * (len(wide or s) - 1) + 104
    else:
        rows, h, wide = [], 190, W - 136
        for q in s:
            f = font("Baloo2-ExtraBold", q[2])
            f = font("Baloo2-ExtraBold", q[2] * min(1, (wide - 64) / f.measureText(q[0])))
            rows.append((q[0], q[1], f, q[3], q[4] if len(q) > 4 else None, 0))
    r = skia.Rect.MakeXYWH(540 - wide / 2, MID - h / 2 * k, wide, h * k)
    rr = min(54, h / 2 * k)
    c.drawRoundRect(r, rr, rr, P("#000000", .30 * k, blur=14))
    c.drawRoundRect(r, rr, rr, P(NAVY))
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(r, rr, rr), True)
    for words_, dy, f, fc, at, tr in rows:
        on = clamp((k - .4) / .6) * (1 if at is None else ss(t, at, at + .25))
        text(c, words_, 540, MID + dy, f, fc, on, track=tr)
        w, z = f.measureText(words_) + tr * (len(words_) - 1), f.getSize()
        _seen(words_, 540 - w / 2, MID + dy - z * .72, 540 + w / 2, MID + dy + z * .2, 0 if counts else on, rows[0][0], half)
    c.restore()
    c.drawRoundRect(r, rr, rr, P(YELLOW if not half else col, 1, 5))


def halves(c, top, low, bend=0.0, x=540, r=190, torn=None, gap=150, dim=(0.0, 0.0), gate=0.0):
    """Draws top(c) above the line and low(c) below it, both with the coordinates of the whole screen. bend: the line gives way at x (px, down is +),
    like elastic under a weight. torn: seconds since it tore at x; its two ends spring back and the way between the halves stays open, 2 * gap px wide.
    gate: the quiet way through, for the calm frame: the line is open for 2 * gate px at x, and nothing swings. Draw what passes in both halves, at the same
    height of the screen: each shows its own part of it. dim: how much each half steps back while the other one is acting (0..1, .5 is plenty)."""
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
    if gate > .5:
        for a0, a1 in ((-20, x - gate), (x + gate, W + 20)):
            q = skia.Path()
            q.moveTo(a0, MID)
            q.lineTo(a1, MID)
            _gold(c, q)
        return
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


def badges(c, t=0.0, a=None, b=None, gap=92, x=120, k=1.0, rest=(0, 0)):
    """A (red) above and B (green) below the line, at the left. a and b: moments at which that half speaks; its letter beats once. gap: distance
    from the line, 92 beside a pill, 146 beside an open board; a pair gives A and B their own (A higher when somebody lies at the edge).
    rest: how much each half is waiting (0..1); its letter fades with it."""
    ga, gb = gap if isinstance(gap, (tuple, list)) else (gap, gap)
    for s, y, col, hit, w in (("A", MID - ga, RED, a, rest[0]), ("B", MID + gb, GREEN, b, rest[1])):
        hits = hit if isinstance(hit, (tuple, list)) else (() if hit is None else (hit,))
        z = k * (1 + .20 * max([bump(t, q - .02, q + .10, q + .14, q + .42) for q in hits] or [0]))
        if z <= .01:
            continue
        with waits(c, w):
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
