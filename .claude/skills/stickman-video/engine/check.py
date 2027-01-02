"""The two inspections every film goes through. Run through  studio.py audit  and  studio.py check.

audit  looks at every single frame before it is rendered: does each stickman have exactly the bones it should have, does every
       drawn hand belong to an arm, does anything jump from one frame to the next, does anybody glide without stepping, do captions
       cover a face, can the words on a divided screen (split.py) be read, does a calm film (CALM in story.py) stay calm.
check  looks at the finished MP4 the way Facebook and a viewer will: format, size, loudness, black or frozen pictures, holes in
       the sound, picture and sound in step, no dangerous flashing."""
import collections
import json
import math
import os
import re
import subprocess as sp
import sys
import tempfile

K = .1                                                                    # tiny canvas: only positions matter
JUMP, BONE, NEAR, SLIDE = 70, .02, 2.5, 5                                # px per frame (film size), share of length, px, px per frame
BUSY = 4                                                                  # px per frame from which the eye follows a movement (breathing and small nods stay below)


def _moves(now, was):
    """Biggest movement per body part. Left and right are compared without names, because near and far swap when somebody turns."""
    out = {"head": math.dist(now["head"], was["head"])}
    for part, k in (("hand", "h"), ("elbow", "e"), ("knee", "k"), ("foot", "f")):
        if k + "F" in now and k + "F" in was:
            a, b, c, d = now[k + "F"], now[k + "B"], was[k + "F"], was[k + "B"]
            same, cross = (math.dist(a, c), math.dist(b, d)), (math.dist(a, d), math.dist(b, c))
            out[part] = max(min(same, cross, key=sum))
    return out


def _still(now, was):
    """How far the stiller foot moved: in a walk one foot always stands, so this stays near 0; it grows when a figure glides."""
    a, b, c, d = now["fF"], now["fB"], was["fF"], was["fB"]
    return min(math.dist(a, c), math.dist(b, d), math.dist(a, d), math.dist(b, c))


def _words(seen, heads, safe):
    """What is wrong with the words of split.py in one frame: [(words, what)]. heads: (x, y, radius) of every face."""
    out, big = [], [(w, b) for w, b, a, _ in seen if a > .5]
    for i, (w, (x0, y0, x1, y1)) in enumerate(big):
        if x0 < safe[0] or y0 < safe[1] or x1 > safe[2] or y1 > safe[3]:
            out.append((w, "leaves the safe zone"))
        if any(min(x1, u1) - max(x0, u0) > 4 and min(y1, v1) - max(y0, v0) > 4 for _, (u0, v0, u1, v1) in big[:i]):
            out.append((w, "lies over other words"))
        if any(math.dist((hx, hy), (min(max(hx, x0), x1), min(max(hy, y0), y1))) < r * .62 for hx, hy, r in heads):
            out.append((w, "covers a face"))
    return out


def _too_short(frames, fps):
    """{words: frame numbers} -> [(words, first second, seconds, needed)] of everything that is gone before it is read: 17 letters a second."""
    out = []
    for w, fs in frames.items():
        fs, need = sorted(fs), max(.9, .3 + len(w) / 17)
        run = [fs[0]]
        for x in fs[1:] + [1e9]:
            if x - run[-1] <= 2:
                run.append(x)
                continue
            if len(run) / fps < need - .02:
                out.append((w, run[0] / fps, len(run) / fps, need))
            run = [x]
    return out


def _calm(shot, t, seen, moved):
    """What breaks the promise of a calm film (CALM = True in story.py) in one frame. moved: [(half, its biggest movement in px, camera moved, pose moved)]"""
    out, plates = [], {p for _, _, a, p in seen if a > .5}
    if len(plates) > 1:
        out.append(("calm", shot, t, "words", "two texts at once: " + " + ".join(sorted(plates)), 0))
    if any(cam for _, _, cam, _ in moved):
        out.append(("calm", shot, t, "camera", "the camera moves", 0))
    fast = {h: (d, how) for h, d, _, how in moved if d > BUSY}
    if len(fast) == 2 and max(math.dist(u, v) for u, v in zip(*(how for _, how in fast.values()))) > 1.5:       # the same thing happening to both is one movement
        out.append(("calm", shot, t, "A and B", "both halves move at once", 0))
    return out


