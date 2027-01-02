# The two series: who they are, what has happened, what comes back

A session does not remember the one before it. This page does. Read it when the user says *sambungan*, *cerita tadi*, *watak yang sama*, names a film, or
speaks of "the wife", "the daughter", "the rich man" as if you knew them. After each new film write into it what has changed (section 7).

There are two series, and they never mix. **"Satu Payung"** (sections 1-6): one family, told with voices, minutes long. **"Dua Pilihan"** (section 8): a divided screen, one man,
two choices, 30-60 seconds of music and written words, nobody speaks.

Contents: 1 what is wanted · 2 the people · 3 what has happened · 4 things and places · 5 how the last sequel was built · 6 what the owner likes ·
7 keeping this page true · 8 the series "Dua Pilihan"

## 1. What is wanted

| the user says | do |
|---|---|
| "sambungan", "apa jadi lepas tu" | Go on from section 3. People, clothes, voices, wounds and things are as the last film left them. |
| "watak yang sama, gaya yang sama", another story | The cast are actors: same looks, same voices, another family. Nothing from section 3 is mentioned, and the red umbrella stays in its series. |
| all episodes as one film, "gabungkan", "filem penuh" | `episodes/satu_payung_penuh` is that film for episodes 1-5. Never join finished MP4 files, least of all the small copies in Drive: every part is made anew from the files of its old film (`bahagian.py`: leave shots out, keep their music and sounds), and `gabung.py` draws, mixes and joins. What a part changes stands in its own four short files. |
| "perbandingan", "comparing", "atas bawah", "Dua Pilihan", motivation | Section 8: everything about that series is there. |
| shorter, longer, as an advert, another ending | A copy of that episode's folder under a new name, beside the old one, so that the published film can be made again. Its `takes.json` lets `studio voice` repeat exactly the recordings of the film; only new lines are chosen anew. (Two old ones too: `s01` and `a01` of `satu_payung_2` come from the first film.) |

The wishes for the story come from the user, word for word. Everything this page leaves open is free.

## 2. The people

Picture: `sheets/9-watak-siri.webp`. In the first two films nobody has a name. For the third one the owner gave three: the wife is **Mira**, the daughter **Shila**, the new husband
**Azli**; in the fourth the first husband became **Rizal** and the other woman **Sofea**; in the fifth the first rich man became **Hakim**. They stay. The others have none yet ("pakcik"); do not invent names for them. Mira calls the child *Shila* or *sayang*, the child calls itself *adik*.

| who | looks | voice | how this person is | speaks |
|---|---|---|---|---|
| **Mira**, the wife, mother, tells every film | `wife` (pink scarf, purple dress, outside and in the old house) · `wife_apron` · `wife_rumah` (the same, faded: the big house) · `wife_masak` (faded, with apron) · `pengantin` | `isteri` | sews, cooks, sells kuih; proud, gentle. Was tempted once and held back. Never begs, never takes revenge | tells as *aku*; to men *saya / awak*, to Azli *saya / awak*; to her first husband *saya / abang*; to the child *ibu*, *Shila*, *sayang* |
| **Shila**, the daughter | `girl` (small) · `girl_school` (now) · `girl_seragam` (school uniform, blue) · `girl_nikah` | `anak` | sees everything, says little, and then the truth. In the end it is she who holds the umbrella | *ibu / adik*. Once *aku*: "Aku rindu kita yang dulu...", the user's own words |
| **Rizal**, the first husband | `hub_site`, `hub_home`, `hub_tired` (poor) · `hub_shop` · `hub_rich` · since film 4 `rizal`, `rizal_topi` (a labourer again, worn orange vest, without / with helmet) · `rizal_sakit` (hospital clothes, bandage `balut` in E5) | `suami` | loved them, worked day and night, sewed the umbrella. Weak when he was flattered, not wicked. Lost everything, ashamed now, asks for nothing | *abang / awak*; since film 4 *abang / Mira* |
| **Hakim**, the first rich man | `tycoon` (dark glasses, moustache, black suit) | `kaya` | helps for real, praises, hopes. Never told her to leave her husband; let her go when she said no. Comes back in film 5, when she is free | *saya / awak* |
| **Sofea**, the other woman, Azli's first wife | `woman` (long hair, green dress) · since film 4 `sofea` (the same, paler and tired, gold bangles over a bruise) | `perempuan` | was elegant and took what she wanted; now afraid, cold at first, ashamed, then helps; since film 5 Mira's partner at the kuih stall | to Rizal *saya / abang*; to Mira *aku / kau* |
| **Her little boy**, Azli's son | `anak_sofea` | none yet | clings to her leg, says nothing | - |
| **Azli**, the new husband, second rich man | `bos` (beard, cream suit: outside) · `bos_rumah` (black: at home) · `bos_nikah` | `bos` | charm outside, ownership inside. Everything is a gift he can count up. Provides enough food and money, thanks for nothing, burns what was there before him. Since film 5 on trial | *saya / awak* until the wedding, *aku / kau* since then |
| **The gardener** of the big house | `tukang_kebun` (straw hat, green shirt, small towel) | `bapa` | old, kind, afraid of his master. Hears her scream, breaks the lock with his hoe, leaves the big gate open | *puan*, *tuan*; the child says *pakcik* |
| The picture on Azli's phone | `isteri_dia`, `anak_dia` | none yet | seen only in the single film 2, as "Isteri"; since film 4 the first wife is Sofea, so do not use these two again. In the whole film the phone shows Sofea from behind, with her small boy | - |
| **The doctor** | `doctor` | `doktor` (since film 5) | calm, serious, gentle | to Mira, about "dia" |
| Policemen | `polis`, with the cap `topi_polis` (E5), no badge | none yet | quiet, correct, never rough | - |
| Nurse | `nurse` | none yet | | |

