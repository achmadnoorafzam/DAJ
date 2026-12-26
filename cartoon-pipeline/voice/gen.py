"""Jana dialog dengan VoxCPM2 (Apache-2.0). Semua suara sintetik (voice design), bukan klon orang sebenar.
guna:  VOXCPM=/path/to/voxcpm2 python voice/gen.py <folder-seed> <folder-output> [bilangan take]"""
import json, os, sys, time, torch, soundfile as sf
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
from voxcpm import VoxCPM
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{here}/script.json"))
seeds, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3
only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
os.makedirs(out, exist_ok=True)
m = VoxCPM.from_pretrained(os.environ.get("VOXCPM", "openbmb/VoxCPM2"), load_denoiser=False, optimize=False, device="cpu"); SR = m.tts_model.sample_rate
for v, d in S["voices"].items():  # missing seeds are designed from the text description
    f = f"{seeds}/{d['seed']}.wav"
    if not os.path.exists(f): sf.write(f, m.generate(text=f"({d['desc']})Hari ini hujan turun lagi. Saya teringat rumah kayu kecil kami di hujung kampung.", cfg_value=2.0, inference_timesteps=10), SR)
# two ways to speak a line: "s" = style instruction + voice reference, "p" = continue the seed recording (steadier timbre)
ST = json.load(open(f"{seeds}/texts.json")) if os.path.exists(f"{seeds}/texts.json") else {}
mode = os.environ.get("MODE", "s"); k0 = int(os.environ.get("FIRST", 0))
for k in range(k0, k0 + N):
    for L in S["lines"] + S.get("extras", []):
        f = f"{out}/{L['id']}_{'p' if mode == 'p' else ''}{k}.wav"
        if os.path.exists(f) or (only and L["id"] not in only): continue
        torch.manual_seed(7000 + 101 * k + int(L["id"][1:]) + (50000 if mode == "p" else 0)); t = time.time(); seed = S["voices"][L["who"]]["seed"]; ref = f"{seeds}/{seed}.wav"; say = L.get("say", L["text"])
        kw = dict(text=say, prompt_wav_path=ref, prompt_text=ST.get(seed.rsplit("_", 1)[0], "Hari ini hujan turun lagi. Saya teringat rumah kayu kecil kami di hujung kampung."), reference_wav_path=ref) if mode == "p" else dict(text=f"({L['style']}){say}", reference_wav_path=ref)
        w = m.generate(**kw, cfg_value=2.0, inference_timesteps=10)
        sf.write(f, w, SR); print(L["id"], k, mode, round(len(w) / SR, 2), "s", round(time.time() - t, 1), flush=True)
print("DONE", flush=True)
