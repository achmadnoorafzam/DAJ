"""Compares what a speech recogniser hears with what the script says.

As a program:  hear.py spans.json model i n   checks every n-th line of the finished film, with music and rain around it."""
import difflib
import re

SPELLING = {"kawin": "kahwin", "fasak": "fasakh", "sofia": "sofea"}                                            # the recogniser's way to write a word it heard correctly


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


def wrong_words(want, got):
    """Words that were heard differently: ["bekal/bekas"], [] if every single word is right. One letter can change the meaning of a line."""
    a, b = ([SPELLING.get(w, w) for w in re.findall(r"[a-z0-9]+", s.lower())] for s in (want, got))
    return ["/".join((" ".join(a[i:j]) or "-", " ".join(b[k:l]) or "-")) for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            if t != "equal" and "".join(a[i:j]) != "".join(b[k:l])]


def main(spans, model, i, n):
    import json
    import os
    import subprocess
    import sys
    import numpy as np
    from faster_whisper import WhisperModel
    q = json.load(open(spans))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", q["video"], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<f4")
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("OMP_NUM_THREADS", "2")))
    bad = 0

    def hear(w, text):
        s, _ = m.transcribe(w, language="ms", beam_size=2, condition_on_previous_text=False)
        got = " ".join(p.text.strip() for p in s)
        return error_rate(text, got), got
    for lid, a, b, text in q["spans"][int(i)::int(n)]:
        w = x[max(0, int((a - .25) * 16000)):int((b + .25) * 16000)]
        e, got = hear(w, text)
        if e > .12 and len(text.split()) < 3:                                   # a word or two alone ("Kau?") is recognised better with half a second of quiet around it
            e, got = hear(np.pad(w, 8000), text)
        bad += e > .12
        other = wrong_words(text, got)
        print(f"  {'ok   ' if e <= .12 else 'CHECK'} {lid}: {e:4.0%} of the letters misheard{' (' + ', '.join(other) + ')' if other else ''} | {got}", flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:])
