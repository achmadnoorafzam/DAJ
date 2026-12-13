#!/usr/bin/env python3
"""Transkripsi lagu dengan masa setiap perkataan (faster-whisper, CPU int8).

  ffmpeg -i src.mp4 -vn -ac 1 -ar 16000 audio16k.wav
  python3 asr.py audio16k.wav large-v3 asr.json
"""
import json, sys, time, wave
import numpy as np
from faster_whisper import WhisperModel

t = time.time()
m = WhisperModel(sys.argv[2], device="cpu", compute_type="int8", cpu_threads=4)
wf = wave.open(sys.argv[1])
a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(a, language="id", word_timestamps=True, vad_filter=False,
                          beam_size=5, condition_on_previous_text=False)
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text,
                "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("took", round(time.time() - t, 1), "s")
