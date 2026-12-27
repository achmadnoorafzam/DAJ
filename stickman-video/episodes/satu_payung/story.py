"""Satu Payung. A wife turns a rich man down for her poor husband; when he is rich himself, he turns her down.
One patched red umbrella ties the whole story together."""
from voices import BANK

TITLE = "Satu Payung"
VOICES = {k: BANK[k] for k in ("isteri", "kaya", "suami", "anak")}

LINES = [  # id, speaker, narrator?, text, delivery
    ("n01", "isteri", 1, "Aku pernah tolak seorang lelaki kaya... demi suami aku yang miskin.", "quiet, sorrowful, slow, intimate storytelling"),
    ("n02", "isteri", 1, "Tapi bila suami aku dah kaya... aku pula yang dia tolak.", "bitter sadness, holding back tears, slow"),
    ("n03", "isteri", 1, "Dulu, kami memang susah. Bila hujan, rumah bocor. Payung pun... ada satu saja.", "gentle, nostalgic, tender, slow"),
    ("n04", "isteri", 1, "Suami aku buruh binaan. Keluar sebelum subuh, balik lewat malam.", "gentle, proud, tender"),
    ("n05", "isteri", 1, "Aku pula uruskan semuanya di rumah. Masak, basuh, jaga anak.", "gentle, warm, tender"),
    ("n06", "isteri", 1, "Kalau nasi tak cukup... aku senyum, dan cakap, saya dah makan.", "tender, soft, slightly choked with emotion, slow"),
    ("n07", "isteri", 1, "Satu hari, seorang lelaki kaya datang mencari aku.", "quiet, slightly tense storytelling"),
    ("k01", "kaya", 0, "Tinggalkan suami awak. Rumah besar, kereta, emas... semuanya untuk awak.", "arrogant, smooth, persuasive"),
    ("k02", "kaya", 0, "Dengan saya... awak takkan basah lagi.", "smooth, seductive, confident, slow"),
    ("i01", "isteri", 0, "Suami saya memang miskin. Tapi dia tak pernah buat saya rasa miskin.", "firm, dignified, sincere, soft"),
    ("i02", "isteri", 0, "Biarlah saya basah... asalkan bersama dia.", "soft, loving, firm, sincere"),
    ("n08", "isteri", 1, "Bila dia jatuh sakit, aku yang jaga. Bila dia putus asa, aku yang pujuk.", "tender, heartfelt, slow"),
    ("n09", "isteri", 1, "Gelang kahwin aku... aku gadaikan. Supaya dia boleh mula berniaga.", "tender, heartfelt, slightly choked, slow"),
    ("s01", "suami", 0, "Abang janji. Bila kita senang nanti... abang takkan lupa semua ni.", "crying softly, sincere, deeply moved, slow"),
    ("n10", "isteri", 1, "Rezeki kami berubah. Daripada gerai kecil, jadi kedai. Daripada kedai, jadi syarikat.", "hopeful, grateful, bright, gentle"),
    ("n11", "isteri", 1, "Rumah kami makin besar. Tapi entah kenapa... aku makin sunyi.", "lonely, quiet, sad, slow"),
    ("s02", "suami", 0, "Abang dah makan.", "cold, distracted, flat, tired"),
    ("n12", "isteri", 1, "Pada baju yang aku gosok setiap hari... ada kesan gincu. Bukan milik aku.", "hurt, quiet, trembling, slow"),
    ("n13", "isteri", 1, "Pada ulang tahun perkahwinan kami, aku masak lauk kegemaran dia. Aku hantar sendiri ke pejabat... macam dulu-dulu.", "gentle, hopeful, nostalgic"),
    ("n14", "isteri", 1, "Dan di situ... aku nampak dia. Sedang memayungi perempuan lain.", "shocked, heartbroken, almost whispering, slow"),
    ("i03", "isteri", 0, "Masa abang susah, saya ada. Kenapa bila abang dah senang... saya dah tak ada tempat?", "crying, voice breaking, pleading, hurt"),
    ("s03", "suami", 0, "Maaf. Awak... dah tak sepadan dengan abang.", "cold, awkward, avoiding, low voice, slow"),
    ("n15", "isteri", 1, "Aku menangis bukan sebab hilang harta. Aku menangis, sebab orang yang aku payungi selama ini... biarkan aku kehujanan.", "crying softly, deeply heartbroken, trembling voice, slow"),
    ("a01", "anak", 0, "Ibu... jangan menangis. Biar adik payungkan ibu.", "soft, caring, innocent, sad"),
    ("n16", "isteri", 1, "Harta boleh dicari. Tapi orang yang setia waktu kita susah... mungkin takkan datang dua kali.", "calm, wise, bittersweet, slow"),
]

