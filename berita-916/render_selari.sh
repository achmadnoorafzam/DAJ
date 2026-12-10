#!/usr/bin/env bash
# Render timeline panjang secara selari:
#   1) campuran audio sekali (--audio-only)
#   2) N bahagian video serentak (--no-audio --range), setiap satu proses sendiri
#   3) cantum bahagian (concat, stream copy) dan mux audio
#
#   ./render_selari.sh timeline.json sumber.mp4 overlays.json output/video.mp4 [bilangan_bahagian=3]
#
# Pemboleh ubah persekitaran: PY (lalai python3), CRF (lalai 22), PRESET (lalai medium),
# VO_DIR (folder fail VO ElevenLabs, pilihan).
# Pada 4 teras CPU: 1 proses ~15 fps; 3 bahagian serentak ~27 fps (video 34 min = render ~40 min).
set -euo pipefail
[ $# -ge 4 ] || { sed -n 2,11p "$0"; exit 1; }
TL=$1 SRC=$2 OV=$3 OUT=$4 N=${5:-3}
PY=${PY:-python3} CRF=${CRF:-22} PRESET=${PRESET:-medium}
DIR=$(cd "$(dirname "$0")" && pwd)
BASE=${OUT%.*}
VO=()
[ -n "${VO_DIR:-}" ] && VO=(--vo-dir "$VO_DIR")
mkdir -p "$(dirname "$OUT")"
WORK=$(mktemp -d "${BASE}_bahagian.XXXX")
trap 'rm -rf "$WORK"' EXIT
WORK=$(cd "$WORK" && pwd)   # laluan mutlak: senarai concat dibaca relatif kepada foldernya sendiri

TOTAL=$("$PY" -I -c 'import json,sys; sys.path.insert(0,sys.argv[1]); import build_news as b
tl=json.load(open(sys.argv[2],encoding="utf-8")); print(b.compile_timeline(tl,sys.argv[3] or None)[1])' \
  "$DIR" "$TL" "${VO_DIR:-}")
TITLE=$("$PY" -I -c 'import json,sys; print(json.load(open(sys.argv[1],encoding="utf-8"))["style"].get("title","Berita"))' "$TL")
echo "jumlah ${TOTAL}s, ${N} bahagian"

echo "audio ..."
"$PY" -I "$DIR/build_news.py" --timeline "$TL" --src "$SRC" --overlays "$OV" ${VO[@]+"${VO[@]}"} --out "$OUT" --audio-only \
  > "$WORK/audio.log" 2>&1 || { tail -20 "$WORK/audio.log"; exit 1; }
WAV="$BASE.wav"

# sempadan bahagian pada saat bulat = sempadan frame (30 fps)
STEP=$("$PY" -I -c "import math,sys; print(math.ceil(float(sys.argv[1]) / int(sys.argv[2])))" "$TOTAL" "$N")
pids=()
for ((i = 0; i < N; i++)); do
  a=$((i * STEP)); b=$(((i + 1) * STEP))
  "$PY" -I "$DIR/build_news.py" --timeline "$TL" --src "$SRC" --overlays "$OV" ${VO[@]+"${VO[@]}"} --out "$WORK/p$i.mp4" \
    --no-audio --range "$a,$b" --crf "$CRF" --preset "$PRESET" > "$WORK/p$i.log" 2>&1 &
  pids+=($!)
done
fail=0
for i in "${!pids[@]}"; do
  if ! wait "${pids[$i]}"; then echo "bahagian $i gagal:"; tail -20 "$WORK/p$i.log"; fail=1; fi
done
[ "$fail" -eq 0 ] || exit 1
grep -h "^siap:\|AMARAN" "$WORK"/p*.log || true

for ((i = 0; i < N; i++)); do printf "file '%s'\n" "$WORK/p$i.mp4"; done > "$WORK/senarai.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$WORK/senarai.txt" -c copy "$WORK/video.mp4"
ffmpeg -v error -y -i "$WORK/video.mp4" -i "$WAV" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart -metadata "title=$TITLE" "$OUT"
ls -la "$OUT"
echo SIAP
