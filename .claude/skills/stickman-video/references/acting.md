# Drawing and acting: shots.py

How to put characters, places and movement together so that they look like every earlier film. The complete list of functions,
always up to date: `bash studio list acting faces looks sets props`. What everything looks like: `sheets/*.webp` in this folder.

Contents: 1 the picture · 2 a shot · 3 the Actor · 4 hands · 5 rules of movement · 6 scenes to copy · 7 light · 8 special pictures ·
9 something new

## 1. The picture

1080 x 1920, 30 pictures a second, x to the right, y down. All feet stand on `GY = 1262`. A camera `(cx, cy, z)` looks at the point
(cx, cy) with zoom z, and `push()` keeps the ground line at the same height on the screen for every zoom.

| zoom | what you see | use |
|---|---|---|
| 1.0-1.2 | the place, people small in it | first shot of a place, title, arrival, loneliness |
| 1.3-1.6 | people with some place around them | most shots |
| 1.7-2.1 | one or two people fill the picture | dialogue, feelings, a hug |
| 2.8-3.2 | head and shoulders: `face_push()` | the one moment that hurts; once or twice per film |

Below y 1390 only ground: the captions are there. At zoom z the picture is 1080 / z wide, so two people 200-260 px apart fit up
to z = 2. Change size or place at every cut; the same camera twice in a row looks like a mistake.

## 2. A shot

```python
from acting import *


def sorry(c, t, d, A):
    tb = A.w("s01", "balik")                                   # times come from the recorded words
    cx, cy, z = push(t, d, (560, 520), (1.5, 1.7), seed=7)     # slow camera move, different seed in every shot
    with layer(c, cf=WARMT):                                   # light of the whole picture (section 7)
        hut(c, cx, cy, z, t)                                   # 1. the place gets the same camera ...
        with cam(c, cx, cy, z):                                # 2. ... as everything that stands in it
            m = Actor("mother", 420, f=1, e=SAD).feel(tb, JOY)
            s = Actor("man", 900, f=-1, e=GUILT).walk(-.2, 1.4, 640).body(1.4, 1.9, nod=.5)
            m.draw(c, t)                                       # 3. back to front: who is drawn later stands in front
            s.draw(c, t, A.talk("s01", t))
    vignette(c, .5)                                            # 4. always last
```

A shot function is called for every single frame and must give the same picture for the same t: no `random.random()`, only
`random.Random(seed)`, `noise1(t, seed)`, `math.sin(t * ...)`.

## 3. The Actor

One object per person and shot; describe what happens in order of time, then `.draw(c, t, talk)`.

```python
Actor(look, x, f=1, e=NEUTRAL, y=GY)       # look: a name from `studio list looks`; f = 1 looks right, -1 left
  .walk(t0, t1, x)                         # turns first if needed; start before 0 (-.2) to come in already walking
  .turn(t0, f)                             # .32 s, the head goes through the front
  .hands(t0, t1, F=(84, 40), B="rest")     # F near hand, B far hand
  .rest(t0, t1)                            # both hands down
  .hold("F", held(phone, 0, -16), t0, t1)  # draws a thing at that hand; the hand itself is lifted with hands()
  .feel(t0, CRY)                           # a face from `studio list faces`, or ex(mc=.6, tear=1), or mixe(SAD, SMILE, .4)
  .body(t0, t1, lean=6, nod=.5, tilt=-5)   # nod 1 = looks down, -1 = up; lean and tilt in degrees; hip .5 = crouches
  .sit(t0, t1) / .sit(t0, t1, down=False)  # on a bench, sofa, chair or step whose seat is at GY - 98
```

Something that has been so from the beginning gets times before the shot: `.sit(-3, -2).hands(-2, -1, F=(50, 80))`.
Kneeling or sitting on the floor: `Actor("wife", x, y=GY + 34, seat="simpuh")`, `Actor("hub_home", x, y=GY + 28, seat="sila")`.
Children sit on a bench with `y=GY - 10`, their legs do not reach the floor.

## 4. Hands

`(ahead, down)` in pixels from the shoulder, seen from the way the person looks; the arm is 126 px long.

