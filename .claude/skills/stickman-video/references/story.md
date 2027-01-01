# The story: the only part that is new every time

The pictures, the voices and the music are settled. What makes somebody stop scrolling, stay and comment is the story, so give
it the most thought. Write it before drawing anything.

Contents: 1 what the viewer is like · 2 the shape · 3 the object · 4 the lines · 5 how much fits · 6 the four rows that sell it ·
7 limits · 8 a worked example · 9 checklist

## 1. The viewer

Somebody in Malaysia, on a phone, thumb already moving, often with the sound off. They decide in two or three seconds. They stay
for a question they want answered, and they comment when they recognise their own mother, husband or mistake.

## 2. The shape

| part | share | what happens | "Satu Payung" (169 s) | "Mak Masih Tunggu" (45 s, `template/`) |
|---|---|---|---|---|
| Hook | first 3-6 s | the whole contradiction in one breath, told by "aku" | "Aku pernah tolak lelaki kaya demi suami aku yang miskin. Tapi bila suami aku dah kaya, aku pula yang dia tolak." | "Setiap malam, mak telefon aku. Dan setiap malam... aku cakap aku sibuk." |
| Title | 2-3 s | the promise: object or feeling | SATU PAYUNG | MAK MASIH TUNGGU |
| Before | 15 % | small, warm, concrete; the object is introduced | one umbrella, three people, he gets wet | mother smiles at the phone |
| Test | 20 % | somebody pays a price for love | she sends the rich man away, sells her bangle | - |
| Change | 15 % | luck, work, money, time: something shifts | the company, the big house | the phone is silent |
| Distance | 15 % | shown with small signs, not explained | an empty chair, a collar | - |
| Truth | 15 % | seen with their own eyes; the hardest line, short | "Awak dah tak layak berdiri sebelah saya." | she fell asleep hugging the phone |
| Turn | 10 % | the smallest person or the object gives an answer | the child holds the umbrella over her | she puts the phone aside: he is here |
| Ending | 10 % | dignity instead of revenge, one sentence to keep | "Orang yang temankan kita masa hujan..." | "Mak kita tak perlukan duit kita. Dia cuma perlukan kita." |
| Closing card | 3-5 s | message in 2 short rows + a question | a question about loyalty | "Siapa yang masih ada mak?" |

Short films can skip Test and Distance, never Hook, Truth and Turn. The hook gives away *what* happened; the film is about *how*. It tells the conflict of
the middle and is silent about the surprise of the end: no person, no thing, no word, no startled look that hints at it (film 5).

## 3. One object

Choose one everyday thing that a child could draw and let it come back at least three times with a changed meaning: given, in
danger, gone, given back. An umbrella (protection), a phone (waiting), a lunch box, a pair of shoes, a key, an old watch, a plate,
a motorcycle helmet. It is what people remember, it is the title and it makes the last picture work without words.

## 4. The lines

- Everyday spoken Malaysian Malay: *aku, abang, mak, tak, nak, dah, masa tu, sekali pun*. No textbook language, no Indonesian
  words, no English unless the character would say it. Write numbers as words, avoid abbreviations: the voice reads what is written.
- 5 to 12 words per line. One thought per line. If a line needs "dan" twice, it is two lines.
- "..." is a breath and a comma a short one; the captions break there too. Put the word that hurts at the end of the line.
- Tell acts, not feelings: not "dia sangat setia" but "dia bagi aku payung, dia sendiri basah".
- The picture must say something the line does not. Line: "Aku cakap aku sibuk." Picture: he looks at her name and taps it away.
- The narrator is the person it happened to ("aku"). Dialogue is rare and short, one third of the lines at most; it hits harder.
- Lines of 1-3 words sound odd when a voice model speaks them alone: see `say=` in audio.md, or join them to the next sentence.
- After a heavy line leave .7-1.2 s of silence (`post` in PLAN). Tears need time.

Delivery (fifth field) is English, 3-6 words, feeling first: "quiet, regretful, slow". The voice model follows it.

## 5. How much fits

Narration runs at about 2.2-2.6 words per second plus pauses. `studio plan` shows the length before anything is recorded.

| film | lines | words | shots |
|---|---|---|---|
| 45-60 s | 8-11 | 60-85 | 9-13 |
| 90 s | 14-17 | 120-150 | 15-19 |
| 150-170 s | 23-28 | 190-250 | 22-28 |
| 4-4½ min | 36-40 | 270-300 | 40-45 |

Stay under 175 s when the user wants "bawah 3 minit". For a longer film they agreed to, set `LONGEST` in story.py (episode.md); past three minutes the
story needs a second turn in the middle, and a picture without words every 40 s or so. Length is not quality: use what the story needs. Two to four speaking
characters are plenty; the permanent voices are listed by `studio list voices`.

## 6. The four rows that sell it

Decide these first, they are the film in miniature: (1) hook line, (2) cruellest or saddest line, (3) turn picture without words,
(4) closing sentence. If these four do not move you, more shots will not help.

## 7. Limits

- Invented people only. No real names, brands, politicians, preachers or cases from the news.
- The one who is hurt keeps their dignity and moves on; no revenge, no violence in the picture, nobody hurts themselves. Children are
  never harmed.
- Nobody is evil because of race, religion, job or sex. A story about an unfaithful husband is about this husband.
- Do not beg for likes or shares ("share kalau sayang mak"): Facebook shows such posts to fewer people. Ask a real question instead.
- If the user's idea points at somebody they know, change the details so that the person cannot be recognised.

## 8. When the user gives only a sentence

Do not come back with questions; choose the point of view, object and ending yourself and tell them in one line what you chose. Ask
only when there is no theme at all: offer three one-sentence ideas and let them pick. When they do describe events or an ending,
keep to them exactly; what they told you is the story.

## 9. Before drawing

- Read the captions alone, without pictures: is the story clear? Then imagine the pictures alone: still clear?
- Is the contradiction out within the first line? Does the first picture already show it?
- Does the object appear at least three times? Is the hardest line the shortest?
- Is every place, prop and outfit in `studio list sets props looks`, or worth drawing new?
- `bash studio plan <episode>`: length right, no shot longer than 9 s without something changing in it?
