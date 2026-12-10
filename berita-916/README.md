# Video Berita 9:16 daripada Rakaman Skrin Siaran Langsung

Skrip ini menukar rakaman skrin telefon (contohnya siaran langsung TikTok) kepada **video berita 9:16**
(1080×1920, 30 fps) untuk Reels, TikTok dan Shorts. Hasilnya ada pengepala jenama, tajuk, sari kata,
nama penutur, grafik fakta, ticker dan kad penutup. Notifikasi yang muncul pada skrin disorok secara automatik.
Semuanya sumber terbuka: **FFmpeg + Python (NumPy, OpenCV, Pillow)**, dan **faster-whisper** untuk transkrip.
Muzik latar dijana sendiri, jadi tiada isu hak cipta muzik.

Dua bentuk keluaran:

| Versi | Timeline | Isi |
|---|---|---|
| Pendek (±1:45) | `timeline_lahad_datu.json` | Berita ringkas: suara latar (VO) + petikan suara asal (SOT). |
| Penuh (±34 min) | `timeline_lahad_datu_penuh.json` | Wawancara penuh dengan suara asal hos dan tetamu. Bahagian senyap, talian terputus dan sembang luar siaran dibuang. |

> Video, audio, transkrip dan data notifikasi **tidak** disimpan dalam repo ini (repo awam). Hanya skrip.

## Fail

| Fail | Fungsi |
|---|---|
| `detect_overlays.py` | Imbas video sumber dan kesan kad notifikasi (WhatsApp/Telegram dsb.), perubahan susun atur, UI skrin penuh dan audio senyap. Keluaran: `overlays.json`. Hanya masa dan kotak disimpan, **bukan kandungan notifikasi**. |
| `timeline_lahad_datu.json` | Suntingan versi pendek: segmen VO/SOT/END, masa sumber, crop/zoom, tajuk, sari kata, grafik, ticker dan gaya. |
| `timeline_lahad_datu_penuh.json` | Suntingan versi penuh (dijana oleh `gen_timeline_penuh.py`). |
| `build_news.py` | Penyusun frame + campuran audio + pengekod (libx264/AAC). |
| `transcribe_words.py` | Transkrip BM dengan cap masa setiap perkataan (faster-whisper). |
| `gen_timeline_penuh.py` | Jana timeline versi penuh daripada transkrip perkataan + tenaga audio. |
| `render_selari.sh` | Render timeline panjang dalam beberapa proses serentak, kemudian cantum. |
| `make_bed.py` | Muzik latar prosedural (D minor, 96 BPM) dan kesan bunyi (whoosh, hit). |
| `skrip_vo_lahad_datu.md` | Skrip voice over BM untuk ElevenLabs (VO pembuka versi penuh, VO1–VO7 versi pendek). |
| `fonts/` | Barlow & Barlow Condensed (SIL Open Font License, lihat `fonts/OFL.txt`). |

## Cara notifikasi disorok (3 lapis)

1. **Crop**: hanya bahagian dalam jubin video yang diambil. Bar status, kawasan kad notifikasi, komen, butang
   dan label TikTok berada di luar crop.
2. **Elak**: `validate()` memberi amaran jika segmen bertindih UI skrin penuh (Control Centre, "No internet"),
   perubahan susun atur atau audio senyap. Untuk versi penuh, `v_from`/`v_until` menahan bingkai yang
   bersih semasa audio berjalan, dan banner boleh diletakkan di atas kawasan yang terganggu.
3. **Kabur automatik**: jika kad notifikasi masuk ke kawasan crop (±0.25 s), kawasan itu dipikselkan dan dikaburkan.
   Jumlah frame yang dikaburkan dicetak di akhir render.

## Penggunaan

Keperluan: `ffmpeg` (6.x), Python 3.10+, `pip install numpy opencv-python-headless pillow`.
Untuk versi penuh juga: `pip install faster-whisper`.

### Versi pendek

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

### Versi penuh

