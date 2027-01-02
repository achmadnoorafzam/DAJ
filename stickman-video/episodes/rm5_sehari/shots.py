"""Apa yang dilihat dalam "RM5 Sehari". Bingkai tenang: latar sewarna, kamera tidak bergerak, seorang bergerak pada satu masa sementara yang seorang lagi menunggu
dan pudar sedikit, dan satu ayat pada satu masa di atas garisan. Masa dikira dalam ketukan muzik (K = 2/3 saat).
Tiga pentas sahaja: dua pilihan (tin di kiri, air manis di kanan), barang dari dekat, dan motor. Dalam setiap pentas, rest = (berapa pudar kerana menunggu,
berapa banyak dia ada di situ): pada hujung babak orang dan barang hilang ke latar kosong, dan yang baharu muncul. Latarnya sendiri tidak pernah berganjak."""
from acting import *
from split import *
from story import BEAT as K

Z = 1.36                                                                  # satu zum untuk hampir semua babak
TIN_X, AIR_X, TOP = 390, 690, GY - 199                                    # dua pilihan di kiri dan kanan dia, dan tinggi pelantarnya
ONE = .1                                                                  # sekeping RM5 di dalam tin (1.0 = penuh)
LOOK_L, LOOK_R = ex(lx=-1.0, mc=.05, mw=.2), ex(lx=.9, mc=.12, mw=.22)     # matanya ke tin, ke air manis
SIP = ex(happy=1, by=.25, mc=.05, mw=.10, mo=.10, blush=.75)
WANT = ex(lx=.9, ly=.25, eye=1.08, by=.35, ba=.5, mc=-.12, mw=.2, blush=.45)
BRAVE = ex(mc=.45, mw=.28, by=.12, ba=-.05, blush=.5)


# ================================================================= barang
IKAT = ((-15, -24, -14), (15, -24, 13), (0, -32, -1))                     # tiga keping wang dalam satu genggaman: (kanan, bawah, sudut)
BUKA = 105                                                                # penutup yang terbuka, dalam darjah


def rm5(c, x, y, s=.38, ang=0.0):
    """Sekeping RM5; (x, y) = tengahnya."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    col = "#62bd72"
    r = skia.Rect.MakeXYWH(-130, -64, 260, 128)
    c.drawRoundRect(r, 12, 12, P(col))
    c.drawRoundRect(skia.Rect.MakeXYWH(-112, -46, 224, 92), 8, 8, P(shade(col, -.30), 1, 6))
    text(c, "RM5", 0, 34, font("Poppins-Bold", 92), "#ffffff", stroke=shade(col, -.55), sw=14)
    c.drawRoundRect(r, 12, 12, P(INK, 1, 13))
    c.restore()


def air(c, x, y, s=1.0, isi=1.0, ang=0.0):
    """Secawan air manis dengan straw; (x, y) = tengah dasarnya. isi 0..1 = berapa banyak lagi di dalam."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    q = skia.Path()
    q.moveTo(-32, -92)
    q.lineTo(32, -92)
    q.lineTo(24, -4)
    q.quadTo(0, 2, -24, -4)
    q.close()
    c.drawLine(6, -40, 16, -136, P(INK, 1, 13))
    c.drawLine(6, -40, 16, -135, P("#ff6a63", 1, 6.4))
    c.drawPath(q, P("#ffffff", .62))
    c.save()
    c.clipPath(q, doAntiAlias=True)
    top = lerp(4, -80, isi)
    if isi > 0:
        c.drawRect(skia.Rect.MakeLTRB(-40, top, 40, 10), P(shader=lin((0, -84), (0, 0), ["#dfa673", "#b9743f"])))
        for a, b in ((-15, -10), (-3, -7), (10, -11), (-9, -20), (4, -19), (16, -21)):
            if b > top + 6:
                c.drawCircle(a, b, 5.4, P("#3a2420"))
    c.restore()
    c.drawLine(-22, -78, -17, -20, P("#ffffff", .6, 5))
    c.drawPath(q, P(INK, 1, 5))
    r = skia.Rect.MakeXYWH(-37, -101, 74, 12)
    c.drawRoundRect(r, 6, 6, P("#ffffff"))
    c.drawRoundRect(r, 6, 6, P(INK, 1, 5))
    c.restore()


