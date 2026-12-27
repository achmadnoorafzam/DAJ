"""What is heard besides voice and music. The desk is explained in engine/audio/foley.py, all sounds are in engine/audio/sfx.py."""
import sfx as fx


def effects(F):
    b, d, V = F.b, F.d, F.V                                # start and length of every shot; V[shot].w(line, word) = time inside it
    bed, hit = F.bed, F.hit
    bed("roof", 0, b["title"], -25, .1, .4, seed=1)        # rain on the tin roof, far away
    for k in range(2):
        hit(fx.buzz(.30), .55 + .75 * k, -20, .35)         # his phone hums
    hit(fx.click(1), V["call"].w("n01", "Dan") + 1.0, -18, .3)
    hit(fx.cloth(2), b["mother"] + V["mother"].e("m01") + .1, -28)
    bed("crickets", b["title"], b["silent"] + .3, -31, .3, .4, seed=2)
    for k in range(int(d["silent"])):
        hit(fx.tick(k % 2 == 0, k), b["silent"] + .4 + k, -23, .1, "hall", .7)
    F.footsteps("silent", -21, hard=.6, rev="hall")
    hit(fx.engine(2.8, 2.0, 1), b["drive"], -15)
    bed("crickets", b["drive"], b["morning"] + .3, -31, .5, .4, seed=3)
    F.footsteps("asleep", -23, hard=.5)
    hit(fx.heartbeat(1), b["asleep"] + 1.9, -15)
    F.footsteps("sorry", -25, hard=.5)
    hit(fx.cloth(5), b["embrace"] + .1, -23)
    bed("birds", b["morning"], F.tl.total - .3, -28, .6, .8, seed=4, n=14)
    bed("wind", b["morning"], F.tl.total, -34, .4, .8, seed=5)
