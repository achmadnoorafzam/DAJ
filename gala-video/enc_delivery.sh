#!/bin/bash
# usage: enc_delivery.sh IN OUT BITRATE
# Encode akhir dua laluan (H.264 High 4.2 + AAC 192k, BT.709, faststart) daripada master CRF 17.
set -e
IN=$1; OUT=$2; BR=$3; LOG=$(mktemp -u "$(dirname "$OUT")/pass_XXXX")
COMMON="-c:v libx264 -preset slow -b:v $BR -maxrate 20M -bufsize 30M -profile:v high -level:v 4.2 -g 60 -bf 3 -pix_fmt yuv420p"
ffmpeg -nostdin -v error -y -i "$IN" -map 0:v $COMMON -pass 1 -passlogfile "$LOG" -an -f null /dev/null
ffmpeg -nostdin -v error -y -i "$IN" -map 0:v -map 0:a $COMMON -pass 2 -passlogfile "$LOG" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
rm -f "$LOG"*
echo "done $OUT"
