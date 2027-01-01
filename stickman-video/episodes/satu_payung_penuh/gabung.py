"""Makes one film out of the five parts b1 ... b5.

    PY=$HOME/.cache/stickman/render/bin/python
    $PY gabung.py lukis b1 b2 ... [--jobs 4]      draw and encode the parts in pieces of about 14 s (a piece is drawn again when words or lengths have changed; delete it after a
                                                  change of shots.py or of a transition)
                                                  [--sampai 90]: only what lies before second 90 of the part
    taskset -c 3 $PY gabung.py ikut               the same while the voices are still being recorded (taskset -c 0-2 bash suara.sh): always what has its final words by now. Each has
                                                  its own processors, or every take needs several times as long; takes that have to be the ones of the old film want all four
    $PY gabung.py tepi                            the seams where two parts dissolve into each other
    $PY gabung.py bunyi                           one sound for the whole film, from the stems of  studio mix bN
    $PY gabung.py sambung                         everything together -> output/satu-payung-penuh.mp4
    $PY gabung.py semak                           the file check of the studio, with the limits of a long film
    $PY gabung.py dengar                          can every line be understood in the finished film?
    $PY gabung.py skrip                           the page for the archive (HTML, Google Drive makes a Google Doc of it)

One process can only hold one episode, so the drawing starts itself again for every piece."""
import json
import os
import subprocess as sp
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".claude", "skills", "stickman-video", "engine"))
WORK, OUT = os.path.join(HERE, "work"), os.path.join(HERE, "output", "satu-payung-penuh.mp4")
PARTS = ["b1", "b2", "b3", "b4", "b5"]
LARUT = {"b3": 21, "b5": 21}                                               # so many pictures the part shares with the one before it (a dissolve of .7 s); the others follow by a cut
FPS, SR = 30, 48000
COLOUR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
X264 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "29.5", "-aq-mode", "3",
        "-maxrate", "2500k", "-bufsize", "5M", "-profile:v", "high", "-level", "4.1", "-g", "90", "-video_track_timescale", "15360", *COLOUR]
RAW = ["-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1080x1920", "-r", str(FPS), "-i", "-"]


def env(part):
    return dict(os.environ, EPISODE=os.path.join(HERE, part), OMP_NUM_THREADS="1")


def enjin():
    for p in (os.path.join(ENGINE, "audio"), ENGINE):
        sys.path.insert(0, p)
    import episode                                                         # noqa: F401
    import timeline
    return timeline.Timeline()


# Lines the accent check calls Indonesian and that stay as they are: hardly one of their words sounds different in Kuala Lumpur ("Ayah... jangan pergi..."), and the check leans on such words. a08 ("kenape kite") and both n15 ("diye") already have them.
TERIMA = dict(b1=["n15", "a01"], b2=["b07", "a05"], b3=["a02", "i01", "a03", "a05", "n14", "i06", "a08", "n18"], b4=["i07", "n15", "r01", "a05"])


def tanda(T):
    """A fingerprint of every shot: where it lies and when each of its words is spoken. A piece that was drawn with other words is found by it."""
    from hashlib import sha1
    words = {k: [(w[0], round(w[1], 2), round(w[2], 2)) for w in L.words] for k, L in T.lines.items()}
    return [(round(s.t0 * FPS), round((s.t0 + s.d) * FPS), sha1(json.dumps([s.name, round(s.t0, 2), round(s.d, 2), words.get(s.lid)]).encode()).hexdigest()[:10]) for s in T.shots]


def dalam(tanda_, a, b):
    return [h for x, y, h in tanda_ if x < b and y > a]


# ------------------------------------------------------------------ inside one part (own process)
def _jadual():
    """What the others have to know about this part."""
    T = enjin()
    from timeline import VOICE
    me = os.path.basename(os.environ["EPISODE"])
    ms = {k: json.load(open(os.path.join(VOICE, k + ".json"))).get("ms", 1) for k, L in T.lines.items() if not L.guess}
    open_ = [s.t0 for s in T.shots if s.lid and (T.lines[s.lid].guess or ms[s.lid] < .5 and s.lid not in TERIMA.get(me, ()))]
    print(json.dumps(dict(n=round(T.total * FPS), total=T.total, missing=[k for k, L in T.lines.items() if L.guess], sure=min(open_, default=1e9), shots=[(s.name, round(s.t0 * FPS)) for s in T.shots], tanda=tanda(T),
                          lines=[(k, T.at[k], T.at[k] + L.dur, L.text, L.who, L.narr) for k, L in T.lines.items()])))


