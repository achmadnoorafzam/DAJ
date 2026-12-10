"""Jana timeline versi PENUH (Haizir + Azis) daripada transkrip perkataan + sampul tenaga audio.

  python -I gen_timeline_penuh.py words_full.json audio16k.wav timeline_lahad_datu_penuh.json [offset_audio]

words_full.json  : keluaran transcribe_words.py (cap masa perkataan, masa video)
audio16k.wav     : audio sumber mono 16 kHz (ffmpeg -i sumber.mp4 -vn -ac 1 -ar 16000 audio16k.wav)
offset_audio     : start_time aliran audio dalam video sumber (ffprobe), lalai 0.0627

Semua masa = masa video sumber (saat). Sempadan potongan dilekatkan pada jeda sebenar
(tenaga audio), bukan sekadar cap masa Whisper. Senarai suntingan (RANGES), bab, petikan dan banner
di bawah adalah khusus untuk siaran 'Apa Cerita Lahad Datu' (9 Dis 2026); ubah untuk video lain.
"""
import json
import os
import re
import sys
import wave

import numpy as np

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)
import build_news as bn  # noqa: E402

if len(sys.argv) < 4:
    raise SystemExit(__doc__)
words_p, wav_p, out_p = sys.argv[1:4]
WAV_OFFSET = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0627
QUIET_DB = -38.0          # di bawah ini = jeda
GAP_MAX = 1.4             # jeda dalaman lebih panjang daripada ini dipendekkan
GAP_KEEP = 0.35           # baki jeda di setiap sisi selepas dipendekkan
DIGI_DB = -70.0           # senyap digital (talian terputus)

segs_w = json.load(open(words_p, encoding="utf-8"))
WORDS = [w for s in segs_w for w in s["words"]]

w = wave.open(wav_p)
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
HOP = w.getframerate() // 100
n = len(x) // HOP
DB = 20 * np.log10(np.sqrt(np.mean(x[:n * HOP].reshape(n, HOP) ** 2, axis=1) + 1e-12) + 1e-9)
DBS = np.convolve(DB, np.ones(3) / 3, mode="same")


def ix(t):
    return int(round((t - WAV_OFFSET) * 100))


def tt(i):
    return i / 100 + WAV_OFFSET


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


# --------------------------------------------------------------------------- sempadan
def quiet_runs(lo_t, hi_t, min_len=0.04):
    """Larian senyap (< QUIET_DB) yang menyentuh [lo_t, hi_t]; sempadan dipanjangkan melepasi tetingkap."""
    lo, hi = ix(lo_t), ix(hi_t)
    q = DBS[lo:hi] < QUIET_DB
    runs, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]:
                j += 1
            if j - i >= min_len * 100:
                a, b = lo + i, lo + j
                while a > 0 and DBS[a - 1] < QUIET_DB:
                    a -= 1
                while b < len(DBS) and DBS[b] < QUIET_DB:
                    b += 1
                runs.append((tt(a), tt(b)))
            i = j
        else:
            i += 1
    return runs


def dist(t, r):
    return 0.0 if r[0] <= t <= r[1] else min(abs(t - r[0]), abs(t - r[1]))


def snap_in(t):
    """Titik masuk: hujung larian senyap terdekat dengan t, tolak 0.05s (tidak memotong serangan suku kata)."""
    runs = quiet_runs(t - 0.6, t + 0.4)
    if runs:
        r = min(runs, key=lambda r: dist(t, r))
        return round(r[1] - 0.05, 3), None
    lo, hi = ix(t - 0.3), ix(t + 0.1)
    return round(tt(lo + int(np.argmin(DBS[lo:hi]))), 3), None


def snap_out(t):
    """Titik keluar: permulaan larian senyap terdekat dengan t, tambah 0.08s (biar ekor suara)."""
    runs = quiet_runs(t - 0.4, t + 0.6)
    if runs:
        r = min(runs, key=lambda r: dist(t, r))
        return round(min(r[0] + 0.08, r[1]), 3), None
    lo, hi = ix(t - 0.1), ix(t + 0.3)
    return round(tt(lo + int(np.argmin(DBS[lo:hi]))), 3), None


