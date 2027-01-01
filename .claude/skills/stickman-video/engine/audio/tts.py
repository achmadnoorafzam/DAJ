"""Records the script with an open-source voice model (VoxCPM2, Apache-2.0) and checks every recording by listening to it
again with a speech recogniser (Whisper large-v3, MIT). Run through  studio.py voice  /  studio.py audition.

For each line a few takes are spoken. A take is judged on: are the words right, does it sound like the character's sample, is it
spoken at the character's own height (a sad line may go up or down a little, not turn into another person), is the pace natural,
is it clean, and is it Malaysian: the same words can come out with an Indonesian accent, and the owner hears that at once. The best one is trimmed and copied to work/voice; its word times drive captions, lips,
music and camera. A line is recorded again only when its words or delivery changed, so running it twice costs nothing.

Which take was chosen for which line is written into takes.json next to story.py. It is committed with the story, so another
computer makes the same recordings again instead of choosing anew.

story.TAKES can steer one line:  "s02": dict(style="flat, tired", say="Abang dah makan. Awak makanlah dulu.", seed=501)
  say    speak this longer text and keep only the beginning that matches the line (lines of 1-3 words sound bad on their own)
  seed   use exactly this take; seeds=(5, 9) tries these;  cut = seconds, if the automatic cut after `say` is not right
  sounds {"cantik": "chantik"}: a word the voice reads wrongly in every take, spelled for the voice only; captions and checks keep the real word
  story.ACCENT (one sentence, in template/story.py) is said to the voice before the delivery of every line, so that it speaks the Malay of Malaysia
  gaps   .75: silences inside the line that last longer are closed up to this many seconds (after a change choose the take again:  take <ep> n16=496)"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import sys
import time

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import samples                                                            # noqa: E402
from episode import DIR, LINES, WORK, story                               # noqa: E402
from hear import error_rate, letters, wrong_words                         # noqa: E402
from voices import BANK                                                   # noqa: E402

SAMPLES = samples.FOLDER
RAW = os.path.join(WORK, "tts")
VOICE = os.path.join(WORK, "voice")
KEPT = os.path.join(DIR, "takes.json")


def pitch(x, sr):
    """Median pitch of the voiced parts in Hz (rough autocorrelation tracker)."""
    y, r = x[::3], sr / 3
    w, h = int(.045 * r), int(.01 * r)
    win, out = np.hanning(w), []
    top = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(y) - w, h):
        s = y[i:i + w]
        if np.sqrt((s ** 2).mean()) < top:
            continue
        a = np.fft.irfft(np.abs(np.fft.rfft((s - s.mean()) * win, 2 * w)) ** 2)[:w]
        lo, hi = int(r / 500), int(r / 70)
        k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]:
            out.append(r / k)
    return float(np.median(out)) if out else 0.0


def permanent(who):
    """Does this story use the permanent voice of that name, or did it invent its own?"""
    return who in BANK and all(story.VOICES[who][k] == BANK[who][k] for k in ("seed", "design", "text"))


def sample_file(who):
    """The reference recording of a character: from the skill, or recorded for this story."""
    own = os.path.join(RAW, "samples", who)
    if not permanent(who):
        return own + ".wav"
    return next((f for f in (samples.file_of(who), own + ".flac") if os.path.exists(f)), samples.file_of(who))


def sample(st, who):
    """Make a missing reference from its recipe, and make sure that a permanent voice is the person the owner approved."""
    v, f = story.VOICES[who], sample_file(who)
    if not os.path.exists(f) and permanent(who) and samples.installed(who):
        f = sample_file(who)
    new = not os.path.exists(f)
    if new:
        x = st.speak(v["text"], v["design"], v["seed"])
        if permanent(who):
            f = samples.save(who, x, st.sr, os.path.join(RAW, "samples"))
        else:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            sf.write(f, x, st.sr, subtype="PCM_24")
        print(f"sample of {who} recorded", flush=True)
    if permanent(who):
        ok, why = samples.verdict(who, f, st.print_of)
        print(f"voice {who}: {why}", flush=True)
        if not ok:
            if new:
                os.remove(f)
            raise SystemExit("Nothing was recorded, so that no stranger speaks in the film. " + ("This computer reads the recipe differently." if new else f"Look at {f}.") +
                             "\nTake the original recordings (references/audio.md, section 1):  bash studio voices <stickman-video.skill>")


class Studio:
    def __init__(self, voice_model, asr_model, threads):
        import torch
        from faster_whisper import WhisperModel
        from voxcpm import VoxCPM
        torch.set_num_threads(threads)
        self.torch, self.refs, self.tone, self.enc = torch, {}, {}, None
        with contextlib.redirect_stdout(io.StringIO()):
            self.tts = VoxCPM.from_pretrained(voice_model, load_denoiser=False, optimize=False, device="cpu", local_files_only=True)
        self.sr = self.tts.tts_model.sample_rate
        self.asr = WhisperModel(asr_model, device="cpu", compute_type="int8", cpu_threads=threads)

    def speak(self, text, style, seed, ref=None):
        self.torch.manual_seed(seed)
        np.random.seed(seed)
        kw = dict(reference_wav_path=ref) if ref else {}
        return np.asarray(self.tts.generate(text=f"({style}){text}" if style else text, cfg_value=2.0, inference_timesteps=10, **kw), "float32")

    def listen(self, x):
        y = np.interp(np.arange(0, len(x) / self.sr, 1 / 16000), np.arange(len(x)) / self.sr, x).astype(np.float32)
        segs, _ = self.asr.transcribe(y, language="ms", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        segs = list(segs)
        words = [(w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 3)) for s in segs for w in s.words]
        return " ".join(s.text.strip() for s in segs), words

    def malaysian(self, x):
        """0..1: does this recording sound like Malaysia (1) or like Indonesia (0)? The recogniser's guess which of the two languages it hears."""
        y = np.interp(np.arange(0, len(x) / self.sr, 1 / 16000), np.arange(len(x)) / self.sr, x).astype(np.float32)
        p = dict(self.asr.detect_language(y)[2])
        return p["ms"] / (p["ms"] + p["id"])

    def print_of(self, path):
        from resemblyzer import VoiceEncoder, preprocess_wav
        self.enc = self.enc or VoiceEncoder("cpu", verbose=False)
        return self.enc.embed_utterance(preprocess_wav(path))

    def likeness(self, path, who):
        """0..1: does this take sound like the character? Good takes reach .85 or more."""
        if who not in self.refs:
            self.refs[who] = self.print_of(sample_file(who))
        return float(np.dot(self.print_of(path), self.refs[who]))

    def shift(self, hz, who):
        """Semitones between the height of this take and the character's sample."""
        if who not in self.tone:
            self.tone[who] = pitch(*sf.read(sample_file(who), dtype="float32"))
        return 12 * float(np.log2(hz / self.tone[who])) if hz and self.tone[who] else 0.0


