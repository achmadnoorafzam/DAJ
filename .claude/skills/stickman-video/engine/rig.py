"""Stickman rig.

Every figure is built from the same fixed-length bones (torso, 2 upper arms, 2 forearms, 2 thighs, 2 shins) and
two-bone IK, so limbs can never stretch, vanish or multiply: always one head, two arms, two legs, two hands, two feet.
"""
import math
import skia
from gfx import *

# bone lengths in px at scale 1
R, NECK, TORSO, UARM, FARM, THIGH, SHIN = 56, 12, 132, 64, 62, 84, 86
LEG = THIGH + SHIN
LIMB, OUT = 12.5, 5.2
SKIN = "#fff7ec"
TRACE = None                             # check.py puts a list here to listen to every person and hand that is drawn

# size: drawing scale of the character (keeps heights the same in every film), seed: own rhythm of blinking and breathing
LOOKS = {
    "wife": dict(size=1.10, seed=1, hair="tudung", tudung="#f2a3ae", top="dress", col="#7f5c8c", col2="#a884b4", dots="#f6d7dd", shoe="#6b4636"),
    "wife_apron": dict(size=1.10, seed=1, hair="tudung", tudung="#f2a3ae", top="dress", col="#7f5c8c", col2="#a884b4", dots="#f6d7dd",
                       shoe="#6b4636", apron="#fdf3df"),
    "hub_site": dict(size=1.18, seed=2, hair="short", top="tee", col="#ece6d6", vest="#ff8a2a", pants="#4f6076", helmet="#ffc92e",
                     shoe="#5a4030", roll=False),
    "hub_home": dict(size=1.18, seed=2, hair="short", top="tee", col="#6fa58c", pants="#8a6a4d", roll=True, shoe="#4a3a30"),
    "hub_tired": dict(size=1.18, seed=2, hair="short", top="tee", col="#ece6d6", vest="#ff8a2a", pants="#4f6076", shoe="#5a4030", roll=False),
    "hub_shop": dict(size=1.18, seed=2, hair="short", top="tee", col="#4a86c5", pants="#3a4254", roll=False, shoe="#2b2b33", collar="#ffffff"),
    "hub_rich": dict(size=1.18, seed=2, hair="short", top="suit", col="#2c3654", tie="#d8aa3c", shirt="#ffffff", pants="#2c3654", shoe="#17161d"),
    "tycoon": dict(size=1.20, seed=5, hair="slick", top="suit", col="#1f1d27", tie="#d8aa3c", shirt="#ffffff", pants="#1f1d27", shoe="#0f0e13",
                   glasses=True, moust=True),
    "woman": dict(size=1.13, seed=4, hair="long", top="gown", col="#0f8f72", col2="#0b6d58", shoe="#0b6d58", haircol="#3a2024", lips="#d8203f",
                  earring="#ffd766"),
    "girl": dict(size=0.50, seed=3, hair="pig", top="dress", col="#f7c948", col2="#ffe08a", shoe="#c7584a", haircol="#2f2523", ribbon="#ff6f61",
                 headk=1.22, short=True),
    "girl_school": dict(size=0.74, seed=3, hair="pig", top="dress", col="#f7c948", col2="#ffe08a", shoe="#c7584a", haircol="#2f2523",
                        ribbon="#ff6f61", headk=1.14, short=True),
    # supporting cast, same build and line work
    "mother": dict(size=1.02, seed=6, hair="tudung", tudung="#cfc3b2", top="dress", col="#8a6a55", col2="#a98a72", dots="#e8d8c2", shoe="#5b4636",
                   aged=.9, stoop=6, browcol="#8f877f"),
    "father": dict(size=1.10, seed=7, hair="short", haircol="#c9c7c4", hairlight="#efeeec", top="tee", col="#6b8fb0", collar="#dfe9f1", pants="#5a5046",
                   roll=False, shoe="#3f352c", aged=1.0, stoop=5, moust="#c9c7c4", browcol="#a9a6a2", cap="songkok"),
    "boy": dict(size=0.76, seed=8, hair="short", top="tee", col="#e9774f", pants="#4f6a8a", roll=True, shoe="#4a3a30", headk=1.14),
    "man": dict(size=1.16, seed=9, hair="slick", top="tee", col="#c9a24a", pants="#50463c", roll=False, shoe="#2b2b33", collar="#fff4d8"),
    "neighbour": dict(size=1.07, seed=10, hair="tudung", tudung="#86c5b4", top="dress", col="#3f6d8e", col2="#6a97b5", dots="#cfe6ee", shoe="#4a3a30"),
    "doctor": dict(size=1.15, seed=11, hair="slick", top="suit", col="#f7f9fb", tie="#4f8fc0", shirt="#dbe9f4", pants="#46536a", shoe="#22242c",
                   specs=True, steth=True),
}

# People and clothes that came with the later films of the series "Satu Payung" (who is who: references/series.md).
LOOKS["nurse"] = dict(LOOKS["neighbour"], tudung="#f6fafc", col="#5f9fc8", col2="#a9d2ea", dots=None, shoe="#e8eef2", seed=27)
LOOKS["bos"] = dict(size=1.19, seed=12, hair="slick", top="suit", col="#efe5cf", tie="#dbe8f4", shirt="#dbe8f4", pants="#3a4358", shoe="#7b4a2b", beard="#1d1b20")
LOOKS["bos_rumah"] = dict(LOOKS["bos"], top="tee", col="#3b3f52", collar="#565b72", pants="#262936", roll=False, shoe="#15151b")
LOOKS["bos_nikah"] = dict(LOOKS["bos"], hair="short", haircol="#1d1b20", cap="songkok", capcol="#23212b", top="tee", col="#f7edd6", collar="#d9ac45", pants="#f7edd6",
                          roll=False, shoe="#2b2320", sampin=True)
LOOKS["wife_rumah"] = dict(LOOKS["wife"], tudung="#e2a0ab", col="#7d8398", col2="#a3a9bb", dots="#cfd4e0")
LOOKS["pengantin"] = dict(LOOKS["wife"], tudung="#f9cfd3", col="#fbf0da", col2="#fffaf0", dots="#dcb04a", shoe="#d9ac45", crown=True)
LOOKS["girl_nikah"] = dict(LOOKS["girl_school"], col="#ffd9df", col2="#ffeef0", shoe="#d9ac45")
LOOKS["wife_masak"] = dict(LOOKS["wife_rumah"], apron="#fdf3df")
LOOKS["girl_seragam"] = dict(LOOKS["girl_school"], col="#2f5fb0", col2="#5b86cf", sleeve="#ffffff", collar="#ffffff", shoe="#eef2f6")
LOOKS["tukang_kebun"] = dict(LOOKS["father"], seed=33, cap="jerami", col="#7f9c63", collar="#94b077", pants="#6a5a48", roll=True, shoe="#3c4c44", towel="#ffffff")
LOOKS["isteri_dia"] = dict(LOOKS["neighbour"], tudung="#5b6fb0", col="#2f3a63", col2="#6a78ab", dots="#c6cfee", seed=31)
LOOKS["anak_dia"] = dict(LOOKS["boy"], col="#7ec48a", seed=32)
LOOKS["sofea"] = dict(LOOKS["woman"], col="#5c9484", col2="#447567", shoe="#447567", haircol="#4a3438", lips="#b84a5c", seed=41)          # the elegant woman, paler, years later
LOOKS["anak_sofea"] = dict(LOOKS["anak_dia"], size=.54, headk=1.22, seed=43)
LOOKS["rizal"] = dict(LOOKS["hub_tired"], col="#dcd6c6", vest="#e07f3a", pants="#4a586b", seed=2)                                       # a labourer again: worn clothes
LOOKS["rizal_topi"] = dict(LOOKS["rizal"], helmet="#e9b93a")
LOOKS["rizal_sakit"] = {k: v for k, v in dict(LOOKS["rizal"], col="#b9dbe4", collar="#eaf5f8", pants="#9cc3cf", shoe="#e8eef2").items() if k != "vest"}      # in hospital clothes
LOOKS["polis"] = dict(LOOKS["man"], col="#2d4168", collar="#40598a", pants="#1d2944", shoe="#14151d", haircol="#1d1b20", hair="short", seed=51)            # cap: topi_polis in payung_terakhir

# ---------------------------------------------------------------- expressions
E0 = dict(eye=1.0, happy=0.0, lid=0.0, lx=0.0, ly=0.0, by=0.0, ba=0.0, mc=.25, mw=.30, mo=0.0, smirk=0.0, blush=.35,
          tear=0.0, well=0.0, sweat=0.0, shine=1.0)


def ex(**k):
    """A new expression, given only by what differs from NEUTRAL: ex(mc=.6, tear=1)."""
    d = dict(E0)
    d.update(k)
    return d


NEUTRAL = ex(mc=.12, mw=.24)
SMILE = ex(mc=.75, mw=.36, by=.15, blush=.55)
SOFT = ex(mc=.5, mw=.30, by=.1, ba=.12, blush=.5, eye=.95)
JOY = ex(happy=1, mc=1, mw=.42, mo=.35, by=.35, blush=.75)
WARM = ex(happy=1, mc=.8, mw=.34, by=.15, blush=.7)
SAD = ex(mc=-.5, mw=.26, ba=.8, by=.05, lid=.45, eye=.92, blush=.25, ly=.2)
HURT = ex(mc=-.75, mw=.30, ba=1.0, by=.1, lid=.5, well=1, blush=.3)
CRY = ex(mc=-.9, mw=.34, mo=.18, ba=1.15, by=.1, lid=.6, eye=.85, tear=1, well=1, blush=.6)
SOB = ex(happy=-1, mc=-.95, mw=.40, mo=.42, ba=1.2, by=.0, tear=1, well=0, blush=.7)
SHOCK = ex(eye=1.32, mc=-.2, mw=.16, mo=.55, by=.9, ba=.35, blush=.1)
FIRM = ex(mc=-.12, mw=.24, ba=-.35, by=-.1, eye=1.0, blush=.35)
SMUG = ex(mc=.5, mw=.34, smirk=.8, ba=-.3, by=.15, lid=-.25, eye=.8, blush=.0)
TIRED = ex(mc=-.15, mw=.24, ba=.45, lid=.35, eye=.6, blush=.25, sweat=1)
GUILT = ex(mc=-.35, mw=.22, ba=.55, eye=.75, lid=.3, lx=.9, ly=.35, blush=.1)
COLD = ex(mc=-.08, mw=.24, ba=-.1, eye=.62, lid=-.1, blush=.0)
SLEEP = ex(happy=-1.2, mc=.05, mw=.18, ba=.3, blush=.3)
LAUGH = ex(happy=1.2, mc=1, mw=.42, mo=.45, by=.4, blush=.8)
SICK = ex(happy=-1, mc=-.4, mw=.24, ba=.7, blush=.9, sweat=1)
CHARM = ex(eye=.92, mc=.62, mw=.34, smirk=.35, ba=.05, by=.12, blush=.2)                # flirting, still friendly
FLUSTER = ex(by=.32, ba=.35, mc=.16, mw=.2, blush=1, eye=1.05)                         # flattered, does not know where to look
SHY = ex(happy=.55, by=.2, ba=.3, mc=.4, mw=.24, blush=1, ly=.7)
MOVED = ex(mc=.35, ba=.65, well=1, eye=.95, blush=.65)                                 # close to tears, but good ones
WORRY = ex(mc=-.32, mw=.22, ba=.75, by=.3, eye=1.05, blush=.3)
FEAR = ex(eye=1.28, by=.75, ba=.85, mc=-.45, mw=.2, blush=.15, well=.8)
ANGRY = ex(eye=.86, lid=-.62, ba=-1.0, by=-.15, mc=-.55, mw=.34, blush=0)
RAGE = ex(eye=1.0, lid=-.70, ba=-1.25, by=-.05, mc=-.75, mw=.38, mo=.30, blush=.3)
EMPTY = ex(eye=.8, lid=.4, ba=.55, mc=-.28, mw=.22, blush=.1, ly=.35)                  # nothing left to say