def extend_quiet(t, direction, max_ext):
    """Gerakkan t (+1 ke hadapan / -1 ke belakang) selagi masih senyap, maks max_ext s."""
    i, steps = ix(t), 0
    while steps < max_ext * 100:
        j = i + direction
        if not (0 <= j < len(DBS)) or DBS[j] >= QUIET_DB:
            break
        i, steps = j, steps + 1
    return round(tt(i), 3)


def inner_gaps(a, b):
    """Selang jeda panjang / senyap digital dalam [a, b] yang patut dibuang."""
    lo, hi = ix(a), ix(b)
    seg = DBS[lo:hi]
    cuts, i = [], 0
    while i < len(seg):
        if seg[i] < QUIET_DB:
            j = i
            while j < len(seg) and seg[j] < QUIET_DB:
                j += 1
            ga, gb = tt(lo + i), tt(lo + j)
            digital = np.mean(DB[lo + i:lo + j] < DIGI_DB) > 0.5
            if digital and gb - ga >= 1.0:
                cuts.append((ga + 0.10, gb - 0.10))
            elif gb - ga >= GAP_MAX:
                cuts.append((ga + GAP_KEEP, gb - GAP_KEEP))
            i = j
        else:
            i += 1
    return cuts


def find_phrase(phrase, near, span=90):
    """(mula perkataan pertama, tamat perkataan terakhir) bagi frasa berhampiran `near`.
    Padanan pada aliran huruf ternormal (tahan pecahan Whisper seperti 'aset' + '-aset')."""
    cand = [i for i, wd in enumerate(WORDS) if abs(wd[0] - near) <= span]
    stream, owner = "", []
    for i in cand:
        t = norm(WORDS[i][2])
        stream += t
        owner += [i] * len(t)
    p = norm(phrase)
    head, tail = p[:14], p[-14:]
    best = None
    for m in re.finditer(re.escape(head), stream):
        e = stream.find(tail, m.start() + len(p) - 30, m.start() + int(len(p) * 1.25) + 14)
        if e < 0:
            continue
        i0, i1 = owner[m.start()], owner[e + len(tail) - 1]
        d = abs(WORDS[i0][0] - near)
        if best is None or d < best[0]:
            best = (d, WORDS[i0][0], WORDS[i1][1])
    if best is None:
        raise SystemExit(f"frasa tidak dijumpai: {phrase!r} @ {near}")
    return round(best[1], 3), round(best[2], 3)


# --------------------------------------------------------------------------- suntingan
# (mula, tamat, penutur) — masa anggaran; dilekatkan pada sempadan perkataan
RANGES = [
    (2.70, 110.94, "haizir"),      # Haizir baca berita (mula pada "ada kenyataan...")
    (293.22, 297.72, "haizir", {"in_exact": 293.22, "fade_in": 0.06}),   # "Selamat datang ..." (tiada jeda sebelum)
    (307.44, 334.96, "haizir"),    # soalan 1
    (334.96, 343.38, "azis"),      # salam + terima kasih (buang semakan suara)
    (350.12, 457.56, "azis"),
    (458.66, 528.50, "haizir"),    # soalan 2: status ESSCOM
    (529.24, 568.28, "azis"),      # (talian terputus-putus: senyap digital dibuang)
    (666.24, 806.06, "azis", {"in_exact": 666.24, "fade_in": 0.06}),     # "Jadi ini menampakkan ..." (talian pulih)
    (811.36, 845.42, "haizir"),    # soalan 3: perlu bimbang?
    (845.42, 933.14, "azis"),
    (935.30, 978.46, "haizir"),    # soalan 4: nota diplomatik
    (978.46, 1063.22, "azis"),
    (1064.70, 1134.08, "haizir"),  # soalan 5: hubungan kekeluargaan / sempadan
    (1134.08, 1346.69, "azis"),
    (1351.91, 1384.05, "azis"),
    (1384.05, 1452.09, "haizir"),  # soalan 6: 13 tahun ESSCOM/ESSZONE
    (1453.49, 1565.36, "azis"),
    (1572.00, 1655.20, "azis"),    # (buang ulangan 'front base' + gangguan susun atur)
    (1657.28, 1705.50, "haizir"),  # soalan 7: kerajaan tidak serius?
    (1705.50, 1786.12, "azis"),
    (1786.82, 1854.20, "haizir"),  # soalan 8: ancaman masih wujud?
    (1854.20, 2083.61, "azis"),
    (2085.33, 2198.57, "haizir"),  # soalan 9: pesanan akhir / integriti
    (2198.73, 2371.69, "azis"),
    (2372.53, 2389.83, "haizir"),  # penutup
    (2389.83, 2395.33, "azis", {"out_exact": 2395.33, "fade_out": 0.08}),  # "... Assalamualaikum" (sebelum arahan luar siaran)
]
V_FROM = {666.24: 668.75}          # video sah hanya selepas skrin penuh UI tamat (668.7)
V_UNTIL = {1565.36: 1565.15}       # tahan bingkai terakhir sebelum gangguan susun atur (1565.2)
MERGE_GAP = 1.5                    # jurang antara julat < ini dikekalkan (jeda semula jadi, tiada potongan)
LAYOUT_SPLIT_AT = 289.8

