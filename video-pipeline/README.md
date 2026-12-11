# Pipeline: Gabung & Baiki Video Telefon

Skrip ini menggabungkan beberapa klip video telefon (mengikut susunan nama fail) menjadi **satu video**, dan
membaiki masalah biasa rakaman telefon di dalam rumah: gambar gelap, noise, kurang tajam, frame rate tidak
tetap, audio tidak sekata. Semuanya menggunakan perisian sumber terbuka: **FFmpeg** dan **Python + NumPy**.

> Video dan imej rakaman **tidak** disimpan dalam repo ini (repo awam). Hanya skrip.

## Masalah yang dikesan & pembaikan

| Masalah pada rakaman asal | Cara dikesan (ukuran) | Pembaikan |
|---|---|---|
| Gambar gelap, terutama orang di hadapan tingkap terang (backlit) | median luma 66–75 / 255; 25–31% piksel ≤ 40 | Pencerahan **adaptif per-frame**: bayang diangkat, bahagian terang dilindungi (tidak "terbakar") |
| Segmen sangat gelap (kamera belum sempat laras dedahan) | median luma 17–36 | Gandaan sehingga 3.2× + denoise lebih kuat |
| Noise/bintik apabila dicerahkan | — | Denoise `hqdn3d` **adaptif** (makin gelap → makin kuat), diproses 16-bit |
| Gambar kurang tajam | — | Contrast Adaptive Sharpening (`cas`) pada luma sahaja |
| Frame rate berubah-ubah (VFR) | purata 16–30 fps | Ditukar ke **30 fps tetap (CFR)** |
| Offset audio/video di awal klip | `start_time` berbeza 0.05–0.28 s | Pad/trim supaya suara **selari tepat** dengan gambar |
| Rotasi bergantung pada metadata | display matrix −90° | Rotasi dibakar terus → 1080×1920 potret |
| Julat warna penuh (yuvj420p) | `color_range=pc` | Ditukar ke julat standard BT.709 (keserasian Facebook/WhatsApp/TV) |
| Dengung 100 Hz (lampu kalimantang/kipas) | puncak +5–12 dB di 100 Hz | Potongan sempit −12 dB di 100 Hz |
| Bunyi "rumble"/sentuhan telefon | tenaga < 80 Hz | High-pass 80 Hz |
| Hingar latar | lantai hingar ≈ −40 dBFS | Pengurangan hingar FFT ringan (10 dB, adaptif) |
| Kenyaringan tidak sekata | −11.9 … −15.8 LUFS, LRA sehingga 22 LU | Normalisasi EBU R128 dua laluan → **−14 LUFS**, puncak **−1.5 dBTP** |
| Sambungan antara klip kasar | — | Larut silang 0.4 s (video + audio) + fade masuk/keluar |

### Bagaimana pencerahan adaptif berfungsi

1. `luma_stats.py` mengukur kecerahan setiap frame (median luma, persentil).
2. `make_schedule.py` melicinkan ukuran itu (median 0.5 s + Gaussian 0.7 s, supaya tiada kelipan/"pumping")
   dan mengira gandaan **G** bagi setiap frame supaya median luma mendekati sasaran (105/255), dihadkan G ≤ 3.2.
   Ia juga menjana arahan `sendcmd` untuk kekuatan denoise mengikut G.
3. `tonemap.py` menggunakan lengkung `R(x) = G·x / (1 + (G−1)·x)` pada luma (gandaan G di bayang, menurun
   dengan lembut ke 1 di putih) dengan "toe" supaya hitam kekal pekat. Kroma diskalakan dengan
   `(Y_baru/Y_lama)^0.6` supaya warna kulit kekal semula jadi (tidak pucat, tidak "neon").
4. Semua pemprosesan imej dibuat dalam 16-bit, perantaraan disimpan 10-bit, dan hanya didither ke 8-bit
   sekali di akhir → tiada "banding" pada dinding/bayang.