def mixe(a, b, u):
    """Blend of two expressions."""
    u = clamp(u)
    return {k: lerp(a[k], b[k], u) for k in a}


def ekf(t, *keys):
    """expression keyframes: (time, expr), ..."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return mixe(a, b, smooth((t - t0) / (t1 - t0)))
    return keys[-1][1]


def blink(t, seed=0):
    """1 = open, 0 = closed. Natural irregular blinking."""
    k, tt = 0, -random.Random(seed).uniform(0, 2)
    while tt < t + 1:
        r = random.Random(seed * 131 + k)
        gap = r.uniform(1.9, 4.3)
        if abs(t - tt) < .085:
            return abs(t - tt) / .085
        tt += gap
        k += 1
    return 1.0


# ---------------------------------------------------------------- pose
D0 = dict(x=540, y=1250, s=1.0, f=1, lean=0.0, hip=1.0, turn=None, tilt=0.0, nod=0.0, breathe=1.0,
          aF=(6, 122), aB=(-4, 122), bF=1, bB=1, lF=(12, 0), lB=(-12, 0), kF=1, kB=1, fp=(0, 0), hipx=0.0, seat=None,
          sway=0.0, wet=0.0, a=1.0, hx=0, hy=0, limbs="full")


def pose(**k):
    """A pose for person(), by hand; Actor does this for you."""
    d = dict(D0)
    d.update(k)
    return d


class World(tuple):
    """Absolute hand target."""


def Wd(x, y):
    """A fixed point of the scene as target of a hand or foot."""
    return World((x, y))


def ik(a, b, l1, l2, sgn):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    dd = clamp(d, abs(l1 - l2) + .5, l1 + l2 - .3)
    th = math.atan2(dy, dx)
    k = math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1))
    m = (a[0] + l1 * math.cos(th + sgn * k), a[1] + l1 * math.sin(th + sgn * k))
    e = (a[0] + dd * math.cos(th), a[1] + dd * math.sin(th))
    return m, e


def walk(dist, step=74, lift=20, sf=.58):
    """Feet + hip for a distance walked; the stance foot stays exactly planted on the ground."""
    ph = dist / (2 * step)
    A = step * sf
    out = []
    for off in (0.0, .5):
        p = (ph + off) % 1.0
        if p < sf:
            out.append((A - 2 * A * p / sf, 0, 0))
        else:
            q = (p - sf) / (1 - sf)
            out.append((-A + 2 * A * smooth(q), -lift * math.sin(math.pi * q) ** .9, 26 * math.sin(math.pi * q) * (1 - 1.6 * q)))
    bob = .985 - .018 * math.cos(4 * math.pi * (ph + .08))
    sw = math.cos(2 * math.pi * ph)
    return dict(lF=out[0][:2], lB=out[1][:2], fp=(out[0][2], out[1][2]), hip=bob), sw


def walking(dist, swing=30, **k):
    """Full walking pose (arms counter-swing)."""
    st = k.pop("step", 74)
    d, sw = walk(dist, st, k.pop("lift", 20))
    a = math.radians(swing * sw)
    d.update(aF=(-math.sin(a) * 118 + 8, math.cos(a) * 116), aB=(math.sin(a) * 118 + 2, math.cos(a) * 116),
             lean=k.pop("lean", 3))
    d.update(k)
    return pose(**d)


class Joints:
    pass


def solve(p, hk=1.0):
    """Pose -> joint positions (world px)."""
    s, f = p["s"], p["f"]
    j = Joints()
    j.s, j.f = s, f
    j.turn = p["turn"] if p["turn"] is not None else .78 * f
    br = p["breathe"]
    hipy = p["y"] - LEG * s * min(p["hip"], .995) - 6 * s
    j.hip = (p["x"] + p["hipx"] * s * f, hipy)
    la = math.radians(p["lean"]) * f
    up = (math.sin(la), -math.cos(la))
    j.up = up
    j.nrm = (math.cos(la), math.sin(la))
    T = TORSO * s
    j.sh = (j.hip[0] + up[0] * T, j.hip[1] + up[1] * T)
    ha = math.radians(p["lean"] * .55) * f + math.radians(p["tilt"])
    hu = (math.sin(ha), -math.cos(ha))
    j.ha = math.degrees(ha)
    r = R * hk * s
    j.r = r
    j.neck = (j.sh[0] + up[0] * NECK * s, j.sh[1] + up[1] * NECK * s)
    j.head = (j.neck[0] + hu[0] * r * .93 + p["hx"] * s, j.neck[1] + hu[1] * r * .93 + p["hy"] * s)
    fr = 1 - abs(j.turn)                       # frontal-ness: shoulders spread when facing camera
    spread = 7 + 15 * fr
    ax = j.nrm
    def rel(root, a):
        if isinstance(a, World):
            return (a[0], a[1])
        return (root[0] + a[0] * f * s, root[1] + a[1] * s)
    dn = 11 * s
    j.sF = (j.sh[0] - ax[0] * spread * s * f - up[0] * dn, j.sh[1] - ax[1] * spread * s * f - up[1] * dn)
    j.sB = (j.sh[0] + ax[0] * spread * s * f - up[0] * dn, j.sh[1] + ax[1] * spread * s * f - up[1] * dn)
    j.eF, j.hF = ik(j.sF, rel(j.sF, p["aF"]), UARM * s, FARM * s, f * p["bF"])
    j.eB, j.hB = ik(j.sB, rel(j.sB, p["aB"]), UARM * s, FARM * s, f * p["bB"])
    hs = 6 + 5 * fr
    j.pF = (j.hip[0] - hs * s * f, j.hip[1])
    j.pB = (j.hip[0] + hs * s * f, j.hip[1])
    gy = p["y"] - 6 * s
    def foot(q):
        return (q[0], q[1]) if isinstance(q, World) else (p["x"] + q[0] * s * f, gy + q[1] * s)
    j.kF, j.fF = ik(j.pF, foot(p["lF"]), THIGH * s, SHIN * s, -f * p["kF"])
    j.kB, j.fB = ik(j.pB, foot(p["lB"]), THIGH * s, SHIN * s, -f * p["kB"])
    return j


# ---------------------------------------------------------------- drawing: body
def limb(c, a, m, b, s, col=INK, w=LIMB, edge=None):
    p = skia.Path()
    p.moveTo(*a)
    p.lineTo(*m)
    p.lineTo(*b)
    if edge:
        c.drawPath(p, P(INK, 1, (w + 2 * OUT * .8) * s))
    c.drawPath(p, P(col, 1, w * s))


def seg(a, b, u):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))


def foot_draw(c, at, s, f, pitch, col):
    c.save()
    c.translate(*at)
    c.rotate(pitch * f)
    c.scale(s * f, s)
    p = skia.Path()
    p.moveTo(-9, 6)
    p.cubicTo(-12, -10, 6, -10, 10, -5)
    p.cubicTo(20, -3, 27, 0, 26, 6)
    p.close()
    shape(c, p, col, INK, 4)
    c.restore()


def hand_draw(c, h, s):
    if TRACE is not None:
        TRACE.append(("hand", c.getTotalMatrix(), h, s))
    c.drawCircle(h[0], h[1], 9.2 * s, P(SKIN))
    c.drawCircle(h[0], h[1], 9.2 * s, P(INK, 1, 4.2 * s))


def arm(c, a, e, h, s, L, front):
    """One arm: shoulder -> elbow -> hand, optional sleeve."""
    k = L["top"]
    if k == "suit":
        q = seg(e, h, .84)
        limb(c, a, e, h, s)
        cu = seg(e, h, .72)
        line(c, cu, seg(e, h, .88), INK, (LIMB + 11) * s, cap="butt")
        line(c, cu, seg(e, h, .86), "#ffffff", (LIMB + 4) * s, cap="butt")
        limb(c, a, e, seg(e, h, .74), s, L["col"] if front else shade(L["col"], -.22), LIMB + 8, True)
    elif k == "tee":
        limb(c, a, e, h, s)
        b = seg(a, e, .62)
        col = L["col"] if front else shade(L["col"], -.16)
        c.drawLine(*a, *b, P(INK, 1, (LIMB + 16) * s))
        c.drawLine(*a, *b, P(col, 1, (LIMB + 7.5) * s))
    elif k == "dress":
        limb(c, a, e, h, s)
        b = seg(a, e, .55 if L.get("short") else .9)
        col = L.get("sleeve", L["col"])
        col = col if front else shade(col, -.18)
        c.drawLine(*a, *b, P(INK, 1, (LIMB + 14) * s))
        c.drawLine(*a, *b, P(col, 1, (LIMB + 5.5) * s))
    else:
        limb(c, a, e, h, s)
    hand_draw(c, h, s)


def arm_top(c, j, L):
    """Raised front arm drawn above the head: forearm + hand (upper arm stays tucked under hair / tudung)."""
    s = j.s
    if L["top"] == "suit":
        a = seg(j.sF, j.eF, .55)
        limb(c, a, j.eF, j.hF, s)
        line(c, seg(j.eF, j.hF, .72), seg(j.eF, j.hF, .88), INK, (LIMB + 11) * s, cap="butt")
        line(c, seg(j.eF, j.hF, .72), seg(j.eF, j.hF, .86), "#ffffff", (LIMB + 4) * s, cap="butt")
        limb(c, a, j.eF, seg(j.eF, j.hF, .74), s, L["col"], LIMB + 8, True)
    else:
        limb(c, seg(j.sF, j.eF, .9), j.eF, j.hF, s)
    hand_draw(c, j.hF, s)


def leg(c, a, k, ft, s, f, L, front, pitch):
    limb(c, a, k, ft, s)
    if "pants" in L:
        col = L["pants"] if front else shade(L["pants"], -.2)
        if L.get("roll"):
            limb(c, a, k, seg(k, ft, .22), s, col, LIMB + 9, True)
        else:
            limb(c, a, k, seg(k, ft, .86), s, col, LIMB + 8, True)
    foot_draw(c, ft, s, f, pitch, L.get("shoe", INK))


def quadl(j, w0, w1, y0, y1):
    """torso-aligned box corners: half widths w0 (top) / w1 (bottom), along-spine offsets from shoulder."""
    s, up, n = j.s, j.up, j.nrm
    def pt(w, d):
        return (j.sh[0] + n[0] * w * s - up[0] * d * s, j.sh[1] + n[1] * w * s - up[1] * d * s)
    return pt(-w0, y0), pt(w0, y0), pt(w1, y1), pt(-w1, y1)


def torso_tee(c, j, L, t):
    s = j.s
    a, b, d, e = quadl(j, 27, 23, -2, TORSO + 8)
    p = skia.Path()
    m = seg(a, b, .5)
    p.moveTo(*seg(a, b, .3))
    p.quadTo(*a, *seg(a, e, .16))
    p.lineTo(*e)
    p.lineTo(*d)
    p.lineTo(*seg(b, d, .16))
    p.quadTo(*b, *seg(a, b, .7))
    p.close()
    shape(c, p, L["col"], INK, OUT * s)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    q = skia.Path()
    q.addPoly([skia.Point(*x) for x in (seg(a, b, .62 if j.f < 0 else -.1), seg(a, b, 1.1 if j.f < 0 else .38),
                                       seg(e, d, 1.1 if j.f < 0 else .30), seg(e, d, .72 if j.f < 0 else -.1))], True)
    c.drawPath(q, P("#000000", .10))
    if L.get("vest"):
        v = L["vest"]
        for u0, u1 in ((-.1, .36), (.64, 1.1)):
            q = skia.Path()
            q.addPoly([skia.Point(*x) for x in (seg(a, b, u0), seg(a, b, u1), seg(e, d, u1 + (.06 if u0 < 0 else -.0)),
                                               seg(e, d, u0 - (0 if u0 < 0 else .06)))], True)
            c.drawPath(q, P(v))
        for v0 in (.50, .74):
            line(c, seg(a, e, v0), seg(b, d, v0), "#fff6b0", 9 * s, cap="butt")
    c.restore()
    c.drawPath(p, P(INK, 1, OUT * s))
    if L.get("collar"):
        collar(c, j, L, a, b)


def collar(c, j, L, a, b):
    """Two tips of a shirt collar; a and b are the ends of the shoulder line."""
    s = j.s
    cc = seg(a, b, .5 + .12 * j.turn)
    for sg in (-1, 1):
        q = poly([cc, (cc[0] + sg * 17 * s, cc[1] - 1 * s), (cc[0] + sg * 11 * s, cc[1] + 17 * s)])
        shape(c, q, L["collar"], INK, 3 * s)


def towel(c, j, L):
    """A small towel round the neck, as people wear it who work in the sun."""
    s, n, u = j.s, j.nrm, j.up
    at = lambda x, y: (j.sh[0] + n[0] * x * s - u[0] * y * s, j.sh[1] + n[1] * x * s - u[1] * y * s)
    o = 5 * j.turn
    for x0, x1, L_ in ((-21, -15, 58), (19, 13, 74)):
        q = poly([at(x0 + o - 8, -6), at(x0 + o + 9, -6), at(x1 + o + 9, L_), at(x1 + o - 9, L_)])
        c.drawPath(q, P(L["towel"]))
        for y in (L_ - 9, L_ - 16):
            c.drawLine(*at(x1 + o - 9, y), *at(x1 + o + 9, y), P("#d8574a", .9, 3.4 * s, "butt"))
        c.drawPath(q, P(INK, 1, 4 * s))


def torso_suit(c, j, L, t):
    s = j.s
    a, b, d, e = quadl(j, 31, 29, -3, TORSO + 24)
    p = skia.Path()
    p.moveTo(*seg(a, b, .28))
    p.quadTo(*a, *seg(a, e, .13))
    p.lineTo(*seg(a, e, .55))
    p.lineTo(*e)
    p.lineTo(*d)
    p.lineTo(*seg(b, d, .55))
    p.lineTo(*seg(b, d, .13))
    p.quadTo(*b, *seg(a, b, .72))
    p.close()
    shape(c, p, L["col"], INK, OUT * s)
    # shirt V + tie follow the facing direction
    tc = .5 + .20 * j.turn
    top, bot = seg(a, b, tc), seg(seg(a, e, .58), seg(b, d, .58), tc + .03 * j.turn)
    n = j.nrm
    l1, r1 = (top[0] - n[0] * 14 * s, top[1] - n[1] * 14 * s), (top[0] + n[0] * 14 * s, top[1] + n[1] * 14 * s)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    v = poly([l1, r1, bot])
    c.drawPath(v, P(L["shirt"]))
    k1 = seg(top, bot, .10)
    k2 = seg(top, bot, .80)
    tie = poly([(k1[0] - 5 * s, k1[1]), (k1[0] + 5 * s, k1[1]), (k2[0] + 6.5 * s, k2[1] - 8 * s), k2, (k2[0] - 6.5 * s, k2[1] - 8 * s)])
    c.drawPath(tie, P(L["tie"]))
    c.drawPath(v, P(shade(L["col"], .22), 1, 4 * s))
    bb = seg(seg(a, e, .97), seg(b, d, .97), tc)
    line(c, bot, bb, "#000000", 3 * s, .5)
    c.restore()
    c.drawPath(p, P(INK, 1, OUT * s))
    if L.get("steth"):
        n = seg(a, b, .5)
        l, r = (n[0] - 19 * s, n[1] + 2 * s), (n[0] + 19 * s, n[1] + 2 * s)
        low = seg(seg(a, b, .5 + .20 * j.turn), seg(e, d, .5 + .20 * j.turn), .52)
        for w, col in ((8.5, INK), (4.5, "#5d6b7e")):
            for u in (l, r):
                q = skia.Path()
                q.moveTo(*u)
                q.quadTo(u[0], lerp(u[1], low[1], .75), *low)
                c.drawPath(q, P(col, 1, w * s))
        c.drawCircle(low[0], low[1] + 5 * s, 9 * s, P(INK))
        c.drawCircle(low[0], low[1] + 5 * s, 5.5 * s, P("#dfe6ee"))


def _split(q, *at):
    """One cubic (4 points) cut at the given places -> its points as a chain of cubics; the shape stays the same."""
    out, last = [q[0]], 0.0
    for t in at:
        u = (t - last) / (1 - last)
        a, b, c = seg(q[0], q[1], u), seg(q[1], q[2], u), seg(q[2], q[3], u)
        d, e = seg(a, b, u), seg(b, c, u)
        m = seg(d, e, u)
        out += [a, d, m]
        q, last = (m, e, c, q[3]), t
    return out + [q[1], q[2], q[3]]


def sitting(p, a, b):
    """0 on the feet .. 1 on a seat, for the shape of a skirt: by the height of the hip; astride a motorbike it is always 1."""
    return 1.0 if p.get("ride") else 1 - ss(p["hip"], a, b)


def lap(j, w, front, back, r, short):
    """A skirt when the knees bend (w: 0 standing .. 1 sitting). Cloth runs over the lap and round the knees and closes under the
    seat, so that no leg shows through. front and back are its two edges from waist to hem while standing, r is how far it lies
    from the bone, short: the hem is at the knees. -> both edges as three cubics each, and the places where a pattern can go."""
    s, f = j.s, j.f
    inn = lambda q: ((q[0] - j.hip[0]) * f / s, (q[1] - j.hip[1]) / s)               # ahead / down from the hip
    out = lambda q: (j.hip[0] + q[0] * f * s, j.hip[1] + q[1] * s)
    legs = [(inn(j.pF), inn(j.kF)), (inn(j.pB), inn(j.kB))]
    (hip, top), far = min(legs, key=lambda q: q[1][1]), max((q[1] for q in legs), key=lambda q: q[0])
    n = math.dist(hip, top) or 1
    d = ((top[0] - hip[0]) / n, (top[1] - hip[1]) / n)                                # along the thigh
    over = lambda q, a, h: (q[0] + d[0] * a + d[1] * h, q[1] + d[1] * a - d[0] * h)      # a further along it, h above it
    F, B = [inn(q) for q in _split(front, .38, .62)], [inn(q) for q in _split(back, .38, .62)]
    wf, wb, hf, hb = F[0], B[0], F[-1], B[-1]
    crease = (wf[0], min(wf[1], -34))
    a, k = over((0, 0), 44, r), over(top, -3, r)
    if short:                                                                        # the skirt ends like a sleeve at the knees
        hf, hb = over(far, 5, r - 3), over(far, -3, -r)
        round_knee = [over(top, 0, r), over(far, 3, r)]
        under = [over((0, 0), 22, -r - 1), over(far, -30, -r)]
    else:
        hf = (max(hf[0] - 6, far[0] - 8), hf[1])
        hb = (hb[0] + 6, hb[1])
        round_knee = [over(top, 34, r), (max(hf[0], far[0]) + 12, far[1] + .32 * (hf[1] - far[1]))]
        under = [over((0, 0), 30, -r - 1), (hb[0] + 4, hb[1] - 34)]
    seat, low = (wb[0] - 6, -1), over((0, 0), -4, -r - 1)
    F1 = [crease, (crease[0], crease[1] + 13), over(a, -13, 0), a, over(a, 10, 0), over(k, -10, 0), k, *round_knee, hf]
    B1 = [wb, (wb[0] - 1, wb[1] + 8), (seat[0], seat[1] - 9), seat, (seat[0], seat[1] + 11), over(low, -12, 0), low, *under, hb]
    mix = lambda P0, P1: [out((lerp(u[0], v[0], w), lerp(u[1], v[1], w))) for u, v in zip(P0, P1)]
    way = [(4, -8), (far[0] - 6, (top[1] + far[1]) / 2)] + ([] if short else [((hf[0] + hb[0]) / 2, (hf[1] + hb[1]) / 2)])
    return mix(F, F1), mix(B, B1), [out(q) for q in way], (d[0] * f, d[1])


def along(pts, v, side):
    """The place v (0..1) of the way along a line of points, moved sideways by side px: patterns follow a bent skirt."""
    n = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    v *= sum(n)
    for p, q, k in zip(pts, pts[1:], n):
        if v <= k or q is pts[-1]:
            x, y = seg(p, q, v / k)
            return x - (q[1] - p[1]) / k * side, y + (q[0] - p[0]) / k * side
        v -= k


def edge(chain, n):
    """n points on a chain of cubics, evenly by parameter."""
    k, out = len(chain) // 3, []
    for i in range(n):
        t = i * k / (n - 1)
        a = min(int(t), k - 1)
        p, u = chain[a * 3:a * 3 + 4], t - a
        w = ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3)
        out.append((sum(h * q[0] for h, q in zip(w, p)), sum(h * q[1] for h, q in zip(w, p))))
    return out


def torso_dress(c, j, p, L, t):
    """Dress follows spine + legs, so it always covers a complete lower body."""
    s, f = j.s, j.f
    a, b, _, _ = quadl(j, 24, 24, -2, 60)
    w = 21 * s
    n = j.nrm
    wl = (j.hip[0] - n[0] * w, j.hip[1] - 24 * s)
    wr = (j.hip[0] + n[0] * w, j.hip[1] - 24 * s)
    hemk = .42 if L.get("short") else .66
    kn = [seg(j.kF, j.fF, hemk), seg(j.kB, j.fB, hemk)] if not L.get("short") else [seg(j.pF, j.kF, .98), seg(j.pB, j.kB, .98)]
    if L.get("short"):
        mid_ = (j.hip[0], (kn[0][1] + kn[1][1]) / 2)
        kn = [(lerp(q_[0], mid_[0], .55), lerp(q_[1], mid_[1], .6)) for q_ in kn]
    xs = [k[0] for k in kn] + [j.kF[0], j.kB[0]] if not L.get("short") else [k[0] for k in kn]
    y0 = max(k[1] for k in kn)
    fl = (27 if not L.get("short") else 24) * s
    sw = p["sway"] * s
    hl, hr = (min(xs) - fl + sw, y0), (max(xs) + fl + sw, y0)
    q = skia.Path()
    m = seg(a, b, .5)
    left, right = [wl, (wl[0] - 6 * s, wl[1] + 36 * s), (hl[0] + 2 * s, hl[1] - 60 * s), hl], [wr, (wr[0] + 6 * s, wr[1] + 36 * s), (hr[0] - 2 * s, hr[1] - 60 * s), hr]
    low, hem = sitting(p, *((.66, .95) if L.get("short") else (.58, .84))), (0, 13 * s)
    if low:
        front, back, way, d = lap(j, low, *((right, left) if f > 0 else (left, right)), 17, L.get("short"))
        left, right = (back, front) if f > 0 else (front, back)
        wl, hl, wr, hr = left[0], left[-1], right[0], right[-1]
        if L.get("short"):
            hem = (d[0] * 9 * s * low, lerp(13, d[1] * 9, low) * s)
    q.moveTo(*seg(a, b, .28))
    q.quadTo(*a, a[0] - 1 * s, a[1] + 14 * s)
    q.cubicTo(a[0] + 2 * s, a[1] + 50 * s, wl[0] + 1 * s, wl[1] - 24 * s, *wl)
    for i in range(1, len(left), 3):
        q.cubicTo(*left[i], *left[i + 1], *left[i + 2])
    q.quadTo((hl[0] + hr[0]) / 2 + hem[0], (hl[1] + hr[1]) / 2 + hem[1], *hr)
    for i in range(len(right) - 2, 0, -3):
        q.cubicTo(*right[i], *right[i - 1], *right[i - 2])
    q.cubicTo(wr[0] - 1 * s, wr[1] - 24 * s, b[0] - 2 * s, b[1] + 50 * s, b[0] + 1 * s, b[1] + 14 * s)
    q.quadTo(*b, *seg(a, b, .72))
    q.close()
    c.drawPath(q, P(L["col"]))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    # shade on the side away from the light + hem band + print
    xx = j.hip[0] - f * 30 * s
    c.drawPath(poly([(xx - f * 60 * s, a[1] - 30 * s), (xx + f * 8 * s, a[1] - 30 * s), (xx + f * 4 * s, y0 + 40 * s),
                     (xx - f * 160 * s, y0 + 40 * s)]), P("#000000", .13))
    h2 = quad((hl[0] - 9 * s, hl[1] - 10 * s), ((hl[0] + hr[0]) / 2, y0 + 3 * s), (hr[0] + 9 * s, hr[1] - 10 * s))
    if low and L.get("short"):
        k = 9 * s / max(1, math.dist(hl, hr))
        o = -d[0] * 10 * s * low, lerp(-10, -d[1] * 10, low) * s
        h2 = quad((hl[0] - (hr[0] - hl[0]) * k + o[0], hl[1] - (hr[1] - hl[1]) * k + o[1]), ((hl[0] + hr[0]) / 2 + hem[0] + o[0], (hl[1] + hr[1]) / 2 + hem[1] + o[1]),
                  (hr[0] + (hr[0] - hl[0]) * k + o[0], hr[1] + (hr[1] - hl[1]) * k + o[1]))
    c.drawPath(h2, P(L["col2"], 1, 11 * s))
    if L.get("dots"):
        rr = random.Random(5)
        for i in range(26):
            u, v = rr.random(), i / 25
            yy = lerp(a[1] + 16 * s, y0 - 22 * s, v)
            ww = lerp(22 * s, (hr[0] - hl[0]) / 2, clamp((yy - wl[1]) / max(1, y0 - wl[1])) if yy > wl[1] else 0)
            xc = lerp(m[0], (hl[0] + hr[0]) / 2, v)
            px = xc + (u * 2 - 1) * ww * .88
            if low:
                qx, qy = along([(m[0], a[1] + 16 * s), *way], v * .94, (u * 2 - 1) * 13 * s)
                px, yy = lerp(px, qx, low), lerp(yy, qy, low)
            for k in range(4):
                an = k * math.pi / 2 + i
                c.drawCircle(px + math.cos(an) * 2.6 * s, yy + math.sin(an) * 2.6 * s, 2.1 * s, P(L["dots"], .85))
    c.restore()
    if L.get("apron"):
        c.save()
        c.clipPath(q, doAntiAlias=True)
        o = f * 9 * s
        ap = poly([(m[0] - 13 * s + o, m[1] + 30 * s), (m[0] + 13 * s + o, m[1] + 30 * s), (wr[0] - 4 * s + o, wr[1]),
                   (hr[0] - 20 * s + o, y0 - 26 * s), (hl[0] + 20 * s + o, y0 - 26 * s), (wl[0] + 4 * s + o, wl[1])])
        if low:                                                     # it lies on the lap and hangs down over the knees
            side = lambda x, u, v: edge(_split((seg(x, u, 0), seg(x, u, .33), seg(x, u, .67), u)), 5) + edge(_split((u, seg(u, v, .33), seg(u, v, .67), v)), 13)[1:]
            up = [side((m[0] + k * 13 * s + o, m[1] + 30 * s), (w_[0] - k * 4 * s + o, w_[1]), (h_[0] - k * 20 * s + o, y0 - 26 * s)) for k, w_, h_ in ((f, front[0], front[-1]), (-f, back[0], back[-1]))]
            e = side((m[0] + f * 22 * s, m[1] + 30 * s), front[0], front[0])[:5] + edge(front, 14)[1:-1]
            ins = [(x - f * (y1 - y_) / g * 31 * s, y + f * (x1 - x_) / g * 31 * s) for (x, y), (x_, y_), (x1, y1) in zip(e, e[:1] + e, e[1:] + e[-1:]) for g in (math.hypot(x1 - x_, y1 - y_) or 1,)]
            mv = lambda P0, P1: [(lerp(u[0], v[0], low), lerp(u[1], v[1], low)) for u, v in zip(P0, P1)]
            ap = poly(mv(up[0], e) + mv(up[1], ins)[::-1])
        shape(c, ap, L["apron"], shade(L["apron"], -.35), 3 * s)
        y_ = front[0][1] if low else wl[1]
        line(c, (wl[0] - 6 * s, y_), (wr[0] + 6 * s, y_), shade(L["apron"], -.25), 5 * s)
        c.restore()
    if p.get("wet"):
        c.save()
        c.clipPath(q, doAntiAlias=True)
        c.drawPath(q, P("#1c2340", .30 * p["wet"]))
        c.restore()
    c.drawPath(q, P(INK, 1, OUT * s))
    if L.get("collar"):
        collar(c, j, L, a, b)


def seat_legs(c, j, p, L):
    """Cross-legged (bersila) lower body."""
    s, x, y = j.s, p["x"] + p["hipx"] * j.s * j.f, p["y"] - 6 * j.s
    for sg, front in ((1, False), (-1, True)):
        hp = (x + sg * 10 * s, y - 14 * s)
        kn = (x + sg * 74 * s, y - 16 * s)
        an = (x - sg * 20 * s, y - 2 * s)
        limb(c, hp, kn, an, s)
        if "pants" in L:
            limb(c, hp, kn, seg(kn, an, .72 if L.get("roll") else .88), s, L["pants"] if front else shade(L["pants"], -.2), LIMB + 9, True)
        foot_draw(c, an, s * .9, -sg, 0, L.get("shoe", INK))


def seat_dress(c, j, p, L, t):
    """Kneeling / bersimpuh: the skirt spreads on the floor over both folded legs."""
    s, f = j.s, j.f
    x, y = p["x"], p["y"]
    k = .74 if L.get("short") else 1.0
    foot_draw(c, (x - f * 84 * s * k, y - 9 * s), s * .95, -f, 8, L.get("shoe", INK))
    a, b, _, _ = quadl(j, 24, 24, -2, 60)
    n = j.nrm
    w = 21 * s
    wl = (j.hip[0] - n[0] * w, j.hip[1] - 26 * s)
    wr = (j.hip[0] + n[0] * w, j.hip[1] - 26 * s)
    bk, fr = (x - f * 82 * s * k, y - 2 * s), (x + f * 92 * s * k, y - 2 * s)
    lo, hi = (bk, fr) if f > 0 else (fr, bk)
    q = skia.Path()
    q.moveTo(*seg(a, b, .28))
    q.quadTo(*a, a[0] - 1 * s, a[1] + 14 * s)
    q.cubicTo(a[0] + 2 * s, a[1] + 50 * s, wl[0] + 1 * s, wl[1] - 24 * s, *wl)
    q.cubicTo(wl[0] - 14 * s, wl[1] + 14 * s, lo[0] - 6 * s, lo[1] - 36 * s, *lo)
    q.quadTo((lo[0] + hi[0]) / 2, y + 9 * s, *hi)
    q.cubicTo(hi[0] + 8 * s, hi[1] - 40 * s, wr[0] + 24 * s, wr[1] + 4 * s, *wr)
    q.cubicTo(wr[0] - 1 * s, wr[1] - 24 * s, b[0] - 2 * s, b[1] + 50 * s, b[0] + 1 * s, b[1] + 14 * s)
    q.quadTo(*b, *seg(a, b, .72))
    q.close()
    c.drawPath(q, P(L["col"]))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    c.drawPath(poly([(j.hip[0] - f * 120 * s, a[1]), (j.hip[0] - f * 14 * s, a[1]), (j.hip[0] - f * 12 * s, y + 9 * s), (j.hip[0] - f * 120 * s, y + 9 * s)]), P("#000000", .13))
    c.drawPath(quad((lo[0], lo[1] - 9 * s), ((lo[0] + hi[0]) / 2, y - 1 * s), (hi[0], hi[1] - 9 * s)), P(L["col2"], 1, 10 * s))
    c.drawPath(quad((j.hip[0] + f * 4 * s, j.hip[1] - 14 * s), (x + f * 50 * s, y - 34 * s), (x + f * 78 * s * k, y - 14 * s)), P("#000000", .22, 4 * s))
    if L.get("dots"):
        rr = random.Random(5)
        for i in range(24):
            v = i / 23
            yy = lerp(a[1] + 16 * s, y - 16 * s, v)
            ww = 20 * s if yy < wl[1] else lerp(22 * s, 80 * s, clamp((yy - wl[1]) / max(1, y - wl[1])))
            px = j.hip[0] + (rr.random() * 2 - 1) * ww * .9
            for m in range(4):
                an = m * math.pi / 2 + i
                c.drawCircle(px + math.cos(an) * 2.6 * s, yy + math.sin(an) * 2.6 * s, 2.1 * s, P(L["dots"], .85))
    if L.get("apron"):
        o = f * 8 * s
        ap = poly([(seg(a, b, .5)[0] - 13 * s + o, a[1] + 32 * s), (seg(a, b, .5)[0] + 13 * s + o, a[1] + 32 * s), (wr[0] - 3 * s + o, wr[1]),
                   (x + 58 * s + o, y - 12 * s), (x - 40 * s + o, y - 12 * s), (wl[0] + 3 * s + o, wl[1])])
        shape(c, ap, L["apron"], shade(L["apron"], -.35), 3 * s)
    if p.get("wet"):
        c.drawPath(q, P("#1c2340", .30 * p["wet"]))
    c.restore()
    c.drawPath(q, P(INK, 1, OUT * s))
    if L.get("collar"):
        collar(c, j, L, a, b)


def torso_gown(c, j, p, L, t):
    """Fitted knee-length evening dress."""
    s, f = j.s, j.f
    a, b, _, _ = quadl(j, 21, 21, 6, 60)
    n = j.nrm
    w = 16 * s
    wl, wr = (j.hip[0] - n[0] * w, j.hip[1] - 34 * s), (j.hip[0] + n[0] * w, j.hip[1] - 34 * s)
    kn = [seg(j.pF, j.kF, 1.0), seg(j.pB, j.kB, 1.0)]
    kn = [(lerp(k[0], j.hip[0], .45), k[1]) for k in kn]
    y0 = (kn[0][1] + kn[1][1]) / 2 + 12 * s
    hl, hr = (min(k[0] for k in kn) - 17 * s, y0), (max(k[0] for k in kn) + 17 * s, y0)
    left, right = [wl, (wl[0] - 13 * s, wl[1] + 34 * s), (hl[0] - 3 * s, hl[1] - 50 * s), hl], [wr, (wr[0] + 13 * s, wr[1] + 34 * s), (hr[0] + 3 * s, hr[1] - 50 * s), hr]
    low, hem = sitting(p, .66, .95), (0, 9 * s)
    if low:
        front, back, way, d = lap(j, low, *((right, left) if f > 0 else (left, right)), 15, True)
        left, right = (back, front) if f > 0 else (front, back)
        hl, hr, hem = left[-1], right[-1], (d[0] * 8 * s * low, lerp(9, d[1] * 8, low) * s)
    q = skia.Path()
    q.moveTo(*a)
    q.quadTo(*seg(seg(a, b, .5), j.hip, .16), *b)
    q.cubicTo(b[0] + 1 * s, b[1] + 40 * s, wr[0], wr[1] - 20 * s, *wr)
    for i in range(1, len(right), 3):
        q.cubicTo(*right[i], *right[i + 1], *right[i + 2])
    q.quadTo((hl[0] + hr[0]) / 2 + hem[0], (hl[1] + hr[1]) / 2 + hem[1], *hl)
    for i in range(len(left) - 2, 0, -3):
        q.cubicTo(*left[i], *left[i - 1], *left[i - 2])
    q.cubicTo(wl[0], wl[1] - 20 * s, a[0] - 1 * s, a[1] + 40 * s, *a)
    q.close()
    c.drawPath(q, P(L["col"]))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    c.drawPath(poly([(j.hip[0] - f * 90 * s, a[1]), (j.hip[0] - f * 12 * s, a[1]), (j.hip[0] - f * 10 * s, y0 + 20 * s),
                     (j.hip[0] - f * 90 * s, y0 + 20 * s)]), P(L["col2"], .7))
    rr = random.Random(9)
    for i in range(26):
        u, v = rr.random(), rr.random()
        x, y = lerp(hl[0], hr[0], u), lerp(a[1] + 10 * s, y0, v)
        if low:
            x, y = (lerp(o, q_, low) for o, q_ in zip((x, y), along([((a[0] + b[0]) / 2, a[1] + 10 * s), *way], v, (u * 2 - 1) * 13 * s)))
        tw = .5 + .5 * math.sin(t * 5 + i * 1.7)
        c.drawCircle(x, y, 1.7 * s, P("#eafff6", .25 + .7 * tw))
    c.restore()
    line(c, (wl[0], wl[1]), (wr[0], wr[1]), "#ffd766", 5 * s, cap="butt")
    c.drawPath(q, P(INK, 1, OUT * s))


# ---------------------------------------------------------------- drawing: head (unit space, head radius = 1)
def tear_drop(c, x, y, k, a=1.0):
    p = skia.Path()
    p.moveTo(x, y - 1.7 * k)
    p.cubicTo(x + .5 * k, y - .7 * k, x + k, y - .2 * k, x + k, y + .3 * k)
    p.arcTo(skia.Rect.MakeLTRB(x - k, y - .7 * k, x + k, y + 1.3 * k), 0, 180, False)
    p.cubicTo(x - k, y - .2 * k, x - .5 * k, y - .7 * k, x, y - 1.7 * k)
    p.close()
    c.drawPath(p, P("#8fd3ff", a))
    c.drawPath(p, P("#3b8fd0", .8 * a, .022))
    c.drawCircle(x - .3 * k, y + .15 * k, .25 * k, P("#ffffff", .9 * a))


def face(c, tr, nod, e, t, L, bl=1.0, talk=0.0):
    ct = math.cos(tr * .95)
    cx = tr * .36
    ey = .02 + nod * .22
    hp = e["happy"]
    shut = clamp((abs(hp) - 1.0) / .12)          # beyond 1 the eyes close: ^ ^ when happy, peacefully when negative
    op = e["eye"] * bl * (1 - shut)
    for sg in (-1, 1):
        far = (sg > 0) == (tr > 0) and abs(tr) > .15
        k = 1 - (.16 * abs(tr) if far else 0)
        x = cx + sg * .335 * ct
        gx, gy = e["lx"] * .07, e["ly"] * .06
        # cheeks
        if e["blush"] > .01:
            c.drawOval(skia.Rect.MakeLTRB(x + sg * .13 - .16 * k, ey + .24, x + sg * .13 + .16 * k, ey + .42), P("#ff7f8a", .34 * e["blush"]))
        w, h = .098 * k, .155 * max(op, 0)
        if h > .022:
            c.save()
            c.translate(x + gx, ey + gy)
            r = skia.Path()
            r.addOval(skia.Rect.MakeLTRB(-w, -h, w, h))
            # eyelid: slanted cut (sad: outer side lower, angry: inner side lower)
            if abs(e["lid"]) > .02 or op < .9:
                l = e["lid"]
                top = -h * (1 - .55 * min(1, abs(l)))
                inn, outr = (top - .10 * max(0, l) * 1.2 + .16 * max(0, -l), top + .10 * max(0, l) * 1.2 - .1 * max(0, -l))
                yl, yr = (outr, inn) if sg < 0 else (inn, outr)
                cut = poly([(-.3, yl - .0), (.3, yr - .0), (.3, .5), (-.3, .5)])
                c.clipPath(cut, doAntiAlias=True)
                c.drawPath(r, P(INK))
                c.drawLine(-.17, lerp(yl, yr, (-.17 + .3) / .6), .17, lerp(yl, yr, (.17 + .3) / .6), P(INK, 1, .05))
            else:
                c.drawPath(r, P(INK))
            if h > .07:
                hl = .036 * e["shine"]
                c.drawCircle(-w * .28, -h * .38, hl, P("#ffffff"))
                c.drawCircle(w * .30, h * .35, hl * .55, P("#ffffff", .85))
            c.restore()
        else:
            up = -1 if hp > 0 else 1
            if h <= .022 and abs(hp) < .3:
                up = .35
            q = quad((x - .125 * k + gx, ey + gy + (.045 if up < 0 else -.02)), (x + gx, ey + gy + up * .12), (x + .125 * k + gx, ey + gy + (.045 if up < 0 else -.02)))
            c.drawPath(q, P(INK, 1, .068))
        if L.get("lips"):        # lashes
            for m in range(2):
                a0 = .35 + .55 * m
                ax, ay = x + gx + sg * math.cos(a0) * w, ey + gy - math.sin(a0) * max(h, .03)
                c.drawLine(ax, ay, ax + sg * .075, ay - .03 - .035 * m, P(INK, 1, .034))
        # welling + tears
        if e["well"] > .02 and abs(hp) < .5:
            sh = .5 + .5 * math.sin(t * 7 + sg)
            q = quad((x - w * 1.05, ey + h * .62), (x, ey + h * 1.42), (x + w * 1.05, ey + h * .62))
            c.drawPath(q, P("#7cc8ff", .95 * e["well"], .062))
            c.drawPath(q, P("#ffffff", .75 * e["well"] * (.4 + .6 * sh), .022))
        if e["tear"] > .02:
            tx = x + sg * .055
            y0, y1 = ey + .13, .98
            s1 = skia.Path()
            s1.moveTo(tx, y0)
            s1.cubicTo(tx + sg * .05, y0 + .25, tx + sg * .06, y0 + .5, tx + sg * .0, y1 - .12)
            c.drawPath(s1, P("#8fd3ff", .55 * e["tear"], .085))
            c.drawPath(s1, P("#ffffff", .5 * e["tear"], .028))
            for q0 in (0, .5):
                u = (t * .75 + q0 + (.27 if sg > 0 else 0)) % 1
                tear_drop(c, tx + sg * .05 * math.sin(u * math.pi), lerp(y0, y1 + .10, u * u), .062 * k, e["tear"] * (1 - ss(u, .86, 1)))
        # brows
        by = ey - .33 - e["by"] * .13
        an = sg * math.radians(22 * e["ba"])
        bx = x + sg * .01
        l = .145 * k
        thick = .062 if L["hair"] != "tudung" else .052
        c.drawLine(bx - math.cos(an) * l, by - math.sin(an) * l, bx + math.cos(an) * l, by + math.sin(an) * l, P(L.get("browcol", INK), 1, thick))
        if L.get("aged"):                    # age: soft lines under and beside the eyes, and from nose to mouth
            g = L["aged"]
            c.drawPath(quad((x - .10 * k, ey + .225), (x + sg * .02, ey + .27), (x + .11 * k, ey + .215)), P("#a98d78", .75 * g, .030))
            if not far:
                for m in (-1, 1):
                    c.drawLine(x + sg * .185, ey + .02 + m * .035, x + sg * .265, ey + .02 + m * .085, P("#a98d78", .75 * g, .030))
            if not L.get("moust"):
                c.drawPath(quad((cx + sg * .17 * ct, ey + .25), (cx + sg * .27 * ct, ey + .27), (cx + sg * .345 * ct, ey + .36)), P("#a98d78", .7 * g, .030))
    # mouth
    mx, my = tr * .39, .47 + nod * .13
    mw = e["mw"] * (1 - .18 * abs(tr))
    cv = e["mc"]
    mo = max(e["mo"], talk)
    if mo > .05:
        hgt = .30 * mo
        mw2 = mw * (.62 + .25 * abs(cv)) * (1 - .25 * talk)
        p = skia.Path()
        k = cv * .12
        p.moveTo(mx - mw2, my - k)
        p.quadTo(mx, my - k + cv * .05 - hgt * (.55 if cv < 0 else .15), mx + mw2, my - k)
        p.quadTo(mx + mw2 * .55, my + hgt * 1.25, mx, my + hgt * 1.2)
        p.quadTo(mx - mw2 * .55, my + hgt * 1.25, mx - mw2, my - k)
        p.close()
        c.drawPath(p, P(L.get("lips", "#8e2f3c") if not L.get("lips") else "#7a1226"))
        c.save()
        c.clipPath(p, doAntiAlias=True)
        c.drawOval(skia.Rect.MakeLTRB(mx - mw2 * .6, my + hgt * .55, mx + mw2 * .6, my + hgt * 1.7), P("#ff8f98"))
        c.restore()
        c.drawPath(p, P(L.get("lips", INK), 1, .055 if not L.get("lips") else .07))
    else:
        d = cv * .17
        sm = e["smirk"] * .09
        q = quad((mx - mw, my - d * .55 + sm * .4), (mx, my + d), (mx + mw, my - d * .55 - sm))
        c.drawPath(q, P(L.get("lips", INK), 1, .062 if not L.get("lips") else .095))
    if e["sweat"] > .02:
        u = (t * .45) % 1
        tear_drop(c, cx - (1 if tr >= 0 else -1) * .62, -.52 + u * .5, .075, e["sweat"] * (1 - ss(u, .7, 1)))


def hairline(tr, top, back=.42, front=-.18):
    """Hair cap: skull arc closed with a hairline that shifts with the head turn."""
    yl = lerp(front if tr < 0 else .02, back, max(0, tr)) if tr >= 0 else lerp(.02, front, -tr)
    yr = lerp(.02, back, max(0, -tr)) if tr <= 0 else lerp(.02, front, tr)
    return yl, yr


def head(c, j, p, L, e, t, bl, talk):
    tr, r = j.turn, j.r
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha)
    c.scale(r, r)
    kind = L["hair"]
    ow = OUT / R
    hc = L.get("haircol", "#2b2421")
    sway = p["sway"] * .012
    sk = P(shader=lin((-.6, -.9), (.5, 1), ["#fffdf8", SKIN, "#f3dfcf"], [0, .6, 1]))
    if kind == "tudung":
        col, dk, lt = L["tudung"], shade(L["tudung"], -.22), shade(L["tudung"], .28)
        o = tr * .10
        # drape over shoulders
        p1 = skia.Path()
        p1.moveTo(-1.10 + o, -.15)
        p1.cubicTo(-1.22 + o, .45, -1.05, .95, -.98 + sway, 1.42)
        p1.cubicTo(-.62 + sway, 1.62, -.30 + sway, 1.98, .06 - o + sway * 1.6, 2.06)
        p1.cubicTo(.42 + sway, 1.98, .66 + sway, 1.62, .98 + sway, 1.42)
        p1.cubicTo(1.05, .95, 1.22 + o, .45, 1.10 + o, -.15)
        p1.close()
        shape(c, p1, col, INK, ow)
        c.save()
        c.clipPath(p1, doAntiAlias=True)
        for k, (x0, x1) in enumerate(((-.50, -.62), (.52, .58), (-.05, -.10), (.22, .30))):
            q = skia.Path()
            q.moveTo(x0 + tr * .2, .95)
            q.quadTo(x0 * 1.1 + tr * .1, 1.35, x1 + sway, 1.85)
            c.drawPath(q, P(dk, .55, .05))
        c.drawPath(poly([(-1.4, .2), (-.75, .7), (-.62, 2.2), (-1.4, 2.2)]) if tr >= 0 else poly([(1.4, .2), (.75, .7), (.62, 2.2), (1.4, 2.2)]), P(dk, .35))
        c.restore()
        # dome
        dm = skia.Path()
        dm.moveTo(-1.13 + o * .6, .25)
        dm.cubicTo(-1.24 + o * .4, -.62, -.70 - tr * .10, -1.20, -tr * .06, -1.18)
        dm.cubicTo(.70 - tr * .10, -1.20, 1.24 + o * .4, -.62, 1.13 + o * .6, .25)
        dm.cubicTo(1.10, .85, .60 + tr * .2, 1.22, tr * .26, 1.23)
        dm.cubicTo(-.60 + tr * .2, 1.22, -1.10, .85, -1.13 + o * .6, .25)
        dm.close()
        shape(c, dm, col, INK, ow, shader=lin((-.5, -1), (.4, 1.2), [lt, col, dk], [0, .45, 1]))
        # face opening
        fx, fw = tr * .24, .84 - .10 * abs(tr)
        fo = skia.Path()
        fo.addOval(skia.Rect.MakeLTRB(fx - fw, -.80, fx + fw, .93))
        c.drawPath(fo, sk)
        c.save()
        c.clipPath(fo, doAntiAlias=True)
        q = quad((fx - fw - .1, -.42), (fx, -.98), (fx + fw + .1, -.42))
        c.drawPath(q, P(dk, 1, .16))
        c.restore()
        c.drawPath(fo, P(INK, 1, ow * .72))
        # fold lines on the dome
        s0 = -1 if tr >= 0 else 1
        c.drawPath(quad((s0 * .62, -.78), (s0 * 1.02, -.2), (s0 * .96, .42)), P(dk, .6, .045))
        face(c, tr, p["nod"], e, t, L, bl, talk)
    else:
        if kind == "pig":
            for sg in (-1, 1):
                far = (sg > 0) == (tr > 0)
                bx = sg * (.98 - .12 * abs(tr) * (1 if far else -.3)) - tr * .12
                an = math.degrees(sway * 3) * 1 + sg * 6
                c.save()
                c.translate(bx, -.30)
                c.rotate(-sg * 24 + an + p["sway"] * 1.2)
                q = skia.Path()
                q.moveTo(0, -.12)
                q.cubicTo(sg * .52, -.10, sg * .58, .55, sg * .20, 1.02)
                q.cubicTo(sg * .02, .80, -sg * .16, .45, 0, -.12)
                shape(c, q, hc, INK, ow * .8)
                c.restore()
        if kind == "long":
            pass  # back hair is drawn behind the body
        if kind in ("short", "slick"):            # ears peeking out when (nearly) frontal
            for sg in (-1, 1):
                if abs(tr) <= .45 or (sg > 0) == (tr > 0):
                    xe = sg * (1.02 - .16 * max(0, sg * tr))
                    c.drawOval(skia.Rect.MakeLTRB(xe - .13, -.04, xe + .13, .30), P(SKIN))
                    c.drawOval(skia.Rect.MakeLTRB(xe - .13, -.04, xe + .13, .30), P(INK, 1, ow * .8))
        c.drawCircle(0, 0, 1, sk)
        c.drawCircle(0, 0, 1, P(INK, 1, ow))
        # ear on the near side
        if abs(tr) > .45 and kind in ("short", "slick"):
            ex_ = -math.copysign(math.cos(abs(tr) * 1.08), tr)
            c.drawOval(skia.Rect.MakeLTRB(ex_ - .11, -.02, ex_ + .11, .30), P(SKIN))
            c.drawOval(skia.Rect.MakeLTRB(ex_ - .11, -.02, ex_ + .11, .30), P(INK, 1, ow * .7))
        face(c, tr, p["nod"], e, t, L, bl, talk)
        if kind == "short":
            yl, yr = hairline(tr, 0)
            q = skia.Path()
            q.moveTo(-1.02, yl)
            q.cubicTo(-1.12, -.72, -.62, -1.16, -.05, -1.14)
            q.cubicTo(.60, -1.18, 1.12, -.72, 1.02, yr)
            m = tr * .30
            if L.get("cap"):                 # hair shows only beside the ears
                q.cubicTo(.92, yr - .30, .84, -.50, .58, -.66)
                q.lineTo(-.58, -.66)
                q.cubicTo(-.84, -.50, -.92, yl - .30, -1.02, yl)
            else:
                q.cubicTo(.92, yr - .30, .80 + m * .2, -.44, .58 + m * .4, -.50)
                q.lineTo(.40 + m * .5, -.36)
                q.lineTo(.22 + m * .6, -.56)
                q.lineTo(-.02 + m * .6, -.40)
                q.lineTo(-.22 + m * .6, -.58)
                q.lineTo(-.48 + m * .5, -.42)
                q.cubicTo(-.80 + m * .2, -.44, -.92, yl - .30, -1.02, yl)
            q.close()
            shape(c, q, hc, INK, ow * .8)
            if not L.get("cap"):             # tuft
                tf = skia.Path()
                tf.moveTo(-.16, -1.10)
                tf.quadTo(-.10 - tr * .1, -1.42, .16 + tr * .1, -1.44)
                tf.quadTo(.06, -1.26, .18, -1.08)
                shape(c, tf, hc, INK, ow * .8)
            c.drawPath(quad((-.52, -.92), (-.1, -1.05), (.3, -.96)), P(L.get("hairlight", "#6a5a52"), .8, .05))
        elif kind == "slick":
            yl, yr = hairline(tr, 0)
            hc = "#1b1a20"
            q = skia.Path()
            q.moveTo(-1.02, yl + .05)
            q.cubicTo(-1.18, -.70, -.80, -1.24, -.05, -1.28)
            q.cubicTo(.72, -1.34, 1.16, -.86, 1.02, yr + .05)
            q.cubicTo(.96, yr - .25, .90, -.46, .70, -.62)
            q.cubicTo(.30, -.74, -.30, -.74, -.70, -.62)
            q.cubicTo(-.90, -.46, -.96, yl - .25, -1.02, yl + .05)
            q.close()
            shape(c, q, hc, INK, ow * .8)
            for k in range(3):
                c.drawPath(quad((-.62 + k * .42, -.74), (-.52 + k * .42, -1.05), (-.28 + k * .40, -1.16)), P("#8d8a96", .85, .04))
        elif kind == "long":
            q = skia.Path()
            q.moveTo(-1.04, .30)
            q.cubicTo(-1.20, -.70, -.66, -1.22, 0, -1.19)
            q.cubicTo(.66, -1.22, 1.20, -.70, 1.04, .30)
            m = tr * .26
            q.cubicTo(.98, -.05, .92, -.34, .34 + m, -.66)
            q.cubicTo(.10 + m, -.28, -.50 + m * .6, -.12, -.86, .02)
            q.cubicTo(-.95, .10, -1.0, .18, -1.04, .30)
            q.close()
            shape(c, q, hc, INK, ow * .8)
            c.drawPath(quad((-.60, -.72), (-.1, -1.02), (.42, -.88)), P(shade(hc, .3), .9, .06))
            for sg in (-1, 1):
                x = sg * .94 - tr * .10
                c.drawCircle(x, .52, .075, P(L["earring"]))
                c.drawCircle(x, .52, .075, P(INK, 1, .035))
        elif kind == "pig":
            m = tr * .24
            q = skia.Path()
            q.moveTo(-1.02, .02)
            q.cubicTo(-1.12, -.72, -.62, -1.16, 0, -1.14)
            q.cubicTo(.62, -1.16, 1.12, -.72, 1.02, .02)
            q.cubicTo(.96, -.22, .86, -.34, .70 + m * .3, -.36)
            q.quadTo(.45 + m, -.24, .30 + m, -.42)
            q.quadTo(.08 + m, -.24, -.10 + m, -.42)
            q.quadTo(-.34 + m, -.24, -.52 + m * .6, -.40)
            q.cubicTo(-.84, -.36, -.96, -.22, -1.02, .02)
            q.close()
            shape(c, q, hc, INK, ow * .8)
            c.drawLine(m * .3, -1.12, m * .8, -.74, P("#7a6660", .7, .035))
            for sg in (-1, 1):
                far = (sg > 0) == (tr > 0)
                bx = sg * (.98 - .12 * abs(tr) * (1 if far else -.3)) - tr * .12
                for a in (-1, 1):
                    q = skia.Path()
                    q.moveTo(bx, -.36)
                    q.cubicTo(bx + a * .10, -.62, bx + a * .34, -.60, bx + a * .30, -.36)
                    q.cubicTo(bx + a * .34, -.14, bx + a * .10, -.12, bx, -.36)
                    shape(c, q, L["ribbon"], INK, ow * .6)
                c.drawCircle(bx, -.36, .07, P(L["ribbon"]))
                c.drawCircle(bx, -.36, .07, P(INK, 1, .035))
        if L.get("moust"):
            mx = tr * .39
            q = skia.Path()
            q.moveTo(mx - .30, .37)
            q.quadTo(mx - .14, .24, mx, .32)
            q.quadTo(mx + .14, .24, mx + .30, .37)
            q.quadTo(mx + .14, .39, mx, .37)
            q.quadTo(mx - .14, .39, mx - .30, .37)
            c.drawPath(q, P(L["moust"] if isinstance(L["moust"], str) else "#1b1a20"))
            if isinstance(L["moust"], str):
                c.drawPath(q, P(INK, .55, .022))
        if L.get("specs"):
            clear_glasses(c, tr, p["nod"])
        if L.get("glasses") and not p.get("noglass"):
            gy = -.02 + p["nod"] * .2 - p.get("gl", 0) * .52
            ct = math.cos(tr * .95)
            for sg in (-1, 1):
                x = tr * .36 + sg * .36 * ct
                g = skia.Path()
                g.addRoundRect(skia.Rect.MakeLTRB(x - .27 * ct ** .5, gy - .17, x + .27 * ct ** .5, gy + .19), .14, .16)
                c.drawPath(g, P("#15141a"))
                c.drawPath(g, P("#d8aa3c", 1, .05))
                c.drawLine(x - .12, gy + .08, x + .04, gy - .10, P("#ffffff", .65, .05))
            c.drawLine(tr * .36 - .1 * ct, gy - .03, tr * .36 + .1 * ct, gy - .03, P("#d8aa3c", 1, .05))
            sx = tr * .36 - math.copysign(.60, tr) * ct
            c.drawLine(sx, gy - .03, -math.copysign(.46, tr), gy + .02, P("#d8aa3c", 1, .05))
        if L.get("helmet"):
            hm = L["helmet"]
            q = skia.Path()
            q.moveTo(-1.10, -.34)
            q.cubicTo(-1.12, -1.10, -.55, -1.46, 0, -1.46)
            q.cubicTo(.55, -1.46, 1.12, -1.10, 1.10, -.34)
            q.close()
            shape(c, q, hm, INK, ow, shader=lin((-.5, -1.4), (.6, -.3), [shade(hm, .45), hm, shade(hm, -.15)], [0, .45, 1]))
            c.drawPath(quad((-.22 + tr * .18, -1.44), (-.26 + tr * .30, -.9), (-.24 + tr * .34, -.36)), P(shade(hm, -.25), .9, .05))
            c.drawPath(quad((.22 + tr * .18, -1.44), (.26 + tr * .30, -.9), (.24 + tr * .34, -.36)), P(shade(hm, -.25), .9, .05))
            br = skia.Path()
            br.addRoundRect(skia.Rect.MakeLTRB(-1.22 + min(0, tr) * .22, -.46, 1.22 + max(0, tr) * .22, -.27), .1, .1)
            shape(c, br, hm, INK, ow)
        if L.get("cap"):
            cap_draw(c, tr, L["cap"], L.get("capcol"), ow)
    if kind == "tudung" and L.get("specs"):
        clear_glasses(c, tr, p["nod"])
    if L.get("beard"):
        beard(c, tr, p["nod"], e, talk, L)
    if L.get("crown"):
        crown(c, tr)
    c.restore()


def beard(c, tr, nod, e, talk, L):
    """A trimmed full beard that leaves the mouth free, and, without a cap, the wave of hair that goes with it."""
    col = L["beard"]
    mx, my = tr * .39, .47 + nod * .13
    op = max(e["mo"], talk)
    low = max(my + .105 + .07 * max(0, e["mc"]), my + .375 * op + .07)              # stays clear of the open mouth
    q = skia.Path()
    q.moveTo(-1.02, -.02)
    q.cubicTo(-.93, .34, -.74 + tr * .2, .56, mx - .33, my - .02)
    q.quadTo(mx - .26, my - .17, mx, my - .135)
    q.quadTo(mx + .26, my - .17, mx + .33, my - .02)
    q.cubicTo(.74 + tr * .2, .56, .93, .34, 1.02, -.02)
    q.lineTo(1.2, 1.2)
    q.lineTo(-1.2, 1.2)
    q.close()
    hole = skia.Path()
    hole.moveTo(mx - .27, my - .055)
    hole.quadTo(mx, my - .10, mx + .27, my - .055)
    hole.quadTo(mx + .30, low - .10, mx, low)
    hole.quadTo(mx - .30, low - .10, mx - .27, my - .055)
    hole.close()
    c.save()
    k = skia.Path()
    k.addCircle(0, 0, .955)
    c.clipPath(k, doAntiAlias=True)
    c.clipPath(hole, skia.ClipOp.kDifference, True)
    c.drawPath(q, P(col, .93))
    c.restore()
    if L.get("cap"):
        return
    f = 1 if tr >= 0 else -1
    q = skia.Path()
    q.moveTo(-.99 * f, -.06)
    q.cubicTo(-1.20 * f, -.74, -.78 * f, -1.27, -.14 * f, -1.30)
    q.cubicTo(.18 * f, -1.60, .98 * f, -1.54, 1.00 * f, -.98)
    q.cubicTo(1.00 * f, -.72, .86 * f, -.60, .64 * f, -.62)
    q.cubicTo(.26 * f, -.86, -.22 * f, -.86, -.62 * f, -.60)
    q.cubicTo(-.84 * f, -.46, -.92 * f, -.26, -.99 * f, -.06)
    q.close()
    shape(c, q, col, INK, OUT / R * .8)
    for a, b, w in (((-.52, -.80), (.30, -1.30), .92), ((-.30, -.92), (.40, -1.38), .82), ((.10, -.92), (.62, -1.22), .86)):
        c.drawPath(quad((a[0] * f, a[1]), ((a[0] + b[0]) / 2 * f, b[1] - .02), (w * f, -.90)), P("#6b5a52", .75, .035))


def crown(c, tr):
    """A bride's small golden crown on the scarf."""
    o = tr * .16
    q = skia.Path()
    q.moveTo(-.66 + o, -.93)
    for i in range(5):
        x = -.66 + o + i * .33
        q.lineTo(x + .02, -1.20 - .13 * (i == 2) - .05 * (i in (1, 3)))
        q.lineTo(x + .165, -1.02 - .10 * (1 - abs(i - 1.5) / 2.5)) if i < 4 else None
    q.lineTo(.66 + o, -.93)
    q.quadTo(o, -1.13, -.66 + o, -.93)
    q.close()
    shape(c, q, "#ffd25e", INK, .06)
    for i in range(5):
        c.drawCircle(-.64 + o + i * .33, -1.20 - .13 * (i == 2) - .05 * (i in (1, 3)), .05, P("#ffffff"))


