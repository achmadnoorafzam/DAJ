---
name: stickman-video
description: Makes complete vertical stickman story videos (9:16, normally under 3 minutes and longer when asked, small file for Facebook, Reels and TikTok) with Malay voices, captions, music and sound effects, always with the same stickman design, the same natural movement and the same quality checks as the film "Satu Payung"; only the story changes. Use this skill whenever the user asks for a stickman video, "video stickman", "orang lidi", "kartun stickman", a new episode, a sequel ("sambungan"), another story with the same characters ("watak yang sama"), a touching or viral story video (kisah sedih, kisah keluarga, suami isteri, mak ayah, pengajaran) in the same style as before, a short animated advert with stickman characters, a comparison or motivation video with a divided screen ("perbandingan", "atas bawah", "Dua Pilihan": music and text, no voices), or any change to such a video (another ending, voice, caption, shorter version, ad version), even if they only give a story idea and never mention the skill.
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
| eleven voices and their caption colours | who speaks and what they say |
| instruments, motif, loudness | which mood plays where |
| audit, file check, listening check | - |

## Where things are

`S` below stands for this skill's folder. Every command is `bash $S/studio <command> <episode>` (`--help` lists them). Episodes live in the
user's project, `stickman-video/episodes/<name>/`, never inside the skill.

| read | when |
|---|---|
| `references/series.md` | first of all: the two series ("Satu Payung" with voices, "Dua Pilihan" with a divided screen and music only), who everybody is, what has happened, what the owner likes |
| `references/story.md` | always, before writing: what makes people stay, comment and remember |
| `references/episode.md` | always: the four files, times from spoken words, commands |
| `references/acting.md` | always, before drawing: Actor, hands, movement rules, scenes to copy |
| `template/*.py` | always: a complete 45-second film to learn from |
| `references/audio.md` | when recording and when writing score.py and sound.py |
| `references/quality.md` | before the audit, and for every finding |
| `references/design.md` | before changing anything in `engine/`, or when the user wants another look |
| `references/setup.md` | when something is not installed or blocked |

Look at `references/sheets/1-watak.webp`, `9-watak-siri.webp`, `5-posisi.webp`, `6-barang.webp` and `7-latar.webp` (for "Dua Pilihan" also `11-bingkai-tenang.webp`) once per session: it is quicker than
reading code, and you will use what is there.

You do not remember earlier sessions, and the user will talk as if you did. What they liked is not lost: people, faces and movement are in `engine/`, their stories
in `references/series.md`, their films in `stickman-video/episodes/`. Three locks tell you that you hold the same things in your hands: `studio same` (drawing),
`studio voices` (voices), `studio audit` (movement).

## The way to a film

Tell the user in one line which story you are going to tell, then work through all of it without asking; they want a finished video. Write to them
in the language they use (so far Malay), in short plain sentences, without technical words.

A film of music and written words only (series "Dua Pilihan") skips everything about voices: steps 2 and `listen`, and the installation of them. It starts as a copy of `episodes/rm5_sehari` and is calm, as the owner asked ("kurangkan distraction"): episode.md, last section.

**0. Ready?** `bash $S/studio doctor`. If something is missing: `bash $S/setup.sh draw`, and `bash $S/setup.sh voice` in the background while you write.
Then `bash $S/studio same`: the stickman is still the approved one.

The voices: `doctor` counts the approved recordings, and in a fresh copy of the project there are none, because sound files are not committed. Fetch the originals, it
takes a minute: find `stickman-video.skill` with the Google Drive tools (folder "Dokumentasi Stickman" > "Skill"; what lies in "Versi lama" is out of date), download it, and give the file
that arrives to `bash $S/studio voices <file>`. Without Drive go on: `voice` speaks them again from their recipes and stops if it turns out to be another person (audio.md, 1).

**1. Story.** A sequel, or people the user knows already: `references/series.md` says where the story stands and what is open. `bash $S/studio new
stickman-video/episodes/<name> "Judul"`, then write `story.py`: the four rows that sell it, one object, lines, shot list. If the user described events or an ending, keep
to them exactly. `studio plan` shows the length; the default is 60-170 seconds, always
under 175 unless they ask for a longer film (`LONGEST` in story.py).

