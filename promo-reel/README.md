# Video Reels 9:16 profesional — "Ambil Peduli"

Menukar rakaman telefon mentah + poster kempen menjadi video promosi menegak **1080×1920** yang sedia
dimuat naik ke Facebook/Instagram Reels, TikTok, YouTube Shorts dan WhatsApp Status. Semuanya sumber
terbuka: **FFmpeg + Python (NumPy, Pillow)**. Tiada perisian berbayar, tiada muzik berhak cipta.

> Video, poster dan audio **tidak** disimpan dalam repo ini (repo awam). Hanya skrip & konfigurasi.

## Hasil

| Perkara | Nilai |
|---|---|
| Format | MP4, H.264 High 8-bit 4:2:0, BT.709, 1080×1920, 30 fps CFR, `+faststart` |
| Audio | AAC 192 kbps 48 kHz stereo, **−14 LUFS**, puncak sebenar ≤ **−1.5 dBTP** |
| Panjang | 40.8 s (68 rentak × 0.6 s) |
| Muzik | Gubahan asli, disintesis dalam NumPy → bebas tuntutan hak cipta |

## Struktur video (lihat `ambil-peduli.json`)

| Masa | Kandungan | Kesan |
|---|---|---|
| 0.0–3.6 s | **Hook**: pandangan ke kamera, gerak perlahan 0.5× | Tajuk "Ambil Peduli" + sapuan berus merah/biru + pil "SEPANGGAR" |
| 3.6–18.0 s | Tiba, buka kasut, masuk rumah, duduk & berbual | Kapsyen: *Turun Padang*, *Ziarah Mesra*, *Mendengar* |
| 18.0–25.2 s | Ramp laju 1× → 0.5× ke senyuman warga | Kapsyen *Prihatin*; muzik 'breakdown' tanpa dram |
| 25.2–34.8 s | Rumah seterusnya, berjalan keluar ke cahaya | Peralihan *whip*; kapsyen *Terus Melangkah* |
| 34.8–40.8 s | **Kad penutup**: poster + #AmbilPeduli | *Whiteout*, zum poster, kilauan cahaya, jalur navy |

Setiap potongan jatuh tepat pada rentak muzik 100 BPM (18 frame setiap rentak).

## Cara guna

Keperluan: FFmpeg dengan `libx264`, `libvidstab` dan `libzimg` (pakej `ffmpeg` Ubuntu/Debian sudah ada
semuanya), Python 3 dengan NumPy dan Pillow. Di VPS Ubuntu: `sudo apt install ffmpeg python3-numpy python3-pil`.

```bash
# sekali sahaja: fon (SIL Open Font License) dimuat turun ke promo-reel/fonts/
promo-reel/fetch_fonts.sh

# bina semuanya (syot -> muzik -> mastering -> susun & encode)
promo-reel/build.sh rakaman.mp4 poster.jpg kerja/ output/DAJ_AmbilPeduli_Reels_9x16.mp4
```

Peringkat secara manual:

```bash
python3 -I promo-reel/shots.py   promo-reel/ambil-peduli.json rakaman.mp4 kerja/ [id_syot ...]
python3 -I promo-reel/music.py   promo-reel/ambil-peduli.json kerja/music_raw.wav
python3 -I promo-reel/master.py  kerja/music_raw.wav kerja/music_master.wav
python3 -I promo-reel/compose.py promo-reel/ambil-peduli.json kerja/ poster.jpg hasil.mp4 --audio kerja/music_master.wav

# pratonton pantas (PNG) pada saat tertentu, dengan zon selamat Reels ditanda merah
python3 -I promo-reel/compose.py promo-reel/ambil-peduli.json kerja/ poster.jpg pratonton/ --stills 1.5,6,22,40 --safezones

# gambar cover Reels / thumbnail iklan (frame tajuk pada 3.0 s, PNG 1080x1920)
python3 -I promo-reel/compose.py promo-reel/ambil-peduli.json kerja/ poster.jpg cover/ --stills 3.0
```

## Menukar teks / syot

Semua teks atas skrin ada dalam `ambil-peduli.json` — tukar dan jalankan `compose.py` semula (±4 minit);
syot tidak perlu diproses semula.

- `title.script`, `title.pill` — tajuk pembuka
- `captions[].kicker`, `captions[].lines`, `start_beat`/`end_beat` — kapsyen (1 rentak = 0.6 s)
- `endcard.hashtag`, `endcard.sub` — teks kad penutup
- `shots[]` — `src_in` (saat dalam rakaman asal), `beats` (panjang), `speed` (0.5 = gerak perlahan,
  atau senarai `[rentak, laju]` untuk ramp), `stabilize`, `push` (zum perlahan)
