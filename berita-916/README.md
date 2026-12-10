# Video Berita 9:16 daripada Rakaman Skrin Siaran Langsung

Skrip ini menukar rakaman skrin telefon (contohnya siaran langsung TikTok) kepada **video berita pendek 9:16**
(1080×1920, 30 fps) untuk Reels, TikTok dan Shorts. Hasilnya ada pengepala jenama, tajuk, sari kata,
nama tetamu (strap), grafik fakta, ticker dan kad penutup.
Notifikasi yang muncul pada skrin disorok secara automatik. Semuanya sumber terbuka: **FFmpeg + Python
(NumPy, OpenCV, Pillow)**. Muzik latar dijana sendiri, jadi tiada isu hak cipta muzik.

> Video, audio, transkrip dan data notifikasi **tidak** disimpan dalam repo ini (repo awam). Hanya skrip.

## Fail

| Fail | Fungsi |
|---|---|
| `detect_overlays.py` | Imbas video sumber dan kesan kad notifikasi (WhatsApp/Telegram dsb.), perubahan susun atur, UI skrin penuh dan audio senyap. Keluaran: `overlays.json`. Hanya masa dan kotak disimpan, **bukan kandungan notifikasi**. |
| `timeline_lahad_datu.json` | Senarai suntingan: segmen VO/SOT/END, masa sumber, crop/zoom, tajuk, sari kata, grafik, ticker dan gaya. |
| `build_news.py` | Penyusun frame + campuran audio + pengekod (libx264/AAC). |
| `make_bed.py` | Muzik latar prosedural (D minor, 96 BPM) dan kesan bunyi (whoosh, hit). |
| `skrip_vo_lahad_datu.md` | Skrip voice over BM untuk ElevenLabs, termasuk jadual masa dan tetapan. |
| `fonts/` | Barlow & Barlow Condensed (SIL Open Font License, lihat `fonts/OFL.txt`). |

## Cara notifikasi disorok (3 lapis)

1. **Crop**: hanya bahagian dalam jubin video yang diambil. Bar status, kawasan kad notifikasi, komen, butang
   dan label TikTok berada di luar crop.
2. **Elak**: `validate()` memberi amaran jika segmen bertindih UI skrin penuh (Control Centre, "No internet"),
   perubahan susun atur atau audio senyap.
3. **Kabur automatik**: jika kad notifikasi masuk ke kawasan crop (±0.25 s), kawasan itu dipikselkan dan dikaburkan.
   Jumlah frame yang dikaburkan dicetak di akhir render.

## Penggunaan

Keperluan: `ffmpeg` (6.x), Python 3.10+, `pip install numpy opencv-python-headless pillow`.

```bash
# 1) Kesan notifikasi / UI / senyap  (tema gelap; untuk tema cerah: --card-lum 200:255)
python detect_overlays.py sumber.mp4 overlays.json

# 2) Semak gambar pegun dahulu (masa dalam saat timeline)
python build_news.py --timeline timeline_lahad_datu.json --src sumber.mp4 \
  --overlays overlays.json --out output/ujian.mp4 --stills 3,20,45,80

# 3a) Render versi sedia-VO (tanpa suara latar; muzik + SOT + sari kata)
python build_news.py --timeline timeline_lahad_datu.json --src sumber.mp4 \
  --overlays overlays.json --out output/berita_sedia_vo.mp4

# 3b) Render versi akhir dengan suara ElevenLabs (VO1.mp3 … VO7.mp3 dalam folder vo/)
python build_news.py --timeline timeline_lahad_datu.json --src sumber.mp4 \
  --overlays overlays.json --vo-dir vo/ --out output/berita_final.mp4
```

Apabila `--vo-dir` diberi:
- Tempoh setiap segmen VO mengikut panjang fail suara (+0.2 s sebelum, +0.4 s selepas).
- Muzik diperlahankan di bawah suara.
- Sempadan sari kata dilekatkan pada jeda dalam suara.

Jadual masa ditulis ke `<out>_jadual.txt`.

`--audio-only` hanya menghasilkan campuran audio (`<out>.wav`) berserta jadual dan masa sari kata.
Ia cepat (beberapa saat), jadi sesuai untuk menyemak fail VO sebelum render penuh.

## Format timeline (ringkas)

- `layout.layouts.<nama>.tiles[]`: `src` (x, y, w, h dalam piksel sumber), `dst` (kedudukan dalam bingkai 1080×1920)
  dan `allow` (had kawasan yang boleh dicrop semasa zoom).
- `segments[]`:
  - `type`: `vo` (gambar + suara latar), `sot` (suara asal; `in`/`out` dalam saat sumber) atau `end`.
  - Pilihan lain: `zoom [mula, akhir]`, `zoom_tile`, `center`, `focus` (jubin diserlahkan), `headline`, `strap`,
    `subs` (sari kata SOT), `captions` (pecahan sari kata VO secara manual), `tts` (ejaan sebutan) dan
    `graphics` (`panel`, `list`, `badge`).
- Tajuk: perkataan dalam `*...*` diwarnakan kuning.

## Kualiti

- Crop diskala dengan interpolasi bikubik + unsharp ringan. Latar belakang ialah versi kabur jubin dengan rona biru tua.
- Video: H.264 High, CRF 20, BT.709, yuv420p, GOP 2 s, `+faststart`.
- Audio: SOT dinormalkan ke −16 LUFS (high-pass 80 Hz). Akhir: EBU R128 dua laluan, **−14 LUFS / −1.5 dBTP**.
- Susun atur mengambil kira kawasan selamat: tajuk dan sari kata berada dalam potongan 4:5 suapan Facebook
  (y 285–1635), dan ±280 px bawah dibiarkan untuk UI Reels/TikTok.

## Perhatian (hak cipta, platform, AI)

- Rakaman ialah milik penyiar asal. Paparkan kredit. Untuk page yang dimonetisasi, dapatkan kebenaran.
  Meta boleh mengehadkan jangkauan dan monetisasi "unoriginal content". Suara latar, grafik dan suntingan
  sendiri membantu, tetapi tidak menjamin.
- Suara AI: tandakan label AI ("AI info" di Meta, "AI-generated" di TikTok). Pelan percuma ElevenLabs tidak
  termasuk lesen komersial.
- Jangan guna logo atau nama penyiar sebagai jenama sendiri. Tukar "BERITA SEMASA" kepada jenama anda.
