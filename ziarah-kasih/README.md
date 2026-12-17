# Video Ziarah Kasih 9:16 (dengan kaburan muka automatik)

Skrip ini menyunting rakaman telefon (video + foto) menjadi **video menegak 9:16** (1080×1920, 30 fps) untuk
Facebook/Instagram Reels, TikTok dan WhatsApp Status. Ia menambah tajuk, nama (lower third), kapsyen dan kad
penutup, dengan muzik latar yang dijana sendiri. Muka yang perlu dilindungi, seperti ahli keluarga yang duduk di
sisi keranda dan **potret mendiang**, dikaburkan secara automatik dan mengikut pergerakan kamera.

Semua alat adalah sumber terbuka: **FFmpeg**, **Python**, **NumPy**, **OpenCV**, **ONNX Runtime**, **Pillow**
dan fon **Inter**.

> **Privasi.** Video, foto, pautan Google Drive dan fail kerja (trek muka, keratan muka, laporan semakan)
> **tidak** disimpan dalam repo ini kerana repo ini awam. Hanya skrip dan fail suntingan disimpan.
> Simpan folder kerja di luar repo, dan padam selepas video siap.

## Aliran kerja

```
rakaman ──► detect_faces.py ──► track_faces.py ──► preview_tracks.py ──► labels/<id>.json
                                                    (pilih ID trek untuk dikaburkan)
labels ──► blur_faces.py --dump ell_<id>.json ──► compose.py (+ make_music.py) ──► check_blur.py
```

| Langkah | Skrip | Apa yang dibuat |
|---|---|---|
| 1 | `detect_faces.py` | Kesan muka setiap frame dengan **SCRFD** (pengesanan sahaja, *tiada* pengecaman muka / biometrik) |
| 2 | `track_faces.py` | Anggar gerakan kamera (optical flow + RANSAC) dan sambung pengesanan menjadi trek bernombor |
| 3 | `preview_tracks.py` | Helaian kenalan dengan nombor trek pada setiap muka, untuk dipilih secara manual |
| 4 | `labels/<id>.json` | Senarai trek yang perlu dikaburkan (manusia yang tentukan, bukan AI) |
| 5 | `blur_faces.py` | Gabung trek, isi jurang pengesanan mengikut gerakan kamera, lanjutkan sebelum/selepas, keluarkan elips kaburan bagi setiap frame |
| 6 | `make_music.py` | Muzik piano + pad yang tenang, disintesis dengan NumPy (**bebas hak cipta**) |
| 7 | `compose.py` | Potong, kabur, gred warna, larut silang, teks, muzik, dan enkod H.264 + AAC |
| 8 | `check_blur.py` | Kesan muka semula pada video **akhir**; gagal jika muka yang patut kabur tidak dilitupi sepenuhnya oleh kaburan |

### Kaburan

- Elips lebih besar daripada kotak muka (lebar ×1.5, tinggi ×1.62, dinaikkan sedikit) supaya rambut, dahi dan
  dagu turut dilindungi.
- Piksel kasar (≈6 blok merentasi muka) + Gaussian, dengan teras 92% legap dan tepi yang lembut. Butiran muka
  dibuang, bukan sekadar dikaburkan, jadi ia tidak boleh "dinyahkabur".
- Apabila pengesan terlepas beberapa frame (muka separuh di tepi bingkai, kabur gerakan), kotak dibawa mengikut
  gerakan kamera sehingga `max_gap` frame. `extend` melanjutkan kaburan sebelum/selepas trek; satu kumpulan boleh
  diberi `extend`/`scale` sendiri (contoh: potret yang separuh keluar bingkai).

### Penting: nombor frame mesti sepadan

Semua nyahkod menggunakan rantaian yang sama (`fps=30` → paip `rawvideo`), dan frame dilangkau dalam Python.
**Jangan** guna `trim`/`select` dengan keluaran `rawvideo`: FFmpeg akan mengulang frame pertama untuk mengisi
masa sebelum titik potong. Gambar akan beku tetapi kaburan terus bergerak, jadi muka akan terdedah.

## Keperluan

- FFmpeg ≥ 6 dengan `libx264`
- Python 3.10+ dengan `numpy opencv-python-headless onnxruntime pillow`
- Fon Inter (`apt install fonts-inter`)
- Model pengesan muka SCRFD 10G (`det_10g.onnx`) daripada pakej `buffalo_l` InsightFace:
  `https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip`
  (simpan `det_10g.onnx` sahaja; fail model lain ialah model pengecaman muka dan tidak diperlukan)

> **Lesen model.** Kod InsightFace berlesen MIT, tetapi model pra-latihnya hanya untuk kegunaan **bukan
> komersial**. Untuk kerja berbayar/komersial, tukar pengesan kepada **YuNet** (OpenCV Zoo, lesen MIT).

## Cara guna