def last_of(words, text):
    """Which of the heard words is the last one of this text."""
    want, got = len(letters(text)), 0
    for i, w in enumerate(words):
        got += len(letters(w[0]))
        if got >= want - 1:
            break
    # names are heard with more or fewer letters ("Sheila", "itu"), so a short last word could be lost: look at the neighbours too
    near = range(max(0, i - 1), min(len(words), i + 3))
    return min(near, key=lambda k: (error_rate(text, " ".join(w[0] for w in words[:k + 1])), abs(k - i)))


def cut_after(words, text, x, sr):
    """Where to stop when a longer sentence was spoken but only its beginning is wanted: the quietest moment before the next word.
    The recogniser may say half a second too early that a word is over. If that moment is only the stop inside a word ("per|gi"), the next real pause is taken."""
    i = last_of(words, text)
    more = i + 1 < len(words)
    a, b = words[i][2], words[i + 1][1] if more else len(x) / sr
    a, b = a - .06, max(b, a + .10) + .10
    h = sr // 100
    e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, axis=1))
    k = int(a * 100) + int(np.argmin(e[int(a * 100):int(b * 100)]))
    quiet = np.append(np.convolve(e, np.ones(3) / 3, "same") < e.max() * .045, False)
    runs, i0 = [], 0
    while i0 < len(quiet):
        i1 = i0
        while i1 < len(quiet) and quiet[i1] == quiet[i0]:
            i1 += 1
        if quiet[i0] and i1 - i0 >= 16:
            runs.append((i0, i1))
        i0 = i1
    if more and not any(q[0] <= k <= q[1] for q in runs):
        later = [q for q in runs if k < q[0] < words[i + 1][2] * 100]
        if later:
            k = later[0][0] + 8
    return (k + .5) * .01


