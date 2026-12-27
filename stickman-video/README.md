# Satu Payung – video cerita stickman 9:16

Filem pendek stickman (1080×1920, 30 fps, 2 minit 49 saat) yang dilukis, dibunyikan dan disunting sepenuhnya
dengan kod Python. Isteri menolak lelaki kaya demi suaminya yang miskin; bila suami sudah senang, dia pula yang
ditinggalkan. Satu payung merah bertampal mengikat keseluruhan cerita.

Tiada klip stok, tiada templat berbayar dan tiada servis awan. Video, audio dan model **tidak** disimpan dalam repo ini.

## Cara ia berfungsi

| Fail | Tugas |
| --- | --- |
| `audio/lines.py` | Skrip penuh, suara setiap watak dan pecahan sari kata. **Ubah cerita di sini.** |
| `audio/tts.py` | Rakam setiap ayat dengan VoxCPM2, kemudian "dengar semula" dengan Whisper untuk semak sebutan |
| `audio/pick.py` | Pilih rakaman, buang senyap di hujung, simpan ke `work/voice/` |
| `timeline.py` | Panjang setiap babak dikira daripada suara. Tukar ayat, semua babak ikut menyesuai |
| `rig.py` | Rangka stickman: tulang berukuran tetap, jadi setiap watak sentiasa ada satu kepala, dua tangan, dua kaki |
| `gfx.py` `props.py` `sets.py` `sets2.py` | Alat lukisan, barang, latar |
| `shots.py` | Koreografi 28 babak |
| `captions.py` | Sari kata yang menyala mengikut perkataan |
| `audio/music.py` | Muzik latar asli (digubah dalam kod, dimainkan oleh FluidSynth) |
| `audio/sfx.py` | Hujan, guruh, tapak kaki, gelang dan lain-lain, semuanya disintesis |
| `audio/mix.py` | Adunan: −14 LUFS, puncak bawah −1 dBTP, muzik turun sendiri bila ada suara |
| `render.py` | Lukis bingkai; juga boleh buat helaian pratonton |

## Pasang

```bash
sudo apt install ffmpeg fluidsynth musescore-general-soundfont-lossless
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Untuk rakam suara (sekali sahaja, ~12 GB RAM, sehingga seminit setiap ayat pada CPU 4 teras):

```bash
python3 -m venv .venv-voice && .venv-voice/bin/pip install -r requirements-voice.txt
.venv-voice/bin/python audio/tts.py --out work/tts
.venv/bin/python audio/pick.py work/tts film
```

## Hasilkan video

```bash
PY=.venv/bin/python JOBS=4 ./make_video.sh          # hasil: output/satu-payung.mp4
```

Tetapan asal menghasilkan fail sekitar 30 MB yang pada mata kasar sama seperti asal. Mahu kualiti lebih tinggi?
`CRF=26 MAXRATE=4M ./make_video.sh` (40 MB ke atas).

Pratonton pantas tanpa render penuh:

```bash
.venv/bin/python timeline.py                         # jadual babak
.venv/bin/python render.py sheet lihat.png reveal:8  # 8 gambar daripada satu babak
.venv/bin/python render.py at lihat.png 121.5 135    # gambar pada saat tertentu
```

## Buat episod baharu

1. Tulis ayat baharu dalam `LINES` dan pecahannya dalam `CAPS` (`audio/lines.py`). Jika ejaan sari kata tidak sama
   dengan skrip, program akan berhenti dan memberitahu ayat mana.
2. Jalankan `audio/tts.py --only n05,k01` untuk ayat yang berubah sahaja, kemudian `pick.py`.
3. Jalankan `make_video.sh`. Babak, gerak bibir, muzik dan kesan bunyi menyesuaikan diri dengan suara baharu.

## Lesen bahan

| Bahan | Lesen | Boleh guna komersial |
| --- | --- | --- |
| Suara: [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) | Apache-2.0 | Ya |
| Semakan sebutan: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | Ya |
| Bunyi alat muzik: MuseScore General SoundFont | MIT | Ya |
| Fon Baloo 2, Fredoka, Nunito, Poppins | SIL OFL 1.1 (teks dalam `fonts/`) | Ya |
| Lukisan, gubahan muzik, kesan bunyi | Dihasilkan oleh kod dalam folder ini | – |

Suara watak direka daripada penerangan bertulis, bukan tiruan suara sesiapa. Semasa muat naik ke Facebook, tandakan
video sebagai mengandungi kandungan AI kerana suaranya dijana AI.
