#!/usr/bin/env bash
# Gabung semua klip *.mp4 dalam SRC_DIR (ikut susunan nama fail) menjadi satu video yang telah dibaiki.
# usage: run_all.sh SRC_DIR WORK_DIR OUT.mp4
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$1; WORK=$2; OUT=$3
mkdir -p "$WORK"
ids=()
while IFS= read -r f; do
  id=$(basename "$f" .mp4)
  echo ">> $id: analisis kecerahan"
  python3 -I "$HERE/luma_stats.py" "$f" "$WORK/luma_$id.json"
  echo ">> $id: denoise + pencerahan adaptif + tajamkan"
  "$HERE/process_clip.sh" "$f" "$WORK/luma_$id.json" "$WORK/c_$id"
  ids+=("$id")
done < <(find "$SRC" -maxdepth 1 -name '*.mp4' | sort)
echo ">> gabung ${#ids[@]} klip"
python3 -I "$HERE/assemble.py" "$WORK" "$OUT" "${ids[@]}"
