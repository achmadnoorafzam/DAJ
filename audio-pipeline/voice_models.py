"""Model AI sumber terbuka yang digunakan (semua berjalan pada CPU; audio tidak dihantar ke mana-mana).

  MossFormer2_SE_48K  pembersih suara 48 kHz (ClearerVoice-Studio, Apache-2.0)
                      pemberat: Hugging Face alibabasglab/MossFormer2_SE_48K
  PANNs Cnn14 SED     pengesan bunyi AudioSet setiap 10 ms: ucapan, gumam "hmm", ketawa, batuk,
                      bersin, nyanyian, bisikan ... (MIT) — pemberat: Zenodo rekod 3987831
  Silero VAD          pengesan ucapan (MIT); model dibekalkan dalam pakej pip silero-vad

Semua pemberat dimuat turun dari sumber rasmi pada revisi yang dikunci, disemak SHA-256,
dan dimuat dengan torch.load(weights_only=True) (tiada pelaksanaan kod pickle).
"""
import hashlib
import importlib.util
import os
import sys
import urllib.request
import warnings

import numpy as np
import torch

warnings.filterwarnings("ignore")
SR = 48000
CACHE = os.environ.get("VOICE_MODEL_DIR", os.path.expanduser("~/.cache/voice-isolate"))

MF2_REPO, MF2_REV = "alibabasglab/MossFormer2_SE_48K", "eff8c97925c8bec812af707814b3e5d777fd4503"
MF2_FILE, MF2_SHA256 = "last_best_checkpoint.pt", \
    "03692b9f773bbd6bb43b9c5a41f96b1e28affd66e13796b7bec66ad3d8b227c6"
PANNS_URL = ("https://zenodo.org/records/3987831/files/"
             "Cnn14_DecisionLevelMax_mAP%3D0.385.pth?download=1")
PANNS_FILE = "Cnn14_DecisionLevelMax_mAP=0.385.pth"
PANNS_SHA256 = "dd3b4043a87d4ec13df8082c0fcfee3fb5084151808e47e060987a95eabdd142"

# AudioSet indeks 0-50 = keluarga "suara manusia": ucapan (0-7) + bunyi vokal bukan perkataan (8-50)
VOCAL_LABELS_MS = [
    "Percakapan", "Suara lelaki", "Suara perempuan", "Suara kanak-kanak", "Perbualan",
    "Bercakap seorang", "Celoteh", "Suara sintetik/TV", "Jeritan", "Laungan", "Sorakan",
    "Teriakan", "Laungan", "Kanak-kanak menjerit", "Jeritan nyaring", "Bisikan", "Ketawa",
    "Bayi ketawa", "Ketawa kecil", "Ketawa sinis", "Ketawa besar", "Ketawa kecil", "Menangis",
    "Tangisan bayi", "Merengek", "Mengerang/meraung", "Mengeluh", "Nyanyian", "Koir", "Yodel",
    "Alunan/zikir", "Mantera/zikir", "Nyanyian lelaki", "Nyanyian perempuan",
    "Nyanyian kanak-kanak", "Nyanyian sintetik", "Rap", "Bergumam (hmm/emm)", "Mengerang",
    "Dengusan", "Bersiul", "Bunyi nafas", "Nafas berdesit", "Berdengkur", "Tercungap",
    "Termengah", "Dengusan hidung", "Batuk", "Berdehem", "Bersin", "Sedut hingus",
]
N_VOCAL = len(VOCAL_LABELS_MS)  # 51
N_SPEECH = 8                    # 0..7 = ucapan; 8..50 = vokal bukan perkataan (Humming = 37)
# kelas konteks (bukan suara) untuk catatan laporan: [indeks AudioSet, label]
CONTEXT = [(137, "Muzik"), (524, "TV"), (525, "Radio"), (389, "Telefon"), (81, "Kucing"), (83, "Kucing")]
SED_INDEX = list(range(N_VOCAL)) + [i for i, _ in CONTEXT]


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _verified(path, sha):
    got = _sha256(path)
    if got != sha:
        raise RuntimeError(f"SHA-256 tidak sepadan untuk {path}: {got} (dijangka {sha})")
    return path


def fetch_mf2():
    from huggingface_hub import hf_hub_download
    p = hf_hub_download(MF2_REPO, MF2_FILE, revision=MF2_REV, cache_dir=os.path.join(CACHE, "hf"))
    return _verified(p, MF2_SHA256)


def fetch_panns():
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, PANNS_FILE)
    if not os.path.isfile(p):
        tmp = p + ".part"
        urllib.request.urlretrieve(PANNS_URL, tmp)
        _verified(tmp, PANNS_SHA256)
        os.replace(tmp, p)
    return _verified(p, PANNS_SHA256)


def xfade_chunks(x, fn, chunk, overlap):
    """Proses x berketul-ketul (`chunk` sampel) dengan larut silang linear `overlap` sampel."""
    n = len(x)
    if n <= chunk:
        return fn(x)
    out = np.zeros(n, np.float64)
    wsum = np.zeros(n, np.float64)
    start = 0
    while True:
        end = min(start + chunk, n)
        y = fn(x[start:end]).astype(np.float64)
        w = np.ones(end - start)
        if start > 0:
            w[:overlap] = np.linspace(0, 1, overlap)
        if end < n:
            w[-overlap:] = np.minimum(w[-overlap:], np.linspace(1, 0, overlap))
        out[start:end] += y * w
        wsum[start:end] += w
        if end >= n:
            break
        start += chunk - overlap
    return (out / np.maximum(wsum, 1e-9)).astype(np.float32)