def _part(args):
    """Frames a..b -> lists of findings. One process per part."""
    a, b = args
    import skia
    import captions
    import render
    import rig
    from gfx import FPS, H, W
    c = skia.Surface(round(W * K), round(H * K)).getCanvas()
    T = render.tl()
    gs = captions.groups(T)
    prev, pshot, out, people, hands, shown = {}, None, [], 0, 0, {}
    split = sys.modules.get("split")                                      # the film has a divided screen with words of its own
    story = sys.modules["story"]
    calm, both = split and getattr(story, "CALM", False), getattr(story, "TOGETHER", {})     # TOGETHER: {"shot": "why both halves act at once here"}
    for fr in range(a, b):
        t = fr / FPS
        rig.TRACE = []
        if split:
            split.SEEN = []
        c.save()
        c.scale(K, K)
        render.frame(c, t, False)
        c.restore()
        sh = T.find(t)
        cur, joints, drawn, heads = {}, [], [], []
        for ev in rig.TRACE:
            at = lambda q, m=ev[1]: (lambda v: (v.x() / K, v.y() / K))(m.mapXY(float(q[0]), float(q[1])))
            if ev[0] == "hand":
                drawn.append(at(ev[2]))
                continue
            _, m, look, seed, j, p = ev
            zoom = abs(m.getScaleY() or m.getSkewX()) / K
            q = {k: at(getattr(j, k)) for k in ("head", "hF", "hB", "eF", "eB", "fF", "fB", "kF", "kB", "sF", "sB")}
            seated = p["seat"] is not None
            if seated or p.get("ride"):                                   # feet on a motorbike travel without steps
                for k in ("fF", "fB", "kF", "kB"):
                    q.pop(k)
            people += 1
            joints += [q["hF"], q["hB"]]
            s = j.s
            bones = [("upper arm", j.sF, j.eF, rig.UARM), ("upper arm", j.sB, j.eB, rig.UARM)]
            bones += [("forearm", getattr(j, "e" + k), getattr(j, "h" + k), rig.FARM) for k in "FB" if abs(p["b" + k]) > .999]     # in a turn it points at us
            if not seated:
                bones += [("thigh", j.pF, j.kF, rig.THIGH), ("shin", j.kF, j.fF, rig.SHIN), ("thigh", j.pB, j.kB, rig.THIGH), ("shin", j.kB, j.fB, rig.SHIN)]
            for name, u, v, L in bones:
                if abs(math.dist(u, v) / (L * s) - 1) > BONE:
                    out.append(("bone", sh.name, t, look, f"{name} is {math.dist(u, v) / (L * s):.0%} of its length", 0))
            for side in "FB":                                             # a hand that should touch something but cannot get there
                goal = p["a" + side]
                if isinstance(goal, rig.World):
                    d = math.dist(goal, getattr(j, "h" + side))
                    if d > 10 * s:
                        out.append(("reach", sh.name, t, look, f"hand {side} stops {d:.0f} px short of its target", d))
            hx, hy = q["head"]
            r = j.r * zoom
            if any(g[0] <= t < g[1] for g in gs) and hy + r * .55 > captions.YC - 95 and hy - r < captions.YC + 95 and 60 < hx < W - 60 and r > 24:
                out.append(("caption", sh.name, t, look, "caption over the face", 0))
            heads.append((hx, hy, r))
            local = {k: tuple(getattr(j, k)) for k in q}
            cur.setdefault((look, seed), []).append((q, local, zoom, at((540, 960))))
        if split:
            out += [("words", sh.name, t, w, what, 0) for w, what in _words(split.SEEN, heads, split.SAFE)]
            for w, _, al, _ in split.SEEN:
                if al > .6:
                    shown.setdefault(w, set()).add(fr)
        hands += len(drawn)
        for h in drawn:
            if min((math.dist(h, j) for j in joints), default=9e9) > NEAR:
                out.append(("hand", sh.name, t, "?", f"a hand at {h[0]:.0f},{h[1]:.0f} belongs to nobody", 0))
        for h in joints:
            if min((math.dist(h, d) for d in drawn), default=9e9) > NEAR:
                out.append(("hand", sh.name, t, "?", f"no hand drawn at {h[0]:.0f},{h[1]:.0f}", 0))
        moved = []
        if sh.name == pshot:
            for (look, seed), figs in cur.items():
                for q, local, zoom, cam in figs:
                    old = min(prev.get((look, seed), ()), key=lambda o: sum(_moves(q, o[0]).values()), default=None)
                    if calm and old:
                        how = [tuple((u - v) * zoom for u, v in zip(local[k], old[1][k])) for k in ("head", "hF", "hB", "eF", "eB")]
                        moved.append(("A" if q["head"][1] < split.MID else "B", max(math.hypot(*v) for v in how), math.dist(cam, old[3]) > .2, how))
                    if not old or math.dist(cam, old[3]) > 40 or abs(zoom / old[2] - 1) > .08:
                        continue                                          # new picture (cut, panel, thought bubble): nothing to compare
                    part, d = max(_moves(local, old[1]).items(), key=lambda m: m[1])
                    if d * zoom > (JUMP if part not in ("knee", "foot") else JUMP * 1.5):
                        out.append(("jump", sh.name, t, look, f"{part} moves {d * zoom:.0f} px in one frame", d * zoom))
                    elif "fF" in local and "fF" in old[1] and _still(local, old[1]) * zoom > SLIDE:
                        out.append(("glide", sh.name, t, look, f"both feet slide {_still(local, old[1]) * zoom:.0f} px in one frame", 0))
        if calm and sh.name not in both:
            out += _calm(sh.name, t, split.SEEN, moved)
        prev, pshot = cur, sh.name
    rig.TRACE = None
    return out, people, hands, shown


