# Voices, music, sounds

All three are made on this machine with free tools: VoxCPM2 speaks (Apache-2.0), Whisper large-v3 listens (MIT), FluidSynth plays the
MuseScore General sound font (MIT), the noises are computed. Nothing has to be licensed for a commercial film, and no account is needed.

Contents: 1 the permanent voices · 2 recording · 3 when a line sounds wrong · 4 a new voice · 5 music · 6 sounds · 7 the mix

## 1. The permanent voices

| name | who | caption colour of the spoken word |
|---|---|---|
| `isteri` | woman in her thirties, narrator or wife | yellow |
| `lelaki` | man in his thirties, narrator or son | yellow |
| `suami` | humble man, thirties | blue |
| `kaya` | rich older man, smooth and proud | orange |
| `perempuan` | elegant young woman, cool and calm | turquoise |
| `ibu` | old mother | purple |
| `bapa` | old father | green |
| `anak` | girl of five | pink |
| `budak` | boy of eight | light orange |
| `bos` | rich man in his late forties, very deep and husky | red |

Use these before inventing a new one: people come back to voices they know. Each voice was invented from a description, nobody real was
copied. Its sample in `engine/voice_samples/` is the reference for every line, that is why a character sounds the same in every film.

**The voice lock.** `bash studio voices` compares the samples here with the approved ones (`engine/voice_prints.json` knows them by number). Samples are sound files, so a git
clone comes without them. Two ways to get them back:

1. **The originals**, always right: every package of this skill holds them. Download `stickman-video.skill` from the user's Drive (folder "Dokumentasi Stickman" > "Skill"), or ask the
   user to drop it into the chat, then `bash studio voices <that file>`. A copy of the skill that is saved in the user's account is found by itself.
2. **From the recipe** in `engine/voices.py`: `voice` does it by itself, one minute per person. On the usual cloud machine (Intel with AVX-512 and AMX) the result is the original to the
   last digit. Another processor reads the sentence differently: likeness .98, .96, .89 were measured, somebody else stays below .75. From .90 on `voice` goes
   on and says so; below, it stops before a stranger speaks. Then only way 1 helps.

The ten can be told apart in one film; the doctor (`doktor`, since film 5) is close to `bapa` (.76), so do not let those two talk to each other; `voice` prints a note if two voices of your story (for instance a new one) are too much alike.
Never clone the voice of a real person from a recording, also when asked; offer to invent a similar character instead.

## 2. Recording

`bash studio voice <episode>` in the background, output into a file (30-40 s per take, 1-3 takes per line, 10-20 minutes for a long film).
Each take is judged by machine: right words, Malaysian or Indonesian accent, likeness to the sample, pace, height, clean. Meanwhile draw; the shots already work with estimated
lengths. The last line says which lines need attention.

```
n04 take 204:  4.00 s  words ok  Malaysian 0.99  like 0.83  2.0 words/s  141 Hz (+2)  score 0.15  ...
```

Instead of `words ok` it may say `heard bekal/bekas`: the script says "bekal", the recogniser heard "bekas". It is hardly ever mistaken in
these voices, so do not wave it through, least of all for the word the line is about.

`like` .80 or more is the same person. `score` below .3 is good, above .45 it is reported. `(+2)` = two semitones above the sample; beyond
about 5 it starts to sound like somebody else. You cannot listen, so trust these numbers, and tell the user that the voices were judged by
machine if they have not heard them yet.

## 3. When a line sounds wrong

| symptom | cure, in this order |
|---|---|
| it sounds Indonesian (`voice` says so and prints 0..1: 1 = Malaysia) | the accent belongs to the single take, not to the voice: in film 5 the first sentence of the hook was 98 % Indonesian in three takes while 30 other lines were fine, and the owner heard it at once. `voice` takes the next take by itself. If all three fail: `MY + "..."` as the delivery (in the template; for film 5 "Malaysian woman from Kuala Lumpur, Malaysian Malay accent, ..."), with "very slow", because with it people speak a third faster (1.5 words/s became 2.2, 3.1 became 4.0): that is why it does not stand before every line. Then the words that end in -a, which Kuala Lumpur speaks as "akhirnye, rupenye, ade": `TAKES = {"n01": dict(sounds={"akhirnya": "akhirnye"})}`. The words of the script stay as they are. Worked: -nya, ya, bagaimana, kenapa, selama with -e, pergi as "pegi", dia as "diye" ("die" is read "di"). Did not: ada ("ade" becomes "adik"), kita, sama, warna ("kite same warne" was heard as "kait same one"); there only the delivery. Look at the words first: a short line with none of them ("Ayah... jangan pergi...", "Biar adik tiup.") sounds the same in both countries, the machine can only guess, and nine more takes of such lines changed nothing. Keep the best one |
| too fast (over 3 words/s) | "..." where a breath belongs, a comma, "very slow" as the first words of the delivery |
| wrong or swallowed word | write it as it is spoken ("tak" not "tidak"), numbers as words, another word for a rare one |
| the same wrong sound in every take ("cantik" as "kantik", "kuyup" as "kuyuk") | `TAKES = {"n09": dict(sounds={"cantik": "chantik"})}`, `{"kuyup": "ku-yub"}`, `{"seorang": "se-orang"}`: spelled like this for the voice only; captions and checks keep the real word |
| a good take with silences that drag ("Dulu... (1.3 s) dia biarkan") | `TAKES = {"n16": dict(gaps=.7)}`, then `take <ep> n16=<the same number>`: longer silences inside the line are closed up to .7 s. Leave the ones before a blow or an answer |
| one to three words, sounds rushed | `TAKES = {"s02": dict(say="Abang dah makan. Awak makanlah dulu.")}`: speaks the longer text, keeps the beginning. Put a full stop or `...` after the words you want, so that there is a pause to cut in |
| flat | feeling first and concrete: "holding back tears, low voice, slow" |
| over-acted, too high | calmer words: "quiet", "low voice", "calm"; not "crying", "shouting" |
| shouted lines all come out too fast | "very slow, cold, menacing, low voice": a man who does not need to shout is worse than one who does |
| unlucky | `voice <ep> n03`: new takes; `take <ep> n03=253` chooses one of those in `work/tts/n03/` |