| target | looks like |
|---|---|
| `(6, 122)` or `"rest"` | hangs down |
| `(56, 26)` + `(62, 22)` | reads something held in front of the chest |
| `(84, 40)` | gives or takes something |
| `(74, 58)` + `(68, 66)` | opens both arms, invites |
| `(42, -40)` | hand over the mouth, sobbing |
| `(30, 44)` + `(26, 52)` | holds something to the heart |
| `(48, -88)` | waves (let it swing: `F=lambda q: (48 + 12 * math.sin(q * 9), -88)`) |
| `EAR` | phone at the ear; the elbow goes to the back by itself, the face stays free |
| `BAG_HAND` for B | bag at the far side |
| `(52, 80)` + `(46, 84)` | in the lap, sitting |
| `Wd(x, y)` | a fixed point of the scene: a shoulder, a table, another hand (`Wd(*other.j.hF)` after other.draw) |

Whoever holds something keeps holding it until it is put down or given away in the picture. Things do not appear in hands or vanish
from them; if they must, do it at a cut.

## 5. Rules of movement

These are why nothing looks broken. The engine takes care of the first four; `studio audit` finds violations of the others.

1. Bones never change length, so a hand that should touch something must be able to reach it: bring the person closer.
2. Every person has two arms and two legs. When an arm has to lie in front of somebody else, the same arm is drawn once more on top
   (`hug`, `bed` do it), never an extra one.
3. A standing foot does not move. People start and end a walk in a normal stand; if they come closer for a hug they take a step.
4. Hands travel in arcs around the shoulder, the head leads a turn.
5. Speed: walking 120-230 px per second (old people 100, children up to 260), a hand .4-.6 s, a face .4 s, sitting down .9 s.
6. One thing after the other: a person stops, then looks, then feels, then speaks. .2-.4 s between them. That is where the acting is.
7. Nobody is completely still: breathing and blinking are automatic, add a small `nod`, a look, a hand. But one movement at a time;
   whoever is not speaking listens.
8. Let hands come down before a turn. A hand at the face swings through the picture otherwise.
9. Put the word and the movement on the same moment: `.hands(tw - .2, tw + .2, ...)` with `tw = A.w(...)`; movement leads the word.

## 6. Scenes to copy

`template/shots.py` has these ready: phone call in two strips, phone at the ear and put away, a silent phone and a wall clock, a car at
night, somebody asleep on a bench, waking and standing up, putting a thing down, a hug, sharing a plate, closing card.

More of them (each one runs as it is):

