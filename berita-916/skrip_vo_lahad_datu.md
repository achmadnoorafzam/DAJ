# Skrip Voice Over (BM, gaya berita) — Insiden Lahad Datu

Sumber: siaran langsung TikTok Sinar Harian, program **Sinar Hari Ini – "Apa Cerita Lahad Datu"**
(Rabu, 9 Dis 2026). Hos: **Haizir Othman**. Tetamu: **Datuk Mohd Azis Jamman**, bekas Timbalan Menteri
Dalam Negeri.

Fakta dalam skrip ini diselaraskan dengan laporan Sinar Harian (lihat senarai pautan di bahagian 6).

| Video | Fail | Suara |
|---|---|---|
| **Versi penuh** (±34 min) | `output/berita_lahad_datu_penuh.mp4` | Suara asal Haizir & Azis. VO hanya untuk pembuka (pilihan). |
| **Versi pendek** (±1:46) | `output/berita_lahad_datu_916_sedia_vo.mp4` | VO1–VO7 diselang petikan suara asal Azis. |

---

## 1. Tetapan ElevenLabs yang disyorkan

| Tetapan | Nilai |
|---|---|
| Model | **Eleven Multilingual v2** (paling stabil untuk BM). Eleven v3 lebih ekspresif tetapi kurang konsisten antara klip. |
| Suara | Dari Voice Library, tapis bahasa **Malay**. Pilih suara bernada tegas dan neutral (pembaca berita / narrator). Elak suara berloghat Indonesia; penonton Malaysia mudah perasan. |
| Stability | 50–60% (terlalu rendah = nada naik turun; terlalu tinggi = mendatar) |
| Similarity | 75% |
| Style exaggeration | 0–15% |
| Speaker boost | ON |
| Speed | 1.00 |
| Format | MP3 44.1 kHz, atau WAV jika pelan anda membenarkan |

Panduan:
- Jana setiap segmen secara berasingan dan namakan fail mengikut ID segmen (`INTRO.mp3`, `VO1.mp3` … `VO7.mp3`).
- Tampal teks dalam blok **"Teks untuk ElevenLabs"**. Nombor dan akronim sudah dieja supaya sebutannya
  betul (cth. `2013` → "dua ribu tiga belas", `ESSCOM` → "Eskom").
- Untuk jeda lebih panjang dalam model v2: `<break time="0.4s" />`. Model v3 tidak menyokong tag ini.
- Pelan percuma ElevenLabs tidak termasuk lesen komersial. Untuk page yang dimonetisasi, gunakan pelan
  berbayar (Starter ke atas).

---

## 2. Versi penuh — VO pembuka (INTRO, ±25 s, pilihan)

Struktur video: **petikan pembuka** Azis (8 s) → **kad tajuk** → Haizir membaca kenyataan Menteri Pertahanan →
wawancara penuh Haizir & Azis → kad penutup.

Tanpa fail VO, kad tajuk dipapar 5.5 s dengan muzik sahaja (versi yang sudah dirender).
Dengan `INTRO.mp3`, kad tajuk dipanjangkan **automatik** mengikut panjang suara dan sari kata dipapar.

Sari kata / Teks untuk ElevenLabs:
```
Tujuh warga Filipina bersenjata ditahan anggota tentera di pesisir Tanjung Batu, Lahad Datu. Bekas Timbalan Menteri Dalam Negeri, Datuk Mohd Azis Jamman, menggesa identiti dan motif mereka disiasat, serta memberi amaran insiden ini boleh menjejaskan pelancongan di pantai timur Sabah. Berikut perbincangan penuh bersama beliau dalam program Sinar Hari Ini, Apa Cerita Lahad Datu.
```
(379 aksara.)

Render semula dengan VO (3 proses serentak; ±40 minit pada 4 teras CPU):
```
VO_DIR=<folder_VO> ./render_selari.sh timeline_lahad_datu_penuh.json <video_asal.mp4> \
  overlays.json output/berita_lahad_datu_penuh_vo.mp4 3
```
Untuk semak suara dan sari kata dahulu (beberapa saat sahaja), tambah `--audio-only` pada `build_news.py`.

---

## 3. Versi pendek — jadual masa (untuk CapCut / VN)

"Masuk pada" ialah masa dalam video sedia-VO. Jangan biarkan suara melebihi **had masa**, supaya tidak
bertindih dengan segmen SOT seterusnya.

