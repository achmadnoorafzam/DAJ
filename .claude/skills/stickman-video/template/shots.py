"""One function per shot of PLAN: shot(c, t, d, A)
   t = seconds since the shot began, d = its length, A = times of lines and words inside this shot:
   A.w("n01", "sibuk") when the word is spoken, A.s("n01") / A.e("n01") start / end of the line, A.talk("m01", t) mouth."""
from acting import *


PHONE = held(lambda k, x, y, s=1, ang=0: phone(k, x + 4, y - 14, .95, ang, .25), ang=-6)
BENCH = 430                                      # middle of the bench (pangkin) in front of the mother's house


def yard(c, t, cx, cy, z, mood="night"):
    """In front of the mother's house: one place, used in five shots, so it always looks the same."""
    kampung(c, mood, cx, cy, z, t)
    with cam(c, cx, cy, z):
        if mood == "night":
            lamp_light(c, 130, 1236, 590)
            street_lamp(c, 130, 1236, 590)
        bench(c, BENCH, GY - 98, 430)


# ---------------------------------------------------------------- 1. hook: two places, one phone call
def call(c, t, d, A):
    ta, tb = A.w("n01", "Dan"), A.w("n01", "sibuk")
    full(c, "#141a2e")

    def her(q):
        with layer(q, cf=WARMT):
            hut(q, 560, 930, 1.5, t)
            with cam(q, 560, 930, 1.5):
                m = Actor("mother", 545, f=1, e=SMILE).hands(-2, -1, F=EAR, bend=-1).hold("F", PHONE)
                m.feel(ta + .3, SOFT).feel(tb, SAD).body(tb, tb + .5, nod=.5)
                m.draw(q, t)

    def him(q):
        with layer(q, cf=COLDT):
            mansion(q, 540, 905, 1.5, t)
            with cam(q, 540, 905, 1.5):
                s = Actor("man", 575, f=-1, e=NEUTRAL, nod=.25).hands(-2, -1, F=(58, 20)).hold("F", held(phone, 0, -16, ang=-12))
                s.feel(ta, COLD).hands(ta + .5, ta + .9, B=(62, 22)).hands(ta + 1.1, ta + 1.6, B="rest")     # reads the name, taps "reject"
                s.hands(tb, tb + .5, F="rest").body(tb, tb + .5, nod=0)
                s.draw(q, t)
    strip(c, 150, 560, 1, -1, her)
    strip(c, 750, 560, prog(t, .35, .80), 1, him)
    vignette(c, .35)