def judge(m):
    """Lower is better."""
    rate = m["rate"]
    return (12 * m["cer"] + .3 * len(m["wrong"]) + 2.0 * max(0, .90 - m["like"]) + .5 * max(0, 1.35 - rate) + .5 * max(0, rate - 3.0) + (.4 if m["clip"] else 0)
            + .04 * max(0, abs(m.get("shift", 0)) - 3))


def weigh(m):
    """judge() and the accent: what decides between new takes. takes.json keeps judge() alone, so old films choose the same takes as before."""
    return judge(m) + 1.5 * max(0, .80 - m.get("ms", 1))


def unclear(m):
    """Words the recogniser had to guess, although it may have guessed right: another take is safer if one of them matters."""
    return [f"{w[0].strip('.,?!')} {w[3]:.2f}" for w in m["words"] if w[3] < .6 and len(letters(w[0])) > 3]


def record(st, lid, who, text, style, seed, say=None, cut=None, sounds=None):
    """One take -> its report; keeps wav + json in work/tts/<line>/<seed>."""
    path = os.path.join(RAW, lid, str(seed))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    spoken = say or text
    for word, spelled in (sounds or {}).items():
        spoken = re.sub(rf"\b{re.escape(word)}\b", spelled, spoken, flags=re.I)
    x = st.speak(spoken, style, seed, sample_file(who))
    heard, words = st.listen(x)
    end = None
    if say:
        assert letters(say).startswith(letters(text)), f"{lid}: 'say' has to begin with the words of the line"
        end = cut or cut_after(words, text, x, st.sr)
        x = x[:int(end * st.sr)]
        words = [w for w in words[:last_of(words, text) + 1] if w[1] < end - .02]
        heard = " ".join(w[0] for w in words)
    sf.write(path + ".wav", x, st.sr, subtype="PCM_24")
    talk = max(.1, words[-1][2] - words[0][1]) if words else .1
    m = dict(text=text, style=style, seed=seed, say=say, end=end, dur=round(len(x) / st.sr, 2), cer=round(error_rate(text, heard), 3), hyp=heard, words=words,
             like=round(st.likeness(path + ".wav", who), 3), rate=round(len(text.split()) / talk, 2), clip=bool(np.abs(x).max() > .985), hz=round(pitch(x, st.sr)))
    m["shift"], m["wrong"], m["ms"] = round(st.shift(m["hz"], who), 1), wrong_words(text, heard), round(st.malaysian(x), 2)
    if sounds:
        m["sounds"] = sounds
    json.dump(m, open(path + ".json", "w"), ensure_ascii=False)
    return m


