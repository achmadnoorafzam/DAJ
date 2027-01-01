"""TITLE_HERE. (Example story: an old mother phones every night, her son is always busy. Replace all of it with your own.)"""
from voices import BANK

TITLE = "TITLE_HERE"
PAUSE = 19                                                 # keep: silences shorter than .19 s belong to the word ("ba-kar", slowly "te-pat")
VOICES = {k: BANK[k] for k in ("lelaki", "ibu")}           # permanent voices, see engine/voices.py

# keep: for a line that  studio voice  reports as SOUNDS INDONESIAN, write its delivery as  MY + "quiet, very slow"  (only there: it makes people speak faster)
MY = "Malaysian speaker from Kuala Lumpur, Malaysian Malay accent, "

LINES = [  # id, speaker, narrator?, text, delivery (English, 3-6 words)
    ("n01", "lelaki", 1, "Setiap malam, mak telefon aku. Dan setiap malam... aku cakap aku sibuk.", "quiet, regretful, intimate storytelling, slow"),
    ("m01", "ibu", 0, "Tak apalah, nak... Mak cuma nak dengar suara kamu.", "very slow, gentle, tired, loving"),
    ("n02", "lelaki", 1, "Satu malam... telefon aku tak berbunyi langsung.", "uneasy, quiet, slow"),
    ("n03", "lelaki", 1, "Malam tu juga, aku balik kampung.", "worried, breathless, quiet"),
    ("n04", "lelaki", 1, "Mak tertidur di pangkin... sambil peluk telefon.", "heartbroken, soft, almost whispering, slow"),
    ("s01", "lelaki", 0, "Mak... saya dah balik. Maafkan saya.", "holding back tears, low voice, sincere, slow"),
    ("m02", "ibu", 0, "Mak tahu... kamu mesti balik.", "tender, relieved, close to tears, slow"),
    ("n05", "lelaki", 1, "Mak kita tak perlukan duit kita. Dia cuma perlukan kita.", "calm, wise, warm, slow"),
]

# Optional: steer the recording of single lines, e.g.  "s02": dict(say="Abang dah makan. Awak makanlah dulu.", style="flat, tired")
TAKES = {}

# Optional: captions made by hand ("/" = second row, words exactly as in LINES). Lines not listed are split automatically.
CAPS = {
    "n01": ["Setiap malam, / mak telefon aku.", "Dan setiap malam...", "aku cakap / aku sibuk."],
    "n04": ["Mak tertidur / di pangkin...", "sambil peluk telefon."],
}

# Shot list: function in shots.py, voice line (or None), silence before / after the line, transition in: cut, fade, white, black
PLAN = [
    ("call", "n01", .20, .35, ("cut", 0)),
    ("mother", "m01", .25, .75, ("cut", 0)),
    ("title", None, 0, 2.7, ("cut", 0)),
    ("silent", "n02", .60, .70, ("fade", .40)),
    ("drive", "n03", .35, .60, ("fade", .35)),
    ("asleep", "n04", .70, .80, ("fade", .40)),
    ("sorry", "s01", .55, 1.10, ("cut", 0)),
    ("embrace", "m02", .35, 1.20, ("cut", 0)),
    ("morning", "n05", .60, .60, ("white", .50)),
    ("endcard", None, 0, 4.0, ("cut", 0)),
]

# Where a voice stands: (left -1 .. right 1, room / open / hall, share of the room). Not listed = close narration.
PLACE = {"m01": (-.10, "room", .12), "s01": (.10, "open", .08), "m02": (-.08, "open", .08)}

# Shots the audit points at that you have looked at and want to keep: "shot": "why"
LOOKED_AT = {}

# For the archive and the upload (studio script): what it is about and three captions with a question people like to answer
ABOUT = dict(
    plot="Setiap malam mak menelefon, dan setiap malam anaknya kata dia sibuk. Satu malam telefon tidak berbunyi langsung. Dia bergegas balik kampung dan "
         "mendapati maknya tertidur di pangkin sambil memeluk telefon.",
    people="Mak, lelaki muda", thing="Telefon", end="Telefon mak anda malam ini. Siapa yang masih ada mak?",
    captions=["Setiap malam mak telefon. Setiap malam aku cakap aku sibuk. Bila kali terakhir anda telefon mak?",
              "Mak tak perlukan duit kita. Dia cuma nak dengar suara kita. Apa ayat mak yang anda paling rindu?",
              "Telefon mak anda malam ini. Lepas tu, ceritakan di sini apa yang mak cakap."],
    who={"lelaki": "Anak lelaki"})                         # only if somebody should be called differently from voices.NAMES
