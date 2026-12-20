# Pipeline: Video Laporan → Siri Poster (4:5)

Menukar video laporan berita (format menegak) kepada **siri poster statik** untuk Facebook/Instagram,
supaya prestasi poster boleh dibandingkan dengan video. Semuanya sumber terbuka: **FFmpeg**,
**Python + OpenCV**, **HTML/CSS** dan **Playwright (Chromium)**. Fon: **Anton** & **Poppins** (SIL OFL).

> Video, gambar dan poster hasil **tidak** disimpan dalam repo ini (repo awam). Hanya skrip & templat.
> Folder `work/` dan `output/` diabaikan oleh git.

## Aliran kerja

```bash
# 0) sekali sahaja: fon (npm) + OpenCV + Playwright (+ ImageMagick untuk eksport JPG)
cd poster-pipeline && npm install
npm i --no-save playwright && npx playwright install chromium   # jika Playwright belum ada
cd .. && pip install opencv-python-headless numpy

# 1) ekstrak & bersihkan gambar daripada video  -> work/posters/photos/*.png
poster-pipeline/extract_photos.sh VID-20261218-WA0007.mp4

# 2) render poster (PNG 2160x2700)              -> output/posters/*.png
node poster-pipeline/render.js output/posters            # --only 1,3  untuk render sebahagian

# 3) eksport JPG sedia Facebook (1638x2048)      -> output/posters/facebook/*.jpg
poster-pipeline/export_facebook.sh output/posters
```

## Fail

| Fail | Fungsi |
|---|---|
| `posters.html` | 8 poster (satu `<section class="poster">` setiap satu). Ubah teks, warna & susun atur di sini |
| `render.js` | Playwright: render setiap poster pada `deviceScaleFactor` 2 → PNG, semak fon dimuatkan |
| `enhance_still.py` | Bina semula gambar pegun daripada banyak frame video (penjajaran ECC + median) |
| `extract_photos.sh` | Masa & kawasan potongan bagi setiap gambar dalam video Laporan Khas Kayu Madang |
| `export_facebook.sh` | PNG → JPG 1638×2048, kroma 4:4:4 |

## Kenapa gambar "dibina semula", bukan screenshot

Video WhatsApp hanya 576×1024 dan dimampatkan (≈650 kbps). Satu screenshot akan penuh blok mampatan
dan zarah animasi. `enhance_still.py` mengambil 17–35 frame bagi gambar yang sama, menjajarkannya
(termasuk zum perlahan "Ken Burns", skala sehingga 1.04×), kemudian mengambil **median** setiap piksel:
artifak mampatan, hingar dan zarah animasi hilang, butiran sebenar kekal. **Tiada AI generatif**,
jadi tiada butiran palsu ditambah pada gambar berita. Jika gambar asal resolusi tinggi ada, letakkan
sahaja dalam `work/posters/photos/` dengan nama yang sama (`smoke.png`, `heap.png`, `aerial.png`,
`sepanggar.png`) dan render semula.

## Reka bentuk

- Kanvas 1080×1350 (4:5, ruang paling besar dalam suapan mudah alih), dirender 2× untuk teks tajam.
- Identiti visual sama seperti video: navy, label merah **LAPORAN KHAS**, sorotan kuning, tajuk Anton.
- Setiap poster boleh berdiri sendiri (jenama, tajuk, sumber) tetapi bernombor 01–08 sebagai siri.
- Setiap fakta mengekalkan sumber yang dipetik dalam video; poster 08 mengandungi senarai sumber penuh
  dan penafian "Kandungan Warisan Portal, media Parti Warisan".
