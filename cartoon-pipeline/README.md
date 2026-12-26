# cartoon-pipeline – “Abang Dah Makan”

Kartun 2D pandang sisi, 9:16 (1080×1920, 30 fps), bawah 3 minit. **Semuanya dijana dengan kod** – watak,
latar, animasi, suara, muzik, kesan bunyi dan sari kata. Tiada stok video, tiada sampel audio luar.

> **Jalan cerita:** seorang lelaki kaya cuba memujuk seorang isteri meninggalkan suaminya, seorang buruh
> binaan yang miskin. Setiap malam suaminya pulang dengan sebungkus nasi dan satu ayat yang sama:
> “Abang dah makan.”

Repo ini simpan **skrip sahaja**. Video, audio dan model suara tidak dimasukkan (lihat `.gitignore`).

## Cara bina

Perlu: Node 22+, Python 3.11+, FFmpeg, FluidSynth dan soundfont MuseScore General.

```bash
sudo apt install ffmpeg fluidsynth musescore-general-soundfont-lossless
npm ci
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# 1. suara (model VoxCPM2 dimuat turun berasingan, lihat voice/gen.py)
VOXCPM=models/voxcpm2 python voice/gen.py work/seeds work/takes 4
python voice/pick.py work/takes work/seeds work/chosen models/whisper   # pilih take terbaik + masa setiap perkataan

# 2. kiu -> muzik -> adunan audio
npm run cues
python audio/score.py work/cues.json work/stems
python audio/mix.py  work/cues.json work/stems work/chosen work/mix.wav work/takes

# 3. gambar + gabung
npm run render          # satu segmen setiap babak, 4 proses selari
npm run mux             # -> ../output/abang-dah-makan.mp4
```

Ubah satu babak sahaja: `node src/render.js work/seg --only s6c,s6d`, kemudian `npm run mux`.
Saiz fail akhir kira-kira 51 MB. Tambah `-- --crf 22` pada `npm run mux` untuk kualiti (dan saiz) lebih tinggi, atau `-- --crf 28` untuk fail lebih kecil.
Lihat bingkai pegun: `node src/still.js semak.png w=360 s6c@.5 s8b@.4`.

## Susunan

| Fail | Fungsi |
| --- | --- |
| `voice/script.json` | dialog, watak dan gaya lakonan |
| `voice/timeline.json` | masa setiap perkataan + bukaan mulut (dijana `pick.py`) |
| `src/scenes/*.js` | setiap babak: kamera, lakonan, kesan bunyi |
| `src/direct.js` | pengarah: garis masa, peralihan, sari kata |
| `src/body.js`, `heads.js`, `props.js`, `sets.js` | watak, prop dan latar |
| `audio/score.py` | gubahan asal (MIDI → FluidSynth), ikut masa babak |
| `audio/sfx.py` | kesan bunyi disintesis dengan numpy |
| `audio/mix.py` | adunan, −14 LUFS |

Untuk cerita baharu: tukar `voice/script.json` dan fail dalam `src/scenes/`; enjin yang lain boleh diguna semula.

## Lesen bahan

| Bahan | Lesen |
| --- | --- |
| Suara: [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) – suara rekaan, bukan klon orang sebenar | Apache-2.0 |
| Soundfont: MuseScore General | MIT |
| Fon: Nunito, Baloo 2, Patrick Hand, Caveat Brush (pakej `@fontsource`) | SIL OFL 1.1 |
| Lukisan, cerita, muzik, kesan bunyi | asal, dijana skrip dalam folder ini |

Suara dalam video dijana AI. Hidupkan label “AI” semasa memuat naik ke Facebook, Instagram atau TikTok.
