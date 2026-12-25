#!/usr/bin/env bash
# ./build.sh <folder_kerja> <hasil.mp4>
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; W="$1"; O="$2"; mkdir -p "$W"
python3 "$D/audio.py" "$W/audio.wav"
node "$D/render.js" "$W/frames"
# loudnorm dua laluan (linear) -> -14 LUFS
LN="I=-14:TP=-1.5:LRA=11"
M=$(ffmpeg -hide_banner -i "$W/audio.wav" -af "loudnorm=$LN:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p' |
  python3 -c 'import json,sys;d=json.load(sys.stdin);print(":".join(f"measured_{k}={d[v]}" for k,v in dict(I="input_i",TP="input_tp",LRA="input_lra",thresh="input_thresh").items())+":offset="+d["target_offset"])')
ffmpeg -v error -y -framerate 30 -i "$W/frames/%05d.jpg" -i "$W/audio.wav" \
  -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -af "loudnorm=$LN:$M:linear=true,aresample=48000" \
  -c:v libx264 -preset slow -crf 20 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -shortest -movflags +faststart -metadata title="Berat Sama Dipikul" "$O"