```python
def in_the_rain(c, t, d, A):
    """Umbrella over somebody else: rain behind, people, rain in front with a dry place under the umbrella."""
    cx, cy, z = push(t, d, 540, (1.3, 1.45), seed=2)
    kampung(c, "rain", cx, cy, z, t)
    with cam(c, cx, cy, z):
        rain(c, t, 1.1, .5, .12, 5, near=False)
        with layer(c, cf=RAINY):
            u = held(umbrella, s=1.4, ang=5, kind="old")
            wet = Actor("man", 620, f=-1, e=SAD)
            w = Actor("wife", 250, f=1, e=SOFT).hands(-2, -1, F=(66, -6)).hold("F", u).walk(.2, 1.4, 430).feel(1.6, SMILE)
            wet.draw(c, t)
            w.draw(c, t)
            if u.at[0] < 440:                                            # he gets wet until the umbrella is over him
                head_wet(c, wet.j, t, 3)
        splashes(c, t, 1262, 1390, 26, .5)
        rain(c, t, 1.0, .75, .12, 9, clip=[umbrella_mask(*u.at)])
    vignette(c, .5)


def gives(c, t, d, A):
    """Something goes from one hand to the other: drawn once, first at his hand, then at hers."""
    cx, cy, z = push(t, d, 540, (1.7, 1.85), seed=3)
    with layer(c, cf=WARMT):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            tg = 1.5                                                     # the moment it changes hands
            a = Actor("hub_home", 440, f=1, e=SOFT).hands(-2, -1, F=(40, 60)).hands(.6, 1.2, F=(86, 60)).rest(1.9, 2.5)
            b = Actor("mother", 640, f=-1, e=SAD).hands(.9, 1.4, F=(86, 40)).hands(1.8, 2.4, F=(34, 48)).feel(1.7, CRY)
            a.draw(c, t)
            b.draw(c, t)
            k = ss(t, tg - .1, tg + .1)
            x, y = (lerp(p, q, k) for p, q in zip(a.j.hF, b.j.hF))
            envelope(c, x, y - 12, .8, -6)
    vignette(c, .5)


def at_the_bed(c, t, d, A):
    """A visitor holds the hand of somebody ill."""
    cx, cy, z = push(t, d, (560, 520), (1.3, 1.5), seed=4)
    with layer(c, cf=COLDT):
        ward(c, cx, cy, z, t, night=True)
        with cam(c, cx, cy, z):
            drip_stand(c, 214, GY + 6, t)
            hand = bed(c, t, "mother", 480, GY + 28, mixe(SLEEP, SOFT, ss(t, 1.8, 2.4)))
            chair(c, 600, GY - 98 + 38, -1)
            s = Actor("man", 600, f=-1, y=GY + 38, e=CRY).sit(-3, -2).hands(-2, -1, F=(50, 78), B=(44, 84))
            s.hands(.4, .9, F=Wd(*hand)).body(.4, .9, lean=12, nod=.5).draw(c, t)
    vignette(c, .55)


def on_the_motorbike(c, t, d, A):
    """Two people on an old motorbike; the camera follows more slowly than they ride."""
    x = 1130 - 220 * t
    cx, cy, z = lerp(740, 420, t / d), camy(1.4), 1.4
    kampung(c, "dusk", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        with layer(c, cf=DUSKT):
            ride(c, t, "father", x, -1, e=SMILE, behind="boy", e2=JOY, speed=220)
        dust(c, t, 20, .5)
    vignette(c, .45)


def supper(c, t, d, A):
    """A family on a mat on the floor."""
    cx, cy, z = push(t, d, 540, (1.35, 1.5), feet=1220, seed=5)
    with layer(c, cf=WARMT):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            bx, by = bulb(c, 540, 330, 330, t)
            mat(c, 540, 1286, 880, 170)
            eat = lambda q: (44 + 8 * math.sin(q * 3), 60 - 34 * max(0, math.sin(q * 3)))
            Actor("hub_home", 290, f=1, y=1290, seat="sila", e=SMILE, nod=.4).hands(-2, -1, F=eat, B=(40, 92)).draw(c, t)
            Actor("wife", 800, f=-1, y=1290, seat="simpuh", e=SOFT).hands(-2, -1, F=(48, 66), B=(30, 84)).feel(1.4, WARM).draw(c, t)
            Actor("girl", 545, f=-1, seat="simpuh", e=JOY).hands(-2, -1, F=(20, 58), B=(-10, 76)).draw(c, t)
            plate(c, 410, 1330, 1.0, "rice")
            plate(c, 700, 1332, 1.0, "little")
            pot(c, 560, 1364, .9, False)
            bulb_light(c, bx, by, .8)
    vignette(c, .6)


def the_look(c, t, d, A):
    """Close-up: only a face and what happens in it."""
    cx, cy, z = face_push(t, d, 540, LOOKS["wife"]["size"], seed=6)
    with layer(c, cf=COLDT):
        living(c, cx, cy, z, t, night=True)
        with cam(c, cx, cy, z):
            Actor("wife", 540, f=1, e=SOFT).feel(.8, SHOCK, .25).feel(1.7, HURT, .6).feel(2.5, CRY).body(1.6, 2.4, nod=.35).draw(c, t)
    vignette(c, .6)


def remembers(c, t, d, A):
    """Thought bubble: a small round picture of what somebody dreams of or remembers."""
    cx, cy, z = push(t, d, 540, (1.35, 1.45), seed=8)
    office(c, cx, cy, z, t, night=True)
    with cam(c, cx, cy, z):
        chair(c, 400, GY - 98)
        Actor("man", 400, f=1, e=TIRED).sit(-3, -2).hands(-2, -1, F=(66, 28), B=(72, 26)).feel(1.0, SAD).body(.6, 1.1, nod=-.2).draw(c, t)
        desk(c, 590, GY - 164)
        laptop(c, 540, GY - 164, 1.05, -1)
        bubble_who(c, 760, 760, 130, prog(t, 1.0, 1.4) * (1 - prog(t, d - .5, d - .2)), Actor("mother", 0, f=1, e=JOY), t)
    vignette(c, .55)
```

