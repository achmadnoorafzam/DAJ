"""The reference recordings of the permanent voices, and the lock on them. Run through  studio.py voices.

A sample is spoken from its recipe in voices.py. On the kind of processor the first films were made on (Intel with AVX-512 and AMX) that gives
the approved recording again, to the last digit. Another kind reads the sentence differently and may drift towards another person: measured
likeness .98, .98 and .89 for three voices, while somebody else, also one invented from the same description, stays below .75.
So the originals are worth fetching: they are in every package of this skill (.skill), also in the one in the owner's Drive.

A line of an old film comes out again to the last digit only after exactly the same reference file. One step of rounding, which nobody hears, is enough to
make the voice read the sentence another way. That is why each original is kept as finely as it was when its films were recorded (bits).

voice_prints.json keeps two things of every approved voice:
  id      SHA-256 of the recording itself        print   256 numbers that describe how this person sounds
  bits    16 or 24"""
import argparse
import glob
import hashlib
import io
import json
import os
import sys
import zipfile

import numpy as np
import soundfile as sf

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ENGINE)
from voices import BANK                                                   # noqa: E402

FOLDER = os.path.join(ENGINE, "voice_samples")
PRINTS = os.path.join(ENGINE, "voice_prints.json")
SAME = .90                                                                # from here on it is the same person


def approved():
    try:
        return json.load(open(PRINTS))
    except OSError:
        return {}


def file_of(who):
    return os.path.join(FOLDER, who + ".flac")


def sound_id(path):
    """The recording itself, whatever its file looks like."""
    return hashlib.sha256(sf.read(path, dtype="int32")[0].tobytes()).hexdigest()


def is_original(who, path=None):
    """Is this file, digit by digit, the recording the owner approved?"""
    p = approved().get(who)
    return bool(p) and os.path.exists(path or file_of(who)) and sound_id(path or file_of(who)) == p["id"]


def fetch(src, only=None):
    """Take approved recordings from a package of this skill (.skill, .zip) or from any folder below src. Only exact originals are taken."""
    old, got = approved(), []
    if os.path.isdir(src):
        found = [(os.path.basename(f)[:-5], open(f, "rb").read) for f in glob.glob(os.path.join(src, "**", "*.flac"), recursive=True)]
    else:
        z = zipfile.ZipFile(src)
        found = [(os.path.basename(n)[:-5], lambda n=n: z.read(n)) for n in z.namelist() if n.endswith(".flac")]
    for who, read in found:
        if who in old and who not in got and (not only or who == only) and not is_original(who):
            data = read()
            if sound_id(io.BytesIO(data)) == old[who]["id"]:
                os.makedirs(FOLDER, exist_ok=True)
                with open(file_of(who), "wb") as f:
                    f.write(data)
                got.append(who)
    return got


def installed(who):
    """The same from a copy of this skill that is installed on this computer (the skill saved in the owner's account)."""
    try:
        return any(fetch(d, who) for d in glob.glob(os.path.expanduser("~/.claude/skills/**/stickman-video/engine/voice_samples"), recursive=True))
    except OSError:
        return False


def count():
    """(approved recordings in the skill, permanent voices)."""
    return sum(is_original(k) for k in BANK), len(BANK)


def save(who, x, sr, elsewhere):
    """Keep a new sample in the skill, so that every later film finds it; where the skill may not be written to, with the story."""
    bits = approved().get(who, {}).get("bits", 24)
    if x.dtype != np.int32:                                               # the way the approved ones came about: 24 bit first, like every take,
        b = io.BytesIO()                                                  # and the older ones then rounded to 16. Any other order changes last digits
        sf.write(b, x, sr, format="WAV", subtype="PCM_24")
        b.seek(0)
        x = sf.read(b, dtype="int32" if bits == 24 else "float32")[0]
    for f in (file_of(who), os.path.join(elsewhere, who + ".flac")):
        try:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            sf.write(f, x, sr, subtype=f"PCM_{bits}")
            return f
        except (OSError, sf.LibsndfileError):
            continue
    raise SystemExit(f"cannot write the sample of {who}: neither to {FOLDER} nor to {elsewhere}")


def verdict(who, path, print_of):
    """(may it be used, what to tell).  print_of(path) -> the 256 numbers of a recording."""
    p = approved().get(who)
    if not p:
        return True, "no approved recording to compare with"
    if sound_id(path) == p["id"]:
        return True, "the approved recording, to the last digit"
    q = float(np.dot(print_of(path), p["print"]))
    if q >= SAME:
        return True, f"the approved person (likeness {q:.2f}), but not the original recording"
    return False, f"NOT the approved person (likeness {q:.2f}, wanted {SAME:.2f})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--accept", action="store_true", help="a voice that is new in BANK: keep its sample and its print. An approved one is never replaced")
    ap.add_argument("--from", dest="src", help="a story folder (--accept: its sample of the new voice), or a package or folder with the originals")
    a = ap.parse_args()
    story = a.src and os.path.join(a.src, "work", "tts", "samples")
    if a.src and not os.path.exists(os.path.join(a.src, "story.py")):
        print(f"originals taken over: {', '.join(fetch(a.src)) or 'none (all here already, or that is not a package of this skill)'}")
    from resemblyzer import VoiceEncoder, preprocess_wav
    enc = VoiceEncoder("cpu", verbose=False)

    def print_of(path):
        return enc.embed_utterance(preprocess_wav(path))
    old, fine = approved(), True
    for who in BANK:
        f = file_of(who)
        if who not in old and a.accept:
            own = os.path.join(story or "", who + ".wav")
            if not os.path.exists(f) and os.path.exists(own):
                save(who, *sf.read(own, dtype="int32"), story)
            if os.path.exists(f):
                p = print_of(f)
                near = max(((float(np.dot(p, v["print"])), k) for k, v in old.items()), default=(0, "-"))
                old[who] = dict(id=sound_id(f), bits=int(sf.info(f).subtype[-2:]), print=[round(float(v), 4) for v in p])
                with open(PRINTS, "w") as out:
                    out.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(old.items(), key=lambda q: list(BANK).index(q[0]))) + "\n}\n")
                print(f"  NEW     {who}: approved now. Closest other voice: {near[1]} {near[0]:.2f}" + ("  (above .75 people mix them up)" if near[0] > .75 else ""))
                continue
        if not os.path.exists(f):
            print(f"  missing {who}: `studio voice` makes it again from its recipe and compares it" if who in old else f"  missing {who}: new, no sample and nothing to compare with")
            fine &= who in old
            continue
        ok, why = verdict(who, f, print_of)
        fine &= ok and who in old
        print(f"  {('ok     ' if who in old else 'NEW    ') if ok else 'WRONG  '} {who}: {why}")
    sys.exit(0 if fine else 1)


if __name__ == "__main__":
    main()