| Segmen | Masuk pada | Had masa suara | Gambar | Tajuk di skrin |
|---|---|---|---|---|
| VO1 | 0:00.2 | 5.5 s | Studio, Haizir baca kenyataan | 7 WARGA FILIPINA BERSENJATA DITAHAN DI LAHAD DATU |
| VO2 | 0:06.3 | 13.2 s | Studio + grafik "7 ditahan" & "Barang rampasan" | (sama) |
| VO3 | 0:20.1 | 11.7 s | Studio + lencana "Imbas kembali 2013" | (sama) |
| VO4 | 0:32.4 | 4.3 s | Skrin pisah, fokus Azis | INSIDEN TIDAK BOLEH DIPANDANG RINGAN – MOHD AZIS |
| *SOT1* | *0:37.1* | *16.4 s* | *Suara asal Azis* | |
| VO5 | 0:53.7 | 10.9 s | Skrin pisah | WISMA PUTRA PERLU MINTA PENJELASAN TEGAS – MOHD AZIS |
| *SOT2* | *1:05.0* | *13.0 s* | *Suara asal Azis* | |
| VO6 | 1:18.2 | 5.7 s | Fokus Azis | "BOT ADA, ENJIN ADA, MINYAK PULA TIADA" |
| *SOT3* | *1:24.3* | *9.1 s* | *Suara asal Azis* | |
| VO7 | 1:33.6 | 9.2 s | Skrin pisah | POLIS: KEADAAN TERKAWAL, ORANG RAMAI JANGAN BIMBANG |
| END | 1:43.2 | — | Kad penutup (sumber sahaja) | |

## 4. Versi pendek — skrip

### VO1 — pembuka
```
Tujuh warga Filipina bersenjata ditahan di pesisir Tanjung Batu, Lahad Datu, Sabah.
```

### VO2 — butiran tangkapan
```
Menurut Menteri Pertahanan, Datuk Seri Mohamed Khaled Nordin, dua daripada mereka berpakaian menyerupai seragam polis Filipina. Pemeriksaan turut menemui senjata api dan ves kalis peluru.
```
(Grafik: 2 berpakaian seragam, 5 berpakaian biasa; rampasan: raifal M16, IWI Galil ACE, M4 dengan pelancar
grenad, 3 pucuk pistol, 3 ves kalis peluru, sebilah parang.)

### VO3 — tindakan & latar
Sari kata: Kesemua mereka diserahkan kepada polis untuk siasatan lanjut. Insiden ini mengimbau kembali
pencerobohan di Kampung Tanduo, Lahad Datu, pada 2013.
```
Kesemua mereka diserahkan kepada polis untuk siasatan lanjut. Insiden ini mengimbau kembali pencerobohan di Kampung Tanduo, Lahad Datu, pada tahun dua ribu tiga belas.
```

### VO4 — perkenal tetamu
```
Bekas Timbalan Menteri Dalam Negeri, Datuk Mohd Azis Jamman, berkata,
```
> **SOT1, suara asal Azis (16 s):** "Insiden ini tidak boleh kita pandang ringan dan [tidak boleh] dianggap
> sebagai jenayah rentas sempadan biasa semata-mata, khususnya apabila melibatkan rampasan senjata yang
> dilaporkan mempunyai keupayaan ketenteraan."

### VO5 — reaksi kerajaan
```
Menteri Komunikasi, Fahmi Fadzil, berkata kerajaan belum memutuskan sama ada akan menghantar nota diplomatik kepada Filipina. Bagaimanapun, Mohd Azis berkata,
```
> **SOT2, suara asal Azis (13 s):** "Wisma Putra perlu menulis surat kepada negara jiran kita ataupun kepada
> Kedutaan Filipina di Malaysia untuk minta penjelasan yang tegas. Apa sebab anggota keselamatan mereka
> berada dalam perairan kita?"

### VO6 — isu aset
```
Mohd Azis turut mendakwa, aset keselamatan di pantai timur Sabah masih tidak mencukupi.
```
> **SOT3, suara asal Azis (9 s):** "Kalau pun ada bot, bot laju, enjin dia rosak. Ada enjin, bot pula tiada.
> Bila bot ada, enjin ada, minyak pula tiada."