# Recording recipe used in the film: random seed and, where it differs from LINES, delivery ("style"), a longer sentence to
# speak ("say") and the second at which that recording is cut ("cut").
TAKES = {
    "n01": dict(seed=100), "n02": dict(seed=151), "n03": dict(seed=102), "n04": dict(seed=103), "n05": dict(seed=104),
    "n06": dict(seed=561, style="tender, soft, sad storytelling, slow"), "n07": dict(seed=156),
    "k01": dict(seed=107), "k02": dict(seed=108), "i01": dict(seed=109), "i02": dict(seed=110),
    "n08": dict(seed=161), "n09": dict(seed=162), "s01": dict(seed=113), "n10": dict(seed=164), "n11": dict(seed=165),
    "s02": dict(seed=501, style="flat, tired, low voice, distracted", say="Abang dah makan. Awak makanlah dulu.", cut=1.48),
    "n12": dict(seed=521, style="hurt, quiet, slow, sad storytelling"),
    "n13": dict(seed=531, style="gentle, hopeful, tender, slow"),
    "n14": dict(seed=511, style="heartbroken, quiet, slow, sad storytelling"),
    "i03": dict(seed=551, style="sad, pleading, voice breaking, hurt"), "s03": dict(seed=121),
    "n15": dict(seed=541, style="deeply sad, soft voice, holding back tears, slow"),
    "a01": dict(seed=123), "n16": dict(seed=124),
}

# Caption phrases: one string per caption, "/" = second row. Words must match LINES exactly.
CAPS = {
    "n01": ["Aku pernah tolak / seorang lelaki kaya...", "demi suami aku / yang miskin."],
    "n02": ["Tapi bila suami aku / dah kaya...", "aku pula / yang dia tolak."],
    "n03": ["Dulu, kami memang susah.", "Bila hujan, / rumah bocor.", "Payung pun... / ada satu saja."],
    "n04": ["Suami aku / buruh binaan.", "Keluar sebelum subuh,", "balik lewat malam."],
    "n05": ["Aku pula uruskan / semuanya di rumah.", "Masak, basuh, / jaga anak."],
    "n06": ["Kalau nasi tak cukup...", "aku senyum, / dan cakap,", "saya dah makan."],
    "n07": ["Satu hari,", "seorang lelaki kaya / datang mencari aku."],
    "k01": ["Tinggalkan / suami awak.", "Rumah besar, / kereta, emas...", "semuanya / untuk awak."],
    "k02": ["Dengan saya...", "awak takkan / basah lagi."],
    "i01": ["Suami saya / memang miskin.", "Tapi dia tak pernah / buat saya rasa miskin."],
    "i02": ["Biarlah saya basah...", "asalkan / bersama dia."],
    "n08": ["Bila dia jatuh sakit,", "aku yang jaga.", "Bila dia putus asa,", "aku yang pujuk."],
    "n09": ["Gelang kahwin aku...", "aku gadaikan.", "Supaya dia boleh / mula berniaga."],
    "s01": ["Abang janji.", "Bila kita / senang nanti...", "abang takkan / lupa semua ni."],
    "n10": ["Rezeki kami berubah.", "Daripada gerai kecil,", "jadi kedai.", "Daripada kedai,", "jadi syarikat."],
    "n11": ["Rumah kami / makin besar.", "Tapi entah kenapa...", "aku makin sunyi."],
    "s02": ["Abang dah makan."],
    "n12": ["Pada baju yang aku / gosok setiap hari...", "ada kesan gincu.", "Bukan milik aku."],
    "n13": ["Pada ulang tahun / perkahwinan kami,", "aku masak lauk / kegemaran dia.", "Aku hantar sendiri / ke pejabat...", "macam dulu-dulu."],
    "n14": ["Dan di situ...", "aku nampak dia.", "Sedang memayungi / perempuan lain."],
    "i03": ["Masa abang susah,", "saya ada.", "Kenapa bila / abang dah senang...", "saya dah / tak ada tempat?"],
    "s03": ["Maaf.", "Awak... dah tak / sepadan dengan abang."],
    "n15": ["Aku menangis bukan / sebab hilang harta.", "Aku menangis,", "sebab orang yang aku / payungi selama ini...", "biarkan aku / kehujanan."],
    "a01": ["Ibu... / jangan menangis.", "Biar adik / payungkan ibu."],
    "n16": ["Harta boleh dicari.", "Tapi orang yang setia / waktu kita susah...", "mungkin takkan / datang dua kali."],
}

