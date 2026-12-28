"""The sound-effects desk used by an episode's sound.py:  def effects(F): F.bed(...), F.hit(...), F.footsteps(...)

Beds are long background sounds, hits are single sounds. Levels are in dB: beds -13 (rain in the foreground) to -40 (crickets),
hits -8 (thunder on the climax) to -35 (spoon). Pan runs from -1 (left) to 1 (right)."""
import math
import numpy as np
import sfx as fx
from sfx import SR, pan, put, verb


def db(g):
    """Decibels to factor."""
    return 10 ** (g / 20)


class Board:
    """The sound desk of one film."""
    def __init__(self, tl):
        self.tl = tl
        self.n = int(round(tl.total * SR))
        self.amb, self.one = np.zeros((self.n, 2)), np.zeros((self.n, 2))
        self.b = {s.name: s.t0 for s in tl.shots}                         # start and length of every shot, by name
        self.d = {s.name: s.d for s in tl.shots}
        self.V = {s.name: tl.view(s) for s in tl.shots}                   # word times relative to the shot: V["porch"].w("n01", "hujan")
        self.IR = dict(open=fx.room(1.1, 3000, .02, 3), hall=fx.room(2.6, 5200, .025, 4), room=fx.room(.45, 6000, .006, 5))

    def bed(self, kind, t0, t1, g, fin=.4, fout=.4, **k):
        """Background from t0 to t1: rain, patter (on an umbrella), roof (rain on tin), wind, city, crickets, birds, sizzle."""
        x = getattr(fx, kind)(t1 - t0, **k)
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        put(self.amb, fx.fade(x, min(fin, (t1 - t0) / 2), min(fout, (t1 - t0) / 2)), t0, db(g))

    def hit(self, x, t, g, p=0.0, rev=None, wet=.2):
        """One sound at time t; x is made by a function of sfx.py. rev puts it in a space: open, hall or room."""
        if x.ndim == 1:
            x = pan(x, p)
        put(self.one, verb(x, self.IR[rev], wet) if rev else x, t, db(g))

    def heels(self, shot, t0, t1, step, speed, g, p0, p1, rev="open", seed=0):
        """Evenly spaced heels while somebody crosses the picture from pan p0 to p1."""
        q, i = t0, 0
        while q < t1:
            self.hit(fx.steps(.1, 9, seed + i, 1.0), self.b[shot] + q, g, p0 + (p1 - p0) * (q - t0) / max(.01, t1 - t0), rev, .25)
            q += step / speed
            i += 1

    def footsteps(self, shot, g=-23, hard=.3, wet=0.0, rev="open", only=None):
        """Steps of every Actor who walks in this shot, heard exactly when a foot lands and from where the character stands.
        hard: .1 barefoot, .3 sandals, .6 shoes, 1 heels. only=("wife",) picks characters."""
        import acting
        import skia
        import shots
        sh = self.tl.byname[shot]
        c = skia.Surface(54, 96).getCanvas()
        done = set()
        for i in range(9):                                               # characters may come and go during the shot
            acting.STAGE, t = [], sh.d * (i + .5) / 9
            c.save()
            c.scale(.05, .05)
            getattr(shots, shot)(c, t, sh.d, self.V[shot])
            c.restore()
            for a in acting.STAGE:
                key = (a.look, tuple(tuple(round(v, 2) for v in w[:4]) for w in a._walks))   # when and where, not the plan object: it is new in every picture
                if key in done or (only and a.look not in only):
                    continue
                done.add(key)
                for k, (q, x) in enumerate(a.footfalls()):
                    if 0 <= q < sh.d:
                        sx = a.m.mapXY(x, a.y).x() / 54
                        self.hit(fx.steps(.1, 9, a.seed * 17 + k, hard, wet), sh.t0 + q, g - (0 if k % 2 else 1), max(-.8, min(.8, 1.5 * (sx - .5))), rev, .2)
        acting.STAGE = None
        return len(done)


def every(t0, t1, step):
    """Times t0, t0 + step ... before t1 (clock ticks, hammer blows)."""
    return [t0 + i * step for i in range(max(0, math.ceil((t1 - t0) / step)))]
