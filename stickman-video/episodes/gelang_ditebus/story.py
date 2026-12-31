"""Satu Payung 4: Gelang yang ditebus. Every line and the order of events come word for word from the owner's own script (Google Doc "Skrip Satu Payung 4").

Behind the door at the end of the alley stands the woman who once stood under Rizal's umbrella. She is Azli's first wife, and under her gold she has the same bruise
as Mira. Across the road, in the rain, Rizal carries cement again, and gives back the bangle.

One black umbrella: Rizal held it over Sofea in the first film. Now Sofea holds it over Mira, and in the end he is the one who stands outside it."""
from voices import BANK

TITLE = "Satu Payung 4: Gelang yang ditebus"
LONGEST = 302                                              # the script says four to five minutes
PAUSE = 16
VOICES = {k: BANK[k] for k in ("isteri", "anak", "perempuan", "suami", "bapa")}

LINES = [  # id, speaker, narrator?, text, delivery
    ("n01", "isteri", 1, "Aku lari dari rumah suami aku. Dan yang buka pintu untuk aku... perempuan yang rampas suami pertama aku.", "tense, hushed, hurt storytelling, slow"),
    ("n02", "isteri", 1, "Petang tu juga, lelaki yang ceraikan aku muncul semula... dengan gelang kahwin aku di tangannya.", "quiet, shaken, intimate storytelling, slow"),
    ("n03", "isteri", 1, "Nama aku Mira. Semalam, Azli bakar payung kami. Pagi ni, aku dan Shila lari.", "quiet, sad, intimate storytelling, slow"),
    ("p01", "bapa", 0, "Jangan ikut jalan besar, puan. Tuan lalu situ.", "urgent, hushed, worried, kind old man"),
    ("p02", "bapa", 0, "Pergi ke rumah hujung lorong belakang. Perempuan dalam rumah tu... tahu rasa puan.", "hushed, kind, meaningful old man, slow"),
    ("a01", "anak", 0, "Ibu... kaki adik penat.", "tired, small voice, innocent, slow"),
    ("i01", "isteri", 0, "Sikit lagi, sayang. Ibu dukung.", "tender, tired, motherly, soft, slow"),
    ("n04", "isteri", 1, "Aku ketuk pintu tu. Tangan aku menggeletar.", "hushed, afraid, tense storytelling, slow"),
    ("n05", "isteri", 1, "Bila pintu terbuka... aku kenal muka tu. Muka yang aku nampak di bawah payung suami aku dulu.", "stunned, quiet, hurt, slow"),
    ("s01", "perempuan", 0, "Kau?", "shocked, cold, quiet"),
    ("i02", "isteri", 0, "Awak... perempuan yang Rizal payungkan.", "stunned, trembling, quiet, slow"),
    ("n06", "isteri", 1, "Rizal, suami pertama aku. Dia ceraikan aku demi perempuan ini. Sofea.", "bitter, quiet, sad storytelling, slow"),
    ("s02", "perempuan", 0, "Kau buat apa di sini? Kalau Azli tahu kau datang, kita berdua yang susah.", "hushed, tense, afraid, cold"),
    ("i03", "isteri", 0, "Awak kenal Azli?", "confused, quiet, afraid, slow"),
    ("s03", "perempuan", 0, "Aku isteri dia. Isteri pertama.", "cold, bitter, quiet, slow"),
    ("n07", "isteri", 1, "Perempuan yang rampas suami aku dulu... rupanya madu aku sekarang.", "stunned, bitter, quiet storytelling, slow"),
    ("i04", "isteri", 0, "Jadi awak tinggalkan Rizal... sebab Azli lebih kaya?", "hurt, quietly angry, low voice, slow"),
    ("s04", "perempuan", 0, "Aku tak suruh kau datang. Pergilah, sebelum dia balik.", "cold, defensive, hiding fear, hushed"),
    ("a02", "anak", 0, "Ibu... tangan makcik tu biru. Sama macam tangan ibu.", "soft, worried, innocent, every word clear, slow"),
    ("n08", "isteri", 1, "Di bawah gelang emas yang berlapis-lapis... ada lebam. Di tempat yang sama dengan lebam aku.", "hushed, shaken, compassionate storytelling, slow"),
    ("s05", "perempuan", 0, "Masuklah. Cepat.", "quiet, giving in, urgent"),
    ("n09", "isteri", 1, "Rumah tu cantik. Tapi tingkapnya berjeriji... dan ada seorang budak kecil memeluk kaki ibunya. Anak Sofea... dan anak Azli.", "quiet, uneasy, sad storytelling, slow"),
    ("i05", "isteri", 0, "Kenapa awak tak lari?", "gentle, quiet, slow"),
    ("s06", "perempuan", 0, "Lari ke mana? Masa kahwin, dia suruh aku pindahkan semua harta aku atas nama dia.", "bitter, tired, hopeless, slow"),
    ("s07", "perempuan", 0, "Rizal dulu letak separuh syarikat atas nama aku. Bila aku pergi, aku bawa semuanya. Syarikat dia jatuh.", "ashamed, confessing, quiet, slow"),
    ("n10", "isteri", 1, "Syarikat yang bermula... dengan gelang kahwin aku.", "pained, quiet storytelling, slow"),
    ("s08", "perempuan", 0, "Aku ambil dari Rizal. Azli ambil dari aku. Mungkin ini balasan untuk aku.", "broken, regretful, holding back tears, slow"),
    ("i06", "isteri", 0, "Tak ada orang yang layak dipukul, Sofea. Awak pun tidak.", "firm, gentle, compassionate, slow"),
    ("s09", "perempuan", 0, "Kau tak marah aku?", "small voice, surprised, close to tears, slow"),
    ("i07", "isteri", 0, "Marah. Tapi lebam kita... sama warna.", "honest, sad, quiet, slow"),
    ("n11", "isteri", 1, "Petang tu hujan turun. Shila berdiri di tingkap, pandang tapak binaan di seberang jalan.", "calm, quiet storytelling, slow"),
    ("a03", "anak", 0, "Ibu! Itu ayah! Ayah!", "excited, calling out, longing, innocent"),
    ("n12", "isteri", 1, "Seorang buruh, basah kuyup, angkat simen dalam hujan. Aku kenal cara dia berjalan. Rizal.", "stunned, quiet, heart breaking storytelling, slow"),
    ("n13", "isteri", 1, "Sama macam masa kami miskin dulu. Cuma kali ni... dia seorang diri.", "wistful, sad, tender storytelling, slow"),
    ("s10", "perempuan", 0, "Ambil payung ni. Biar aku... payungkan kau sekali ni.", "soft, regretful, sincere, slow"),
    ("r01", "suami", 0, "Shila? Ya Allah... Shila dah besar.", "overwhelmed, disbelief, close to tears, soft, slow"),
    ("a04", "anak", 0, "Ayah pergi mana? Adik tunggu ayah lama...", "sad, longing, small voice, every word clear, slow"),
    ("i08", "isteri", 0, "Kita dah bukan suami isteri, Rizal.", "calm, guarded, hurt, low voice, slow"),
    ("r02", "suami", 0, "Abang tahu. Abang tak layak pun nak berdiri depan Mira.", "ashamed, humble, quiet, slow"),
    ("r03", "suami", 0, "Bila dia pergi, semuanya hilang. Abang mula semula... dari tapak binaan.", "ashamed, tired, quiet, slow"),
    ("r04", "suami", 0, "Gaji pertama abang, abang terus pergi kedai pajak. Abang tebus balik... gelang ni.", "sincere, emotional, quiet, slow"),
    ("r05", "suami", 0, "Dah lama abang simpan. Tapi abang tak pernah berani pulangkan.", "ashamed, tender, quiet, slow"),
    ("n14", "isteri", 1, "Gelang kahwin aku. Yang aku gadai supaya dia boleh berniaga. Yang dia lupa bila dia senang.", "pained, holding back tears, quiet storytelling, slow"),
    ("r06", "suami", 0, "Abang tak minta Mira maafkan abang. Abang cuma nak pulangkan... apa yang memang milik Mira.", "sincere, regretful, voice trembling, quiet, slow"),
    ("n15", "isteri", 1, "Dia hulurkan gelang itu... tepat ke tangan aku yang masih lebam.", "trembling, quiet storytelling, slow"),
    ("a05", "anak", 0, "Ibu... ayah basah. Kita payung sama-sama, boleh?", "pleading softly, hopeful, innocent, every word clear, slow"),
    ("n16", "isteri", 1, "Dulu dia biarkan aku kehujanan. Sekarang dia yang basah kuyup... menunggu jawapan aku.", "quiet, torn, sad storytelling, slow"),
    ("n17", "isteri", 1, "Patutkah aku terima dia semula... atau biarkan dia terus menyesal?", "torn, searching, quiet, almost whispering, slow"),
]

