"""Satu Payung 5: Payung terakhir. The last part. Every line and the order of events come word for word from the owner's own script (Google Doc "Skrip Satu Payung 5").

The man who once let her stand in the rain becomes an umbrella himself: he stands between Azli's hand and his daughter. Mira forgives him and goes on alone.

One umbrella: Sofea's black one. After the night in the hospital it carries a yellow patch, as the red one did, and four people stand under it. Then another black umbrella comes."""
from voices import BANK

TITLE = "Satu Payung 5: Payung terakhir"
LONGEST = 345                                              # the script says about 4:30; the owner about film 4: "no worry kalau video jadi lebih 5 minit sedikit, video jangan kelam kabut"
PAUSE = 19
VOICES = {k: BANK[k] for k in ("isteri", "anak", "perempuan", "suami", "bos", "kaya", "doktor")}
PHONE = ("b01",)                                           # this voice comes out of a telephone

# the owner about the hook: "bahasa mira jangan indonesia". Said to the voice where a line had come out with an Indonesian accent; the words of the script are untouched
MY = "Malaysian woman from Kuala Lumpur, Malaysian Malay accent, "

LINES = [  # id, speaker, narrator?, text, delivery
    ("n01", "isteri", 1, "Lelaki yang dulu biarkan aku kehujanan... akhirnya rebah dalam hujan, melindungi anak aku.", MY + "quiet, shaken, intimate storytelling, slow"),
    # the second sentence of the script ("... rupanya ada seorang lagi yang menunggu") is out, the owner: "stop hook untuk hint ada orang nak pikat dia"
    ("n03", "isteri", 1, "Nama aku Mira. Semalam, Rizal pulangkan gelang kahwin aku. Aku ambil... tapi hati aku belum ada jawapan.", "quiet, sad, intimate storytelling, slow"),
    ("s01", "perempuan", 0, "Mira, dengar ni.", "hushed, serious, quiet, slow"),
    ("b01", "bos", 0, "Kalau kau berdua cuba lari, aku cari kau. Anak-anak kau pun aku tak lepaskan.", "very slow, cold, menacing, low voice"),
    ("s02", "perempuan", 0, "Dah lama aku simpan rakaman ni. Tapi aku tak pernah berani seorang diri.", "ashamed, confessing, quiet, slow"),
    ("i01", "isteri", 0, "Sekarang awak tak seorang. Kita pergi sama-sama.", "firm, gentle, warm, low voice, slow"),
    ("n04", "isteri", 1, "Pagi tu, dua orang isteri Azli masuk balai polis... berpegangan tangan.", "calm, brave, quiet storytelling, slow"),
    ("n05", "isteri", 1, "Laporan dibuat. Tapi Azli... lebih cepat dapat tahu.", "quiet, uneasy storytelling, slow"),
    ("n06", "isteri", 1, "Petang tu hujan lebat. Sebuah kereta berhenti mengejut di depan rumah.", "hushed, tense storytelling, slow"),
    ("b02", "bos", 0, "Sofea! Mira! Buka pintu ni!", "very slow, deep low bass voice, furious, threatening, growling"),
    ("s03", "perempuan", 0, "Bawa budak-budak masuk bilik! Cepat!", "afraid, urgent, hushed"),
    ("n07", "isteri", 1, "Pintu tu terbuka dengan satu hentakan.", "hushed, afraid, tense storytelling, slow"),
    ("b03", "bos", 0, "Berani kau buat laporan polis? Aku bagi kau makan, aku bagi kau rumah!", "very slow, cold, furious, menacing, low voice"),
    ("n08", "isteri", 1, "Dia angkat tangan pada Shila. Dan sebelum tangan tu jatuh... Rizal, dari tapak binaan seberang jalan, berdiri di depan anak aku.", "hushed, shaken, tense storytelling, slow"),
    ("r01", "suami", 0, "Jangan sentuh anak aku.", "very slow, firm, low voice, calm, breathless"),
    ("b04", "bos", 0, "Kau? Buruh jalanan?", "very slow, contemptuous, mocking, low voice"),
    ("r02", "suami", 0, "Aku ayah dia. Itu saja yang aku ada sekarang.", "firm, quiet, sincere, emotional, slow"),
    ("n09", "isteri", 1, "Azli pukul dia. Sekali. Dua kali. Rizal tak lari. Dia peluk Shila... dan biarkan dirinya jadi payung.", "pained, holding back tears, quiet storytelling, very slow"),
    ("n10", "isteri", 1, "Siren polis berbunyi. Tapi Rizal... dah rebah dalam hujan.", "broken, quiet storytelling, slow"),
    ("a01", "anak", 0, "Ayah! Ayah bangun! Adik payungkan ayah... ayah bangunlah!", "crying, pleading, longing, every word clear, slow"),
    ("n11", "isteri", 1, "Malam tu, di hospital yang sama... tempat Shila pernah dirawat dulu.", "tired, quiet, sad storytelling, slow"),
    ("d01", "doktor", 0, "Tulang rusuknya patah, kepalanya cedera. Dia akan sembuh... tapi perlukan masa.", MY.replace("woman", "man") + "calm, gentle, serious, slow"),
    ("r03", "suami", 0, "Shila... dia tak apa-apa?", "weak, worried, hoarse, quiet, slow"),
    ("i02", "isteri", 0, "Dia selamat. Sebab abang.", "gentle, moved, quiet, slow"),
    ("r04", "suami", 0, "Dulu abang biarkan Mira kehujanan. Sekurang-kurangnya hari ni... abang sempat jadi payung.", "weak, regretful, tender, quiet, slow"),
    ("n12", "isteri", 1, "Aku buka genggaman aku. Gelang kahwin tu... aku letak di tapak tangan dia.", "trembling, quiet storytelling, slow"),
    ("i03", "isteri", 0, "Simpan untuk Shila, bila dia kahwin nanti.", "tender, sad, soft, slow"),
    ("r05", "suami", 0, "Jadi Mira... takkan kembali?", "very slow, sad, hopeful, low voice, every word clear"),
    ("i04", "isteri", 0, "Saya maafkan abang. Tapi saya dah belajar berdiri... tanpa tunggu sesiapa payungkan saya.", "gentle, firm, honest, tearful, slow"),
    ("n13", "isteri", 1, "Dia menangis, dan dia angguk. Aku pun menangis. Bukan sebab menyesal... sebab akhirnya, kami berdua lepas.", "tearful, relieved, quiet storytelling, slow"),
    ("n14", "isteri", 1, "Beberapa bulan kemudian, Azli dihadapkan ke mahkamah.", "calm, lighter, warm storytelling, slow"),
    ("n14a", "isteri", 1, "Dan Mahkamah Syariah luluskan fasakh kami berdua.", "calm, lighter, warm storytelling, slow"),       # added by the owner: "jangan lupa, part fasakh"
    ("n14b", "isteri", 1, "Aku dan Sofea buka gerai kuih kecil.", "calm, lighter, warm storytelling, slow"),
    ("s04", "perempuan", 0, "Dulu aku rampas payung kau. Hari ni... kita kongsi satu.", "soft, grateful, sincere, smiling, slow"),
    ("a02", "anak", 0, "Ibu! Makcik Sofea! Hujan! Masuk bawah payung adik!", "happy, excited, calling out, innocent"),
    ("n15", "isteri", 1, "Dulu, satu payung untuk tiga orang. Sekarang... satu payung untuk dua ibu dan dua anak.", "warm, moved, smiling storytelling, slow"),
    ("n16", "isteri", 1, "Petang tu, sebuah kereta hitam berhenti di depan gerai. Lelaki yang keluar... aku kenal. Hakim. Dialah yang bayar bil hospital Shila, dulu.", "hushed, surprised, intimate storytelling, slow"),
    ("h01", "kaya", 0, "Awak pernah kata, budi saya awak balas... tapi bukan dengan hati awak.", "gentle, sincere, calm, warm, slow"),
    ("h02", "kaya", 0, "Sekarang... hati awak milik siapa?", "soft, sincere, hopeful, quiet, very slow"),
    ("n17", "isteri", 1, "Aku terkaku. Dan payung di tangan aku... hampir terlepas.", MY + "stunned, breathless, almost whispering, slow"),
]