# Shot list. Name of the function in shots.py, voice line, silence before / after the line, transition in (kind, seconds).
PLAN = [
    ("hook_a", "n01", .18, .05, ("cut", 0)),
    ("hook_b", "n02", .10, .75, ("cut", 0)),
    ("title", None, 0, 2.55, ("cut", 0)),
    ("leak", "n03", .55, .55, ("fade", .45)),
    ("work", "n04", .20, .55, ("cut", 0)),
    ("chores", "n05", .30, .45, ("fade", .30)),
    ("dinner", "n06", .45, 1.05, ("fade", .35)),
    ("arrive", "n07", .55, .45, ("fade", .35)),
    ("offer", "k01", .30, .30, ("cut", 0)),
    ("offer2", "k02", .55, .35, ("cut", 0)),
    ("reply", "i01", .45, .55, ("cut", 0)),
    ("walkaway", "i02", .25, 1.15, ("fade", .35)),
    ("care", "n08", .40, .55, ("fade", .45)),
    ("pawn_give", "n09", .40, .60, ("fade", .40)),
    ("promise", "s01", .35, 1.25, ("fade", .30)),
    ("rise", "n10", .30, .60, ("white", .45)),
    ("lonely", "n11", .40, .70, ("fade", .45)),
    ("passby", "s02", 1.35, 1.75, ("fade", .35)),
    ("ironing", "n12", .40, 1.10, ("fade", .35)),
    ("anniversary", "n13", .40, .45, ("fade", .40)),
    ("reveal", "n14", .35, .45, ("cut", 0)),
    ("impact", None, 0, 3.05, ("cut", 0)),
    ("confront", "i03", .45, .45, ("cut", 0)),
    ("reject", "s03", .45, 1.75, ("cut", 0)),
    ("breakdown", "n15", .55, .65, ("fade", .50)),
    ("child", "a01", 1.10, 1.70, ("cut", 0)),
    ("ending", "n16", .45, .55, ("black", .60)),
    ("endcard", None, 0, 4.1, ("cut", 0)),
]

# Where a voice stands in the scene: (left -1 .. right 1, room, share of room). Lines not named here are close narration.
PLACE = {
    "k01": (.18, "open", .07), "k02": (.16, "open", .07), "i01": (-.05, "open", .06), "i02": (-.10, "open", .08), "s01": (.10, "open", .07), "s02": (.05, "hall", .20),
    "i03": (-.14, "open", .12), "s03": (.12, "open", .11), "a01": (.10, "open", .09)}

# Moments the frame-by-frame audit points at; looked at one by one and kept as in the released film.
LOOKED_AT = {
    "hook_a": "she turns and pushes the offer away within a tenth of a second (3.3 s)",
    "hook_b": "the other woman's arm swings while she walks in fast",
    "leak": "first caption fades in over the toddler for a few frames",
    "chores": "the toddler skips in from the side",
    "dinner": "the child sways in her cradle",
    "arrive": "he rises out of the car, his feet are behind it",
    "promise": "both slide a few pixels into the embrace; hug() of the engine now takes steps",
    "child": "she comes running",
    "walkaway": "the folded umbrella is suddenly in her hand (61.7 s); in new films lift it with Actor.hands",
    "rise": "stall changes into a shop behind a puff of smoke",
    "reject": "the couple starts walking from one frame to the next (137.0 s); in new films use Actor.walk",
}

# For the archive and the upload (studio script)
ABOUT = dict(
    plot="Seorang isteri menolak pujukan lelaki kaya kerana setia kepada suaminya yang miskin. Dia menjaga rumah, anak dan suami, malah menggadai "
         "gelang kahwin supaya suami boleh berniaga. Bila rezeki berubah, suaminya memayungi perempuan lain. Akhirnya anak kecil mereka yang memayungi ibunya.",
    people="Isteri, suami, lelaki kaya, perempuan elegan, anak perempuan", thing="Payung",
    end="Hargai dia yang ada waktu kita susah. Siapa yang pernah payungkan anda?",
    captions=["Dulu satu payung untuk tiga orang. Sekarang dia payungkan orang lain. Setia waktu susah atau setia waktu senang, yang mana lebih susah?",
              "Dia tolak lelaki kaya demi suaminya yang miskin. Bila suaminya kaya, dia pula yang ditolak. Kalau anda di tempat dia, apa yang anda buat?",
              "“Biar adik payungkan ibu.” Siapa yang payungkan anda waktu anda paling susah?"])
