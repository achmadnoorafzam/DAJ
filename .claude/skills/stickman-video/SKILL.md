---
name: stickman-video
description: Makes complete vertical stickman story videos (9:16, under 3 minutes, small file for Facebook, Reels and TikTok) with Malay voices, captions, music and sound effects, always with the same stickman design, the same natural movement and the same quality checks as the film "Satu Payung"; only the story changes. Use this skill whenever the user asks for a stickman video, "video stickman", "orang lidi", "kartun stickman", a new episode or a sequel, a touching or viral story video (kisah sedih, kisah keluarga, suami isteri, mak ayah, pengajaran) in the same style as before, a short animated advert with stickman characters, or any change to such a video (another ending, voice, caption, shorter version, ad version), even if they only give a story idea and never mention the skill.
---

# Stickman story films

The user liked the first film, "Satu Payung", for two things: how the stickman is designed and that it moves without defects. Their rule for every
film after it: **only the story changes**. So the design, the movement, the voices, the sound world, the captions and the checks are finished parts
in `engine/`, and a new film is four small files that tell a new story with them. Put your effort into the story and the acting, not into
drawing people again.

| stays | changes |
|---|---|
| cast, skeleton, faces, line style (`references/sheets/*.webp`) | the story and its object |
| how they walk, turn, sit, hold, hug | which places, what happens, in which order |
| nine voices and their caption colours | who speaks and what they say |
| instruments, motif, loudness | which mood plays where |
| audit, file check, listening check | - |

## Where things are

`S` below stands for this skill's folder. Every command is `bash $S/studio <command> <episode>` (`--help` lists them). Episodes live in the
user's project, `stickman-video/episodes/<name>/`, never inside the skill.

| read | when |
|---|---|
| `references/story.md` | always, before writing: what makes people stay, comment and remember |
| `references/episode.md` | always: the four files, times from spoken words, commands |
| `references/acting.md` | always, before drawing: Actor, hands, movement rules, scenes to copy |
| `template/*.py` | always: a complete 47-second film to learn from |
| `references/audio.md` | when recording and when writing score.py and sound.py |
| `references/quality.md` | before the audit, and for every finding |
| `references/design.md` | before changing anything in `engine/`, or when the user wants another look |
| `references/setup.md` | when something is not installed or blocked |

Look at `references/sheets/1-watak.webp`, `5-posisi.webp`, `6-barang.webp` and `7-latar.webp` once per session: it is quicker than reading code, and
you will use what is there.

## The way to a film

Tell the user in one line which story you are going to tell, then work through all of it without asking; they want a finished video. Write to them
in the language they use (so far Malay), in short plain sentences, without technical words.

**0. Ready?** `bash $S/studio doctor`. If something is missing: `bash $S/setup.sh draw`, and `bash $S/setup.sh voice` in the background while you write.
Then `bash $S/studio same`: the stickman is still the approved one.

**1. Story.** `bash $S/studio new stickman-video/episodes/<name> "Judul"`, then write `story.py`: the four rows that sell it, one object, lines, shot
list. If the user described events or an ending, keep to them exactly. `studio plan` shows the length; the default is 60-170 seconds, always
under 175 unless they ask for something else.

**2. Voices**, in the background, as soon as the words are final: `studio voice <ep> > <ep>/voice.log 2>&1`. It takes the longest, and everything
else can go on meanwhile. Changed words later cost only that line.

**3. Pictures.** `shots.py`, shot by shot. After each one draw it (`studio sheet <ep> <shot> --every .5`) and look at the picture; after each walk, turn, hug or
hand-over also `studio frames`. A mistake found now costs a minute, after rendering it costs the film. Vary size and place from shot to shot, show
in the picture what the line does not say, and let people act one after the other.

**4. Music and sounds.** `score.py` and `sound.py`, times taken from words and shots, then `studio mix`: every line at least 10 dB above the background.

**5. Audit.** `studio audit <ep>` until every row says ok or was looked at and explained in LOOKED_AT. Then a contact sheet of the whole film, and
read the captions in one go.

**6. Film.** `studio render <ep>` (in the background if the film is long), `studio check <ep>`, `studio listen <ep>`. Both have to pass; look at the rendered hook,
hardest line, turn and closing card once more.

**7. Hand over.** Send the MP4 with the file tool this session has. Say in a few lines: what it is about, length and size, two or three
caption texts for Facebook with a real question in them (no "share kalau setuju"), and honestly what you could not check: you see
pictures, but voices and music were only judged by machine. Offer the advert version (`--ad`) if they want to pay for reach: Meta asks to
keep the lower 35 % of a Reels advert free of text, so the captions move up.

**8. Keep it.** Commit the four files of the episode if the project is a git repository and the user wants changes committed; never recordings or
videos (`work/`, `output/`). If Google Drive tools are available and the user has a folder called "Dokumentasi Stickman", put the
video and the story text into its `Episod` folder, numbered like the others, so that their archive stays complete, and leave its sharing as it is.

## Why nothing looks broken, and how to keep it so

- **Bones have fixed lengths.** Poses come from `Actor` or `pose()`, never from joints placed by hand. If a hand does not reach, bring the person closer.
- **Two arms, two legs, always.** To put an arm in front of somebody, the same arm is drawn once more on top.
- **Feet are planned.** `walk()` sets every footprint in advance; a standing foot does not slide, also not in the last small step before a hug.
- **Movements take time**: a hand .4-.6 s, a face .4 s, a turn .32 s. Whatever changes in one frame looks like a fault.
- **Every frame is measured** before rendering. The numbers find jumps and gaps that eyes miss, your eyes find what numbers do not know.

## Changing the engine

An episode should not need it: own clothes, props and places go into its shots.py first (acting.md, 9). If something new would help later films
too, add it to `engine/props.py`, `sets.py` or `acting.py` with a one-line docstring, put it on a sheet in `sheets.py`, and run `studio same`. The constants
in `rig.py` (bones, limbs, skin, outline), existing LOOKS, voices and caption style are what the user asked to keep. Changing them changes every film, so
do that only when they ask for it in so many words.

If you repair a fault in the engine, `studio same` and an audit of the newest episode show that nothing else moved. Write a new lesson into
`references/quality.md`, section 6, so that it is made only once.
