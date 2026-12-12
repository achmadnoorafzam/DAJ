# video-story — penyusun video cerita 9:16

Skrip untuk membina video menegak **1080×1920 (9:16)** yang bercerita, daripada gambar
kamera + klip telefon, dengan **muzik latar asli** (dijana sendiri: tiada risiko tuntutan
hak cipta di Facebook/Instagram/TikTok).

- Skrin penuh, **tanpa bingkai/border**: setiap skrin ialah 1 gambar potret, **atau**
  2 gambar landskap disusun atas–bawah (1080×960 setiap satu), **atau** klip video 9:16.
- Gerakan kamera perlahan (Ken Burns) pada gambar, peralihan larut-silang yang jatuh tepat pada rentak muzik.
- Teks elegan (fon OFL) dengan bayang lembut, tanpa kotak di belakang teks.
- Audio: muzik + bunyi suasana klip (perlahan) + audio *live* pilihan (cth. nyanyian), dinormalkan ke **−14 LUFS / −1.5 dBTP**.
- Output: H.264 High, 30 fps, yuv420p BT.709, AAC 192k, `+faststart` (sedia untuk dimuat naik).

> **Privasi:** repo ini awam. Jangan commit media, storyboard sebenar (nama, tarikh, lokasi)
> atau pautan Drive. Simpan semua itu di luar repo; `.gitignore` sudah mengabaikan
> `*.mp4`, `*.wav`, `output/` dan `work/`.

## Keperluan (semua percuma & sumber terbuka)

```bash
sudo apt install ffmpeg python3-pip
pip install numpy scipy pillow opencv-python-headless pyloudnorm fonttools brotli

# fon (lesen OFL) daripada pakej npm @fontsource, tukar WOFF2 -> TTF
mkdir -p fonts/gv fonts/cg && cd fonts
npm pack @fontsource/great-vibes @fontsource/cormorant-garamond
tar xzf fontsource-great-vibes-*.tgz -C gv && tar xzf fontsource-cormorant-garamond-*.tgz -C cg
python3 - <<'EOF'
from fontTools.ttLib import TTFont
for src, dst in [("gv/package/files/great-vibes-latin-400-normal.woff2", "GreatVibes-Regular.ttf"),
                 ("cg/package/files/cormorant-garamond-latin-500-normal.woff2", "CormorantGaramond-Medium.ttf"),
                 ("cg/package/files/cormorant-garamond-latin-500-italic.woff2", "CormorantGaramond-MediumItalic.ttf"),
                 ("cg/package/files/cormorant-garamond-latin-600-normal.woff2", "CormorantGaramond-SemiBold.ttf")]:
    f = TTFont(src); f.flavor = None; f.save(dst)
EOF
```

## Langkah

1. **Muzik latar** (D major, 72 BPM; 1 rentak = 0.833 s, 1 bar = 3.333 s):

   ```bash
   python3 music.py - work/muzik      # -> work/muzik_utama.wav + work/muzik_penutup.wav
   ```

   Pelan lalai: `utama` = 22 bar (73.3 s), `penutup` = 5 bar (16.7 s + gema).
   Boleh beri pelan JSON sendiri sebagai argumen pertama (format sama dengan `PLAN_LALAI` dalam `music.py`).

2. **Storyboard** — salin `contoh_storyboard.json` ke luar repo dan isi. Jenis babak:

   | `type`   | Kegunaan | Medan utama |
   |----------|----------|-------------|
   | `clip`   | klip video 9:16 | `src`, `in` (saat mula), `beats` atau `dur`, `crop` [x,y,w,h] pilihan, `audio`: `ambient` (lalai) / `live` / `none` |
   | `photo`  | 1 gambar potret skrin penuh | `src`, `rotate` (90 jika potret disimpan mengiring), `kb` |
   | `stack`  | 2 gambar landskap atas–bawah | `top`, `bottom` (setiap satu `src` + `kb`) |
   | `freeze` | kad penutup: bingkai klip dikaburkan/digelapkan | `src`, `at`, `blur`, `grade`, `zoom` |

   `kb` (Ken Burns): `cx`/`cy` titik tengah (0–1), `z0`→`z1` zum (cth. 1.0→1.06).
   `trans` = tempoh peralihan ke babak seterusnya (lalai 0.5 s).
   Kapsyen: `lines` (gaya `label`, `title`, `story`, `script`, `small`), `y` (tengah blok, piksel),
   `t0`/`t1` (saat dalam babak), `scrim` (gelap lembut di belakang teks, 0 = tiada).

3. **Pratonton** (cepat, tiada encode):

   ```bash
   python3 render.py storyboard.json out.mp4 --preview sheet.jpg --stills stills/
   ```

4. **Render penuh**:

   ```bash
   python3 render.py storyboard.json output/video_9x16.mp4
   ```

## Panduan susun letak 9:16

- Elakkan teks di ~190 px atas, ~330 px bawah dan ~120 px kanan (butang & kapsyen aplikasi).
- Baris teks ≤ ~860 px lebar (gaya `story` 64 px ≈ 30 aksara).
- Potret kamera (EXIF orientation 1 tetapi imej mengiring) perlukan `"rotate": 90`.