TAKES = {                                                  # -nya as people say it in Kuala Lumpur; longer texts for short lines, dots where they breathe
    "n01": dict(sounds={"akhirnya": "akhirnye"}),
    "s01": dict(say="Mira, dengar ni... Ini suara dia."),
    "b01": dict(say="Kalau kau berdua cuba lari... aku cari kau. Anak-anak kau pun... aku tak lepaskan."),
    "b02": dict(say="Sofea!... Mira!... Buka pintu ni!... Aku tahu kau ada di dalam.", sounds={"Sofea": "Sofiya"}, seeds=(10, 60, 110, 160, 210)),
    "n07": dict(say="Pintu tu terbuka... dengan satu hentakan... Semua orang diam."),
    "s02": dict(say="Dah lama aku... simpan rakaman ni. Tapi aku tak pernah... berani seorang diri."),
    "s03": dict(say="Bawa budak-budak masuk bilik! Cepat!... Jangan keluar."),
    "b03": dict(say="Berani kau... buat laporan polis? Aku bagi kau makan. Aku bagi kau rumah!"),
    "r01": dict(say="Jangan sentuh anak aku... Lepaskan dia."),
    "b04": dict(say="Kau?... Buruh jalanan?... Seorang buruh, nak lawan aku?", seeds=(16, 66, 116, 166, 216)),
    "r02": dict(say="Aku ayah dia... Itu saja yang aku ada sekarang."),
    "n08": dict(say="Dia angkat tangan pada Shila. Dan sebelum tangan tu jatuh... Rizal... dari tapak binaan seberang jalan, berdiri di depan anak aku... Dia tak takut."),
    "n09": dict(say="Azli pukul dia... Sekali... Dua kali... Rizal tak lari. Dia peluk Shila... dan biarkan dirinya jadi payung."),
    "d01": dict(sounds={"rusuknya": "rusuknye", "kepalanya": "kepalanye", "cedera": "cedere", "masa": "mase"}),
    "r03": dict(say="Shila... dia tak apa-apa?... Dia di mana?"),
    "i02": dict(say="Dia selamat... Sebab abang... Rehatlah dulu."),
    "n14": dict(say="Beberapa bulan kemudian, Azli dihadapkan ke mahkamah. Aku dan Sofea buka gerai kuih kecil.", seeds=(131, 181, 231)),
    "n14a": dict(say="Dan Mahkamah Syariah... luluskan fasakh kami berdua.", seeds=(131, 181, 231)),
    "r05": dict(say="Jadi, Mira... takkan kembali?... Betul ke, Mira?", seeds=(28, 78, 128, 178, 228)),
    "h02": dict(say="Sekarang... hati awak milik siapa?... Saya nak tahu."),
}

