# Animasi 9:16 (Reels / TikTok / Shorts)

Penjana video animasi menegak **1080×1920, 30 fps** daripada satu poster + empat gambar. Grafik, teks dan
gerakan dilukis dengan HTML/CSS, setiap bingkai ditangkap oleh **Playwright (Chromium)**, dikod oleh
**FFmpeg**, dan semua kesan bunyi + muzik latar **disintesis dengan NumPy** (tiada muzik/sampel berhak cipta).
Semuanya perisian sumber terbuka.

> Repo ini awam: imej sumber, teks kandungan (`assets/kandungan.json`) dan video **tidak** di-commit.
> Hanya enjin dan templat contoh.

## Babak

| Masa (s) | Babak |
|---|---|
| 0.0 – 3.9 | Soalan daripada poster ditaip semula dengan tipografi tajam + potret orang yang sama (dipotong dari poster) |
| 3.9 – 6.7 | Sorotan pada potret sasaran, label nama, tanda **X** dilukis (getaran + kilat merah) |
| 7.0 – 9.3 | "MUNGKINKAH..." huruf jatuh satu persatu, titik muncul satu persatu, kemudian naik menjadi tajuk |
| 9.35 – 14.6 | Empat gambar *slide in* bergilir kiri/kanan, kilat kamera, nombor 1–4, kemudian masuk grid 2×2 |
| 14.85 – 18.9 | Kapsyen 1 (perkataan demi perkataan), kad berkelip |
| 18.9 – 27.4 | Potret sasaran + ikon kamera dipangkah, kapsyen 2 |
| 27.4 – 35.5 | Grid kembali, kapsyen 3, hentakan pada perkataan terakhir |

Garis masa boleh diubah dalam objek `T` di `anim.js`; susun atur dalam objek `L`.

## Keperluan

- Node.js ≥ 18 + Playwright (Chromium) — `require('playwright')` mesti berfungsi
- FFmpeg ≥ 6 (`libx264`, `aac`)
- Python 3 + NumPy + Pillow

## Cara guna

```bash
cd animasi-9x16
npm install                                  # fon Anton & Montserrat (@fontsource, lesen OFL)
mkdir -p assets/src
# letak: assets/src/main.jpg (poster) dan assets/src/1.jpg .. 4.jpg
cp kandungan.contoh.json assets/kandungan.json   # ubah teks & kotak potongan
NAME=video_saya ./build.sh                   # -> output/video_saya.mp4 (+ versi tanpa audio + kulit)
```

Semak bingkai tertentu dengan pantas (tanpa render penuh):

```bash
python3 -I prepare_assets.py
node render.cjs stills 2.6,5.8,17,25,34      # -> output/stills/*.png
```

### `assets/kandungan.json`

| Kunci | Isi |
|---|---|
| `soalan` | 4 baris soalan (baris 3–4 di atas jalur merah; `?` di hujung baris 4 akan bergoyang) |
| `nama_sasaran` | label nama di bawah potret yang ditanda X |
| `kapsyen1..3` | senarai `[teks, gaya]`; gaya: `y` teks kuning, `Y` kotak kuning, `g` kotak hijau, `r` kotak merah |
| `kotak_potong` | `[x0, y0, x1, y1]` dalam piksel poster (selepas sisi kabur dibuang) untuk `utama`, `sasaran`, `potret2`, `jalur` |
| `fokus_grid` | titik fokus `[x, y]` (0–1) bagi potongan setiap gambar dalam grid 2×2 |

Wajah **tidak** diubah: potret hanya dipotong dan dibesarkan (Lanczos). Model AI peningkat resolusi
sengaja tidak digunakan kerana ia mengherotkan wajah kecil.

## Keluaran

| Fail | Keterangan |
|---|---|
| `output/<NAME>.mp4` | H.264 CRF 18, BT.709, AAC 192k, kenyaringan **−14 LUFS** / puncak ≤ −1 dBTP |
| `output/<NAME>_tanpa_audio.mp4` | sama, tanpa audio (untuk tambah muzik dalam aplikasi) |
| `output/cover_soalan.png`, `output/cover_akhir.png` | imej kulit (thumbnail) |

Zon selamat: teks penting diletakkan antara y ≈ 150–1560 px supaya tidak dilindungi butang/kapsyen
platform di bahagian bawah dan kanan skrin.

## Fail

| Fail | Fungsi |
|---|---|
| `prepare_assets.py` | kesan & potong poster, potret, jalur, bijian; tulis `meta.js` & `kandungan.js` |
| `index.html`, `style.css`, `anim.js` | enjin animasi deterministik — `ANIM.renderFrame(t)` bergantung pada `t` sahaja |
| `render.cjs` | tangkap bingkai (3 pekerja selari) → FFmpeg; tulis `output/cues.json` |
| `sfx.py` | sintesis kesan bunyi & muzik latar daripada kiu, penghad puncak |
| `mux.py` | normalkan kenyaringan dua laluan & gabung dengan video |
| `build.sh` | jalankan semua langkah |