```bash
# 1) Audio mono 16 kHz + offset aliran audio dalam video
ffmpeg -i sumber.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio16k.wav
OFS=$(ffprobe -v error -select_streams a:0 -show_entries stream=start_time -of csv=p=0 sumber.mp4)

# 2) Transkrip + cap masa perkataan (CPU: lebih kurang separuh tempoh video)
python transcribe_words.py audio16k.wav words_full.json "$OFS" \
  --hotwords "Lahad Datu, ESSCOM, ESSZONE, Wisma Putra, Haizir, Azis Jamman"

# 3) Jana timeline (senarai suntingan dalam skrip: RANGES, CHAPTERS, QUOTES, BANNERS)
python -I gen_timeline_penuh.py words_full.json audio16k.wav timeline_lahad_datu_penuh.json "$OFS"

# 4) Semak gambar pegun
python build_news.py --timeline timeline_lahad_datu_penuh.json --src sumber.mp4 \
  --overlays overlays.json --out output/semak.mp4 --stills 2,9,120,600

# 5) Render selari, 3 proses (tambah VO_DIR=vo/ jika ada INTRO.mp3)
./render_selari.sh timeline_lahad_datu_penuh.json sumber.mp4 overlays.json output/berita_penuh.mp4 3
```

`gen_timeline_penuh.py`:
- Melekatkan setiap potongan pada jeda sebenar (tenaga audio di bawah −38 dB), bukan pada cap masa Whisper
  sahaja, supaya suku kata tidak terpotong.
- Jeda dalaman lebih 1.4 s dipendekkan (0.35 s dikekalkan di setiap sisi). Senyap digital ≥ 1 s (talian
  terputus) dibuang.
- Jurang kurang 1.5 s antara dua julat dikekalkan sebagai jeda semula jadi, tanpa potongan.
- Pada pertukaran penutur, jeda ±0.45 s dikekalkan supaya suara tidak kedengaran bertindih.
- Zum berselang-seli pada potongan lompat (hanya jika kedua-dua kepingan ≥ 4 s) untuk menutup *jump cut*.
- Tajuk bab dilekatkan pada frasa pembukanya. Petikan dicari secara verbatim dalam transkrip dan
  disemak supaya muat dua baris.
- Mencetak senarai potongan dengan perkataan sebelum dan selepas, untuk disemak.

`render_selari.sh` menghasilkan audio sekali (`--audio-only`). Kemudian ia merender N bahagian video
serentak (`--no-audio --range`), mencantum bahagian tanpa kod semula (concat, stream copy), dan mux audio.
Pada 4 teras CPU: satu proses ±15 fps, tiga bahagian serentak ±27 fps.

## Format timeline (ringkas)

- `layout.layouts.<nama>.tiles[]`: `src` (x, y, w, h dalam piksel sumber), `dst` (kedudukan dalam bingkai 1080×1920)
  dan `allow` (had kawasan yang boleh dicrop semasa zoom).
- `segments[]`:
  - `type`: `vo` (gambar + suara latar), `sot` (suara asal; `in`/`out` dalam saat sumber) atau `end`.
  - Gambar: `zoom [mula, akhir]`, `zoom_tile`, `center`, `focus` (jubin diserlahkan), `blur_tiles`, `dim`,
    `v_from`/`v_until` (gambar diambil hanya dalam julat ini; di luarnya bingkai ditahan, audio berjalan terus).
  - Teks: `headline`, `strap`, `subs` (sari kata SOT), `captions` (pecahan sari kata VO secara manual),
    `tts` (ejaan sebutan), `captions_only_with_vo` (sari kata VO hanya jika ada fail suara).
  - Grafik `graphics[]`: `panel`, `list`, `badge`, `title` (kad tajuk: `kicker`, `title`, `sub`, `sub2`).
  - Audio: `fade_in`/`fade_out` (s), `bed_db` (aras muzik), `whoosh`, `hit`, `dur_novo` (tempoh VO tanpa fail suara).
  - `nomap`: segmen SOT yang tidak dipetakan untuk event (contohnya petikan pembuka yang diulang kemudian).