After a recording changed, run `plan` and look at that shot again: its length and all its word times have moved.

Which take is in the film stands in `takes.json` beside story.py; it is written by `voice` and `take` and committed with the story. So another session that needs an old film again
(advert, shorter version, new ending) runs `voice` and gets exactly the recordings of the published film, one take per line instead of three.

## 4. A new voice

In story.py:

```python
VOICES = {**{k: BANK[k] for k in ("isteri", "ibu")},
          "ustaz": dict(seed=1, tint="#e2f0ff", hot="#8fc7ff", over=12.5,
                        design="A calm Malay man in his fifties, warm low voice, friendly teacher, slow",      # age, sex, sound, manner, pace
                        text="Dua atau tiga ayat yang memang orang ini akan cakap, lebih kurang lima belas perkataan.")}
```

`bash studio audition <episode> ustaz --takes 4` prints height, pace, wrong letters and the closest existing voice of every seed. Take the
one with no wrong letters, 2-3 words/s and a likeness below .75 to everybody it speaks with (`ustaz=5-9` tries further seeds); write its
number into `seed`. If the
character will come back in later films, move the entry into BANK in `engine/voices.py`, give it a row in `NAMES`, let the story take it from BANK, and run
`bash studio voices <episode> --accept`: that keeps the sample in the skill and its print in `voice_prints.json`. Approved voices are never replaced by it. Then renew the package in Drive.

## 5. Music: score.py

Eighteen cues, all cut from the first film's score: same instruments, same four notes (G C D E) as the family's motif. That is what makes
every film sound like one series. Take the cue whose *meaning* fits, not the loudest.

| cue | plays under | length |
|---|---|---|
| question | the hook | 5-7 s |
| twist | sudden luck that turns bad (hook with a reversal) | 6-9 s |
| motif | title card | 2.5-3 s |
| home | poor but together, everyday warmth | 15-30 s |
| threat | temptation, danger | 10-20 s |
| devotion | standing firm, a brave act | 15-25 s |
| care | somebody is always there | 15-30 s |
| fortune | things go uphill | 8-15 s |
| empty | big and cold, alone, waiting | 4-12 s |
| distance | two people around one short line | 4-10 s |
| suspicion | finding out | 8-15 s |
| hope | one more hope, the way back | 3-10 s |
| discovery | seeing it with one's own eyes, growing to a cut | 6-12 s |
| shock | right after it, nearly silent | 3-6 s |
| confrontation | the hard talk | 15-25 s |
| heartbreak | the biggest moment, once per film | 8-14 s |
| comfort | somebody small cares, a hug | 6-15 s |
| resolve | ending and closing card | 10-20 s |

`bash studio list music` explains every argument. Give times by words and shots (`W("n05", "Dia")`, `B("morning")`), each cue starts where
the one before ends. Silence is a cue too: before the hardest line the music may simply stop for a second (end the cue early).
`level(tl)` returns extra loudness; leave it flat unless a whole part should step back.

New music is rarely needed. If it is, write a cue in score.py in the same way as those in `engine/audio/cues.py` (same instruments, C major
or A minor, the motif somewhere) and check it with `from music import audit`: it lists notes that rub.

A film without voices needs music written for it, in beats: `m = Beats(Score(), BEAT)`, then `m.note("pf", 15, 2, "E5", 66)` starts on beat 15 and lasts two (`chord`, `line`, `arp`, `swell`, `pedal`, `motif` in the same way). Pattern: `episodes/rm5_sehari/score.py`.
What keeps it calm: one instrument leads, the strings only hold; each thing has a colour of its own (music box = tin, celesta = sweet drink); a note of the melody does not ring into a chord a semitone away (shorten it); and nowhere a hole, so let held
chords overlap by .05 of a beat.

## 6. Sounds: sound.py

First the place, then the feet, then the few things the eye sees happen.

- `bed("crickets", t0, t1, -31, ...)`: every shot stands in a place that can be heard: rain, patter (on an umbrella), roof (rain on tin), wind,
  city, crickets, birds, sizzle. Beds overlap by .3 s at a cut. -25 to -34 dB, rain up to -22.
- `F.footsteps("sorry", -25, hard=.5)`: steps on the exact frame a foot lands. .1 barefoot, .3 sandals, .6 shoes, 1 heels.
- `hit(fx.cloth(5), t, -23)`: a thing that happens: a hug, a door, a phone, a coin. Times from `b[shot] + V[shot].w(line, word)`.
- One or two "inner" sounds per film for the big moment: heartbeat, boom, riser, whistle.
- Between words rather than on them; nothing that is not visible or felt in the picture.

`bash studio list sound` has all of them. Give each a different seed when it repeats.

## 7. The mix

`bash studio mix` always does the same: voice cleaned and levelled, background dipped once per line so that every word stands 12-13 dB above it
(no pumping), -14 LUFS, peak below -1 dB. Read the table it prints: `speech over background` should be 10 dB or more in every line. If a
line is lower, a loud sound sits on it: move or lower that sound, do not raise the voice.