pieces = []
for rg in RANGES:
    a0, b0, who = rg[:3]
    opts = rg[3] if len(rg) > 3 else {}
    a = opts.get("in_exact") or snap_in(a0)[0]
    b = opts.get("out_exact") or snap_out(b0)[0]
    n_before = len(pieces)
    # pecah pada jeda panjang / senyap digital
    cur, first = a, True
    for ga, gb in inner_gaps(a, b):
        if ga - cur >= 0.25:
            pieces.append({"in": cur, "out": round(ga, 3), "who": who, "inner": not first})
            first = False
        cur = round(gb, 3)
    if b - cur >= 0.25:
        pieces.append({"in": cur, "out": b, "who": who, "inner": not first})
    if "fade_in" in opts:
        pieces[n_before]["fade_in"] = opts["fade_in"]
        pieces[n_before]["exact_in"] = True
    if "fade_out" in opts:
        pieces[-1]["fade_out"] = opts["fade_out"]
        pieces[-1]["exact_out"] = True

# gabung kepingan bersebelahan (jurang kecil = jeda semula jadi) supaya tiada potongan palsu
merged = []
for p in pieces:
    gap = p["in"] - merged[-1]["out"] if merged else 99
    digital_gap = merged and gap > 0 and np.mean(DB[ix(merged[-1]["out"]):ix(p["in"])] < DIGI_DB) > 0.5
    if merged and gap < MERGE_GAP and not digital_gap and not p.get("inner"):
        if p["who"] != merged[-1].get("last_who", merged[-1]["who"]):
            merged[-1].setdefault("turns", []).append((p["in"], p["who"]))
            merged[-1]["last_who"] = p["who"]
        merged[-1]["out"] = p["out"]
    else:
        merged.append(dict(p))
pieces = merged

# jeda pertukaran penutur pada potongan: ~0.45s (bukan 0.15s) supaya tidak kedengaran bertindih
for i in range(1, len(pieces)):
    a_, b_ = pieces[i - 1], pieces[i]
    if b_["in"] - a_["out"] > 0.06 and a_["who"] != b_["who"]:
        if not a_.get("exact_out"):
            a_["out"] = extend_quiet(a_["out"], +1, 0.22)
        if not b_.get("exact_in"):
            b_["in"] = extend_quiet(b_["in"], -1, 0.18)

# pastikan tiada pertindihan sumber (in > out sebelumnya)
for i in range(1, len(pieces)):
    if pieces[i]["in"] < pieces[i - 1]["out"]:
        mid = round((pieces[i]["in"] + pieces[i - 1]["out"]) / 2, 3)
        pieces[i - 1]["out"] = mid
        pieces[i]["in"] = mid

# zum berselang-seli pada potongan lompat (menutup 'jump cut'), tetapi tidak untuk kepingan pendek
ZA, ZB = [1.0, 1.02], [1.07, 1.09]
segments, z_state = [], 0
for i, p in enumerate(pieces):
    lay = "studio" if p["in"] < LAYOUT_SPLIT_AT else "split"
    if i and lay == segments[-1]["layout"]:
        prev = pieces[i - 1]
        jump = abs(p["in"] - prev["out"]) > 0.06
        if jump and p["out"] - p["in"] >= 4.0 and prev["out"] - prev["in"] >= 4.0:
            z_state ^= 1
    seg = {"id": f"S{i + 1:03d}", "type": "sot", "layout": lay, "in": p["in"], "out": p["out"],
           "zoom": ZB if z_state else ZA}
    for k in ("fade_in", "fade_out"):
        if k in p:
            seg[k] = p[k]
    for k, v in V_FROM.items():
        if abs(p["in"] - k) < 0.6:
            seg["v_from"] = v
    for k, v in V_UNTIL.items():
        if abs(p["out"] - k) < 0.6:
            seg["v_until"] = v
    segments.append(seg)