def clear_glasses(c, tr, nod):
    """Reading glasses: thin round frames, the eyes stay visible."""
    gy, ct = .03 + nod * .22, math.cos(tr * .95)
    for sg in (-1, 1):
        x, w = tr * .36 + sg * .335 * ct, .215 * ct ** .4
        r = skia.Rect.MakeLTRB(x - w, gy - .205, x + w, gy + .215)
        c.drawOval(r, P("#dff1ff", .28))
        c.drawOval(r, P("#5b5560", 1, .042))
    c.drawLine(tr * .36 - .125 * ct, gy - .02, tr * .36 + .125 * ct, gy - .02, P("#5b5560", 1, .042))
    sx = tr * .36 - (1 if tr >= 0 else -1) * .55 * ct
    c.drawLine(sx, gy - .03, -(1 if tr >= 0 else -1) * (.66 if abs(tr) > .45 else .92), gy - .05, P("#5b5560", 1, .042))


def cap_draw(c, tr, kind, col, ow):
    """songkok: black velvet cap with a flat top. jerami: the wide straw hat of a gardener. kopiah: soft white cap."""
    q = skia.Path()
    if kind == "songkok":
        col, o = col or "#25232b", tr * .05
        q.moveTo(-1.02, -.44)
        q.cubicTo(-1.01, -.72, -.95 + o, -.98, -.87 + o, -1.18)
        q.cubicTo(-.40 + o, -1.33, .40 + o, -1.33, .87 + o, -1.18)
        q.cubicTo(.95 + o, -.98, 1.01, -.72, 1.02, -.44)
        q.quadTo(0, -.66, -1.02, -.44)
        q.close()
        shape(c, q, col, INK, ow, shader=lin((-.8, -1.3), (.9, -.4), [shade(col, .26), col, shade(col, -.2)], [0, .5, 1]))
        c.drawPath(quad((-.79 + o, -1.145), (0 + o, -1.05), (.79 + o, -1.145)), P(shade(col, .30), .8, .035))
    elif kind == "jerami":
        c.translate(0, -.10)                 # high enough to leave the brows free
        col, o = col or "#e6c27a", tr * .10
        q.moveTo(-.80 + o, -.62)
        q.cubicTo(-.84 + o, -1.16, -.62 + o, -1.50, -.20 + o, -1.46)
        q.quadTo(o, -1.38, .20 + o, -1.46)
        q.cubicTo(.62 + o, -1.50, .84 + o, -1.16, .80 + o, -.62)
        q.close()
        shape(c, q, col, INK, ow, shader=lin((-.6, -1.5), (.8, -.5), [shade(col, .30), col, shade(col, -.20)], [0, .5, 1]))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        for i in range(4):
            c.drawPath(quad((-.9 + o, -1.20 + i * .15), (o, -1.32 + i * .16), (.9 + o, -1.20 + i * .15)), P(shade(col, -.30), .75, .028))
        c.drawPath(quad((-.9 + o, -.74), (o, -.86), (.9 + o, -.74)), P("#7a4a34", 1, .17))
        c.restore()
        b = skia.Path()
        b.moveTo(-1.66 + o * 1.6, -.50)
        b.cubicTo(-1.10 + o, -.88, 1.10 + o, -.88, 1.66 + o * 1.6, -.50)
        b.cubicTo(1.20 + o, -.30, -1.20 + o, -.30, -1.66 + o * 1.6, -.50)
        b.close()
        shape(c, b, col, INK, ow, shader=lin((-1.6, -.8), (1.6, -.3), [shade(col, .28), col, shade(col, -.22)], [0, .5, 1]))
        c.drawPath(quad((-1.34 + o * 1.4, -.52), (o, -.38), (1.34 + o * 1.4, -.52)), P(shade(col, -.34), .8, .03))
        c.drawPath(quad((-1.1 + o * 1.4, -.60), (o, -.50), (1.1 + o * 1.4, -.60)), P(shade(col, -.34), .6, .026))
        c.translate(0, .10)
    else:
        col = col or "#f6f3ea"
        q.moveTo(-1.05, -.36)
        q.cubicTo(-1.10, -.98, -.60, -1.30, 0, -1.30)
        q.cubicTo(.60, -1.30, 1.10, -.98, 1.05, -.36)
        q.quadTo(0, -.58, -1.05, -.36)
        q.close()
        shape(c, q, col, INK, ow, shader=lin((-.5, -1.3), (.6, -.4), ["#ffffff", col, shade(col, -.12)], [0, .5, 1]))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        for y in (-.62, -.78):
            c.drawPath(quad((-1.2, y + .22), (0, y), (1.2, y + .22)), P(shade(col, -.22), .8, .03))
        c.restore()