def tin(c, x, y, s=1.0, isi=0.0, buka=0.0, masuk=0.0, duit=0.0):
    """Tin simpanan; (x, y) = tengah dasarnya. isi 0..1 = duit di dalamnya, nampak melalui tingkap. masuk 0..1 = sekeping lagi yang sedang jatuh di dalam.
    buka 0..1 = penutupnya terangkat pada engsel di kiri. duit 0..1 = berapa tinggi wang menjulang keluar dari tin yang terbuka."""
    col = "#3f86c9"
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for dx, dy, a in IKAT:
        if duit > .01:
            rm5(c, dx * (.4 + .6 * duit), -52 + (dy - 48) * duit, .38, 90 + a * duit)
    b = skia.Rect.MakeXYWH(-43, -92, 86, 92)
    c.drawRoundRect(b, 9, 9, P(shader=lin((-43, 0), (43, 0), [shade(col, .16), col, shade(col, -.18)], [0, .45, 1])))
    c.drawRoundRect(b, 9, 9, P(INK, 1, 5.4))
    w = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-25, -80, 50, 66), 9, 9)
    c.drawRRect(w, P("#173552"))
    c.save()
    c.clipRRect(w, True)
    for i in range(10):
        yy, on = -14 - 6.6 * (i + 1), clamp(isi * 10 - i)
        if not on and masuk > 0 and i == round(isi * 10):                 # sekeping yang sedang jatuh
            yy, on = yy - (56 + yy + 14) * (1 - ease_in(masuk, 2)), 1
        if on:
            rect(c, -25, yy + 6.6 * (1 - on), 50, 6.8 * on, "#62bd72" if i % 2 else "#7ccf8b")
            c.drawLine(-25, yy + 6.6 * (1 - on), 25, yy + 6.6 * (1 - on), P("#2e7a45", 1, 1.8))
    c.restore()
    c.drawRRect(w, P(INK, 1, 4.4))
    c.save()
    c.translate(-43, -97)
    c.rotate(-BUKA * buka)
    r = skia.Rect.MakeXYWH(-6, -9, 98, 18)
    c.drawRoundRect(r, 8, 8, P("#ffd766"))
    c.drawRoundRect(r, 8, 8, P(INK, 1, 5.4))
    c.drawRoundRect(skia.Rect.MakeXYWH(23, -4, 40, 5.6), 2.8, 2.8, P(INK))
    c.restore()
    c.restore()


def seikat(c, x, y, a=1.0, s=1.0):
    """Wang yang sama di tangan: (x, y) = tangannya, di bahagian bawah wang itu."""
    with layer(c, a):
        for dx, dy, r in IKAT:
            rm5(c, x + (dx - 14) * s, y + dy * s, .38 * s, 90 + r)


def asap(c, x, y, t, k=1.0):
    """Asap dari enjin: tiga kepul yang naik perlahan."""
    for i in range(3):
        u = (t / 3.6 + i / 3) % 1
        c.drawCircle(x + 20 * math.sin(u * 4.2 + i), y - 190 * u, 15 + 24 * u, P("#858b9b", .62 * k * min(1, u * 6) * (1 - u) ** .8))


def poket(c, j, k):
    """Dua poket yang ditarik keluar, kosong; k 0..1."""
    for sd in (-1, 1):
        x, y = j.hip[0] + sd * 19 * j.s, j.hip[1] + 4 * j.s
        q = poly([(x, y - 9 * j.s), (x + sd * 30 * k * j.s, y - 13 * j.s), (x + sd * 27 * k * j.s, y + 12 * j.s), (x, y + 13 * j.s)])
        c.drawPath(q, P("#ffffff", min(1, k * 4)))
        c.drawPath(q, P(INK, min(1, k * 4), 5))


