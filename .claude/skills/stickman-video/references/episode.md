# The four files of an episode, and the commands

```
<project>/stickman-video/episodes/<name>/      name = short, lower case, no spaces: mak_tunggu
  story.py     words, voices, shot list            <- write this first
  shots.py     one function per shot               <- see acting.md
  score.py     which mood of music plays where     <- see audio.md
  sound.py     everything else that is heard       <- see audio.md
  takes.json   which recording is in the film      (written by `voice` and `take`; commit it)
  work/        recordings, mix, contact sheets     (made by the commands; never commit)
  output/      the finished MP4                    (never commit)
```

`bash studio new <folder> "Title"` copies `template/`, a complete 45-second film ("Mak Masih Tunggu"). It is meant to be read and
then replaced: it shows a phone call in two strips, a title, a drive, somebody asleep, a hug, a shared meal and a closing card.

## story.py

| name | meaning |
|---|---|
| `TITLE` | shown nowhere by itself; `title_words` in shots.py draws the title |
| `VOICES` | `{k: BANK[k] for k in ("lelaki", "ibu")}`, plus own characters (audio.md) |
| `LINES` | `(id, speaker, narrator 1/0, text, delivery)`; ids: n01.. narration, others by character |
| `MY` | goes before the delivery of a line that came out with an Indonesian accent: `MY + "quiet, very slow"` (audio.md, 3) |
| `TAKES` | optional, steers the recording of single lines (audio.md) |
| `CAPS` | optional captions by hand: `"n01": ["Setiap malam, / mak telefon aku.", ...]`, " / " = second row, exactly the words of LINES. Rows up to about 22 letters. Lines not listed are split automatically |
| `PLAN` | the film: `(shot, line or None, pre, post, (transition, seconds))` |
| `PLACE` | optional position of a voice: `(left -1 .. right 1, "room" / "open" / "hall", share of the space)` |
| `LOOKED_AT` | `{"shot": "reason"}` for things the audit reports and you decided to keep after looking at them |
| `ABOUT` | what it is about in three sentences, people, object, closing words, three captions for Facebook that end in a real question. `studio script` makes the archive page from it |
| `LONGEST` | optional: the longest film the user agreed to, in seconds. Without it `plan` and `check` stop at 175 (a film under 3 minutes); "boleh lebih 3 minit tetapi kurang 5 minit" is `LONGEST = 290` |
| `PAUSE` | keep the 19 of the template: a silence shorter than .19 s is the stop inside a word ("ba-kar", "te-pat"), not a pause before it, so the word lights up in the caption when it is really spoken; and a short word after "..." or a full stop starts after the silence, not before it. The published films have 9 (no entry) or 16: leave them so, their shots would shift |
| `PHONE` | optional: `PHONE = ("b01",)`, lines that come out of a telephone or a recorder; the mix takes away the low and the high sounds |
| `CAPTION_Y` | optional, only if the captions of the whole film must sit elsewhere (normal: 1424) |

**A shot lasts pre + length of its line + post.** `pre` is silence before the line (.2-.6), `post` after it (.3 in flowing narration,
.7-1.2 after a heavy line). Shots without a line get their length from `post`. Transitions: `cut` (most), `fade` .3-.5 s (time
passes), `white` (memory, new morning), `black` (end of a part). The transition belongs to the shot that *begins*.

A shot without words after the climax is worth more than another sentence.

## Times inside a shot

`def shot(c, t, d, A)`: `t` seconds since it began, `d` its length, `A` knows when words are spoken in the real recording. Never write
a fixed number for something that belongs to a word, because the recording decides the timing:

```python
A.w("n01", "sibuk")            # the moment "sibuk" starts        A.w("n01", "malam", n=2)   second "malam"
A.s("n01"), A.e("n01")         # start and end of the line
A.talk("m01", t)               # mouth of whoever speaks m01, 0 when silent; only for the character who is speaking on screen
A.since("morning", t)          # the time of another shot: go on with its picture
A.other("morning").shot.d      # length of another shot
```

In score.py and sound.py the same questions give times in the whole film: `tl.t("shot")`, `tl.end("shot")`, `tl.w("n01", "sibuk")`,
`tl.s(line)`, `tl.e(line)`, `tl.total`.

## Commands

Run them with `bash <skill>/studio ...`; `bash studio --help` lists them all.

