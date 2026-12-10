"""Transkripsi BM dengan cap masa setiap perkataan (faster-whisper), untuk menyusun suntingan versi penuh.

  ffmpeg -i sumber.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio16k.wav
  OFS=$(ffprobe -v error -select_streams a:0 -show_entries stream=start_time -of csv=p=0 sumber.mp4)
  python transcribe_words.py audio16k.wav words_full.json "$OFS" --hotwords "Lahad Datu, ESSCOM, ..."

Keluaran (masa VIDEO = masa wav + offset aliran audio):
  [{"start", "end", "text", "words": [[mula, tamat, perkataan, kebarangkalian], ...]}, ...]

Transkrip mengandungi kandungan siaran: simpan di luar repo (jangan commit).
Model large-v3-turbo pada CPU (int8, 4 thread) mengambil masa lebih kurang separuh tempoh audio.
"""
import argparse
import json
import time
import wave

import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("wav", help="audio mono 16 kHz PCM")
ap.add_argument("out", help="fail JSON keluaran")
ap.add_argument("offset", type=float, nargs="?", default=0.0, help="start_time aliran audio dalam video (s)")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--hotwords", default="", help="nama khas dipisah koma, membantu ejaan (cth nama tempat/orang)")
a = ap.parse_args()

w = wave.open(a.wav)
if w.getframerate() != 16000 or w.getnchannels() != 1 or w.getsampwidth() != 2:
    raise SystemExit("perlukan WAV mono 16 kHz 16-bit (lihat arahan di atas)")
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=a.threads)
t0 = time.time()
segs, _ = m.transcribe(x, language="ms", beam_size=5, word_timestamps=True, vad_filter=True,
                       vad_parameters=dict(threshold=0.2, min_silence_duration_ms=700, speech_pad_ms=300),
                       condition_on_previous_text=False, hotwords=a.hotwords or None)
res = []
for s in segs:
    res.append({"start": round(s.start + a.offset, 3), "end": round(s.end + a.offset, 3), "text": s.text.strip(),
                "words": [[round(wd.start + a.offset, 3), round(wd.end + a.offset, 3), wd.word.strip(),
                           round(wd.probability, 3)] for wd in (s.words or [])]})
    if len(res) % 25 == 0:
        print(f"{s.end / 60:5.1f} min ({time.time() - t0:.0f}s)", flush=True)
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False)
print("siap", len(res), "segmen", f"{time.time() - t0:.0f}s")
