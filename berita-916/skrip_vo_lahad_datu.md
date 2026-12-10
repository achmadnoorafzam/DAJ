# Skrip Voice Over (BM, gaya berita) — Insiden Lahad Datu

Video: `output/berita_lahad_datu_916_sedia_vo.mp4` (9:16, 1080×1920, ±1:42)
Sumber: siaran langsung TikTok Sinar Harian, 9 Dis 2026 (tetamu: Datuk Azis Jamman)

Video sedia-VO sudah ada sari kata, grafik, muzik latar dan suara asal tetamu (SOT).
Ruang VO1–VO7 dibiarkan kosong untuk suara ElevenLabs anda.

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
| Speed | 1.00 (naikkan ke 1.05–1.10 jika klip melebihi had masa di bawah) |
| Format | MP3 44.1 kHz, atau WAV jika pelan anda membenarkan |

Panduan:
- **Jana setiap segmen secara berasingan** (VO1 hingga VO7) dan namakan fail `VO1.mp3`, `VO2.mp3` … `VO7.mp3`.
- Tampal teks dalam blok **"Teks untuk ElevenLabs"**, bukan teks sari kata. Nombor dan akronim sudah dieja
  supaya sebutannya betul (cth. `2013` → "dua ribu tiga belas", `ESSCOM` → "Eskom").
- VO4 dan VO5 berakhir dengan koma kerana disambung terus oleh suara Azis. Jika intonasinya kedengaran
  seperti ayat tamat, jana semula atau gantikan koma dengan "…".
- Untuk jeda lebih panjang dalam model v2: `<break time="0.4s" />`. Model v3 tidak menyokong tag ini.
- Jumlah ±830 aksara, jadi muat dalam kuota percuma. **Pelan percuma ElevenLabs tidak termasuk lesen komersial.**
  Untuk page yang dimonetisasi, gunakan pelan berbayar (Starter ke atas). Semak terma semasa.

---

## 2. Jadual masa (untuk letak VO dalam CapCut / VN)

"Masuk pada" ialah masa dalam video sedia-VO. Jangan biarkan suara melebihi **had masa**.
Kalau terlebih, segmen SOT seterusnya akan bertindih.

| Segmen | Masuk pada | Had masa suara | Gambar | Tajuk di skrin |
|---|---|---|---|---|
| VO1 | 0:00.2 | 4.3 s | Studio, hos baca kenyataan | 7 INDIVIDU BERSENJATA DITAHAN DI PERAIRAN SABAH |
| VO2 | 0:05.1 | 13.2 s | Studio + grafik "7 ditahan" & "Barang rampasan" | (sama) |
| VO3 | 0:18.9 | 9.8 s | Studio + lencana "Imbas kembali 2013" | (sama) |
| VO4 | 0:29.3 | 4.2 s | Skrin pisah, fokus Azis | TIDAK BOLEH DIPANDANG RINGAN – AZIS JAMMAN |
| *SOT1* | *0:33.9* | *16.4 s* | *Suara asal Azis* | |
| VO5 | 0:50.5 | 10.2 s | Skrin pisah | "WISMA PUTRA PERLU MINTA PENJELASAN TEGAS" |
| *SOT2* | *1:01.1* | *13.0 s* | *Suara asal Azis* | |
| VO6 | 1:14.2 | 5.5 s | Fokus Azis | "BOT ADA, ENJIN ADA, MINYAK PULA TIADA" |
| *SOT3* | *1:20.1* | *9.1 s* | *Suara asal Azis* | |
| VO7 | 1:29.4 | 9.6 s | Skrin pisah | KEADAAN DI PANTAI TIMUR SABAH DILAPOR TERKAWAL |
| END | 1:39.5 | — | Kad penutup | |

Had masa dikira pada ±5.3 suku kata sesaat, iaitu kadar bacaan berita biasa.

---

## 3. Skrip penuh

### VO1 — pembuka (±4 s)
Sari kata: Tujuh individu bersenjata ditahan di perairan Lahad Datu, Sabah.

Teks untuk ElevenLabs:
```
Tujuh individu bersenjata ditahan di perairan Lahad Datu, Sabah.
```

### VO2 — butiran tangkapan (±13 s)
Sari kata: Menurut Menteri Pertahanan, Datuk Seri Mohamed Khaled Nordin, dua daripada mereka berpakaian menyerupai seragam polis Filipina. Pemeriksaan turut menemui senjata api dan ves kalis peluru.

Teks untuk ElevenLabs:
```
Menurut Menteri Pertahanan, Datuk Seri Mohamed Khaled Nordin, dua daripada mereka berpakaian menyerupai seragam polis Filipina. Pemeriksaan turut menemui senjata api dan ves kalis peluru.
```
(Grafik di skrin: 2 berpakaian seragam, 5 berpakaian biasa; rampasan: raifal M16, M4 dengan pelancar bom tangan, 3 pucuk pistol, 3 ves kalis peluru, sebilah parang.)

### VO3 — tindakan & latar (±10 s)
Sari kata: Kesemua mereka diserahkan kepada polis. Insiden ini mengimbau kembali pencerobohan di Tanduo, Lahad Datu, pada 2013.

Teks untuk ElevenLabs:
```
Kesemua mereka diserahkan kepada polis. Insiden ini mengimbau kembali pencerobohan di Tanduo, Lahad Datu, pada tahun dua ribu tiga belas.
```

### VO4 — perkenal tetamu (±4 s)
Sari kata: Bekas Timbalan Menteri Dalam Negeri, Datuk Azis Jamman, berkata…

