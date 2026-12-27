#!/usr/bin/env bash
# Suara siap di work/voice -> adun audio -> render semua bingkai -> satu MP4 kecil sedia muat naik.
#   PY=.venv/bin/python JOBS=4 ./make_video.sh [output/satu-payung.mp4]
set -euo pipefail
cd "$(dirname "$0")"
export PY="${PY:-python3}" PARTS=12 OMP_NUM_THREADS=1
JOBS="${JOBS:-$(nproc)}"
OUT="${1:-output/satu-payung.mp4}"
mkdir -p work/seg "$(dirname "$OUT")"

"$PY" audio/mix.py work/mix.wav --stems work/stems
seq 0 $((PARTS - 1)) | xargs -P "$JOBS" -I{} sh -c '"$PY" render.py seg {} "$PARTS" work/seg/s{}.mkv'
for i in $(seq 0 $((PARTS - 1))); do echo "file 's$i.mkv'"; done > work/seg/list.txt

ffmpeg -y -v error -stats -f concat -safe 0 -i work/seg/list.txt -i work/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slower -tune animation -crf "${CRF:-29.5}" -aq-mode 3 -maxrate "${MAXRATE:-2500k}" -bufsize 5M \
  -profile:v high -level 4.1 -g 90 \
  -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