# --------------------------------------------------------------------------- giliran penutur
events = []
last_who = None
for p in pieces:
    if p["who"] != last_who:
        events.append({"type": "turn", "src": round(p["in"] + 0.02, 3), "who": p["who"]})
        last_who = p["who"]
    for t, wh in p.get("turns", []):
        events.append({"type": "turn", "src": round(t + 0.02, 3), "who": wh})
        last_who = wh
# ucapan penutup ("Terima kasih ... Assalamualaikum") — penutur tidak pasti: tiada jalur nama
events.append({"type": "turn", "src": 2393.15, "who": "-"})

# --------------------------------------------------------------------------- tajuk bab
HEADLINES = {
    "H1": ("INSIDEN LAHAD DATU", "7 WARGA FILIPINA *BERSENJATA* DITAHAN DI PERAIRAN LAHAD DATU"),
    "H2": ("INSIDEN LAHAD DATU", "IDENTITI, MOTIF 7 WARGA FILIPINA *PERLU DISIASAT* – MOHD AZIS"),
    "H3": ("INSIDEN LAHAD DATU", "PANTAI TIMUR SABAH *MASIH ADA PERINTAH BERKURUNG* – MOHD AZIS"),
    "H3b": ("INSIDEN LAHAD DATU", "WISMA PUTRA PERLU *MINTA PENJELASAN TEGAS* – MOHD AZIS"),
    "H4": ("INSIDEN LAHAD DATU", "ESSCOM: KEADAAN *TERKAWAL*, RAKYAT *TIDAK PERLU PANIK*"),
    "H5": ("INSIDEN LAHAD DATU", "NOTA BANTAHAN PERLU DIHANTAR *JIKA DISAHKAN* – MOHD AZIS"),
    "H6": ("INSIDEN LAHAD DATU", "PANTAI TIMUR SABAH *KURANG PERALATAN PEMANTAUAN* – MOHD AZIS"),
    "H6b": ("INSIDEN LAHAD DATU", "ISU TUNTUTAN *MUNCUL SETIAP KALI* HAMPIR PILIHAN RAYA – MOHD AZIS"),
    "H7": ("INSIDEN LAHAD DATU", "ESSCOM PERNAH *KEKURANGAN MINYAK* UNTUK RONDAAN – MOHD AZIS"),
    "H7b": ("INSIDEN LAHAD DATU", "LETAK *KAPAL PERANG* DI PANTAI TIMUR SABAH – MOHD AZIS"),
    "H8": ("INSIDEN LAHAD DATU", "MAJORITI RAKYAT SABAH ANGGAP KERAJAAN PERSEKUTUAN *TIDAK SERIUS*"),
    "H9": ("INSIDEN LAHAD DATU", "ANCAMAN RENTAS SEMPADAN *MASIH WUJUD* DI PANTAI TIMUR SABAH"),
    "H9b": ("INSIDEN LAHAD DATU", "INSIDEN BOLEH *JEJAS PELANCONGAN* SABAH – MOHD AZIS"),
    "H10": ("INSIDEN LAHAD DATU", "ISU INTEGRITI *JEJAS KEPERCAYAAN* RAKYAT – MOHD AZIS"),
    "H10b": ("INSIDEN LAHAD DATU", "BUKTIKAN DENGAN *TINDAKAN*, BUKAN KATA-KATA – MOHD AZIS"),
}
# (id, frasa permulaan bab, masa anggaran)
CHAPTERS = [
    ("H1", "ada kenyataan daripada", 2.7),
    ("H2", "Selamat datuk Aziz", 293.3),
    ("H3", "Baik Datuk, ok, motif", 458.7),
    ("H3b", "maka saya berharap kerajaan", 757.1),
    ("H4", "Dato, adakah kita perlu", 811.4),
    ("H5", "Baik, Datuk. Datuk, tadi", 935.3),
    ("H6", "Baik, Datuk, kita pun", 1064.7),
    ("H6b", "tuntutan negara Filipina terhadap", 1336.2),
    ("H7", "Ok Dato, ia membawa", 1384.1),
    ("H7b", "Bayangkan negara Amerika Syarikat", 1544.7),
    ("H8", "Dato' adakah Dato' merasakan", 1657.3),
    ("H9", "Maksudnya tidak cukup Datuk", 1786.8),
    ("H9b", "dan again semalam berlaku", 2021.2),
    ("H10", "Baik Datuk, saya rasa", 2085.3),
    ("H10b", "jadi harapan saya lah khususnya", 2303.0),
]


