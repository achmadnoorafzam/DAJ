# Pipeline: Asingkan Suara Manusia daripada Rakaman Audio

Skrip ini mengambil rakaman panjang (perakam suara / telefon), **membuang semua hingar** dan
**mengekalkan hanya bunyi suara manusia** — bukan sahaja percakapan, tetapi juga bunyi vokal bukan
perkataan seperti "emmm"/"hmm" (gumam), ketawa, batuk, berdehem, mengeluh, bisikan, nyanyian dan
tangisan. Bahagian tanpa suara dijadikan **senyap**, dan satu **senarai masa** dihasilkan supaya anda
boleh terus melompat ke bahagian yang ada suara. Semuanya sumber terbuka dan berjalan pada CPU sahaja.

> Fail audio **tidak** disimpan dalam repo ini (repo awam). Hanya skrip.

## Masalah yang biasa ditemui & pembaikan

Diukur pada rakaman perakam suara 1 jam (mono 48 kHz, IMA ADPCM):

| Masalah | Cara dikesan (ukuran) | Pembaikan |
|---|---|---|
| Desis (hiss) perakam di bahagian sunyi | lantai hingar ≈ −57 dBFS, rata hingga 20 kHz | Luar segmen suara → senyap; dalam segmen → MossFormer2 |
| Nada ultrasonik berterusan | garis 19.3 kHz & 23 kHz sepanjang rakaman | Low-pass 9 kHz |
| Dengung/rumble frekuensi rendah (kenderaan lalu, kipas) | tenaga < 300 Hz | High-pass 60 Hz (sebelum model) + 80 Hz (selepas) |
| Bunyi enjin/kenderaan berterusan, kuat | ≈ −25 dBFS; PANNs: *Vehicle / Aircraft* | Get berasaskan pengesan suara (tiada suara → senyap) |
| Hentakan, pintu, almari, sentuhan pada perakam | PANNs: *Door / Knock / Cupboard*; puncak hingga 0 dBFS | Get |
| Muzik / TV di latar | PANNs: *Music / Television* | MossFormer2 kurangkan; segmen ditanda dalam laporan |
| Suara jauh & perlahan, jalur sempit (≤ 4 kHz) | ucapan ≈ −46 dBFS RMS (sebahagian < −60 dBFS) | Aras setiap segmen dinaikkan (maks +40 dB), kenyaringan akhir −16 LUFS |

## Cara ia berfungsi

1. **Nyahkod** → 48 kHz mono (FFmpeg; apa-apa format: WAV/ADPCM, MP3, M4A, video).
2. **Pembersih suara: MossFormer2_SE_48K** (ClearerVoice-Studio). Diproses dalam tetingkap
   19.5 s dengan larut silang 2.5 s, dan aras setiap tetingkap dinormalkan dahulu.
3. **Pengesan suara setiap 10 ms** — dijalankan pada versi **asal** *dan* versi **bersih**, kemudian
   digabung (mana-mana satu kesan = dikira suara, supaya suara samar tidak tercicir):
   - **PANNs Cnn14 (AudioSet)**: 8 kelas ucapan + 43 kelas vokal bukan perkataan
     (*Humming* = emmm/hmm, *Laughter*, *Cough*, *Throat clearing*, *Sigh*, *Whispering*, *Singing*,
     *Crying*, *Groan*, *Sneeze* …).
   - **Silero VAD** (pengesan ucapan).
4. **Segmen** = histeresis (mula ≥ 0.15 / 0.08, sambung ≥ 0.06 / 0.04), lapik 0.30 s sebelum &
   0.45 s selepas, cantum jika jarak < 0.8 s. Di kawasan tanpa suara, kebarangkalian pengesan pada
   rakaman asal < 0.01, jadi ambang rendah ini selamat.
   **Penting — pengawal suara palsu.** Apabila desis kosong atau bunyi enjin dikuatkan, MossFormer2
   boleh "mencipta" bunyi seakan suara (diuji: 14 "suara" palsu di bahagian senyap 2–24 min, dan
   "berdengkur"/"mengeluh"/"termengah" palsu di bahagian bising; Silero VAD memberi sehingga 0.98 dan
   PANNs sehingga 0.37 kepada bunyi palsu ini). Jadi:
   - bunyi yang *hanya* dikesan pada versi bersih diterima hanya jika ≤ 8 s dari suara yang disahkan
     pada rakaman asal **dan** PANNs pada versi bersih pasti (ucapan ≥ 0.30 atau vokal lain ≥ 0.15) —
     VAD sahaja tidak mencukupi. Segmen sebegini ditanda "hanya jelas selepas dibersihkan" dan
     keyakinannya diturunkan satu tahap;
   - segmen yang versi bersihnya langsung tiada tanda suara ditolak (contoh: bunyi klik yang PANNs
     pada rakaman asal sangka ucapan — tiada apa untuk didengar selepas pembersihan).
