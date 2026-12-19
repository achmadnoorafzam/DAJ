#!/usr/bin/env bash
# Hasilkan semuanya dari awal: muzik asli -> kesan bunyi -> mastering -> video 16:9 dan/atau 9:16.
#
# usage: [PYTHON=venv/bin/python] [GALA_SRC=media] [FRAMES=N] ./buat_video.sh [169|916|semua] [BILANGAN_PROSES]
#   FRAMES : hadkan bilangan frame (untuk ujian pantas), lalai = panjang penuh
#   proses : bilangan proses render selari (lalai 4; setiap proses guna ~1.3 GB RAM termasuk ffmpeg)
#
# Hasil: output/Video_<layout>.mp4 (H.264 10 Mb/s + AAC 192k). Fail kerja dalam work/.
set -euo pipefail
cd "$(dirname "$0")"
LAYOUT=${1:-semua}; K=${2:-4}
PY=${PYTHON:-python3}
export PYTHON=$PY
WORK=work; OUT=output
mkdir -p "$WORK" "$OUT"
SF2=${SF2:-/usr/share/sounds/sf2/FluidR3_GM.sf2}
END=$("$PY" -c 'import gala; print(f"{gala.END:.1f}")')
N=${FRAMES:-$("$PY" -c 'import gala; print(round(gala.END * 30))')}

echo "== 1/4 muzik asli (MIDI -> FluidSynth)"
"$PY" compose.py "$WORK/score.mid"
fluidsynth -ni -q -g 0.5 -r 48000 -o synth.polyphony=1024 -o synth.reverb.active=1 -o synth.chorus.active=1 \
  -o synth.reverb.room-size=0.82 -o synth.reverb.damp=0.35 -o synth.reverb.width=0.9 -o synth.reverb.level=0.75 \
  -F "$WORK/music_raw.wav" "$SF2" "$WORK/score.mid"

echo "== 2/4 kesan bunyi + mastering (-14 LUFS)"
"$PY" sfx.py "$WORK/music_raw.wav" "$WORK/sfx.f32" "$END"
"$PY" mix.py "$WORK/music_raw.wav" "$WORK/sfx.f32" "$END" "$WORK/audio_master.wav"

for L in 169 916; do
  [ "$LAYOUT" = semua ] || [ "$LAYOUT" = "$L" ] || continue
  echo "== 3/4 render $L ($N frame, $K proses)"
  ./render_par.sh "$L" "$N" "$WORK" "$K"
  ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$WORK/list_$L.txt" -i "$WORK/audio_master.wav" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$WORK/master_$L.mp4"
  echo "== 4/4 encode akhir $L"
  ./enc_delivery.sh "$WORK/master_$L.mp4" "$OUT/Video_$L.mp4" 10M
done
ls -la "$OUT"