CAPS = {
    "n01": ["Lelaki yang dulu / biarkan aku kehujanan...", "akhirnya rebah / dalam hujan,", "melindungi / anak aku."],
    "n03": ["Nama aku Mira.", "Semalam, Rizal pulangkan / gelang kahwin aku.", "Aku ambil...", "tapi hati aku / belum ada jawapan."],
    "b01": ["Kalau kau berdua / cuba lari,", "aku cari kau.", "Anak-anak kau pun / aku tak lepaskan."],
    "s02": ["Dah lama aku simpan / rakaman ni.", "Tapi aku tak pernah / berani seorang diri."],
    "i01": ["Sekarang / awak tak seorang.", "Kita pergi / sama-sama."],
    "n04": ["Pagi tu,", "dua orang isteri Azli / masuk balai polis...", "berpegangan tangan."],
    "n05": ["Laporan dibuat.", "Tapi Azli...", "lebih cepat / dapat tahu."],
    "n06": ["Petang tu / hujan lebat.", "Sebuah kereta / berhenti mengejut", "di depan rumah."],
    "b02": ["Sofea! Mira!", "Buka pintu ni!"],
    "s03": ["Bawa budak-budak / masuk bilik!", "Cepat!"],
    "n07": ["Pintu tu terbuka", "dengan / satu hentakan."],
    "b03": ["Berani kau buat / laporan polis?", "Aku bagi kau makan,", "aku bagi kau rumah!"],
    "n08": ["Dia angkat tangan / pada Shila.", "Dan sebelum / tangan tu jatuh...", "Rizal,", "dari tapak binaan / seberang jalan,", "berdiri di depan / anak aku."],
    "b04": ["Kau?", "Buruh jalanan?"],
    "r02": ["Aku ayah dia.", "Itu saja yang / aku ada sekarang."],
    "n09": ["Azli pukul dia.", "Sekali.", "Dua kali.", "Rizal tak lari.", "Dia peluk Shila...", "dan biarkan dirinya / jadi payung."],
    "n10": ["Siren polis berbunyi.", "Tapi Rizal...", "dah rebah / dalam hujan."],
    "a01": ["Ayah!", "Ayah bangun!", "Adik payungkan ayah...", "ayah bangunlah!"],
    "n11": ["Malam tu,", "di hospital / yang sama...", "tempat Shila pernah / dirawat dulu."],
    "d01": ["Tulang rusuknya patah,", "kepalanya cedera.", "Dia akan sembuh...", "tapi perlukan masa."],
    "r03": ["Shila...", "dia tak apa-apa?"],
    "i02": ["Dia selamat.", "Sebab abang."],
    "r04": ["Dulu abang biarkan / Mira kehujanan.", "Sekurang-kurangnya / hari ni...", "abang sempat / jadi payung."],
    "n12": ["Aku buka / genggaman aku.", "Gelang kahwin tu...", "aku letak di / tapak tangan dia."],
    "i03": ["Simpan untuk Shila,", "bila dia / kahwin nanti."],
    "r05": ["Jadi Mira...", "takkan kembali?"],
    "i04": ["Saya maafkan abang.", "Tapi saya dah / belajar berdiri...", "tanpa tunggu sesiapa / payungkan saya."],
    "n13": ["Dia menangis, / dan dia angguk.", "Aku pun menangis.", "Bukan sebab / menyesal...", "sebab akhirnya,", "kami berdua lepas."],
    "n14": ["Beberapa bulan / kemudian,", "Azli dihadapkan / ke mahkamah."],
    "n14a": ["Dan Mahkamah Syariah", "luluskan fasakh", "kami berdua."],
    "n14b": ["Aku dan Sofea", "buka gerai kuih kecil."],
    "s04": ["Dulu aku rampas / payung kau.", "Hari ni...", "kita kongsi satu."],
    "a02": ["Ibu!", "Makcik Sofea! Hujan!", "Masuk bawah / payung adik!"],
    "n15": ["Dulu, satu payung / untuk tiga orang.", "Sekarang...", "satu payung / untuk dua ibu", "dan dua anak."],
    "n16": ["Petang tu,", "sebuah kereta hitam / berhenti di depan gerai.", "Lelaki yang keluar...", "aku kenal.", "Hakim.", "Dialah yang bayar / bil hospital Shila, dulu."],
    "h01": ["Awak pernah kata,", "budi saya awak balas...", "tapi bukan dengan / hati awak."],
    "h02": ["Sekarang...", "hati awak / milik siapa?"],
    "n17": ["Aku terkaku.", "Dan payung / di tangan aku...", "hampir terlepas."],
}

