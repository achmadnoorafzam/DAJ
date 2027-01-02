# "Tidak cacat": the checks and what to do about findings

The user's first wish was a stickman that is not deformed, and what they praised was that it moves without defects. A viewer notices one wrong
hand and stops believing the story. So a film is finished when the machine *and* your own eyes are satisfied, in this order: pictures, movement,
sound, file.

## 1. While drawing: look

A shot that was not looked at is not done. After each shot: `bash studio sheet <ep> <shot> --every .5`, open the picture and ask:

- Is it clear within half a second who is where and what they feel?
- Do hands touch what they should: handle, shoulder, table, other hand? Is something floating or stuck in a body?
- Is anybody hidden, cut off at the edge, or under the captions? Two heads need 60 px of air (unless they hug).
- Is the thing from the last shot still there (phone on the bench, wet hair, same clothes, same side of the picture)?
- Does it look different from the shot before?

For every walk, turn, hug, hand-over and sitting down also `bash studio frames <ep> <t> 16`: go through the movement picture by picture.

## 2. The audit: `bash studio audit <ep>`

It draws every frame and measures it: bones, hands, jumps, gliding, reach, captions on faces.

| finding | meaning | cure |
|---|---|---|
| bones that change length | a pose was built from raw coordinates | use `Actor` or `pose()`; never move joints by hand |
| hands without an arm | an extra hand or arm was painted | draw the same arm again on top (see `hug`), never a new one |
| sudden jumps `hand moves 90 px in one frame` | two orders for one hand overlap, a turn with raised hands, `if t > x` switching a position | longer time (.4-.6 s), `.rest()` before `.turn()`, blend with `ss(t, a, b)`; if it is at a cut, put the change on the cut |
| figures that glide | x changes without steps | `.walk()`; for a step of 20-60 px also `.walk(t0, t0 + .4, x)` |
| hands that do not reach `stops 40 px short` | the person stands too far away | move the person closer, or `.body(lean=8)`; ignore under 12 px if the picture looks right |
| captions over a face | person too low or too big | camera up or smaller zoom; if it is a close-up, let the face sit higher |
| calm film: two texts at once, both halves moving, a moving camera (only with `CALM = True`) | more than one thing asks to be looked at | let the second wait until the first is finished; if both have to act, `TOGETHER = {"shot": "why"}` in story.py |

Look at every finding with `frames`. If it is meant to be so (a blow, a comic jump), write it down in story.py:
`LOOKED_AT = {"slap": "she pulls her hand back in shock, checked frame by frame"}`. Never silence a finding without having looked.

The audit cannot see taste: legs crossing oddly in a turn, a face that does not fit the line, an empty picture. That is what section 1 is for.

## 3. The finished file: `bash studio check <ep>`

Fourteen objective checks: format, length, size, loudness, peak, picture and sound in step, no black or frozen parts, no holes in the sound, no dangerous
flashing, no private data. All have to be ok.

- too big: `render --crf 31`; every +1 saves about 8 %. Rain and falling things cost most.
- frozen picture: a shot without any movement; add a camera `push`, dust, breathing people.
- limiter, loudness or "no clipping": one very loud sound; lower that `hit`, then `studio sound <ep>` puts the new mix into the finished film in a minute.

## 4. `bash studio listen <ep>`

The recogniser listens to the finished film, with music and rain. A line marked CHECK is hard to understand for people too: more distance to
the music, a clearer take, or simpler words. Names and rare words may be spelled differently by the machine; compare by sound.
A word or two alone ("Kau?") is heard a second time with half a second of quiet around it, since the machine mishears words that stand by themselves. A film of 20 minutes takes about 13 minutes.

## 5. Your own eyes, last time

`bash studio joins <ep>` first: last and first picture of neighbouring shots side by side. Within one place and one moment nobody may be somewhere else, or hold something else, without having
been seen going there or taking it. Then `bash studio sheet <ep>` for the whole film, plus `at` for the four pictures that matter (hook, hardest line, turn, closing card). Read the captions
in one go: spelling, no Indonesian words, every line there. Then hand it over.

## 6. Mistakes already made once

