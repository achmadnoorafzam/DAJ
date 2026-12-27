"""Small drawing toolkit on top of skia-python: colours, paths, easing, gradients, cached layers."""
import math
import os
import random
import skia

W, H, FPS = 1080, 1920, 30
AD = bool(os.environ.get("STICKMAN_AD"))   # drawing the version for a paid Reels advert (studio render --ad)
CAP_Y = 1150 if AD else 1424               # centre line of the captions; adverts keep the bottom 35 % free, Reels puts its buttons there
INK = "#24222c"
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)


# ------------------------------------------------------------------ colour
def C(h, a=1.0):
    """'#rrggbb' (or an int colour) + alpha -> skia colour int."""
    if isinstance(h, int):
        r, g, b = skia.ColorGetR(h), skia.ColorGetG(h), skia.ColorGetB(h)
        return skia.Color(r, g, b, int(max(0, min(1, a * skia.ColorGetA(h) / 255)) * 255 + .5))
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(x * 2 for x in h)
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(1, a)) * 255 + .5))


def mixc(a, b, u):
    """Blend two '#rrggbb' colours."""
    u = clamp(u)
    a, b = a.lstrip("#"), b.lstrip("#")
    v = [round(int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(v)


def shade(h, k):
    """k<0 darker, k>0 lighter."""
    return mixc(h, "#000000", -k) if k < 0 else mixc(h, "#ffffff", k)


# ------------------------------------------------------------------ maths / easing
def clamp(x, a=0.0, b=1.0):
    """x kept between a and b."""
    return a if x < a else b if x > b else x


def lerp(a, b, u):
    """a at u = 0, b at u = 1."""
    return a + (b - a) * u


def prog(t, a, b):
    """0..1 progress of t between a and b."""
    return clamp((t - a) / (b - a)) if b > a else float(t >= b)


def smooth(u):
    """Ease in and out for u in 0..1."""
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ss(t, a, b):
    """0 before a, 1 after b, a soft ramp in between: the workhorse of every animation."""
    return smooth(prog(t, a, b))


def ease_out(u, p=3):
    """Fast start, soft landing."""
    return 1 - (1 - clamp(u)) ** p


def ease_in(u, p=3):
    """Soft start."""
    return clamp(u) ** p


def back_out(u, k=1.7):
    """Overshoots a little before it settles: things that pop in."""
    u = clamp(u) - 1
    return u * u * ((k + 1) * u + k) + 1


def bump(t, a, b, c, d):
    """0 -> 1 between a..b, hold, 1 -> 0 between c..d."""
    return ss(t, a, b) * (1 - ss(t, c, d))


def kf(t, *keys):
    """Keyframes ((time, value), ...) with smooth interpolation; values can be tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            u = smooth((t - t0) / (t1 - t0))
            if isinstance(v0, tuple):
                return tuple(lerp(p, q, u) for p, q in zip(v0, v1))
            return lerp(v0, v1, u)
    return keys[-1][1]


def wob(t, f=1.0, ph=0.0):
    """Sine wave, f per second."""
    return math.sin(2 * math.pi * (f * t + ph))


def noise1(t, seed=0):
    """Smooth 1-D value noise in -1..1."""
    i = math.floor(t)
    def r(k):
        return random.Random((k * 7919 + seed * 104729) & 0xffffffff).uniform(-1, 1)
    return lerp(r(i), r(i + 1), smooth(t - i))


# ------------------------------------------------------------------ paint helpers
def P(color=None, a=1.0, w=None, cap="round", blur=None, shader=None, blend=None, cf=None, imf=None):
    """A paint: P('#ff8800', alpha) fills, w=6 draws a line of that width; shader=lin(...), blur=..."""
    p = skia.Paint(AntiAlias=True)
    if color is not None:
        p.setColor(C(color, a))
    elif a != 1.0:
        p.setAlphaf(a)
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap,
                        "square": skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader:
        p.setShader(shader)
    if blend:
        p.setBlendMode(blend)
    if cf:
        p.setColorFilter(cf)
    if imf:
        p.setImageFilter(imf)
    return p


ADD, MUL, SCREEN, SOFTL, OVERL = (skia.BlendMode.kPlus, skia.BlendMode.kMultiply, skia.BlendMode.kScreen,
                                skia.BlendMode.kSoftLight, skia.BlendMode.kOverlay)


def lin(p0, p1, colors, pos=None):
    """Straight colour gradient from p0 to p1."""
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [c if isinstance(c, int) else C(c) for c in colors], pos)


def rad(cx, cy, r, colors, pos=None):
    """Round colour gradient."""
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [c if isinstance(c, int) else C(c) for c in colors], pos)


def poly(pts, close=True):
    """Path through points."""
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def spline(pts, close=False, k=1 / 6):
    """Catmull-Rom spline through the points."""
    p = skia.Path()
    n = len(pts)
    p.moveTo(*pts[0])
    rng = range(n if close else n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
        p1, p2 = pts[i % n], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (close or i + 2 < n) else p2
        p.cubicTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k,
                  p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1])
    if close:
        p.close()
    return p


def quad(a, b, c):
    """Curve from a to c, pulled towards b."""
    p = skia.Path()
    p.moveTo(*a)
    p.quadTo(*b, *c)
    return p


def line(c, a, b, color, w, al=1.0, cap="round"):
    """A straight line."""
    c.drawLine(a[0], a[1], b[0], b[1], P(color, al, w, cap))


def rect(c, x, y, w, h, color=None, a=1.0, r=0, paint=None):
    """Rectangle, r = corner radius."""
    p = paint or P(color, a)
    if r:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)
    else:
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)


def oval(c, cx, cy, rx, ry, color=None, a=1.0, paint=None):
    """Ellipse."""
    c.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), paint or P(color, a))


def shape(c, path, fill, ink=INK, w=5, a=1.0, shader=None):
    """Filled + outlined path."""
    c.drawPath(path, P(fill, a, shader=shader))
    if w:
        c.drawPath(path, P(ink, a, w))


def glow(c, x, y, r, color, a=1.0, sy=1.0):
    """Additive soft light."""
    c.save()
    c.translate(x, y)
    c.scale(1, sy)
    c.drawCircle(0, 0, r, P(shader=rad(0, 0, r, [C(color, a), C(color, a * .45), C(color, a * .12), C(color, 0)],
                                         [0, .25, .6, 1]), blend=ADD))
    c.restore()


def soft_shadow(c, x, y, rx, ry, a=.35, color="#000000"):
    """Soft dark patch."""
    c.save()
    c.translate(x, y)
    c.scale(1, ry / rx)
    c.drawCircle(0, 0, rx, P(shader=rad(0, 0, rx, [C(color, a), C(color, a * .8), C(color, 0)], [0, .45, 1])))
    c.restore()


# ------------------------------------------------------------------ layers
class Bake:
    """Render a static drawing once into an image; draw it later with any transform."""
    _cache = {}

    @classmethod
    def get(cls, key, fn, w=W, h=H, scale=1.0, blur=0):
        k = (key, w, h, scale, blur)
        if k not in cls._cache:
            s = skia.Surface(int(w * scale), int(h * scale))
            c = s.getCanvas()
            c.clear(0)
            c.scale(scale, scale)
            if blur:
                c.saveLayer(None, P(imf=skia.ImageFilters.Blur(blur, blur, skia.TileMode.kClamp)))
                fn(c)
                c.restore()
            else:
                fn(c)
            cls._cache[k] = s.makeImageSnapshot()
        return cls._cache[k]


def baked(c, key, fn, x=0, y=0, w=W, h=H, scale=1.0, blur=0, a=1.0, blend=None):
    """Draw fn once, keep the picture, reuse it in every frame."""
    im = Bake.get(key, fn, w, h, scale, blur)
    p = skia.Paint(AntiAlias=False)
    if a < 1:
        p.setAlphaf(clamp(a))
    if blend:
        p.setBlendMode(blend)
    c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), LINEAR, p)


class cam:
    """with cam(c, x, y, zoom, rot, par): ... -- world point (x, y) is put at screen centre."""

    def __init__(self, c, x=W / 2, y=H / 2, z=1.0, rot=0.0, par=1.0, ox=W / 2, oy=H / 2):
        self.c, self.x, self.y, self.z, self.rot, self.par, self.ox, self.oy = c, x, y, z, rot, par, ox, oy

    def __enter__(self):
        c, p = self.c, self.par
        c.save()
        z = 1 + (self.z - 1) * (p if p < 1 else 1 + (p - 1) * .6)
        c.translate(self.ox, self.oy)
        c.rotate(self.rot)
        c.scale(z, z)
        c.translate(-(W / 2 + (self.x - W / 2) * p), -(H / 2 + (self.y - H / 2) * p))
        return c

    def __exit__(self, *a):
        self.c.restore()


class layer:
    """with layer(c, alpha=.., tint=ColorFilter, blend=..): ..."""

    def __init__(self, c, a=1.0, cf=None, blend=None, imf=None, bounds=None):
        self.c, self.p, self.b = c, P(a=a, cf=cf, blend=blend, imf=imf), bounds

    def __enter__(self):
        self.c.saveLayer(self.b, self.p)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


def tint(r, g, b, add=(0, 0, 0), sat=1.0):
    """Colour-matrix filter: saturation then per-channel gain + offset."""
    lr, lg, lb = .2126, .7152, .0722
    s = sat
    m = [[lr * (1 - s) + s, lg * (1 - s), lb * (1 - s)],
         [lr * (1 - s), lg * (1 - s) + s, lb * (1 - s)],
         [lr * (1 - s), lg * (1 - s), lb * (1 - s) + s]]
    k = (r, g, b)
    v = []
    for i in range(3):
        v += [m[i][0] * k[i], m[i][1] * k[i], m[i][2] * k[i], 0, add[i]]
    v += [0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix(v)


def full(c, color=None, a=1.0, blend=None, shader=None):
    """Cover the whole screen with a colour."""
    c.drawRect(skia.Rect.MakeXYWH(-600, -600, W + 1200, H + 1200), P(color, a, blend=blend, shader=shader))


def vignette(c, a=.55, color="#05060d", cy=.46, r=1.0):
    """Darker corners: the last thing in every shot, .35 light to .6 heavy."""
    def f(k):
        k.save()
        k.translate(W / 2, H * cy)
        k.scale(1, 1.45)
        rr = 1000 * r
        k.drawRect(skia.Rect.MakeXYWH(-W, -H, 2 * W, 2 * H),
                   P(shader=rad(0, 0, rr, [C(color, 0), C(color, 0), C(color, .45), C(color, 1)], [0, .42, .75, 1])))
        k.restore()
    baked(c, ("vig", color, cy, r), f, scale=.5, a=a)


# ------------------------------------------------------------------ text
_fonts = {}


def font(name, size):
    """Baloo2-ExtraBold (captions, titles) and Poppins-SemiBold / Poppins-Bold (small text)."""
    k = (name, round(size * 4))
    if k not in _fonts:
        tf = _fonts.get(name)
        if tf is None:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", name + ".ttf")
            tf = skia.Typeface.MakeFromFile(path)
            if tf is None:
                raise FileNotFoundError(path)
            _fonts[name] = tf
        f = skia.Font(tf, size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[k] = f
    return _fonts[k]


def text(c, s, x, y, f, color="#ffffff", a=1.0, align="center", stroke=None, sw=0, shadow=0, track=0):
    """Draw a line of text (optionally outlined / tracked). y is the baseline."""
    if track:
        ws = [f.measureText(ch) for ch in s]
        tot = sum(ws) + track * (len(s) - 1)
        x0 = x - tot / 2 if align == "center" else x - tot if align == "right" else x
        for ch, w in zip(s, ws):
            text(c, ch, x0, y, f, color, a, "left", stroke, sw, shadow)
            x0 += w + track
        return tot
    w = f.measureText(s)
    x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
    if shadow:
        c.drawString(s, x0, y + shadow * .6, f, P("#000000", a * .6, blur=shadow))
    if stroke and sw:
        c.drawString(s, x0, y, f, P(stroke, a, sw))
    c.drawString(s, x0, y, f, P(color, a))
    return w
