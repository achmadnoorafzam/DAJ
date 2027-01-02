"""Reference sheets with Malay labels, drawn by the engine itself, so they always show how things really look.
  bash studio model <folder>"""
import math
import os
import numpy as np
import skia
from PIL import Image
from acting import *
import props
import rig
import sets
from voices import BANK

KIND = "png"                                                              # or webp: a third of the size, still without any loss
DRAWN = {}
PAPER, DARK, SOFT_INK, RED = "#f6f1e7", "#24222c", "#7b7480", "#e8604c"


class Sheet:
    def __init__(self, title, sub, w=2000, h=1300):
        self.S = skia.Surface(w, h)
        self.c, self.w, self.h = self.S.getCanvas(), w, h
        self.c.clear(0xFFF6F1E7)
        self.c.drawRect(skia.Rect.MakeWH(w, 118), P(DARK))
        text(self.c, title, 44, 76, font("Baloo2-ExtraBold", 58), "#ffffff", 1, "left")
        text(self.c, sub, w - 44, 72, font("Poppins-SemiBold", 25), "#d9d3e0", 1, "right")

    def label(self, x, y, a, b=None, align="center", col=DARK):
        text(self.c, a, x, y, font("Poppins-Bold", 25), col, 1, align)
        if b:
            text(self.c, b, x, y + 29, font("Poppins-SemiBold", 20), SOFT_INK, 1, align)

    def head(self, y, s):
        text(self.c, s, 44, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")

    def card(self, x, y, w, h, col="#ffffff"):
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 22, 22, P(col))
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 22, 22, P("#e3d9c6", 1, 3))

    def at(self, x, y, k):
        """with sheet.at(x, y, k): the scene's ground point (0, GY) comes to x, y, scaled by k."""
        return _At(self.c, x, y, k)

    def save(self, folder, name):
        """folder None: keep the picture in DRAWN instead of writing a file."""
        q = self.S.makeImageSnapshot().toarray(colorType=skia.kRGB_888x_ColorType)[..., :3]
        DRAWN[name] = q
        if folder:
            Image.fromarray(q).save(os.path.join(folder, f"{name}.{KIND}"), **({"lossless": True, "quality": 100, "method": 6} if KIND == "webp" else {"optimize": True}))
            print(os.path.join(folder, f"{name}.{KIND}"))


class _At:
    def __init__(self, c, x, y, k):
        self.c, self.v = c, (x, y, k)

    def __enter__(self):
        self.c.save()
        self.c.translate(self.v[0], self.v[1])
        self.c.scale(self.v[2], self.v[2])
        self.c.translate(0, -GY)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


CAST = [("wife", "Isteri"), ("wife_apron", "Isteri, apron"), ("hub_home", "Suami, rumah"), ("hub_site", "Suami, buruh"), ("hub_tired", "Suami, letih"),
        ("hub_shop", "Suami, niaga"), ("hub_rich", "Suami, kaya"), ("tycoon", "Lelaki kaya"), ("woman", "Perempuan lain"),
        ("girl", "Anak kecil"), ("girl_school", "Anak sekolah"), ("mother", "Ibu tua"), ("father", "Ayah tua"), ("boy", "Budak lelaki"), ("man", "Lelaki biasa"),
        ("neighbour", "Jiran / kawan"), ("doctor", "Doktor")]


def cast(folder):
    S = Sheet("1 · WATAK", "Saiz, baju dan warna tetap dalam setiap video. Tulisan kelabu = nama dalam kod.", 2000, 1400)
    for row, part in enumerate((CAST[:9], CAST[9:])):
        n, y = len(part), 690 + row * 610
        for i, (look, name) in enumerate(part):
            x = 2000 * (i + .5) / n
            with S.at(x, y, .98) as c:
                Actor(look, 0, f=1, e=SMILE).draw(c, 1.0)
            S.label(x, y + 48, name, f"{look} · {LOOKS[look]['size']:.2f}")
    S.save(folder, "1-watak")