TAKES = {
    "s01": dict(say="Kau?... Kau buat apa di sini?"),
    "s05": dict(say="Masuklah. Cepat... Sebelum orang nampak."),
    "p01": dict(say="Jangan ikut jalan besar, puan... Tuan lalu situ."),
    "p02": dict(style="very slow, hushed, kind, meaningful old man", say="Pergi ke rumah hujung lorong belakang... Perempuan dalam rumah tu... tahu rasa puan."),
    "n04": dict(style="low voice, hushed, tense storytelling, slow"),
    "i02": dict(style="very slow, low voice, quiet, stunned, hurt", say="Awak... perempuan yang Rizal payungkan. Saya ingat muka awak."),
    "n09": dict(style="quiet, uneasy, sad storytelling, slow, clear words", say="Rumah tu... cantik. Tapi tingkapnya berjeriji... Dan ada seorang budak kecil, memeluk kaki ibunya. Anak Sofea... dan anak Azli."),
    "s09": dict(style="very slow, low voice, quiet, surprised, holding back tears", say="Kau... tak marah aku?... Sikit pun tak marah?"),
    "n12": dict(style="low voice, quiet, stunned storytelling, slow, clear words", say="Seorang buruh. Basah kuyup. Angkat simen dalam hujan... Aku kenal cara dia berjalan. Rizal."),
}

