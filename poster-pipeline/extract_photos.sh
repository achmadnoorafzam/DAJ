#!/usr/bin/env bash
# Ekstrak & bersihkan gambar pegun daripada video Laporan Khas Kayu Madang (VID-20261218-WA0007.mp4)
# untuk digunakan dalam poster. Masa (saat) & kawasan potongan (x0 y0 x1 y1) diukur pada video 576x1024.
#   guna: poster-pipeline/extract_photos.sh VIDEO.mp4 [FOLDER_OUTPUT]
set -euo pipefail
VIDEO=${1:?guna: $0 VIDEO.mp4 [FOLDER_OUTPUT]}
OUT=${2:-work/posters/photos}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
E="python3 $HERE/enhance_still.py"
#                     t0     t1     x0  y0  x1  y1   fail
$E "$VIDEO"          3.3    8.2     0 178 576 540  "$OUT/smoke.png"      --ref first   # Gambar fail: kebakaran di tapak Kayu Madang
$E "$VIDEO"          8.6   13.8     0 178 576 540  "$OUT/heap.png"       --ref first   # Gambar fail: timbunan sampah berasap
$E "$VIDEO"         30.3   38.8     0 178 576 500  "$OUT/aerial.png"     --ref first   # Gambar: tapak Kayu Madang (FB Sabahan Page Bah)
$E "$VIDEO"        45.25  45.92     0 178 576 540  "$OUT/sepanggar.png"  --ref last    # Gambar: FB Sabahan Page Bah
echo "Siap: $OUT"
