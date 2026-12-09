#!/usr/bin/env python3
"""Mastering audio: kenyaringan -14 LUFS (piawai Facebook/Instagram/YouTube), puncak sebenar <= -1.5 dBTP.

usage: master.py IN.wav OUT.wav [TARGET_LUFS]

Gandaan diukur (EBU R128) kemudian 'brick-wall limiter' (alimiter) dijalankan pada 4x pensampelan
(192 kHz) supaya puncak antara-sampel (true peak) turut ditahan. Pengekodan AAC menambah sedikit
puncak, jadi puncak sebenar disemak pada fail WAV yang ditulis DAN pada salinan AAC 192k (tetapan
yang sama seperti compose.py). Diulang (gandaan/had dilaras) sehingga kenyaringan dalam 0.3 LU dan
kedua-dua puncak <= -1.5 dBTP. Output: WAV 24-bit 48 kHz.
"""
import json, os, subprocess, sys, tempfile

src, dst = sys.argv[1], sys.argv[2]
TARGET = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
TP_MAX = -1.5
LIMIT_DB = -1.6                      # had permulaan (dB) pada 192 kHz
AAC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]      # mesti sama dengan compose.py


def measure(path):
    err = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path,
                          "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    j = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    return float(j["input_i"]), float(j["input_tp"]), float(j["input_lra"])


def aac_peak(path):
    with tempfile.TemporaryDirectory() as td:
        m4a = os.path.join(td, "semak.m4a")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, *AAC, m4a], check=True)
        return measure(m4a)[1]


I0, TP0, LRA0 = measure(src)
print(f"asal: I={I0:.2f} LUFS  TP={TP0:.2f} dBTP  LRA={LRA0:.1f} LU")
gain, lim = TARGET - I0, LIMIT_DB
for attempt in range(8):
    chain = (f"volume={gain:.3f}dB,aresample=192000,"
             f"alimiter=limit={10 ** (lim / 20):.5f}:attack=2:release=60:level=disabled,aresample=48000")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", chain,
                    "-c:a", "pcm_s24le", dst], check=True)
    I1, TP1, LRA1 = measure(dst)
    TPa = aac_peak(dst)
    print(f"cubaan {attempt + 1}: gandaan {gain:+.2f} dB, had {lim:.2f} dB -> "
          f"I={I1:.2f} LUFS  TP={TP1:.2f} dBTP (AAC {TPa:.2f})  LRA={LRA1:.1f} LU")
    ok_i = abs(I1 - TARGET) <= 0.3
    over = max(TP1, TPa) - TP_MAX
    if ok_i and over <= 0:
        break
    if over > 0:
        lim -= over + 0.05
    if not ok_i:
        gain += TARGET - I1
else:
    print("AMARAN: sasaran kenyaringan/puncak tidak dicapai sepenuhnya; semak nilai di atas.", file=sys.stderr)
print(f"akhir: I={I1:.2f} LUFS  TP={TP1:.2f} dBTP (AAC {TPa:.2f} dBTP) -> {dst}")
