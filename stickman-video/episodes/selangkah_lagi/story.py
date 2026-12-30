"""Satu Payung 3: Selangkah lagi. The sequel to bawah_bumbung_dia, told by the owner of the series, who also gave everybody a name:
Mira (the wife), Shila (the daughter), Azli (the new husband).

While they sleep he burns the red umbrella and the drawing "KITA". Next morning she runs, and stops one step before the gate: he feeds them, he pays,
he is her lawful husband. On the way back they find what is left in the ashes, and this time she does not stop.

"Cukup" is said twice: enough to eat, enough money - and then: enough. "KITA" is the title of a drawing, and it is the two of them."""
from voices import BANK

TITLE = "Satu Payung 3: Selangkah lagi"
LONGEST = 298                                              # asked for: up to five minutes
PAUSE = 16                                                 # a shorter silence belongs to the word: "ba-kar", "cu-kup"
VOICES = {k: BANK[k] for k in ("isteri", "anak", "bos", "bapa")}

LINES = [  # id, speaker, narrator?, text, delivery
    ("n01", "isteri", 1, "Masa kami tidur... suami aku bakar... satu-satunya kenangan anak aku.", "quiet, hurt, confessing, intimate storytelling, slow"),
    ("n02", "isteri", 1, "Esoknya, aku lari. Tapi tinggal selangkah lagi nak bebas... aku berhenti.", "tense, hushed storytelling, then quiet and torn, slow"),
    ("n03", "isteri", 1, "Nama aku Mira. Aku kahwin dengan Azli... supaya anak aku, Shila, ada tempat berteduh.", "quiet, sad, intimate storytelling, slow"),
    ("n04", "isteri", 1, "Tapi dia kunci kami dari luar. Dan bila dia marah... dia pukul aku depan anak aku.", "pained, hushed, holding back tears, slow"),
    ("a01", "anak", 0, "Aku rindu kita yang dulu...", "very sad, quiet, longing, innocent, slow"),
    ("a02", "anak", 0, "Ibu sakit lagi ke? Biar adik tiup.", "soft, worried, caring, innocent"),
    ("i01", "isteri", 0, "Dah hilang sakit ibu. Tidurlah, sayang... ibu ada.", "tender, soothing, motherly, almost whispering, slow"),
    ("n05", "isteri", 1, "Malam tu, payung lama kami jadi bumbung. Aku peluk dia... sampai dua-dua tertidur.", "tender, sleepy, gentle storytelling, slow"),
    ("n06", "isteri", 1, "Aku tak sedar... Azli masuk senyap-senyap.", "hushed, chilling, tense, slow"),
    ("a03", "anak", 0, "Ayah... jangan pergi...", "asleep, dreaming, soft and sad, every word clear, slow"),
    ("b01", "bos", 0, "Aku sudah jadi suami kau lah, Mira.", "cold, jealous, bitter, low voice, very slow"),
    ("b02", "bos", 0, "Sepatutnya kau tak perlu bawa kenangan suami lama kau... di dalam rumah aku.", "cold, bitter, menacing, low voice, very slow"),
    ("a04", "anak", 0, "Ibu... payung kita mana? Lukisan adik pun tak ada.", "just woken up, confused, worried, innocent"),
    ("i02", "isteri", 0, "Nanti ibu cari. Shila bersiap dulu, ya?", "soft, hiding her worry, gentle, slow"),
    ("n07", "isteri", 1, "Apa pun jadi semalam... aku tetap bangun. Masak sarapan, siapkan Shila ke sekolah.", "tired, calm, gentle storytelling, slow"),
    ("n08", "isteri", 1, "Aku sangat sedih, penuh tekanan, dan aku tidak jangka semua ini berlaku dalam hidupku.", "inner thoughts, heavy-hearted, holding back tears, quiet, slow"),
    ("n09", "isteri", 1, "Aku mahu lari dari rumah ini. Tapi bagaimana... rumah akan dikunci.", "inner thoughts, longing, then trapped, hushed, slow"),
    ("i03", "isteri", 0, "Awak, makanlah sikit. Saya masak dari subuh.", "gentle, careful, hopeful, soft, slow"),
    ("n10", "isteri", 1, "Satu suap pun dia tak makan. Terima kasih... jauh sekali.", "hurt, quiet, disappointed, slow"),
    ("a05", "anak", 0, "Sedap sangat, ibu. Biar adik habiskan.", "sweet, comforting, cheerful, innocent"),
    ("a06", "anak", 0, "Pakcik, tunggu! Adik nak pergi sekolah.", "hurried, pleading, innocent"),
    ("b03", "bos", 0, "Aku dah lambat.", "cold, impatient, low voice, slow"),
    ("n11", "isteri", 1, "Dia kunci rumah... terus pergi pejabat.", "numb, quiet, helpless, slow"),
    ("a07", "anak", 0, "Ibu... adik nakal ke? Kenapa kita kena kunci?", "sad little girl, soft, every word clear, close to tears, slow"),
    ("n12", "isteri", 1, "Masa tu aku nekad. Satu beg... seorang anak... tapi payung kami hilang.", "determined, hushed, urgent storytelling, slow"),
    ("n13", "isteri", 1, "Aku tolak. Aku ketuk. Aku hentam sekuat hati. Pintu tu... langsung tak bergerak.", "desperate, strained, then defeated, slow"),
    ("i04", "isteri", 0, "Tolong! Sesiapa... tolong kami!", "desperate, crying for help, loud"),
    ("p01", "bapa", 0, "Siapa menjerit tu? Puan... dikunci dari luar?", "surprised, worried, gentle old man"),
    ("i05", "isteri", 0, "Pakcik, tolong bukakan pintu ni. Anak saya takut.", "pleading, trembling, close to tears"),
    ("p02", "bapa", 0, "Cepat, puan. Pagar tak berkunci. Pergi... sebelum tuan balik.", "urgent, hushed, worried, kind old man"),
    ("n14", "isteri", 1, "Tinggal selangkah lagi... aku bebas.", "breathless, hopeful, hushed, slow"),
    ("i06", "isteri", 0, "Aku masih isterinya yang sah. Apakah tindakan aku ini benar?", "torn, doubtful, trembling, quiet, slow"),
    ("n15", "isteri", 1, "Azli tak pernah kurang beri nafkah. Makan cukup. Belanja Shila pun cukup.", "thoughtful, guilty, quiet, slow"),
    ("n16", "isteri", 1, "Tapi entah kenapa, hidup aku tertekan. Adakah kerana... aku tak ada perasaan cinta pada Azli?", "confused, searching, sad, quiet, slow"),
    ("a08", "anak", 0, "Ibu... kenapa kita berhenti?", "confused, soft, innocent"),
    ("i07", "isteri", 0, "Maafkan ibu, Shila. Kita masuk balik.", "defeated, ashamed, soft, slow"),
    ("a09", "anak", 0, "Ibu... KITA dah terbakar.", "heartbroken, small voice, close to tears, very slow"),
    ("n17", "isteri", 1, "Dia bagi kami makan. Dia bagi kami rumah. Tapi dia bakar... KITA.", "trembling with quiet anger, low voice, slow"),
    ("i08", "isteri", 0, "Cukup. Pegang tangan ibu. Jangan pandang belakang.", "determined, firm, low voice, slow"),
    ("n18", "isteri", 1, "Kali ini... aku tak berhenti.", "determined, strong, quiet, slow"),
    ("a10", "anak", 0, "Ibu... kita nak pergi mana?", "soft, out of breath, wondering, innocent, slow"),
]