5. **Get**: luar segmen = senyap dengan fade lembut (60 ms masuk, 150 ms keluar); dalam segmen = versi
   bersih. Segmen yang hanya mengandungi vokal bukan perkataan (batuk, ketawa …) dicampur 30 % isyarat
   asal supaya bunyi itu tidak "dimakan" oleh model pembersih — **hanya** jika latar belakang asal
   senyap (< −50 dBFS) dan tiada muzik/TV, supaya hingar/muzik tidak dibawa masuk semula.
6. **EQ jalur suara** (80 Hz – 9 kHz) dan **aras setiap segmen**: blok ~4 s, persentil-95 RMS bingkai
   *bersuara* → −16 dBFS, −12 … +40 dB, supaya suara jauh boleh didengar sama jelas dengan suara
   dekat. Jeda tanpa suara dalam segmen panjang tidak dikira, dan gandaan dihadkan supaya hingar baki
   dalam segmen (persentil-10) tidak melebihi −40 dBFS — segmen yang bising kekal lebih perlahan.
7. **Kenyaringan** ITU-R BS.1770 → −16 LUFS, had puncak −2 dBFS; AAC 96 kbps.
8. **Lebar jalur setiap segmen** diukur pada rakaman asal (tenaga di atas lantai hingar setempat
   dalam jalur 0.3–1, 1–2.5, 2.5–4, 4–5.5, 5.5–8 kHz). Suara yang jelas pada 2.5–4 kHz tetapi tiada
   langsung di atas 5.5 kHz ditanda **"jalur terhad ≤4 kHz"**: ciri audio telefon / pembesar suara kecil,
   atau bunyi dari jauh / di sebalik dinding. Suara yang dekat dengan perakam biasanya berjalur
   penuh (diuji: suara di awal rakaman +26 dB hingga 12 kHz; bunyi pintu/menaip +5…+30 dB di atas 4 kHz).
9. **`--bisikan`** (pilihan): fail khas untuk bisikan. Bisikan = PANNs *Whispering* ≥ 0.03 (asal) atau
   ≥ 0.05 (bersih). Semua segmen dalam ±60 s dari bisikan disambung; setiap segmen diseragamkan
   penuh (tanpa had hingar baki), EQ 150 Hz–(4.5 kHz jika jalur terhad) dengan +4 dB pada 2.5 kHz,
   kemudian **pemampatan ke atas** 8:1 (bahagian perlahan ditarik ke aras p95 − 2 dB, maks +30 dB;
   bingkai yang hampir dengan lantai hingar tidak dinaikkan). Diuji: bisikan naik daripada median
   −10 dB kepada −4 dB berbanding bahagian paling kuat, lantai hingar tidak berubah (−27.6 dB).
   Bahagian di luar segmen kekal senyap — model pembersih boleh "mencipta" bunyi seakan bisikan
   daripada hingar, jadi celah antara segmen tidak dikuatkan.

### Kenapa bukan DeepFilterNet3?

DeepFilterNet3 diuji dahulu (pantas: 1 jam dalam 2 minit) tetapi ia **membuang suara yang jauh/jalur
sempit** sebagai "hingar": tempoh ucapan yang dikesan PANNs jatuh daripada 402 s (asal) kepada 12 s
selepas DeepFilterNet3. MossFormer2 mengekalkan suara tersebut. Tetingkap lalai ClearerVoice (4 s)
menghasilkan keputusan "berblok" yang tidak konsisten (ada blok 3 s yang tidak ditapis langsung), jadi
tetingkap 19.5 s digunakan.

## Keperluan

- FFmpeg ≥ 6
- Python 3.11 (disyorkan) — ~1.2 GB pakej (PyTorch versi CPU)
- Model dimuat turun sekali (~550 MB) ke `~/.cache/voice-isolate` (boleh tukar dengan `VOICE_MODEL_DIR`)

```bash
python3.11 -m venv .venv && source .venv/bin/activate        # atau: uv venv --python 3.11
pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install --no-deps clearvoice==0.1.2     # kod rangkaian MossFormer2 sahaja
pip install -r audio-pipeline/requirements.txt
```

## Cara guna

```bash
python audio-pipeline/isolate_voice.py rakaman.WAV hasil/ --name rakaman
#   --start auto                    jam mula dibaca dari nama fail "R20260101-203000..." (lalai)
#   --start "2026-01-01 20:30:00"   atau tetapkan sendiri;  --start none untuk tiada lajur jam
#   --bisikan                       hasilkan juga fail bisikan dikuatkan + senarai bisikan
```

Langkah berat (MossFormer2, pengesanan) disimpan dalam `hasil/kerja/` — jika skrip dijalankan semula
(contoh selepas menukar ambang), langkah itu tidak diulang.

Masa pemprosesan pada VPS/CPU 4 teras untuk rakaman 1 jam: MossFormer2 ≈ 18 minit, pengesanan ≈ 8 minit.

## Output

