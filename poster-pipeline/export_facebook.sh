#!/usr/bin/env bash
# Tukar PNG induk (2160x2700) kepada JPG sedia Facebook: 1638x2048 (4:5, sisi panjang 2048 px = saiz
# maksimum yang disimpan Facebook), sRGB, kroma 4:4:4 supaya teks merah/kuning kekal tajam.
#   guna: poster-pipeline/export_facebook.sh [FOLDER_PNG] [FOLDER_JPG]
set -euo pipefail
IN=${1:-output/posters}
OUT=${2:-$IN/facebook}
mkdir -p "$OUT"
for f in "$IN"/*.png; do
  b=$(basename "${f%.png}")
  convert "$f" -filter Lanczos -resize 1638x2048 -strip -colorspace sRGB \
          -sampling-factor 4:4:4 -quality 92 "$OUT/$b.jpg"
  echo "$OUT/$b.jpg"
done