A voice for somebody who has none: audio.md, 4. Never give a known person another voice, or a known voice to another person of this series.

## 3. What has happened

**Before.** An old wooden house with a leaking roof, a father on a building site, a mother who sells kuih, a small daughter, and one red umbrella for three. It was
torn; he sewed a yellow patch on it by hand. In the rain he held it over them and got wet himself.

**"Satu Payung"** exists twice. `episodes/satu_payung` is the first telling (2:49). `episodes/satu_payung_2` (2:47) is the one the user asked for afterwards, and
**the one that counts**:
1. The daughter falls ill at night; the hospital costs thousands. A rich man pays it in secret. The wife owes him, he praises her and gives her hope, her heart
   wavers. The sewn umbrella in her hand holds her back: "Budi awak, saya akan balas. Tapi... bukan dengan hati saya."
2. She pawns her wedding bangle, pays him back, and gives the rest to her husband to start a business. He promises: "Abang takkan lupa semua ni."
3. He becomes rich, wants the ugly umbrella thrown away, is praised by an elegant woman, takes off his ring. On their wedding anniversary the wife sees him
   hold an umbrella over that woman. "Abang dah cuba tahan diri. Tapi... abang tak kuat."
4. She stands in the rain. The daughter opens the old umbrella over her: "Ibu... jangan menangis. Biar adik payungkan ibu."

**"Satu Payung 2: Bawah bumbung dia"** (`episodes/bawah_bumbung_dia`, 4:11):
1. A week later he divorces her. Back to the old house with one bag, a child, an umbrella. She goes on selling kuih.
2. Another rich man comes with a white car, buys everything every morning, flirts, brings a school bag, carries a golden umbrella: "Biar saya pula... payungkan
   awak." She is afraid, she thinks it over for a long time. The child's torn school shoes decide. She says yes for the child's sake. The child: "Boleh adik panggil
   pakcik... ayah?"
3. After the wedding: no more kuih, "isteri sepenuh masa", curtains closed, the door locked from outside. His phone rings: "Isteri". He has a wife and a son. He keeps
   the keys.
4. He comes home angry: the crayon on the floor, the cold rice, the drawing "KITA" crushed, "Aku bukan ayah kau!" She steps between him and the child and is
   struck (never shown). "Kau tidak bersyukur? ... Kau mahu apa lagi?"
5. Night. She smooths the drawing. Indoors, in his dark hall, the child opens the old red umbrella over both of them: "Aku rindu kita yang dulu..." The camera
   leaves through the barred window. Closing card: "Bumbung besar, belum tentu tempat berteduh. Patut dia bertahan, atau pergi?"

**"Satu Payung 3: Selangkah lagi"** (`episodes/selangkah_lagi`, 4:42), the owner's own outline:
1. The same night. Mira soothes Shila until both are asleep under the red umbrella. Azli comes in without a sound, takes the drawing and the umbrella and burns them in an oil drum in the yard:
   "Aku sudah jadi suami kau lah, Mira. Sepatutnya kau tak perlu bawa kenangan suami lama kau di dalam rumah aku."