```bash
K=~/kerja-ziarah          # folder kerja DI LUAR repo
SRC=$K/src                # video & foto asal
mkdir -p $K/det $K/trk $K/sheets $K/work

# 1-2. kesan & jejak muka bagi setiap video yang ada orang perlu dikaburkan
python3 detect_faces.py $SRC/VID_20261206_161617.mp4 det_10g.onnx $K/det/161617.json
python3 track_faces.py  $SRC/VID_20261206_161617.mp4 $K/det/161617.json $K/trk/161617.json

# 3. lihat nombor trek, kemudian tulis labels/161617.json
python3 preview_tracks.py $SRC/VID_20261206_161617.mp4 $K/trk/161617.json $K/sheets --every 10

# 5. elips kaburan + helaian semakan (setiap 4 frame)
python3 blur_faces.py $K/trk/161617.json labels/161617.json --dump $K/work/ell_161617.json \
    --sheets $K/sheets/blur --video $SRC/VID_20261206_161617.mp4 --every 4

# 6. muzik untuk tempoh tepat video (compose.py --preview akan cetak jumlah frame)
python3 make_music.py $K/muzik_mentah.wav 46.37
ffmpeg -i $K/muzik_mentah.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 $K/muzik.wav
#   (untuk ketepatan, buat dua laluan: ukur dahulu dengan print_format=json, kemudian linear=true)

# 7. pratonton JPEG setiap 10 frame, kemudian render akhir
python3 compose.py edit.json $SRC $K/work $K/pratonton --preview 10
python3 compose.py edit.json $SRC $K/work hasil.mp4 --audio $K/muzik.wav

# 8. semakan kebocoran (kod keluar 1 jika ada BOCOR)
python3 check_blur.py hasil.mp4 edit.json --src $SRC --work $K/work --tracks $K/trk \
    --labels labels --model det_10g.onnx --report $K/laporan
```

Setiap muka yang dikesan pada video akhir dikelaskan:

| Kelas | Maksud |
|---|---|
| `BOCOR` | muka yang patut kabur tetapi sebahagiannya di luar elips kaburan, atau langsung tidak dikaburkan. **Mesti dibetulkan** (`labels`: `extend`, `scale`, ID trek) |
| `kabur` | ≥ 90% kotak muka berada di dalam elips. Pengesan masih "nampak" bentuk kepala yang dikaburkan (skor rendah), tetapi butiran muka sudah tiada |
| `ok` | orang yang memang tidak dikaburkan (contoh: Datuk dan rombongan yang berdiri) |
| `?` | tiada padanan trek: biasanya gambar/patung di dinding, tekstur, kerusi |

Semak `bocor_dan_tidak_pasti.jpg`, `kabur_contoh.jpg` dan `trek_ok.jpg` dalam `$K/laporan`. Pemeriksaan mata
tetap wajib sebelum menerbitkan video.

## Format `edit.json`

**Segmen** dimainkan mengikut susunan, dengan larut silang `xfade` frame di antara setiap segmen:

| Medan | Maksud |
|---|---|
| `src`, `in`, `out` | fail video dan julat frame (30 fps, selepas putaran) |
| `blur` | ID fail elips (`ell_<id>.json` dalam folder kerja) |
| `hold` | bekukan frame terakhir selama N frame (untuk kad penutup) |
| `zoom`, `center` | zum digital pilihan, berpusat pada `[x, y]` |
| `photo`, `frames`, `base_w`, `kb` | foto pegun dengan gerakan Ken Burns `[[cx, cy, zum], [cx, cy, zum]]` dalam koordinat foto |
| `blur_boxes` | kotak muka `[x1, y1, x2, y2]` yang dikaburkan pada foto |
| `card`, `frames`, `width`, `cy`, `zoom`, `bg`, `feather` | kad imej pegun, contohnya **branding di hujung video**: imej selebar `width` px berpusat pada ketinggian `cy`, zum perlahan `[mula, akhir]`, latar `bg` (RGB, padankan dengan warna latar imej) dan tepi dilembutkan `feather` px. Tiada gred warna, jadi warna jenama kekal tepat |
| `reveal` (pada kad) | `[mula, panjang]` dalam frame: imej muncul perlahan di atas latar **selepas** larut silang tamat. Syot sebelumnya pudar ke warna latar dahulu, jadi grafik branding tidak bertindih dengan keranda atau potret mendiang |
| `xfade` (pada segmen) | panjang larut silang **ke dalam** segmen itu, menggantikan nilai global (contoh: 24 frame dari syot gelap ke kad putih) |

Imej branding diletakkan dalam folder sumber bersama rakaman, bukan dalam repo.

**Teks**: `title` (kicker, tajuk, subtajuk), `lower` (nama + jawatan), `caption` (1-2 baris), dan `closing`
(tajuk, ucapan, `sign`, nama, jawatan). Setiap teks terikat pada satu segmen (`seg`) dari frame `from` hingga
`to`. `lower`/`caption` menerima `bottom` (lalai 1490, had zon selamat Reels) dan `closing` menerima `y`.

Panduan kandungan:

- Pastikan nama pada kad penutup **tidak bertindih dengan potret mendiang**. Penonton yang menatal laju boleh
  menyangka nama itu ialah nama si mati. Baris `sign` ("Ikhlas daripada,") menjelaskan bahawa mesej itu
  daripada beliau.
- Pilih kata-kata takziah yang sesuai dengan agama keluarga yang berduka.
- Audio asal rakaman tidak digunakan kerana ia mengandungi perbualan peribadi keluarga.
