#!/usr/bin/env bash
# Bina video Reels 9:16 lengkap dari awal: syot -> muzik -> mastering -> susun & encode.
# usage: build.sh SRC_VIDEO POSTER.jpg WORKDIR OUT.mp4 [CONFIG.json]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$1; POSTER=$2; WORK=$3; OUT=$4; CFG=${5:-"$HERE/ambil-peduli.json"}
JOBS=${JOBS:-3}
mkdir -p "$WORK/shots" "$(dirname "$OUT")"

echo ">> fon"
"$HERE/fetch_fonts.sh" > /dev/null

echo ">> statistik kecerahan sumber"
[ -s "$WORK/luma_src.json" ] || python3 -I "$HERE/../video-pipeline/luma_stats.py" "$SRC" "$WORK/luma_src.json"

echo ">> syot: stabil + tempo + gred ($JOBS selari)"
python3 -I -c "import json,sys; print('\n'.join(s['id'] for s in json.load(open(sys.argv[1]))['shots']))" "$CFG" \
  | xargs -P "$JOBS" -I{} python3 -I "$HERE/shots.py" "$CFG" "$SRC" "$WORK" {}

echo ">> muzik asli + mastering (-14 LUFS, -1.5 dBTP)"
python3 -I "$HERE/music.py" "$CFG" "$WORK/music_raw.wav"
python3 -I "$HERE/master.py" "$WORK/music_raw.wav" "$WORK/music_master.wav"

echo ">> susun, grafik & encode akhir"
python3 -I "$HERE/compose.py" "$CFG" "$WORK" "$POSTER" "$OUT" --audio "$WORK/music_master.wav"
echo ">> siap: $OUT"
