"""RM5 Sehari, episod 2 siri "Dua Pilihan". Skrin terbahagi dua: atas A, bawah B, orang yang sama dengan RM5 yang sama setiap hari.
Tiada suara: muzik bercerita bersama gambar. Pemilik minta "kurangkan distraction", jadi latarnya kosong, kamera tidak bergerak, seorang sahaja bergerak pada satu
masa, dan hanya ada satu ayat pada satu masa, sentiasa di tempat yang sama. Warna latar ialah pilihan mereka: krim = belum memilih, merah jambu = A, hijau = B."""
TITLE = "RM5 Sehari"
VOICES, LINES = {}, []                                     # muzik dan teks sahaja
CALM = True                                                # audit menjaga janji di atas: satu ayat, satu orang bergerak pada satu masa
TOGETHER = {"hulur": "B melepaskan tin dan A mengangkatnya: satu gerakan oleh dua orang"}

BEAT = 2 / 3                                               # satu ketukan muzik (90 seminit, 20 bingkai). Setiap babak bermula tepat pada ketukan


def _film(*rows):
    """(babak, berapa ketukan, peralihan) -> PLAN"""
    return [(name, None, 0, n * BEAT, tr) for name, n, tr in rows]


# Tiga ketukan satu bar: setiap babak bermula pada bar baharu. Tiada gambar yang bertindih: orang hilang ke latar kosong, kemudian yang baharu muncul (`there`)
PLAN = _film(
    ("mula", 6, ("cut", 0)),                               # dua gambar yang sama: dia, RM5, tin di kiri, air manis di kanan
    ("pilih", 12, ("cut", 0)),                             # A mengambil air manis. B berpaling dan masukkan RM5 ke dalam tin
    ("hari", 6, ("cut", 0)),                               # 365 hari: air di dalam cawan turun, duit di dalam tin naik
    ("setahun", 9, ("cut", 0)),                            # RM1,825 yang sama. Cawan A kosong, tin B penuh
    ("rosak", 6, ("cut", 0)),                              # dua gambar yang sama sekali lagi: motor rosak
    ("bayar", 12, ("cut", 0)),                             # poket A kosong. B membuka tin
    ("hulur", 12, ("cut", 0)),                             # tin kosong itu naik melepasi garisan, dari tangan B ke tangan A
    ("semula", 9, ("cut", 0)),                             # gambar pertama sekali lagi. Kali ini A berpaling ke tin
    ("akhir", 7, ("cut", 0)),                              # Belum terlambat
)

ABOUT = dict(
    plot="Orang yang sama, RM5 yang sama setiap hari. Di atas, A membeli air manis. Di bawah, B menahan dahaga dan memasukkan RM5 itu ke dalam tin. Setahun kemudian jumlahnya "
         "sama, RM1,825: yang di atas sudah habis diminum, yang di bawah masih ada. Kemudian motor mereka rosak. A terpaksa berhutang, B bayar tunai. B nampak A terduduk di sebelah "
         "motornya, lalu menghulurkan tin yang sudah kosong itu ke atas, merentas garisan. A memilih sekali lagi, dan kali ini RM5 itu masuk ke dalam tin.",
    people="Lelaki biasa, dua kali: A di atas dan B di bawah", thing="Tin simpanan dengan tingkap kecil, dan sekeping RM5",
    end="Belum terlambat. Hari ni, kau A atau B?",
    captions=["RM5 sehari nampak kecil. Setahun jadi RM1,825. Jujur: RM5 kau hari ni pergi ke mana?",
              "B tak bagi duit. Dia bagi tin kosong. Kalau kau di tempat B, kau bagi duit atau bagi tin?",
              "Motor rosak tak tunggu hari gaji. Apa cara kau simpan duit untuk hari macam tu?"],
    who={})