PLAN = [
    ("rebah", "n01", .30, .95, ("cut", 0)),                # the hook: who falls in the rain, and for whom. Nothing about what comes at the end
    ("title", None, 0, 2.80, ("cut", 0)),
    ("jawapan", "n03", .50, .80, ("fade", .30)),           # before this
    ("dengar", "s01", .90, .60, ("cut", 0)),               # the recording
    ("rakaman", "b01", .70, .90, ("cut", 0)),
    ("simpan", "s02", .50, .60, ("cut", 0)),
    ("seorang", "i01", .50, 1.10, ("cut", 0)),
    ("balai", "n04", .80, .90, ("fade", .40)),
    ("laporan", "n05", .60, 1.20, ("cut", 0)),
    ("kereta", "n06", .90, .90, ("fade", .40)),            # the afternoon
    ("gegar", "b02", 1.40, .70, ("cut", 0)),
    ("bilik", "s03", .40, 1.10, ("cut", 0)),
    ("hentak", "n07", 1.70, .70, ("cut", 0)),
    ("berani", "b03", .60, .60, ("cut", 0)),
    ("rempuh", None, 0, 3.60, ("cut", 0)),                 # how they got out of the house (the owner: "kenapa scene macam cacat dan lompat")
    ("lari", None, 0, 6.00, ("cut", 0)),                   # the road: she falls, and he comes after them
    ("angkat", "n08", .50, .90, ("cut", 0)),
    ("jangan", "r01", .50, .80, ("cut", 0)),
    ("buruh", "b04", .40, .50, ("cut", 0)),
    ("ayahnya", "r02", .50, 1.00, ("cut", 0)),
    ("payung", "n09", .60, 1.50, ("cut", 0)),
    ("siren", "n10", 1.30, 2.00, ("cut", 0)),              # ... and Sofea comes out with the umbrella
    ("bangun", "a01", .70, 2.00, ("cut", 0)),
    ("hospital", "n11", .90, .70, ("black", .60)),         # the night
    ("doktor", "d01", .50, .80, ("cut", 0)),
    ("apa", "r03", 1.10, .50, ("fade", .30)),
    ("selamat", "i02", .50, .90, ("cut", 0)),
    ("sempat", "r04", .50, 1.10, ("cut", 0)),
    ("genggam", "n12", .50, 1.20, ("cut", 0)),
    ("kahwin", "i03", .50, .90, ("cut", 0)),
    ("kembali", "r05", .60, 1.00, ("cut", 0)),
    ("berdiri", "i04", .60, 1.30, ("cut", 0)),
    ("lepas", "n13", .60, 1.60, ("cut", 0)),
    ("mahkamah", "n14", .70, .60, ("white", .50)),         # months later: he in the dock ...
    ("fasakh", "n14a", .60, 2.80, ("cut", 0)),             # ... and both women free
    ("gerai_buka", "n14b", .40, .80, ("cut", 0)),
    ("kongsi", "s04", .80, .90, ("fade", .40)),            # other days: soft changes
    ("hujan", "a02", 1.10, .80, ("fade", .40)),
    ("empat", "n15", .60, 1.40, ("cut", 0)),
    ("hakim", "n16", 1.20, .90, ("fade", .40)),
    ("budi", "h01", .60, .80, ("cut", 0)),
    ("milik", "h02", .70, 1.20, ("cut", 0)),
    ("terkaku", "n17", .60, 1.60, ("cut", 0)),
    ("endcard", None, 0, 6.60, ("fade", .40)),
]
PLACE = {
    "s01": (.10, "room", .10), "b01": (0, "room", .05), "s02": (.10, "room", .10), "i01": (-.10, "room", .10), "b02": (-.12, "open", .10), "s03": (.10, "room", .12),
    "b03": (-.12, "room", .12), "r01": (.06, "open", .06), "b04": (-.12, "open", .07), "r02": (.08, "open", .06), "a01": (.05, "open", .07), "d01": (.10, "hall", .12),
    "r03": (-.10, "room", .10), "i02": (.10, "room", .10), "r04": (-.10, "room", .10), "i03": (.10, "room", .10), "r05": (-.10, "room", .10), "i04": (.10, "room", .10),
    "s04": (.10, "open", .07), "a02": (-.05, "open", .08), "h01": (.12, "open", .07), "h02": (.12, "open", .07)}
