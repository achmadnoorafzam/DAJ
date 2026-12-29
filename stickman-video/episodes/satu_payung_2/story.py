"""Satu Payung, second telling: both of them are tested. She is poor, lonely and in debt to a kind rich man, and she holds out; he has
everything, and he does not. The umbrella he once mended with his own hands is what holds her back."""
from voices import BANK

TITLE = "Satu Payung"
VOICES = {k: BANK[k] for k in ("isteri", "kaya", "suami", "perempuan", "anak")}

LINES = [  # id, speaker, narrator?, text, delivery
    ("n01", "isteri", 1, "Aku pernah hampir curang... masa suami aku tak ada apa-apa.", "quiet, confessing a secret, intimate storytelling, slow"),
    ("n02", "isteri", 1, "Aku berjaya tahan diri. Tapi bila suami aku dah kaya... dia pula yang gagal.", "bitter sadness, holding back tears, slow"),
    ("n03", "isteri", 1, "Dulu, payung koyak pun... suami aku jahit sendiri.", "gentle, nostalgic, warm storytelling"),
    ("n04", "isteri", 1, "Bila hujan, dia payungkan kami. Dia sendiri... habis basah.", "gentle, proud, tender, loving"),
    ("n05", "isteri", 1, "Satu malam, anak kami sakit teruk. Kami kejarkan dia ke hospital.", "worried, urgent, tense storytelling"),
    ("n06", "isteri", 1, "Kos rawatannya beribu ringgit. Suami aku kerja siang malam... tetap tak mampu.", "worried, heavy-hearted, quiet storytelling"),
    ("n07", "isteri", 1, "Senyap-senyap... seorang lelaki kaya bayarkan kos rawatan anak aku.", "hushed, secretive, soft storytelling"),
    ("n08", "isteri", 1, "Aku terkejut. Bil tu... dah pun dibayar.", "stunned, surprised, disbelief, soft"),
    ("n19", "isteri", 1, "Aku terhutang budi. Dan sejak hari tu... dia terus beri harapan.", "soft, grateful, slightly uneasy storytelling"),
    ("k01", "kaya", 0, "Awak ni lain. Sabar, ikhlas... penat pun, masih senyum.", "warm, sincere, gentle admiration, slow"),
    ("k02", "kaya", 0, "Kalaulah saya yang jumpa awak dulu... awak takkan susah macam ni.", "soft, wistful, low voice, tender, sincere, slow"),
    ("n09", "isteri", 1, "Dah lama tak ada orang puji aku. Dan malam tu... hati aku goyah.", "vulnerable, ashamed, almost whispering, slow"),
    ("n10", "isteri", 1, "Tapi di tangan aku... ada payung yang suami aku jahit sendiri.", "tender, realising, deeply moved, slow"),
    ("i01", "isteri", 0, "Budi awak, saya akan balas. Tapi... bukan dengan hati saya.", "firm, dignified, sincere, soft"),
    ("n11", "isteri", 1, "Suami aku tunggu dalam hujan. Nasib baik... aku balik.", "relieved, close to tears, tender, slow"),
    ("n12", "isteri", 1, "Aku gadaikan gelang kahwin. Duit lelaki tu aku pulangkan. Selebihnya... modal suami aku berniaga.", "tender, determined, heartfelt storytelling"),
    ("s01", "suami", 0, "Abang janji. Bila kita senang nanti... abang takkan lupa semua ni.", "crying softly, sincere, deeply moved, slow"),
    ("n13", "isteri", 1, "Rezeki kami berubah. Daripada gerai kecil... jadi syarikat.", "hopeful, grateful, bright, gentle"),
    ("s02", "suami", 0, "Buang sajalah payung buruk tu. Malu orang tengok.", "cold, impatient, flat, low voice"),
    ("w01", "perempuan", 0, "Abang ni lain. Dah berjaya pun... masih merendah diri.", "sweet, flirtatious, admiring, soft, slow"),
    ("n15", "isteri", 1, "Aku tanggalkan gelang... demi dia. Dia tanggalkan cincin... demi orang lain.", "hurt, quiet, bitter, slow"),
    ("n16", "isteri", 1, "Pada ulang tahun perkahwinan kami... aku nampak dia. Sedang memayungi perempuan lain.", "heartbroken, quiet, slow, sad storytelling"),
    ("s03", "suami", 0, "Abang dah cuba tahan diri. Tapi... abang tak kuat.", "ashamed, avoiding, low voice, slow"),
    ("i02", "isteri", 0, "Saya pun pernah diuji, bang. Masa kita tak ada apa-apa... saya tetap pilih abang.", "sad, voice breaking, quiet dignity, hurt, slow"),
    ("n17", "isteri", 1, "Orang yang aku payungi selama ini... biarkan aku kehujanan.", "deeply sad, soft voice, holding back tears, slow"),
    ("a01", "anak", 0, "Ibu... jangan menangis. Biar adik payungkan ibu.", "soft, caring, innocent, sad"),
    ("n18", "isteri", 1, "Isteri diuji, masa suami tak ada apa-apa. Suami diuji... masa dia ada segalanya.", "calm, wise, bittersweet, slow"),
]