def first_word_time(phrase, near):
    toks = [norm(t) for t in phrase.split() if norm(t)]
    for i, wd in enumerate(WORDS):
        if abs(wd[0] - near) < 3 and norm(wd[2]) == toks[0] and norm(WORDS[i + 1][2]) == toks[1]:
            return wd[0]
    raise SystemExit(f"bab tidak dijumpai: {phrase!r}")


def kept(t):
    return any(s["in"] - 1e-6 <= t < s["out"] for s in segments)


def nearest_kept(t):
    if kept(t):
        return t
    nxt = [s["in"] for s in segments if s["in"] >= t]
    return round(min(nxt) + 0.02, 3)


def kept_end(t):
    """Masa tamat yang jatuh dalam kepingan disimpan (jika t dalam potongan: hujung kepingan sebelumnya)."""
    if kept(t):
        return t
    prv = [s["out"] for s in segments if s["out"] <= t]
    return round(max(prv) - 0.02, 3)


for hid, ph, near in CHAPTERS:
    t = nearest_kept(max(first_word_time(ph, near) - 0.05, 0))
    events.append({"type": "headline", "src": round(t, 3), "id": hid})

# --------------------------------------------------------------------------- petikan verbatim
# (teks dipapar, frasa carian pertama..akhir dalam transkrip, masa anggaran)
QUOTES = [
    ("Insiden ini tidak boleh kita pandang ringan.", "insiden ini tidak boleh kita pandang ringan", 366),
    ("Siapakah mereka ini dan apakah tujuan sebenar mereka memasuki perairan negara kita?",
     "siapakah mereka ini dan apakah tujuan sebenar mereka memasuki perairan negara kita", 391),
    ("Wisma Putra perlu menulis surat kepada negara jiran kita … untuk minta penjelasan yang tegas.",
     "Wisma Putra perlu menulis surat kepada negara jiran kita ataupun kepada kedutaan negara Filipina di Malaysia ini untuk minta penjelasan yang tegas", 795),
    ("Negara kita perlu mengeluarkan satu nota bantahan ataupun nota penjelasan.",
     "negara kita perlu mengeluarkan satu nota bantahan ataupun nota penjelasan", 1052),
    ("Pantai Timur ini kurangnya peralatan pemantauan.", "Pantai Timur ini kurangnya peralatan pementauan", 1230),
    ("Kenapa tidak meletakkan aset-aset utama ini di kawasan Pantai Timur Sabah?",
     "Kenapa tidak meletakkan aset-aset utama ini di kawasan Pantai Timur Sabah", 1605),
    ("Bila bot ada, enjin ada, minyak pula tiada.", "Bila bot ada, enjin ada, minyak pula tiada", 1647),
    ("Majoriti rakyat Sabah akan melihat bahawa kerajaan persekutuan tidak serius.",
     "majoriti rakyat Sabah akan melihat bahwa kerajaan persekutuan tidak serius", 1723),
    ("Kes yang berlaku semalam juga adalah satu bukti yang nyata bahawa ancaman itu masih wujud.",
     "kes yang berlaku semalam juga adalah satu bukti yang nyata bahawa ancaman itu masih wujud", 1885),
    ("Seolah-olah kejadian seumpama ini sudah menjadi tajuk wajib every time ada pilihan raya.",
     "Seolah-olah kejadian seumpama ini sudah menjadi tajuk wajib Every time ada pilihan raya", 1923),
    ("Saya yakin dan percaya industri pelancongan akan terjejas.",
     "saya yakin dan percaya industri pelancongan akan terjejas", 2025),
    ("Apabila kita menyentuh tentang Sabah, kita sebenarnya sayang kepada Malaysia.",
     "apabila kita menyentuh tentang Sabah kita sebenarnya sayang kepada Malaysia", 2341),
    ("Bukan hanya dilaungkan dengan kata-kata, tetapi dibuktikan dengan tindakan.",
     "bukan hanya dilawangkan dengan kata-kata tetapi dibuktikan dengan tindakan", 2347),
]
for text, phrase, near in QUOTES:
    a, b = find_phrase(phrase, near)
    if not bn.quote_fits(text):
        raise SystemExit(f"petikan > 2 baris: {text!r}")
    events.append({"type": "quote", "src": nearest_kept(round(a - 0.10, 3)), "end": kept_end(round(b + 0.45, 3)),
                   "text": text, "who": "azis"})

