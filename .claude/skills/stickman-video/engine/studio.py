"""One command for the whole film. Start it with the `studio` script next to SKILL.md (it picks the right Python):

  bash studio new   <folder> ["Title"]        copy the template; then write story.py, shots.py, score.py, sound.py
  bash studio plan  <episode>                 timing table (lengths are estimated while a line has no recording)
  bash studio sheet <episode> [shot ...]      contact sheet of the whole film or some shots     [--every S] [--out f.png]
  bash studio joins <episode>                 last picture of every shot next to the first of the following one: does anybody jump?
  bash studio frames <episode> <t> [n]        n consecutive frames from second t: to judge a movement
  bash studio at    <episode> <t> [t ...]     large pictures, side by side                      [--crop x0,y0,x1,y1]
  bash studio voice <episode> [line ...]      record what is new or changed; naming lines records them again
  bash studio audition <episode> <voice>      several inventions of a new character's voice
  bash studio take  <episode> line=seed ...   choose another take by hand
  bash studio audit <episode>                 anatomy + movement of every frame
  bash studio mix   <episode>                 voice + music + effects -> work/mix.wav
  bash studio render <episode> [--preview]    -> output/<name>.mp4   (preview: 540 x 960, quick)
                                              --ad (render, audit, check): captions moved up for a paid Reels advert
  bash studio check <episode>                 inspect the finished file
  bash studio listen <episode>                can every line be understood in the finished film? (speech recogniser)
  bash studio make  <episode>                 audit + mix + render + check
  bash studio sound <episode>                 new mix into the finished film, pictures copied: 1 minute instead of 7. Only after changes in
                                              score.py and sound.py; other words, times or pictures need  render
  bash studio small <episode> [--mb 6.4]      copy of the finished film below that size, for an archive that takes no big files
  bash studio script <episode> <number>       the page for the archive: story, captions for the upload, every line (HTML)
  bash studio list [topic ...]                every function a story may use, straight from the engine:
                                              acting faces looks sets props voices music sound drawing
  bash studio model <folder>                  reference sheets of the whole cast, moods, movement, props and places
  bash studio same                            design lock: is every stickman still drawn exactly like the approved sheets?
                                              (after an addition you wanted: same --accept)
  bash studio voices [package]                voice lock: are the reference recordings here the approved people? With a package of
                                              this skill (stickman-video.skill): take the original recordings from it first
                                              (a new permanent voice: voices <episode it was made for> --accept)
  bash studio package <folder>                this skill as one file, stickman-video.skill, with the original voices: for the owner's archive
  bash studio doctor                          is everything installed?"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

ENGINE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(ENGINE)
HOME = os.path.expanduser(os.environ.get("STICKMAN_HOME", "~/.cache/stickman"))
VOICE_PY, MODELS = os.path.join(HOME, "voice", "bin", "python"), os.path.join(HOME, "models")
os.environ.setdefault("OMP_NUM_THREADS", "1")                             # pictures are drawn in parallel processes instead


def open_episode(path):
    path = os.path.abspath(path)
    if not os.path.exists(os.path.join(path, "story.py")):
        sys.exit(f"{path} is not an episode (no story.py). Make one with: bash studio new {path}")
    os.environ["EPISODE"] = path
    for p in (path, os.path.join(ENGINE, "audio"), ENGINE):
        sys.path.insert(0, p)
    import episode
    return episode


def out_file(a, ep, name):
    f = a.out or os.path.join(ep.WORK, "look", name)
    os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    return f


def new(a):
    dst = os.path.abspath(a.episode)
    if os.path.exists(dst) and os.listdir(dst):
        sys.exit(f"{dst} is not empty")
    shutil.copytree(os.path.join(SKILL, "template"), dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "work", "output"))
    os.makedirs(os.path.join(dst, "work"))
    title = " ".join(a.rest) or os.path.basename(dst).replace("_", " ").replace("-", " ").title()
    f = os.path.join(dst, "story.py")
    s = open(f).read().replace("TITLE_HERE", title)
    open(f, "w").write(s)
    print(f"{dst}: ready. Write story.py first, then  bash studio plan {a.episode}")


def longest(ep):
    """Longest film in seconds: 175 (a Reel of 3 minutes), or LONGEST in story.py when the user wants more."""
    return getattr(ep.story, "LONGEST", 175)


def plan(a):
    top = longest(open_episode(a.episode))
    import timeline
    T = timeline.Timeline()
    for s in T.shots:
        g = "~" if s.lid and T.lines[s.lid].guess else " "
        print(f"{s.t0:7.2f} {s.d:6.2f}{g} {s.name:12s} {s.lid or '':4s} {timeline.TEXT.get(s.lid, '')[:80]}")
    n = sum(L.guess for L in T.lines.values())
    print(f"total {T.total:.2f} s" + (f"   (~ {n} lines not recorded yet, length estimated)" if n else ""))
    if T.total > top:
        print(f"LONGER than {top} s: shorten the story" + (", or set LONGEST in story.py if the user wants a longer film" if top == 175 else ""))


def sheet(a):
    ep = open_episode(a.episode)
    import render
    T = render.tl()
    names = a.rest or [s.name for s in T.shots]
    ts = []
    for n in names:
        s = T.byname[n]
        k = max(2, round(s.d / a.every)) if a.rest else max(1, round(s.d / a.every))
        ts += [s.t0 + s.d * (i + .5) / k for i in range(k)]
    f = out_file(a, ep, "sheet.png")
    cols = min(a.cols, len(ts))
    render.sheet(f, ts, cols=cols, w=min(300, 1960 // cols))
    print(f, len(ts), "pictures")


def joins(a):
    """The last picture of every shot next to the first one of the following shot: does anybody, or anything, jump?"""
    ep = open_episode(a.episode)
    import render
    S = render.tl().shots
    ts = [t for p, q in zip(S, S[1:]) for t in (q.t0 - .06, q.t0 + (q.tr[1] if q.tr else 0) + .06)]
    f = out_file(a, ep, "joins.png")
    for k in range(0, len(ts), 24):                                       # 12 joins on a sheet, 4 in a row
        g = f.replace(".png", f"_{k // 24 + 1}.png")
        render.sheet(g, ts[k:k + 24], cols=8, w=245)
        print(g, " ".join(f"{p.name}>{q.name}" for p, q in zip(S[k // 2:], S[k // 2 + 1:k // 2 + 13])))


def frames(a):
    ep = open_episode(a.episode)
    import render
    if len(a.rest) > 2 or "." in "".join(a.rest[1:]):
        sys.exit("frames wants one start and a number of frames; for several moments use  studio at <episode> <t> <t> ...")
    t, n = float(a.rest[0]), int(a.rest[1]) if len(a.rest) > 1 else 16
    f = out_file(a, ep, f"frames_{t:.2f}.png")
    render.sheet(f, [(round(t * 30) + i * a.step) / 30 for i in range(n)], cols=8, w=246, caps=False, crop=crop(a) or (0, 330, 1080, 1600))
    print(f)


def at(a):
    ep = open_episode(a.episode)
    import render
    ts = [float(t) for t in a.rest]
    f = out_file(a, ep, "at.png")
    cols = min(4, len(ts))
    render.sheet(f, ts, cols=cols, w=min(720, 1960 // cols), crop=crop(a))
    print(f)


def crop(a):
    return tuple(float(v) for v in a.crop.split(",")) if a.crop else None


def processors():
    """How many processors this command may use: fewer than the computer has when it was started with  taskset -c 0-2  (because something else is drawn on the last one)."""
    return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()


def voice(a, what="lines"):
    ep = open_episode(a.episode)
    if not os.path.exists(VOICE_PY):
        sys.exit("the voice tools are not installed: bash setup.sh voice")
    n = str(processors())
    env = dict(os.environ, OMP_NUM_THREADS=n, TOKENIZERS_PARALLELISM="false", TQDM_DISABLE="1")
    cmd = [VOICE_PY, "-W", "ignore", os.path.join(ENGINE, "audio", "tts.py"), what, *a.rest, "--takes", str(a.takes), "--threads", n,
           "--voice-model", os.path.join(MODELS, "voxcpm2"), "--asr-model", os.path.join(MODELS, "whisper")]
    if subprocess.run(cmd, env=env, cwd=ep.DIR).returncode:
        sys.exit("recording failed")


AAC = ["-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-map_metadata", "-1", "-movflags", "+faststart"]            # sound and file head of every finished film


def audit(a):
    open_episode(a.episode)
    import check as ch
    return ch.audit(a.jobs)


def mix(a):
    ep = open_episode(a.episode)
    import mix as m
    t = time.time()
    m.main(os.path.join(ep.WORK, "mix.wav"), os.path.join(ep.WORK, "stems"))
    print(f"mixed in {time.time() - t:.0f} s")


def _segment(q):
    import render
    render.segment(*q)


def stamp(ep):
    """Newest change of anything the sound or picture is made of."""
    return max(os.path.getmtime(os.path.join(d, f)) for d in (ep.DIR, os.path.join(ep.WORK, "voice")) if os.path.isdir(d)
               for f in os.listdir(d) if f.endswith((".py", ".json")))


def video(a, ep):
    return os.path.abspath(a.out) if a.out else os.path.join(ep.DIR, "output", ep.NAME + ("-iklan" if a.ad else "") + ("-preview" if a.preview else "") + ".mp4")


def render(a):
    ep = open_episode(a.episode)
    import multiprocessing as mp
    import timeline
    T = timeline.Timeline()
    missing = [k for k, L in T.lines.items() if L.guess]
    if missing and not a.preview:
        sys.exit(f"no recording yet for: {', '.join(missing)}. Run  bash studio voice {a.episode}")
    wav = os.path.join(ep.WORK, "mix.wav")
    if not os.path.exists(wav) or os.path.getmtime(wav) < stamp(ep):
        mix(a)
    jobs, k = a.jobs or os.cpu_count(), .5 if a.preview else 1.0
    n = max(jobs, min(jobs * 3, round(T.total / 6)))
    seg = os.path.join(ep.WORK, "seg")
    os.makedirs(seg, exist_ok=True)
    t = time.time()
    parts = [os.path.join(seg, f"s{i}.mkv") for i in range(n)]
    with mp.get_context("spawn").Pool(jobs) as pool:
        pool.map(_segment, [(i, n, parts[i], k) for i in range(n)], chunksize=1)
    with open(os.path.join(seg, "list.txt"), "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    dst = video(a, ep)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    how = ["-preset", "veryfast", "-crf", "27"] if a.preview else ["-preset", "slower", "-tune", "animation", "-crf", str(a.crf), "-aq-mode", "3", "-maxrate", "2500k",
                                                                  "-bufsize", "5M", "-profile:v", "high", "-level", "4.1", "-g", "90"]
    if subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(seg, "list.txt"), "-i", wav, "-map", "0:v", "-map", "1:a",
                       "-c:v", "libx264", *how, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                       *AAC, dst]).returncode:
        sys.exit("final encoding failed")
    for p in parts:                                                       # the intermediate parts are large
        os.remove(p)
    print(f"{dst}  {os.path.getsize(dst) / 1e6:.1f} MB, {T.total:.1f} s, made in {time.time() - t:.0f} s")
    return dst


def check(a):
    ep = open_episode(a.episode)
    import check as ch
    f = video(a, ep)
    print(f)
    return ch.check(f, os.path.join(ep.WORK, "mix.wav"), longest(ep) + 4)


def listen(a):
    ep = open_episode(a.episode)
    import timeline
    T = timeline.Timeline()
    spans = [(k, T.at[k], T.at[k] + L.dur, L.text) for k, L in T.lines.items()]
    f = os.path.join(ep.WORK, "spans.json")
    json.dump(dict(video=video(a, ep), spans=spans), open(f, "w"))
    n = 2 if (os.cpu_count() or 1) >= 4 else 1                            # two recognisers side by side, 3 GB each
    env = dict(os.environ, OMP_NUM_THREADS=str(max(1, os.cpu_count() // n)))
    P = [subprocess.Popen([VOICE_PY, "-W", "ignore", os.path.join(ENGINE, "audio", "hear.py"), f, os.path.join(MODELS, "whisper"), str(i), str(n)], env=env) for i in range(n)]
    return not any([p.wait() for p in P])


def make(a):
    fine = audit(a)
    mix(a)
    render(a)
    fine &= check(a)
    print("everything passed" if fine else "NOT finished: go through the lines marked LOOK / FAIL above")
    return fine


def sound(a):
    """Mix again and put the new sound into the finished film; the pictures are copied, not drawn again."""
    ep = open_episode(a.episode)
    dst, wav = video(a, ep), os.path.join(ep.WORK, "mix.wav")
    if not os.path.exists(dst):
        sys.exit(f"{dst} does not exist yet: render it first")
    mix(a)
    long = [float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout) for f in (dst, wav)]
    if abs(long[0] - long[1]) > .06:
        sys.exit(f"the film lasts {long[0]:.2f} s, the sound {long[1]:.2f} s: words or times have changed, so render it")
    new = dst[:-4] + "-baru.mp4"
    if subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", dst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *AAC, new]).returncode:
        sys.exit("putting the sound in failed; the old film is untouched")
    os.replace(new, dst)
    print(f"{dst}  {os.path.getsize(dst) / 1e6:.1f} MB, new sound")


def small(a):
    """A copy that fits where only small files are accepted; the film itself stays as it is."""
    ep = open_episode(a.episode)
    src = video(a, ep)
    if not os.path.exists(src):
        sys.exit(f"{src} does not exist yet: render it first")
    if os.path.getsize(src) <= a.mb * 1e6:
        print(f"{src} is small enough: {os.path.getsize(src) / 1e6:.1f} MB")
        return
    q = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]
    room = a.mb * 8000 * .94 / float(subprocess.run(q, capture_output=True, text=True).stdout) - 56      # kbit/s for the picture
    w, dst = 720 if room > 600 else 540, src[:-4] + "-kecil.mp4"
    for n in "12":
        end = ["-an", "-f", "null", os.devnull] if n == "1" else ["-c:a", "aac", "-b:a", "56k", "-map_metadata", "-1", "-movflags", "+faststart", dst]
        if subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"scale={w}:-2:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-tune", "animation",
                           "-b:v", f"{room:.0f}k", "-pass", n, "-passlogfile", os.path.join(ep.WORK, "small"), "-pix_fmt", "yuv420p", *end]).returncode:
            sys.exit("the small copy failed")
    print(f"{dst}  {os.path.getsize(dst) / 1e6:.1f} MB, {w} px wide")


def script(a):
    """The archive page, laid out the same for every film. HTML: Google Drive turns it into a Google Doc."""
    ep = open_episode(a.episode)
    import ast
    from html import escape as e
    import timeline
    from voices import NAMES
    s, q = ep.story, getattr(ep.story, "ABOUT", None)
    old = {t.id: n.value for n in ast.parse(open(os.path.join(SKILL, "template", "story.py")).read()).body if isinstance(n, ast.Assign) for t in n.targets}
    if not q or q["plot"] == ast.literal_eval(old["ABOUT"].keywords[0].value) and [l[3] for l in s.LINES] != [l.elts[3].value for l in old["LINES"].elts]:
        sys.exit("ABOUT in story.py is missing or still describes the example story")
    sec, f, who = round(timeline.Timeline().total), video(a, ep), {**NAMES, **q.get("who", {})}
    long = " ".join(([f"{sec // 60} minit"] if sec >= 60 else []) + ([f"{sec % 60} saat"] if sec % 60 else []))
    size = f", saiz {os.path.getsize(f) / 1e6:.1f} MB" if os.path.exists(f) else ""
    rows = "".join(f"<tr><td><b>{e(who.get(w, w.capitalize()))}</b>{' (pencerita)' if n else ''}</td><td>{e(t)}</td></tr>" for _, w, n, t, *_ in s.LINES)
    head, first = "Skrip penuh", "Siapa"
    if not s.LINES:                                                       # music and words only: what one reads on the screen, and when
        import check as ch
        place = {"A": "A, atas", "B": "B, bawah", "": "Tengah"}            # in the calm frame every text stands in the middle; A and B are then the ones it is about
        rows = "".join(f"<tr><td><b>{int(t // 60)}:{int(t % 60):02d}</b> {place[h]}</td><td>{e(w)}</td></tr>" for t, h, w in ch.written())
        head, first = "Semua tulisan pada skrin (video ini tanpa suara)", "Bila dan di mana"
    h2 = '<h2 style="font-family:Poppins;font-size:14pt">'
    page = f"""<html><head><meta charset="utf-8"></head><body style="font-family:Nunito;font-size:11pt;color:#2b2a33">
