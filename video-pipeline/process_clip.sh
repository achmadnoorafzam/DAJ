#!/usr/bin/env bash
# Stage 1: one source clip -> corrected 10-bit intermediate video (CFR 30 fps, 1080x1920, BT.709 limited)
#          + audio aligned to the video and trimmed/padded to exactly the same length.
# usage: process_clip.sh SRC.mp4 LUMA.json OUT_BASENAME [START] [DUR]
#        BLUR=regions.json process_clip.sh ...   -> also blur faces/photos (privacy_blur.py, after brightening)
set -euo pipefail
SRC=$1; LUMA=$2; OUT=$3; START=${4:-0}; DUR=${5:-0}
SHARPEN=${SHARPEN:-"cas=strength=0.45:planes=1"}
BLUR=${BLUR:-}
HERE=$(cd "$(dirname "$0")" && pwd)
FPS=30; W=1080; H=1920
if [ "$DUR" = "0" ]; then DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC"); fi
python3 -I "$HERE/make_schedule.py" "$LUMA" "$OUT.sched.json" $FPS "$START" "$DUR" >&2
DN_INIT=$(cat "$OUT.sched.cmd.init")
SEEK=(); [ "$START" != "0" ] && SEEK=(-ss "$START" -t "$DUR")
# --- video ---
ffmpeg -nostdin -v error "${SEEK[@]}" -i "$SRC" -map 0:v:0 \
  -vf "fps=${FPS}:start_time=0,zscale=rangein=full:range=full,format=yuv420p16le,sendcmd=f=$OUT.sched.cmd,hqdn3d@dn=${DN_INIT}" \
  -f rawvideo -pix_fmt yuv420p16le - \
| python3 -I "$HERE/tonemap.py" $W $H "$OUT.sched.json" \
| if [ -n "$BLUR" ]; then python3 -I "$HERE/privacy_blur.py" $W $H "$BLUR"; else cat; fi \
| ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt yuv420p16le -s ${W}x${H} -r $FPS -i - \
  -vf "${SHARPEN},zscale=rangein=full:range=limited:matrixin=709:matrix=709:transferin=709:transfer=709:primariesin=709:primaries=709:dither=error_diffusion,format=yuv420p10le" \
  -c:v libx264 -preset faster -crf 12 -g 60 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$OUT.mkv"
# --- audio: pad start if audio begins after video, then pad/trim to the exact video length ---
NF=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$OUT.mkv")
VDUR=$(python3 -c "print(f'{$NF/$FPS:.6f}')")
ffmpeg -nostdin -v error -y "${SEEK[@]}" -i "$SRC" -map 0:a:0 \
  -af "aresample=48000:async=1:first_pts=0,apad,atrim=end=${VDUR},asetpts=PTS-STARTPTS" \
  -c:a pcm_f32le "$OUT.wav"
ADUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT.wav")
echo "$(basename "$OUT"): video_frames=$NF video_dur=$VDUR audio_dur=$ADUR" >&2
