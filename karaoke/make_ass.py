#!/usr/bin/env python3
"""Jana subtitle karaoke (.ass) dengan kesan isian (\\kf) perkataan demi perkataan.

  python3 make_ass.py lirik.tsv asr.json out.ass

lirik.tsv : satu baris lirik setiap baris fail ->  MULA<TAB>TAMAT<TAB>teks
            (saat, cth 63.20). Baris bermula '#' diabaikan.
asr.json  : output transcribe (masa perkataan). Masa setiap perkataan lirik
            diambil daripada perkataan ASR yang sepadan (difflib); perkataan
            yang tidak sepadan diagihkan ikut bilangan suku kata.
"""
import difflib, json, re, sys

W, H = 1080, 1920
SLOT_Y = [1610, 1735]          # dua slot baris (atas/bawah) gaya karaoke klasik
LEAD = 4.0                      # baris seterusnya muncul awal (gaya karaoke)
TAIL = 0.6

def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def syl(w):
    return max(1, len(re.findall(r"[aiueo]+", w.lower())))

def ts(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def word_times(text, start, end, asr_words):
    words = text.split()
    cand = [w for w in asr_words if w["e"] > start - 0.5 and w["s"] < end + 0.5]
    a = [norm(w) for w in words]; b = [norm(w["w"]) for w in cand]
    anchors = {}
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            anchors[blk.a + k] = (cand[blk.b + k]["s"], cand[blk.b + k]["e"])
    # perkataan hampir sama (salah eja ASR) juga dijadikan sauh
    for i, w in enumerate(a):
        if i in anchors: continue
        best = max(((difflib.SequenceMatcher(a=w, b=x).ratio(), j) for j, x in enumerate(b)), default=(0, -1))
        if best[0] >= 0.6:
            anchors[i] = (cand[best[1]]["s"], cand[best[1]]["e"])
    st = [None] * len(words)
    for i, (s, e) in anchors.items():
        st[i] = s
    st[0] = start if st[0] is None else min(st[0], start + 0.6)
    st[0] = max(st[0], start)
    st.append(end)
    # isi lompang secara linear ikut suku kata; pastikan menaik
    i = 0
    while i < len(words):
        j = i + 1
        while j < len(words) and st[j] is None:
            j += 1
        if j > i + 1:
            tot = sum(syl(words[k]) for k in range(i, j))
            acc = 0
            for k in range(i + 1, j):
                acc += syl(words[k - 1])
                st[k] = st[i] + (st[j] - st[i]) * acc / tot
        i = j
    for k in range(1, len(st)):
        st[k] = max(st[k], st[k - 1] + 0.05)
    return words, st

HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lirik,Poppins ExtraBold,72,&H0000D7FF,&H00FFFFFF,&H00602000,&H96000000,-1,0,0,0,100,100,1,0,1,6,3,5,70,70,0,1
Style: Dot,DejaVu Sans,46,&H0000D7FF,&H00FFFFFF,&H00602000,&H96000000,-1,0,0,0,100,100,0,0,1,4,2,5,0,0,0,1
Style: Info,Poppins SemiBold,40,&H00FFF0C8,&H00FFFFFF,&H00501040,&H96000000,0,0,0,0,100,100,2,0,1,4,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def main(lyr, asrp, out, plain=False):
    lines = []
    for raw in open(lyr, encoding="utf-8"):
        raw = raw.rstrip("\n")
        if not raw.strip() or raw.startswith("#"): continue
        s, e, t = raw.split("\t", 2)
        lines.append((float(s), float(e), t.strip()))
    asr_words = [w for seg in json.load(open(asrp)) for w in seg["words"]]
    ev = []
    slot_free = [0.0, 0.0]
    prev_end = -99
    slot = 0
    for idx, (s, e, text) in enumerate(lines):
        new_section = s - prev_end > 6
        if new_section:
            slot = 0
        words, st = word_times(text, s, e, asr_words)
        show = max(slot_free[slot], s - LEAD)
        if new_section and not plain:
            show = s - 3.2
            # titik kiraan detik: 4 titik hilang satu-satu sebelum baris pertama
            beat = 3.0 / 4
            for k in range(4):
                a = s - 3.0 + k * beat
                ev.append((a, a + beat, "Dot", W // 2, SLOT_Y[0] - 90, "● " * (4 - k)))
            if s - prev_end > 12 and prev_end > 0:
                ev.append((prev_end + 1.0, s - 3.2, "Info", W // 2, SLOT_Y[0] + 50, "♪  ~ muzik ~  ♪"))
        # baris akan hilang apabila slot ini diperlukan oleh baris selepas-berikutnya
        hide = e + TAIL
        if idx + 2 < len(lines) and lines[idx + 2][0] - lines[idx][1] < 6:
            hide = min(hide, max(e + 0.1, lines[idx + 2][0] - LEAD))
        pre = max(0, s - show)
        ktxt = f"{{\\k{round(pre * 100)}}}" if pre > 0 else ""
        for k, w in enumerate(words):
            dur = st[k + 1] - st[k]
            ktxt += f"{{\\kf{max(1, round(dur * 100))}}}{w} "
        ev.append((show, hide, "Lirik", W // 2, SLOT_Y[slot], "{\\fad(200,250)}" + ktxt.strip()))
        slot_free[slot] = hide
        prev_end = e
        slot = 1 - slot
    with open(out, "w", encoding="utf-8") as f:
        f.write(HEADER)
        for a, b, style, x, y, txt in sorted(ev):
            f.write(f"Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{{\\pos({x},{y})}}{txt}\n")
    print("wrote", out, len(ev), "events")

if __name__ == "__main__":
    # --plain : tanpa titik kiraan detik & "~ muzik ~" (lirik sahaja)
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(*args[:3], plain="--plain" in sys.argv)