class MossFormer2SE:
    """MossFormer2_SE_48K: topeng spektrum (STFT 40 ms / 8 ms) daripada ciri fbank 60 + delta.

    Diproses dalam tetingkap 19.5 s (satu laluan, keputusan konsisten) dengan larut silang 2.5 s.
    Setiap tetingkap dinormalkan arasnya dahulu (persentil-90 RMS 100 ms -> -20 dBFS, maks +40 dB)
    kerana suara jauh/perlahan dalam rakaman perakam suara jauh di bawah aras latihan model.
    """
    WIN, HOP, NFFT, MELS = 1920, 384, 1920, 60

    def __init__(self):
        spec = importlib.util.find_spec("clearvoice")  # cari tanpa import pakej penuh
        if spec is None or not spec.submodule_search_locations:
            raise ImportError("pakej 'clearvoice' diperlukan (pip install --no-deps clearvoice==0.1.2)")
        sys.path.insert(0, os.path.join(list(spec.submodule_search_locations)[0], "models"))
        from mossformer2_se.mossformer2_se_wrapper import MossFormer2_SE_48K

        net = MossFormer2_SE_48K(None).model
        sd = torch.load(fetch_mf2(), map_location="cpu", weights_only=True)
        sd = sd.get("model", sd)
        sd = {k[7:] if k.startswith("module.") else k: v for k, v in sd.items()}
        net.load_state_dict(sd, strict=True)
        self.net = net.eval()
        self.window = torch.hamming_window(self.WIN, periodic=False)

    @torch.no_grad()
    def _run(self, x):
        import torchaudio
        torch.manual_seed(0)  # dither fbank -> hasil boleh diulang
        a = torch.from_numpy(x.astype(np.float32)) * 32768.0
        fb = torchaudio.compliance.kaldi.fbank(
            a[None], dither=1.0, frame_length=self.WIN / SR * 1000, frame_shift=self.HOP / SR * 1000,
            num_mel_bins=self.MELS, sample_frequency=SR, window_type="hamming")
        d1 = torchaudio.functional.compute_deltas(fb.T)
        d2 = torchaudio.functional.compute_deltas(d1)
        feats = torch.cat([fb, d1.T, d2.T], dim=1)[None]          # [1, T, 180]
        mask = self.net(feats)[-1][0].T                             # [F, T]
        spec = torch.stft(a, self.NFFT, self.HOP, self.WIN, window=self.window, center=False,
                          return_complex=True)                      # [F, T]
        n = min(spec.shape[1], mask.shape[1])
        y = torch.istft(spec[:, :n] * mask[:, :n], self.NFFT, self.HOP, self.WIN,
                        window=self.window, center=False, length=len(x))
        return (y / 32768.0).numpy()

    def _run_norm(self, c):
        fr = c[: len(c) // 4800 * 4800].reshape(-1, 4800).astype(np.float64)
        ref = np.percentile(np.sqrt((fr ** 2).mean(1) + 1e-12), 90) if len(fr) else 1.0
        g = min(10 ** (-20 / 20) / max(ref, 1e-6), 10 ** (40 / 20))
        return self._run((c * g).astype(np.float32)) / g

    def __call__(self, x):
        return xfade_chunks(x, self._run_norm, int(19.5 * SR), int(2.5 * SR))


class VocalSED:
    """PANNs Cnn14_DecisionLevelMax setiap 10 ms: 51 kelas suara manusia + kelas konteks (CONTEXT)."""

    def __init__(self):
        from panns_sed import Cnn14_DecisionLevelMax

        m = Cnn14_DecisionLevelMax()
        ck = torch.load(fetch_panns(), map_location="cpu", weights_only=True)
        m.load_state_dict(ck["model"], strict=True)
        self.model = m.eval()

    @torch.no_grad()
    def __call__(self, x48):
        from scipy.signal import resample_poly
        x = resample_poly(x48, 2, 3).astype(np.float32)
        hop, ch, ctx = 320, 10 * 32000, 2 * 32000
        out = np.zeros((len(x) // hop + 1, len(SED_INDEX)), np.float32)
        for s in range(0, len(x), ch):
            a, b = max(0, s - ctx), min(len(x), s + ch + ctx)
            fw = self.model(torch.from_numpy(x[a:b][None]))[0].numpy()
            f0 = (s - a) // hop
            fw = fw[f0:f0 + min(ch, len(x) - s) // hop][:, SED_INDEX]
            out[s // hop:s // hop + len(fw)] = fw
        return out  # [bingkai @100 Hz, 51 vokal + konteks]


class SpeechVAD:
    """Silero VAD: kebarangkalian ucapan setiap 32 ms (16 kHz, tetingkap 512 sampel)."""

    def __init__(self):
        from silero_vad import load_silero_vad
        self.model = load_silero_vad(onnx=False)

    @torch.no_grad()
    def __call__(self, x48):
        from scipy.signal import resample_poly
        x = resample_poly(x48, 1, 3).astype(np.float32)
        self.model.reset_states()
        w = 512
        p = [self.model(torch.from_numpy(x[i:i + w]), 16000).item()
             for i in range(0, len(x) - w + 1, w)]
        return np.asarray(p, np.float32)  # bingkai @31.25 Hz