- Phone held in front of the face, or passing it on the way down: use `EAR`; elbow and hand then find the natural way by themselves.
- A thing vanished between two shots: put it down in the picture first.
- "Mak peluk telefon", but the phone was hidden under the scarf: what the narrator names has to be seen, in front, big enough, from the first moment.
- Knees showing through a skirt: engine repaired, cloth now runs over the lap. Look at the knees whenever somebody sits in a new way.
- The visitor's hand stopped in the air above the bed: chair 200 px closer.
- A caption of one word left alone ("nak."): write the rows by hand in CAPS.
- An embrace with four arms: the arm in front is the same arm, drawn again.
- Feet and important things under the captions: action stays above y 1390.
- A two-word line that sounded like a bark: `say=` with a longer sentence.
- A car driving through the house: `house=False` in shots with traffic.
- A thought bubble cut off by the edge once the camera had moved in, or still there behind the closing words: judge its place at the end of the shot.
- "Bekal" that sounded like "bekas": the recording check now names such words. The cure was "very slow" and a "..." where he breathes.
- Everybody moving at once: nobody was watched. One movement at a time.
- A big scene that nobody understood without sound: the picture has to tell it alone.
- Footsteps far too loud (the desk counted the same walk once for every picture it looked at): engine repaired; the levels in audio.md now mean what they say.
- An umbrella that swung from side to side while its holder turned: keep the hand on a fixed point (`Wd`) from before the turn, and set the elbow for the new
  direction exactly in the middle of the turn: `.turn(t, 1).hands(t + .1595, t + .1605, F=POINT)`; start to walk after the turn (`t + .40`).
- "Kejarkan dia ke hospital", but they strolled: for running, 200 px/s or more, long steps, lean 12, and let them come into the picture from the side.
- A picture that changed two seconds too early: "Dia" was found in "demi dia", because capital letters make no difference. A word spoken twice in a line
  is asked for with `A.w("n15", "Dia", n=2)`; the engine now says so when the number is missing.
- After a turn the hand that was in front is the hand behind: `hold` stays with the physical hand, so give both hands a new target after a turn, or the umbrella
  ends up behind the back.
