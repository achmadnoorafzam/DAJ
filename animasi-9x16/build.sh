#!/usr/bin/env bash
# Bina video penuh: aset -> render bingkai (Playwright) -> bunyi (NumPy) -> gabung (FFmpeg)
set -euo pipefail
cd "$(dirname "$0")"

WORKERS="${WORKERS:-3}"
NAME="${NAME:-video_9x16}"

for f in assets/src/main.jpg assets/src/1.jpg assets/src/2.jpg assets/src/3.jpg assets/src/4.jpg; do
  [ -f "$f" ] || { echo "Tiada $f — letak imej sumber dahulu (lihat README.md)"; exit 1; }
done
if [ ! -f assets/kandungan.json ]; then
  cp kandungan.contoh.json assets/kandungan.json
  echo "AMARAN: assets/kandungan.json dicipta daripada contoh — ubah teks kemudian jalankan semula."
fi
[ -d node_modules/@fontsource/anton ] || npm install --no-audit --no-fund

python3 -I prepare_assets.py
node render.cjs video "output/${NAME}_tanpa_audio.mp4" "$WORKERS"
python3 -I sfx.py output/cues.json output/sfx.wav
python3 -I mux.py "output/${NAME}_tanpa_audio.mp4" output/sfx.wav "output/${NAME}.mp4"
node render.cjs stills 3.0,34.0 >/dev/null
cp output/stills/t_003.00.png output/cover_soalan.png
cp output/stills/t_034.00.png output/cover_akhir.png
ls -lh output/*.mp4 output/cover_*.png