A montage ("setiap hari ...") is one shot that draws a different small scene per time window: `if t < 1.2: ... elif t < 2.4: ...`,
each window with its own camera, cut on the beat of the sentence.

## 7. Light

| mood | place | `layer(c, cf=...)` | extras |
|---|---|---|---|
| warm home | hut, living | WARMT | bulb + bulb_light, steam, dust |
| happy day | kampung day / dawn, living | - | dust, birds in the sound |
| evening, promise | kampung dusk | DUSKT around the people | glow(c, 760, 1000, 520, "#ffb060", .28) |
| night, waiting | kampung night, ward night | NIGHT around the people | lamp_light + street_lamp, headlights |
| rain, sorrow | kampung rain, city | RAINY | rain in two layers, splashes, head_wet |
| cold wealth, distance | mansion, longhall, office night | COLDT | chandelier, clock_face, a lot of empty space |

Outdoors the layer goes around the people only (the place already has its colours); indoors around everything. `glow` adds light and
is drawn after the people. `vignette` .35 by day, .5-.6 at night.

## 8. Special pictures

- `label(c, "5 TAHUN LALU", t)`: time and place.
- `title_words`, `end_words`: always for the title and the closing card. The closing words stand at y 290-500, so keep faces, lamps and
  bubbles out of the upper third of that picture; a bubble has to be gone before they come.
- `strip`: two places at once. `stage(c, spots)`: a black room when only the feeling counts. `mirror`: wet ground.
- `bubble_who`: a person somebody thinks of, always complete from head to feet. `bubble_pic`: any other thought. Both pop by themselves.
- `flash(c, bump(t, a, a + .05, a + .08, a + .4))`: a blow; not more than two in one second.
- Hearts, sparkles and coins rarely: one small effect is charming, five are cheap.

## 9. Something new

**Another outfit or person**: change colours and accessories, never the build. At the top of shots.py:

```python
LOOKS["cikgu"] = dict(LOOKS["neighbour"], tudung="#8fb7e0", col="#39557f", col2="#6f8fb8", seed=21)      # own seed = own rhythm of blinking
```

Somebody who comes back in a later film moves into the engine: series.md, 7. A full beard is `beard="#1d1b20"`, a bride's crown `crown=True`, a groom's golden cloth
`sampin=True`; look at `bos` and `pengantin` in rig.py.

**A thing or a place**: draw it in shots.py from the helpers in `studio list drawing`. To belong to the same world it needs: an outline
in `INK` (5-6 px; 4 for small details) around simple closed shapes via `shape(c, path, colour)`, two or three soft tones (`shade(col, .2)`,
`lin(...)`), round corners, no text except a short sign, light from above. Places: wall above y 1180, floor below, drawn once with
`bg(c, "key", fn)` and moved with `with cam(c, cx, cy, z)`. Look at `ward` in sets.py as a pattern. If a later film could use it too, move
it into the engine, add it to sheets.py and run `bash studio same` (quality.md).

**Drawn already in an earlier film**: look into the `shots.py` of the other episodes before drawing it again, and copy the function. In
`episodes/satu_payung_2`: a child ill on the mattress with a cloth on her forehead (`fever`), the father running through the rain with her in his arms
(`carrying`, `running`), the entrance of the emergency ward (`emergency`), a hospital payment desk by day and by night (`hall`, `desk_front`), a bill as large
as the screen with a sum that counts up and a stamp (`bill_page`), a table with kuih and a visitor with presents (`kuih_table`, `visit`), two hands and a ring
(`big_hand`, `ring`, `rings`), an umbrella sewn by hand (`cloth`, `sewing`), a dark stage with one light (`chose_him`).

In `episodes/bawah_bumbung_dia`: a wedding with palm blossoms and a golden umbrella (`majlis`, `manggar`, `petals`, `payung`),
a grand house outside and inside with barred windows and a door that opens (`halaman`, `rumah`, `dewan`, `balai`, `barlight`), a gate, a padlock, keys and a lock that
does not give way (`gate`, `gembok`, `gugus`, `tombol`), a divorce letter and a ring that dances (`cerai`, `cincin`), torn school shoes (`kasut_putih`), a kuih kitchen and
stall (`dapur`, `uli`, `gerai`), a car through a puddle (`roda`), a phone that buzzes with a name on it (`telefon`), a drawing by a child, crushed and smoothed (`kita`,
`paper_ball`, `ratakan`), a plate and a glass that break (`sejuk`, `pukul`), falling coins and notes (`tabur`, `guling`), a camera that leaves through a barred window (`undur`).