LOOKED_AT = {"balai": "the first frame only, still invisible in the cross-fade: the boy's hand is there one frame later"}
ABOUT = dict(
    plot="Sambungan Satu Payung 4, episod terakhir. Sofea memperdengarkan rakaman Azli mengugut mereka, dan buat kali pertama dua isteri Azli pergi ke balai polis bersama-sama. Azli dapat tahu. "
         "Petang itu dalam hujan lebat dia datang mengamuk dan mengangkat tangan pada Shila. Rizal, dari tapak binaan seberang jalan, berdiri di depan anaknya dan menahan pukulan sampai rebah. "
         "Sofea keluar membawa payungnya, dan Shila memayungi ayahnya. "
         "Di hospital yang sama tempat Shila pernah dirawat, Mira meletakkan gelang kahwin itu di tapak tangan Rizal untuk disimpan bagi Shila. Dia memaafkan Rizal, tetapi tidak kembali sebagai "
         "isteri. Beberapa bulan kemudian Azli dihadapkan ke mahkamah, dan Mahkamah Syariah meluluskan fasakh Mira dan Sofea. Mereka membuka gerai kuih, dan dua ibu serta dua anak berkongsi satu payung. Lalu sebuah kereta hitam berhenti: Hakim, lelaki kaya yang dulu "
         "membayar bil hospital Shila, datang semula dengan satu soalan.",
    people="Mira (isteri), Shila (anak), Sofea (isteri pertama Azli), anak kecil Sofea, Rizal (suami pertama Mira, buruh binaan, kemudian pesakit hospital), Azli (suami kedua), Doktor, "
           "Hakim (lelaki kaya pertama dari episod 1, kali pertama bernama)",
    thing="Rakaman suara dalam telefon Sofea, gelang kahwin Mira, payung Sofea, kereta hitam dan payung hitam Hakim",
    who=dict(isteri="Mira", anak="Shila", perempuan="Sofea", suami="Rizal", bos="Azli", kaya="Hakim", doktor="Doktor"),
    end="TAMAT",
    captions=["Lelaki yang dulu biarkan Mira kehujanan, hari ini rebah dalam hujan melindungi anaknya. Mira maafkan dia, tapi tak kembali. Kalau anda Mira, adakah anda buat pilihan yang sama?",
              "Dulu satu payung untuk tiga orang. Sekarang satu payung untuk dua ibu dan dua anak. Siapa yang pernah jadi payung anda, walaupun dia pernah lukakan anda?",
              "Dia tak lari. Dia peluk anaknya, dan biarkan dirinya jadi payung. Apa pengorbanan ayah anda yang anda tak pernah lupa?"])