def close_up(x, sr, words, start, most):
    """Shorten every silence inside a line that lasts longer than `most` seconds; the word times move along."""
    h = sr // 100
    e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, axis=1))
    quiet, most, cuts, i = e < e.max() * .03, round(most * 100), [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]:
            j += 1
        if quiet[i] and i > 5 and j < len(quiet) - 15 and j - i > most:
            a = (i + most // 2)
            cuts.append((a, a + j - i - most))
        i = j
    out, at, f = [], 0, np.linspace(0, 1, h, dtype="float32")
    for a, b in cuts:                                                     # .01 s of the one quiet place turns into the other
        out += [x[at:a * h], x[a * h:(a + 1) * h] * (1 - f) + x[b * h:(b + 1) * h] * f]
        at = (b + 1) * h
    moved = lambda t: t - sum(min(max(t - start - a / 100, 0), (b - a) / 100) for a, b in cuts)    # noqa: E731
    return np.concatenate(out + [x[at:]]), [[w[0], moved(w[1]), moved(w[2]), *w[3:]] for w in words]


def choose(lid, seed):
    """Copy a take to work/voice with silence trimmed off both ends."""
    os.makedirs(VOICE, exist_ok=True)
    f = os.path.join(RAW, lid, str(seed))
    if not os.path.exists(f + ".wav"):
        there = sorted(q[:-4] for q in os.listdir(os.path.dirname(f)) if q.endswith(".wav")) if os.path.isdir(os.path.dirname(f)) else []
        raise SystemExit(f"{lid} has no take {seed}; there are: {', '.join(there) or 'none yet, run voice first'}")
    m = json.load(open(f + ".json"))
    x, sr = sf.read(f + ".wav", dtype="float32")
    h = sr // 100
    e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, axis=1))
    on = np.where(e > e.max() * .02)[0]
    a, b = max(0, (on[0] - 3) * h), min(len(x), (on[-1] + 14) * h)
    y = x[a:b].copy()
    most = getattr(story, "TAKES", {}).get(lid, {}).get("gaps")
    if most:
        y, m["words"] = close_up(y, sr, m["words"], a / sr, most)
    n0, n1 = int(.008 * sr), int(.09 * sr)
    y[:n0] *= np.linspace(0, 1, n0)
    y[-n1:] *= np.linspace(1, 0, n1) ** 1.5
    sf.write(os.path.join(VOICE, lid + ".wav"), y, sr, subtype="PCM_24")
    m["cut"] = a / sr
    json.dump(m, open(os.path.join(VOICE, lid + ".json"), "w"), ensure_ascii=False)
    keep(lid, seed, m)


def words_id(text, style, say, sounds=None):
    """A take belongs to exactly these words, spoken like this."""
    return hashlib.sha1("\n".join((text, style, say or "") + ((json.dumps(sounds, sort_keys=True),) if sounds else ())).encode()).hexdigest()[:12]


def kept():
    """{line: {seed, of, score}}: the takes that are in the film."""
    try:
        return json.load(open(KEPT))
    except (OSError, ValueError):
        return {}


def keep(lid, seed, m):
    q = {k: v for k, v in kept().items() if k in {x[0] for x in LINES}}
    q[lid] = dict(seed=int(seed), of=words_id(m["text"], m["style"], m.get("say"), m.get("sounds")), score=round(judge(m), 3))
    with open(KEPT, "w") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(q[k])}" for k in (x[0] for x in LINES) if k in q) + "\n}\n")


