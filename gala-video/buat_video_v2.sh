#!/usr/bin/env bash
# Versi 9:16 v2 (penuh): sepanjang majlis + majlis anugerah + ucapan Datuk.
# Gambar landskap dipaparkan utuh dalam kad berbingkai emas (tanpa crop).
#
# usage: [PYTHON=venv/bin/python] [GALA_SRC=media] [GALA_SRC2=media2] [GALA_UCAPAN=media2/ucapan_v2.json] \
#        [FRAMES=N] ./buat_video_v2.sh [BILANGAN_PROSES]
#   FRAMES : hadkan bilangan frame (untuk ujian pantas), lalai = panjang penuh
#
# Hasil: output/Video_916v2.mp4 (H.264 10 Mb/s + AAC 192k). Fail kerja dalam work/.
set -euo pipefail
cd "$(dirname "$0")"
K=${1:-4}
PY=${PYTHON:-python3}
export PYTHON=$PY
WORK=work; OUT=output
mkdir -p "$WORK" "$OUT"
SF2=${SF2:-/usr/share/sounds/sf2/FluidR3_GM.sf2}
NFULL=$("$PY" -c 'import story_v2 as s; print(round(s.END * 30))')
END=$("$PY" -c "print(f'{$NFULL / 30:.3f}')")
N=${FRAMES:-$NFULL}

echo "== 1/4 muzik asli v2 (MIDI -> FluidSynth)"
"$PY" compose_v2.py "$WORK/score_v2.mid"
fluidsynth -ni -q -g 0.5 -r 48000 -o synth.polyphony=1024 -o synth.reverb.active=1 -o synth.chorus.active=1 \
  -o synth.reverb.room-size=0.82 -o synth.reverb.damp=0.35 -o synth.reverb.width=0.9 -o synth.reverb.level=0.75 \
  -F "$WORK/music_raw_v2.wav" "$SF2" "$WORK/score_v2.mid"

echo "== 2/4 kesan bunyi + mastering (-14 LUFS)"
"$PY" sfx_v2.py "$WORK/sfx_v2.f32" "$END"
"$PY" mix.py "$WORK/music_raw_v2.wav" "$WORK/sfx_v2.f32" "$END" "$WORK/audio_master_v2.wav"

echo "== 3/4 render 916v2 ($N frame, $K proses)"
./render_par.sh 916v2 "$N" "$WORK" "$K"
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$WORK/list_916v2.txt" -i "$WORK/audio_master_v2.wav" \
  -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$WORK/master_916v2.mp4"

echo "== 4/4 encode akhir"
./enc_delivery.sh "$WORK/master_916v2.mp4" "$OUT/Video_916v2.mp4" 10M
ls -la "$OUT"