### VO7 — penutup
```
Pesuruhjaya Polis Sabah, Datuk Victor Sanjos, berkata situasi terkawal dan orang ramai diminta tidak bimbang. Siasatan lanjut sedang dijalankan.
```

VO4 dan VO5 berakhir dengan koma kerana disambung terus oleh suara Azis. Jika intonasinya kedengaran seperti
ayat tamat, jana semula atau gantikan koma dengan "…".

**Gabungkan VO:** hantar fail VO kepada saya untuk render semula, atau jalankan:
```
python build_news.py --timeline timeline_lahad_datu.json --src <video_asal.mp4> \
  --overlays overlays.json --vo-dir <folder_VO> --out output/berita_lahad_datu_916_final.mp4
```
Panjang setiap segmen akan mengikut panjang suara sebenar, muzik diperlahankan di bawah suara dan sari kata
diselaraskan dengan jeda. Dalam CapCut/VN pula, letak setiap fail pada masa "Masuk pada" di jadual atas.

---

## 5. Semakan sebelum siar

- **Ejaan nama "Riduan"** (wartawan baju putih) belum disahkan. Nama itu tidak dipapar dalam video, dan
  bahagian beliau bercakap sudah dibuang.
- Gelaran **Fahmi Fadzil**: dalam siaran disebut "Datuk Seri". Skrip tidak meletakkan gelaran; sahkan
  sebelum menambahnya.
- Dakwaan tentang aset, minyak ESSCOM dan pilihan raya ialah **pandangan Mohd Azis**. Semua tajuk dan petikan
  diberi atribusi ("– MOHD AZIS"); jangan tukar menjadi fakta.
- Tarikh: penahanan pada malam Selasa, 8 Dis 2026, kira-kira 8.40 malam; siaran pada Rabu, 9 Dis 2026.
  Pengepala video bertarikh 10 DIS 2026 (`style.date`).
- Tukar jenama "BERITA SEMASA" kepada nama page anda.
- **Hak cipta:** rakaman ialah milik Sinar Harian. Versi penuh menggunakan hampir keseluruhan program, jadi
  risiko tuntutan hak cipta (Rights Manager Facebook, TikTok) lebih tinggi berbanding versi pendek.
  Untuk page yang dimonetisasi, dapatkan kebenaran Sinar Harian dahulu.
- Jika anda menggunakan suara ElevenLabs, semak keperluan label kandungan AI platform semasa muat naik
  (tetapan hantaran). Tiada sebarang sebutan AI dalam video.

---

## 6. Rujukan Sinar Harian

- https://www.sinarharian.com.my/article/808100 — Identiti, motif tujuh warga Filipina bawa senjata ke Lahad Datu perlu disiasat – Mohd Azis
- https://www.sinarharian.com.my/article/808103 — Penahanan tujuh warga Filipina boleh jejas pelancongan Sabah – Mohd Azis
- Newswav (Sinar Harian): "Ancaman rentas sempadan masih wujud di pantai timur Sabah – Mohd Azis"
- https://www.sinarharian.com.my/article/807962 dan https://www.sinarharian.com.my/article/808018 — liputan insiden
  (Menteri Pertahanan, Pesuruhjaya Polis Sabah, ESSCOM, Panglima ATM)

---

## 7. Cadangan kapsyen hantaran

**Versi penuh:**
> APA CERITA LAHAD DATU? Tujuh warga Filipina bersenjata ditahan di pesisir Tanjung Batu, Lahad Datu.
> Bekas Timbalan Menteri Dalam Negeri, Datuk Mohd Azis Jamman, gesa identiti dan motif mereka disiasat,
> dan Wisma Putra minta penjelasan tegas. Perbincangan penuh bersama Haizir Othman.
>
> Sumber: Sinar Hari Ini "Apa Cerita Lahad Datu", siaran langsung TikTok Sinar Harian (9 Dis 2026).
>
> #LahadDatu #Sabah #ESSCOM #Malaysia

**Versi pendek:**
> 7 warga Filipina bersenjata ditahan di Lahad Datu, Sabah. Dua daripadanya berpakaian menyerupai seragam
> polis Filipina. Datuk Mohd Azis Jamman gesa Wisma Putra minta penjelasan tegas. 🇲🇾
>
> Sumber: siaran langsung TikTok Sinar Harian (9 Dis 2026).
>
> #LahadDatu #Sabah #ESSCOM #Malaysia