| when | command | time (4 cores) |
|---|---|---|
| after every change of story.py | `plan <ep>` | 1 s |
| while drawing | `sheet <ep> [shot ...] --every 1` → `work/look/sheet.png` | 2-10 s |
| one moment, large | `at <ep> 12.4 13.1 --crop 200,600,900,1300` | 1-2 s |
| a movement, frame by frame | `frames <ep> 12.4 16` (`--step 2` = every second frame) | 1-2 s |
| recording, in the background | `voice <ep>`: only new or changed lines; `voice <ep> n03 s01`: again | 30-40 s per take |
| before every render | `audit <ep>` | 15 s per minute of film |
| sound | `mix <ep>` → `work/mix.wav` | 10-20 s |
| quick film to watch the flow | `render <ep> --preview` (works before the voices exist) | 25 s per minute of film |
| the real one | `render <ep>` → `output/<name>.mp4` | 2 minutes per minute of film |
| afterwards | `check <ep>`, `listen <ep>` | 15 s, 60 s |
| all of it | `make <ep>` = audit + mix + render + check | 2.5 minutes per minute of film |
| paid advert | add `--ad` to audit, render, check, listen → `<name>-iklan.mp4` | |
| the page for the archive | `script <ep> 03` → `<name>-skrip.html`: story, captions for the upload, every line (a film without voices: every text on the screen) | 1 s, 20 s |
| are these the approved people? | `same` (drawing), `voices` (voices; `voices <package>` fetches the originals first) | 5 s, 3 s |
| a copy below 6.4 MB | `small <ep>` → `<name>-kecil.mp4`, for an archive or chat that refuses big files | 10-40 s |

A single slow command may run longer than a tool call allows: start `voice` and `render` in the background with their output in a
file and look at it from time to time. Do not run `voice`, `listen` and `render` at the same moment; each of them uses the whole machine.

`voice` compares text and delivery with what was recorded: changing one word records that line again, moving a shot does not.

## A film without voices: music and written words

`episodes/rm5_sehari` is the pattern (series "Dua Pilihan": series.md, 8). Make a folder beside it and copy its story.py, shots.py, score.py and sound.py. Nothing has to be installed for voices, and `voice`, `listen` and takes.json are not needed.

- story.py: `VOICES, LINES = {}, []`. Count the shots in beats and make the music at the same speed, then pictures and music move together: `BEAT = 2 / 3` (90 a minute, 20 frames a beat), and `PLAN` from rows `(shot, beats, transition)`
  with the small helper `_film`; in a waltz every shot but the last takes 6, 9 or 12 beats. In shots.py and score.py `from story import BEAT as K`: a gesture at `3 * K` is exactly on a beat.
- `CALM = True` in story.py is the promise of the series since episode 2, and `audit` keeps it: one text at a time, only one half moves, the camera stands still. The same movement above and below counts as one. Where both have to act at once
  (a hand-over): `TOGETHER = {"hulur": "why"}`.
- shots.py, the calm frame (split.py, sheet 11): every stage is a function that takes `rest = (how much it waits, how much it is there)`, draws `plain(c, feet, colour)` and puts people and things inside `with cam(...), waits(c, *rest):`.
  `there(t, d)` lets them come out of the empty place and go back into it; then the shots follow each other with `("cut", 0)`, nobody is seen double, and the background of the whole film never moves. Where an action goes on from one shot to the next,
  write it once as a function of the time since the first of them, and `comes=False`, `goes=False`.
- Words on the screen belong to shots.py: `say` on a divided screen (`words`, `pill`, `board` in the busy frame of episode 1), otherwise `title_words` and `end_words`. Each needs a third of a second, and another second for every 17 letters.
- score.py has to carry the whole story: an idea of its own for each side, a pause before the turn, the answer when something is finished. Write the lines yourself, in beats: `m = Beats(Score(), BEAT)` (audio.md, 5); the
  moods in cues.py are made to lie under voices. sound.py may be empty, then `mix` brings the music alone to -14 LUFS. First the music, then move the gestures on to its strong beats: a note that falls into a tin belongs on the first beat of a bar.
- `plan`, `sheet`, `audit`, `joins`, `mix`, `render`, `check`, `script` work as always. `audit` has more rows for the words of a divided screen and for a calm film, and `script` lists everything that can be read, with its time.
- Look at the film once without sound: does one understand it? Most people on Facebook see it like that first.