Teks untuk ElevenLabs:
```
Bekas Timbalan Menteri Dalam Negeri, Datuk Azis Jamman, berkata,
```

> **SOT1, suara asal Azis (16 s):** "Insiden ini tidak boleh kita pandang ringan dan [tidak boleh] dianggap sebagai jenayah
> rentas sempadan biasa semata-mata, khususnya apabila melibatkan rampasan senjata yang dilaporkan mempunyai
> keupayaan ketenteraan."

### VO5 — reaksi kerajaan (±10 s)
Sari kata: Jurucakap kerajaan, Fahmi Fadzil, dilaporkan berkata kerajaan belum bercadang menghantar nota diplomatik kepada Filipina. Bagaimanapun, Azis berkata…

Teks untuk ElevenLabs:
```
Jurucakap kerajaan, Fahmi Fadzil, dilaporkan berkata kerajaan belum bercadang menghantar nota diplomatik kepada Filipina. Bagaimanapun, Azis berkata,
```

> **SOT2, suara asal Azis (13 s):** "Wisma Putra perlu menulis surat kepada negara jiran kita ataupun kepada Kedutaan
> Filipina di Malaysia untuk minta penjelasan yang tegas. Apa sebab anggota keselamatan mereka berada dalam perairan kita?"

### VO6 — isu aset (±5 s)
Sari kata: Azis turut mendakwa, aset keselamatan di pantai timur Sabah masih tidak mencukupi.

Teks untuk ElevenLabs:
```
Azis turut mendakwa, aset keselamatan di pantai timur Sabah masih tidak mencukupi.
```

> **SOT3, suara asal Azis (9 s):** "Kalau pun ada bot, bot laju, enjin dia rosak. Ada enjin, bot pula tiada.
> Bila bot ada, enjin ada, minyak pula tiada."

### VO7 — penutup (±10 s)
Sari kata: Menurut Azis, ESSCOM memaklumkan keadaan di pantai timur Sabah masih terkawal, dan orang ramai diminta tidak panik. Siasatan lanjut sedang dijalankan.

Teks untuk ElevenLabs:
```
Menurut Azis, Eskom memaklumkan keadaan di pantai timur Sabah masih terkawal, dan orang ramai diminta tidak panik. Siasatan lanjut sedang dijalankan.
```

---

## 4. Cara gabungkan VO dengan video

**Cara A (disyorkan): render semula secara automatik.**
Hantar fail `VO1.mp3` hingga `VO7.mp3` (contohnya pautan Google Drive). Saya akan render semula.
Atau jalankan sendiri:
```
python build_news.py --timeline timeline_lahad_datu.json --src <video_asal.mp4> \
  --overlays overlays.json --vo-dir <folder_VO> --out output/berita_lahad_datu_916_final.mp4
```
Kelebihan cara ini:
- Panjang setiap segmen mengikut panjang suara sebenar, jadi had masa tidak perlu dikejar.
- Muzik diperlahankan sendiri di bawah suara.
- Sari kata diselaraskan dengan jeda dalam suara.
- Kenyaringan akhir −14 LUFS.

**Cara B: CapCut / VN.**
1. Import `berita_lahad_datu_916_sedia_vo.mp4`.
2. Letak setiap fail VO pada masa "Masuk pada" dalam jadual di atas.
3. Pastikan setiap VO tidak melebihi had masa. Kalau terlebih, jana semula dengan speed 1.05–1.10.
4. Laraskan kekuatan VO supaya sama dengan suara Azis dalam segmen SOT (biasanya +0 hingga +3 dB).

---

## 5. Perkara yang perlu disemak sebelum siar

- Gelaran **Fahmi Fadzil**. Dalam siaran disebut "Dato' Sri", jadi sahkan gelaran rasmi terkini sebelum ditambah.
- Dakwaan tentang aset keselamatan ialah **pandangan Azis** dan dikekalkan dengan atribusi
  ("Azis turut mendakwa…"). Jangan tukar menjadi fakta.
- Tarikh: video dirakam 9 Dis 2026 dan penahanan berlaku malam sebelumnya (8 Dis). Kalau disiarkan lewat,
  tukar tarikh pada pengepala (`style.date` dalam `timeline_lahad_datu.json`).
- Tukar jenama "BERITA SEMASA" kepada nama page anda.
- Label AI: suara dijana AI, jadi tandakan "AI info" di Facebook/Instagram atau "AI-generated" di TikTok.
  Kad penutup sudah menyebut "Suara latar dijana AI".
- Hak cipta: rakaman ialah milik Sinar Harian. Kredit sudah dipaparkan. Untuk page yang dimonetisasi,
  sebaiknya dapatkan kebenaran. Video yang banyak menggunakan rakaman pihak lain boleh dikenakan
  "unoriginal content" oleh Meta (jangkauan dikurangkan, monetisasi disekat).

---

## 6. Cadangan kapsyen hantaran (pilihan)

> 7 individu bersenjata ditahan di perairan Lahad Datu, Sabah. Dua daripadanya berpakaian menyerupai seragam
> polis Filipina. Bekas Timbalan Menteri Dalam Negeri, Datuk Azis Jamman, gesa Wisma Putra minta penjelasan tegas. 🇲🇾
>
> Sumber: siaran langsung TikTok Sinar Harian (9 Dis 2026).
>
> #LahadDatu #Sabah #ESSCOM #BeritaTerkini #Malaysia