def bones(folder):
    S = Sheet("2 · RANGKA", "Tulang tidak pernah memanjang atau memendek: itu sebab stickman tidak cacat.", 2000, 1240)
    c = S.c
    e, k = NEUTRAL, 1.66
    look = dict(LOOKS["hub_home"])
    a = Actor("hub_home", 0, f=1, s=1.18)
    a.hands(-2, -1, F=(66, 62), B=(-40, 104))
    p = a.pose_at(0, lF=(-30, 0), lB=(32, 0))
    with S.at(330, 1160, k):
        with layer(c, .30):
            person(c, look, p, e, 1.0)
        j = solve(p)
        s = j.s
        for u, v, col in ((j.sh, j.hip, "#6b5fd3"), (j.sh, j.neck, "#6b5fd3"), (j.sF, j.eF, "#e8604c"), (j.eF, j.hF, "#f2a33c"), (j.sB, j.eB, "#e8604c"), (j.eB, j.hB, "#f2a33c"),
                          (j.pF, j.kF, "#2f8f6b"), (j.kF, j.fF, "#59b98f"), (j.pB, j.kB, "#2f8f6b"), (j.kB, j.fB, "#59b98f")):
            line(c, u, v, col, 7)
        c.drawCircle(j.head[0], j.head[1], j.r, P("#6b5fd3", 1, 5))
        for q in (j.sh, j.hip, j.sF, j.sB, j.eF, j.eB, j.hF, j.hB, j.kF, j.kB, j.fF, j.fB, j.head):
            c.drawCircle(*q, 8, P("#ffffff"))
            c.drawCircle(*q, 8, P(INK, 1, 4))
    y = 215
    text(c, "Ukuran tetap (saiz 1.00)", 620, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    y = 262
    rows = [("#6b5fd3", "Jejari kepala", R), ("#6b5fd3", "Leher", NECK), ("#6b5fd3", "Badan", TORSO), ("#e8604c", "Lengan atas", UARM), ("#f2a33c", "Lengan bawah", FARM),
            ("#2f8f6b", "Peha", THIGH), ("#59b98f", "Betis", SHIN), (INK, "Tebal anggota", LIMB), (INK, "Tebal garis luar", OUT)]
    for i, (col, name, v) in enumerate(rows):
        c.drawRoundRect(skia.Rect.MakeXYWH(620, y + i * 46 - 20, 26, 26), 8, 8, P(col))
        text(c, name, 662, y + i * 46 + 3, font("Poppins-SemiBold", 27), DARK, 1, "left")
        text(c, f"{v:g} px", 985, y + i * 46 + 3, font("Poppins-Bold", 27), DARK, 1, "right")
    text(c, "Peraturan anatomi", 620, 742, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, q in enumerate(("1 kepala, 2 tangan, 2 kaki. Tidak lebih, tidak kurang.", "Siku dan lutut ikut kiraan sendi (IK), bukan dilukis bebas.", "Barang sentiasa di tapak tangan, tidak terapung.",
                           "Tangan bergerak melengkung keliling bahu.", "Berpusing 0.32 saat: kepala dahulu, baru badan.", "Kaki yang memijak tanah tidak menggelongsor.",
                           "Peluk guna lengan sendiri: tiada lengan ketiga.")):
        c.drawCircle(632, 790 + i * 54, 6, P(RED))
        text(c, q, 652, 799 + i * 54, font("Poppins-SemiBold", 24), DARK, 1, "left")
    text(c, "Pandangan", 1400, 215, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, (tr, name, sub) in enumerate(((.78, "Sisi kanan", "f = 1"), (0, "Depan", "turn = 0"), (-.78, "Sisi kiri", "f = -1"))):
        x = 1490 + i * 185
        with S.at(x, 650, .82):
            q = Actor("wife", 0, f=1 if tr >= 0 else -1).pose_at(0)
            person(c, "wife", dict(q, turn=tr), SMILE, 1.0)
        S.label(x, 695, name, sub)
    text(c, "Tinggi berbanding", 1400, 800, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, look in enumerate(("hub_home", "wife", "mother", "girl_school", "girl")):
        with S.at(1440 + i * 118, 1160, .62):
            Actor(look, 0, e=SMILE).draw(c, 1.0)
        S.label(1440 + i * 118, 1200, f"{LOOKS[look]['size']:.2f}")
    S.save(folder, "2-rangka")


MOOD = [("NEUTRAL", "Biasa"), ("SMILE", "Senyum"), ("SOFT", "Lembut"), ("WARM", "Mesra"), ("JOY", "Gembira"), ("LAUGH", "Ketawa"), ("TIRED", "Letih"), ("SAD", "Sedih"), ("HURT", "Terluka"),
        ("CRY", "Menangis"), ("SOB", "Teresak"), ("SHOCK", "Terkejut"), ("GUILT", "Bersalah"), ("FIRM", "Tegas"), ("COLD", "Dingin"), ("SMUG", "Sombong"), ("SICK", "Sakit"), ("SLEEP", "Tidur")]


def moods(folder):
    S = Sheet("3 · EMOSI", "Perubahan sentiasa beransur 0.4 saat. Tulisan kelabu = nama dalam kod.", 2000, 1320)
    for i, (n, name) in enumerate(MOOD):
        x, y = 170 + (i % 6) * 332, 275 + (i // 6) * 370
        S.card(x - 152, y - 122, 304, 348)
        for m, look in enumerate(("wife", "hub_home")):
            S.c.save()
            S.c.translate(x + (m * 2 - 1) * 74, y + 26)
            S.c.scale(1.02, 1.02)
            q = Actor(look, 0, f=1 if m == 0 else -1, s=1.1)
            pz = q.pose_at(0, turn=.45 if m == 0 else -.45)
            j = solve(pz)
            S.c.translate(-j.head[0], -j.head[1])
            S.c.save()
            S.c.clipRect(skia.Rect.MakeLTRB(j.head[0] - 74, j.head[1] - 130, j.head[0] + 74, j.head[1] + 112))
            person(S.c, look, pz, globals()[n], 1.35, 4)
            S.c.restore()
            S.c.restore()
        S.label(x, y + 172, name, n)
    text(S.c, "Mata berkelip sendiri, mulut bergerak ikut suara, dan dua emosi boleh dicampur: mixe(SAD, SMILE, .3) = sedih tetapi cuba senyum.", 1000, 1286, font("Poppins-SemiBold", 24), SOFT_INK)
    S.save(folder, "3-emosi")


def movement(folder):
    S = Sheet("4 · GERAKAN", "Semua ini dikira oleh enjin (Actor): sebut ke mana dan bila, gerakan di antaranya dibuat sendiri.", 2000, 2010)
    c = S.c
    S.head(182, "Berjalan: satu kitaran, dua langkah. Kaki yang memijak tanah tidak bergerak")
    a = Actor("hub_home", 0).walk(.5, 4.5, 800)
    lands = [q for q, _ in a.footfalls()]
    for i in range(9):
        t = lerp(lands[1], lands[3], i / 8)
        p = a.pose_at(t)
        with S.at(130 + i * 218, 645, .84):
            contact(c, 0, 1.18)
            person(c, "hub_home", dict(p, x=0, aF=Wd(p["aF"][0] - p["x"], p["aF"][1]), aB=Wd(p["aB"][0] - p["x"], p["aB"][1])), SMILE, 1.0)
    S.head(740, "Berpusing: kepala dahulu, tangan ikut bahu")
    a = Actor("wife", 0).turn(1.0, -1)
    for i in range(9):
        with S.at(130 + i * 218, 1180, .84):
            a.draw(c, 1.0 + i * .04)
    S.head(1270, "Hulur tangan: tangan bergerak melengkung keliling bahu")
    a = Actor("mother", 0, e=SMILE).hands(1.0, 1.6, F=(48, -88))
    path = []
    for i in range(21):
        j = solve(a.pose_at(1.0 + i * .03))
        path.append(j.hF)
    for i, u in enumerate((0, .3, .45, .6, 1)):
        with S.at(130 + i * 218, 1700, .84):
            for q in path:
                c.drawCircle(*q, 4, P(RED, .55))
            a.draw(c, 1.0 + u * .6)
    a = Actor("father", 0, e=SMILE).sit(1.0, 2.0)
    for i, u in enumerate((0, .45, 1)):
        with S.at(1240 + i * 245, 1700, .84):
            rect(c, -78, GY - 100, 100, 14, "#a9774f")
            rect(c, -70, GY - 86, 12, 86, "#7c5537")
            rect(c, 2, GY - 86, 12, 86, "#7c5537")
            a.draw(c, 1.0 + u)
    text(c, "Duduk: badan condong dahulu, baru pinggul turun", 1110, 1270, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    S.head(1800, "Kecepatan biasa")
    for i, (q, v) in enumerate((("Jalan", "120-230 px / saat"), ("Langkah", "2 sesaat"), ("Pusing", "0.32 saat"), ("Tangan", "0.4-0.6 saat"), ("Peluk", "0.65 saat"), ("Emosi", "0.4 saat"))):
        x = 44 + i * 322
        S.card(x, 1830, 300, 130)
        text(c, q, x + 150, 1881, font("Poppins-Bold", 28), DARK)
        text(c, v, x + 150, 1927, font("Poppins-SemiBold", 24), SOFT_INK)
    S.save(folder, "4-gerakan")


def poses(folder):
    S = Sheet("5 · POSISI & SENTUHAN", "Setiap tangan menyentuh apa yang patut disentuh.", 2000, 1920)
    c = S.c

    def cell(i, name, sub, fn, k=.92, dy=0):
        x, y = 200 + (i % 5) * 400, 640 + (i // 5) * 590
        S.card(x - 185, y - 490, 370, 570)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(x - 180, y - 485, 360, 495))
        with S.at(x, y - 28 + dy, k):
            fn()
        c.restore()
        S.label(x, y + 22, name, sub)

    def umb():
        u = held(umbrella, s=1.22, ang=-13, kind="old")
        Actor("wife", 0, e=SMILE).hands(-2, -1, F=(80, 0)).hold("F", u).draw(c, 1)

    def bag():
        Actor("woman", 0, e=SMUG).hands(-2, -1, B=BAG_HAND).hold("B", held(handbag, s=.94)).draw(c, 1)

    def tray():
        a = Actor("wife_apron", 0, e=SMILE).hands(-2, -1, F=(76, 40), B=(70, 34))
        a.hold("F", held(lambda k, x, y, s=1, ang=0: plate(k, x + 6, y - 8, 1.0, food="rice"), 0, 0), where="mid")
        a.draw(c, 1)

    def hugs():
        a, b = Actor("hub_rich", 60, f=-1, e=CRY), Actor("mother", -60, f=1, e=ex(happy=1, mc=.5, mw=.3, tear=.7))
        hug(c, 3.0, 1.0, a, b)

    def childhug():
        a, b = Actor("wife", 62, f=-1, e=SOFT), Actor("girl_school", -62, f=1, e=SMILE)
        hug(c, 3.0, 1.0, a, b)

    def simpuh():
        Actor("wife", 0, y=GY + 34, seat="simpuh", e=SAD).hands(-2, -1, F=(34, 92), B=(56, 86)).draw(c, 1)

    def sila():
        Actor("hub_home", 0, y=GY + 28, seat="sila", e=SMILE).hands(-2, -1, F=(38, 96), B=(66, 92)).draw(c, 1)

    def benchy():
        bench(c, -30, GY - 98, 280)
        Actor("father", -40, e=TIRED).sit(-3, -2).hands(-2, -1, F=(56, 84), B=(50, 88)).draw(c, 1)

    def give():
        a = Actor("hub_home", -100, f=1, e=SMILE).hands(-2, -1, F=(86, 74))
        b = Actor("mother", 104, f=-1, e=SMILE).hands(-2, -1, F=(92, 44))
        a.draw(c, 1)
        b.draw(c, 1)
        envelope(c, (a.j.hF[0] + b.j.hF[0]) / 2, a.j.hF[1] - 6, .8, -6)

    def under():
        u = held(umbrella, s=1.3, ang=-2, kind="old")
        Actor("wife", -96, f=1, e=SMILE).hands(-2, -1, F=(84, -6)).hold("F", u).draw(c, 1)
        Actor("boy", 88, f=-1, e=JOY).draw(c, 1)

    def call():
        Actor("mother", 0, e=SMILE).hands(-2, -1, F=EAR).hold("F", held(phone, 4, -14, s=.95, ang=-6, lit=.25)).draw(c, 1)

    def bike():
        ride(c, 1.0, "father", 0, 1, GY, SMILE, behind="girl_school", e2=JOY)

    def visit():
        h = bed(c, 1.0, "father", 40, GY - 6, ex(happy=-1, mc=.2, mw=.2, ba=.5))
        chair(c, 200, GY - 98 + 14, -1)
        Actor("wife", 200, f=-1, y=GY + 14, e=SAD).sit(-3, -2).hands(-2, -1, F=Wd(*h), B=(44, 84)).body(-2, -1, lean=9).draw(c, 1)

    def settee():
        sofa(c, 0, GY - 98, 380)
        Actor("wife", -74, f=1, e=SMILE).sit(-3, -2).hands(-2, -1, F=(50, 82), B=(44, 86)).draw(c, 1)
        Actor("girl_school", 86, f=-1, y=GY - 10, e=JOY).sit(-3, -2).draw(c, 1)

    def deskwork():
        chair(c, -120, GY - 98, 1)
        Actor("man", -120, f=1, e=NEUTRAL).sit(-3, -2).hands(-2, -1, F=(66, 28), B=(72, 26)).body(-1, 0, lean=6, nod=.3).draw(c, 1)
        desk(c, 44, GY - 164, 350)
        laptop(c, 10, GY - 164, 1.05, -1)

    cell(0, "Pegang payung", "hold('F', held(umbrella))", umb, .585)
    cell(1, "Jinjing beg", "BAG_HAND, tangan jauh", bag)
    cell(2, "Bawa makanan", "dua tangan ke hadapan", tray)
    cell(3, "Beri / terima", "dua tangan bertemu", give, .84)
    cell(4, "Kongsi payung", "orang lain berdiri di bawah", under, .565)
    cell(5, "Bersimpuh", "seat='simpuh'", simpuh, 1.12, -52)
    cell(6, "Bersila", "seat='sila'", sila, 1.12, -52)
    cell(7, "Duduk di bangku", "Actor.sit()", benchy)
    cell(8, "Peluk (dewasa)", "hug(c, t, t0, a, b)", hugs, .84)
    cell(9, "Peluk anak", "hug(c, t, t0, a, b)", childhug)
    cell(10, "Telefon di telinga", "hands(F=EAR)", call)
    cell(11, "Naik motosikal", "ride(c, t, siapa, x)", bike, .80)
    cell(12, "Jaga orang sakit", "bed(), pegang tangan", visit, .50)
    cell(13, "Duduk di sofa", "sofa() + Actor.sit()", settee, .78)
    cell(14, "Kerja di meja", "chair() desk() laptop()", deskwork, .72)
    S.save(folder, "5-posisi")


def things(folder):
    S = Sheet("6 · BARANG", "Dilukis oleh kod, jadi boleh dibesarkan, dipusing dan dipegang. Tulisan kelabu = nama dalam kod.", 2000, 2470)
    c = S.c
    T = 1.3
    items = [
        ("Payung lama", "umbrella old", lambda: umbrella(c, 0, 84, .64, -6, "old")), ("Payung mewah", "umbrella lux", lambda: umbrella(c, 0, 84, .64, 6, "lux")),
        ("Payung jatuh", "old_umbrella_down", lambda: old_umbrella_down(c, 6, 0, .40)), ("Mangkuk tingkat", "tiffin", lambda: tiffin(c, 0, -30, 1.25)),
        ("Pinggan nasi", "plate", lambda: plate(c, 0, 20, 1.6, food="rice")), ("Mangkuk", "bowl", lambda: bowl(c, 0, 20, 1.6)), ("Ikan", "fish", lambda: fish(c, 0, 20, 1.8)),
        ("Periuk", "pot", lambda: pot(c, 0, 60, 1.25)), ("Baldi", "bucket", lambda: bucket(c, 0, 70, 1.3)), ("Guni", "sack", lambda: sack(c, 0, 30, 1.2)),
        ("Gelang emas", "bangle", lambda: bangle(c, 0, 20, 62, 50, 16, 1)), ("Kotak emas", "jewel_box", lambda: jewel_box(c, 0, 50, 1.15, 1, T)), ("Sampul", "envelope", lambda: envelope(c, 0, 20, 1.5, -6)),
        ("Telefon", "phone", lambda: phone(c, 0, 20, 1.8, 8)), ("Bunga", "flower", lambda: flower(c, 0, 50, 1.6, 0)), ("Beg tangan", "handbag", lambda: handbag(c, 0, -30, 1.5)),
        ("Bakul", "basket", lambda: basket(c, 0, -20, 1.4)), ("Penyapu", "broom", lambda: (c.scale(.74, .74), broom(c, (52, -112), (24, -62)))), ("Bangku", "bench", lambda: bench(c, 0, 0, 210)),
        ("Kereta", "car", lambda: car(c, 0, 80, .36, -1, 0, .6)), ("Seterika", "iron_tool", lambda: iron_tool(c, 0, 40, 1.4)), ("Jam", "clock_face", lambda: clock_face(c, 0, 10, 78, 9.5)),
        ("Hati", "heart", lambda: heart(c, 0, 10, 60)), ("Syiling", "coins", lambda: coins(c, T, 0, 60, -90, 90, 9)), ("Sinar", "sparkle", lambda: (rect(c, -110, -110, 220, 220, "#4a5568", r=18), sparkle(c, -30, -10, 56), sparkle(c, 50, 40, 30))),
        ("Wap", "steam", lambda: (rect(c, -110, -110, 220, 220, "#4a5568", r=18), steam(c, 0, 80, T, 1.8, .9))),
        ("Kerusi", "chair", lambda: (c.scale(.8, .8), chair(c, 8, 26, 1))), ("Sofa", "sofa", lambda: (c.scale(.52, .52), sofa(c, 0, 20, 400))), ("Meja", "desk", lambda: (c.scale(.54, .54), desk(c, 0, -50, 400))),
        ("Komputer riba", "laptop", lambda: laptop(c, -10, 60, 1.3)), ("Motosikal", "motor", lambda: motor(c, 0, 80, .72)), ("Kek", "cake", lambda: cake(c, 0, 70, T, 1.1)),
        ("Hadiah", "gift", lambda: gift(c, 0, 70, 1.25)), ("Surat", "letter", lambda: letter(c, 0, 10, 1.6, 6)), ("Tiang ubat", "drip_stand", lambda: (c.scale(.52, .52), drip_stand(c, 30, 200, T))),
        ("Gambar", "photo", lambda: photo(c, 0, 10, 1.3)), ("Lampu jalan", "street_lamp", lambda: (c.scale(.32, .32), street_lamp(c, -40, 340))),
        ("Lampu kristal", "chandelier", lambda: (c.scale(.62, .62), chandelier(c, 0, -190, 1.0, T))), ("Mentol", "bulb", lambda: (rect(c, -110, -110, 220, 220, "#6b4a34", r=18), bulb(c, 0, -110, 130, T))),
        ("Tikar", "mat", lambda: (c.scale(.5, .5), mat(c, 0, 40, 400, 150))),
        ("Gerai", "stall", lambda: (c.scale(.27, .27), stall(c, 0, 430, T))), ("Kedai", "shop", lambda: (c.scale(.23, .23), shop(c, 0, 420, T))),
    ]
    for i, (name, code, fn) in enumerate(items):
        x, y = 155 + (i % 7) * 282, 290 + (i // 7) * 385
        S.card(x - 130, y - 145, 260, 355)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(x - 126, y - 141, 252, 275))
        c.translate(x, y)
        fn()
        c.restore()
        S.label(x, y + 162, name, code)
    S.save(folder, "6-barang")


PLACES = [("Kampung, siang", "kampung day", lambda c: kampung(c, "day")), ("Kampung, hujan", "kampung rain", lambda c: (kampung(c, "rain"), rain(c, 1.0))),
          ("Kampung, senja", "kampung dusk", lambda c: kampung(c, "dusk")), ("Kampung, malam", "kampung night", lambda c: (kampung(c, "night"), lamp_light(c, 150, 1236, 590), street_lamp(c, 150, 1236, 590))),
          ("Kampung, subuh", "kampung dawn", lambda c: kampung(c, "dawn")), ("Rumah papan", "hut", lambda c: hut(c, t=1.0)), ("Tapak binaan", "site", lambda c: site(c, t=1.0)),
          ("Bandar, hujan malam", "city rain", lambda c: (city(c, t=1.0), rain(c, 1.0))), ("Rumah agam", "mansion", lambda c: mansion(c, t=1.0)), ("Kedai pajak", "pawnshop", lambda c: pawnshop(c)),
          ("Bilik seterika", "iron_room", lambda c: iron_room(c)), ("Pentas", "stage", lambda c: stage(c, [(330, "#fff6dc", .8, 230), (760, "#ffd98a", .7, 210)])),
          ("Hospital, siang", "ward", lambda c: ward(c)), ("Hospital, malam", "ward night=True", lambda c: ward(c, night=True)), ("Ruang tamu, siang", "living", lambda c: living(c)),
          ("Ruang tamu, malam", "living night=True", lambda c: living(c, night=True)), ("Pejabat, siang", "office", lambda c: office(c)), ("Pejabat, malam", "office night=True", lambda c: office(c, night=True))]


def places(folder):
    S = Sheet("7 · LATAR", "Garis tanah sentiasa y = 1262. Latar luar ada beberapa lapisan yang bergerak berbeza (parallax).", 2000, 2220)
    for i, (name, code, fn) in enumerate(PLACES):
        x, y, k = 30 + (i % 6) * 327, 150 + (i // 6) * 690, 305 / W
        s = skia.Surface(W, H)
        q = s.getCanvas()
        q.clear(0xFF000000)
        fn(q)
        S.c.save()
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, W * k, H * k), 18, 18)
        S.c.clipRRect(r, True)
        S.c.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, W * k, H * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        S.c.restore()
        S.c.drawRRect(r, P(INK, 1, 4))
        S.label(x + W * k / 2, y + H * k + 38, name, code)
    S.save(folder, "7-latar")


def screen(folder):
    """Frame plan: where things go, and the caption colours."""
    S = Sheet("8 · BINGKAI & SARI KATA", "1080 x 1920, 30 bingkai sesaat.", 2000, 1330)
    c, k, x0, y0 = S.c, 1120 / H, 60, 165
    s = skia.Surface(W, H)
    q = s.getCanvas()
    kampung(q, "day")
    for look, x, f in (("mother", 380, 1), ("hub_rich", 690, -1)):
        Actor(look, x, f=f, e=SMILE).draw(q, 1.0)
    c.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x0, y0, W * k, H * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, W * k, H * k), P(INK, 1, 4))
    f = font("Baloo2-ExtraBold", 66 * k)
    Y = lambda y: y0 + y * k
    c.drawRect(skia.Rect.MakeLTRB(x0, Y(CAP_Y - 95), x0 + W * k, Y(CAP_Y + 95)), P("#ffd83d", .28))
    text(c, "Ibu tunggu di tangga", x0 + W * k / 2, Y(CAP_Y + 22), f, "#ffffff", 1, stroke="#11131f", sw=17 * k)
    for y, name, sub in ((GY, "Garis tanah: y 1262", "semua kaki di sini"), (CAP_Y, "Sari kata: y 1424", "66 px, 1-2 baris, tidak menutup muka"), (1390, "", "")):
        if name:
            c.drawLine(x0 if y == GY else x0 + W * k, Y(y), x0 + W * k + 26, Y(y), P(RED, 1, 3))
            S.label(x0 + W * k + 40, Y(y) + (-10 if y == GY else 6), name, sub, "left")
    S.label(x0 + W * k + 40, Y(330), "Label masa / tempat: y 318", "pil gelap, huruf emas", "left")
    S.label(x0 + W * k + 40, Y(1150) - 26, "Versi iklan: y 1150", "sari kata naik (pilihan --ad)", "left")
    c.drawPath(poly([(x0, Y(1150)), (x0 + W * k + 26, Y(1150))], False), P("#4a7fd0", 1, 3))
    c.drawLine(x0, Y(318), x0 + W * k + 26, Y(318), P(RED, 1, 3))
    x = 1180
    text(c, "Warna sari kata ikut suara", x, 215, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    g = font("Baloo2-ExtraBold", 44)
    for i, (who, v) in enumerate(BANK.items()):
        xx, y = x + (i % 2) * 388, 292 + (i // 2) * 80
        c.drawRoundRect(skia.Rect.MakeXYWH(xx, y - 50, 374, 68), 18, 18, P("#2a3142"))
        text(c, who, xx + 18, y - 4, font("Poppins-SemiBold", 25), "#aeb6c8", 1, "left")
        text(c, "kata", xx + 190, y, g, v["tint"], 1, "left", stroke="#11131f", sw=11)
        text(c, "ini", xx + 298, y, g, v["hot"], 1, "left", stroke="#11131f", sw=11)
    y = 292 + (len(BANK) + 1) // 2 * 80 + 44
    text(c, "Kamera", x, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, q in enumerate(("Zum 1.1 = tempat, 1.5 = watak, 2.0 = berdua, 3.0 = muka", "Sentiasa bergerak perlahan (push), tidak pernah beku", "Tukar adegan ikut ayat, bukan ikut jam", "Aksi penting di atas y 1390 supaya sari kata tidak menutup")):
        c.drawCircle(x + 10, y + 44 + i * 48, 6, P(RED))
        text(c, q, x + 32, y + 53 + i * 48, font("Poppins-SemiBold", 24), DARK, 1, "left")
    y += 270
    text(c, "Dua versi untuk Facebook", x, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, q in enumerate(("Siaran biasa: sari kata di y 1424", "Iklan Reels berbayar: guna --ad, sari kata naik ke y 1150", "Panduan Meta: kosongkan 14% atas, 35% bawah, 6% tepi")):
        c.drawCircle(x + 10, y + 44 + i * 48, 6, P(RED))
        text(c, q, x + 32, y + 53 + i * 48, font("Poppins-SemiBold", 24), DARK, 1, "left")
    S.save(folder, "8-bingkai")


SERIES = [("Keluarga", [("wife", "Mira (isteri)", "isteri"), ("wife_rumah", "Mira, rumah besar", "isteri"), ("pengantin", "Mira, hari nikah", "isteri"), ("girl", "Shila, masih kecil", "anak"),
                        ("girl_school", "Shila (anak)", "anak"), ("girl_nikah", "Shila, hari nikah", "anak")]),
          ("Lelaki dalam hidupnya", [("hub_home", "Rizal, masa susah", "suami"), ("hub_rich", "Rizal, masa kaya", "suami"), ("tycoon", "Hakim", "kaya"),
                                     ("bos", "Azli (suami baru)", "bos"), ("bos_rumah", "Azli, di rumah", "bos"), ("bos_nikah", "Azli, hari nikah", "bos")]),
          ("Orang lain", [("woman", "Sofea, masa dulu", "perempuan"), ("isteri_dia", "Gambar di telefon", None), ("anak_dia", "Gambar di telefon", None), ("nurse", "Jururawat", None),
                          ("doctor", "Doktor", "doktor"), ("tukang_kebun", "Pakcik tukang kebun", "bapa")]),
          ("Pakaian lain", [("wife_masak", "Mira, di dapur", "isteri"), ("girl_seragam", "Shila, baju sekolah", "anak"), ("wife_apron", "Mira, rumah lama", "isteri"),
                            ("hub_site", "Rizal, tapak bina dulu", "suami"), ("hub_shop", "Rizal, kedai", "suami")]),
          ("Satu Payung 4 dan 5", [("sofea", "Sofea, isteri Azli", "perempuan"), ("anak_sofea", "Anak Sofea", None), ("rizal", "Rizal, buruh semula", "suami"), ("rizal_topi", "Rizal, topi keledar", "suami"),
                              ("rizal_sakit", "Rizal, di hospital", "suami"), ("polis", "Polis", None)])]
MORE = [("CHARM", "Menggoda", "bos"), ("SHY", "Malu", "wife"), ("FLUSTER", "Tersipu", "wife"), ("MOVED", "Terharu", "wife"), ("WORRY", "Risau", "wife"), ("FEAR", "Takut", "girl_school"),
        ("ANGRY", "Marah", "bos_rumah"), ("RAGE", "Mengamuk", "bos_rumah"), ("EMPTY", "Kosong", "wife_rumah")]


def series(folder):
    """Who is who in the series "Satu Payung", and the faces that came with its later films."""
    more = 612 * (len(SERIES) - 3)                                        # every further row of people moves the faces down
    S = Sheet("9 · WATAK SIRI SATU PAYUNG", "Tulisan kelabu = nama dalam kod, dan suaranya.", 2000, 2320 + more)
    for row, (title, people) in enumerate(SERIES):
        y = 655 + row * 612
        S.head(y - 470, title)
        for i, (look, name, v) in enumerate(people):
            x = 2000 * (i + .5) / 6
            with S.at(x, y, .82) as c:
                Actor(look, 0, f=1, e=SMILE).draw(c, 1.0)
            S.label(x, y + 42, name, look + (f" · suara {v}" if v else ""))
    S.head(2021 + more, "Muka tambahan")
    for i, (n, name, look) in enumerate(MORE):
        x, y = 2000 * (i + .5) / 9, 2142 + more
        S.c.save()
        S.c.translate(x, y)
        pz = Actor(look, 0, f=1, s=1.02 if LOOKS[look]["size"] > .9 else .92).pose_at(0, turn=.45)
        j = solve(pz, LOOKS[look].get("headk", 1.0))
        S.c.translate(-j.head[0], -j.head[1])
        S.c.save()
        S.c.clipRect(skia.Rect.MakeLTRB(j.head[0] - 108, j.head[1] - 100, j.head[0] + 108, j.head[1] + 84))
        person(S.c, look, pz, globals()[n], 1.35, 4)
        S.c.restore()
        S.c.restore()
        S.label(x, y + 116, name, n)
    S.save(folder, "9-watak-siri")


def _part(c, draw, src, x, y, w):
    """Part src (left, top, right, bottom) of a whole screen that draw(canvas) paints, w wide at x, y. -> its lower edge"""
    s = skia.Surface(W, H)
    draw(s.getCanvas())
    r = skia.Rect.MakeXYWH(x, y, w, w * (src[3] - src[1]) / (src[2] - src[0]))
    c.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeLTRB(*src), r, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.drawRect(r, P(INK, 1, 4))
    return r.bottom()


def divided(folder):
    """The divided screen of the series "Dua Pilihan" (split.py): where everything stands, and what the line between the two can do."""
    import split as L
    S = Sheet("10 · SKRIN TERBAHAGI", "Siri \"Dua Pilihan\": orang yang sama, dua pilihan.", 2000, 1330)
    c, k, x0, y0 = S.c, 1120 / H, 60, 165

    def half(feet, works):
        v = (560, camy(1.36, feet), 1.36)

        def fn(q):
            living(q, *v, 0.0, night=True)
            with cam(q, *v):
                sets.clock_face(q, 855, 930, 50, 10.0)
                m = Actor("man", 450, f=1, e=ex(eye=.85, ly=.9, lx=.35, mc=.05, mw=.17) if works else JOY).sit(-3, -2)
                if works:
                    props.chair(q, 450, GY - 98)
                    m.hands(-2, -1, F=(84, 24), B=(70, 34)).draw(q, 1.0)
                    props.desk(q, 690, GY - 164, 360)
                    props.phone(q, 590, GY - 172, 1.1, 90, .4)
                else:
                    props.sofa(q, 560, GY - 98, 500)
                    m.hands(-2, -1, F=(66, 32), B=(58, 60)).hold("F", lambda u, x, y: props.phone(u, x + 4, y - 26, 1.6, 8)).draw(q, 1.0)
        return fn
    top, low = half(L.FA, False), half(L.FB, True)

    def whole(q):
        L.halves(q, top, low)
        L.words(q, "Seronok!", "A", 1, 0, 9)
        L.words(q, "Gagal lagi...", "B", 1, 0, 9)
        L.pill(q, "MALAM 100")
        L.badges(q)
    _part(c, whole, (0, 0, W, H), x0, y0, W * k)
    Y = lambda y: y0 + y * k
    a, b, r, d = L.SAFE
    c.drawRect(skia.Rect.MakeLTRB(x0 + a * k, Y(b), x0 + r * k, Y(d)), P("#4a7fd0", 1, 4))
    for y, name, sub, dy in ((b, "Kawasan selamat: y 269-1248", "x 65-1015, bebas daripada butang Facebook", 6), (L.FA, "Kaki A: y 732", "", -14), (L.MID - 74, "Ayat A: y 826", "merah, 72 px, lima perkataan", 2),
                             (L.MID, "Garisan emas: y 900", "pil masa di atasnya", 30), (L.MID + 130, "Ayat B: y 1030", "hijau. Seorang bercakap pada satu masa", 20), (L.FB, "Kaki B: y 1642", "910 px di bawah kaki A", 6)):
        col = "#4a7fd0" if y == b else RED
        c.drawLine(x0 + (0 if y in (L.FA, L.FB) else r if y in (b, L.MID) else 800) * k, Y(y), x0 + W * k + 26, Y(y), P(col, 1, 3))
        S.label(x0 + W * k + 40, Y(y) + dy, name, sub or None, "left")
    x = 1230
    text(c, "Garisan itu hidup", x, 215, font("Baloo2-ExtraBold", 38), RED, 1, "left")

    def opening(q):
        L.halves(q, top, low)
        L.board(q, [("Satu jam setiap malam.", -18, 76, "#ffffff"), ("TELEFON SAMA. HIDUP BERBEZA.", 62, 50, L.YELLOW)], 1)
        L.badges(q, gap=146)

    def bends(q):
        L.halves(q, top, low, bend=120, x=620)
        props.phone(q, 620, L.MID + 62, 2.2, 14, 0)
        L.badges(q)

    def torn(q):
        L.halves(q, top, low, x=620, torn=9)
        props.phone(q, 620, L.MID + 30, 2.2, 14)
        L.badges(q)

    def closing(q):
        L.halves(q, top, low)
        L.board(q, [("Belum terlambat.", -16, 98, "#ffffff"), ("Malam ni, kau A atau B?", 76, 76, L.YELLOW)], 1, h=246)
        L.badges(q, gap=146)
    for i, (fn, name, sub) in enumerate(((opening, "Papan pembuka", "board: dua baris"), (bends, "Melentur", "halves(bend=120)"), (torn, "Putus", "halves(torn=saat)"), (closing, "Kad penutup", "soalan yang sama setiap episod"))):
        xx, yy = x + i % 2 * 366, 240 + i // 2 * 330
        S.label(xx + 172, _part(c, fn, (0, 560, W, 1310), xx, yy, 344) + 36, name, sub)
    y = 960
    text(c, "Yang sama dalam setiap episod", x, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, q in enumerate(("Orang, barang dan masa yang sama, atas dan bawah", "Hanya satu pilihan kecil yang berbeza", "A nampak menang dahulu", "Di hujung, sesuatu melintasi garisan dan B menolong A",
                           "Soalan penutup: kau A atau B?", "Semua tulisan di tengah: sesuai untuk iklan juga")):
        c.drawCircle(x + 10, y + 44 + i * 48, 6, P(RED))
        text(c, q, x + 32, y + 53 + i * 48, font("Poppins-SemiBold", 24), DARK, 1, "left")
    S.save(folder, "10-dua-pilihan")


def calm(folder):
    """The calm frame of the same series (split.py), the rule since episode 2: an empty place, one movement and one text at a time."""
    import split as L
    S = Sheet("11 · BINGKAI TENANG", "Siri \"Dua Pilihan\", sejak episod 2: kurang gangguan.", 2000, 1330)
    c, k, x0, y0, z = S.c, 1120 / H, 60, 165, 1.36

    def bekal(q, x, y, s=.72):
        props.tiffin(q, x, y - 117 * s, s)

    def kek(q, x, y, s=.62):
        props.cake(q, x, y, 1.0, s, lit=0)

    def half(feet, col, e, rest=0.0, lean=0, reach=None):
        def fn(q):
            L.plain(q, feet, col)
            with cam(q, 540, camy(z, feet), z), L.waits(q, rest):
                bekal(q, 388, L.plinth(q, 388, GY, col))
                kek(q, 692, L.plinth(q, 692, GY, col))
                m = Actor("man", 540, f=1, e=e).body(-3, -2, lean=lean)
                if reach:
                    m.hands(-2, -1, F=Wd(*reach))
                m.draw(q, 1.0)
        return fn

    def whole(q):
        L.halves(q, half(L.CA, L.ROSE, JOY, lean=6, reach=(650, GY - 262)), half(L.CB, L.BLANK, NEUTRAL, 1))
        L.badges(q, rest=(0, 1))
        L.say(q, "Beli kek.", "A", 1, 0, 9)
    _part(c, whole, (0, 0, W, H), x0, y0, W * k)
    Y = lambda y: y0 + y * k
    a, b, r, d = L.SAFE
    c.drawRect(skia.Rect.MakeLTRB(x0 + a * k, Y(b), x0 + r * k, Y(d)), P("#4a7fd0", 1, 4))
    for y, name, sub, dy in ((b, "Kawasan selamat: y 269-1248", "x 65-1015, bebas daripada butang Facebook", 6), (L.CA, "Kaki A: y 800", "", -14),
                             (L.MID, "Satu ayat: y 900", "di atas garisan. Merah A, hijau B, emas masa", 12), (1330, "Yang menunggu pudar", "orang dan barang sahaja, latarnya kekal", 4),
                             (L.CB, "Kaki B: y 1700", "900 px di bawah kaki A: tepat separuh skrin", 6)):
        col = "#4a7fd0" if y == b else RED
        c.drawLine(x0 + (0 if y in (L.CA, L.CB) else r if y in (b, L.MID) else 690) * k, Y(y), x0 + W * k + 26, Y(y), P(col, 1, 3))
        S.label(x0 + W * k + 40, Y(y) + dy, name, sub or None, "left")
    x = 1230
    text(c, "Sentiasa di tempat yang sama", x, 215, font("Baloo2-ExtraBold", 38), RED, 1, "left")

    def opening(q):
        L.halves(q, half(L.CA, L.BLANK, NEUTRAL), half(L.CB, L.BLANK, NEUTRAL))
        L.badges(q, gap=150)
        L.say(q, [("Lapar yang sama.", -22, 72, "#ffffff"), ("DUIT SAMA. HIDUP BERBEZA.", 62, 78, L.YELLOW)], "", 1, 0, 9)

    def near(thing, feet, col):
        def fn(q):
            L.plain(q, feet, col)
            with cam(q, 540, camy(2.6, feet - 14), 2.6):
                contact(q, 540, 1.0, GY + 2, .22, 60)
                thing(q, 540, GY)
        return fn

    def days(q):
        L.halves(q, near(kek, L.CA, L.ROSE), near(bekal, L.CB, L.MINT))
        L.badges(q)
        L.say(q, "HARI 365", "", 1, 0, 9)

    def passes(q):
        zz, up, x1, y1 = 1.66, (1802 - 852) / 1.66, 415, GY - 468                 # closer, and their feet nearer to the line: now two hands can meet across it
        b_ = Actor("man", 488, f=-1, e=ex(lx=.35, ly=-.9, by=.25, mc=.3, mw=.26), nod=-.6).body(-3, -2, lean=5).hands(-2, -1, B=Wd(x1, y1 + 6))
        a_ = Actor("man", 520, f=-1, e=SAD, seat="sila").body(-3, -2, lean=50).hands(-2, -1, F=Wd(x1 + 33, y1 + up - 106), B=Wd(x1 - 33, y1 + up - 106))

        def fn(u, feet, col, m, dy):
            L.plain(u, L.CA if feet < L.MID else L.CB, col)
            with cam(u, 555, camy(zz, feet), zz):
                m.draw(u, 1.0, over=lambda k, j: (bekal(k, x1, y1 + dy, 1.0), hand_draw(k, j.hB, j.s), dy and hand_draw(k, j.hF, j.s)))
        L.halves(q, lambda u: fn(u, 852, L.ROSE, a_, up), lambda u: fn(u, 1802, L.MINT, b_, 0), x=540 + (x1 - 555) * zz, gate=84)
        L.badges(q)

    def closing(q):
        L.halves(q, half(L.CA, L.MINT, SMILE), half(L.CB, L.MINT, SMILE))
        L.badges(q, gap=150)
        L.say(q, [("Belum terlambat.", -22, 84, "#ffffff"), ("Hari ni, kau A atau B?", 64, 84, L.YELLOW)], "", 1, 0, 9)
    for i, (fn, name, sub) in enumerate(((opening, "Papan pembuka", "say: dua baris"), (days, "Masa dan jumlah", "emas; barang dari dekat"), (passes, "Laluan senyap", "halves(gate=84)"),
                                         (closing, "Kad penutup", "soalan yang sama setiap episod"))):
        xx, yy = x + i % 2 * 366, 240 + i // 2 * 330
        S.label(xx + 172, _part(c, fn, (0, 525, W, 1275), xx, yy, 344) + 36, name, sub)
    for i, (col, name) in enumerate(((L.BLANK, "belum memilih"), (L.ROSE, "pilihan A"), (L.MINT, "pilihan B"))):
        xx = x + (0, 262, 486)[i]
        c.drawRoundRect(skia.Rect.MakeXYWH(xx, 908, 40, 40), 10, 10, P(col))
        c.drawRoundRect(skia.Rect.MakeXYWH(xx, 908, 40, 40), 10, 10, P(INK, 1, 3.4))
        text(c, name, xx + 52, 937, font("Poppins-SemiBold", 24), DARK, 1, "left")
    y = 1000
    text(c, "Kurang gangguan", x, y, font("Baloo2-ExtraBold", 38), RED, 1, "left")
    for i, q in enumerate(("Latar kosong sewarna, tiada perabot", "Kamera tidak bergerak", "Seorang bergerak, seorang lagi menunggu", "Satu ayat pada satu masa, di tempat yang sama",
                           "Tiada gambar bertindih: hilang, baru muncul", "CALM = True: semakan menjaga semuanya")):
        c.drawCircle(x + 10, y + 40 + i * 44, 6, P(RED))
        text(c, q, x + 32, y + 49 + i * 44, font("Poppins-SemiBold", 24), DARK, 1, "left")
    S.save(folder, "11-bingkai-tenang")


SHEETS = (cast, bones, moods, movement, poses, things, places, screen, series, divided, calm)


def _write(q):
    global KIND
    i, folder, KIND = q
    SHEETS[i](folder)


def main(folder, kind="png"):
    import multiprocessing as mp
    os.makedirs(folder, exist_ok=True)
    with mp.get_context("spawn").Pool(min(4, os.cpu_count() or 1)) as pool:
        pool.map(_write, [(i, folder, kind) for i in range(len(SHEETS))], chunksize=1)


def light(f):
    """An approved sheet for the package in Drive, which takes only small files: a fifth smaller. Edges are rounded by at most 2 of 255 steps, nobody can see that and the
    design lock allows 6; flat areas and the sheets in this folder stay exact."""
    import io
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.int16)
    flat = np.ones(a.shape[:2], bool)
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
        flat &= (np.roll(a, d, ax) == a).all(2)
    b = io.BytesIO()
    Image.fromarray(np.where(flat[..., None], a, np.minimum((a + 2) // 4 * 4, 255)).astype(np.uint8)).save(b, "WEBP", lossless=True, quality=100, method=6)
    return b.getvalue()


def _draw(i):
    DRAWN.clear()
    SHEETS[i](None)
    return next(iter(DRAWN.items()))


def same(folder, out):
    """The design lock: draws every reference sheet again and compares it with the approved pictures in folder.
    Returns True when nothing a viewer could notice has changed; otherwise the changed places are marked in pictures in out."""
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(min(4, os.cpu_count() or 1)) as pool:
        got = pool.map(_draw, range(len(SHEETS)), chunksize=1)
    fine = True
    for name, now in got:
        f = os.path.join(folder, name + ".webp")
        if not os.path.exists(f):
            print(f"  NEW     {name}: no approved picture yet")
            fine = False
            continue
        was = np.asarray(Image.open(f).convert("RGB"))
        if was.shape != now.shape:
            print(f"  CHANGED {name}: other size {was.shape[1]}x{was.shape[0]} -> {now.shape[1]}x{now.shape[0]}")
            fine = False
            continue
        d = np.abs(now.astype(np.int16) - was).max(2)
        n = int((d > 6).sum())                                            # another processor may round a colour differently, by 1 or 2
        if n <= 20:
            print(f"  ok      {name}")
            continue
        fine = False
        os.makedirs(out, exist_ok=True)
        y, x = np.nonzero(d > 6)
        mark = (was * .35 + 160).astype(np.uint8)
        mark[d > 6] = (232, 40, 40)
        Image.fromarray(mark).save(os.path.join(out, name + ".png"))
        print(f"  CHANGED {name}: {n} pixels between x {x.min()}-{x.max()}, y {y.min()}-{y.max()}  -> {os.path.join(out, name + '.png')}")
    return fine
