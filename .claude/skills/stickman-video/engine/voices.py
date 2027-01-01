"""The permanent voice cast. Every voice is invented from a written description (nobody's real voice is copied).

design + seed + text make a short sample once; that sample is then the reference for every line the character speaks, so a
character sounds the same in every film. Samples live in voice_samples/<name>.flac; when one is missing it is recorded
again from its recipe, which gives the same voice.

tint / hot: caption colour, and colour of the word being spoken.  over: how many dB the voice stands above music and noise."""

BANK = {
    "isteri": dict(seed=18, tint="#ffffff", hot="#ffd83d", over=13.0,
                   design="A warm emotional Malay woman narrator in her thirties, soft natural voice, sorrowful and heartfelt, telling her own sad story slowly",
                   text="Aku pernah tolak seorang lelaki kaya, demi suami aku yang miskin. Tapi bila suami aku dah kaya, aku pula yang dia tolak."),
    "kaya": dict(seed=21, tint="#ffe08a", hot="#ffb21a", over=12.5,
                 design="A wealthy arrogant middle-aged Malaysian man, deep smooth confident baritone voice, persuasive and slow",
                 text="Tinggalkan suami awak. Ikut saya. Rumah besar, kereta, emas, semuanya untuk awak."),
    "suami": dict(seed=32, tint="#bfe0ff", hot="#5fb8ff", over=12.5,
                  design="A humble Malay man in his mid thirties, sincere, emotional, voice cracking softly with tears, slow",
                  text="Abang janji. Bila kita senang nanti, abang takkan lupa semua ni."),
    "anak": dict(seed=44, tint="#ffd3e0", hot="#ff7fab", over=12.5,
                 design="Very young girl child, 5 years old kid, tiny cute high-pitched voice, gentle",
                 text="Ibu, jangan menangis. Biar adik payungkan ibu."),
    "ibu": dict(seed=1, tint="#e9dcff", hot="#b98fff", over=12.5,
                design="An elderly Malay grandmother in her late sixties, gentle warm frail voice, slightly raspy, loving, slow",
                text="Mak tak minta duit. Mak tak minta apa-apa. Mak cuma nak tengok muka kamu, sebelum mata mak tertutup."),
    "bapa": dict(seed=3, tint="#dcf2d2", hot="#86d46a", over=12.5,
                 design="An elderly Malay man in his late sixties, deep weathered gentle voice, slightly hoarse, wise and slow",
                 text="Ayah dah tua, nak. Ayah tak perlukan rumah besar. Ayah cuma nak kamu balik sekali-sekala."),
    "lelaki": dict(seed=1, tint="#ffffff", hot="#ffd83d", over=13.0,
                   design="A warm emotional Malay man narrator in his thirties, soft natural voice, regretful and heartfelt, telling his own story slowly",
                   text="Aku ingat duit boleh beli semuanya. Rupanya, masa dengan mak... tak boleh dibeli semula."),
    "budak": dict(seed=10, tint="#ffe0c4", hot="#ff9d52", over=12.5,
                  design="A young boy, 8 years old kid, clear sweet high-pitched voice, sincere",
                  text="Ayah, bila ayah nak balik? Adik dah lama tunggu dekat depan pintu."),
    "perempuan": dict(seed=2, tint="#c9f5ef", hot="#3fd9c3", over=12.5,
                      design="A confident elegant Malay woman in her late twenties, bright smooth clear voice, slightly cold",
                      text="Awak tak layak berdiri di sini. Tengoklah diri awak dulu, sebelum bercakap dengan saya."),
    "bos": dict(seed=1, tint="#ffd9d2", hot="#ff6b5e", over=12.5,
                design="A Malaysian man in his late forties, very deep husky bass voice, rough and gravelly, calm, charming, confident, slow",
                text="Kuih awak sedap. Tapi senyuman awak, lagi manis. Setiap pagi saya datang ke sini, bukan sebab kuih. Saya datang sebab awak."),
    "doktor": dict(seed=2, tint="#e2f5ff", hot="#8fd8e8", over=12.5,
                   design="A calm Malay doctor in his forties, clear warm medium voice, professional, gentle, slow",
                   text="Keadaan dia stabil sekarang. Kami akan pantau malam ni. Puan jangan risau, rehatlah dulu."),
}
DEFAULT = dict(tint="#ffffff", hot="#ffd83d", over=12.5)
NAMES = dict(isteri="Isteri", suami="Suami", lelaki="Lelaki", kaya="Lelaki kaya", perempuan="Perempuan", ibu="Mak", bapa="Ayah", anak="Anak", budak="Budak", bos="Suami baru", doktor="Doktor")