def back_hair(c, j, p, L):
    if L["hair"] != "long":
        return
    hc = L["haircol"]
    c.save()
    c.translate(*j.head)
    c.rotate(j.ha * .6)
    c.scale(j.r, j.r)
    sw = p["sway"] * .02
    tr = j.turn
    q = skia.Path()
    q.moveTo(-1.05, -.2)
    q.cubicTo(-1.40, .5, -.98, .95, -1.32 + sw, 1.55)
    q.cubicTo(-1.40 + sw, 2.05, -1.0 + sw, 2.30, -.62 + sw - tr * .1, 2.36)
    q.cubicTo(-.1 + sw, 2.5, .4 + sw, 2.45, .70 + sw - tr * .1, 2.30)
    q.cubicTo(1.18 + sw, 2.12, 1.36 + sw, 1.90, 1.20 + sw, 1.45)
    q.cubicTo(1.02, .95, 1.40, .5, 1.05, -.2)
    q.close()
    shape(c, q, hc, INK, OUT / R)
    for x in (-.85, .8, -.45, .4):
        c.drawPath(quad((x, .6), (x * 1.35, 1.3), (x + sw, 2.1)), P(shade(hc, .25), .7, .05))
    c.restore()


# ---------------------------------------------------------------- public
def sampin(c, j):
    """A groom's golden cloth round the hips, over the trousers."""
    s, n, u = j.s, j.nrm, j.up
    at = lambda x, y: (j.hip[0] + n[0] * x * s - u[0] * y * s, j.hip[1] + n[1] * x * s - u[1] * y * s)
    q = poly([at(-27, -20), at(27, -20), at(35, 66), at(-35, 66)])
    c.drawPath(q, P(shader=lin(at(-30, 0), at(32, 0), ["#b57d22", "#f2c75a", "#b57d22"], [0, .5, 1])))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    for i in range(-3, 4):
        c.drawLine(*at(i * 13, -24), *at(i * 16, 70), P("#8a5a16", .55, 3))
    for y in (-2, 20, 42):
        c.drawLine(*at(-44, y), *at(44, y), P("#fff0b8", .75, 4))
    c.restore()
    c.drawPath(q, P(INK, 1, 5.2 * s))


