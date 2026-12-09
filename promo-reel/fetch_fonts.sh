#!/usr/bin/env bash
# Muat turun fon sumber terbuka (SIL Open Font License) yang digunakan oleh grafik video.
# usage: fetch_fonts.sh [FONT_DIR]   (lalai: promo-reel/fonts)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
DIR=${1:-"$HERE/fonts"}
mkdir -p "$DIR"
MS=https://raw.githubusercontent.com/JulietaUla/Montserrat/master
GF=https://raw.githubusercontent.com/google/fonts/main/ofl
get() { [ -s "$DIR/$2" ] || curl -fsSL --retry 3 -o "$DIR/$2" "$1"; }
for w in Black ExtraBold Bold SemiBold Medium; do get "$MS/fonts/ttf/Montserrat-$w.ttf" "Montserrat-$w.ttf"; done
get "$MS/OFL.txt" "OFL-Montserrat.txt"
get "$GF/kaushanscript/KaushanScript-Regular.ttf" "KaushanScript-Regular.ttf"
get "$GF/kaushanscript/OFL.txt" "OFL-KaushanScript.txt"
ls -1 "$DIR"