# ================================================================= pentas
def dua_pilihan(c, feet, col, rest, orang, wang=None, isi=0.0, masuk=0.0, minum=None, note=None):
    """Pentas pertama: dia di tengah, tin di kiri, air manis di kanan. orang(c) melukis dia. wang = (x, y, sudut) sekeping RM5 yang sedang masuk ke dalam tin;
    minum = None: cawan masih di tempatnya; note = (x, y, sudut) RM5 yang ditinggalkan di sebelah kanan."""
    plain(c, feet, col)
    with cam(c, 540, camy(Z, feet), Z), waits(c, *rest):
        plinth(c, TIN_X, GY, col)
        plinth(c, AIR_X, GY, col)
        if wang:
            rm5(c, *wang[:2], .38, wang[2])
        tin(c, TIN_X, TOP, 1.0, isi, masuk=masuk)
        if minum is None:
            air(c, AIR_X, TOP)
        if minum:                                                         # cawan itu keluar dari belakang RM5
            orang(c)
        if note:
            rm5(c, *note[:2], .38, note[2])
        if not minum:
            orang(c)


# ================================================================= 1. mula, 2. pilih: satu gerakan panjang
P0 = 6 * K                                                                # di sini "pilih" bermula; u = detik sejak "mula"


def di_tengah(f=1):
    """Dia dengan RM5 di tangan, memandang duit itu."""
    return Actor("man", 540, f=1, e=NEUTRAL, nod=.42).hands(-2, -1, F=(20, 62), B=(44, 52))


def lukis(c, m, u):
    """Melukis m, dengan sendi-sendinya yang boleh dibaca semasa ia dilukis (m.pose_now)."""
    return m.draw(c, u, under=lambda k, j: setattr(m, "pose_now", j))


def menimbang(m, a=1.4 * K):
    """Dia mengangkat muka: memandang tin, kemudian air manis."""
    m.body(a, a + .5, nod=-.05).feel(a + .8 * K, LOOK_L, .3).feel(a + 2.3 * K, LOOK_R, .3)
    return m


def nota(u, t0, t1):
    """RM5 di tangan jauhnya: dari genggaman biasa ke cara ia diletakkan."""
    k = ss(u, t0, t1)
    return lambda c, x, y: rm5(c, x + lerp(-20, 26, k), y + lerp(-14, 21, k), .38, lerp(-4, 0, k))


def A_mengambil(c, u, feet, rest, col):
    """A: RM5 diletakkan, air manis diambil dan diminum."""
    a, b, sip = P0 + 1.0 * K, P0 + 1.8 * K, P0 + 3.6 * K
    m = menimbang(di_tengah())
    m.hands(a, b, B=Wd(662, TOP - 46)).body(a, b, lean=9, nod=.15)
    m.hands(b + .3 * K, b + 1.1 * K, B="rest").hands(b + .2 * K, b + .9 * K, F=Wd(664, TOP - 62))
    got = b + .9 * K
    m.hands(got + .1 * K, sip, F=(9, 46)).body(got + .1 * K, sip, lean=0, nod=.12).feel(sip - .3, SIP, .3)
    m.hold("B", nota(u, a, b), t1=b, where="mid")
    isi, k_ = 1 - .72 * ss(u, sip + .1, sip + 2.6 * K), ss(u, got, sip)

    def minum(k, x, y):
        """Cawan di tangannya; apabila sampai, hujung strawnya tepat di mulut."""
        h = m.pose_now.head
        cx, cy = lerp(x + 26, h[0] + 5, k_), lerp(y + 62, h[1] + 180, k_)
        air(k, cx, cy, 1.0, isi, -2 * k_)
        arm_top(k, m.pose_now, LOOKS["man"])
    if u >= got:
        m.hold("F", minum, where="over")
    dua_pilihan(c, feet, col, rest, lambda k: lukis(k, m, u), minum=True if u >= got else None, note=(688, TOP - 25, 0) if u >= b else None)