# --------------------------------------------------------------------------- banner fakta
BANNERS = [
    (539.0, 668.9, "NOTA", "Gangguan talian semasa siaran langsung", 104),
    # menutup kawasan atas tetingkap semasa kad notifikasi besar (868.8-870.8) + fakta berkaitan
    (867.6, 872.6, "POLIS SABAH", "Situasi terkawal, orang ramai jangan bimbang – Pesuruhjaya Polis Sabah", 140),
    (1491.9, 1500.2, "MENURUT AZIS", "Kerajaan negeri Sabah pernah salurkan RM1 juta untuk minyak rondaan ESSCOM", 104),
]
for a, b, lab, txt, h in BANNERS:
    events.append({"type": "banner", "src": nearest_kept(a), "end": kept_end(b), "label": lab, "text": txt, "h": h})

events.sort(key=lambda e: e["src"])

# --------------------------------------------------------------------------- pembuka + kad tajuk + penutup
hk_a, _ = snap_in(388.2)            # "persoalan utama ialah ..." (onset sebenar ~388.29)
hk_b, _ = snap_out(396.1)           # "... perairan negara kita"
hook = {"id": "HOOK", "type": "sot", "layout": "split", "in": hk_a, "out": hk_b, "nomap": True,
        "focus": 1, "zoom": [1.06, 1.14], "zoom_tile": 1, "strap": "azis", "headline": "H2", "bed_db": -17,
        "subs_words": True}
intro = {"id": "INTRO", "type": "vo", "layout": "studio", "src": 40.0, "zoom": [1.04, 1.1],
         "blur_tiles": 7, "dim": 0.5, "headline": None, "whoosh": True, "hit": True, "dur_novo": 5.5, "min_dur": 5.5,
         "captions_only_with_vo": True,
         "text": ("Tujuh warga Filipina bersenjata ditahan anggota tentera di pesisir Tanjung Batu, Lahad Datu. "
                  "Bekas Timbalan Menteri Dalam Negeri, Datuk Mohd Azis Jamman, menggesa identiti dan motif "
                  "mereka disiasat, serta memberi amaran insiden ini boleh menjejaskan pelancongan di pantai "
                  "timur Sabah. Berikut perbincangan penuh bersama beliau dalam program Sinar Hari Ini, "
                  "Apa Cerita Lahad Datu."),
         "tts": ("Tujuh warga Filipina bersenjata ditahan anggota tentera di pesisir Tanjung Batu, Lahad Datu. "
                 "Bekas Timbalan Menteri Dalam Negeri, Datuk Mohd Azis Jamman, menggesa identiti dan motif "
                 "mereka disiasat, serta memberi amaran insiden ini boleh menjejaskan pelancongan di pantai "
                 "timur Sabah. Berikut perbincangan penuh bersama beliau dalam program Sinar Hari Ini, "
                 "Apa Cerita Lahad Datu."),
         "graphics": [{"type": "title", "at": 0.15, "y": 640, "kicker": "SINAR HARI INI",
                       "title": "APA CERITA *LAHAD DATU*",
                       "sub": "Bersama Datuk Mohd Azis Jamman, bekas Timbalan Menteri Dalam Negeri",
                       "sub2": "Hos: Haizir Othman"}]}
end = {"id": "END", "type": "end", "layout": "split", "src": segments[-1]["out"] + 0.1, "dur": 4.0,
       "bed_db": -4}
segments[0]["whoosh"] = False

# sari kata pembuka (verbatim, ikut cap masa perkataan)
hw = [wd for wd in WORDS if hk_a - 0.05 <= wd[0] < hk_b]
cut = next(i for i, wd in enumerate(hw) if norm(wd[2]) == "dan" and i > 2)
hook["subs"] = [[0.0, round(hw[cut][0] - hk_a, 2), "Persoalan utama ialah siapakah mereka ini,"],
                [round(hw[cut][0] - hk_a, 2), round(hk_b - hk_a, 2),
                 "dan apakah tujuan sebenar mereka memasuki perairan negara kita?"]]