### Kenapa tiada stabilisasi

Goyangan diukur (phase correlation). Klip duduk/berbual sudah stabil (jitter RMS 2–5 px). Klip yang
nampak bergoyang sebenarnya didominasi pergerakan orang yang sangat dekat dengan kamera dan kamera yang
sengaja mengikut mereka. Ujian `vidstab` hampir tidak mengurangkan jitter (58 → 54–57 px) tetapi memaksa
zoom/potong tepi bingkai, jadi ia tidak digunakan.

## Keperluan

- FFmpeg ≥ 6 dengan `libzimg` (zscale) dan `libx264`
- Python 3 + NumPy
- Untuk privasi/foto/tajuk: OpenCV (`opencv-contrib-python-headless`, versi yang ada `findTransformECCWithMask`) dan Pillow

## Cara guna

```bash
# semua klip *.mp4 dalam folder_klip/ digabung ikut susunan nama fail
video-pipeline/run_all.sh folder_klip/ kerja/ hasil.mp4
```

Peringkat secara manual:

```bash
python3 video-pipeline/luma_stats.py klip.mp4 kerja/luma_klip.json            # analisis
video-pipeline/process_clip.sh klip.mp4 kerja/luma_klip.json kerja/c_klip      # baiki → c_klip.mkv + c_klip.wav
python3 video-pipeline/assemble.py kerja/ hasil.mp4 klip1 klip2 ...            # gabung
```

Parameter yang boleh dilaras:

| Fail | Parameter | Lalai | Kesan |
|---|---|---|---|
| `make_schedule.py` | `TARGET` (arg ke-6) | 105 | Kecerahan sasaran (median luma 0–255) |
| `make_schedule.py` | `GMAX` (arg ke-7) | 3.2 | Had gandaan bagi bahagian sangat gelap |
| `make_schedule.py` | `LEVELS` | ringan/sederhana/kuat | Kekuatan denoise ikut gandaan |
| `process_clip.sh` | `SHARPEN` (env) | `cas=strength=0.45:planes=1` | Ketajaman |
| `assemble.py` | `XF`, `FIN`, `FOUT` | 0.4 / 0.6 / 1.0 s | Larut silang, fade masuk, fade keluar |
| `assemble.py` | `CRF` (env) | 21 | Kualiti/saiz fail akhir (lebih rendah = lebih berkualiti) |
| `assemble.py` | `MAXRATE` (env) | `12M` | Had kadar bit (laluan tunggal); contoh `8M` untuk fail lebih kecil |
| `assemble.py` | `OVERLAY_PNG`, `OVERLAY_T` (env) | — / `0.6,5.5` | Kad tajuk lutsinar (dari `title_overlay.py`) dipaparkan antara dua masa (saat) |
| `assemble.py` | `VBITRATE` (env) | — | Contoh `6500k`: encode dua laluan (two-pass) ke saiz fail yang boleh diramal |
| `assemble.py` | `REUSE_AUDIO=1` (env) | — | Guna semula `program.wav` yang sudah diproses (jimat masa bila encode semula) |
| `assemble.py` | `TITLE` (env) | `Video gabungan (dibaiki)` | Tajuk metadata fail MP4 |

## Kaburkan wajah & gambar (privasi)

Untuk rakaman sensitif (contoh ziarah kematian): kaburkan wajah orang tertentu dan gambar dalam bingkai
(potret arwah), secara automatik bagi setiap frame. Tiga peringkat, semuanya sumber terbuka (OpenCV):

