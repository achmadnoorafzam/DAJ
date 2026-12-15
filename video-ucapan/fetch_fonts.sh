#!/usr/bin/env bash
# Muat turun fon (lesen SIL Open Font License, percuma) dari repo rasmi google/fonts.
# usage: fetch_fonts.sh [FONT_DIR]   (lalai: video-ucapan/fonts)
set -euo pipefail
DIR=${1:-"$(cd "$(dirname "$0")" && pwd)/fonts"}
mkdir -p "$DIR"
B=https://raw.githubusercontent.com/google/fonts/main/ofl
get() {  # get REPO_PATH LOCAL_NAME
  [ -s "$DIR/$2" ] || curl -fsSL --retry 3 -o "$DIR/$2" "$B/$1"
}
get "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf"        "PlayfairDisplay[wght].ttf"
get "playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf" "PlayfairDisplay-Italic[wght].ttf"
get "montserrat/Montserrat%5Bwght%5D.ttf"                  "Montserrat[wght].ttf"
get "greatvibes/GreatVibes-Regular.ttf"                    "GreatVibes-Regular.ttf"
for fam in playfairdisplay montserrat greatvibes; do get "$fam/OFL.txt" "OFL-$fam.txt"; done
ls -1 "$DIR"
