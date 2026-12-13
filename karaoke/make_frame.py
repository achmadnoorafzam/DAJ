#!/usr/bin/env python3
"""Jana bingkai ala karaoke (PNG RGBA 1080x1920) untuk ditindih atas video.

python3 make_frame.py OUT.png "Tajuk Lagu" "Dipopulerkan oleh ..."
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
F_BOLD = os.path.join(HERE, "fonts", "Poppins-ExtraBold.ttf")
F_SEMI = os.path.join(HERE, "fonts", "Poppins-SemiBold.ttf")
F_SCRIPT = os.path.join(HERE, "fonts", "GreatVibes-Regular.ttf")

GOLD = (255, 205, 60)
MAGENTA = (255, 60, 180)
CYAN = (60, 220, 255)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))

def vgrad(h, top, bottom):
    g = Image.new("RGBA", (W, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / max(1, h - 1)))
    return g

def glow_text(base, xy, text, font, fill, glow, radius=10, anchor="mm", stroke=0, stroke_fill=None):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=font, fill=glow, anchor=anchor, stroke_width=stroke + 6, stroke_fill=glow)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(layer)
    ImageDraw.Draw(base).text(xy, text, font=font, fill=fill, anchor=anchor,
                              stroke_width=stroke, stroke_fill=stroke_fill)

def main(out, title, subtitle):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # bayang atas & bawah supaya teks mudah dibaca
    im.alpha_composite(vgrad(330, (10, 0, 30, 235), (10, 0, 30, 0)), (0, 0))
    im.alpha_composite(vgrad(560, (10, 0, 30, 0), (10, 0, 30, 235)), (0, H - 560))

    # bingkai neon berganda
    for inset, width, col, blur in [(14, 10, MAGENTA, 14), (14, 4, (255, 180, 235), 0),
                                    (34, 4, CYAN, 8), (34, 2, (200, 245, 255), 0)]:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([inset, inset, W - inset, H - inset], radius=46,
                                                outline=col + (255,), width=width)
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
            im.alpha_composite(layer); im.alpha_composite(layer)
        im.alpha_composite(layer)

    # mentol lampu di sepanjang bingkai (gaya mesin karaoke lama)
    bulbs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bulbs)
    inset = 24
    per = 2 * (W - 2 * inset) + 2 * (H - 2 * inset)
    nb = 64
    for k in range(nb):
        s = k / nb * per
        if s < W - 2 * inset: x, y = inset + s, inset
        elif s < W - 2 * inset + H - 2 * inset: x, y = W - inset, inset + s - (W - 2 * inset)
        elif s < 2 * (W - 2 * inset) + H - 2 * inset: x, y = W - inset - (s - (W - 2 * inset) - (H - 2 * inset)), H - inset
        else: x, y = inset, H - inset - (s - 2 * (W - 2 * inset) - (H - 2 * inset))
        c = GOLD if k % 2 == 0 else (255, 255, 255)
        bd.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c + (255,))
    glow = bulbs.filter(ImageFilter.GaussianBlur(7))
    im.alpha_composite(glow); im.alpha_composite(glow); im.alpha_composite(bulbs)

    # panel tajuk
    px0, py0, px1, py1 = 90, 70, W - 90, 285
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([px0, py0, px1, py1], radius=34, fill=(25, 5, 55, 200), outline=GOLD + (255,), width=4)
    im.alpha_composite(panel)
    tag_font = ImageFont.truetype(F_BOLD, 30)
    tag = "KARAOKE"
    tw = ImageDraw.Draw(im).textlength(tag, font=tag_font) + 50
    tx0 = (W - tw) / 2
    ImageDraw.Draw(im).rounded_rectangle([tx0, py0 - 24, tx0 + tw, py0 + 24], radius=24, fill=MAGENTA + (255,))
    ImageDraw.Draw(im).text((W / 2, py0), tag, font=ImageFont.truetype(F_BOLD, 28), fill=(255, 255, 255), anchor="mm")

    size = 64
    f_title = ImageFont.truetype(F_SCRIPT, size + 26)
    while ImageDraw.Draw(im).textlength(title, font=f_title) > (px1 - px0 - 60):
        size -= 2; f_title = ImageFont.truetype(F_SCRIPT, size + 26)
    glow_text(im, (W / 2, py0 + 95), title, f_title, (255, 245, 210), GOLD + (200,), radius=12,
              stroke=2, stroke_fill=(120, 60, 0))
    glow_text(im, (W / 2, py0 + 172), subtitle, ImageFont.truetype(F_SEMI, 34), (200, 245, 255),
              CYAN + (150,), radius=8)

    # garis hiasan di atas kawasan lirik
    y = H - 400
    for x0, x1, col in [(170, W - 170, GOLD)]:
        line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(line).line([(x0, y), (x1, y)], fill=col + (255,), width=3)
        g = line.filter(ImageFilter.GaussianBlur(5))
        im.alpha_composite(g); im.alpha_composite(line)
    for cx in (150, W - 150):
        ImageDraw.Draw(im).regular_polygon((cx, y, 12), 4, rotation=45, fill=GOLD + (255,))

    im.save(out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
