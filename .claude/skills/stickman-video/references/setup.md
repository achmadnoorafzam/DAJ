# Installing on a new machine

`bash setup.sh` once per machine (a cloud session is a new machine every time). About 40 seconds to 5 minutes, depending on the network.
Running it again is harmless. `bash studio doctor` shows what is there.

| part | command | size | for |
|---|---|---|---|
| all | `bash setup.sh` | 10 GB | a finished film |
| drawing | `bash setup.sh draw` | 300 MB | writing, drawing, preview |
| voices | `bash setup.sh voice` | 9.7 GB | recording and `listen` |

Start `setup.sh draw` first and write the story while `setup.sh voice` runs in the background.

Needs: Linux, 4 cores, 13 GB of memory and 11 GB of disk for the voices. No graphics card, no account, no key. Everything is open source;
versions are pinned and models are checked against their SHA-256 sums, so nothing unexpected is executed.

## The network of a cloud session

Files come from `pypi.org`, `files.pythonhosted.org` (Python packages), `download.pytorch.org` (CPU build of the speech engine), `huggingface.co` and
`us.aws.cdn.hf.co` (voice model, recogniser), and the system's own package servers. setup.sh tests this first and names the hosts that are blocked.

If some are blocked, tell the user in one sentence which hosts have to be allowed in the settings of their cloud environment, or that they can
start the session in an environment with full access. Do not look for ways around it. Without the voice part you can still write the
story, draw all shots and show a silent preview.

## Trouble

| symptom | cause and cure |
|---|---|
| `The stickman engine is not installed yet` | `bash setup.sh` |
| setup stops with exit 3 / 4 / 6 | network blocked / disk full / a download broke off: run it again, it continues |
| `voice` is killed | not enough memory: close other programs; never run `voice`, `listen` and `render` together |
| `Fontconfig error: Cannot load default config file` | harmless, fonts are in the engine |
| the design lock reports tiny differences everywhere on a new machine | other drawing library version: `uv pip install -r engine/requirements.txt` into `~/.cache/stickman/render` |
| voice samples: 0 | normal in a git clone (sound files are not committed); they are made again from the recipes, one minute per voice, and sound the same |

To install elsewhere: `STICKMAN_HOME=/big/disk/stickman bash setup.sh`, and the same variable for every `studio` command.
