#!/usr/bin/env bash
# Muat turun fon OFL yang digunakan oleh gala.py (Cinzel, Cormorant Garamond) dari repo rasmi google/fonts.
# Montserrat dan Noto Serif CJK pula dipasang melalui apt (fonts-montserrat, fonts-noto-cjk).
# usage: fetch_fonts.sh [FOLDER]   (lalai: ./fonts)
set -euo pipefail
D=${1:-"$(dirname "$0")/fonts"}
mkdir -p "$D"
BASE=https://raw.githubusercontent.com/google/fonts/main/ofl
get() { curl -fsSL --retry 3 -o "$D/$2" "$BASE/$1"; echo "  $2"; }
get 'cinzel/Cinzel%5Bwght%5D.ttf'                                  'Cinzel[wght].ttf'
get 'cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf'            'CormorantGaramond[wght].ttf'
get 'cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf'     'CormorantGaramond-Italic[wght].ttf'
get 'cinzel/OFL.txt'                                               'OFL-Cinzel.txt'
get 'cormorantgaramond/OFL.txt'                                    'OFL-CormorantGaramond.txt'
echo "fon disimpan di $D"
