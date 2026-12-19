#!/usr/bin/env bash
# usage: render_par.sh LAYOUT TOTAL_FRAMES OUTDIR NCHUNK   (jalankan dari folder ini; PYTHON=venv/bin/python)
set -euo pipefail
L=$1; N=$2; OUT=$3; K=${4:-4}
mkdir -p "$OUT"
pids=()
for ((i=0; i<K; i++)); do
  f0=$(( N * i / K )); f1=$(( N * (i + 1) / K ))
  "${PYTHON:-python3}" render.py video --layout "$L" --from $f0 --to $f1 --out "$OUT/chunk_${L}_$i.mp4" > "$OUT/log_${L}_$i.txt" 2>&1 &
  pids+=($!)
done
rc=0
for p in "${pids[@]}"; do wait $p || rc=1; done
: > "$OUT/list_$L.txt"
for ((i=0; i<K; i++)); do echo "file 'chunk_${L}_$i.mp4'" >> "$OUT/list_$L.txt"; done
echo "done rc=$rc"
exit $rc