def written(step=6):
    """Every text on a divided screen in the order it appears: [(second, "A", "B" or "", words)]. Empty for a film without split.py."""
    import skia
    import render
    from gfx import FPS, H, W
    T, split, out, on = render.tl(), sys.modules.get("split"), [], ()
    if not split:
        return out
    c = skia.Surface(round(W * K), round(H * K)).getCanvas()
    c.scale(K, K)
    for fr in range(0, int(T.total * FPS), step):
        split.SEEN = []
        render.frame(c, fr / FPS, False)
        now = {w: "A" if b[3] < split.MID - 50 else "B" if b[1] > split.MID + 50 else "" for w, b, a, _ in split.SEEN if a > .5}
        out += [(fr / FPS, half, w) for w, half in now.items() if w not in on]
        on = now
    split.SEEN = None
    return out


def audit(jobs=None):
    """Inspect every frame; returns True when nothing is wrong. Jumps and reaches are for a human eye to judge:
    look at them with  studio.py frames  before calling the film finished."""
    import multiprocessing as mp
    import render
    from gfx import FPS
    from episode import story
    jobs = jobs or os.cpu_count()
    N = round(render.tl().total * FPS)
    n = jobs * 3
    cuts = [(max(0, N * i // n - 1), N * (i + 1) // n) for i in range(n)]
    with mp.get_context("spawn").Pool(jobs) as pool:
        got = pool.map(_part, cuts, chunksize=1)
    people, hands = sum(g[1] for g in got), sum(g[2] for g in got)
    found, seen, rows, frames = [f for g in got for f in g[0]], set(), {}, {}
    for g in got:
        for w, fs in g[3].items():
            frames.setdefault(w, set()).update(fs)
    found += [("short", render.tl().find(t).name, t, w, f"stands for {d:.1f} s, takes {need:.1f} s to read", 0) for w, t, d, need in _too_short(frames, FPS)]
    name = lambda f: (f[0], f[1], f[3], re.sub(r"\d+", "", f[4]) if f[0] != "jump" else round(f[2], 1))
    lasts = collections.Counter(map(name, found))
    for f in sorted(found, key=lambda f: (-f[5], f[2])):
        (kind, shot, t, who, what, _), key = f, name(f)
        if key in seen or lasts[key] < {"reach": 10, "caption": 6, "glide": 6, "words": 6, "calm": 4}.get(kind, 1):       # a passing moment nobody sees
            continue
        seen.add(key)
        rows.setdefault(kind, []).append((shot, t, who, what))
    okay = getattr(story, "LOOKED_AT", {})                                # {"shot": "why this is meant to be so"}
    bad = False
    print(f"{N} frames, {people} figures, {hands} hands looked at")
    for kind, title in (("bone", "bones that change length"), ("hand", "hands without an arm / arms without a hand"), ("jump", "sudden jumps"),
                        ("glide", "figures that glide instead of walking"), ("reach", "hands that do not reach what they should touch"), ("caption", "captions over a face"),
                        *((("words", "words on a divided screen: hidden, or outside the safe zone"), ("short", "words on a divided screen: gone too soon")) if frames else ()),
                        *((("calm", "calm film: two texts at once, both halves moving, or a moving camera"),) if getattr(story, "CALM", False) else ())):
        r = rows.get(kind, [])
        new = [q for q in r if q[0] not in okay]
        bad |= bool(new)
        print(f"  {'ok   ' if not new else 'LOOK '} {title}: {len(new)}" + (f"  (+{len(r) - len(new)} already looked at)" if len(r) > len(new) else ""))
        for shot, t, who, what in sorted(new, key=lambda q: q[1])[:14]:
            print(f"          {t:7.2f} s  {shot:12s} {who:12s} {what}")
    return not bad


# ---------------------------------------------------------------- finished file
def _run(*a, **k):
    return sp.run(a, capture_output=True, **k)


def flashes(video):
    """Biggest number of large brightness swings inside one second (broadcast rule: at most 6 = 3 flashes)."""
    import numpy as np
    w, h = 54, 96
    b = _run("ffmpeg", "-v", "error", "-i", video, "-an", "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-").stdout
    v = np.clip((np.frombuffer(b, np.uint8).reshape(-1, h * w).astype(float) - 16) / 219, 0, 1) ** 2.2
    m, ev, d, ext = v.mean(1), [], 0, v[0].mean()
    for i in range(1, len(m)):
        x = m[i]
        if d >= 0 and x > ext:
            ext, d = x, 1
        elif d <= 0 and x < ext:
            ext, d = x, -1
        elif abs(x - ext) > .10:
            ev.append(i / 30)
            d, ext = (1 if x > ext else -1), x
    return max([sum(1 for e in ev if a <= e < a + 1) for a in ev] or [0])


def check(video, mix, limit=179, mb=60):
    """Objective checks of the finished file; prints a table and returns True when all pass."""
    import numpy as np
    j = json.loads(_run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video, text=True).stdout)
    v, a = (next(s for s in j["streams"] if s["codec_type"] == k) for k in ("video", "audio"))
    dur, size = float(j["format"]["duration"]), os.path.getsize(video) / 1e6
    with open(video, "rb") as f:
        head = f.read(4_000_000)
    logs = [tempfile.TemporaryFile("w+") for _ in range(2)]                # files, not pipes: the loudness meter writes a line every .1 s and stood still, in a long film, until somebody read it
    P = [sp.Popen(q, stderr=log, stdout=sp.DEVNULL) for log, q in zip(logs, (
        ["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-an", "-vf", "scale=270:-2,blackdetect=d=0.5:pix_th=0.06,freezedetect=n=0.0004:d=1.2", "-f", "null", "-"],
        ["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128=peak=true,silencedetect=n=-55dB:d=0.9", "-f", "null", "-"]))]
    fl = flashes(video)
    e = [(p.wait(), log.seek(0), log.read())[2] for p, log in zip(P, logs)]
    tail = e[1].split("Summary:")[-1]
    num = lambda k: float(re.search(k + r":\s+(-?[\d.]+)", tail).group(1))
    pcm = lambda f: np.frombuffer(_run("ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-").stdout, "<f4")
    x, m = pcm(video), pcm(mix)
    n = 1 << math.ceil(math.log2(len(x) + len(m)))
    q = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(m, n)), n)
    k = int(np.argmax(q))
    off = (k - n if k > n // 2 else k) / 16
    dead = [float(s) for s in re.findall(r"silence_start: (-?[\d.]+)", e[1])]
    rows = [
        ("vertical 1080 x 1920, 30 fps", (v["width"], v["height"], v["avg_frame_rate"]) == (1080, 1920, "30/1"), f"{v['width']}x{v['height']} {v['avg_frame_rate']}"),
        ("H.264 + AAC, 8 bit 4:2:0", (v["codec_name"], a["codec_name"], v["pix_fmt"]) == ("h264", "aac", "yuv420p"), f"{v['codec_name']} {v['pix_fmt']} {a['codec_name']}"),
        (f"length under {limit} s", dur < limit, f"{dur:.1f} s"),
        (f"file under {mb} MB", size < mb, f"{size:.1f} MB"),
        ("starts playing while loading", 0 < head.find(b"moov") < head.find(b"mdat"), "index at the front"),
        ("loudness -14 LUFS", abs(num("I") + 14) < .7, f"{num('I'):.1f} LUFS"),
        ("no clipping", num("Peak") < -.5, f"peak {num('Peak'):.1f} dBTP"),
        ("sound in step with picture", abs(off) < 25, f"{off:+.1f} ms"),
        ("sound as long as picture", abs(float(v["duration"]) - float(a["duration"])) < .1, f"{float(v['duration']) - float(a['duration']):+.2f} s"),
        ("no black picture", "black_start" not in e[0], " ".join(re.findall(r"black_start:\S+", e[0])) or "none"),
        ("nothing frozen", "freeze_start" not in e[0], " ".join(re.findall(r"freeze_start: \S+", e[0])) or "none"),
        ("no hole in the sound", not [s for s in dead if s < dur - 1.5], f"{dead or 'none'}"),
        ("no dangerous flashing", fl <= 6, f"{fl} swings in the busiest second"),
        ("no private data in the file", not set(j["format"].get("tags", {})) - {"major_brand", "minor_version", "compatible_brands", "encoder"}, "only encoder tags"),
    ]
    for name, fine, got in rows:
        print(f"  {'ok   ' if fine else 'FAIL '} {name:32s} {got}")
    return all(r[1] for r in rows)
