"""Burned-in captions: short groups of words, the spoken word is highlighted (most people watch with the sound off)."""
import re
from episode import TEXT, story
from gfx import *
from voices import DEFAULT

SIZE, LEAD = 66, 80
YC = CAP_Y if AD else getattr(story, "CAPTION_Y", CAP_Y)
_groups = {}


def colours(who):
    v = {**DEFAULT, **story.VOICES[who]}
    return v["tint"], v["hot"]


def phrases(text, row=21):
    """Split a line into captions of one or two short rows, breaking after punctuation first: used where the story has no
    hand-made CAPS for a line. ' / ' marks the second row."""
    out, parts = [], []
    for p in re.findall(r"[^,.;:?!]+[,.;:?!]*", text):
        a, b = parts[-1].split() if parts else [], p.split()
        n = len(" ".join(a + b))
        if a and a[-1].endswith(",") and (n <= row or n <= 2 * row and 1 in (len(a), len(b))):
            parts[-1] = " ".join(a + b)                      # "Tak apalah, nak." stays together
        else:
            parts.append(p)
    for part in parts:
        ws, rows = part.split(), []
        while ws:
            r = [ws.pop(0)]
            while ws and len(" ".join(r + ws[:1])) <= row:
                r.append(ws.pop(0))
            rows.append(r)
        if len(rows) > 1 and len(rows[-1]) == 1 and len(rows[-2]) > 2:
            rows[-1].insert(0, rows[-2].pop())               # no single word left alone on the last row
        for i in range(0, len(rows), 2):
            out.append(" / ".join(" ".join(r) for r in rows[i:i + 2]))
    return out


def caps(lid):
    return getattr(story, "CAPS", {}).get(lid) or phrases(TEXT[lid])


def _width(f, ws):
    return f.measureText(" ".join(ws))


def groups(tl):
    """[(t0, t1, speaker, dialogue?, [[(word, start, end), ..] per row])] following the hand-made phrases in CAPS"""
    if id(tl) in _groups:
        return _groups[id(tl)]
    out = []
    for lid, L in tl.lines.items():
        at, words, sets = tl.at[lid], list(L.words), []
        for phrase in caps(lid):
            rows = []
            for r in phrase.split(" / "):
                n = len(r.split())
                rows.append([(w, at + a, at + b) for w, a, b in words[:n]])
                del words[:n]
            sets.append(rows)
        for k, rows in enumerate(sets):
            end = rows[-1][-1][2] + .60
            if k + 1 < len(sets):
                end = min(end + .5, sets[k + 1][0][0][1] - .06)
            out.append((rows[0][0][1] - .05, end, L.who, not L.narr, rows))
    out.sort(key=lambda g: g[0])
    out = [(g[0], min(g[1], n[0] - .02) if n else g[1], *g[2:]) for g, n in zip(out, out[1:] + [None])]
    _groups[id(tl)] = out
    return out


def draw(c, tl, t):
    for t0, t1, who, spoken, rows in groups(tl):
        if t0 <= t < t1:
            break
    else:
        return
    f = font("Baloo2-ExtraBold", SIZE)
    tint, hot = colours(who)
    pop = back_out(prog(t, t0, t0 + .16), 1.5)
    a = min(1, prog(t, t0, t0 + .07) + .15) * (1 - prog(t, t1 - .10, t1) * .9)
    c.save()
    c.translate(W / 2, YC)
    s = lerp(.86, 1, pop)
    c.scale(s, s)
    y0 = -LEAD * (len(rows) - 1) / 2
    sp = f.measureText(" ")
    if spoken:                                   # quotation bar so that dialogue reads differently from narration
        w = max(_width(f, [x[0] for x in r]) for r in rows) + 84
        h = LEAD * len(rows) + 30
        c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, y0 - 70, w, h), 30, 30, P("#0b1020", .50 * a))
    for i, r in enumerate(rows):
        x = -_width(f, [q[0] for q in r]) / 2
        y = y0 + i * LEAD
        pos = []
        for w, b, e in r:
            ww = f.measureText(w)
            pos.append((w, b, e, x, ww))
            x += ww + sp
        for w, b, e, x, ww in pos:               # outline first, so neighbours never cover a letter
            c.drawString(w, x, y + 5, f, P("#000000", .55 * a, 20, blur=5))
            c.drawString(w, x, y, f, P("#11131f", a, 17))
        for w, b, e, x, ww in pos:
            on = ss(t, b - .06, b + .02) * (1 - ss(t, e + .02, e + .14))
            c.drawString(w, x, y, f, P(mixc(tint, hot, on), a))
    c.restore()


if __name__ == "__main__":
    import timeline
    for g in groups(timeline.Timeline()):
        print(f"{g[0]:7.2f} {g[1]:7.2f} {g[2]:7s}", " / ".join(" ".join(w for w, *_ in r) for r in g[4]))
