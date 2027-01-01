"""A name on a small card, as films 3, 4 and 5 show names. Hakim never gets one here before he is named in the story."""
from gfx import *
from rig import INK


def nama(c, s, x, y, k):
    """(x, y) = the middle of the card, k = 0..1 pops in."""
    if k <= .01:
        return
    q = back_out(k, 1.5)
    f = font("Fredoka-SemiBold", 40)
    w = f.measureText(s) / 2 + 24
    c.save()
    c.translate(x, y)
    c.scale(q, q)
    r = skia.Rect.MakeLTRB(-w, -29, w, 27)
    c.drawRoundRect(skia.Rect.MakeLTRB(-w, -23, w, 34), 18, 18, P("#000000", .30, blur=5))
    c.drawRoundRect(r, 18, 18, P("#fffaf0", min(1, k * 2)))
    c.drawRoundRect(r, 18, 18, P(INK, min(1, k * 2), 4.6))
    text(c, s, 0, 14, f, "#2b2440", min(1, k * 2))
    c.restore()