del hook["subs_words"]

tl = {
    "_nota": ("Versi PENUH: suara asal Haizir Othman (hos) & Datuk Mohd Azis Jamman. Dijana oleh gen_timeline_penuh.py "
              "daripada transkrip perkataan; masa = saat video sumber. Bahagian Riduan bercakap, semakan suara, "
              "on-kamera, senyap/talian terputus & sembang luar siaran dibuang."),
    "style": {"brand": "BERITA SEMASA", "tag": "WAWANCARA", "date": "10 DIS 2026",
              "credit": "Sumber video: TikTok LIVE Sinar Harian, 9 Dis 2026",
              "ticker_label": "TERKINI", "ticker_speed": 110,
              "title": "Apa Cerita Lahad Datu – Datuk Mohd Azis Jamman (penuh)",
              "flash_on_headline": False, "flash_on_cut": False},
    "layout": json.load(open(f"{REPO}/timeline_lahad_datu.json", encoding="utf-8"))["layout"],
    "headlines": {k: {"kicker": a, "title": b} for k, (a, b) in HEADLINES.items()},
    "straps": {"azis": {"name": "DATUK MOHD AZIS JAMMAN", "title": "Bekas Timbalan Menteri Dalam Negeri"}},
    "people": {
        "haizir": {"name": "HAIZIR OTHMAN", "title": "Hos, Sinar Hari Ini", "tile": 0, "short": "HAIZIR OTHMAN"},
        "azis": {"name": "DATUK MOHD AZIS JAMMAN", "title": "Bekas Timbalan Menteri Dalam Negeri", "tile": 1,
                 "short": "MOHD AZIS JAMMAN"},
    },
    "ticker": [
        "7 warga Filipina bersenjata ditahan di pesisir Tanjung Batu, Lahad Datu, Selasa lalu",
        "2 berpakaian menyerupai seragam polis Filipina, 5 berpakaian biasa – Menteri Pertahanan",
        "Rampasan: M16, Galil ACE, M4 dengan pelancar grenad, 3 pistol, 3 ves kalis peluru & sebilah parang",
        "Kesemua 7 individu diserahkan kepada polis untuk siasatan lanjut",
        "Pesuruhjaya Polis Sabah: Situasi terkawal, orang ramai jangan bimbang",
        "Kerajaan belum putuskan penghantaran nota diplomatik kepada Filipina – Fahmi Fadzil",
    ],
    "endcard": {"cta": "", "lines": ["Sumber: Sinar Hari Ini 'Apa Cerita Lahad Datu',",
                                     "siaran langsung TikTok Sinar Harian, 9 Dis 2026"]},
    "audio": {"sot_gain_db": -3.0, "hit_at": None, "bed_vo_slot_db": -6, "bed_under_vo_db": -10, "bed_under_sot_db": -60,
              "bed_end_db": -4, "hit_db": -14, "whoosh_db": -21, "whoosh_on_headline": False,
              "normalize_turns": False, "dia_filter": "acompressor=threshold=-22dB:ratio=2.2:attack=12:release=220:makeup=1.5"},
    "segments": [hook, intro] + segments + [end],
    "events": events,
}
json.dump(tl, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# --------------------------------------------------------------------------- laporan semakan
tot = sum(s["out"] - s["in"] for s in segments)
print(f"{len(segments)} kepingan SOT, jumlah {tot / 60:.1f} min (+ pembuka {hk_b - hk_a:.1f}s, kad tajuk, penutup)")


def ctx(t, before=True, n=4):
    if before:
        ws = [wd[2] for wd in WORDS if wd[1] <= t + 0.05][-n:]
    else:
        ws = [wd[2] for wd in WORDS if wd[0] >= t - 0.05][:n]
    return " ".join(ws)


for i in range(1, len(segments)):
    a, b = segments[i - 1], segments[i]
    if abs(b["in"] - a["out"]) > 0.06:
        print(f"  potong {a['out']:8.2f} -> {b['in']:8.2f} ({b['in'] - a['out']:6.1f}s)  …{ctx(a['out'])} | {ctx(b['in'], False)}…")
print(f"{sum(1 for e in events if e['type'] == 'turn')} giliran, {len(QUOTES)} petikan, {len(CHAPTERS)} bab")
