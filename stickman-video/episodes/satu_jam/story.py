"""Satu Jam, episod 1 siri "Dua Pilihan". Skrin terbahagi dua: atas A, bawah B, orang yang sama dengan telefon yang sama. Beza mereka satu jam setiap malam.
Tiada suara: muzik bercerita bersama gambar, dan semua ayat ditulis di tengah skrin (ayat-ayatnya ada dalam shots.py, di babaknya sendiri)."""
TITLE = "Satu Jam"
VOICES, LINES = {}, []                                     # muzik dan teks sahaja

BEAT = .6                                                  # satu ketukan muzik (100 seminit). Setiap babak bermula tepat pada ketukan, jadi gambar dan muzik bergerak serentak


def _film(*rows):
    """(babak, berapa ketukan, peralihan) -> PLAN"""
    return [(name, None, 0, n * BEAT, tr) for name, n, tr in rows]


PLAN = _film(
    ("mula", 6, ("cut", 0)),                               # dua gambar yang serupa: orang, telefon dan jam yang sama
    ("pilih", 10, ("cut", 0)),                             # skrin yang sama, jari yang memilih berbeza
    ("ulang1", 1, ("cut", 0)),                             # malam demi malam: A dan B bertukar gambar selang seketukan
    ("ulang2", 1, ("cut", 0)),
    ("ulang3", 1, ("cut", 0)),
    ("ulang4", 1, ("cut", 0)),
    ("seratus", 8, ("cut", 0)),                            # A seronok, B gagal lagi... dan mencuba lagi
    ("setahun", 12, ("cut", 0)),                           # A bosan, B menerima upah pertama
    ("tiga", 12, ("cut", 0)),                              # A masih sama, B ada kedai. 1,095 jam yang sama. Telefon A mati
    ("jatuh", 4, ("cut", 0)),                              # telefon itu jatuh, garisan tengah melentur
    ("jumpa", 8, ("cut", 0)),                              # garisan putus, B menyambutnya dan mendongak
    ("baiki", 4, ("cut", 0)),                              # muka A yang menunggu, tangan B yang bekerja
    ("hulur", 8, ("cut", 0)),                              # telefon itu pulang: tangan bertemu tangan merentas garisan
    ("semula", 6, ("fade", .30)),                          # skrin yang sama seperti malam pertama. Kali ini jari A memilih yang lain
    ("akhir", 7.5, ("cut", 0)),                            # Belum terlambat
)

LOOKED_AT = {"jumpa": "Garisan putus dan dia terjun meniarap: kedua-dua kakinya melunjur ke belakang serentak"}

ABOUT = dict(
    plot="Dua orang yang sama, telefon yang sama, satu jam setiap malam. Di atas, A menonton video lucu. Di bawah, B belajar membaiki telefon dan gagal berkali-kali. "
         "Tiga tahun kemudian jamnya sama banyak, 1,095 jam, tetapi B sudah ada kedai sendiri. Telefon A rosak dan jatuh merentas garisan tengah, terus ke tangan B. "
         "B membaikinya dan menghulurnya semula. Malam itu A memilih sekali lagi, dan kali ini dia memilih untuk belajar.",
    people="Lelaki biasa, dua kali: A di atas dan B di bawah. Seorang jiran dan seorang pelanggan", thing="Telefon, dan jam dinding pada pukul sepuluh",
    end="Belum terlambat. Malam ni, kau A atau B?",
    captions=["Telefon sama. Masa sama. Satu jam setiap malam. Jujur: malam tadi kau A atau B?",
              "Tiga tahun, satu jam semalam, jadi 1,095 jam. Kalau mula malam ni, apa satu benda yang kau nak belajar?",
              "B pun gagal berkali-kali. Bezanya, dia cuba lagi esoknya. Apa benda yang kau pernah gagal, tapi tak berhenti?"],
    who={})