# s01 and a01 are recordings of the first telling, spoken after another reference file. Recorded anew, `voice` chooses a good reading for them.
TAKES = {}

# Caption phrases: one string per caption, "/" = second row. Words must match LINES exactly.
CAPS = {
    "n01": ["Aku pernah / hampir curang...", "masa suami aku / tak ada apa-apa."],
    "n02": ["Aku berjaya / tahan diri.", "Tapi bila suami aku / dah kaya...", "dia pula / yang gagal."],
    "n03": ["Dulu,", "payung koyak pun...", "suami aku / jahit sendiri."],
    "n04": ["Bila hujan,", "dia payungkan kami.", "Dia sendiri... / habis basah."],
    "n05": ["Satu malam, / anak kami sakit teruk.", "Kami kejarkan dia / ke hospital."],
    "n06": ["Kos rawatannya / beribu ringgit.", "Suami aku kerja / siang malam...", "tetap tak mampu."],
    "n07": ["Senyap-senyap...", "seorang lelaki kaya", "bayarkan kos rawatan / anak aku."],
    "n08": ["Aku terkejut.", "Bil tu...", "dah pun dibayar."],
    "n19": ["Aku terhutang budi.", "Dan sejak hari tu...", "dia terus / beri harapan."],
    "k01": ["Awak ni lain.", "Sabar, ikhlas...", "penat pun, / masih senyum."],
    "k02": ["Kalaulah saya / yang jumpa awak dulu...", "awak takkan susah / macam ni."],
    "n09": ["Dah lama tak ada / orang puji aku.", "Dan malam tu...", "hati aku goyah."],
    "n10": ["Tapi di tangan aku...", "ada payung", "yang suami aku / jahit sendiri."],
    "i01": ["Budi awak, / saya akan balas.", "Tapi...", "bukan dengan / hati saya."],
    "n11": ["Suami aku tunggu / dalam hujan.", "Nasib baik... / aku balik."],
    "n12": ["Aku gadaikan / gelang kahwin.", "Duit lelaki tu / aku pulangkan.", "Selebihnya...", "modal suami aku / berniaga."],
    "s01": ["Abang janji.", "Bila kita / senang nanti...", "abang takkan / lupa semua ni."],
    "n13": ["Rezeki kami berubah.", "Daripada gerai kecil...", "jadi syarikat."],
    "s02": ["Buang sajalah / payung buruk tu.", "Malu orang tengok."],
    "w01": ["Abang ni lain.", "Dah berjaya pun...", "masih merendah diri."],
    "n15": ["Aku tanggalkan / gelang...", "demi dia.", "Dia tanggalkan / cincin...", "demi orang lain."],
    "n16": ["Pada ulang tahun / perkahwinan kami...", "aku nampak dia.", "Sedang memayungi / perempuan lain."],
    "s03": ["Abang dah cuba / tahan diri.", "Tapi... / abang tak kuat."],
    "i02": ["Saya pun pernah / diuji, bang.", "Masa kita / tak ada apa-apa...", "saya tetap / pilih abang."],
    "n17": ["Orang yang aku / payungi selama ini...", "biarkan aku / kehujanan."],
    "a01": ["Ibu... / jangan menangis.", "Biar adik / payungkan ibu."],
    "n18": ["Isteri diuji,", "masa suami / tak ada apa-apa.", "Suami diuji...", "masa dia / ada segalanya."],
}