| Fail | Isi |
|---|---|
| `NAMA_suara_sahaja.m4a` | Tempoh penuh, **garis masa sama** dengan rakaman asal; selain suara = senyap |
| `NAMA_suara_ringkas.m4a` | Segmen suara sahaja disambung (jeda 0.8 s) — cepat untuk didengar |
| `NAMA_senarai_suara.txt` | Senarai segmen: masa mula/tamat, tempoh, anggaran jam, kedudukan dalam versi ringkas, jenis bunyi, keyakinan, catatan |
| `NAMA_senarai_suara.csv` | Sama, untuk Excel/Sheets (dengan kebarangkalian setiap pengesan dan lajur `jalur`) |
| `NAMA_bisikan_dikuatkan.m4a` | (`--bisikan`) Segmen sekitar bisikan, bahagian perlahan dikuatkan |
| `NAMA_senarai_bisikan.txt` | (`--bisikan`) Setiap bisikan: masa asal, anggaran jam, kedudukan dalam fail bisikan |

## Parameter yang boleh dilaras (`isolate_voice.py`)

| Parameter | Lalai | Kesan |
|---|---|---|
| `SP_HI`, `SP_LO` | 0.15, 0.06 | Ambang PANNs ucapan (mula, sambung). Rendahkan untuk lebih sensitif |
| `NV_HI`, `NV_LO` | 0.08, 0.04 | Ambang PANNs vokal bukan perkataan (emmm, ketawa, batuk …) |
| `VAD_HI`, `VAD_LO`, `VADE_HI` | 0.5, 0.3, 0.7 | Ambang Silero (asal, sambung, versi bersih) |
| `PRE`, `POST`, `GAP` | 0.30, 0.45, 0.80 s | Lapik sebelum/selepas segmen, jarak maksimum untuk dicantum |
| `PROX` | 8 s | Jarak maksimum pengesanan "versi bersih sahaja" dari suara yang disahkan pada rakaman asal |
| `SPE_MIN`, `NVE_MIN` | 0.30, 0.15 | Bukti PANNs minimum pada versi bersih bagi segmen yang tidak disahkan pada rakaman asal |
| `NONVERBAL_KEEP`, `QUIET_DB` | 0.30, −50 dBFS | Bahagian isyarat asal dalam segmen vokal bukan perkataan; hanya jika latar belakang lebih senyap daripada `QUIET_DB` |
| `MAX_GAIN`, `TARGET_DB` | +40 dB, −16 dBFS | Had penguatan suara perlahan, aras sasaran segmen |
| `FLOOR_MAX` | −40 dBFS | Had hingar baki dalam segmen selepas penguatan |
| `WH_O`, `WH_E`, `WH_CTX` | 0.03, 0.05, 60 s | Ambang bisikan (asal, bersih) dan konteks fail bisikan |
| `UP_THR`, `UP_RATIO`, `UP_MAX` | 2 dB, 8:1, +30 dB | Pemampatan ke atas dalam fail bisikan |
| `TARGET_LUFS`, `PEAK_DB` | −16 LUFS, −2 dBFS | Kenyaringan akhir dan had puncak |

## Had & amaran

- Pengesan **tidak boleh membezakan** suara orang di lokasi dengan suara dari TV/telefon/radio.
  Segmen yang ada muzik/TV serentak ditanda dalam lajur *catatan*.
- Frekuensi yang tiada dalam rakaman (contoh > 4 kHz apabila perakam di dalam poket/beg atau jauh)
  tidak boleh dipulihkan — suara mungkin kedengaran "tersekat" walaupun bersih.
- Jantina penutur **tidak** ditentukan: kelas *Male/Female speech* PANNs jarang aktif pada suara
  jauh/jalur sempit, anggaran nada (pitch) terganggu oleh muzik dan oleh jalur telefon yang membuang
  frekuensi asas, dan bisikan tiada nada langsung. Label *Suara lelaki/perempuan/kanak-kanak* dalam
  senarai hanya muncul apabila kebarangkalian >= `LABEL_MIN` (0.15) dan senarai menyatakan ia anggaran
  lemah (contoh rakaman ujian: "lelaki" maksimum 0.25, ~4 s sahaja; "perempuan" tidak melebihi 0.06).
- Transkripsi automatik (ASR) **tidak** dibuat: pada bisikan yang samar ia cenderung "mereka" perkataan.
- Suara yang jauh lebih perlahan daripada hingar mungkin tidak dikesan. Segmen berkeyakinan
  *rendah* patut didengar sendiri sebelum membuat kesimpulan. Bunyi kucing boleh menyerupai suara
  manusia (ditanda jika dikesan).

## Keselamatan & privasi

- Semua pemprosesan **di mesin sendiri**; audio tidak dimuat naik ke mana-mana.
- Pemberat model dimuat turun dari sumber rasmi pada revisi yang dikunci, disemak **SHA-256**, dan
  dimuat dengan `torch.load(weights_only=True)` (tiada pelaksanaan kod pickle).
- Senibina PANNs disalin (`panns_sed.py`, lesen MIT) supaya pakej `panns_inference` — yang menjalankan
  `wget` semasa diimport — tidak diperlukan.

## Lesen komponen

MossFormer2_SE_48K / ClearerVoice-Studio: Apache-2.0 · PANNs: MIT · Silero VAD: MIT · FFmpeg: LGPL/GPL.
