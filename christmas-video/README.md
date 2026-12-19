# Video Sambutan Krismas 9:16 — Universal Christmas Bazaar 2026

Skrip untuk menghasilkan video menegak **9:16 (1080×1920, 30 fps, 2 minit 57 saat)**
daripada dua folder Drive (17 Disember 2026):

- folder "DAJ": 34 video + 21 gambar
- folder kedua: 13 gambar kamera Canon (tetamu, sesi ucapan, meja tetamu kehormat, gerai bazaar)

Video ini ialah sambutan Krismas yang dihadiri oleh **Datuk Mohd Azis Bin Hj Jamman**
(Naib Presiden Parti Warisan merangkap Ketua Bahagian Warisan Sepanggar) atas jemputan
**Datuk Chok Yun Kiong** (CEO / Managing Director Universal Group (Universal Motor),
Presiden FMC Sabah).

Hasil akhir disimpan di `output/` dan **tidak di-commit** (lihat `.gitignore`: jangan
commit video ke repo awam).

## Fail

| Fail | Fungsi |
|---|---|
| `edl.py` | Senarai syot: masa, sumber, gerakan kamera, peralihan, teks, salji, bunyi asal, *ducking* |
| `render.py` | Pemapar: gabung semua lapisan, encode 4 proses selari, campur audio, loudnorm, mux |
| `fx.py` | Kesan visual: gred warna, bloom, salji, bokeh, kilauan, *light leak*, teks emas |
| `music.py` | Muzik latar asal (MIDI → FluidSynth → WAV), disegerakkan dengan potongan video |
| `get_fonts.py` | Muat turun fon OFL (Fontsource) dan tukar ke TTF |

## Gambar landskap tidak dipotong

Gambar landskap (termasuk semua 13 gambar Canon) dan video landskap (V13 pokok Krismas,
V28 carolers) **tidak di-crop**.
Gambar diletak dalam jalur setinggi ~1300 px di tengah skrin. Di belakangnya ada salinan
kabur dan gelap gambar yang sama, dengan garis emas halus di tepi jalur. Gambar kemudian
digerakkan (*pan*) dari satu hujung ke hujung yang lain, jadi setiap bahagian gambar
kelihatan dalam syot itu.

## Muzik bebas hak cipta

Muzik ialah gubahan baharu (`music.py`) bagi melodi Krismas domain awam:

- Jingle Bells (1857)
- Deck the Halls (melodi tradisional Wales)
- Joy to the World (1719/1839)
- We Wish You a Merry Christmas (tradisional)

Bunyi instrumen datang daripada soundfont FluidR3_GM (lesen MIT). Tiada rakaman pihak
ketiga digunakan, jadi video sesuai dimuat naik ke Facebook/Instagram tanpa risiko
tuntutan hak cipta muzik.

## Susunan video

| Masa | Babak | Muzik |
|---|---|---|
| 0:00–0:16 | Tajuk, kad jemputan Datuk Chok Yun Kiong → Datuk Mohd Azis | Intro kotak muzik |
| 0:16–0:52 | Kemeriahan bazaar: maskot, band, cabaran tarik kereta, lawatan gerai, peniaga | Jingle Bells |
| 0:52–1:32 | Suasana majlis, kuartet bertali, tetamu, sesi ucapan bersama tetamu kehormat | Deck the Halls |
| 1:32–2:04 | Detik pokok Krismas dinyalakan (bunyi asal "Wow!") | Build → Joy to the World |
| 2:04–2:36 | Beramah mesra, "Merry Christmas!", carolers (bunyi asal) | Jingle Bells (reprise) |
| 2:36–2:57 | Ucapan Krismas & Tahun Baru, bunga api, terima kasih, kad penutup | We Wish You a Merry Christmas |

Bunyi asal rakaman hanya ada sebelum 2:30. Dari 2:30 hingga tamat, audio ialah muzik latar
sahaja, dan klip bunga api tidak pernah menyumbang bunyi (`edl.NAT_MUTE_FROM`).

## Cara jana semula

```bash
sudo apt-get install -y ffmpeg fluidsynth fluid-soundfont-gm fonts-montserrat
pip install numpy opencv-python-headless pillow mido fonttools brotli

# folder kerja lalai: christmas-video/work/ (diabaikan oleh git); boleh tukar dengan XMAS_WORK
export XMAS_WORK=$PWD/work
export XMAS_SRC=$XMAS_WORK/src            # letak semua fail dari folder Drive "DAJ" di sini
export XMAS_SRC2=$XMAS_WORK/src2          # 13 gambar Canon dari folder kedua
export XMAS_FONT_DIR=$XMAS_WORK/fonts

python3 get_fonts.py "$XMAS_FONT_DIR"
python3 music.py "$XMAS_WORK/music"
python3 render.py stills 2 10 14 72 103 160 174   # pratonton JPG dalam $XMAS_WORK/stills
python3 render.py video output/Sambutan_Krismas_Universal_2026_9x16.mp4 --workers 4
```

Sumber dinamakan ikut susunan nama fail: `V00`–`V33` untuk video, `I00`–`I20` untuk gambar
folder "DAJ" dan `P00`–`P12` untuk gambar Canon. Untuk menukar syot, teks atau masa, ubah
`edl.py` sahaja.

Format output: H.264 High (yuv420p, BT.709, CRF 17) + AAC 192 kbps 48 kHz, kenyaringan
-14 LUFS / -1.5 dBTP (sasaran Facebook/Instagram Reels), `+faststart`.

## Nota

- Nama hanya dipaparkan dalam kad teks. Tiada label nama diletak pada wajah, untuk elak
  salah kenal pasti orang.
- Teks kad (jawatan dan nama) ada dalam `edl.py` → `TEXTS`.
