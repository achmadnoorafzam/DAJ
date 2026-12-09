"""Gabung video (tanpa audio) + sfx.wav, kenyaringan dinormalkan ke -14 LUFS / -1.5 dBTP (dua laluan).

Guna: python3 -I mux.py video_tanpa_audio.mp4 sfx.wav hasil.mp4
"""
import json
import subprocess
import sys

TARGET = "I=-14:TP=-1.5:LRA=11"


def main():
    video, wav, out = sys.argv[1:4]
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", f"loudnorm={TARGET}:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True, check=True)
    txt = r.stderr
    m = json.loads(txt[txt.rindex("{"): txt.rindex("}") + 1])
    af = (f"loudnorm={TARGET}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
          f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
          f":offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
         "-movflags", "+faststart", out], check=True)
    print(f"{out}: audio diukur {m['input_i']} LUFS -> sasaran -14 LUFS")


if __name__ == "__main__":
    main()