def person(c, look, p, e=NEUTRAL, t=0.0, seed=0, talk=0.0, mid=None, held_b=None, held_f=None, over=None, under=None):
    """Draw one complete stickman. Hooks receive (canvas, joints):
    held_b: behind body in the back hand, mid: between body and head, held_f: in the front hand (under the hand),
    over: after everything."""
    L = LOOKS[look] if isinstance(look, str) else look
    b = p["breathe"]
    p = dict(p)
    if p["seat"]:
        p["hip"] = .10 if p["seat"] == "simpuh" else .07
    if b:
        p["hy"] = p["hy"] + 1.6 * math.sin(2 * math.pi * (t * .27 + seed * .31)) * b
    j = solve(p, L.get("headk", 1.0))
    s, f = j.s, j.f
    if under:
        under(c, j)
    back_hair(c, j, p, L)
    if held_b:
        held_b(c, j)
    arm(c, j.sB, j.eB, j.hB, s, L, False)
    if p["seat"] is None:
        leg(c, j.pB, j.kB, j.fB, s, f, L, False, p["fp"][1])
        leg(c, j.pF, j.kF, j.fF, s, f, L, True, p["fp"][0])
    c.drawLine(*j.sh, *j.head, P(INK, 1, LIMB * s))
    if L["top"] == "tee":
        torso_tee(c, j, L, t)
        if p["seat"] == "sila":
            seat_legs(c, j, p, L)
    elif L["top"] == "suit":
        torso_suit(c, j, L, t)
    elif L["top"] == "dress":
        (seat_dress if p["seat"] == "simpuh" else torso_dress)(c, j, p, L, t)
    elif L["top"] == "gown":
        torso_gown(c, j, p, L, t)
    if L.get("sampin"):
        sampin(c, j)
    if L.get("towel"):
        towel(c, j, L)
    if mid:
        mid(c, j)
    raised = p.get("armtop")
    if raised is None:                     # hands held high (or in front of the tudung's drape) go on top of the head
        near = L["hair"] == "tudung" and abs(j.hF[0] - j.head[0]) < 80 * s
        raised = j.hF[1] < j.sh[1] + (86 if near else 34) * s
    if held_f and not raised:
        held_f(c, j)
    arm(c, j.sF, j.eF, j.hF, s, L, True)
    bl = blink(t, seed) if abs(e["happy"]) < .5 else 1.0
    head(c, j, p, L, e, t, bl, talk)
    if raised:
        if held_f:
            held_f(c, j)
        arm_top(c, j, L)
    if over:
        over(c, j)
    if TRACE is not None:
        TRACE.append(("person", c.getTotalMatrix(), look if isinstance(look, str) else "?", seed, j, p))
    return j
