"""Make a transparent 1080x1920 PNG title card (lower third) for assemble.py (OVERLAY_PNG).

usage: title_overlay.py SPEC.json OUT.png
SPEC = {"y": 1130,                         # top of the text block (px); keep clear of the Reels/TikTok UI zones
        "x": 84,                           # left margin
        "band": 0.62,                      # darkness (0..1) of the soft gradient behind the text
        "lines": [{"text": "...", "font": "/usr/share/fonts/.../Inter-Bold.otf", "size": 66,
                   "color": [255, 255, 255], "tracking": 6, "gap": 18}, ...],
        "rule": {"after": 0, "width": 120, "height": 6, "color": [255, 255, 255], "gap": 22}}   # optional accent line
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

spec = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H = 1080, 1920
x0, y = spec.get("x", 84), spec.get("y", 1130)

# layout first (to know the block height)
items = []
for i, ln in enumerate(spec["lines"]):
    f = ImageFont.truetype(ln["font"], ln["size"])
    tr = ln.get("tracking", 0)
    asc, desc = f.getmetrics()
    items.append((ln, f, tr, asc + desc))
rule = spec.get("rule")

text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(text)
cy = y
for i, (ln, f, tr, lh) in enumerate(items):
    cx = x0
    for ch in ln["text"]:                                  # manual tracking (letter spacing)
        d.text((cx, cy), ch, font=f, fill=tuple(ln.get("color", [255, 255, 255])) + (255,))
        cx += f.getlength(ch) + tr
    cy += lh + ln.get("gap", 14)
    if rule and rule.get("after") == i:
        cy += rule.get("gap", 20) - ln.get("gap", 14)
        d.rectangle([x0, cy, x0 + rule["width"], cy + rule["height"]], fill=tuple(rule.get("color", [255, 255, 255])) + (255,))
        cy += rule["height"] + rule.get("gap", 20)
block_bottom = cy

# soft shadow for legibility on bright backgrounds
alpha = np.asarray(text)[..., 3]
sh = Image.fromarray((alpha * 0.55).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(sh)
shadow = shadow.transform((W, H), Image.AFFINE, (1, 0, -2, 0, 1, -3))

# gradient band: transparent above the block, darker towards the block, fading out below it
yy = np.arange(H, dtype=np.float32)
top, bot = y - 260, block_bottom + 220
a = np.clip((yy - top) / (y - top), 0, 1) * np.clip((bot - yy) / (bot - block_bottom), 0, 1)
a = (a * a * (3 - 2 * a)) * spec.get("band", 0.62) * 255
band = np.zeros((H, W, 4), np.uint8); band[..., 3] = a[:, None].astype(np.uint8)

img = Image.alpha_composite(Image.fromarray(band, "RGBA"), shadow)
img = Image.alpha_composite(img, text)
img.save(out)
print(f"{out}: text block y={y}..{block_bottom}")