| Peringkat | Skrip | Apa yang dibuat |
|---|---|---|
| 0 | `face_ref.py` | Simpan "cap wajah" (embedding SFace) orang yang hendak dikaburkan, dari satu imej + satu titik pada wajahnya |
| 1 | `privacy_track.py` | Bagi setiap frame (nombor frame sama dengan `process_clip.sh`): kesan semua wajah (YuNet) dan kenal pasti siapa (persamaan kosinus SFace); cari 4 bucu gambar dalam bingkai dengan penjajaran ECC (homografi) berbanding imej templat; aliran optik KLT antara frame |
| 2 | `privacy_regions.py` | Frame yang dikenal pasti = "anchor". Di antara anchor (wajah tertutup tangan, kabur gerakan, separuh di luar frame) kawasan dibawa ke depan & ke belakang dengan aliran optik dan dicampur; semasa masuk/keluar frame ia dibawa sehingga keluar sepenuhnya. Kawasan yang dibawa diperbesar (makin jauh dari anchor, makin besar); kotak wajah yang terpotong di tepi frame diberi saiz sebenar |
| 3 | `privacy_blur.py` | Dalam paip `process_clip.sh` (selepas pencerahan): kawasan diringkaskan kepada blok (purata — butiran hilang terus, tidak boleh dipulihkan), dibesarkan semula dan dilicinkan (nampak kabur lembut, bukan mozek), tepi dilembutkan |

```bash
python3 face_ref.py models/ frame.jpg X Y ref_orang.npy                  # titik (X,Y) pada wajah orang itu
python3 privacy_track.py config.json klip.mp4 kerja/track_klip.npz       # config: model, wajah rujukan, templat bingkai
python3 privacy_regions.py kerja/track_klip.npz targets.json kerja/regions_klip.json
BLUR=kerja/regions_klip.json ./process_clip.sh klip.mp4 kerja/luma_klip.json kerja/c_klip
```

Format `config.json` dan `targets.json` diterangkan di bahagian atas `privacy_track.py` dan `privacy_regions.py`.
Templat bingkai: satu frame yang menunjukkan bingkai dari depan, 4 bucu gambar di dalamnya, segi empat bertekstur
yang terletak pada bingkai (`use`) dan benda di hadapannya yang perlu diabaikan (`skip`, contoh salib/bunga).

**Semak hasilnya sendiri sebelum diterbitkan** (helaian kenalan frame, terutama ketika orang/bingkai masuk dan keluar
frame). Pengecaman wajah boleh tersilap bagi orang lain yang seiras (persamaan ~0.45), jadi hadkan sasaran wajah
kepada klip yang betul (`frames` dalam `targets.json`) dan biarkan semakan kedudukan menapis anchor yang janggal.

Model (muat turun sekali, cermin Hugging Face organisasi `opencv`): `face_detection_yunet_2023mar.onnx`
(YuNet) dan `face_recognition_sface_2021dec.onnx` (SFace).

## Foto → klip 9:16 & kad tajuk

- `photo_clip.py CONFIG.json kerja/c_foto` — foto (orientasi EXIF) dicerahkan dengan lengkung yang sama, kawasan
  privasi dikaburkan (koordinat foto), kemudian gerakan perlahan pan/zoom antara dua tetingkap 9:16 (licin sub-piksel).
  Hasil `c_foto.mkv` + `c_foto.wav` (senyap) — terus boleh disusun bersama klip video dalam `assemble.py`.
- `title_overlay.py SPEC.json tajuk.png` — kad tajuk lutsinar 1080×1920 (fon Inter, garis aksen, latar gradien lembut
  supaya teks jelas), letak di luar zon butang/kapsyen Reels & TikTok. Guna dengan `OVERLAY_PNG=tajuk.png`.

## Output

Saiz fail anggaran bagi video ~10 minit: CRF 21 ≈ 11 Mbps (~820 MB); `VBITRATE=6500k` ≈ 476 MiB;
`VBITRATE=5000k` ≈ 369 MiB
(pilih kadar bit ikut had muat naik yang ada).

H.264 High (8-bit 4:2:0, BT.709), 1080×1920, 30 fps CFR, AAC 192 kbps 48 kHz, `+faststart`
(sedia untuk dimuat naik ke Facebook/YouTube/WhatsApp).
