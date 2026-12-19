import sys
from PIL import Image, ImageOps, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
im.thumbnail((620, 620), Image.LANCZOS)
d = ImageDraw.Draw(im)
w, h = im.size
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
for k in range(1, 10):
    x = w * k / 10; y = h * k / 10
    d.line([(x, 0), (x, h)], fill=(0, 255, 255), width=1)
    d.line([(0, y), (w, y)], fill=(0, 255, 255), width=1)
    d.text((x + 2, 2), str(k * 10), fill=(255, 255, 0), font=f)
    d.text((2, y + 2), str(k * 10), fill=(255, 255, 0), font=f)
d.rectangle([0, h - 22, 90, h], fill=(0, 0, 0)); d.text((4, h - 19), src.split('WA')[-1][:4], fill=(255, 255, 255), font=f)
im.save(out, quality=90)