# Recording recipe. a01 is the recording that closes the film before this one; very short lines are spoken as part of a longer one and cut;
# KITA, the title of the drawing, is written large and spoken like any other word.
TAKES = {
    "a01": dict(seed=303, style="very slow, whispering, close to tears, small voice", say="Aku rindu... kita yang dulu..."),
    "a03": dict(say="Ayah... jangan pergi... jangan tinggalkan adik."),
    "b03": dict(say="Aku dah lambat. Jangan ganggu aku."),
    "i04": dict(say="Tolong! Sesiapa... tolong kami! Tolong buka pintu ni!"),
    "a09": dict(say="Ibu... kita dah terbakar."),
    "n17": dict(say="Dia bagi kami makan. Dia bagi kami rumah. Tapi dia bakar... kita."),
}

# Caption phrases: one string per caption, "/" = second row. Words must match LINES exactly.
CAPS = {
    "n01": ["Masa kami tidur...", "suami aku bakar...", "satu-satunya / kenangan anak aku."],
    "n02": ["Esoknya, aku lari.", "Tapi tinggal / selangkah lagi", "nak bebas...", "aku berhenti."],
    "n03": ["Nama aku Mira.", "Aku kahwin / dengan Azli...", "supaya anak aku, / Shila,", "ada tempat berteduh."],
    "n04": ["Tapi dia kunci kami / dari luar.", "Dan bila dia marah...", "dia pukul aku / depan anak aku."],
    "a01": ["Aku rindu / kita yang dulu..."],
    "a02": ["Ibu sakit lagi ke?", "Biar adik tiup."],
    "i01": ["Dah hilang sakit ibu.", "Tidurlah, sayang...", "ibu ada."],
    "n05": ["Malam tu,", "payung lama kami / jadi bumbung.", "Aku peluk dia...", "sampai dua-dua / tertidur."],
    "n06": ["Aku tak sedar...", "Azli masuk / senyap-senyap."],
    "a03": ["Ayah...", "jangan pergi..."],
    "b01": ["Aku sudah jadi / suami kau lah, Mira."],
    "b02": ["Sepatutnya / kau tak perlu", "bawa kenangan / suami lama kau...", "di dalam rumah aku."],
    "a04": ["Ibu...", "payung kita mana?", "Lukisan adik / pun tak ada."],
    "i02": ["Nanti ibu cari.", "Shila bersiap / dulu, ya?"],
    "n07": ["Apa pun jadi / semalam...", "aku tetap bangun.", "Masak sarapan,", "siapkan Shila / ke sekolah."],
    "n08": ["Aku sangat sedih,", "penuh tekanan,", "dan aku tidak jangka", "semua ini berlaku / dalam hidupku."],
    "n09": ["Aku mahu lari / dari rumah ini.", "Tapi bagaimana...", "rumah akan dikunci."],
    "i03": ["Awak, / makanlah sikit.", "Saya masak / dari subuh."],
    "n10": ["Satu suap pun / dia tak makan.", "Terima kasih...", "jauh sekali."],
    "a05": ["Sedap sangat, ibu.", "Biar adik habiskan."],
    "a06": ["Pakcik, tunggu!", "Adik nak / pergi sekolah."],
    "b03": ["Aku dah lambat."],
    "n11": ["Dia kunci rumah...", "terus pergi pejabat."],
    "a07": ["Ibu...", "adik nakal ke?", "Kenapa kita / kena kunci?"],
    "n12": ["Masa tu aku nekad.", "Satu beg...", "seorang anak...", "tapi payung kami / hilang."],
    "n13": ["Aku tolak.", "Aku ketuk.", "Aku hentam / sekuat hati.", "Pintu tu...", "langsung / tak bergerak."],
    "i04": ["Tolong!", "Sesiapa... / tolong kami!"],
    "p01": ["Siapa menjerit tu?", "Puan...", "dikunci dari luar?"],
    "i05": ["Pakcik, / tolong bukakan pintu ni.", "Anak saya takut."],
    "p02": ["Cepat, puan.", "Pagar tak berkunci.", "Pergi... / sebelum tuan balik."],
    "n14": ["Tinggal / selangkah lagi...", "aku bebas."],
    "i06": ["Aku masih / isterinya yang sah.", "Apakah tindakan / aku ini benar?"],
    "n15": ["Azli tak pernah / kurang beri nafkah.", "Makan cukup.", "Belanja Shila / pun cukup."],
    "n16": ["Tapi entah kenapa,", "hidup aku tertekan.", "Adakah kerana...", "aku tak ada / perasaan cinta", "pada Azli?"],
    "a08": ["Ibu...", "kenapa / kita berhenti?"],
    "i07": ["Maafkan ibu, Shila.", "Kita masuk balik."],
    "a09": ["Ibu...", "KITA dah terbakar."],
    "n17": ["Dia bagi kami makan.", "Dia bagi kami rumah.", "Tapi dia bakar...", "KITA."],
    "i08": ["Cukup.", "Pegang tangan ibu.", "Jangan / pandang belakang."],
    "n18": ["Kali ini...", "aku tak berhenti."],
    "a10": ["Ibu...", "kita nak pergi mana?"],
}