2. Morning. She goes on: breakfast, the child's uniform. Inside: "Aku sangat sedih, penuh tekanan..." He does not eat one bite, locks the door, drives off to the office; Shila never gets to school.
3. She packs one bag; the umbrella is gone, she does not know why. She pushes, knocks, rams the door with a stool. Her scream reaches the gardener; he breaks the lock with his hoe.
4. They run to the big gate. One step more and she is free, and she stops: "Aku masih isterinya yang sah. Apakah tindakan aku ini benar?" He never gave too little. Is it that she does not love him? They turn back.
5. Beside the house they find what is left: "Ibu... KITA dah terbakar." She takes the burnt umbrella, Shila the burnt scrap of the drawing, and this time they run through the gate. Rain on the big road, the burnt
   umbrella over both: "Ibu... kita nak pergi mana?" Closing card: "Cukup makan, belum tentu cukup disayangi. Kalau anda Mira: patah balik, atau terus pergi?" BERSAMBUNG, and the number of Talian Kasih.

**"Satu Payung 4: Gelang yang ditebus"** (`episodes/gelang_ditebus`, 5:27), the owner's own script, every line word for word (Google Doc "Skrip Satu Payung 4"):
1. The same day. The gardener stops them on the main road ("Tuan lalu situ") and sends them to the last house in the back alley: "Perempuan dalam rumah tu... tahu rasa puan."
2. The door is opened by **Sofea**, the woman for whom **Rizal**, the first husband, divorced Mira. She is Azli's *first* wife, so Mira is her co-wife. She sends them away; Shila sees her arm:
   "Tangan makcik tu biru. Sama macam tangan ibu." Under the many gold bangles is the same bruise. "Masuklah. Cepat."
