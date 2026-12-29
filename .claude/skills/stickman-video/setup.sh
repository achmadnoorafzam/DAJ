#!/usr/bin/env bash
# Installs what the stickman films need. Safe to run again: finished parts are skipped, broken downloads continue.
#
#   bash setup.sh          everything: drawing, music, video and the voices (about 10 GB on disk)
#   bash setup.sh draw     only drawing, music and video (300 MB): enough to write, plan and preview a story
#   bash setup.sh voice    only the voice tools: speech model, speech recogniser, voice comparison
#
# All of it is free and open source and runs on this machine: no account, no key, nothing is uploaded. Versions are pinned and the
# models are checked against known SHA-256 sums. It goes to ~/.cache/stickman (elsewhere: STICKMAN_HOME=/some/folder).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINE="$HERE/engine"
ROOT="${STICKMAN_HOME:-$HOME/.cache/stickman}"
WHAT="${1:-all}"
case "$WHAT" in all|draw|voice) ;; *) sed -n '2,9p' "${BASH_SOURCE[0]}" | cut -c3-; exit 2 ;; esac
wants() { [ "$WHAT" = all ] || [ "$WHAT" = "$1" ]; }
have() { command -v "$1" >/dev/null 2>&1; }
mkdir -p "$ROOT/models"

# ---------------------------------------------------------------- models: sha256, folder/file, repository, revision
MODELS="\
f7f964cfa9da23653baec6e6f7750719977ad944ed9f95fe52fe3a620506891d voxcpm2/model.safetensors openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
94b5d51e107e0507d4acc976cfdadb64edd6fd06d1f751dadbf2fd1594274bf1 voxcpm2/audiovae.pth openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
405f0dcd92f7feba6011ed4eac5c8d4f74cba9712f07fd5cfa3063bbdd95402c voxcpm2/config.json openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
068594063e37662c02b21acf42ebb334ef6a74fb810e68a2368f88f08351de76 voxcpm2/special_tokens_map.json openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
84489ea32b6ee0cae22ed5480cacb6df85c46624c3119be9a2021c3649a12729 voxcpm2/tokenization_voxcpm2.py openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
f8984687e4a92a3503d521396d454b7d68e9fdaab2a0288eb3536c7c1aa4bc20 voxcpm2/tokenizer.json openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
e78a3ebb48a0b9437efd1823b6b726c823da89e49dd8bcc90c02419d9baa772b voxcpm2/tokenizer_config.json openbmb/VoxCPM2 7936080b41163874f38610f46f438e2c0757f9fd
69f74147e3334731bc3a76048724833325d2ec74642fb52620eda87352e3d4f1 whisper/model.bin Systran/faster-whisper-large-v3 edaa852ec7e145841d8ffdb056a99866b5f0a478
a9306624f5ec14270a014b647e5c316b6e03a662c369758d1b90697a7b0655b9 whisper/config.json Systran/faster-whisper-large-v3 edaa852ec7e145841d8ffdb056a99866b5f0a478
7ccc62c6f2765af1f3b46c00c9b5894426835a05021c8b9c01eecb6dfb542711 whisper/preprocessor_config.json Systran/faster-whisper-large-v3 edaa852ec7e145841d8ffdb056a99866b5f0a478
6d8cbd7cd0d8d5815e478dac67b85a26bbe77c1f5e0c6d76d1ce2abc0e5f21ca whisper/tokenizer.json Systran/faster-whisper-large-v3 edaa852ec7e145841d8ffdb056a99866b5f0a478
c69260f2ab26d659b7c398f9a2b2b48ed0df16c3b47d7326782fd9cba71690c1 whisper/vocabulary.json Systran/faster-whisper-large-v3 edaa852ec7e145841d8ffdb056a99866b5f0a478"

draw_ready() { [ -f "$ROOT/render/.ok" ]; }
voice_ready() { [ -f "$ROOT/voice/.ok" ] && [ -f "$ROOT/models/voxcpm2/.ok" ] && [ -f "$ROOT/models/whisper/.ok" ]; }

# ---------------------------------------------------------------- can this machine reach the sites, is there room
reach() { curl -sS -I -m 25 -o /dev/null "https://$1/" 2>/dev/null; }
HOSTS=""
if wants draw && ! draw_ready; then HOSTS="pypi.org files.pythonhosted.org"; fi
if wants voice && ! voice_ready; then HOSTS="pypi.org files.pythonhosted.org huggingface.co us.aws.cdn.hf.co"; fi
BLOCKED=""
for h in $HOSTS; do reach "$h" || BLOCKED="$BLOCKED $h"; done
TORCH=small
if wants voice && [ ! -f "$ROOT/voice/.ok" ] && ! reach download.pytorch.org; then TORCH=pypi; fi
if [ -n "$BLOCKED" ]; then
  cat >&2 <<MSG
This session may not reach:$BLOCKED
In a Claude Code cloud session the network is a setting of the environment. Either allow exactly these hosts in the
environment's settings (Network access), or start the session in an environment with full network access. Then run this again.
MSG
  exit 3