CAPS = {
    "n01": ["Aku lari dari / rumah suami aku.", "Dan yang buka pintu / untuk aku...", "perempuan yang rampas", "suami pertama aku."],
    "n02": ["Petang tu juga,", "lelaki yang / ceraikan aku", "muncul semula...", "dengan gelang / kahwin aku", "di tangannya."],
    "n03": ["Nama aku Mira.", "Semalam, Azli bakar / payung kami.", "Pagi ni, / aku dan Shila lari."],
    "p01": ["Jangan ikut / jalan besar, puan.", "Tuan lalu situ."],
    "p02": ["Pergi ke rumah / hujung lorong belakang.", "Perempuan / dalam rumah tu...", "tahu rasa puan."],
    "a01": ["Ibu...", "kaki adik penat."],
    "i01": ["Sikit lagi, sayang.", "Ibu dukung."],
    "n04": ["Aku ketuk pintu tu.", "Tangan aku / menggeletar."],
    "n05": ["Bila pintu terbuka...", "aku kenal muka tu.", "Muka yang aku nampak", "di bawah payung / suami aku dulu."],
    "i02": ["Awak...", "perempuan yang / Rizal payungkan."],
    "n06": ["Rizal, / suami pertama aku.", "Dia ceraikan aku", "demi perempuan ini.", "Sofea."],
    "s02": ["Kau buat apa di sini?", "Kalau Azli tahu / kau datang,", "kita berdua / yang susah."],
    "s03": ["Aku isteri dia.", "Isteri pertama."],
    "n07": ["Perempuan yang rampas / suami aku dulu...", "rupanya / madu aku sekarang."],
    "i04": ["Jadi awak / tinggalkan Rizal...", "sebab Azli / lebih kaya?"],
    "s04": ["Aku tak suruh / kau datang.", "Pergilah, / sebelum dia balik."],
    "a02": ["Ibu...", "tangan makcik tu biru.", "Sama macam / tangan ibu."],
    "n08": ["Di bawah gelang emas / yang berlapis-lapis...", "ada lebam.", "Di tempat yang sama / dengan lebam aku."],
    "n09": ["Rumah tu cantik.", "Tapi tingkapnya / berjeriji...", "dan ada seorang / budak kecil", "memeluk kaki ibunya.", "Anak Sofea...", "dan anak Azli."],
    "s06": ["Lari ke mana?", "Masa kahwin,", "dia suruh aku pindahkan / semua harta aku", "atas nama dia."],
    "s07": ["Rizal dulu letak / separuh syarikat", "atas nama aku.", "Bila aku pergi, / aku bawa semuanya.", "Syarikat dia jatuh."],
    "n10": ["Syarikat yang / bermula...", "dengan / gelang kahwin aku."],
    "s08": ["Aku ambil dari Rizal.", "Azli ambil dari aku.", "Mungkin ini / balasan untuk aku."],
    "i06": ["Tak ada orang yang / layak dipukul, Sofea.", "Awak pun tidak."],
    "i07": ["Marah.", "Tapi lebam kita...", "sama warna."],
    "n11": ["Petang tu / hujan turun.", "Shila berdiri / di tingkap,", "pandang tapak binaan / di seberang jalan."],
    "a03": ["Ibu!", "Itu ayah! Ayah!"],
    "n12": ["Seorang buruh, / basah kuyup,", "angkat simen / dalam hujan.", "Aku kenal / cara dia berjalan.", "Rizal."],
    "n13": ["Sama macam masa / kami miskin dulu.", "Cuma kali ni...", "dia seorang diri."],
    "s10": ["Ambil payung ni.", "Biar aku...", "payungkan kau / sekali ni."],
    "r01": ["Shila?", "Ya Allah...", "Shila dah besar."],
    "a04": ["Ayah pergi mana?", "Adik tunggu / ayah lama..."],
    "i08": ["Kita dah bukan / suami isteri, Rizal."],
    "r02": ["Abang tahu.", "Abang tak layak pun", "nak berdiri / depan Mira."],
    "r03": ["Bila dia pergi,", "semuanya hilang.", "Abang mula semula...", "dari tapak binaan."],
    "r04": ["Gaji pertama abang,", "abang terus pergi / kedai pajak.", "Abang tebus balik...", "gelang ni."],
    "r05": ["Dah lama / abang simpan.", "Tapi abang / tak pernah berani", "pulangkan."],
    "n14": ["Gelang kahwin aku.", "Yang aku gadai / supaya dia", "boleh berniaga.", "Yang dia lupa / bila dia senang."],
    "r06": ["Abang tak minta / Mira maafkan abang.", "Abang cuma / nak pulangkan...", "apa yang memang / milik Mira."],
    "n15": ["Dia hulurkan / gelang itu...", "tepat ke tangan aku / yang masih lebam."],
    "a05": ["Ibu...", "ayah basah.", "Kita payung / sama-sama, boleh?"],
    "n16": ["Dulu dia biarkan aku / kehujanan.", "Sekarang dia yang / basah kuyup...", "menunggu / jawapan aku."],
    "n17": ["Patutkah aku / terima dia semula...", "atau biarkan dia / terus menyesal?"],
}

