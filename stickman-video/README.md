# Video cerita stickman 9:16

Filem pendek stickman yang dilukis, disuarakan, dimuzikkan dan disunting dengan kod Python. Reka bentuk, gerakan, suara dan
semakan kualiti sentiasa sama. **Yang berubah hanya cerita.**

| Episod | Cerita | Panjang | Saiz |
| --- | --- | --- | --- |
| `satu_payung` | Isteri menolak lelaki kaya demi suami yang miskin. Bila suami senang, dia pula yang ditolak. | 2:49 | 30 MB |
| `satu_payung_2` | "Satu Payung" versi baharu: anak sakit, lelaki kaya bayar bil hospital, isteri tahan diri, suami pula yang tewas. | 2:47 | 32 MB |
| `bawah_bumbung_dia` | "Satu Payung 2", sambungannya: isteri yang diceraikan kahwin lagi supaya anaknya ada tempat berteduh, tetapi bumbung besar itu berkunci dari luar. | 4:11 | 36 MB |
| `selangkah_lagi` | "Satu Payung 3", sambungannya: Azli membakar lukisan "KITA" dan payung lama. Mira lari, berhenti di pagar, berpatah balik... sampai dia terjumpa abunya. | 4:42 | 37 MB |
| `gelang_ditebus` | "Satu Payung 4", sambungannya: yang membuka pintu untuk Mira ialah Sofea, perempuan yang merampas suaminya dulu, dengan lebam yang sama. Di seberang jalan, Rizal menghulur gelang kahwin yang ditebusnya. | 5:27 | 52 MB |
| `payung_terakhir` | "Satu Payung 5", episod terakhir: Azli datang mengamuk, dan Rizal yang dulu membiarkan Mira kehujanan kini menjadi payung untuk Shila. Mira memaafkannya, tetapi belajar berdiri sendiri. | 5:01 | 49 MB |
| `satu_payung_penuh` | "Satu Payung" penuh: kelima-lima episod dalam satu filem, tanpa pembuka dan kad penutup yang berulang. Cara membuatnya di bawah. | 20:03 | 183 MB |
| `mak_tunggu` | Anak yang selalu sibuk akhirnya balik kepada mak yang menunggu di sebelah telefon. | 0:45 | 4 MB |
| `satu_jam` | "Dua Pilihan 1": skrin terbahagi dua, orang yang sama, satu jam setiap malam. Atas menonton video lucu, bawah belajar baiki telefon. Muzik dan teks sahaja. | 0:54 | 6 MB |
| `rm5_sehari` | "Dua Pilihan 2": RM5 yang sama setiap hari. Atas membeli air manis, bawah menyimpannya dalam tin. Setahun kemudian motor mereka rosak. Bingkai tenang: latar kosong, satu gerakan dan satu ayat pada satu masa. | 0:53 | 3 MB |

Video, rakaman suara dan model tidak disimpan dalam repo ini.

## Buat episod baharu

Dalam Claude Code, minta sahaja: *"Buat video stickman: anak yang malu dengan kerja ayahnya."* Skill `stickman-video` dalam
`.claude/skills/` akan digunakan secara automatik. Untuk sambungan, sebut tajuk filemnya: *"Buat sambungan Satu Payung 4: ..."*

Ada dua siri. **Satu Payung**: satu keluarga, dengan suara. **Dua Pilihan**: motivasi gaya perbandingan, 30 hingga 60 saat, skrin atas dan bawah, muzik dan teks sahaja:
*"Buat Dua Pilihan episod 3: Hari Pertama."* Siri kedua tidak perlukan pemasangan suara (`bash $K/setup.sh draw` sudah cukup), dan episod baharunya bermula sebagai salinan `rm5_sehari`.

Sesi baharu tidak ingat perbualan lama. Ia membaca `CLAUDE.md`, skill, buku siri
(`.claude/skills/stickman-video/references/series.md`: siapa setiap watak dan apa sudah berlaku) dan fail episod lama di sini.

Kalau mahu buat sendiri:

```bash
K=.claude/skills/stickman-video
bash $K/setup.sh                                        # sekali untuk setiap komputer: 11 GB, tanpa akaun, tanpa kad grafik
bash $K/studio voices ~/Downloads/stickman-video.skill  # ambil rakaman asal sebelas suara daripada pakej skill
bash $K/studio same                                     # bukti bahawa lukisannya masih sama
bash $K/studio new stickman-video/episodes/nama "Judul" # salin contoh, kemudian tulis semula 4 fail di dalamnya
bash $K/studio voice stickman-video/episodes/nama       # rakam suara
bash $K/studio make stickman-video/episodes/nama        # semak setiap bingkai, adun bunyi, render, uji fail
```

| Fail episod | Isi |
| --- | --- |
| `story.py` | ayat, siapa bercakap, susunan babak |
| `shots.py` | apa yang dilihat dalam setiap babak |
| `score.py` | muzik mana untuk babak mana |
| `sound.py` | bunyi persekitaran, tapak kaki, kesan bunyi |
| `takes.json` | ditulis sendiri: rakaman mana yang dipilih untuk setiap ayat, supaya filem boleh dibuat semula sama tepat |

Panduan penuh ada dalam `.claude/skills/stickman-video/references/`, termasuk gambar rujukan semua watak dalam `references/sheets/`.
Panduan bergambar dalam Bahasa Melayu dibina dengan `python3 stickman-video/panduan/buat_panduan.py`.

## Filem penuh daripada beberapa episod

`satu_payung_penuh` tidak menyambung video yang sudah siap. Setiap bahagian (`b1` hingga `b5`) ialah episod biasa yang memakai fail episod asalnya, dan hanya mengubah apa yang
perlu: babak yang ditinggalkan, gambar yang dibetulkan. Muzik dan bunyi dipotong daripada episod asal supaya kedengaran sama.

```bash
K=$PWD/.claude/skills/stickman-video; PY=~/.cache/stickman/render/bin/python
cd stickman-video/episodes/satu_payung_penuh
bash suara.sh                       # rakam semula suara bahagian 1-4
$PY potong.py                       # bahagian 5 memakai rakaman episod 5 (kalau belum ada: bash $K/studio voice ../payung_terakhir)
for b in b1 b2 b3 b4 b5; do bash $K/studio audit $b; bash $K/studio mix $b; done
$PY gabung.py lukis; $PY gabung.py tepi; $PY gabung.py bunyi; $PY gabung.py sambung
$PY gabung.py semak; $PY gabung.py dengar; $PY gabung.py skrip
```

## Nota tentang `satu_payung`

Itu filem pertama, dan gaya siri ini datang daripadanya. Suaranya dirakam sebelum skill ini wujud, jadi jangan jalankan `studio voice`
pada episod itu: rakaman baharu akan berbeza sedikit daripada video yang sudah diterbitkan.

## Lesen bahan

| Bahan | Lesen | Boleh guna komersial |
| --- | --- | --- |
| Suara: [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) | Apache-2.0 | Ya |
| Semakan sebutan: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | Ya |
| Bunyi alat muzik: MuseScore General SoundFont | MIT | Ya |
| Fon Baloo 2, Fredoka, Nunito, Poppins | SIL OFL 1.1 (teks dalam `engine/fonts/`) | Ya |
| Lukisan, gubahan muzik, kesan bunyi | Dihasilkan oleh kod dalam repo ini | - |

Suara watak direka daripada penerangan bertulis, bukan tiruan suara sesiapa. Semasa muat naik filem yang bersuara ke Facebook, hidupkan label kandungan AI,
kerana suaranya dijana AI. Siri "Dua Pilihan" tiada suara.