fi
if wants voice && ! voice_ready; then
  free_gb=$(( $(df -Pk "$ROOT" | awk 'NR==2{print $4}') / 1048576 ))
  need=11; [ "$TORCH" = small ] || need=15
  [ "$free_gb" -ge "$need" ] || { echo "The voice tools need $need GB of free disk space, there are $free_gb GB in $ROOT." >&2; exit 4; }
  if [ -r /proc/meminfo ] && [ "$(awk '/MemTotal/{print int($2/1048576)}' /proc/meminfo)" -lt 13 ]; then
    echo "note: recording voices takes 12 GB of memory; this machine has less, expect it to be stopped or very slow."
  fi
fi

# ---------------------------------------------------------------- system packages (Debian / Ubuntu)
if wants draw; then
  PKG=""
  have ffmpeg || PKG="$PKG ffmpeg"
  have fluidsynth || PKG="$PKG fluidsynth"
  [ -e /usr/share/sounds/sf2/MuseScore_General_Full.sf2 ] || PKG="$PKG musescore-general-soundfont-lossless"
  for q in libEGL.so.1:libegl1 libGL.so.1:libgl1 libGLESv2.so.2:libgles2 libfontconfig.so.1:libfontconfig1; do
    ldconfig -p 2>/dev/null | grep -q "${q%%:*}" || PKG="$PKG ${q##*:}"
  done
  if [ -n "$PKG" ]; then
    have apt-get || { echo "Install these first, then run this again:$PKG" >&2; exit 5; }
    echo "installing:$PKG"
    SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
    $SUDO apt-get update -qq || true
    # shellcheck disable=SC2086
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends $PKG >"$ROOT/apt.log" 2>&1 || { tail -15 "$ROOT/apt.log" >&2; exit 5; }
  fi
fi

# ---------------------------------------------------------------- Python packages, in two separate environments
if ! have uv; then
  python3 -m venv "$ROOT/uv" && "$ROOT/uv/bin/pip" install -q "uv==0.11.32"
  PATH="$ROOT/uv/bin:$PATH"
fi
env_for() { # env_for <folder>
  [ -x "$ROOT/$1/bin/python" ] || uv venv -q --python 3.12 "$ROOT/$1" 2>/dev/null || uv venv -q "$ROOT/$1"
}
if wants draw && ! draw_ready; then
  echo "drawing, music and video tools ..."
  env_for render
  uv pip install -q --python "$ROOT/render/bin/python" -r "$ENGINE/requirements.txt"
  touch "$ROOT/render/.ok"
fi
if wants voice; then
  PIDS=""
  if [ ! -f "$ROOT/voice/.ok" ]; then
    echo "voice tools (2.5 GB) ..."
    (
      env_for voice
      # the CPU build of torch first: otherwise 3.5 GB of graphics-card libraries come along
      if [ "$TORCH" = small ]; then
        uv pip install -q --python "$ROOT/voice/bin/python" --index-url https://download.pytorch.org/whl/cpu "torch==2.11.0+cpu" "torchaudio==2.11.0+cpu"
      else
        echo "download.pytorch.org is not allowed here: the same version comes from PyPI (3.5 GB more, same voices)"
        uv pip install -q --python "$ROOT/voice/bin/python" --no-deps -r "$ENGINE/requirements-voice-pypi.txt"
      fi
      uv pip install -q --python "$ROOT/voice/bin/python" --no-deps -r "$ENGINE/requirements-voice.txt"
      touch "$ROOT/voice/.ok"
    ) & PIDS="$PIDS $!"
  fi
  fetch() { # fetch <sha256> <folder/file> <repository> <revision>
    local f="$ROOT/models/$2" i
    if [ -f "$f" ]; then return 0; fi                                   # only checked files get their final name
    mkdir -p "$(dirname "$f")"
    for i in 1 2 3 4; do
      if [ -f "$f.part" ] && echo "$1  $f.part" | sha256sum -c --status; then break; fi
      curl -fsSL -C - --retry 4 --retry-delay 3 -o "$f.part" "https://huggingface.co/$3/resolve/$4/$(basename "$2")" || sleep $((i * 4))
    done
    if ! echo "$1  $f.part" | sha256sum -c --status; then
      echo "$2: download is incomplete or not the expected file" >&2; rm -f "$f.part"; return 1
    fi
    mv "$f.part" "$f"
  }
  if ! voice_ready; then
    [ -f "$ROOT/models/voxcpm2/.ok" ] && [ -f "$ROOT/models/whisper/.ok" ] || echo "speech model VoxCPM2 and recogniser Whisper large-v3 (7.5 GB) ..."
    while read -r sha file repo rev; do
      fetch "$sha" "$file" "$repo" "$rev" & PIDS="$PIDS $!"
    done <<<"$MODELS"
    bad=0
    for p in $PIDS; do wait "$p" || bad=1; done
    [ "$bad" = 0 ] || { echo "Something did not arrive. Run the same command again, it continues where it stopped." >&2; exit 6; }
    touch "$ROOT/models/voxcpm2/.ok" "$ROOT/models/whisper/.ok"
  fi
fi

# ---------------------------------------------------------------- what is there now
if draw_ready || [ -x "$ROOT/render/bin/python" ]; then
  bash "$HERE/studio" doctor || [ "$WHAT" != all ]
fi