3. Inside: barred windows, a small boy (hers and Azli's). Azli made her sign everything over to him. She had taken half of Rizal's company with her, and it fell. "Aku ambil dari Rizal. Azli ambil dari
   aku." Mira: "Tak ada orang yang layak dipukul, Sofea." - "Marah. Tapi lebam kita... sama warna."
4. Afternoon, rain. From the window Shila sees her father, a labourer again, carrying cement across the road. Sofea lends her black umbrella: "Biar aku... payungkan kau sekali ni."
5. Rizal hugs Shila, asks for nothing, and gives back the wedding bangle. He redeemed it with his first wages and never dared to bring it. Mira neither takes him back nor sends him away: "Patutkah aku
   terima dia semula... atau biarkan dia terus menyesal?" Closing card with the same question, BERSAMBUNG.

**"Satu Payung 5: Payung terakhir"** (`episodes/payung_terakhir`, 5:01), the owner's own script, every line word for word but one (Google Doc "Skrip Satu Payung 5"; its second sentence hinted at Hakim and is out, the sentence about the fasakh came later); called the last episode, but it ends before her answer:
1. Mira gives the bangle neither a yes nor a no; it stays in Rizal's hand. That night Sofea plays a recording of Azli. In the morning the two wives go to the police, hand in hand, and make a report.
2. Afternoon, rain. Azli comes to Sofea's house, knocks, breaks in. Sofea hangs on his arm with both hands, and behind his back Mira runs out with Shila. Mira slips on the road; he comes after them. He raises his hand against Shila. Rizal drops his sack, stands in front of her, is struck twice, does not run, and hugs Shila: "dan biarkan dirinya jadi
   payung". Police; Azli is led away. Rizal falls. Sofea comes out with her boy and gives Shila her black umbrella; Shila holds it over her father.
3. Hospital. "Dulu abang biarkan Mira kehujanan. Sekurang-kurangnya hari ni... abang sempat jadi payung." Mira closes his fingers round the bangle: she forgives him and does **not** go back to him. He accepts it.
4. Months later Azli is on trial, and the Syariah court grants both women **fasakh** ("Dan Mahkamah Syariah luluskan fasakh kami berdua", added by the owner): they come out of the court hand in hand, both are free of him. Mira and Sofea have a stall, "KUIH MIRA & SOFEA". The black umbrella has a yellow patch now: one umbrella for two mothers and two children.
5. A black car. **Hakim**: "Awak pernah kata, budi saya awak balas, tapi bukan dengan hati awak. Sekarang... hati awak milik siapa?" She stands still, the umbrella almost slips out of her hand. The last picture carries only the word
   "TAMAT".

**"Satu Payung", the whole film** (`episodes/satu_payung_penuh`, 20:03), the five films told in one go, for Facebook. The owner agreed to this plan: everything made anew from the files of the films, no repeated openings and closing cards, so that the story flows on, one closing card at the end, and the picture of Azli's wife in film 2, who was not Sofea, put right.
The hooks, titles, "SEBELUM INI" and closing cards of films 2-5 are out, and with them every "Nama aku Mira"; the hook and the title of film 1 open it, TAMAT closes it. Nothing new happens. What is different from the single films:
- Small cards give the names where somebody is first seen in peace: Rizal, Shila, Mira (the evening with the torn umbrella), Azli (beside his white car). Hakim has none: who he is stays open until film 5 names him.
- "BEBERAPA TAHUN KEMUDIAN" before Azli's first morning: now there is time for Sofea to leave Rizal, marry Azli and have a boy. The phone shows Sofea from behind, so film 4 still surprises.
- The mark on Mira's cheek is there from the blow on, until the day Azli is arrested. At the end of part 3 she and Shila hear steps and look round; in the next picture the gardener is there.
- Part 5 begins with "MALAM TU" and half a line of film 5: "Aku ambil... tapi hati aku belum ada jawapan."
- Ten lines are spoken anew in the Kuala Lumpur way, because the accent check (made with film 5) calls their old recordings Indonesian: in part 1 "Aku tanggalkan gelang...", "Orang yang aku payungi...", in part 3 "Nanti ibu cari...",
  "Aku mahu lari...", "Dia kunci rumah...", "Ibu... kenapa kita berhenti?", in part 4 "Marah...", "Seorang buruh...", "Dia hulurkan gelang itu...", "Ibu, ayah basah..."; and "Abang janji..." in part 1, which had a stray sound at its end. All others are
  the takes of the single films, to the last digit. Some short lines still count as Indonesian (`TERIMA` in `gabung.py`): hardly one of their words sounds different in Kuala Lumpur.

**Open at the end of the last film** (nothing here is decided; the user decides):
- What does Mira answer Hakim? The film ends before it. Ask the user what the comments say: a sequel that answers them brings people back.
- Azli is before the court; no verdict was told. Mira and Sofea are no longer his wives (fasakh), so Hakim asks a free woman.
- Rizal keeps the bangle. He heals "tapi perlukan masa"; where he lives now was not said. He and Mira part in peace.
- Where Mira, Sofea and the children live now was not said. What Sofea signed over to Azli was not spoken of again. The gardener was not seen.
- Two things in the single films that do not quite fit, told to the owner: the picture "Isteri" on Azli's phone in film 2 showed a woman in a blue scarf with a bigger boy (not Sofea), and Sofea must have married Azli, and had a
  child with him, while Mira was still with Rizal or very soon after. The whole film repairs both (the phone, "BEBERAPA TAHUN KEMUDIAN"); that is how it is from now on.

**Not in this series:** "Dua Pilihan" (section 8), and "Mak Masih Tunggu" (`episodes/mak_tunggu`, 0:45): a busy son, a mother who fell asleep hugging the phone.

## 4. Things and places

`E1` = `episodes/satu_payung_2/shots.py`, `E2` = `episodes/bawah_bumbung_dia/shots.py`, `E3` = `episodes/selangkah_lagi/shots.py`, `E4` = `episodes/gelang_ditebus/shots.py`, `E5` = `episodes/payung_terakhir/shots.py`. Everything else is in the engine (`studio list props sets`).

| thing | what it means here | drawn by |
|---|---|---|
| red umbrella with the yellow patch | "kita yang dulu": somebody gets wet so that you do not | open `umbrella(...)`; closed and tied `folded`, `tied`; the patch `cloth`, `sewing` (E1); leaning on a wall `sandar` (E2) |
| golden umbrella | his promise: large, new, his | `payung` (E2) |
| black umbrella with gold | the first husband's new life | `umbrella(kind='lux')` |
| drawing "KITA": father, mother, child, one umbrella | what the child wants back; crushed and smoothed, the folds stay | `kita`, `paper_ball`, `ratakan` (E2) |
| kuih | her own money, her dignity | `kuih_table` (E1); `dapur`, `uli`, `gerai`, `bola` (E2) |
| rings, bangle | hers given up for him, his given up for another. The bangle came back in film 4: redeemed with a labourer's wages, laid into her bruised hand | `ring`, `rings` (E1), `cincin` (E2), `bangle`; the bangle held and shining `gelang` (E4) |
| the bruise on the wrist, the same on both women; gold bangles that slide off it | "lebam kita... sama warna" | `lengan` (a forearm in close-up), `tanda`, `emas`, `tapak_tangan` (E4) |
| black umbrella with gold, again | Rizal once held it over Sofea, now Sofea holds it over Mira, and Rizal stands outside | class `Berpayung` (E4) |
| the same black umbrella with a yellow patch | what was taken is now shared: two mothers, two children | `payung_kita`, the patch `tampal`, all four under it `berempat` (E5) |
| the stall "KUIH MIRA & SOFEA" | they stand on their own feet, together | `gerai_kita`, with people and place `gerai_tempat` (E5) |
| the recording on the phone | the truth comes from his own mouth | `rakaman` (E5); in story.py `PHONE = ("b01",)` makes a line sound like out of a phone |
| paper that takes everything, the company that falls | what Azli took from her, what she took from Rizal | `surat`, `menara` (E4) |
| cement sack | he is poor again, and alone | `pikul` (E4) |
| keys, padlock, barred window | a roof that owns you | `gugus`, `gembok`, `tombol`, `bars` (E2) |
| torn white school shoes | why she said yes | `kasut_putih` (E2) |
| the burnt umbrella: bare ribs, a rest of red cloth with the yellow patch | he can burn the cloth, not what it stood for. She holds it over the child although it no longer keeps out the rain | `rangka` (E3), carried by both `berpayung`, folded `hangus_siang` |
| the scrap of "KITA": mother and child are left, the father is burnt away | "KITA dah terbakar" | `kita_hangus` (E3) |
| oil drum in the yard, match, fire, ash | what he does at night without a word | `tong_belakang` + `tong_depan`, `korek`, `nyala`, `percikan`, `asap`, `guni` (E3) |
| the brown bag | one bag, one child: all she takes along | `beg_buka`, `beg_isi` (E3); closed and carried: class `Dua` (mother and child who run together, E3) |
| stool, hoe, shears, barrow | the way out: hers alone does not work, with help it does | `bangku`, `cangkul`, `gunting`, `sorong_` (E3) |
| the untouched breakfast | no thanks | `pinggan`, `cawan`, `meja_makan` (E3) |

Places: old house `kampung`, `hut`, by night `lampu`, `duduk` (E2) · hospital `ward`, `emergency`, `hall` (E1) · his company `city`, `street` (E1) · her stall `tepi_jalan` (E2) ·
the big house from outside `halaman`, `gate`, the hall `dewan`, `balai`, from the window `terkurung` (E2) · the wedding `majlis` (E2) · Shila's bedroom `bilik`, the bed `di_katil`, the hall in the
morning `dewan_pagi`, the front door cut open so that one sees inside and outside `ambang`, the garden with hedges `taman`, the way to the gate `jalan_keluar`, the gate `pagar`, the yard with the drum `laman`,
the main road in the rain `jalan_besar` (all E3) · the back alley `lorong`, `lorong_dalam`, the green door from outside `pintu`, the threshold `ambang`, Sofea's barred living room
`ruang`, the building site in the rain `tapak`, the pawnshop `kedai` (all E4) · Sofea's house and the building site seen from the road `hadapan`, `di_luar`; police station `balai_luar`, police car `kereta_polis`; hospital bed with visitor `katil`; courtroom `mahkamah` (all E5).

Use what is there: the same hall drawn a second time is another hall, and people notice. Take functions of an earlier film like this (E2 does it at its top):

```python
_s = importlib.util.spec_from_file_location("filem_lama", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bawah_bumbung_dia", "shots.py"))
before = importlib.util.module_from_spec(_s); _s.loader.exec_module(before)       # before.dewan(...), before.payung(...), before.gugus(...)
```

A whole scene comes back as a memory with `memory` (E2), a pale picture in the frame of an old photograph. The old scene waits for words of its own film, so tell it when
they fall; `KeyError: 'Biar'` means that it waits for a word you did not give:

```python
before.memory(c, lambda k: before.dewan(k, 540, 1000, 1.05, t))                                    # a scene or a place of the last film
before.memory(c, lambda k: before.before.child(k, t, d, before.Then(Biar=1.2)))                    # of the film before that one (E1)
```

The third film took the umbrella, the drawing, the keys and the hall of E2 in just this way (`before.` in its shots.py and sound.py), and nothing had to be drawn twice. Only the people went into the engine.

## 5. How the last sequel was built

Worth keeping, because it answers what every part has to do: hook from the *middle* of the new story, two pictures that contradict each other (his promise under the golden
umbrella / the child under the table when he comes home), title, then "SEBELUM INI": 13 seconds of the old film with its strongest line, then the new story from the very
next day. A second turn in the middle (the locked door). A picture without words at least every 40 seconds. The hardest scene is told by things: shadows, a glass, white,
black. The last sentence belongs to the child, the last picture to the umbrella, the card asks a question that the next film can answer.

The third film did the same in a longer form (nearly five minutes, 49 scenes): hook = what he did in the night + the foot that stops at the gate; 23 seconds of "SEBELUM INI"; and the picture of the hook comes back
twice, first when she stops, then when she does not. What the owner's outline left open was filled with small causes, so that nobody asks "but how?": the gardener leaves the gate open, his hoe breaks the
lock, the wind brings the scrap of paper to her feet. Tell the owner about such additions.

A film must also work for somebody who has not seen the others.

The fourth film came as a finished script from the owner: lines and order were kept to the letter, only pictures without words were added (the memory of the umbrella, the falling tower, the pawnshop, the
walk across the road). Azli is never seen in it, one only hears his four falling notes.

The fifth was made in the same way. In the hardest scene the blows are not seen: one sees Mira's face, hears two low thuds, and then Rizal still stands there. Added without words: the run into the rain, the police car, the yellow patch, the walk
out of the hospital in the morning.

## 6. What the owner likes

Said by them about these films; it is the measure for every new one.

- The stickmen exactly as they are, and movement without a single defect.
- **Causes that make sense today.** Not "the rice is not enough" but a sick child and a hospital bill. Ask of every turn: would this happen to a family in Malaysia now?
- **Temptation by praise and kindness**, never by "leave your husband". Somebody sees what the wife does every day and says it. That is why viewers waver with her.
- **Help that is real** and makes a debt: first the good deed in secret, then gratitude, then hope, then the test. One passes the test, the other one fails it.
- Stories that hurt, told quietly, with a last sentence by the child. A sad end is fine.
- A real hook, and b-roll like in a film: hands, things and light between the sentences, not only two people talking.
- 9:16, a small file that uploads easily to Facebook, under three minutes unless they give another length.
- **Calm before short.** "No worry kalau video jadi lebih 5 minit sedikit. Video jangan kelam kabut." Do not cut pauses to reach a length: the big moments get a second or more of silence after the last word, what one
  hears comes before what is said about it (three knocks, then "Aku ketuk pintu tu"), things fall and dust settles in their own time, and nobody speaks faster than about 2.8 words a second. In film 4 that made 5:27 out of 4:49. About film 5: "jangan limit di bawah 5 minit". A film of this series may be longer than
  five minutes; nothing the story needs is left out to stay below it.
- What they put in quotation marks is spoken word for word. The same with a finished script of theirs (film 4): every line and the order stay, what you add are pictures without words.
- The last episode of a series closes with one word, "TAMAT", a little larger, and nothing else on the picture: no question, no "atau?", no help line ("tidak perlu ada wordings lain kecuali TAMAT", film 5).
- The hook is silent about the surprise of the end, it does not even hint that there is one: first "aku tidak mahu reveal dulu watak lelaki kaya itu", then, when only Mira's startled face was left, "stop hook untuk hint ada orang
  nak pikat dia!" (film 5). No person, no car, no umbrella of theirs, no "rupanya ada seorang lagi", no look out of the picture. This goes before their own script: that sentence stood in it and was taken out. The caption texts for
  Facebook keep the secret, too.
- Everybody speaks the Malay of Malaysia: "bahasa mira jangan indonesia" (film 5, about the first sentence of the hook; its words were right, its accent was not). `voice` measures it now and says
  which line to speak again (audio.md, 3).
- No step of an action may be missing: "kenapa scene macam cacat dan lompat" (film 5, 1:31-1:34: Mira takes the children into the room, and in the next picture she and Shila are on the road and Azli stands before them; nobody had been
  seen leaving the house). Two shots without words close the gap now (`rempuh`, `lari`). Before rendering look at `studio joins`: the last and the first picture of neighbouring shots side by side. How did everybody, and every
  thing they hold, get there? It found seven more places in that film which nobody had named: a bangle, a telephone and a parked car that were gone in the next picture, a child's umbrella out of nowhere.
- Episodes are counted within the series: "ini episod 4 siri Satu Payung, bukan episod 6". Never by the number of films in the archive.
- Little to look at, so that one sees what matters: "kurangkan distraction" (after "Dua Pilihan 1"). What became of it: section 8, point 7. It was not said about the films with voices, which keep their places and their weather; but what moves or glitters
  there without a reason in the story can go, too.

## 7. Keeping this page true

After each film of the series, before the commit:

1. New people who may come back: LOOKS from the episode into `engine/rig.py` below the cast, a cell in `SERIES` in `engine/sheets.py`, then `studio same` (only sheet 9 may
   change) and `studio same --accept`. Their voice: BANK in `engine/voices.py`, then `studio voices <episode> --accept`.
2. Section 2: the new row, or what is different about a known person. Section 3: what happened, five lines at most, and what is open now. Section 4: new things that carry
   meaning, with the function that draws them. Section 6: what the user said about the film, good or bad.
3. The illustrated guide and the skill package in the user's Drive follow (SKILL.md, step 8).

After an episode of "Dua Pilihan" the same with section 8: its row in the table, what happened in it, the things one can use again, what the owner said.

## 8. The series "Dua Pilihan"

The owner's words (1 January 2027): "1 siri stickman video tentang motivasi style jenis comparing. contoh video menegak 9:16. video atas tentang stickman A buat A. video bawah tentang
stickman A buat B. berbeza hasil A dan B. video 30 hingga 60 saat sahaja. music dan teks sahaja." They saw a list of five episodes and a drawn sample of the first, and said "nak".
After episode 1 (2 January 2027): "buat episod 2. kurangkan distraction." So every episode from the second on is calm (point 7).

**What was promised, so it is in every episode:**
1. Above is A, below is B, **the same man** (look `man`) with the same thing at the same hour. The first picture is the same twice. Only one small choice differs.
2. A seems to win first. B fails, and tries again. Nobody is mocked, and nobody preaches.
3. In the end something crosses the line between them, and it is B who helps A. This is the signature of the series: hope, not "padan muka". A may choose again.
4. The last words ask the same question: "Kau A atau B?" The captions for Facebook ask one, too, which people can answer with a story.
5. 30-60 seconds. Music and written words only: no voices, no other sounds.
6. All words stand in the middle of the screen. No button covers them, and the same file serves as an advert; `--ad` is not needed.
7. Calm, since episode 2. The place is empty, in one colour. The camera never moves. One of the two acts while the other one waits. One text at a time, always in the same place, on the line. Only the things that the
   choice is about are there: no furniture, no wall, no clock, nobody in the background, no hearts, sparkles or steam, no quick montage, and no cross-fade in which people are seen double.

**The frame** is `engine/split.py`. The calm one is on sheet 11: `plain`, `plinth`, `waits`, `there`, `say`, and `gate` for the way through the line. The colour of a half is the choice: cream = nobody has chosen yet, rose = A,
mint = B, so at the end both halves are mint. Words of A are red, of B green, time and sums gold. At most five words, .9 s or longer. `CALM = True` in story.py lets `studio audit` watch over point 7; outside
the safe zone, over a face and gone too soon it finds in every film with a divided screen. Sheet 10 shows the busy frame of episode 1 (rooms, words above and below the line, a line that bends and tears): only if the owner
wants that one again.

**How a film without voices is made**: episode.md, last section. Copy `episodes/rm5_sehari`, neither the template nor `satu_jam`: its story.py counts in beats of music (a waltz, 90 a minute), so every cut and every gesture that
matters falls on a beat, and its score.py is written for exactly these pictures.

| episode | above: A | below: B | what happens in the end | |
|---|---|---|---|---|
| 1. Satu Jam | watches funny videos every night | learns to repair phones | three years later A's phone breaks, and B repairs it in a shop of his own | done: `episodes/satu_jam`, 0:54 |
| 2. RM5 Sehari | spends it on sweet drinks | puts it into a tin | RM1,825 in a year. Both motorbikes break down: A goes into debt, B opens the tin. The empty tin crosses the line to A | done: `episodes/rm5_sehari`, 0:53 |
| 3. Hari Pertama: Kosong | no customer, closes the stall for good | no customer, opens again tomorrow | A stands in the queue at B's stall. His old sign "BUKA" comes back to him | idea |
| 4. Kejap, Ya | the child shows a drawing, the father looks at his phone | he puts the phone away and looks | he is old, and A's child says "Kejap, ayah". The old drawing floats up to A | idea |
| 5. Rehat | works without a stop | rests a little, goes on tomorrow | this time the busy one falls ill and the one who rested arrives. B hands him water, and a hand | idea |

The owner knows all five; 3-5 are suggestions that nobody has chosen yet. Ask which one is next, or make the one they name. Places in these ideas become one thing on the empty ground: a stall is a table with a sign, an illness is a bed.

**Episode 1, "Satu Jam".** Night 1: two sofas, two phones, ten o'clock; A's finger takes the laughing cat, B's the screwdriver. Night 100: A "Seronok!", B has a short circuit, "Gagal lagi... Cuba lagi."
One year: A is bored; a neighbour's phone lights up in B's hand, "Upah pertama: RM50". Three years: A "Masih sama.", his sofa patched; B has a shop, "BAIKI TELEFON". 3 TAHUN = 1,095 JAM for both of them. A's phone dies,
slips out of his hand and lies on the line; the line bends under it and tears, A dives after it, B catches it: "Aku boleh baiki." He wipes the cracks away and hands it up through the gap; their hands meet.
The line heals. MALAM 1 once more: A's finger goes to the cat, stops, and takes the other one. "Belum terlambat. Malam ni, kau A atau B?"
Nobody has a name. B in his shop wears `man_kedai` (a green shirt, defined at the top of its shots.py). The neighbour and the man with the songkok are the cast's `neighbour` and `father` as actors.
What the owner says about it: "kurangkan distraction". What moved or shone there without carrying the story: furniture, wallpaper, clocks and shelves, a camera that always drifts, both halves acting at once, hearts, sparkles and steam, letters that
beat, up to four texts at a time, a quick montage, people with a line or two of their own.

**Episode 2, "RM5 Sehari".** Twice the same man with RM5 in his hand, a tin to his left, a sweet drink to his right: "RM5 setiap hari. DUIT SAMA. HIDUP BERBEZA." Day 1: A puts the note down and drinks, "Beli air manis."; B looks at the cup, swallows, turns
round and lets the note fall into the tin, "Simpan dalam tin." Day 1 to 365: nothing but the cup that empties and the tin that fills. "1 TAHUN = RM1,825": A turns his cup upside down, "Habis."; B looks into the window of his tin, "Masih ada."
Both motorbikes smoke, "MOTOR ROSAK". A pulls out two empty pockets, "Terpaksa hutang."; B opens the tin and pays, and the lamp goes on, "Bayar tunai." A has sunk down beside his motorbike. B holds the empty tin up through the line, "Mula dengan RM5."
HARI 1 once more, for A: he looks at the drink, turns, and the note falls into the tin. The words of B are his now, in red: "Simpan dalam tin." "Belum terlambat. Hari ni, kau A atau B?"
B gave his tin away, so beside his repaired motorbike the plinth stays empty. Nobody says what the repair cost, or whom A owes. Music: a slow waltz; the fourth note of the motif comes only when RM5 falls into a tin, when the motorbike runs again
and when the tin reaches A; under the last question it is missing.
What the owner says about it: not heard yet. Write it here.

**To use again** (`episodes/rm5_sehari/shots.py`): a RM5 note and a bundle of them (`rm5`, `seikat`), a cup that empties (`air`), a savings tin with a window, a lid on a hinge and notes that rise inside (`tin`), smoke (`asap`), pockets
pulled out (`poket`), the stage with two things to choose from (`dua_pilihan`), turning round and putting something into a tin (`ke_tin`), the stage with one thing, him and a motorbike (`pentas_motor`), a thing handed up through the line
to somebody who sits (`laluan`, `B_menghulur`, `A_menerima`).

**To use again** (`episodes/satu_jam/shots.py`; draw it without the room around it): a big phone with two videos to choose from and the finger that taps (`skrin`, `jari`, `riak`; the videos `kucing`, `alat`), a table with an opened phone and tools (`meja`, `parts`, `driver`, `screen_play`),
popcorn, a RM50 note (`popcorn`, `duit`), a repair shop with counter and sign (`bengkel`, `kaunter`, `papan`), a cracked glass that is wiped clean (`kaca`, `retak`), somebody lying at the edge of the line (`tiarap`),
a montage in which A and B change pictures in turn (`ulang`), warm light that rises through the gap (`cahaya`).