def ke_tin(m, t0, u):
    """Dia berpaling ke kiri dan memasukkan RM5 ke dalam tin; t0 = saat ia mula berpaling. -> (wang yang sedang masuk, duit yang jatuh di dalam, saat ia masuk)"""
    up, drop = t0 + .5 * K, t0 + 1.3 * K
    done = drop + .75 * K
    m.turn(t0, -1)
    m.hands(up, drop, F=Wd(TIN_X, TOP - 190), B=(10, 108)).body(up, drop, lean=8, nod=.1)
    m.hands(drop, done, F=Wd(TIN_X, TOP - 112)).body(drop, done, nod=.35)
    m.hands(done + .2 * K, done + 1.0 * K, F="rest", B="rest").body(done + .2 * K, done + 1.0 * K, lean=0, nod=.2)
    k = ss(u, up, drop)
    m.hold("F", lambda c, x, y: rm5(c, x + lerp(-12, 0, k), y + lerp(-20, 38, k), .38, lerp(5, 90, k)), t0=t0 + .2, t1=drop)
    wang = (TIN_X, lerp(TOP - 152, TOP - 52, ss(u, drop, done)), 90) if drop <= u < done else None
    return wang, prog(u, done - .05, done + .28), done


def B_menyimpan(c, u, feet, rest, col, t0=P0 + 6.95 * K):
    """B: memandang air manis itu, menelan air liur, kemudian berpaling dan menyimpan RM5."""
    m = menimbang(di_tengah())
    m.feel(P0 + 5.7 * K, WANT, .35).body(P0 + 6.2 * K, P0 + 6.5 * K, nod=.22).body(P0 + 6.5 * K, P0 + 6.9 * K, nod=-.02)
    m.hold("B", nota(0, 1, 2), t1=t0 + .2, where="mid")
    m.feel(t0 + .1, BRAVE, .3)
    wang, masuk, done = ke_tin(m, t0, u)
    m.feel(done + 1.0 * K, mixe(WANT, LOOK_L, .3), .3).feel(done + 1.9 * K, SMILE, .35)
    dua_pilihan(c, feet, col, rest, lambda k: m.draw(k, u), wang, 0, masuk)
    return done


def mula(c, t, d, A):
    halves(c, lambda q: A_mengambil(q, t, CA, (0, 1), BLANK), lambda q: B_menyimpan(q, t, CB, (0, 1), BLANK))
    badges(c, gap=lerp(92, 150, smooth(1 - prog(t, d - .5, d - .2))))
    say(c, [("RM5 setiap hari.", -22, 72, "#ffffff"), ("DUIT SAMA. HIDUP BERBEZA.", 62, 78, YELLOW)], "", t, -1, 5.6 * K)


def pilih(c, t, d, A):
    u = t + P0
    swap = ss(t, 5.0 * K, 5.7 * K)
    ra, rb, di = swap, ss(t, .5 * K, 1.1 * K) * (1 - swap), there(t, d, comes=False)
    halves(c, lambda q: A_mengambil(q, u, CA, (ra, di), mixc(BLANK, ROSE, ss(t, 2.7 * K, 3.9 * K))),
           lambda q: B_menyimpan(q, u, CB, (rb, di), mixc(BLANK, MINT, ss(t, 9.0 * K, 10.2 * K))))
    badges(c, rest=(ra, rb))
    say(c, "HARI 1", "", t, 0, 2.05 * K)
    say(c, "Beli air manis.", "A", t, 2.1 * K, 5.0 * K)
    say(c, "Simpan dalam tin.", "B", t, 7.4 * K, 10.9 * K)


# ================================================================= 3. hari: 365 hari, hanya dua barang itu
def hari(c, t, d, A):
    u = smooth(prog(t, .8 * K, 4.3 * K))                                  # air turun dan duit naik sama laju
    dekat, di = 3.3, there(t, d)

    def atas(q):
        plain(q, CA, ROSE)
        with cam(q, 540, camy(dekat, CA - 14), dekat), waits(q, 0, di):
            contact(q, 540, 1.0, GY + 2, .22, 46)
            air(q, 540, GY, isi=1 - u)

    def bawah(q):
        plain(q, CB, MINT)
        with cam(q, 540, camy(dekat, CB - 14), dekat), waits(q, 0, di):
            contact(q, 540, 1.0, GY + 2, .22, 56)
            tin(q, 540, GY, isi=lerp(ONE, 1, u))
    halves(c, atas, bawah)
    badges(c, rest=(1 - ss(t, 0, .25), 0))
    say(c, f"HARI {round(lerp(1, 365, u))}", "", t, 0, d - .03, wide="HARI 365", counts=u < 1)