def _gambar(a, b, sink):
    import skia
    import render
    info = skia.ImageInfo.Make(1080, 1920, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
    s = skia.Surface.MakeRaster(info)
    c = s.getCanvas()
    for q in range(a, b):
        c.save()
        c.clear(0xFF000000)
        render.frame(c, q / FPS)
        c.restore()
        sink.write(s.makeImageSnapshot().tobytes())


def _keping(a, b, out):
    T = enjin()
    tmp = out + ".part.mp4"
    p = sp.Popen(["ffmpeg", "-y", "-v", "error", *RAW, *X264, "-threads", "1", tmp], stdin=sp.PIPE)
    _gambar(a, b, p.stdin)
    p.stdin.close()
    if p.wait():
        sys.exit("encoding failed")
    json.dump(dalam(tanda(T), a, b), open(out[:-4] + ".json", "w"))
    os.replace(tmp, out)


# ------------------------------------------------------------------ the whole film
def jadual(part, known={}):
    if part not in known:
        known[part] = json.loads(sp.run([sys.executable, __file__, "_jadual"], env=env(part), stdout=sp.PIPE, stderr=sp.DEVNULL, check=True).stdout.splitlines()[-1])
    return known[part]


def keping(part):
    """[(first picture, end, file)] of the pieces of a part, cut where shots change; what belongs to a dissolve is left out."""
    J = jadual(part)
    i = PARTS.index(part)
    a, z = LARUT.get(part, 0), J["n"] - (LARUT.get(PARTS[i + 1], 0) if i < 4 else 0)
    cuts = [a]
    for _, f in J["shots"][1:]:
        if f - cuts[-1] >= 14 * FPS * .75 and z - f > 5 * FPS:
            cuts.append(f)
    return [(p, q, os.path.join(HERE, part, "work", "keping", f"{p:05d}-{q:05d}.mp4")) for p, q in zip(cuts, cuts[1:] + [z])]


def siap(part, a, b, f):
    """Is this piece drawn, and with the recordings of today?"""
    return os.path.exists(f) and os.path.exists(f[:-4] + ".json") and json.load(open(f[:-4] + ".json")) == dalam(jadual(part)["tanda"], a, b)


def lukis(parts, jobs, upto=1e9):
    """upto: only the pieces that end before this second of their part (while later lines are still being recorded)."""
    todo = []
    for p in parts:
        if jadual(p)["missing"] and upto > 1e8:
            sys.exit(f"{p}: no recording yet for {jadual(p)['missing']}")
        os.makedirs(os.path.join(HERE, p, "work", "keping"), exist_ok=True)
        todo += [(p, *k) for k in keping(p) if not siap(p, *k) and k[1] <= upto * FPS]
    print(f"{len(todo)} pieces to draw", flush=True)

    def one(q):
        t = time.time()
        r = sp.run([sys.executable, __file__, "_keping", str(q[1]), str(q[2]), q[3]], env=env(q[0]), stderr=sp.PIPE, text=True)
        err = [x for x in r.stderr.splitlines() if "ontconfig" not in x]
        print(f"  {q[0]} {q[1] / FPS:6.1f}-{q[2] / FPS:6.1f} s  {time.time() - t:4.0f} s" + (f"  FAILED {err[-3:]}" if r.returncode else ""), flush=True)
        return r.returncode
    with ThreadPoolExecutor(jobs) as ex:
        bad = sum(map(bool, ex.map(one, todo)))
    if bad:
        sys.exit(f"{bad} pieces failed")


def ikut(parts=PARTS):
    """Draw every piece as soon as all its lines have their last recording, one after the other, until everything is there."""
    while True:
        left = 0
        for p in parts:
            jadual.__defaults__[0].clear()
            J = jadual(p)
            os.makedirs(os.path.join(HERE, p, "work", "keping"), exist_ok=True)
            todo = [k for k in keping(p) if not siap(p, *k)]
            left += len(todo) + bool(J["missing"]) + (J["sure"] < 1e8)
            now = [k for k in todo if k[1] <= J["sure"] * FPS + .5]
            for a, b, f in now[:2]:                                        # then look again: the next part may have become more urgent
                t = time.time()
                r = sp.run([sys.executable, __file__, "_keping", str(a), str(b), f], env=env(p), stderr=sp.PIPE, text=True)
                print(f"  {p} {a / FPS:6.1f}-{b / FPS:6.1f} s  {time.time() - t:4.0f} s" + ("  FAILED " + r.stderr[-300:] if r.returncode else ""), flush=True)
        if not left:
            print("every piece is drawn", flush=True)
            return
        time.sleep(5)


def tepi():
    """Dissolves between two parts."""
    import numpy as np
    os.makedirs(WORK, exist_ok=True)
    for p, n in LARUT.items():
        q = PARTS[PARTS.index(p) - 1]
        N = jadual(q)["n"]
        run = [sp.Popen([sys.executable, __file__, "_bingkai", str(a), str(a + n)], env=env(x), stdout=sp.PIPE, stderr=sp.DEVNULL) for x, a in ((q, N - n), (p, 0))]
        with ThreadPoolExecutor(2) as ex:
            A, B = [np.frombuffer(r, np.uint8).reshape(n, -1) for r in ex.map(lambda r: r.communicate()[0], run)]
        f = os.path.join(WORK, f"tepi-{p}.mp4")
        e = sp.Popen(["ffmpeg", "-y", "-v", "error", *RAW, *X264, f], stdin=sp.PIPE)
        for i in range(n):
            u = (i + 1) / (n + 1)
            u = u * u * (3 - 2 * u)
            e.stdin.write((A[i] * (1 - u) + B[i] * u + .5).astype(np.uint8).tobytes())
        e.stdin.close()
        if e.wait():
            sys.exit("seam: encoding failed")
        print(f, n, "pictures")


def mula():
    """{part: picture at which it begins in the whole film}, number of pictures."""
    at, x = {}, 0
    for p in PARTS:
        x -= LARUT.get(p, 0)
        at[p] = x
        x += jadual(p)["n"]
    return at, x


def bunyi():
    """Voice, music, place and effects of the five parts on one time line; then the same glue, limiter and loudness as in every film of the series."""
    import numpy as np
    import soundfile as sf
    at, N = mula()
    os.environ["EPISODE"] = os.path.join(HERE, "b5")
    enjin()
    import mix as m
    import sfx as fx
    n = round(N / FPS * SR)
    X = np.zeros((n, 2), np.float32)
    for k, p in enumerate(PARTS):
        o = round(at[p] / FPS * SR)
        L, Z = LARUT.get(p, 0) / FPS, (LARUT.get(PARTS[k + 1], 0) / FPS if k < 4 else 0)
        for bus in ("voice", "music", "ambience", "effects"):
            x, sr = sf.read(os.path.join(HERE, p, "work", "stems", bus + ".wav"), dtype="float32")
            assert sr == SR and abs(len(x) - round(jadual(p)["n"] / FPS * SR)) < SR // FPS, (p, bus, len(x))
            t = np.arange(len(x)) / SR
            T = len(x) / SR
            g = np.ones(len(x), np.float32)
            if k and bus != "voice":                                       # comes in: with the dissolve, or quickly after a cut
                w = L or {"b2": .30, "b4": .22}[p]
                g *= np.sin(np.clip(t / w, 0, 1) * np.pi / 2) if bus != "effects" else np.clip(t / .006, 0, 1)
            if k < 4 and bus != "voice":                                   # goes out
                if Z or p == "b1":
                    g *= np.cos(np.clip((t - T + (Z or .55)) / (Z or .55), 0, 1) * np.pi / 2)
                elif bus == "effects":
                    g *= np.clip((T - t) / .03, 0, 1)
            x = x * g[:, None]
            X[o:o + len(x)] += x[:n - o]
            if p == "b3" and bus == "ambience":                            # the rain on the road goes on over the cut: its last moment, turned round, under the beginning of part 4
                w = int(.22 * SR)
                X[o + len(x):o + len(x) + w] += x[::-1][:w] * np.cos(np.arange(w) / w * np.pi / 2)[:, None].astype(np.float32)
    mix = fx.hp(X, 28)
    del X
    e = 20 * np.log10(m.follow(mix, .015, .18) + 1e-6)
    mix *= m.db(m.up(-np.maximum(0, e + 17) * .30, n))[:, None]
    mix *= np.interp(np.arange(n) / SR, (0, .01, n / SR - .9, n / SR - .03, n / SR), (0, 1, 1, 0, 0))[:, None]
    out, red, gain = m.limiter(mix)
    os.makedirs(WORK, exist_ok=True)
    sf.write(os.path.join(WORK, "mix.wav"), out, SR, subtype="PCM_24")
    print(f"master {m.lufs(out):.2f} LUFS, gain {gain:.1f} dB, deepest limiting {20 * np.log10(red.min()):.1f} dB, {n / SR:.2f} s")
    for p in PARTS:
        i = round(at[p] / FPS * SR)
        print(f"  {p} starts at {at[p] / FPS:7.2f} s   {m.lufs(out[i:i + round(jadual(p)['n'] / FPS * SR)]):.1f} LUFS")


def sambung():
    files = []
    for p in PARTS:
        files += [os.path.join(WORK, f"tepi-{p}.mp4")] if p in LARUT else []
        files += [k[2] for k in keping(p)]
    lost = [f for f in files if not os.path.exists(f)]
    if lost:
        sys.exit(f"missing: {lost}")
    old = [f for p in PARTS for a, b, f in keping(p) if not siap(p, a, b, f)]
    if old:
        sys.exit(f"drawn with other recordings (delete them and draw again): {old}")
    with open(os.path.join(WORK, "senarai.txt"), "w") as f:
        f.writelines(f"file '{x}'\n" for x in files)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sp.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "senarai.txt"), "-i", os.path.join(WORK, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-map_metadata", "-1", "-movflags", "+faststart", OUT], check=True)
    at, N = mula()
    q = sp.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", OUT], capture_output=True, text=True).stdout.split()
    t = sorted(float(x.strip(",")) for x in q if x.strip(","))
    gaps = [(round(a, 3), round(b - a, 4)) for a, b in zip(t, t[1:]) if abs(b - a - 1 / FPS) > .002]
    print(f"{OUT}: {os.path.getsize(OUT) / 1e6:.1f} MB, {len(t)} pictures (should be {N}), first at {t[0]:.3f} s, uneven steps: {gaps or 'none'}")


def semak():
    sys.path.insert(0, ENGINE)
    import check
    at, N = mula()
    return check.check(OUT, os.path.join(WORK, "mix.wav"), N / FPS + 1, 400)


def dengar(fail=OUT):
    at, _ = mula()
    spans = [(p + " " + k, a + at[p] / FPS, b + at[p] / FPS, text) for p in PARTS for k, a, b, text, *_ in jadual(p)["lines"]]
    f = os.path.join(WORK, "spans.json")
    json.dump(dict(video=fail, spans=spans), open(f, "w"))
    home = os.path.expanduser(os.environ.get("STICKMAN_HOME", "~/.cache/stickman"))
    run = [sp.Popen([os.path.join(home, "voice", "bin", "python"), "-W", "ignore", os.path.join(ENGINE, "audio", "hear.py"), f, os.path.join(home, "models", "whisper"), str(i), "2"],
                    env=dict(os.environ, OMP_NUM_THREADS="2")) for i in range(2)]
    return not any([r.wait() for r in run])


TAJUK = "Satu Payung (filem penuh)"
BAB = dict(b1="Dua hati yang diuji (episod 1)", b2="Bawah bumbung dia (episod 2)", b3="Selangkah lagi (episod 3)", b4="Gelang yang ditebus (episod 4)", b5="Payung terakhir (episod 5)")
ORANG = dict(isteri="Mira", anak="Shila", suami="Rizal", kaya="Hakim", perempuan="Sofea", bos="Azli", bapa="Pakcik tukang kebun", doktor="Doktor")
CERITA = ("Kelima-lima episod Satu Payung dalam satu filem. Mira hampir tergoda dengan lelaki kaya yang membayar bil hospital anaknya, tetapi dia memilih suaminya, Rizal, yang miskin. Bila Rizal kaya, "
          "dia pula yang tewas, dan Mira diceraikan. Beberapa tahun kemudian Mira berkahwin dengan Azli supaya Shila ada tempat berteduh, tetapi rumah besar itu berkunci dari luar. Azli membakar payung lama "
          "mereka, dan Mira lari membawa Shila. Yang membuka pintu untuknya ialah Sofea, perempuan yang merampas Rizal dulu, kini isteri pertama Azli dengan lebam yang sama. Rizal, yang menjadi buruh semula, "
          "memulangkan gelang kahwin Mira. Dua isteri Azli membuat laporan polis bersama-sama. Azli datang mengamuk, dan Rizal melindungi Shila sampai dia rebah. Mira memaafkannya, tetapi tidak kembali kepadanya. "
          "Azli dihadapkan ke mahkamah, dan Mahkamah Syariah meluluskan fasakh Mira dan Sofea. Di gerai kuih mereka, sebuah kereta hitam berhenti, dan Hakim bertanya: hati Mira milik siapa?")
LAIN = ("Yang berbeza daripada lima episod asal: pembuka, kad tajuk, \"SEBELUM INI\" dan kad penutup episod 2 hingga 5 dibuang; satu kad TAMAT di hujung. Nama Mira, Shila, Rizal dan Azli keluar pada kad kecil. "
        "Gambar isteri pada telefon Azli kini Sofea, dilihat dari belakang. Azli datang \"beberapa tahun kemudian\". Lebam di pipi Mira kekal dari malam dia dipukul sampai hari Azli ditangkap.")
KAPSYEN = [
    "Mira pilih suaminya masa mereka tak ada apa-apa. Bila suaminya ada segalanya, dia pilih orang lain. Kalau anda Mira, bolehkah anda maafkan dia? Kisah penuh Satu Payung, dari mula sampai TAMAT.",
    "Satu payung buruk, satu keluarga, dan semua yang jadi bila orang yang memayungi kita berubah. Siapa yang pernah jadi payung anda masa hidup anda paling susah?",
    "Makan cukup. Rumah besar. Tapi pintunya dikunci dari luar. Pernah tak anda kenal seseorang yang nampak bahagia, tapi sebenarnya terkurung? Kalau anda perlukan bantuan: Talian Kasih 15999, 24 jam."]


def skrip():
    from html import escape as e
    at, N = mula()
    sec = round(N / FPS)
    size = f", saiz {os.path.getsize(OUT) / 1e6:.0f} MB" if os.path.exists(OUT) else ""
    h2, rows = '<h2 style="font-family:Poppins;font-size:14pt">', ""
    for p in PARTS:
        t = at[p] // FPS
        rows += f'<tr style="background-color:#ffe9a8"><td style="width:26%"><b>{t // 60}:{t % 60:02d}</b></td><td><b>{e(BAB[p])}</b></td></tr>'
        rows += "".join(f"<tr><td><b>{e(ORANG[w])}</b>{' (pencerita)' if n else ''}</td><td>{e(x)}</td></tr>" for _, _, _, x, w, n in jadual(p)["lines"])
    page = f"""<html><head><meta charset="utf-8"></head><body style="font-family:Nunito;font-size:11pt;color:#2b2a33">
<h1 style="font-family:Poppins;font-size:22pt">{e(TAJUK)}</h1>
<p>Episod 1 hingga 5 dalam satu filem. Panjang {sec // 60} minit {sec % 60} saat{size}, nisbah 9:16.</p>
{h2}Cerita</h2>
<p>{e(CERITA)}</p>
<p>{e(LAIN)}</p>
<p><b>Watak:</b> Mira (isteri), Shila (anak), Rizal (suami pertama), Azli (suami kedua), Sofea (isteri pertama Azli), anak kecil Sofea, Hakim (lelaki kaya yang pertama), pakcik tukang kebun, doktor<br>
<b>Barang cerita:</b> Payung merah bertampal kuning, lukisan "KITA", gelang kahwin, payung hitam Sofea<br><b>Kad penutup:</b> TAMAT</p>
{h2}Cadangan kapsyen Facebook</h2>
<ol>{''.join(f'<li>{e(c)}</li>' for c in KAPSYEN)}</ol>
{h2}Skrip penuh</h2>
<table border="1" cellpadding="6" style="border-collapse:collapse;border-color:#d9d3c4;width:100%">{rows}</table>
</body></html>"""
    f = OUT[:-4] + "-skrip.html"
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write(page)
    print(f, f"{sec // 60}:{sec % 60:02d}", sum(len(jadual(p)["lines"]) for p in PARTS), "lines")


if __name__ == "__main__":
    what, a = sys.argv[1], sys.argv[2:]
    if what == "_jadual":
        _jadual()
    elif what == "_keping":
        _keping(int(a[0]), int(a[1]), a[2])
    elif what == "_bingkai":
        enjin()
        _gambar(int(a[0]), int(a[1]), sys.stdout.buffer)
    elif what == "lukis":
        jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
        upto = float(a[a.index("--sampai") + 1]) if "--sampai" in a else 1e9
        lukis([x for x in a if x in PARTS] or PARTS, jobs, upto)
    else:
        r = dict(tepi=tepi, bunyi=bunyi, sambung=sambung, semak=semak, dengar=dengar, skrip=skrip, ikut=ikut)[what]()
        sys.exit(1 if r is False else 0)