- `people{}`: `name`, `title`, `tile` (jubin yang difokus semasa giliran penutur), `short` (nama pada kad petikan).
- `events[]`, dalam masa **sumber** (`src`). Event dipetakan ke masa output secara automatik:
  - `turn` (`who`): jalur nama penutur + fokus jubin. `who` yang tiada dalam `people` = tiada jalur.
  - `headline` (`id`), `quote` (`end`, `text`, `who`), `banner` (`end`, `label`, `text`, `h`), `strap` (`who`, `dur`).
- `style`: `brand`, `tag`, `date`, `credit`, `title` (metadata), `flash_on_headline`, `flash_on_cut` (kilat putih).
- `audio`: `sot_gain_db` (gandaan tetap SOT), `dia_filter` (penapis ffmpeg untuk dialog, contohnya compressor),
  `normalize_turns`, `hit_at` (`null` = tiada hentakan pada 0 s), `bed_*_db`, `whoosh_on_headline`.
- Tajuk: perkataan dalam `*...*` diwarnakan kuning.

Pilihan `build_news.py`:

| Pilihan | Fungsi |
|---|---|
| `--stills 3,20` | PNG semakan pada masa timeline tertentu. |
| `--audio-only` | Hanya campuran audio (`<out>.wav`) + jadual. Cepat; sesuai untuk menyemak fail VO. |
| `--vo-dir DIR` | Fail VO (`<ID segmen>.mp3/.wav`). |
| `--range a,b` | Render sebahagian sahaja (saat timeline). |
| `--no-audio` / `--audio-wav F` | Video sahaja, atau guna campuran audio sedia ada. |
| `--crf`, `--preset` | Kualiti x264 (lalai CRF 20, `medium`). |

## Kualiti

- Crop diskala dengan interpolasi bikubik + unsharp ringan. Latar belakang ialah versi kabur jubin dengan rona biru tua.
- Video: H.264 High, BT.709, yuv420p, GOP 2 s, `+faststart`. CRF 20 (pendek) / 22 (penuh).
  Saiz diukur: pendek 1:46 = 42 MB; penuh 34:01 = 522 MiB pada CRF 22. Jika ada had muat naik, kod semula
  dengan `-crf 26` dan audio AAC 128k: 332 MiB, teks grafik masih tajam.
- Audio: high-pass 80 Hz. SOT dinormalkan ke −16 LUFS setiap kepingan, atau gandaan tetap `sot_gain_db`.
  Versi penuh memakai gandaan tetap kerana aras sumber sudah seragam (−11 hingga −13 LUFS); normalisasi
  setiap kepingan menyebabkan aras melompat pada kepingan pendek.
  Akhir: EBU R128 dua laluan, **−14 LUFS / −1.5 dBTP**.
- Susun atur mengambil kira kawasan selamat: tajuk dan sari kata berada dalam potongan 4:5 suapan Facebook
  (y 285–1635), dan ±280 px bawah dibiarkan untuk UI Reels/TikTok.

## Perhatian (hak cipta dan platform)

- Rakaman ialah milik penyiar asal. Paparkan kredit. Untuk page yang dimonetisasi, dapatkan kebenaran.
  **Versi penuh** mengandungi hampir keseluruhan siaran, jadi risiko tuntutan hak cipta atau *takedown*
  lebih tinggi berbanding versi pendek.
- Meta boleh mengehadkan jangkauan dan monetisasi "unoriginal content". Suara latar, grafik dan suntingan
  sendiri membantu, tetapi tidak menjamin.
- Jika suara latar dijana dengan ElevenLabs: ikut polisi label kandungan platform semasa memuat naik. Pelan
  percuma ElevenLabs tidak termasuk lesen komersial.
- Jangan guna logo atau nama penyiar sebagai jenama sendiri. Tukar "BERITA SEMASA" kepada jenama anda.
