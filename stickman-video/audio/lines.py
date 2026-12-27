"""Story script: every spoken line, who says it and how. Shared by the TTS, subtitle and timeline code."""

VOICES = {  # invented voices: each is described in words, sampled once ("ref"), and that sample keeps the character consistent
    "isteri": dict(ref="design/isteri.wav", seed=18,
                   design="A warm emotional Malay woman narrator in her thirties, soft natural voice, sorrowful and heartfelt, telling her own sad story slowly",
                   text="Aku pernah tolak seorang lelaki kaya, demi suami aku yang miskin. Tapi bila suami aku dah kaya, aku pula yang dia tolak."),
    "kaya": dict(ref="design/kaya.wav", seed=21,
                 design="A wealthy arrogant middle-aged Malaysian man, deep smooth confident baritone voice, persuasive and slow",
                 text="Tinggalkan suami awak. Ikut saya. Rumah besar, kereta, emas, semuanya untuk awak."),
    "suami": dict(ref="design/suami.wav", seed=32,
                  design="A humble Malay man in his mid thirties, sincere, emotional, voice cracking softly with tears, slow",
                  text="Abang janji. Bila kita senang nanti, abang takkan lupa semua ni."),
    "anak": dict(ref="design/anak.wav", seed=44,
                 design="Very young girl child, 5 years old kid, tiny cute high-pitched voice, gentle",
                 text="Ibu, jangan menangis. Biar adik payungkan ibu."),
}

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
for _l in LINES:                       # guard against typos when a line is edited
    assert " ".join(CAPS[_l[0]]).replace("/ ", "").split() == _l[3].split(), _l[0]
assert set(TAKES) == {_l[0] for _l in LINES}
