"""sections_lufs.py AUDIO : median short-term loudness (EBU R128) per section of the v2 bar map."""
import os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import story_v2 as S
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-v', 'verbose', '-i', sys.argv[1], '-af', 'ebur128=framelog=verbose',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
ts, st = [], []
for m in re.finditer(r't:\s*([\d.]+)\s+TARGET:.*?S:\s*([-\d.]+)', r):
    ts.append(float(m.group(1))); st.append(float(m.group(2)))
ts, st = np.array(ts), np.array(st)
for name, a, b in [('intro', 1, 5), ('A', 5, 13), ('B', 13, 29), ('C', 29, 37), ('award', 37, 45), ('climax', 45, 52),
                   ('breath', 52, 54), ('S1', 54, 62), ('S2', 62, 70), ('S3', 70, 78), ('S4', 78, 82), ('S5', 82, 90),
                   ('outro', 90, 94), ('final', 94, 96)]:
    m = (ts >= S.B(a) + 1) & (ts < S.B(b))
    print(f'{name:7s} bars {a:3d}-{b:3d}  S median {np.median(st[m]):6.1f}  max {st[m].max():6.1f} LUFS')
