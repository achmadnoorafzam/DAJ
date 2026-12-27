"""Records every line of the script with an open-source voice model, then checks each recording by listening to it again
with a speech recogniser.

  python audio/tts.py --voice-model models/voxcpm2 --asr-model models/whisper --out work/tts [--only s02,n14]
  python audio/pick.py work/tts film

Voices are invented from a written description (nobody's real voice is copied). The first run records one short sample per
character; that sample is then used as the reference so a character sounds the same in every line.
Needs about 12 GB of RAM on a CPU and takes up to a minute per line."""
import argparse
import json
import os
import re
import sys
import time
import numpy as np
import soundfile as sf
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES, TAKES, VOICES                                     # noqa: E402


def letters(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def error_rate(want, got):
    """Share of letters that were heard wrong (0 = perfect)."""
    a, b = letters(want), letters(got)
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1] / max(1, len(a))


class Studio:
    def __init__(self, voice_model, asr_model, out, threads):
        from faster_whisper import WhisperModel
        from voxcpm import VoxCPM
        torch.set_num_threads(threads)
        self.tts = VoxCPM.from_pretrained(voice_model, load_denoiser=False, optimize=False, device="cpu")
        self.sr = self.tts.tts_model.sample_rate
        self.asr = WhisperModel(asr_model, device="cpu", compute_type="int8", cpu_threads=threads)
        self.out = out

    def listen(self, x):
        y = np.interp(np.arange(0, len(x) / self.sr, 1 / 16000), np.arange(len(x)) / self.sr, x).astype(np.float32)
        segs, _ = self.asr.transcribe(y, language="ms", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        segs = list(segs)
        words = [(w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 3)) for s in segs for w in s.words]
        return " ".join(s.text.strip() for s in segs), words

    def record(self, name, text, style, seed, ref=None):
        """Speak one line, save name.wav and name.json (word times are used by captions, lips, music and camera)."""
        t = time.time()
        path = os.path.join(self.out, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.manual_seed(seed)
        np.random.seed(seed)
        kw = dict(reference_wav_path=os.path.join(self.out, ref)) if ref else {}
        x = self.tts.generate(text=f"({style}){text}", cfg_value=2.0, inference_timesteps=10, **kw)
        sf.write(path + ".wav", x, self.sr, subtype="PCM_24")
        heard, words = self.listen(x)
        bad = error_rate(text, heard)
        json.dump(dict(text=text, style=style, seed=seed, ref=ref, dur=round(len(x) / self.sr, 2), cer=round(bad, 3), hyp=heard, words=words),
                  open(path + ".json", "w"), ensure_ascii=False)
        print(f"{name:12s} {len(x) / self.sr:5.2f}s  {'OK ' if bad < .04 else 'CHECK'}  {time.time() - t:4.0f}s  {heard}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice-model", default="openbmb/VoxCPM2", help="folder or Hugging Face name")
    ap.add_argument("--asr-model", default="large-v3", help="folder or faster-whisper model name")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "work", "tts"))
    ap.add_argument("--only", default="", help="comma separated line ids")
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    todo = [l for l in LINES if not only or l[0] in only]
    st = Studio(a.voice_model, a.asr_model, a.out, a.threads)
    for who in dict.fromkeys(l[1] for l in todo):
        v = VOICES[who]
        if not os.path.exists(os.path.join(a.out, v["ref"])):
            st.record(v["ref"][:-4], v["text"], v["design"], v["seed"])
    for lid, who, _, text, style in todo:
        k = TAKES[lid]
        st.record("film/" + lid, k.get("say", text), k.get("style", style), k["seed"], VOICES[who]["ref"])