PLAN = [
    ("kenal", "n01", .20, .25, ("cut", 0)),                # the hook: who opens the door ...
    ("pulangan", "n02", .15, .55, ("cut", 0)),             # ... and who comes back
    ("title", None, 0, 2.60, ("cut", 0)),
    ("semalam", "n03", .35, .45, ("fade", .30)),           # before this
    ("jangan", "p01", .70, .30, ("fade", .30)),            # the main road, the same rain
    ("hujung", "p02", .20, .60, ("cut", 0)),
    ("penat", "a01", .70, .35, ("fade", .30)),             # the alley
    ("dukung", "i01", .30, .70, ("cut", 0)),
    ("ketuk", "n04", .45, .55, ("cut", 0)),
    ("buka", "n05", .60, .50, ("cut", 0)),
    ("kau", "s01", .35, .60, ("cut", 0)),
    ("awak", "i02", .30, .50, ("cut", 0)),
    ("sofea", "n06", .25, .55, ("cut", 0)),
    ("susah", "s02", .30, .35, ("cut", 0)),
    ("kenalkah", "i03", .30, .35, ("cut", 0)),
    ("pertama", "s03", .40, .55, ("cut", 0)),
    ("madu", "n07", .30, .60, ("cut", 0)),
    ("tinggalkan", "i04", .25, .35, ("cut", 0)),
    ("pergilah", "s04", .25, .30, ("cut", 0)),
    ("biru", "a02", .35, .35, ("cut", 0)),
    ("lebam", "n08", .25, .70, ("cut", 0)),
    ("masuklah", "s05", .70, .60, ("cut", 0)),
    ("jeriji", "n09", .40, .50, ("fade", .30)),            # her house
    ("kenapa", "i05", .30, .35, ("cut", 0)),
    ("harta", "s06", .35, .35, ("cut", 0)),
    ("separuh", "s07", .25, .40, ("cut", 0)),
    ("bermula", "n10", .25, .60, ("cut", 0)),
    ("balasan", "s08", .30, .70, ("cut", 0)),
    ("layak", "i06", .30, .60, ("cut", 0)),
    ("marahkah", "s09", .25, .30, ("cut", 0)),
    ("warna", "i07", .35, .90, ("cut", 0)),
    ("tingkap", "n11", .60, .40, ("fade", .45)),           # the afternoon
    ("ayah", "a03", .25, .35, ("cut", 0)),
    ("buruh", "n12", .30, .60, ("cut", 0)),
    ("miskin", "n13", .25, .50, ("cut", 0)),
    ("payungkan", "s10", .35, .60, ("cut", 0)),
    ("lintas", None, 0, 2.60, ("cut", 0)),
    ("besar", "r01", .50, .40, ("cut", 0)),
    ("lama", "a04", .30, .80, ("cut", 0)),
    ("bukan", "i08", .40, .50, ("cut", 0)),
    ("tahu", "r02", .30, .40, ("cut", 0)),
    ("hilang", "r03", .25, .40, ("cut", 0)),
    ("tebus", "r04", .30, .60, ("cut", 0)),
    ("simpan", "r05", .30, .50, ("cut", 0)),
    ("cincin", "n14", .30, .60, ("cut", 0)),
    ("milik", "r06", .30, .50, ("cut", 0)),
    ("hulur", "n15", .30, .70, ("cut", 0)),
    ("sama", "a05", .40, .60, ("cut", 0)),
    ("kehujanan", "n16", .25, .60, ("cut", 0)),
    ("patut", "n17", .40, 1.10, ("cut", 0)),
    ("endcard", None, 0, 7.20, ("fade", .40)),
]
PLACE = {
    "p01": (-.14, "open", .07), "p02": (-.12, "open", .07), "a01": (-.10, "open", .08), "i01": (.05, "open", .08), "s01": (.12, "hall", .10), "i02": (-.12, "open", .08),
    "s02": (.12, "hall", .10), "i03": (-.10, "open", .08), "s03": (.10, "hall", .10), "i04": (-.12, "open", .08), "s04": (.12, "hall", .10), "a02": (-.06, "open", .08),
    "s05": (.10, "hall", .10), "i05": (-.12, "room", .10), "s06": (.10, "room", .10), "s07": (.10, "room", .10), "s08": (.08, "room", .10), "i06": (-.08, "room", .10),
    "s09": (.10, "room", .10), "i07": (-.08, "room", .10), "a03": (0, "room", .12), "s10": (.12, "open", .08), "r01": (.10, "open", .06), "a04": (-.08, "open", .06),
    "i08": (-.12, "open", .06), "r02": (.12, "open", .06), "r03": (.10, "open", .06), "r04": (.08, "open", .06), "r05": (.10, "open", .06), "r06": (.10, "open", .06), "a05": (0, "open", .06)}
