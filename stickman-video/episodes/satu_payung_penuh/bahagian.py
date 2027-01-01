"""Helper of the five parts: one film made out of the five films of the series.

Each part b1 ... b5 is an ordinary episode folder (all studio commands work on it). Its four files run the files of the old film where they lie and change only what the whole
film needs: story.py leaves out the hook, the title, "before this" and the closing card; shots.py repairs what does not fit any more; score.py and sound.py let the old film
play its music and sounds on its old, complete timeline and keep the piece that belongs to the shots that stay. So every cue sounds as it did in the film the owner knows."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FROM = dict(b1="satu_payung_2", b2="bawah_bumbung_dia", b3="selangkah_lagi", b4="gelang_ditebus", b5="payung_terakhir")


def muat(part, name, g, ganti=()):
    """Run <name>.py of the old film in the namespace g, as if it still lay in its own folder. ganti = [(old words, new words)]: single places that have to be different here."""
    f = os.path.join(HERE, "..", FROM[part], name + ".py")
    g["__file__"] = f                                                     # that file looks for its neighbours from there
    src = open(f, encoding="utf-8").read()
    for a, b in ganti:
        assert src.count(a) == 1, f"{f}: {src.count(a)} x {a}"
        src = src.replace(a, b)
    exec(compile(src, f, "exec"), g)


def penuh(tl):
    """(the old film's complete timeline, where part time 0 lies on it). Lines that are left out have no recording: their length is estimated, they are never heard."""
    import story
    import timeline
    for q in story.SEMUA_LINES:
        timeline.TEXT.setdefault(q[0], q[3])
        timeline.WHO.setdefault(q[0], q[1])
        timeline.NARR.setdefault(q[0], bool(q[2]))
    mine, story.PLAN = story.PLAN, story.SEMUA_PLAN
    try:
        T = timeline.Timeline()
    finally:
        story.PLAN = mine
    k = tl.shots[1].name                                                  # the first shot may be a shortened one: count from the second
    return T, T.t(k) - tl.t(k)


def lagu(tl, compose):
    """The old film's score, cut to this part: notes that began before it are left out, loudness curves start at the value they had."""
    T, x0 = penuh(tl)
    s = compose(T)
    s.n = [(i, max(0.0, t - x0), d, p, v) for i, t, d, p, v in s.n if x0 - .06 <= t < x0 + tl.total - .04]
    before, after = {}, []
    for i, t, cc, v in s.c:
        if t <= x0:
            before[i, cc] = (i, 0.0, cc, v) if not (cc == 64 and v) else (i, 0.0, cc, 0)
        elif t < x0 + tl.total:
            after.append((i, t - x0, cc, v))
    s.c = list(before.values()) + after
    return s


def aras(tl, level, hujung=1.1):
    """The old film's extra music level, cut to this part; over the last `hujung` seconds the music goes, the sounds of the place stay."""
    T, x0 = penuh(tl)
    pts = [(t - x0, g) for t, g in level(T)]
    if not hujung:
        return pts
    a, b = tl.total - hujung, tl.total
    import numpy as np
    g = float(np.interp(a, *zip(*pts)))
    return [q for q in pts if q[0] < a] + [(a, g), (b - .25, g - 26), (b, g - 60)]


def bunyi(F, effects):
    """The old film's sounds, cut to this part."""
    import foley
    T, x0 = penuh(F.tl)
    Z = foley.Board(T)
    effects(Z)
    i = int(round(x0 * foley.SR))
    a, o = Z.amb[i:i + F.n], Z.one[i:i + F.n]
    F.amb[:len(a)] += a
    F.one[:len(o)] += o


def tinggal(story, out, first=None):
    """Leave shots out of a story: `out` = their names; first = the transition into the part's first shot."""
    story["SEMUA_PLAN"], story["SEMUA_LINES"] = list(story["PLAN"]), list(story["LINES"])
    P = [q for q in story["PLAN"] if q[0] not in out]
    if first:
        P[0] = P[0][:4] + (first,)
    lines = {q[1] for q in P}
    story["PLAN"] = P
    story["LINES"] = [q for q in story["LINES"] if q[0] in lines]
    story["CAPS"] = {k: v for k, v in story["CAPS"].items() if k in lines}
    story["LONGEST"] = 400


def lembut(story, **detik):
    """A dissolve (seconds) in place of a cut, where somebody would stand, sit or hold something else from one picture to the next. In a short film nobody had time to see it; told in one go it
    looks like a jump (the owner about film 5: "kenapa scene macam cacat dan lompat"). Before tinggal()."""
    story["PLAN"] = [q if q[0] not in detik else q[:4] + (("fade", detik[q[0]]),) for q in story["PLAN"]]


KL = "Malaysian woman from Kuala Lumpur, Malaysian Malay accent, "
KL_LELAKI, KL_ANAK = KL.replace("woman", "man"), KL.replace("woman", "little girl")


def sebutan(story, **ayat):
    """Lines that the accent check calls Indonesian (it did not exist yet when films 1 - 4 were made; the owner: "bahasa mira jangan indonesia"): they are spoken again, as people speak in
    Kuala Lumpur. ayat: line = dict(style=..., sounds=..., say=..., seeds=...), the same keys as TAKES in story.py."""
    T = story["TAKES"] = dict(story.get("TAKES") or {})
    for k, r in ayat.items():
        T[k] = {**{a: b for a, b in T.get(k, {}).items() if a != "seed"}, **r}              # the old take number belongs to the old delivery


SEBUT = {"pergi": "pegi", "ya": "ye", "dia": "diye", "bagaimana": "bagaimane", "kenapa": "kenape", "selama": "selame"}
# as Kuala Lumpur says them, and as the voice reads them rightly. Tried, and heard as something else: ada ("ade": adik), kita ("kite": kait), sama and warna ("same warne": same one), dia as "die" (di)


def kl(story, *ayat):
    """The same for lines that only need it: their own delivery, spoken slowly by somebody from Kuala Lumpur, with the words of SEBUT as they sound there."""
    for k, who, _, text, style in [q for q in story["LINES"] if q[0] in ayat]:
        r = (story.get("TAKES") or {}).get(k, {})
        style, said = r.get("style", style), (r.get("say") or text).lower()
        sounds = {a: b for a, b in SEBUT.items() if re.search(rf"\b{a}\b", said)}
        sebutan(story, **{k: dict(style=dict(anak=KL_ANAK, isteri=KL, perempuan=KL).get(who, KL_LELAKI) + (style if "very slow" in style else re.sub(r",? ?\bslow\b", "", style) + ", very slow"),
                                  **(dict(sounds={**sounds, **r.get("sounds", {})}) if sounds else {}), seeds=(140, 190))})
