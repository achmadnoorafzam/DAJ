# Video Sorotan Majlis: Charity Gala 2.0 (16:9 & 9:16)

Skrip ini menghasilkan video sorotan majlis yang profesional daripada gambar dan klip telefon secara automatik:
muzik latar asli, kesan bunyi, grafik emas beranimasi, gred warna dan peralihan sinematik, dalam dua format.
Semuanya menggunakan perisian sumber terbuka: **Python** (NumPy, OpenCV, Pillow), **FFmpeg** dan **FluidSynth**.

> Video, gambar dan fail kerja **tidak** disimpan dalam repo ini (repo awam). Hanya skrip.
> Jangan commit ID fail Google Drive juga: fail itu dikongsi melalui pautan.

## Hasil

| Versi | Resolusi | Panjang | Kegunaan |
|---|---|---|---|
| 16:9 | 1920×1080, 30 fps | 2:18 | Suapan Facebook, YouTube, skrin LED/TV |
| 9:16 | 1080×1920, 30 fps | 2:18 | Reels Facebook/Instagram, TikTok, Status WhatsApp, Stories |

- **Video:** H.264 High 4.2, dua laluan 10 Mb/s, BT.709, `+faststart` (terus main ketika distrim).
- **Audio:** muzik asli, AAC 192 kb/s, **−14 LUFS**, puncak sebenar **−1.5 dBTP** (standard kenyaringan media sosial).
- Audio asal klip telefon **dibisukan** kerana mengandungi muzik tarian berhak cipta.
- Teks dalam versi 9:16 diletakkan dalam zon selamat Reels/TikTok (tidak dilindungi butang dan kapsyen di bawah).

## Struktur cerita (ikut bar muzik, 88 BPM, 1 bar = 2.727 s)

| Bar | Masa | Babak |
|---|---|---|
| 1–4 | 0:00–0:11 | Kad tajuk: nama majlis (BM / 中文 / English), tarikh, tempat |
| 5–10 | 0:11–0:27 | Suasana dewan: klip video, pentas, poster rasmi + maklumat majlis |
| 11–12 | 0:27–0:33 | **Kad nama tetamu**, tepat pada hentakan muzik (riser + boom) |
| 13–28 | 0:33–1:16 | Meja VIP, jamuan, ucapan, skrin hari lahir YM Tengku Puteri |
| 29–36 | 1:16–1:38 | Tarian singa, persembahan, klip video, gendang (irama taiko) |
| 37–44 | 1:38–2:00 | Klimaks: majlis anugerah (muzik naik dari D major ke E major) |
| 45–49 | 2:00–2:18 | Penutup: nama tetamu, tagline 以爱同行 / *Together for Love*, fade out |

Setiap babak bermula tepat pada garis bar, jadi potongan gambar jatuh pada rentak muzik.

## Fail

| Fail | Fungsi |
|---|---|
| `compose.py` | Gubah muzik asli dalam bentuk MIDI (piano, strings, koto, seruling, koir, taiko, timpani, harp …) |
| `sfx.py` | Sintesis kesan bunyi (whoosh, swish, boom, riser, shimmer) pada titik suntingan |
| `mix.py` | Campur + mastering: EQ, kompresor, `loudnorm` dua laluan (−14 LUFS), limiter, fade |
| `engine.py` | Enjin grafik: gred warna, Ken Burns, teks emas, partikel, bokeh, light leak, bloom, grain |
| `scenes.py` | Jenis babak (foto penuh, split, kad, kad potret, klip), kapsyen, peralihan, garis masa |
| `gala.py` | **Senarai suntingan** majlis ini untuk 16:9 (`build_169`) dan 9:16 (`build_916`) |
| `render.py` | Render video (atau imej pratonton) |
| `render_par.sh` | Render selari mengikut bahagian (chunk) |
| `enc_delivery.sh` | Encode akhir dua laluan untuk dimuat naik |
| `buat_video.sh` | Jalankan semua langkah dari awal |
| `fetch_fonts.sh` | Muat turun fon OFL (Cinzel, Cormorant Garamond) |
| `tools/dedupe.py` | Cari gambar pendua (WhatsApp selalu hantar gambar sama beberapa kali) guna hash persepsi |
| `tools/gridthumb.py` | Gambar kecil bergrid 10% untuk memilih titik fokus crop (`KB(fx, fy, …)`) |
| `tools/audio_report.py` | Graf kenyaringan + spektrogram untuk menyemak campuran audio |