LOOKED_AT = {}
ABOUT = dict(
    plot="Sambungan Satu Payung 3. Mira dan Shila lari mengikut arah yang ditunjuk tukang kebun, ke sebuah rumah di lorong belakang. Yang membuka pintu ialah Sofea, perempuan yang dulu "
         "merampas Rizal, suami pertama Mira. Rupanya Sofea isteri pertama Azli, jadi dia madu Mira. Mula-mula mereka bertegang, sampai Mira nampak lebam di bawah gelang emas Sofea, sama "
         "seperti lebam di tangannya sendiri. Petang itu hujan turun, dan Shila nampak seorang buruh di tapak binaan seberang jalan. \"Ayah!\" Rizal, yang kini kembali menjadi buruh, "
         "menghulurkan gelang kahwin yang Mira gadai dulu. Dia sudah menebusnya, tetapi tidak pernah berani memulangkannya.",
    people="Mira (isteri), Shila (anak), Sofea (isteri pertama Azli), anak kecil Sofea, Rizal (suami pertama Mira, kini buruh binaan), Pakcik tukang kebun. Azli hanya disebut",
    thing="Gelang kahwin Mira, lebam di pergelangan tangan, payung Sofea",
    who=dict(isteri="Mira", anak="Shila", perempuan="Sofea", suami="Rizal", bapa="Pakcik tukang kebun"),
    end="Dia tebus gelang itu dengan gaji seorang buruh. Tapi hati yang dia patahkan, boleh ditebus juga? Kalau anda Mira: terima Rizal semula, atau biarkan dia terus menyesal? BERSAMBUNG",
    captions=["Dia ceraikan Mira demi perempuan lain. Sekarang dia buruh semula, berdiri dalam hujan, menghulur gelang kahwin yang dia tebus sendiri. Kalau anda Mira: terima Rizal, atau biarkan dia terus menyesal?",
              "Perempuan yang rampas suami Mira dulu, rupanya madunya sekarang. Dan lebam di tangan mereka sama warna. Pada anda, patutkah Mira maafkan Sofea?",
              "Dia ambil dari Rizal. Azli ambil dari dia. Pernahkah anda nampak apa yang kita buat pada orang lain, akhirnya berbalik pada diri sendiri?"])
