"""The whole film "Satu Payung", part 2: film 2 of the series without its hook, title, "before this" and closing card."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bahagian import KL_ANAK, KL_LELAKI, lembut, muat, sebutan, tinggal  # noqa: E402

muat("b2", "story", globals())
lembut(globals(), air=.35, teduh=.40)                                    # he sits down, she gets up from her mother's arms: later that evening
tinggal(globals(), ("janji", "sorok", "title", "dulu", "adik", "endcard"), ("black", .95))
sebutan(globals(),
        b07=dict(style=KL_LELAKI + "cold, menacing, low voice, slow"),                                                               # .45 in the film
        a05=dict(style=KL_ANAK + "whispering, close to tears, small voice, very slow", sounds={"kita": "kite"}))                     # .02
