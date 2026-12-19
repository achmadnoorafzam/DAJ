#!/usr/bin/env python3
"""Download the OFL-licensed fonts used by the reel (Fontsource packages on the npm
registry) and convert them from WOFF2 to TTF.

  python3 get_fonts.py /path/to/fonts

Montserrat comes from the Debian/Ubuntu package `fonts-montserrat`.
Needs: pip install fonttools brotli
"""
import io
import os
import sys
import tarfile
import urllib.request

from fontTools.ttLib import TTFont

VERSION = '5.3.1'
PKGS = {
    'great-vibes': [('great-vibes-latin-400-normal.woff2', 'GreatVibes-Regular.ttf')],
    'cinzel': [('cinzel-latin-400-normal.woff2', 'Cinzel-Regular.ttf'),
               ('cinzel-latin-600-normal.woff2', 'Cinzel-SemiBold.ttf'),
               ('cinzel-latin-700-normal.woff2', 'Cinzel-Bold.ttf'),
               ('cinzel-latin-900-normal.woff2', 'Cinzel-Black.ttf')],
    'cormorant-garamond': [('cormorant-garamond-latin-500-italic.woff2', 'Cormorant-Italic.ttf'),
                           ('cormorant-garamond-latin-600-normal.woff2', 'Cormorant-SemiBold.ttf')],
}


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for pkg, files in PKGS.items():
        url = f'https://registry.npmjs.org/@fontsource/{pkg}/-/{pkg}-{VERSION}.tgz'
        data = urllib.request.urlopen(url, timeout=60).read()
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
            for member, out_name in files:
                raw = tar.extractfile(f'package/files/{member}').read()
                font = TTFont(io.BytesIO(raw))
                font.flavor = None
                font.save(os.path.join(out_dir, out_name))
                print('saved', out_name)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'fonts')