# Shot list. Name of the function in shots.py, voice line, silence before / after the line, transition in (kind, seconds).
PLAN = [
    ("bakar", "n01", .20, .10, ("cut", 0)),                # the hook: what he did ...
    ("terhenti", "n02", .12, .90, ("cut", 0)),             # ... and what she did
    ("title", None, 0, 2.60, ("cut", 0)),
    ("dulu", "n03", .40, .20, ("fade", .35)),              # before this
    ("kurung", "n04", .12, .60, ("cut", 0)),
    ("rindu", "a01", .45, .90, ("fade", .30)),
    ("tiup", "a02", .80, 1.10, ("white", .50)),            # the same night
    ("jawab", "i01", .25, .90, ("cut", 0)),
    ("dodoi", "n05", .50, 1.10, ("fade", .50)),
    ("masuk", "n06", 1.70, 1.00, ("fade", .35)),
    ("ambil", None, 0, 4.60, ("cut", 0)),
    ("mimpi", "a03", .90, 2.60, ("cut", 0)),
    ("tong", None, 0, 4.60, ("fade", .35)),
    ("api", "b01", .50, .50, ("cut", 0)),
    ("hangus", "b02", .20, 1.30, ("cut", 0)),
    ("cahaya", None, 0, 4.60, ("cut", 0)),
    ("kosong", "a04", 1.50, .50, ("white", .70)),          # morning
    ("nanti", "i02", .45, .90, ("cut", 0)),
    ("pagi", "n07", .35, .60, ("fade", .40)),
    ("cermin", "n08", .50, .60, ("cut", 0)),
    ("burung", "n09", .40, 1.00, ("cut", 0)),
    ("meja", "i03", .90, .90, ("fade", .35)),
    ("suap", "n10", .40, .90, ("cut", 0)),
    ("sedap", "a05", .60, 1.20, ("cut", 0)),
    ("tunggu", "a06", .50, .25, ("cut", 0)),
    ("lambat", "b03", .30, 1.40, ("cut", 0)),
    ("pejabat", "n11", .50, .90, ("cut", 0)),
    ("nakal", "a07", .80, 1.90, ("cut", 0)),
    ("kemas", "n12", .40, .90, ("fade", .35)),
    ("hentam", "n13", .30, .80, ("cut", 0)),
    ("tolong", "i04", .20, .50, ("cut", 0)),
    ("kebun", "p01", .90, .40, ("cut", 0)),
    ("rayu", "i05", .30, .60, ("cut", 0)),
    ("pecah", None, 0, 4.80, ("cut", 0)),
    ("cepat", "p02", .90, .40, ("cut", 0)),
    ("lari", None, 0, 3.40, ("cut", 0)),
    ("selangkah", "n14", .40, .90, ("cut", 0)),
    ("sah", "i06", .50, .80, ("cut", 0)),
    ("cukup", "n15", .30, .35, ("cut", 0)),
    ("cinta", "n16", .30, 1.10, ("cut", 0)),
    ("tanya", "a08", .50, .50, ("cut", 0)),
    ("balik", "i07", .70, 1.00, ("cut", 0)),
    ("pulang", None, 0, 4.40, ("fade", .35)),
    ("abu", "a09", 1.30, 1.40, ("cut", 0)),
    ("marah", "n17", .60, 1.00, ("cut", 0)),
    ("tekad", "i08", 1.00, .30, ("cut", 0)),
    ("pecut", "n18", 1.90, .90, ("cut", 0)),
    ("jalan", "a10", 1.30, 1.60, ("fade", .40)),
    ("endcard", None, 0, 7.00, ("fade", .40)),
]
PLACE = {
    "a01": (.06, "hall", .14), "a02": (.10, "hall", .10), "i01": (-.08, "hall", .08), "a03": (.08, "room", .10), "b01": (.10, "open", .08), "b02": (.08, "open", .08),
    "a04": (.12, "room", .10), "i02": (-.10, "room", .08), "i03": (-.10, "hall", .10), "a05": (.12, "hall", .10), "a06": (-.14, "hall", .14), "b03": (.16, "hall", .12),
    "a07": (-.08, "hall", .16), "i04": (0, "hall", .20), "p01": (.12, "open", .08), "i05": (-.08, "open", .08), "p02": (.14, "hall", .10), "i06": (-.06, "open", .06),
    "a08": (-.12, "open", .07), "i07": (.06, "open", .06), "a09": (.08, "open", .06), "i08": (-.06, "open", .06), "a10": (-.10, "open", .07)}