## Cara guna

```bash
# 1. Keperluan (Ubuntu/Debian)
sudo apt install ffmpeg fluidsynth fluid-soundfont-gm fonts-montserrat fonts-noto-cjk
python3 -m venv venv && venv/bin/pip install numpy opencv-python-headless pillow mido scipy matplotlib

# 2. Fon
./fetch_fonts.sh

# 3. Letak gambar dan klip dalam media/ (atau set GALA_SRC=/laluan/ke/folder)

# 4. Pratonton imej pegun (semak crop dan teks sebelum render panjang)
venv/bin/python render.py stills --layout 916 --times 6,29.5,57.5,101 --dir pratonton --scale 0.5

# 5. Ujian pantas (2 saat), kemudian versi penuh
FRAMES=60 PYTHON=venv/bin/python ./buat_video.sh 169 2
PYTHON=venv/bin/python ./buat_video.sh semua 4
```

Masa render lebih kurang 10–15 minit setiap versi dengan 4 CPU. Setiap proses render guna lebih kurang 1.3 GB RAM
termasuk pengekod ffmpeg (gambar hanya dimuatkan apabila babaknya diperlukan); kurangkan bilangan proses pada pelayan
yang RAM-nya kecil.

### Guna semula untuk majlis lain

1. `tools/dedupe.py media/` untuk buang gambar pendua; `tools/gridthumb.py` untuk pilih titik fokus.
2. Ubah `gala.py`: teks (tajuk, nama tetamu, tarikh, tempat), senarai gambar setiap babak, dan titik fokus
   `KB(fx, fy, zoom_mula, zoom_akhir)`.
3. Jika panjang video berubah, ubah struktur bar dalam `compose.py` dan `sfx.py` juga supaya muzik, kesan bunyi
   dan potongan kekal selari.

## Teknik (ringkas)

- **Gred warna automatik** setiap gambar: levels ikut persentil, gamma ke median 0.38, *clarity* (kontras setempat),
  lengkung S, bayang hangat.
- **Ken Burns** daripada sumber pra-skala (zoom maksimum = 1:1 piksel), jadi gambar tidak kabur kerana dibesarkan.
- **Teks**: gradien emas, bayang lembut, *glow*, dan sinaran cahaya melintasi nama tetamu. Fon Montserrat (label),
  Cinzel (nama), Cormorant Garamond (italik), Noto Serif CJK (tulisan Cina).
- **Peralihan**: dissolve, light leak, flash (serentak dengan boom), push dengan kabur gerakan, zoom jejari,
  panel yang meluncur masuk.
- **Kemasan**: bloom, vignette, film grain, dither ke 8-bit (tiada *banding* pada gradien gelap).
- **Kapsyen 9:16**: diletakkan supaya tidak menutup wajah sesiapa; jalur gelap setempat digunakan apabila kapsyen
  berada di tengah bingkai.

## Hak cipta & privasi

- Muzik digubah di sini (`compose.py`) dan tiada bahan muzik pihak ketiga. Soundfont FluidR3_GM (lesen MIT).
  Fon: SIL Open Font License (Cinzel, Cormorant Garamond, Montserrat, Noto Serif CJK).
- Nama tetamu dipaparkan pada **kad teks**, bukan sebagai label pada wajah seseorang dalam gambar. Untuk menambah
  label nama pada gambar, pastikan dahulu gambar mana yang menunjukkan orang itu, kemudian tambah `Caption` pada
  babak tersebut dalam `gala.py`.
