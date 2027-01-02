# The look: what never changes

The user chose this stickman: "aku suka stickman ni ... yang berubah hanya story". So the design is a fixed cast, like the characters of a comic
series. It is not described here so that it can be copied by hand; it is in the code, and this page says which parts are locked and why.
The approved pictures are `sheets/*.webp`; look at them before the first film of a session.

| sheet | shows |
|---|---|
| `1-watak.webp` | the cast with sizes and code names |
| `2-rangka.webp` | the skeleton, its measurements, how far joints go |
| `3-emosi.webp` | the eighteen faces |
| `4-gerakan.webp` | walking, turning, sitting, reaching, speeds |
| `5-posisi.webp` | holding, giving, hugging, sitting, phone, motorbike, bed |
| `6-barang.webp` | things |
| `7-latar.webp` | places |
| `8-bingkai.webp` | frame plan, caption colours, camera |
| `9-watak-siri.webp` | who is who in the series "Satu Payung", with voices, and nine more faces |
| `10-dua-pilihan.webp` | the divided screen of the series "Dua Pilihan", episode 1: where everything stands, what the line can do |
| `11-bingkai-tenang.webp` | the calm divided screen, the rule since episode 2: empty place, one movement, one text, the three background colours |

## Locked

| what | value | why |
|---|---|---|
| Bones | head R 56, neck 12, trunk 132, upper arm 64, forearm 62, thigh 84, shin 86, in every pose | limbs that grow or shrink are what makes cheap stickmen look broken |
| Limbs | black, 12.5 px, round ends, joint in the middle bends the right way | one line style = one world |
| Outline | `INK` #24222c, 5.2 px around body and clothes | ditto |
| Skin | #fff7ec with a soft shade, round pink cheeks | friendly, reads well on a phone |
| Face | two oval eyes with lights, short brows, one-line mouth; tears are drops | feeling at a glance, no nose, no realistic parts |
| Hands | round, one per arm, always at the end of a forearm | never fingers, never extra hands |
| Build | one size per character (sheet 1) | recognised from film to film |
| Clothes | what each LOOKS entry says | wife = pink scarf and purple dress, always |
| Ground | y 1262, soft round shadow under everybody | nobody floats |
| Captions | Baloo 2 ExtraBold 66 px, dark outline and pill, spoken word coloured per voice, y 1424 | readable without sound |
| Title, closing card | `title_words`, `end_words` | the series recognises itself |
| Frame | 1080 x 1920, 30 fps, slow camera, 3-5 layers of depth | |

## Allowed

- **New clothes or a new person**: colours and accessories through a new LOOKS entry in the episode (acting.md, 9). Same bones, same face.
- **New things, new places** in the same line work.
- **Another mood of light** through `layer(c, cf=...)`.
- **A new look for a known character** (older, rich, ill) as its own LOOKS entry with the same `size`, `seed`, hair or scarf.

If the user asks for something that breaks a locked row (realistic faces, thicker bodies, another style), it is their series: do it,
but as a copy with its own name, and say that it leaves the "Satu Payung" look, so that they can always come back.

## The design lock

`bash studio same` draws all eleven sheets again and compares them with the approved ones (5 seconds). A head one pixel larger is found.
Run it after any change in `engine/`, and once before the first film on a new machine.

- "the design is unchanged": go on.
- CHANGED, and you did not mean to: undo it. The picture it saves shows the changed places in red.
- CHANGED only because something was added that should stay (a new thing on sheet 6): look at the new sheet, make sure that nothing else is
  red, then `bash studio same --accept`.

The voices have the same kind of lock: `bash studio voices` (audio.md, 1).