LOOKED_AT = {                                              # what the audit reports and stays, each looked at frame by frame
    "terhenti": "a close-up of running shoes (the camera is five times nearer), so a normal step covers many pixels",
    "kosong": "they sit up in bed, their feet are under the quilt; the child's hand searches on the pillow and touches nothing there",
    "suap": "he rises from the armchair, his feet come back under him",
    "ambil": "his hand closes round the pole behind the headboard, nobody sees the last 13 px",
    "mimpi": "a sleeping child's hand searches on the quilt, there is nothing for it to touch",
    "hentam": "the stool is rammed against the door; only in the last frame before the blow the elbow is 3 px over the limit",
    "meja": "her second hand is behind the plate; the hand in front holds its rim until it stands on the table",
}
ABOUT = dict(
    plot="Sambungan Satu Payung 2. Mira menidurkan Shila di bawah payung lama mereka. Malam itu Azli masuk senyap-senyap, mengambil lukisan \"KITA\" dan payung itu, lalu "
         "membakarnya. Esoknya Mira tetap menyediakan sarapan, tetapi satu suap pun Azli tidak makan. Selepas pintu dikunci dari luar, Mira mengemas beg dan cuba memecahkan "
         "pintu. Tukang kebun mendengar jeritannya dan menolong. Mira dan Shila lari sampai ke pagar... dan tinggal selangkah lagi, Mira berhenti: dia masih isteri yang sah. "
         "Dia berpatah balik. Di tepi rumah mereka terjumpa sisa lukisan dan payung yang hangus. Kali ini Mira tidak berhenti.",
    people="Mira (isteri), Shila (anak), Azli (suami baru), Pakcik tukang kebun; bekas suami dalam gambar lama", thing="Payung merah lama dan lukisan \"KITA\", sekarang hangus",
    who=dict(isteri="Mira", anak="Shila", bos="Azli", bapa="Pakcik tukang kebun"),
    end="Cukup makan, belum tentu cukup disayangi. Kalau anda Mira: patah balik, atau terus pergi? BERSAMBUNG",
    captions=["Tinggal selangkah lagi nak bebas, Mira berhenti. \"Aku masih isterinya yang sah.\" Kalau anda di tempat Mira: patah balik, atau terus melangkah?",
              "Makan cukup. Belanja cukup. Rumah besar. Tapi hatinya tak pernah tenang. Pada anda, cukupkah nafkah kalau seorang isteri hidup dalam ketakutan?",
              "Yang dibakar cuma payung buruk dan lukisan budak. Kenapa itu yang buat Mira pergi? Apa satu barang lama yang anda takkan benarkan sesiapa buang?"])