# ================================================================= 4. setahun: jumlah yang sama, habis dan masih ada
def pegang_cawan(u, t0):
    """A memegang cawan kosong; dari t0 dia menterbalikkannya: tiada apa-apa lagi."""
    m = Actor("man", 540, f=1, e=NEUTRAL, nod=.45).hands(-2, -1, F=(40, 60))
    m.hands(t0, t0 + .9 * K, F=(84, 34)).body(t0, t0 + .9 * K, nod=.3)
    return m.feel(t0 + 1.1 * K, SAD, .4).body(t0 + 1.5 * K, t0 + 2.3 * K, nod=.5)


def setahun(c, t, d, A):
    ta, tb = 3.5 * K, 6.1 * K
    swap = ss(t, 5.7 * K, 6.3 * K)
    ra, rb, di = swap, ss(t, 3.1 * K, 3.7 * K) * (1 - swap), there(t, d)

    def atas(q):
        plain(q, CA, ROSE)
        with cam(q, 540, camy(Z, CA), Z), waits(q, ra, di):
            m = pegang_cawan(t, ta)
            k = ss(t, ta, ta + 1.0 * K)
            m.hold("F", lambda c_, x, y: air(c_, x + lerp(12, 4, k) + 40 * math.sin(math.pi * k) * .2, y + lerp(48, -40, k), 1.0, 0, 168 * k))
            m.draw(q, t)
            v = prog(t, ta + 1.05 * K, ta + 1.9 * K)                      # setitik yang terakhir
            if 0 < v < 1:
                x, y = m.j.hF[0] - 10, m.j.hF[1] + 92 + 190 * v * v
                oval(q, x, y, 6, 8, "#b9743f", 1 - v ** 6)

    def bawah(q):
        plain(q, CB, MINT)
        with cam(q, 540, camy(Z, CB), Z), waits(q, rb, di):
            m = Actor("man", 540, f=1, e=NEUTRAL, nod=.45).hands(-2, -1, F=(26, 84), B=(58, 78))
            m.hands(tb, tb + .8 * K, F=(28, 62), B=(60, 56)).feel(tb + .3, JOY, .35).body(tb, tb + .8 * K, nod=.05)
            m.hold("F", lambda c_, x, y: tin(c_, x + 16, y + 12, 1.0, 1), where="mid")
            m.draw(q, t)
    halves(c, atas, bawah)
    badges(c, rest=(ra, rb))
    say(c, "1 TAHUN = RM1,825", "", t, .5 * K, 3.3 * K)
    say(c, "Habis.", "A", t, ta + .4 * K, 5.95 * K)
    say(c, "Masih ada.", "B", t, tb + .2 * K, 8.8 * K)


# ================================================================= 5. rosak, 6. bayar: hari yang sama, motor yang sama
KIRI, DIA, MOTOR = 245, 405, 706
ROSAK = 6 * K                                                             # di sini "bayar" bermula; u = detik sejak "rosak"


def pentas_motor(c, feet, col, rest, t, orang, barang=None, berasap=0.0, lampu=0.0, x=540, z=Z):
    """Pentas kedua: pelantar dengan barangnya di kiri, dia, dan motornya di kanan."""
    plain(c, CA if feet < MID else CB, col)
    with cam(c, x, camy(z, feet), z), waits(c, *rest):
        if barang:
            plinth(c, KIRI, GY, col)
            barang(c)
        motor(c, MOTOR, GY + 4, 1.0, 1, col="#6d84a8", basket=False)
        if lampu > 0:                                                     # lampunya menyala: kuning dan pendek, tidak menyilaukan
            lx, ly = MOTOR + 95, GY - 190
            c.drawPath(poly([(lx + 4, ly - 9), (lx + 150, ly - 34), (lx + 150, ly + 52), (lx + 4, ly + 9)]),
                       P(shader=lin((lx, 0), (lx + 150, 0), [C("#ffe27a", .75 * lampu), C("#ffe27a", 0)])))
            oval(c, lx, ly, 7, 11, "#ffe27a", lampu)
            c.drawOval(skia.Rect.MakeLTRB(lx - 7, ly - 11, lx + 7, ly + 11), P(INK, 1, 3.6))
        if berasap > 0:
            asap(c, MOTOR - 4, GY - 96, t, berasap)
        orang(c)