# Shot list. Name of the function in shots.py, voice line, silence before / after the line, transition in (kind, seconds).
PLAN = [
    ("hook_a", "n01", .18, .05, ("cut", 0)),
    ("hook_b", "n02", .10, .50, ("cut", 0)),
    ("title", None, 0, 2.10, ("cut", 0)),
    ("mend", "n03", .45, .40, ("fade", .45)),
    ("share", "n04", .25, .45, ("fade", .30)),
    ("rush", "n05", .30, .35, ("fade", .35)),
    ("cost", "n06", .25, .40, ("cut", 0)),
    ("secret", "n07", .45, .60, ("fade", .40)),
    ("paid", "n08", .30, .45, ("fade", .30)),
    ("hope", "n19", .20, .35, ("cut", 0)),
    ("praise", "k01", .30, .30, ("cut", 0)),
    ("wish", "k02", .45, .35, ("cut", 0)),
    ("waver", "n09", .35, .50, ("cut", 0)),
    ("stitches", "n10", .30, .45, ("cut", 0)),
    ("refuse", "i01", .35, .70, ("cut", 0)),
    ("found", "n11", .50, .75, ("fade", .35)),
    ("pawn_give", "n12", .30, .40, ("fade", .40)),
    ("promise", "s01", .35, .95, ("fade", .30)),
    ("rise", "n13", .30, .50, ("white", .45)),
    ("throwaway", "s02", .50, .75, ("fade", .40)),
    ("flatter", "w01", .95, .45, ("fade", .40)),
    ("rings", "n15", .30, .60, ("cut", 0)),
    ("reveal", "n16", .55, .45, ("fade", .40)),
    ("impact", None, 0, 2.60, ("cut", 0)),
    ("confess", "s03", .45, .45, ("cut", 0)),
    ("answer", "i02", .30, 2.00, ("cut", 0)),
    ("breakdown", "n17", .50, .55, ("fade", .50)),
    ("child", "a01", .75, 1.15, ("cut", 0)),
    ("ending", "n18", .45, .50, ("black", .60)),
    ("endcard", None, 0, 4.90, ("cut", 0)),
]
PLACE = {
    "k01": (.18, "open", .07), "k02": (.18, "open", .07), "i01": (-.08, "open", .06), "s01": (.10, "open", .07), "s02": (.08, "hall", .20),
    "w01": (.14, "open", .11), "s03": (.06, "open", .11), "i02": (-.05, "open", .11), "a01": (.10, "open", .09)}
LOOKED_AT = {                                             # findings of the audit that are meant to be so
    "rush": "the sick child is carried: her feet hang in the air while her father runs",
}
ABOUT = dict(
    plot="Anak sepasang suami isteri yang hidup susah masuk hospital dan kos rawatannya beribu ringgit. Seorang lelaki kaya bayarkan semuanya senyap-senyap. "
         "Isteri terhutang budi, dipuji, diberi harapan dan hampir goyah, tetapi payung yang dijahit sendiri oleh suaminya menahan dia. Bila suaminya pula senang "
         "dan diuji dengan pujian yang sama, suaminya gagal menahan diri. Akhirnya anak kecil mereka yang memayungi ibunya.",
    people="Isteri, suami, lelaki kaya, perempuan elegan, anak perempuan", thing="Payung koyak yang dijahit",
    end="Hargai dia yang setia waktu kita susah. Ujian mana lebih berat: susah atau senang?",
    captions=["Dia hampir curang masa suaminya tak ada apa-apa, tapi dia tahan diri. Suaminya pula diuji masa dia ada segalanya. Pada anda, ujian mana lebih berat: "
              "masa susah atau masa senang?",
              "“Budi awak, saya akan balas. Tapi bukan dengan hati saya.” Kalau anda di tempat dia, apa jawapan anda?",
              "Dulu payung koyak pun dia jahit sendiri. Bila dah senang, isteri pula dibiarkan kehujanan. Siapa yang payungkan anda waktu anda paling susah?"])
