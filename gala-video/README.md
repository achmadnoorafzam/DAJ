# Video Sorotan Majlis: Charity Gala 2.0 (16:9, 9:16 & 9:16 v2)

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
| 9:16 v2 (penuh) | 1080×1920, 30 fps | 4:21 | Reels/TikTok: seluruh majlis, majlis anugerah dan ucapan penerima ([Versi 2](#versi-2-916-penuh-majlis--anugerah--ucapan)) |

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

## Versi 2: 9:16 penuh (majlis + anugerah + ucapan)

Versi ini menggabungkan dua folder gambar: `media/` (suasana majlis) dan `media2/` (majlis anugerah dan detik
penting malam itu). Ia dibuat khas untuk skrin menegak:

- **Gambar landskap tidak di-crop.** Setiap gambar dipaparkan utuh dalam kad berbingkai emas. Dua gambar landskap
  disusun atas-bawah pada skrin 9:16, dengan versi kabur gambar yang sama sebagai latar (`Gallery`).
- **Ucapan penerima, kata demi kata**, pada 15 kad. Setiap kad memaparkan satu gambar majlis yang utuh dengan teks
  di bawahnya. Baris dipecah secara seimbang dan frasa penting diwarnakan emas (`QuoteCard`).
- Tajuk kecil "UCAPAN PENGHARGAAN" kekal di bahagian atas sepanjang ucapan, di luar zon butang Reels/TikTok.
- Muzik digubah mengikut panjang baharu: iringan bahagian ucapan lebih tenang, kemudian naik pada ayat terakhir.
- Gambar yang hampir sama (pendua) tidak diulang.

| Bar | Masa | Babak |
|---|---|---|
| 1–12 | 0:00–0:33 | Kad tajuk, suasana dewan, poster rasmi, kad nama tetamu |
| 13–28 | 0:33–1:16 | Ketibaan tetamu (karpet merah), meja VIP, jamuan, sambutan hari lahir YM Tengku Puteri |
| 29–36 | 1:16–1:38 | Tarian singa, persembahan, majlis potong kek |
| 37–44 | 1:38–2:00 | Majlis anugerah: klip dan gambar di pentas (muzik naik dari D major ke E major) |
| 45–51 | 2:00–2:19 | Kad TAHNIAH: nama penerima dan anugerah (English / 中文), sijil, plak |
| 52–53 | 2:19–2:25 | Kad pembuka ucapan |
| 54–89 | 2:25–4:03 | Ucapan penghargaan (15 kad) |
| 90–94 | 4:03–4:21 | Penutup: nama, anugerah, tarikh dan tempat, tagline, hashtag |

### Teks ucapan (tidak disimpan dalam repo)

Teks ucapan dibaca daripada fail JSON tempatan, sama seperti gambar: `media2/ucapan_v2.json`, atau set
`GALA_UCAPAN=/laluan/ke/fail.json`. Fail `ucapan*.json` diabaikan oleh `.gitignore`.

```json
{
  "kad": [
    {"foto": "0137", "separuh_bar": 3, "teks": "Ayat pertama *ditonjolkan*.\nBaris kedua ..."},
    {"foto": "0132", "separuh_bar": 3, "teks": "Ayat seterusnya ..."}
  ],
  "hashtag": ["#Satu  #Dua", "#Tiga"]
}
```

- `foto`: nombor gambar yang dipaparkan bersama petikan (`IMG-20261219-WA0137.jpg` → `"0137"`).
- `separuh_bar`: tempoh petikan dalam separuh bar (1.36 s). Jumlah semua kad mesti **72** (36 bar), kerana muzik
  bahagian ucapan ditulis untuk panjang itu. Skrip berhenti dengan mesej yang jelas jika jumlahnya lain.
- `teks`: petikan kata demi kata. `*...*` = warna emas, `\n` = baris baharu. Untuk bacaan yang selesa, beri
  setiap petikan masa yang cukup: lebih kurang 12–16 aksara sesaat.

## Bingkai foto (4:5 untuk Facebook/Instagram)

`bingkai_foto.py` membaiki gambar majlis dan meletakkannya dalam bingkai yang sama tema dengan video: latar maroon
(CRIMSON → DEEP), teks emas bergradien, bokeh dan debu emas, garis bingkai berganda dengan hiasan berlian.
Teks bingkai ikut susunan kad tajuk video dan kain rentang pentas:
- **Atas:** nama majlis dalam BM, 中文 dan English (MAJLIS MAKAN MALAM AMAL · 慈善有爱 · 荣耀绽放 2.0 ·
  *Charity with Love · Glory in Bloom*).
- **Bawah:** sempena Sambutan Hari Lahir **YM Tengku Puteri Rosmawini** & Majlis Anugerah Kehormatan
  Antarabangsa, diikuti tarikh dan tempat.

| Output | Saiz | Catatan |
|---|---|---|
| `Bingkai_NN_<nama>.jpg` (potret) | 2160×2700 (4:5) | 2× saiz suapan Facebook/Instagram (1080×1350), gambar 3:4 penuh tanpa crop |
| `Bingkai_NN_<nama>.jpg` (landskap) | 2700×2160 (5:4) | gambar 4:3 penuh tanpa crop |
| `Foto_Dibaiki_<nama>.jpg` | resolusi asal | gambar dibaiki tanpa bingkai |
| `Templat_Bingkai_4x5_2160x2700.png` | 2160×2700 | templat kosong; tingkap lutsinar **x=360 y=390, 1440×1920** (3:4) |

- **Pilih gambar unik dahulu.** `tools/dedupe.py` (hash persepsi) mengumpulkan gambar yang hampir sama.
  Kemudian semak dengan mata: detik yang sama boleh dirakam beberapa kali dari sudut atau orientasi lain (contohnya
  versi landskap), dan hash tidak mengesannya. Dalam setiap kumpulan, pilih yang paling tajam dan yang ekspresinya
  terbaik.
- **Pembaikan klasik sahaja** (tiada AI generatif; wajah tidak diubah atau "dicantikkan"):
  - kurangkan hingar dan artifak JPEG (NLM; kroma pada separuh resolusi);
  - imbangan putih separa, 30% ke arah neutral, supaya suasana hangat dewan kekal;
  - dedahan dalam cahaya linear secara teredam (maksimum +0.5 EV) dengan bahu sorotan, supaya lampu dan skrin
    tidak terbakar;
  - CLAHE lembut, *clarity*, lengkung S ringan;
  - *vibrance* yang melindungi warna kulit;
  - penajaman berambang pada saiz akhir.
- **Fail output:**
  - JPEG q95, kroma 4:4:4, profil sRGB;
  - tiada metadata EXIF (GPS dan maklumat telefon dibuang);
  - boleh dihasilkan semula bait demi bait pada versi pustaka yang sama.
  - Latar (kedudukan bokeh) berbeza sedikit ikut urutan gambar dalam arahan.
- **Guna templat** dalam Canva atau Photoshop: letak gambar 3:4 di bawah templat, pada x=360 y=390 dengan saiz
  1440×1920.

```bash
venv/bin/python -I bingkai_foto.py bingkai/ --templat foto1.jpg foto2.jpg   # bingkai + foto dibaiki + templat
venv/bin/python -I bingkai_foto.py bingkai/ --sebelum-selepas foto1.jpg     # foto dibaiki sahaja
```

Untuk majlis lain, ubah teks di bahagian atas `bingkai_foto.py`: `LABEL`, `TITLE_ZH`, `TITLE_V`, `SUBTITLE`,
`DEDIC`, `HONOREE`, `AWARDS`, `DATE_SHORT` dan `VENUE`.

## Fail

| Fail | Fungsi |
|---|---|
| `compose.py` | Gubah muzik asli dalam bentuk MIDI (piano, strings, koto, seruling, koir, taiko, timpani, harp …) |
| `sfx.py` | Sintesis kesan bunyi (whoosh, swish, boom, riser, shimmer) pada titik suntingan |
| `mix.py` | Campur + mastering: EQ, kompresor, `loudnorm` dua laluan (−14 LUFS), limiter, fade |
| `engine.py` | Enjin grafik: gred warna, Ken Burns, teks emas, perenggan (baris seimbang), partikel, bokeh, light leak, bloom, grain |
| `scenes.py` | Jenis babak (foto penuh, split, kad, kad potret, klip, galeri tanpa crop, kad petikan), kapsyen, peralihan, garis masa |
| `gala.py` | **Senarai suntingan** majlis ini untuk 16:9 (`build_169`) dan 9:16 (`build_916`) |
| `gala_v2.py` | **Senarai suntingan** versi 2 (9:16 penuh: majlis, anugerah, ucapan) |
| `story_v2.py` | Peta bar versi 2, dikongsi oleh suntingan, muzik dan kesan bunyi; memuatkan teks ucapan daripada JSON tempatan |
| `compose_v2.py`, `sfx_v2.py` | Muzik dan kesan bunyi versi 2 (4:21) |
| `render.py` | Render video (atau imej pratonton) |
| `render_par.sh` | Render selari mengikut bahagian (chunk) |
| `enc_delivery.sh` | Encode akhir dua laluan untuk dimuat naik |
| `buat_video.sh` | Jalankan semua langkah dari awal |
| `buat_video_v2.sh` | Jalankan semua langkah versi 2 |
| `fetch_fonts.sh` | Muat turun fon OFL (Cinzel, Cormorant Garamond, Playfair Display) |
| `bingkai_foto.py` | Baiki gambar + bingkai foto bertema video (4:5 / 5:4) dan templat PNG ([Bingkai foto](#bingkai-foto-45-untuk-facebookinstagram)) |
| `tools/dedupe.py` | Cari gambar pendua (WhatsApp selalu hantar gambar sama beberapa kali) guna hash persepsi |
| `tools/gridthumb.py` | Gambar kecil bergrid 10% untuk memilih titik fokus crop (`KB(fx, fy, …)`) |
| `tools/audio_report.py` | Graf kenyaringan + spektrogram untuk menyemak campuran audio |
| `tools/sections_lufs.py` | Kenyaringan setiap bahagian v2 (median LUFS jangka pendek), untuk mengimbangi muzik dengan babak |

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

# 6. Versi 2: gambar folder kedua dalam media2/ (atau GALA_SRC2), teks ucapan dalam media2/ucapan_v2.json
venv/bin/python render.py stills --layout 916v2 --times 20,125,135,170 --dir pratonton --scale 0.5
FRAMES=60 PYTHON=venv/bin/python ./buat_video_v2.sh 2
PYTHON=venv/bin/python ./buat_video_v2.sh 4
```

Masa render lebih kurang 10–15 minit setiap versi dengan 4 CPU (versi 2: lebih kurang 20 minit). Setiap proses render guna lebih kurang 1.3 GB RAM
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
  Fon: SIL Open Font License (Cinzel, Cormorant Garamond, Playfair Display, Montserrat, Noto Serif CJK).
- Teks ucapan versi 2 tidak disimpan dalam repo ini: ia milik penuturnya dan dibaca daripada fail tempatan.
- Nama tetamu dipaparkan pada **kad teks**, bukan sebagai label pada wajah seseorang dalam gambar. Untuk menambah
  label nama pada gambar, pastikan dahulu gambar mana yang menunjukkan orang itu, kemudian tambah `Caption` pada
  babak tersebut dalam `gala.py` atau `gala_v2.py`.