def kecewa():
    """Mereka berdua, di sebelah motor yang rosak."""
    return Actor("man", DIA, f=1, e=WORRY, nod=.1).hands(-2, -1, F=(20, 112), B=(10, 116)).body(1.2 * K, 2.2 * K, nod=.55, lean=3).feel(1.4 * K, SAD, .5)


def A_kosong(c, u, rest):
    p = ROSAK
    m = kecewa()
    m.hands(p + .8 * K, p + 1.4 * K, F=(-8, 108), B=(8, 108)).hands(p + 1.5 * K, p + 2.2 * K, F=(-32, 106), B=(32, 106)).body(p + .8 * K, p + 1.4 * K, nod=.3)
    m.feel(p + 2.2 * K, EMPTY, .4).body(p + 2.6 * K, p + 3.6 * K, nod=.75, lean=5)
    k = ss(u, p + 1.5 * K, p + 2.2 * K)
    pentas_motor(c, CA, ROSE, rest, u, lambda q: m.draw(q, u, mid=(lambda k_, j: poket(k_, j, k)) if k > 0 else None), lambda q: air(q, KIRI, TOP, isi=0), 1)


def B_ada(c, u, rest):
    """B: berpaling ke tin, mengangkat penutupnya, mengambil wang, dan membayar. Hanya satu tangan yang bekerja."""
    p = ROSAK
    t0 = p + 5.6 * K                                                      # dia berpaling ke tin
    buka = t0 + 1.2 * K
    ambil, baik = buka + 1.3 * K, p + 10.0 * K                            # saat dia memegang wang, saat motornya hidup
    sudut = lambda t: smooth(prog(t, buka, buka + .9 * K))

    def tepi(t):
        """Hujung penutup, selagi tangannya sampai."""
        a = math.radians(min(50, BUKA * sudut(t)))
        return Wd(KIRI - 43 + 92 * math.cos(a), TOP - 97 - 92 * math.sin(a))
    m = kecewa()
    m.body(t0 - .3, t0 + .2, nod=.1, lean=0).turn(t0, -1).feel(t0 + .1, SOFT, .3)
    m.hands(t0 + .4 * K, buka, F=tepi, B="rest").body(t0 + .4 * K, buka, lean=8, nod=.2)
    m.hands(buka + .45 * K, ambil, F=Wd(KIRI + 14, TOP - 100))
    m.turn(ambil + .35 * K, 1).hands(ambil + .1 * K, ambil + 1.1 * K, B=(88, 52)).body(ambil + .2 * K, ambil + 1.0 * K, lean=0, nod=0)
    m.feel(ambil + .3 * K, SMILE, .3).feel(baik, JOY, .3).hands(baik + .5 * K, baik + 1.3 * K, B="rest")
    lepas, habis = baik - .7 * K, ss(u, baik - .15 * K, baik + .25 * K)
    m.hold("F", seikat, t0=ambil, t1=lepas)

    def orang(q):
        m.draw(q, u)
        if lepas <= u < baik + .1 * K:                                    # wang itu pergi ke enjin: dibayar
            k = smooth(prog(u, lepas, baik + .1 * K))
            x, y = m.j.hB
            seikat(q, lerp(x, MOTOR + 4, k), lerp(y, GY - 66, k) - 50 * math.sin(math.pi * k), 1 - ss(k, .72, 1), 1 - .3 * k)
    naik = ss(u, buka + .35 * K, buka + 1.1 * K)
    pentas_motor(c, CB, MINT, rest, u, orang, lambda q: tin(q, KIRI, TOP, 1.0, 1 - naik, sudut(u), duit=naik if u < ambil else 0),
                 1 - habis, ss(u, baik, baik + .2))


def rosak(c, t, d, A):
    di = there(t, d, goes=False)
    halves(c, lambda q: A_kosong(q, t, (0, di)), lambda q: B_ada(q, t, (0, di)))
    badges(c, rest=(1 - ss(t, 0, .25), 0))
    say(c, "MOTOR ROSAK", "", t, .7 * K, 5.0 * K)


