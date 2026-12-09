"""Sediakan aset untuk animasi daripada imej sumber dalam assets/src/ dan kandungan assets/kandungan.json.

Masukan (letak sendiri, TIDAK di-commit kerana repo awam):
  assets/src/main.jpg        poster utama (sisi kiri/kanan yang kabur dibuang automatik)
  assets/src/1.jpg .. 4.jpg  empat gambar yang akan "slide in"
  assets/kandungan.json      teks & kotak potongan (salin daripada kandungan.contoh.json)

Keluaran: assets/build/
  utama.png    potret besar (tepi dilembutkan, alfa)
  sasaran.png  potret yang akan ditanda X
  potret2.png  potret kedua dalam poster
  jalur.png    jalur bawah poster
  photoN.jpg   empat gambar, orientasi dibetulkan
  grain.png    tekstur bijian filem
  meta.js      saiz imej;  kandungan.js  teks untuk enjin animasi

Wajah TIDAK diubah: hanya dipotong dan dibesarkan (Lanczos) — tiada AI/GAN.
Guna:  python3 -I prepare_assets.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "src")
OUT = os.path.join(HERE, "assets", "build")
UP = 4  # faktor pembesaran poster


def detect_poster(img: Image.Image):
    """Cari lajur kiri/kanan bahagian poster yang tajam (sisi kiri/kanan hanyalah latar kabur)."""
    g = np.asarray(img.convert("L"), dtype=np.float32)
    energy = np.abs(np.diff(g, axis=1)).mean(axis=0)
    w = energy.size
    thr = 0.35 * float(np.median(energy[w // 3: 2 * w // 3]))
    sharp = np.where(energy > thr)[0]
    left, right = int(sharp.min()) + 1, int(sharp.max()) + 1
    if right - left < w * 0.3:  # tiada latar kabur yang jelas: guna imej penuh
        left, right = 0, w
    return left, 0, right, img.height


def feather(img: Image.Image, left=0.0, right=0.0, top=0.0, bottom=0.0) -> Image.Image:
    """Tambah saluran alfa yang pudar di tepi (nilai = pecahan lebar/tinggi)."""
    w, h = img.size

    def ramp(v, frac):
        return np.clip(v / frac, 0, 1) if frac else np.ones_like(v)

    xs, ys = np.linspace(0, 1, w), np.linspace(0, 1, h)
    a = np.outer(ramp(ys, top) * ramp(1 - ys, bottom), ramp(xs, left) * ramp(1 - xs, right))
    a = a * a * (3 - 2 * a)  # smoothstep
    out = img.convert("RGBA")
    out.putalpha(Image.fromarray((a * 255).astype(np.uint8), "L"))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(HERE, "assets", "kandungan.json"), encoding="utf-8") as f:
        k = json.load(f)
    boxes = k["kotak_potong"]

    main_img = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "main.jpg"))).convert("RGB")
    box = detect_poster(main_img)
    poster = main_img.crop(box)
    meta = {"poster_crop": box, "poster_size": poster.size}

    big = poster.resize((poster.width * UP, poster.height * UP), Image.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=2))

    def cut(name):
        x0, y0, x1, y1 = boxes[name]
        x1, y1 = min(x1, poster.width), min(y1, poster.height)
        return big.crop((x0 * UP, y0 * UP, x1 * UP, y1 * UP))

    feather(cut("utama"), left=0.16, right=0.22, top=0.1, bottom=0.2).save(os.path.join(OUT, "utama.png"))
    cut("sasaran").save(os.path.join(OUT, "sasaran.png"))
    cut("potret2").save(os.path.join(OUT, "potret2.png"))
    feather(cut("jalur"), top=0.28).save(os.path.join(OUT, "jalur.png"))

    sizes = {}
    for name in ("utama", "sasaran", "potret2", "jalur"):
        sizes[name] = Image.open(os.path.join(OUT, f"{name}.png")).size
    for i in range(1, 5):
        im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f"{i}.jpg"))).convert("RGB")
        im.save(os.path.join(OUT, f"photo{i}.jpg"), quality=95)
        sizes[f"photo{i}"] = im.size
    meta["sizes"] = sizes

    rng = np.random.default_rng(7)
    noise = rng.normal(128, 40, (512, 512)).clip(0, 255).astype(np.uint8)
    Image.fromarray(noise, "L").save(os.path.join(OUT, "grain.png"))

    with open(os.path.join(OUT, "meta.js"), "w") as f:
        f.write("window.ASSET_META = " + json.dumps(meta) + ";\n")
    page = {key: v for key, v in k.items() if key not in ("kotak_potong",) and not key.startswith("_")}
    with open(os.path.join(OUT, "kandungan.js"), "w", encoding="utf-8") as f:
        f.write("window.KANDUNGAN = " + json.dumps(page, ensure_ascii=False) + ";\n")
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