- Something jumped on to its nail because the arm was too short: let the hand slide along the thing (move the thing in `hold`'s function), do not stretch.
- A hand that hovered above a child's hair: lean the body 10-15 degrees towards the child and come closer; then the hand lies on the hair.
- An elbow that flipped although nobody moved fast: the hand passed straight through its own shoulder. Stand 15 px aside, or set `bend=-1` for that movement.
- A smile that nobody saw: a face needs .8 s of quiet after the last word, otherwise the cut takes it away. More `post`.
- A blow is never drawn. Shadows on the wall, a raised arm, white, black, silence, a glass that falls, and then the face of the one who had to watch: this is stronger, and
  platforms have less reason to limit the film.
- A low sound (boom, door, engine) that is not there on a phone: below 300 Hz a phone plays nothing. Give it a second part between 300 and 2000 Hz.
- An arm that swung once round the whole body: from behind-below to behind-above the only way leads through the front. Give a target on the same side
  (`B=(-88, 36)`: her hand stays in front of the child she protects).
- A ring that waited outside the picture was peeping in at the edge for two seconds: park things at least 200 px outside, or draw them only when they are needed.
- A sequel in a new session that began with questions the last session had answered: who is who, what happened, what the user likes. It is written down now: series.md. Keep it true.
- The published film could not be made again in another session, because nobody had noted which take was in it: `takes.json` is committed with the story.
- "The recipe gives the same voice" was true for one kind of processor only. The voice lock compares; the originals are in the package in Drive.
- A plate that glided the last centimetres by itself: the table was lower than her hands could reach. Lean the body (20-25 degrees), and let the thing follow the hand (`j.hF`) until it stands.
- An arm that crossed his own face while he lifted something: lift it *beside* the face (a target relative to the shoulder, `(106, -86)`) and let him walk off with it (`walk(..., turn=False)`).
- A stool swung over the head covered her face: at the height of the waist, like a ram, the face stays free, and the face is what people look at.
- Gestures became too quick after the recording, because imagined words had been longer than the spoken ones: run the audit again once every line is recorded, and tie the end of a
  gesture to the *next* event (`tg - .56`) instead of counting from the last one.
- A name the recogniser does not know ("Shila" is written "Sheila", "nekad" "nekat", "nakal ke" "nakalkah", "tu" "itu"): such lines get a bad score although they are right. Choose their take by
  hand: like above .85, pitch within 4 semitones, everything else in the line heard correctly.
- The word that carries the hook was heard as another word: "suami aku bakar" (burned) as "bakal" (will), because the sentence ran on and the fire roared up on that very word. Give such a
  word a pause of its own in the text ("bakar... satu-satunya"), and let the cut and the sound strike in that pause, never on the word.
- "Jangan pergi" came out as "jangan per": a line spoken inside a longer sentence (`say=`) was cut through the stop in "per|gi", since the recogniser's word times can be .4 s early. The
  cut now goes to the next real pause; write one after the words you want (`say="... pergi... jangan ..."`). A CHECK from `listen` on a short, soft line is a real fault until proven otherwise.
- "Adik nakal ke?" was heard as "adil makan ke", but only in the finished film: the take had been chosen by its low score, with one word at .46. `voice` now says
  `unclear nakal 0.46` next to such a take: if the word matters, take another one. Repair all such lines before rendering, each new length costs a full render.
- A word that lit up late in the caption, only at its second syllable ("ba-KAR"): the stop inside it counted as a pause. `PAUSE` in story.py is the shortest silence that counts (16, since film 4 of the series 19, because slow voices stop longer); it is in the template. If a caption then stays less
  than half a second ("Pergi..."), join it with the next one: `"Pergi... / sebelum tuan balik."`.
- A tower that fell in one second behind a cloud of dust that was there at its full size in the first frame: `puff` is for a step or a dropped cup. For big things let small clouds be born one after
  the other, grow and thin out (`debu` in gelang_ditebus/shots.py), and give the fall two seconds.
- The child was missing in one shot between two others in which she stood beside her mother: whoever is within an arm's length belongs into every picture that shows the feet.
- "Jangan kelam kabut": no line was quick, but everything happened on top of the words. First the sound or the movement, then the sentence about it; a second of silence after the big ones. And a
  cue of cues.py is not stretched far over its length (the pulse of `discovery` runs faster and faster for as long as it lasts): begin it later, with two quiet bars of one's own before it.
- The boy was seen, and his caption stood there, a second and a half before anybody spoke of him ("berjeriji... dan ada seorang budak"): the recogniser had put the short word "dan" before the silence
  instead of after it. The engine now follows the dots and full stops of the script (timeline.py, `_snap`). If a cut seems to come early, compare the word's time with the silence.
- A dark crescent at the edge of the picture for one second: the hair of somebody who stood just outside a close shot. In a shot of one person of two, look at both edges of its first and last frame.
- "Gelang ni", the words the whole film is about, was heard as "kelam ni" in the finished film, although the recording was clear and lay 10 dB above everything: a small bell half a second before
  it was still ringing over its first letter. Put such a sound after the word, on the glint, not in the breath before it. `studio sound` changes that without drawing the film again.
- "...di depan anak aku" ended with "anak": the recogniser writes "Sheila" for "Shila" and "itu" for "tu", and the two extra letters made the cut after `say=` come one short word too early. The engine now compares
  the neighbours as well. A last word that the log marks as missing (`aku/-`) is really missing.
- The first sentence of a film was spoken with an Indonesian accent. All checks had passed, because they compare words, and the words were right. Since film 5 `voice` also prints how Malaysian a take sounds; below .80 choose
  another one (audio.md, 3).
- The hook showed the person whose coming is the surprise of the last minute; then only the face that saw him; even that was too much. Ask of every picture and every word in the hook: does somebody who stops here now guess the end?
  A strong hook needs one conflict, not two.
- People were in the house, and in the next picture out on the road, with the man who had been between them and the door standing before them (film 5). Every single shot was clean, all checks had passed, and the viewer saw a
  broken film. An escape needs its steps, without words: who holds him back, how they get past him, how he follows. In the same film an umbrella was suddenly in a child's hand; now one sees who brings it and hands it over.
  A hand that held something keeps it, or puts it away where one sees it: into a pocket (`dengar`), on the bed (`simpan`), into a fist (`kahwin`). A car stands where it stopped, or stops where no later picture looks (`kereta`).
  If people stand somewhere else in the next picture, let the last step of the one shot go on in the other (`gegar` > `bilik`), and use a soft change when it is another day.
- Mira's hand was meant to lie on Sofea's, but it stopped in the air: a hand that follows somebody who is drawn later does not know where they are. Ask before drawing: `solve(s.pose_at(t)).hF`.
- Half of a picture had no ground: the camera had gone beyond x = 1335, where the painted village ends. After a wide camera move look at both edges.
- A cut between two nearly equal pictures looks like a fault. Either change place and size clearly, or end the camera and the poses of one shot exactly where the next one begins (`lari` > `angkat`, `siren` > `bangun`): then nobody
  sees the cut at all.
- The stick of an umbrella lay before a child's eye during the saddest sentence, and it jumped behind her head when the hand sank below the shoulder. Hold it beside the face, upright, and keep it in front (`di_depan_muka` in film 5).
- The last picture had grown a question, a help line and a cut-off shop sign around the word "TAMAT". What is in the last picture stays in the memory: one word, free sky around it, nothing else with letters.
- Five films in one (`satu_payung_penuh`): what nobody had noticed between two films was plain when they stood side by side. The mark on Mira's cheek was missing in the last seven shots of one film and in the first three of another; two people
  looked at somebody who had not come yet; the rain on the same road was suddenly 8 dB quieter; the music of left-out shots fell on the first second. Look at both sides of every seam, in the picture and in the sound, before drawing.
- `joins` on the older films (made before that check existed) found nine places where somebody suddenly sat, stood or held something else: Shila behind her mother and in the next picture before her, in her father's arms and then under the
  umbrella again. Two got their walk (.6-1 s of it at the start of the shot, before the line), the other seven a dissolve of .30-.40 s instead of the cut (`lembut` in `satu_payung_penuh/bahagian.py`).
- A film drawn while its voices were being recorded: takes needed three to eight times as long (193 s instead of 31), because two threads of the voice shared one processor and the others waited for
  them; a lower priority (`nice`, `chrt -i 0`) does not prevent that. Record first and draw afterwards, or give each its own processors, on a computer with four: `taskset -c 0-2 bash $S/studio voice ...`
  (three threads are about as fast as four) and `taskset -c 3 nice -n 15 bash $S/studio ...`. But three threads speak a little differently from four: the same number is another take. Lines that have to
  come out as in an older film (36 of 36 did, to the last digit of the score) need all processors, so draw later.
- A man sat on his sofa, and in the next picture, from the same camera, he lay on the floor (`satu_jam`): between two shots with one camera everything has to go on. Write the whole movement once as a function of the time since the
  first of these shots (`a_tua(u)`, `u = A.since("tiga", t)`), and let all of them draw it.
- Somebody lying flat is `body(lean=90, hip=-.416, hipx=..., lF=, lB=)` with both feet planted behind, not a turned canvas: then the audit understands it, and the way down can be seen. The first version stretched his legs in one frame;
  the feet now go back one after the other.
- A thing from hand to hand: both hands aim at the same point of the world (`Wd(x, y)`), and that point is nearer than 115 px to both shoulders. The audit found three hand-overs in one film whose hands did not reach.
- Their hands met, and both had their eyes shut: blinking follows `seed`. Before the last render look at the face in the two or three frames that carry the film, and take another seed if it blinks there.
- A shop counter ended exactly at the edge of the picture, and its outline stood there as a thin dark line: whatever goes from side to side runs 100 px beyond both edges.
- Words that came while the old picture was still fading lay across a face of that picture: after a `fade` let them pop in when it is over.
- "Kurangkan distraction" (the owner, after `satu_jam`): every room, clock, drifting camera, heart and second text had been made with care, and together they hid the two choices. Ask of everything on the screen: would the story miss it? Then take it out.
- Two people on an empty ground, one fading into the other: for a third of a second there stood a ghost with two heads, and the colour of his money lay over both. In a room nobody notices it, on an empty ground everybody does. Let them go first and the next ones come
  (`there`), and never move the background.
- A hand that held the wrong thing after a turn: `hold(side, fn)` chooses the hand by the way he faces at `t0`, which is the start of the shot if nothing is said, and `hands(...)` by the way he faces at the end of the movement. After a turn give `hold` a `t0` after it.
- Something lifted over the head looked like a hat, and the near arm lay across his face: let him face the other way and lift it with the far hand, a little in front of his head (`B_menghulur`).
- The headlight of a repaired motorbike (`lights=1`) was the brightest thing in the film. A yellow lamp and a short soft beam say the same.
- Both blinked in the same frame, because they are one man drawn twice: give the lower one another `seed` as soon as the two no longer do the same thing.
- A straw that ended in his cheek, a cup that slid through a banknote: ask the pose for the mouth (`j.head`) while drawing, and decide for every moment what is in front.
- Music without voices is judged by a viewer and measured by you: look for notes a semitone apart that sound together, and print the loudness beat by beat. It has to sink before the turn and be strongest where the hands meet.
