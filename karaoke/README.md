# Pipeline: Video Karaoke + Kabur Kandungan Politik

Menukar rakaman nyanyian (video telefon potret 1080×1920) kepada video **karaoke**:
bingkai neon ala mesin karaoke, tajuk lagu, lirik dengan isian warna perkataan demi perkataan,
titik kiraan detik sebelum setiap rangkap, dan **kabur automatik** pada poster/papan berunsur politik
yang dijejak mengikut pergerakan kamera. Semua guna perisian sumber terbuka:
FFmpeg (libass, libx264), Python, OpenCV, Pillow, faster-whisper.

> Video, audio dan teks lirik **tidak** disimpan dalam repo ini (repo awam, lirik berhak cipta).
> Hanya skrip dan fon OFL.

## Fail

| Fail | Fungsi |
|---|---|
| `track_regions.py` | Jejak kawasan sensitif (SIFT + transformasi keserupaan, beberapa frame rujukan per kawasan; KLT untuk frame tanpa padanan; licin median+purata) → `track.json` |
| `make_frame.py` | Jana bingkai karaoke PNG (lampu mentol, neon, panel tajuk) |
| `make_ass.py` | Jana subtitle `.ass` karaoke (`\kf`), dua slot baris berselang, titik ●●●● kiraan detik, "~ muzik ~" semasa instrumental |
| `person_masks.py` | Topeng orang (MediaPipe selfie-multiclass) supaya penyanyi di hadapan poster tidak ikut kabur |
| `render.py` | Kabur kawasan dijejak (piksel + Gaussian, tepi lembut) → tindih bingkai → bakar subtitle → x264 + audio asal |
| `fonts/` | Poppins, Great Vibes (SIL Open Font License) |

## Cara guna

```bash
# 1. Masa lirik: transkripsi automatik (masa setiap perkataan)
python3 asr.py audio16k.wav large-v3 asr.json          # faster-whisper, bahasa "id"

# 2. lirik.tsv : MULA<TAB>TAMAT<TAB>teks lirik  (satu baris lirik setiap baris)
#    Betulkan teks lajur ke-3; masa perkataan diselaraskan semula dengan asr.json.
python3 make_ass.py lirik.tsv asr.json lirik.ass

# 3. Kawasan untuk dikaburkan: regions.json (poligon pada frame rujukan, koordinat 1080x1920)
python3 track_regions.py src.mp4 regions.json track.json

# 4. Bingkai + render
python3 make_frame.py frame.png "Tajuk Lagu" "Dipopulerkan oleh ..."
python3 person_masks.py src.mp4 selfie_multiclass_256x256.tflite masks.npy
python3 render.py src.mp4 track.json frame.png lirik.ass hasil.mp4 --masks masks.npy
#   tanpa bingkai (video asli + lirik sahaja): ganti frame.png dengan none
#   klip 50 s dengan fade:  --start 299 --dur 50 --fade 0.5
#   zon yang SENTIASA kabur (wajah dalam poster tidak boleh 'dilindungi' sebagai orang):
#     --core poster:0.22,0.08,1,0.97 --core banner:0,0,1,1
#   pratonton pendek: --start 60 --dur 10
```

Contoh `regions.json`:

```json
{"fps":30,"regions":[
 {"name":"poster","refs":[
   {"t":20, "poly":[[985,-300],[1600,-300],[1600,720],[970,720]]},
   {"t":125,"poly":[[440,480],[890,480],[890,1150],[440,1150]]}]}
]}
```

Poligon boleh melepasi tepi frame (bahagian poster yang belum kelihatan). Tambah frame rujukan
untuk setiap sudut kamera yang sangat berbeza; padanan dengan inlier terbanyak dipilih.
