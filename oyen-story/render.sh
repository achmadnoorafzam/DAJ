#!/bin/bash
# Parallel, resumable render: one single-threaded Blender per core; existing frames are skipped.
# usage: render.sh FRAMEDIR [W H SAMPLES WORKERS]
cd "$(dirname "$0")"; O=$1; W=${2:-540}; H=${3:-960}; S=${4:-8}; N=${5:-$(nproc)}; mkdir -p "$O"
for ((i=0;i<N;i++)); do
  L=$(python3 -c "
o=[*range(0,720,24),*range(12,720,24)]; s=set(o); o+=[f for f in range(720) if f not in s]
print(','.join(map(str,o[$i::$N])))")
  blender -b --factory-startup --python-exit-code 1 -P scene.py -- "$O" $W $H $S 1 "$L" > "$O/worker$i.log" 2>&1 &
done
wait; n=$(ls "$O"/[0-9]*.jpg | wc -l); echo "$n/720 frames"; [ "$n" = 720 ]