def fresh(lid, text, style, say, sounds=None):
    """Is the chosen recording still the one the script asks for?"""
    try:
        m = json.load(open(os.path.join(VOICE, lid + ".json")))
    except (OSError, ValueError):
        return False
    return m["text"] == text and m["style"] == style and m.get("say") == say and (m.get("sounds") or None) == (sounds or None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("lines", "audition", "choose"))
    ap.add_argument("names", nargs="*", help="lines: ids to record again; audition: voice names, ustaz=5-9 for these seeds; choose: id=seed ...")
    ap.add_argument("--takes", type=int, default=3, help="most takes per line")
    ap.add_argument("--voice-model")
    ap.add_argument("--asr-model")
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    a = ap.parse_args()
    if a.what == "choose":
        for q in a.names:
            choose(*q.split("="))
            print(f"{q.replace('=', ' -> take ')}  (its length may be new: look at  studio plan)")
        return
    recipe = getattr(story, "TAKES", {})
    todo = []
    for i, (lid, who, _, text, style) in enumerate(LINES):
        r = recipe.get(lid, {})
        style = ", ".join(q for q in (getattr(story, "ACCENT", ""), r.get("style", style)) if q)
        if a.what == "lines" and (lid in a.names if a.names else not fresh(lid, text, style, r.get("say"), r.get("sounds"))):
            todo.append((i, lid, who, text, style, r))
    if a.what == "lines" and not todo:
        print("every line is recorded already")
        return
    st = Studio(a.voice_model, a.asr_model, a.threads)
    if a.what == "audition":                                              # a new character: several inventions of the same description
        known = {k: q["print"] for k, q in samples.approved().items()}
        for who in a.names:
            who, _, q = who.partition("=")
            v = story.VOICES[who]
            lo, _, hi = q.partition("-")
            for seed in range(int(lo), int(hi or lo) + 1) if q else range(1, a.takes + 1):
                t = time.time()
                x = st.speak(v["text"], v["design"], seed)
                f = os.path.join(RAW, "samples", f"{who}_{seed}.wav")
                os.makedirs(os.path.dirname(f), exist_ok=True)
                sf.write(f, x, st.sr, subtype="PCM_24")
                heard, words = st.listen(x)
                p = st.print_of(f)
                near = max(((float(np.dot(p, q)), n) for n, q in known.items() if n != who), default=(0, "-"))      # below .75 nobody mixes them up
                talk = max(.1, words[-1][2] - words[0][1]) if words else .1
                print(f"{who} seed {seed}: {len(x) / st.sr:.1f} s, {pitch(x, st.sr):.0f} Hz, {len(v['text'].split()) / talk:.1f} words/s, wrong letters {error_rate(v['text'], heard):.0%}, "
                      f"closest voice {near[1]} {near[0]:.2f}, peak {np.abs(x).max():.2f} ({time.time() - t:.0f} s) | {heard}", flush=True)
        return
    for who in dict.fromkeys(q[2] for q in todo):
        sample(st, who)
    cast = [k for k in story.VOICES if os.path.exists(sample_file(k))]
    for i, a1 in enumerate(cast):
        for b1 in cast[i + 1:]:
            q = st.likeness(sample_file(a1), b1)
            if q > .75:
                print(f"note: {a1} and {b1} sound alike ({q:.2f}); people may mix them up when they talk to each other", flush=True)
    bad, before = [], kept()
    for i, lid, who, text, style, r in todo:
        if len(text.split()) < 4 and not r.get("say"):
            print(f"{lid}: only {len(text.split())} words. If it sounds rushed or odd, give TAKES['{lid}'] a longer say=...", flush=True)
        done = os.path.join(RAW, lid)
        used = {int(f[:-5]) for f in os.listdir(done) if f.endswith(".json")} if os.path.isdir(done) and lid in a.names else set()
        seeds = [r["seed"]] if "seed" in r else list(r.get("seeds", ())) or [s for s in range(100 + i, 100 + i + 50 * (a.takes + len(used)), 50) if s not in used][:a.takes]
        was = before.get(lid, {}) if "seed" not in r and "seeds" not in r and lid not in a.names else {}
        if was.get("of") == words_id(text, style, r.get("say"), r.get("sounds")):          # recorded before, on another computer: the same take first
            seeds = [was["seed"]] + [s for s in seeds if s != was["seed"]]
        else:
            was = {}
        best = None
        for seed in seeds:
            t = time.time()
            m = record(st, lid, who, text, style, seed, r.get("say"), r.get("cut"), r.get("sounds"))
            q = weigh(m)
            print(f"{lid} take {seed}: {m['dur']:5.2f} s  {'heard ' + ', '.join(m['wrong']) if m['wrong'] else 'words ok'}{'  unclear ' + ', '.join(unclear(m)) if unclear(m) else ''}  {'SOUNDS INDONESIAN' if m['ms'] < .5 else 'Malaysian'} {m['ms']:.2f}  like {m['like']:.2f}  {m['rate']:.1f} words/s  {m['hz']} Hz ({m['shift']:+.0f})  score {q:.2f}  ({time.time() - t:.0f} s)  {m['hyp']}", flush=True)
            if best is None or q < best[0]:
                best = (q, seed, m)
            if q < .10 or was and seed == was["seed"] and judge(m) < was["score"] + .02:      # good enough, or the very take that is in the film
                break
        choose(lid, best[1])
        if best[0] > .45 or best[2]["wrong"]:
            bad.append(lid)
        print(f"{lid} -> take {best[1]}", flush=True)
    print("done." + (f" Listen again / re-record with another style or say=: {', '.join(bad)}" if bad else " All lines are clean."), flush=True)


if __name__ == "__main__":
    main()