<h1 style="font-family:Poppins;font-size:22pt">{e(s.TITLE)}</h1>
<p>Episod {e(' '.join(a.rest) or '-')}. Panjang {long}{size}, nisbah 9:16.</p>
{h2}Cerita</h2>
<p>{e(q['plot'])}</p>
<p><b>Watak:</b> {e(q['people'])}<br><b>Barang cerita:</b> {e(q['thing'])}<br><b>Kad penutup:</b> {e(q['end'])}</p>
{h2}Cadangan kapsyen Facebook</h2>
<ol>{''.join(f'<li>{e(c)}</li>' for c in q['captions'])}</ol>
{h2}{head}</h2>
<table border="1" cellpadding="6" style="border-collapse:collapse;border-color:#d9d3c4;width:100%">
<tr style="background-color:#ffe9a8"><td style="width:26%"><b>{first}</b></td><td><b>Ayat</b></td></tr>{rows}</table>
</body></html>"""
    dst = f[:-4] + "-skrip.html"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w").write(page)
    print(dst)


def doctor(a=None):
    import importlib.util as iu
    fine = True

    def say(name, good, fix):
        nonlocal fine
        fine &= bool(good)
        print(f"  {'ok     ' if good else 'MISSING'} {name}" + ("" if good else f"   -> {fix}"))
    for m in ("skia", "numpy", "scipy", "soundfile", "mido", "pyloudnorm", "PIL"):
        say(f"python: {m}", iu.find_spec(m), "bash setup.sh")
    for b in ("ffmpeg", "ffprobe", "fluidsynth"):
        say(b, shutil.which(b), "bash setup.sh")
    say("sound font", os.path.exists(os.environ.get("SF2", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2")), "bash setup.sh")
    say("voice tools", os.path.exists(VOICE_PY), "bash setup.sh voice")
    say("voice model (VoxCPM2)", os.path.exists(os.path.join(MODELS, "voxcpm2", ".ok")), "bash setup.sh voice")
    say("speech recogniser (Whisper)", os.path.exists(os.path.join(MODELS, "whisper", ".ok")), "bash setup.sh voice")
    if iu.find_spec("soundfile"):
        sys.path[:0] = [ENGINE, os.path.join(ENGINE, "audio")]
        import samples
        n, top = samples.count()
        print(f"  {'ok     ' if n == top else 'note   '} approved voice recordings: {n} of {top}" +
              ("" if n == top else "   (normal in a fresh copy; get the originals: references/audio.md, section 1)"))
    return fine


TOPICS = dict(acting=("acting.py",), sets=("sets.py",), props=("props.py",), music=("audio/cues.py", "audio/music.py"), sound=("audio/foley.py", "audio/sfx.py"),
              drawing=("gfx.py", "rig.py"))


def listing(a):
    """Signatures and first sentences, read from the source: never out of date."""
    import ast
    sys.path[:0] = [ENGINE, os.path.join(ENGINE, "audio")]
    want = [q for q in [a.episode, *a.rest] if q != "."] or [*TOPICS, "faces", "looks", "voices"]

    def show(d, src, pad=""):
        doc = ast.get_docstring(d)
        if d.name.startswith("_") and d.name != "__init__" or not doc and d.name != "__init__":
            return
        args = ast.unparse(d.args) if isinstance(d, ast.FunctionDef) else ""
        first = " ".join(doc.split("\n\n")[0].split()) if doc else ""
        if d.name == "__init__":
            print(f"{pad}({args[6:]})")
        else:
            print(f"{pad}{d.name}{'(' + args.removeprefix('self').removeprefix(', ') + ')' if isinstance(d, ast.FunctionDef) else ''}\n{' ' * len(pad)}    {first}")
    for q in want:
        print(f"\n===== {q}")
        if q in TOPICS:
            for f in TOPICS[q]:
                src = open(os.path.join(ENGINE, f)).read()
                for d in ast.parse(src).body:
                    if isinstance(d, ast.FunctionDef):
                        show(d, src)
                    elif isinstance(d, ast.ClassDef) and ast.get_docstring(d):
                        show(d, src)
                        for m in d.body:
                            if isinstance(m, ast.FunctionDef):
                                show(m, src, "    .")
        elif q == "faces":
            import rig
            print("start values:", rig.NEUTRAL)
            for n, v in vars(rig).items():
                if n.isupper() and isinstance(v, dict) and "mc" in v and n not in ("E0", "NEUTRAL"):
                    print(f"  {n:8s}", " ".join(f"{k}={x}" for k, x in v.items() if x != rig.NEUTRAL[k]))
        elif q == "looks":
            import rig
            for n, L in rig.LOOKS.items():
                print(f"  {n:12s} size {L['size']:.2f}  " + " ".join(f"{k}={x}" for k, x in L.items() if k not in ("size", "seed")))
        elif q == "voices":
            import voices
            for n, v in voices.BANK.items():
                print(f"  {n:10s} {v['design']}")
        else:
            sys.exit(f"topics: {' '.join([*TOPICS, 'faces', 'looks', 'voices'])}")


def model(a):
    sys.path[:0] = [ENGINE, os.path.join(ENGINE, "audio")]
    import sheets
    sheets.main(os.path.abspath(a.episode))


def same(a):
    sys.path[:0] = [ENGINE, os.path.join(ENGINE, "audio")]
    import sheets
    ref = os.path.join(SKILL, "references", "sheets")
    if a.accept:
        return sheets.main(ref, "webp")
    if sheets.same(ref, os.path.abspath(a.out or os.path.join(HOME, "changed"))):
        print("the design is unchanged")
        return True
    print("The red places differ from the approved design. Not intended: undo the change in the engine. Something new on a sheet that")
    print("the user wants, and nothing else: look at the new sheets (studio model <folder>), then  bash studio same --accept")
    return False


def voices(a):
    if not os.path.exists(VOICE_PY):
        sys.exit("the voice tools are not installed: bash setup.sh voice")
    src = ["--from", os.path.abspath(a.episode)] if a.episode != "." else []
    return not subprocess.run([VOICE_PY, "-W", "ignore", os.path.join(ENGINE, "audio", "samples.py"), *src, *(["--accept"] if a.accept else [])]).returncode


def package(a):
    """One file with the whole skill. Later sessions take the original voices from it, so it is not made without them."""
    import multiprocessing as mp
    import zipfile
    sys.path[:0] = [ENGINE, os.path.join(ENGINE, "audio")]
    import samples
    import sheets
    n, top = samples.count()
    if n < top:
        sys.exit(f"only {n} of {top} approved voice recordings are here; get the originals first (references/audio.md, section 1)")
    dst = os.path.join(os.path.abspath(a.episode), "stickman-video.skill")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    files = sorted(os.path.join(d, f) for d, _, fs in os.walk(SKILL) if "__pycache__" not in d for f in fs if not f.startswith(".") and not f.endswith(".pyc"))
    pics = [f for f in files if f.endswith(".webp")]
    with mp.get_context("spawn").Pool(min(4, os.cpu_count() or 1)) as pool:
        small_ = dict(zip(pics, pool.map(sheets.light, pics, chunksize=1)))
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            name = os.path.join("stickman-video", os.path.relpath(f, SKILL))
            if f in small_:
                z.writestr(name, small_[f])
            else:
                z.write(f, name)
    mb = os.path.getsize(dst) / 1e6
    print(f"{dst}  {mb:.1f} MB, {len(files)} files, {n} voices" + ("" if mb < 7.4 else "   (too large for the Drive connection: SKILL.md, step 8)"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices="new plan sheet joins frames at voice audition take audit mix sound render check listen make small script list model same voices package doctor".split())
    ap.add_argument("episode", nargs="?", default=".")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--every", type=float, default=2.0, help="sheet: seconds between pictures")
    ap.add_argument("--cols", type=int, default=9)
    ap.add_argument("--step", type=int, default=1, help="frames: take every n-th frame")
    ap.add_argument("--crop", help="x0,y0,x1,y1 in film pixels")
    ap.add_argument("--out")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--mb", type=float, default=6.4, help="small: largest size of the copy")
    ap.add_argument("--jobs", type=int)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--ad", action="store_true", help="version for a paid Reels advert: captions higher, inside Meta's safe zone")
    ap.add_argument("--accept", action="store_true", help="same: the sheets as they are drawn now become the approved ones; voices: keep a new permanent voice")
    ap.add_argument("--crf", type=float, default=29.5, help="higher = smaller file")
    a = ap.parse_args()
    if a.ad:
        os.environ["STICKMAN_AD"] = "1"
    f = dict(audition=lambda q: voice(q, "audition"), take=lambda q: voice(q, "choose"), list=listing).get(a.do) or globals()[a.do]
    if f(a) is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