**2. Voices**, in the background, as soon as the words are final: `studio voice <ep> > <ep>/work/voice.log 2>&1`. It takes the longest, and
everything else can go on meanwhile (for long drawing give each its own processors, or every take needs several times as long: quality.md, 6, last point). Changed words later cost only that line. Every line must sound like Malaysia, not like Indonesia: `voice`
measures that too, and the owner hears it at once (audio.md, 3).

**3. Pictures.** `shots.py`, shot by shot. After each one draw it (`studio sheet <ep> <shot> --every .5`) and look at the picture; after each walk, turn, hug or
hand-over also `studio frames`. A mistake found now costs a minute, after rendering it costs the film. Vary size and place from shot to shot, show
in the picture what the line does not say, and let people act one after the other.

**4. Music and sounds.** `score.py` and `sound.py`, times taken from words and shots, then `studio mix`: every line at least 10 dB above the background.

**5. Audit.** `studio audit <ep>` until every row says ok or was looked at and explained in LOOKED_AT. Then `studio joins <ep>`: the last picture of every shot next to
the first one of the following shot. How did everybody get there, and where does what they hold come from? If you cannot see it, a shot is missing. Then a contact sheet of the
whole film, and read the captions in one go.

**6. Film.** `studio render <ep>` (in the background if the film is long), `studio check <ep>`, `studio listen <ep>`. Both have to pass; look at the rendered hook,
hardest line, turn and closing card once more.

**7. Hand over.** Send the MP4 with the file tool this session has. Say in a few lines: what it is about, length and size, the caption
texts from ABOUT (each with a real question, no "share kalau setuju"), and honestly what you could not check: you see
pictures, but voices and music were only judged by machine. Remind them to switch on the AI label when they upload: the voices are made by AI, and
Meta wants realistic AI audio to be marked, also in a cartoon. Offer the advert version (`--ad`) if they want to pay for reach: Meta asks to keep the
lower 35 % of a Reels advert free of text, so the captions move up.

**8. Keep it.** Write into `references/series.md` what the next session has to know (its section 7: new people, what happened, what is open, what the user said about the film).
Commit that, the four files of the episode and its `takes.json` if the project is a git repository and the user wants changes committed; never recordings or videos
(`work/`, `output/`).

If Google Drive tools are available and the user has a folder called "Dokumentasi Stickman", make a folder for this film in its `Episod` folder, with the
video ("Judul.mp4") and the page that `studio script` writes, uploaded as text/html so that it becomes a Google Doc ("Skrip Judul"). A film of the series goes by its number in the series, never by how
many folders there are, the owner said so: folder "Satu Payung 4 (Gelang yang ditebus)", page `studio script <ep> 4 siri Satu Payung`. Another story takes the next free number: "06 Judul", `studio script
<ep> 06`. If the owner wrote the script in a document of their own, leave that document as it is and put yours beside it. So their archive stays complete and every film looks the same in it. Leave the sharing as it is. The Drive connection takes files up to about 7 MB: of a larger film upload the copy
that `studio small <ep>` makes ("Judul (salinan kecil).mp4"), and ask them to drag the full MP4 into the same folder.

If the skill itself has changed (a new person, voice or thing, the series book), the package in the `Skill` folder has to follow, because later sessions take the
original voices from it: `bash $S/studio package <folder>`, upload it as "stickman-video.skill", then rename the old file "stickman-video (versi lama, <day>).skill" and move it
to the folder "Versi lama". The Drive connection takes about 7.4 MB. The package has 7.0 MB, because `package` rounds the edges on its sheets by a step nobody can see. If it outgrows
that, leave nothing out: hand the file to the user with the file tool, ask them to put it into `Skill` themselves, and rename nothing before it is there (the old package still holds
all eleven voices). The same with the illustrated guide, if it ever grows that large. Upload pictures with `disableConversionToGoogleType`, or Drive makes a text document of them.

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
