"""Mix score + sound design, master to -14 LUFS integrated / -1.5 dBTP, fade, trim.
usage: mix.py MUSIC.wav SFX.f32 END OUT.wav"""
import json, subprocess, sys
import numpy as np
SR = 48000
music, sfx, end, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
m = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', music, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
f = np.fromfile(sfx, '<f4').reshape(-1, 2)
n = int(round(end * SR))
mix = np.zeros((n, 2), np.float32)
mix[:min(n, len(m))] += m[:n]
mix[:min(n, len(f))] += f[:n] * 0.55
mix.astype('<f4').tofile(out + '.f32')
chain = ("highpass=f=28,equalizer=f=280:t=q:w=1.0:g=-1.5,equalizer=f=9500:t=h:w=0.7:g=1.5,"
         "acompressor=threshold=-21dB:ratio=2.2:attack=25:release=300:makeup=2")
src = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', out + '.f32']
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *src, '-af', chain + ',loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
print('pass1', {k: j[k] for k in ('input_i', 'input_lra', 'input_tp', 'target_offset')})
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_LRA={j['input_lra']}:measured_TP={j['input_tp']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-af',
                f"{chain},{ln},aresample={SR},alimiter=limit=0.86:attack=3:release=60:level=false,"
                f"afade=t=in:d=0.04,afade=t=out:st={end - 2.6:.3f}:d=2.6,atrim=end={end:.6f}",
                '-c:a', 'pcm_s24le', out], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', out, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
print(r[r.index('Summary'):])
