# Video Ucapan 9:16 (Reels / TikTok / Status)

Menjana video potret **1080×1920** daripada rakaman + foto majlis, dengan teks ucapan beranimasi dan
**muzik latar asli** (disintesis, tiada hak cipta pihak ketiga → tidak disekat/dibisukan oleh Facebook,
Instagram atau TikTok). Semuanya perisian sumber terbuka: **FFmpeg**, **Python + NumPy + Pillow**, dan fon
lesen **SIL Open Font License** (Playfair Display, Montserrat, Great Vibes).

> Rakaman, foto dan video siap **tidak** disimpan dalam repo ini (repo awam). Hanya skrip dan storyboard.

## Fail

| Fail | Fungsi |
|---|---|
| `storyboard.json` | Susunan syot (klip/foto, masa, crop, gerakan kamera, gred warna) dan kad teks |
| `render.py` | Enjin render: latar + larut silang + gred + teks beranimasi → MP4 |
| `music.py` | Muzik latar piano lembut (D major, 70 BPM), disintesis dengan NumPy |
| `fetch_fonts.sh` | Muat turun fon OFL dari repo rasmi `google/fonts` |

## Cara guna

```bash
video-ucapan/fetch_fonts.sh work/fonts                       # sekali sahaja
python3 video-ucapan/music.py work/music_raw.wav 53.5        # panjang = "duration" dalam storyboard
python3 video-ucapan/render.py video-ucapan/storyboard.json FOLDER_SUMBER work/fonts \
        work/music_raw.wav output/video.mp4

# semak reka bentuk dahulu tanpa render penuh (PNG pada masa tertentu, dalam saat):
python3 video-ucapan/render.py video-ucapan/storyboard.json FOLDER_SUMBER work/fonts \
        --preview 3,11,28.5,48 work/prev/p
```

`FOLDER_SUMBER` = folder berisi fail asal (nama fail seperti dalam `storyboard.json`), contohnya folder
Google Drive yang dimuat turun.

## Mengubah storyboard

- **Syot**: `src` (nama fail), `start`/`end` (masa dalam video siap, saat). Syot bersebelahan mesti bertindih
  **0.6 s** (tempoh larut silang). Klip video: `in` = saat mula dalam klip asal.
- **Crop / Ken Burns**: `from` → `to`, setiap satu `[cx, cy, lebar]` dalam piksel sumber (tinggi = lebar × 16/9).
  Klip mendatar (1920×1080) **wajib** ada `from`/`to` supaya dipotong ke 9:16.
- **Gred**: `grade: {gain, gamma, sat}` per syot (contoh `gamma: 1.08` = midtone lebih pekat).
- **Kad teks**: `start`/`end`, `y` (kedudukan tengah blok), `stagger` (sela antara perkataan).
  Teks dalam `{kurungan}` diwarnakan **emas**; ` ` = jarak tidak putus (contoh `Allah SWT`).
  Baris dibalut automatik supaya panjang baris seimbang.
- **Fon**: `serif` (Playfair Display), `serif_italic`, `sans` (Montserrat), `script` (Great Vibes);
  `weight` 100–900 untuk fon berubah (variable font).

## Output

H.264 High 4.1 (8-bit 4:2:0, BT.709, didither dari 16-bit), 1080×1920, 30 fps CFR, AAC 192 kbps 48 kHz,
kenyaringan audio **−15 LUFS / −1.5 dBTP**, `+faststart` — sedia untuk dimuat naik ke Facebook, Instagram,
TikTok dan WhatsApp. Teks diletak dalam zon selamat (tidak dilindungi butang/kapsyen aplikasi).