def bayar(c, t, d, A):
    u = t + ROSAK
    swap = ss(t, 5.0 * K, 5.6 * K)
    ra, rb, di = swap, ss(t, .2 * K, .8 * K) * (1 - swap), there(t, d, comes=False)
    halves(c, lambda q: A_kosong(q, u, (ra, di)), lambda q: B_ada(q, u, (rb, di)))
    badges(c, rest=(ra, rb))
    say(c, "Terpaksa hutang.", "A", t, 2.0 * K, 5.0 * K)
    say(c, "Bayar tunai.", "B", t, 8.8 * K, 11.7 * K)


# ================================================================= 7. hulur: tin itu melepasi garisan
ZH, XH, HA, HB = 1.66, 555, 852, 1802                                     # lebih dekat daripada babak lain, dan kaki mereka dekat dengan garisan: tangan dapat bertemu
DB, DA, LALU = 488, 520, 415                                              # B berdiri, A duduk bersandar pada motornya, dan di mana tin itu melepasi garisan
NAIK = (HB - HA) / ZH                                                     # beza tinggi antara dunia bawah dan dunia atas
ATAS = ex(lx=.35, ly=-.9, by=.25)                                         # matanya ke atas


def laluan(t):
    """Tengah dasar tin itu dalam dunia B: di tangannya, dihulur ke atas, kemudian di riba A."""
    a, b = ss(t, 1.7 * K, 3.4 * K), ss(t, 5.8 * K, 7.3 * K)
    x = lerp(DB - 30, LALU, a) - 46 * math.sin(math.pi * a)
    return lerp(x, DA - 78, b), lerp(lerp(GY - 224, GY - 468, a), GY - 44 - NAIK, b)


def B_menghulur(c, t, rest):
    m = Actor("man", DB, f=-1, e=SOFT, nod=.5, seed=7)
    lepas = 5.8 * K
    bawah = lambda dx: (lambda q: Wd(laluan(min(q, lepas))[0] + dx, laluan(min(q, lepas))[1] + 6))
    m.hands(-2, -1, F=bawah(27), B=bawah(-4)).hands(2.1 * K, 3.1 * K, F="rest")           # dihulur dengan tangan kanan, yang tidak menutup mukanya
    m.body(.7 * K, 1.4 * K, nod=-.6).feel(.8 * K, mixe(SAD, ATAS, .6), .35).feel(2.0 * K, mixe(SMILE, ATAS, .6), .4).body(1.9 * K, 3.4 * K, lean=5)
    m.hands(lepas + .1 * K, lepas + 1.0 * K, B="rest").body(lepas + .1 * K, lepas + 1.0 * K, lean=0)

    def depan(k, j):
        if t < 7.4 * K:
            tin(k, *laluan(t))
        if t < 2.7 * K:
            arm_top(k, j, LOOKS["man"])
        if t < lepas + .1 * K:
            hand_draw(k, j.hB, j.s)
    pentas_motor(c, HB, MINT, rest, t, lambda q: m.draw(q, t, over=depan), lampu=1, x=XH, z=ZH)


def A_menerima(c, t, rest):
    m = Actor("man", DA, f=-1, e=EMPTY, seat="sila", nod=.9, lean=16)
    atas = lambda dx: (lambda q: Wd(laluan(max(q, 4.8 * K))[0] + dx, laluan(max(q, 4.8 * K))[1] + NAIK - 88))
    m.hands(-2, -1, F=(40, 128), B=(52, 118))
    m.body(3.5 * K, 4.1 * K, nod=.3).feel(3.6 * K, ex(ba=.5, by=.4, eye=1.12, mc=-.05, mw=.18, ly=.5, lx=.3), .35)
    m.hands(4.3 * K, 5.5 * K, F=atas(44), B=atas(-42)).body(4.3 * K, 5.5 * K, lean=52, nod=.1)
    m.body(5.8 * K, 7.3 * K, lean=6, nod=.6).feel(6.6 * K, ex(ba=.45, by=.15, mc=.08, mw=.2, blush=.4, ly=.25), .4).feel(9.3 * K, MOVED, .5)
    pentas_motor(c, HA, ROSE, rest, t, lambda q: m.draw(q, t), berasap=1, x=XH, z=ZH)
    if t > 2.0 * K:                                                       # di atas garisan, tin yang sama dilukis sekali lagi: di hadapan A, di bawah tangannya
        with cam(c, XH, camy(ZH, HA), ZH), waits(c, 0, rest[1]):
            x, y = laluan(t)
            tin(c, x, y + NAIK)
            if t > 4.8 * K:
                hand_draw(c, m.j.hB, m.j.s)
                arm_top(c, m.j, LOOKS["man"])