def mother(c, t, d, A):
    te = A.e("m01")
    cx, cy, z = push(t, d, 560, (1.75, 1.95), shake=.5)
    with layer(c, cf=WARMT):
        hut(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            m = (Actor("mother", 540, f=1, e=SMILE).hands(-2, -1, F=EAR, bend=-1).hold("F", PHONE)
                 .feel(A.w("m01", "cuma"), ex(mc=.5, mw=.3, ba=.6, well=.7, blush=.5))
                 .hands(te + .05, te + .60, F=(46, 62), bend=1).body(te, te + .5, nod=.7).feel(te + .1, SAD))
            m.draw(c, t, A.talk("m01", t))
    vignette(c, .55)


# ---------------------------------------------------------------- 2. title
def title(c, t, d, A):
    z = lerp(1.0, 1.06, t / d)
    yard(c, t, 540, 960, z)
    with cam(c, 540, 960, z):
        Actor("mother", 340, f=1, e=SOFT).sit(-3, -2).hands(-2, -1, F=(52, 80), B=(46, 84)).draw(c, t)
    full(c, "#0b1020", .30)
    title_words(c, t, ["MAK MASIH", "TUNGGU"], "Kisah seorang anak yang terlalu sibuk", y=640, t0=.15)
    vignette(c, .6)


# ---------------------------------------------------------------- 3. the silent phone, and the drive home
def silent(c, t, d, A):
    tl = A.w("n02", "telefon")
    cx, cy, z = push(t, d, (520, 590), (1.40, 1.65), seed=3)
    with layer(c, cf=COLDT):
        mansion(c, cx, cy, z, t)
        with cam(c, cx, cy, z):
            clock_face(c, 600, 640, 46, 10.9 + t / 60)
            s = (Actor("man", 470, f=1, e=NEUTRAL).hands(tl - .5, tl, F=(56, 26)).hold("F", held(phone, 0, -16, ang=12))
                 .body(tl - .3, tl + .2, nod=.55).feel(tl + .4, ex(by=.35, ba=.5, mc=-.2, mw=.22))
                 .body(d - 1.0, d - .7, nod=0).feel(d - 1.0, SHOCK).rest(d - .9, d - .5).walk(d - .75, d + 1.2, 1050))
            s.draw(c, t)
    vignette(c, .55)


def drive(c, t, d, A):
    x = 1560 - 430 * t                           # the car crosses the picture, the camera follows more slowly
    cx, cy, z = lerp(720, 400, t / d), camy(1.25), 1.25
    kampung(c, "night", cx, cy, z, t, house=False)
    with cam(c, cx, cy, z):
        lamp_light(c, 330, 1236, 640)
        street_lamp(c, 330, 1236, 640)
        car(c, x, 1318, 1.0, -1, -(1560 - x) / 52, lights=.9)
    vignette(c, .5)


# ---------------------------------------------------------------- 4. she fell asleep waiting
def waiting():
    """The mother asleep on her bench, the phone pressed to her chest."""
    return (Actor("mother", 340, f=1, e=SLEEP).sit(-3, -2).body(-2, -1, nod=.8, tilt=7)
            .hands(-2, -1, F=(26, 40), B=(30, 48)))


def asleep(c, t, d, A):
    cx, cy, z = push(t, d, (620, 480), (1.3, 1.6), seed=5)
    yard(c, t, cx, cy, z)
    with cam(c, cx, cy, z):
        with layer(c, cf=NIGHT):
            waiting().hold("F", held(phone, 4, -6, ang=20), where="mid").draw(c, t)
            s = Actor("man", 1100, f=-1, e=SHOCK).walk(-.2, 1.7, 655).feel(1.6, HURT).hands(2.0, 2.5, F=(42, -40)).body(1.9, 2.4, nod=.4)
            s.draw(c, t)
    vignette(c, .55)


def sorry(c, t, d, A):
    tb, tm = A.w("s01", "balik"), A.w("s01", "Maafkan")
    cx, cy, z = push(t, d, (480, 500), (1.6, 1.75), seed=7)
    down = tb + .75                              # she puts the phone aside: she does not need it any more
    yard(c, t, cx, cy, z)
    with cam(c, cx, cy, z):
        with layer(c, cf=NIGHT):
            if t >= down:
                phone(c, 300, 1150, .95, 80, .2)
            m = (waiting().hold("F", held(phone, 4, -6, ang=20), t1=down, where="mid")
                 .feel(tb - .1, ex(by=.4, mc=.1, mw=.2)).body(tb - .1, tb + .3, nod=-.1, tilt=0).feel(tb + .6, ex(mc=.7, mw=.34, ba=.5, well=1, blush=.6))
                 .hands(tb + .35, down, F=Wd(300, 1152)).sit(tb + .85, tb + 1.7, down=False).hands(tb + .95, tb + 1.7, F=(74, 58), B=(68, 66)))
            s = (Actor("man", 655, f=-1, e=CRY, nod=.4).hands(-2, -1, F=(42, -40)).hands(.1, .5, F="rest")
                 .walk(tm, tm + .8, 580).hands(tm + .5, tm + 1.0, F=(74, 66), B=(70, 74)))
            m.draw(c, t)
            s.draw(c, t, A.talk("s01", t))
    vignette(c, .55)


def embrace(c, t, d, A):
    cx, cy, z = push(t, d, (470, 460), (1.8, 2.0), seed=8)
    yard(c, t, cx, cy, z)
    with cam(c, cx, cy, z):
        with layer(c, cf=NIGHT):
            phone(c, 300, 1150, .95, 80, .2)
            a = Actor("man", 580, f=-1, e=CRY).hands(-2, -1, F=(74, 66), B=(70, 74))
            b = Actor("mother", 340, f=1, e=ex(mc=.7, mw=.34, ba=.5, tear=.7, well=1, blush=.6)).hands(-2, -1, F=(74, 58), B=(68, 66))
            hug(c, t, .05, a, b, talk_b=A.talk("m02", t))
        glow(c, 470, 980, 520, "#ffcf8a", .22)
    vignette(c, .55)


# ---------------------------------------------------------------- 5. morning: the message
def together(c, t, d, z=(1.35, 1.55)):
    cx, cy, z = push(t, d, (470, 450), z, seed=9)
    yard(c, t, cx, cy, z, "dawn")
    with cam(c, cx, cy, z):
        s = Actor("man", 556, f=-1, e=WARM).sit(-3, -2).hands(-2, -1, F=(60, 74), B=(54, 80))
        s.hands(1.2, 1.7, F=lambda q: (66, 48 + 10 * math.sin(q * 5))).feel(1.4, LAUGH).feel(3.2, WARM)
        m = Actor("mother", 318, f=1, e=JOY).sit(-3, -2).hands(-2, -1, F=(60, 62), B=(64, 66))
        m.hold("F", held(plate, 6, -8, food="rice"), where="mid")
        s.draw(c, t)
        m.draw(c, t, tilt=3 * math.sin(t * 1.6))
        dust(c, t, 18, .6)
    vignette(c, .4)


def morning(c, t, d, A):
    together(c, t, d + 4)


def endcard(c, t, d, A):
    together(c, A.since("morning", t), A.other("morning").shot.d + d)      # the same picture goes on, the words come over it
    end_words(c, t, d, ["Telefon mak anda", "malam ini."], "Siapa yang masih ada mak?")