In `episodes/selangkah_lagi`: two people asleep in a bed seen from its foot end, under an open umbrella (`bilik`, `katil`, `tidur`, `selimut`), a man who comes in at night and is only a
shadow (`masuk`, `dia`), fire in an oil drum with sparks, smoke and a match (`tong`, `dalam_tong`, `korek`, `nyala`, `percikan`, `asap`), paper that burns from its edges (`kita_hangus`),
an umbrella that burns down to its ribs (`payung_api`, `rangka`); a morning told by hands: curtains, an apron, an egg, a ribbon (`tirai`, `ikat`, `telur`, `reben`), a mirror
wiped clear (`cermin`), a bird that flies away (`burung_`), a breakfast table (`meja_makan`, `pinggan`, `cawan`), a door that falls shut on a face (`lambat`), a padlock and its hasp very
near (`pintu_dekat`, `hasp`), a bag that is packed (`beg_isi`); the front door cut open, inside and outside in one picture (`ambang`, `daun_pintu`), a fist on wood (`ketuk`), a stool as a
ram (`hentam`), a hedge with shears, a barrow, a hoe that breaks a lock (`gunting`, `sorong_`, `cangkul`, `pecah`); two who run hand in hand (class `Dua`), the way to a gate that comes
nearer (`jalan_keluar`), a shoe before a line on the ground (`terhenti`, `kaki_ragu`, `pecut`), a scrap of paper in the wind (`pulang`), a wide road in the rain (`jalan_besar`, `berpayung`).

In `episodes/gelang_ditebus`: a forearm in close-up with a bruise and gold bangles that slide (`lengan`), a door that opens on somebody (`pintu_depan`), two sides of a threshold (`ambang`), a child carried
on the hip (`mendukung`), two women on a sofa with a child at the knee (`duduk`), a person who walks with an umbrella over a child (`Berpayung`), a man with a cement sack on his shoulder (`pikul`), one
bangle from hand to hand (`dengan_gelang`, `hulur`).

In `episodes/satu_jam`: a big phone in front of a blurred room, a finger that comes in, hesitates and taps (`skrin`, `jari`, `riak`, `kabur`), somebody laughing on a sofa, somebody working at a table with a screwdriver (`malam_a`, `malam_b`,
`kerja`), a repair shop (`bengkel`, `kaunter`, `papan`), a hand that wipes the cracks out of a glass (`kaca`, `retak`, `tangan`, `alas`), a fall from the sofa on to the knees and then flat on the floor (`a_tua`: `body(lean=90)` with both
feet planted behind), lying at an edge and reaching down (`tiarap`), money from hand to hand (`duit`, `setahun`).

In `episodes/rm5_sehari`: a sweet drink that empties while somebody drinks, the straw always at the mouth (`air`, `A_mengambil`), a savings tin with a window (`tin`), RM5 notes (`rm5`, `seikat`), empty pockets pulled out (`poket`), a turn and a note that falls
through the slot (`ke_tin`), a tin opened and emptied with one hand (`B_ada`), a motorbike that smokes and runs again (`pentas_motor`, `asap`), a thing handed up to somebody who sits on the ground (`laluan`, `B_menghulur`, `A_menerima`).

**A divided screen** (two pictures at once, above and below): `from split import *`, and read the docstrings of `engine/split.py`; sheet 11 shows the calm frame, which is the one to use, sheet 10 the busy one of `satu_jam`. Both halves are ordinary scenes
with a camera of their own, only the feet stand elsewhere: `camy(z, CA)` above, `camy(z, CB)` below (`FA` and `FB` in the busy frame). At zoom 1.36 a grown man just fits below an open plate with two rows.

**A pose that Actor does not know**: `person(c, look, pose(x=, y=, s=, f=, lean=, aF=, aB=, lF=, lB=, ...), face, t, seed)` draws any pose from the same
bones. Look at frames of it (`studio frames`) before you trust it.