- `transitions[]` — `flash`, `dissolve`, `whip`, `whiteout`

Jika `shots[]` atau `bpm` ditukar, jalankan `shots.py` dan `music.py` semula juga, dan `facetrack.py` untuk
syot yang mukanya dikaburkan (lihat di bawah).

## Privasi: muka pesakit dikaburkan

Muka pesakit dikaburkan pada **setiap frame** yang memaparkannya (syot `inside`, `seated`, `laugh`, `listen`,
`warm`), termasuk frame peralihan *dissolve* dan *whip*. Kedudukan kepala dijejak dengan `facetrack.py`
(korelasi silang ternormal, dua hala antara titik mula) dan disimpan dalam `ambil-peduli.blur.json`.
`compose.py` kemudian mengaburkan elips di sekeliling kepala dengan kabur Gaussian yang kuat (ciri muka
hilang sepenuhnya) dan pinggir lembut, sebelum peralihan dan grafik ditambah.

Jika syot tersebut diubah (`src_in`, `speed`, `beats`), atau untuk mengaburkan orang lain, jejak semula:

```bash
# SYOT[:LABEL]  T:CX,CY,RX,RY = saat dalam video akhir : pusat kepala, separuh lebar & tinggi (piksel 1080x1920)
python3 -I promo-reel/facetrack.py promo-reel/ambil-peduli.json kerja/ listen 21.7:235.5,466.5,100,148
# orang kedua dalam syot yang sama: tambah label, cth. SYOT:2 T:CX,CY,RX,RY
# WAJIB semak sebelum render akhir
python3 -I promo-reel/compose.py promo-reel/ambil-peduli.json kerja/ poster.jpg semak/ --stills 18.5,21.7,24.9
```

Koordinat boleh dibaca daripada gambar `--stills` dengan mana-mana editor imej. Titik mula yang disimpan
dalam `ambil-peduli.blur.json` (`seeds`) membolehkan jejakan diulang dengan hasil yang sama.

## Apa yang dibuat pada rakaman

| Masalah asal | Pembaikan |
|---|---|
| 720×1280, kurang tajam | Lanczos ke 1080×1920 + Contrast Adaptive Sharpening (`cas`) |
| Goyang (rakaman berjalan) | vid.stab dua laluan, zum statik optimum (tiada tepi hitam) |
| Bilik gelap, cahaya tingkap dari belakang | Dedahan adaptif per-frame (keluk yang sama dengan `video-pipeline/tonemap.py`), hanya dalam babak yang sama |
| Dinding hijau "neon" | Ketepuan terpilih: hijau −20%, sian −8%, warna kulit dilindungi |
| Fade-in hitam CapCut (0–0.6 s) & klip kabur di hujung | Tidak digunakan |
| 60 fps | Gerak perlahan sebenar 0.5× (setiap frame asli), selebihnya 30 fps |
| Audio senyap sepenuhnya (−91 dB) | Muzik + kesan bunyi asli |
| Muka pesakit kelihatan | Dikaburkan pada setiap frame (jejakan automatik, disemak frame demi frame) |

## Muzik

`music.py` menggubah dan mensintesis lagu baharu setiap kali dijalankan (benih rawak tetap → hasil sama):
piano aditif, pad 'strings', bes (dengan harmonik supaya kedengaran di pembesar suara telefon), kick, clap,
shaker, riser, impact dan whoosh yang diselaraskan dengan peralihan video. Kord D–A–Bm–G (I–V–vi–IV),
100 BPM. Kerana tiada sampel atau lagu orang lain, video tidak akan disenyapkan oleh Rights Manager.

`master.py` melaraskan kenyaringan kepada −14 LUFS dan menahan puncak sebenar ≤ −1.5 dBTP; puncak disemak
pada WAV dan sekali lagi selepas pengekodan AAC (pengekodan AAC biasanya menaikkan puncak sedikit).

## Nota untuk iklan Facebook / Instagram (Meta)

Video ini sedia dijadikan iklan Reels (nisbah 9:16, teks penting dalam zon selamat: atas 14%, bawah 35%).
Untuk **iklan berbayar** bertema politik/pilihan raya, Meta mewajibkan akaun pengiklan melengkapkan
*ad authorization* dan meletakkan penafian **"Paid for by"** — siapkan dahulu sebelum menjalankan kempen.
