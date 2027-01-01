"""The recordings of part 5: those of film 5, and one line cut out of a longer one: "(Nama aku Mira. Semalam ...) Aku ambil... tapi hati aku belum ada jawapan."

    python3 potong.py            (with the engine's Python, after film 5 has its recordings)"""
import json
import os
import shutil
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = os.path.join(HERE, "..", "payung_terakhir", "work", "voice"), os.path.join(HERE, "b5", "work", "voice")
TEXT, CUT = "Aku ambil... tapi hati aku belum ada jawapan.", 4.78             # 4.20 - 4.84 is silence in the approved recording of n03


def main():
    os.makedirs(NEW, exist_ok=True)
    for f in sorted(os.listdir(OLD)):
        if f.endswith((".wav", ".json")):
            shutil.copy2(os.path.join(OLD, f), os.path.join(NEW, f))
    x, sr = sf.read(os.path.join(OLD, "n03.wav"), dtype="float32")
    m = json.load(open(os.path.join(OLD, "n03.json")))
    assert m["seed"] == 102 and abs(len(x) / sr - 8.13) < .02, "another recording of n03: find the silence before the third 'Aku' again"
    i = int(CUT * sr)
    assert abs(x[i - sr // 50:i + sr // 50]).max() < .02 * abs(x).max(), "there is no silence at the cut"
    sf.write(os.path.join(NEW, "n03b.wav"), x[i:], sr, subtype="PCM_24")
    k = next(k for k, w in enumerate(m["words"]) if w[0].startswith("Aku") and w[1] - m["cut"] > 4)
    m.update(text=TEXT, hyp="Aku ambil. Tapi hati aku belum ada jawapan.", words=m["words"][k:], cut=m["cut"] + CUT, dur=len(x[i:]) / sr)
    json.dump(m, open(os.path.join(NEW, "n03b.json"), "w"), ensure_ascii=False, indent=1)
    print("part 5:", len([f for f in os.listdir(NEW) if f.endswith(".wav")]), "recordings;", TEXT, round(len(x[i:]) / sr, 2), "s", [(w[0], round(w[1] - m["cut"], 2)) for w in m["words"]])


if __name__ == "__main__":
    main()
