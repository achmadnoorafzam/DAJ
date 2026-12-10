"""Draf sari kata SRT untuk timeline panjang, daripada transkrip perkataan (transcribe_words.py).

  python -I gen_srt.py timeline_lahad_datu_penuh.json words_full.json output/video.ms_MY.srt [--vo-dir vo/]

Masa perkataan (masa sumber) dipetakan ke masa video melalui segmen SOT. Perkataan dalam bahagian yang
dipotong digugurkan. Sari kata dipecah pada jeda, pertukaran penutur, tanda baca dan had panjang
(2 baris x 42 aksara, maks 6 s). Segmen `nomap` (cth petikan pembuka yang sudah ada sari kata) dilangkau.

Ini DRAF transkrip mesin: semak nama, istilah dan petikan sebelum memuat naik.
Jika VO pembuka ditambah (--vo-dir), jana semula kerana masa selepasnya berubah.
Nama fail untuk Facebook: <nama>.ms_MY.srt
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_news as bn  # noqa: E402

# Pembetulan salah dengar transkrip mesin untuk siaran ini (perkataan penuh, tidak peka huruf besar).
# Ubah senarai ini untuk video lain.
FIX_WORDS = {
    # nama & istilah
    "aziz": "Azis", "dato": "Datuk", "dato'": "Datuk", "hazir": "Haizir", "azir": "Haizir", "azirah": "Haizir",
    "nazir": "Haizir", "lazin": "Haizir", "zira": "Zir", "zina": "Zir", "escort": "ESSCOM", "paskom": "ESSCOM",
    "lahadatu": "Lahad Datu", "syafieh": "Shafie", "perhormat": "Berhormat", "perahanan": "Pertahanan",
    "statless": "stateless", "keview": "curfew",
    # ejaan
    "karena": "kerana", "bahwa": "bahawa", "terlalang": "terlarang", "pementauan": "pemantauan",
    "pembantauan": "pemantauan", "dilawangkan": "dilaungkan", "mempersilahkan": "mempersilakan",
    "perkenaan": "berkenaan", "menjumput": "menjemput", "melaku": "berlaku", "dawaan": "dakwaan",
    "mengukakan": "mengutarakan", "malum": "maklum", "melumat": "makluman", "ikibar": "iktibar",
    "pesukan": "pasukan", "kerjaan": "kerajaan", "kikus": "tikus", "lajung": "laju", "kesediusan": "keseriusan",
    "persepanan": "persempadanan", "persekutan": "persekutuan", "bersetuan": "persekutuan",
    "membentras": "membanteras", "dibentras": "dibanteras", "sumpama": "seumpama", "diokestrakan": "diorkestrakan",
    "ketentaraan": "ketenteraan", "pencorobohan": "pencerobohan", "mau": "mahu", "bertarap": "bertaraf",
    "ditampak": "ditambah", "segeruh": "seluruh", "keseramatan": "keselamatan", "rekad": "rekod",
}
# pembetulan frasa (selepas pembetulan perkataan)
FIX_PHRASES = [
    (r"(?i)\bSelamat datuk Azis selama berada dalam pertandingan dengan kita di talk ni\b",
     "Selamat datang Datuk Azis, selamat berada bersama kita."),
    (r"\bpelancang granite ataupun granite launcher\b", "pelancar grenad ataupun grenade launcher"),
    (r"\bwww\.senaharan\.com\.moi\b", "www.sinarharian.com.my"),
    (r"\bMuhammad Khaled Nordin\b", "Mohamed Khaled Nordin"),
    (r"\bMatai Timur\b", "Pantai Timur"),
    (r"\bLahad Datuk\b", "Lahad Datu"),
    (r"\bdi isu menanjung\b", "di Semenanjung"),
    (r"\bpuncak kenapa\b", "punca kenapa"),
    (r"\bpilihan rakyat\b", "pilihan raya"),
    (r"\balim parlimen\b", "ahli parlimen"),
    (r"\bKedihang tua\b", "KD Hang Tuah"),
    (r"\bKedihang apa\b", "KD apa"),
    (r"\blewaran rakyat\b", "Dewan Rakyat"),
    (r"\bpengganas subuh\b", "pengganas Sulu"),
    (r"\bterpaksa ke depan\b", "terpaksa berdepan"),
    (r"\bmenuding jahit\b", "menuding jari"),
    (r"\bnegeri sahabat\b", "negeri Sabah"),
    (r"\batas jumpa Tanjung\b", "atas jemputan"),
    (r"\bsebaik ini\. Silakan Tuan Terakhir\.", "sebaik-baiknya. Silakan."),
    (r"\bSebagai penuntut Datuk\b", "Sebagai penutup Datuk"),
    (r"(\d) %", r"\1%"),
]
LINE = 42
MAX_CHARS = 2 * LINE
MAX_DUR = 6.0
MIN_DUR = 0.8
GAP_BREAK = 0.8


def fix_word(w, prev=""):
    core = w.strip(".,?!")
    rep = FIX_WORDS.get(core.lower())
    if core == "Datu" and prev.strip(".,?!").lower() != "lahad":   # 'Datu' tanpa 'Lahad' = 'Datuk'
        rep = "Datuk"
    return w.replace(core, rep) if rep else w


def join(words):
    out = ""
    for w in words:
        out += w if (w.startswith(("-", ".")) and out) else (" " + w if out else w)
    for pat, rep in FIX_PHRASES:
        out = re.sub(pat, rep, out)
    return out


def wrap(text):
    if len(text) <= LINE:
        return text
    mid = len(text) // 2
    spaces = [i for i, c in enumerate(text) if c == " "]
    cut = min(spaces, key=lambda i: abs(i - mid))
    return text[:cut] + "\n" + text[cut + 1:]


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("words")
    ap.add_argument("out")
    ap.add_argument("--vo-dir", default=None)
    a = ap.parse_args()

    tl = json.load(open(a.timeline, encoding="utf-8"))
    segs, _ = bn.compile_timeline(tl, a.vo_dir)
    sot = [s for s in segs if s["type"] == "sot" and not s.get("nomap")]
    turns = sorted(e["src"] for e in tl.get("events", []) if e["type"] == "turn")

    def seg_of(t):
        return next((s for s in sot if s["src"] <= t < s["src"] + s["dur"]), None)

    words, prev = [], ""   # (mula_out, tamat_out, teks, mula_sumber, segmen)
    for seg in json.load(open(a.words, encoding="utf-8")):
        for ws, we, txt, _p in seg["words"]:
            txt = txt.strip()
            s = seg_of(ws + 0.01)
            # perkataan yang bermula < 0.2 s sebelum potongan tidak kedengaran (cap masa Whisper kurang tepat)
            if s is None or not txt or ws > s["src"] + s["dur"] - 0.2:
                continue
            t0 = s["start"] + ws - s["src"]
            t1 = s["start"] + min(we, s["src"] + s["dur"]) - s["src"]
            words.append((t0, max(t1, t0 + 0.05), fix_word(txt, prev), ws, s["id"]))
            prev = txt

    cues, cur = [], []
    for i, w in enumerate(words):
        if cur:
            prev = cur[-1]
            text_len = len(join([x[2] for x in cur + [w]]))
            turn_between = any(prev[3] < t <= w[3] for t in turns)
            jump = w[4] != prev[4] and abs(w[3] - prev[3]) > 3.0      # potongan: konteks baharu
            sentence_end = prev[2][-1] in ".?!" and len(join([x[2] for x in cur])) >= 25
            soft = not w[2].startswith(("-", ".")) and (text_len > MAX_CHARS or w[1] - cur[0][0] > MAX_DUR or sentence_end)
            if w[0] - prev[1] > GAP_BREAK or turn_between or jump or soft:
                cues.append(cur)
                cur = []
        cur.append(w)
    if cur:
        cues.append(cur)

    lines = []
    for k, c in enumerate(cues):
        start = c[0][0]
        end = c[-1][1] + 0.2
        nxt = cues[k + 1][0][0] if k + 1 < len(cues) else end + 1
        end = min(max(end, start + MIN_DUR), nxt - 0.04)
        lines += [str(k + 1), f"{ts(start)} --> {ts(end)}", wrap(join([x[2] for x in c])), ""]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"{len(cues)} sari kata, {len(words)} perkataan -> {a.out}")


if __name__ == "__main__":
    main()