def hulur(c, t, d, A):
    ra, di = ss(t, 1.2 * K, 1.8 * K) * (1 - ss(t, 3.2 * K, 3.7 * K)), there(t, d)
    halves(c, lambda q: A_menerima(q, t, (ra, di)), lambda q: B_menghulur(q, t, (0, di)), x=(LALU - XH) * ZH + 540, gate=106 * ss(t, 2.3 * K, 2.9 * K) * (1 - ss(t, 7.0 * K, 7.6 * K)))
    badges(c, rest=(max(ra, 1 - ss(t, 0, .25)), 0))
    say(c, "Mula dengan RM5.", "B", t, 7.8 * K, 11.6 * K)


# ================================================================= 8. semula, 9. akhir: pilihan kedua
def B_melihat(c, t, t0, rest):
    """B di sebelah motornya yang sudah baik. Pelantarnya kosong: tin itu sudah di atas. Dia melihat A, dan gembira pada t0."""
    m = Actor("man", DIA, f=1, e=mixe(SMILE, ATAS, .6), nod=-.5, seed=7)
    m.feel(t0, JOY, .35).body(t0 + .1, t0 + .4, nod=-.1).body(t0 + .4, t0 + .8, nod=-.4).feel(t0 + 4.4 * K, SMILE, .4).body(t0 + 4.2 * K, t0 + 5.2 * K, nod=0)
    pentas_motor(c, CB, MINT, rest, t, lambda q: m.draw(q, t), lambda q: None)


def A_lagi(c, u, di):
    """A di tempat yang sama seperti pada mulanya. Dia memandang air manis itu, kemudian berpaling ke tin."""
    t0 = 3.95 * K                                                         # RM5 itu masuk pada ketukan 6, tepat bersama nota keempat
    m = di_tengah()
    m.body(.6 * K, 1.1 * K, nod=-.02).feel(.7 * K, WANT, .3).body(2.3 * K, 2.6 * K, nod=.2).body(2.6 * K, 3.0 * K, nod=-.02).feel(t0 - .1, BRAVE, .3)
    m.hold("B", nota(0, 1, 2), t1=t0 + .2, where="mid")
    wang, masuk, done = ke_tin(m, t0, u)
    m.feel(done + .6 * K, SMILE, .35).body(done + 2.6 * K, done + 3.4 * K, nod=0)
    warna = mixc(mixc(ROSE, BLANK, ss(u, 0, .4)), MINT, ss(u, done, done + 1.2 * K))                      # pilihan lama dilepaskan, kemudian yang baharu
    dua_pilihan(c, CA, warna, (0, di), lambda k: m.draw(k, u), wang, 0, masuk)


def semula(c, t, d, A):
    rb, di = ss(t, .5 * K, 1.1 * K) * (1 - ss(t, 6.0 * K, 6.6 * K)), there(t, d, goes=False)
    halves(c, lambda q: A_lagi(q, t, di), lambda q: B_melihat(q, t, 6.6 * K, (rb, di)))
    badges(c, rest=(0, rb))
    say(c, "HARI 1", "", t, .5 * K, 2.5 * K)
    say(c, "Simpan dalam tin.", "A", t, 6.0 * K, 8.85 * K)


def akhir(c, t, d, A):
    u = t + 9 * K
    halves(c, lambda q: A_lagi(q, u, 1), lambda q: B_melihat(q, u, 6.6 * K, (0, 1)))
    badges(c, gap=lerp(92, 150, ss(t, 0, .3)))
    say(c, [("Belum terlambat.", -22, 72, "#ffffff"), ("Hari ni, kau A atau B?", 62, 78, YELLOW)], "", t, .1 * K, 99)
