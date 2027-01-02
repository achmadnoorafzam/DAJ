"""Panduan Stickman: the guide for the owner, in Malay, with the approved reference sheets.

  python3 buat_panduan.py        -> output/panduan.docx   (Google Drive turns it into a Google Doc)
                                    output/rujukan/*.png  (the sheets in full size)

Run it again when the design has grown (new character, prop or place): the pictures come from the skill, the words are below.
Needs python-docx and Pillow, and the drawing part of the skill (setup.sh draw) for the cover."""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
IMG = os.path.join(OUT, "img")
SKILL = os.path.join(HERE, "..", "..", ".claude", "skills", "stickman-video")


def cover(f):
    """The whole cast in front of the kampung."""
    sys.path.insert(0, os.path.join(SKILL, "engine"))
    import acting as A
    import skia
    top, g = 960, .52
    sf = skia.Surface(2160, 900)
    c = sf.getCanvas()
    c.scale(2, 2)
    c.translate(0, -top)
    A.kampung(c, "dusk", cx=600, cy=960, z=1.0, t=1.0, house=False)
    c.translate(0, A.GY + 96)
    c.scale(g, g)
    c.translate(0, -A.GY)
    for i, (who, face, e) in enumerate([("father", 1, A.SMILE), ("mother", 1, A.WARM), ("hub_home", 1, A.SMILE), ("wife", -1, A.JOY), ("girl_school", -1, A.JOY),
                                        ("boy", 1, A.JOY), ("hub_rich", 1, A.SOFT), ("woman", -1, A.SMUG), ("tycoon", 1, A.SMUG), ("neighbour", -1, A.SMILE),
                                        ("doctor", -1, A.SOFT), ("man", -1, A.SMILE)]):
        A.Actor(who, (62 + i * 87) / g, f=face, e=e, seed=i).draw(c, .6 + i * .37)
    sf.makeImageSnapshot().save(f, skia.kPNG)


if sys.argv[1:2] == ["--cover"]:
    cover(sys.argv[2])
    sys.exit()

from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

os.makedirs(IMG, exist_ok=True)
os.makedirs(os.path.join(OUT, "rujukan"), exist_ok=True)
home = os.path.expanduser(os.environ.get("STICKMAN_HOME", "~/.cache/stickman"))
muka = os.path.join(IMG, "muka.png")
subprocess.run([os.path.join(home, "render", "bin", "python"), os.path.abspath(__file__), "--cover", muka], check=True, env=dict(os.environ, OMP_NUM_THREADS="1"))
Image.open(muka).convert("RGB").resize((1800, 750), Image.LANCZOS).save(os.path.join(IMG, "muka.jpg"), quality=90, optimize=True)
for f in sorted(glob.glob(os.path.join(SKILL, "references", "sheets", "*.webp"))):
    n, im = os.path.basename(f)[:-5], Image.open(f).convert("RGB")
    im.resize((1700, round(im.height * 1700 / im.width)), Image.LANCZOS).save(os.path.join(IMG, n + ".jpg"), quality=88, optimize=True)
    im.save(os.path.join(OUT, "rujukan", n + ".png"), optimize=True)

INK, SOFTINK, LINE, HEAD = "2B2A33", "5B5966", "D9D3C4", "FFE9A8"
WIDTH = 17.0                                                              # cm of text on an A4 page
d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)


def style(name, font, size, bold=False, col=INK, before=0, after=6, line=1.15, keep=False):
    s = d.styles[name]
    s.font.name, s.font.size, s.font.bold, s.font.italic = font, Pt(size), bold, False
    s.font.color.rgb = RGBColor.from_string(col)
    rp = s.element.get_or_add_rPr()
    rf = rp.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rp.append(rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), font)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(k)) is not None:
            del rf.attrib[qn(k)]
    for k in ("w:spacing", "w:kern"):
        for e in rp.findall(qn(k)):
            rp.remove(e)
    f = s.paragraph_format
    f.space_before, f.space_after, f.line_spacing, f.keep_with_next = Pt(before), Pt(after), line, keep


BODY = "Nunito"
style("Normal", BODY, 11)
style("Title", "Poppins", 26, True, before=8, after=2, line=1.0)
style("Subtitle", BODY, 13, False, SOFTINK, after=10)
style("Heading 1", "Poppins", 17, True, before=22, after=6, line=1.0, keep=True)
style("Heading 2", "Poppins", 12.5, True, before=12, after=4, line=1.0, keep=True)
style("List Bullet", BODY, 11, after=3)
style("List Number", BODY, 11, after=3)
b = d.styles["Title"].element.find(qn("w:pPr")).find(qn("w:pBdr"))
if b is not None:
    b.getparent().remove(b)


def text(par, s):
    """**bold** inside a line."""
    for i, bit in enumerate(s.split("**")):
        if bit:
            par.add_run(bit).bold = True if i % 2 else None
    return par


def p(s, st=None, after=None, before=None, keep=False):
    q = text(d.add_paragraph(style=st), s)
    if after is not None:
        q.paragraph_format.space_after = Pt(after)
    if before is not None:
        q.paragraph_format.space_before = Pt(before)
    q.paragraph_format.keep_with_next = keep or None
    return q


def link(par, s, url):
    """A real link at the end of a paragraph."""
    rid = d.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = par.add_run(s)
    r.font.color.rgb, r.font.underline = RGBColor.from_string("1155CC"), True
    h.append(r._r)
    par._p.append(h)
    return par


def fresh_numbers():
    """A new numbered list that starts at 1 again."""
    n = d.part.numbering_part.numbering_definitions._numbering
    ab = n.num_having_numId(d.styles["List Number"].element.pPr.numPr.numId.val).abstractNumId.val
    num = n.add_num(ab)
    num.add_lvlOverride(ilvl=0).add_startOverride(1)
    return num.numId


def bullets(*rows, st="List Bullet"):
    nid = fresh_numbers() if st == "List Number" else None
    for i, r in enumerate(rows):
        q = p(r, st)
        if nid:
            np = q._p.get_or_add_pPr().get_or_add_numPr()
            np.get_or_add_ilvl().val = 0
            np.get_or_add_numId().val = nid
        if i == len(rows) - 1:
            q.paragraph_format.space_after = Pt(8)


def picture(name, w=WIDTH, alt="", after=10):
    q = d.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.LEFT if w >= WIDTH else WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.space_before, q.paragraph_format.space_after = Pt(4), Pt(after)
    r = q.add_run().add_picture(os.path.join(IMG, name), width=Cm(w))
    r._inline.docPr.set("descr", alt)


def table(head, rows, widths):
    t = d.add_table(rows=1 + len(rows), cols=len(head))
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.LEFT, False
    tp = t._tbl.tblPr
    bd = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}")
        for a, v in (("val", "single"), ("sz", "6"), ("space", "0"), ("color", LINE)):
            e.set(qn(f"w:{a}"), v)
        bd.append(e)
    tp.append(bd)
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", 70), ("left", 110), ("bottom", 70), ("right", 110)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tp.append(mar)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for r, row in enumerate([head] + rows):
        tr = t.rows[r]._tr.get_or_add_trPr()
        e = OxmlElement("w:cantSplit")
        tr.append(e)
        if r == 0:
            e = OxmlElement("w:tblHeader")
            tr.append(e)
        for i, s in enumerate(row):
            c = t.cell(r, i)
            c.width = Cm(widths[i])
            q = c.paragraphs[0]
            q.paragraph_format.space_after = Pt(0)
            q.paragraph_format.line_spacing = 1.05
            text(q, f"**{s}**" if r == 0 else s)
            for run in q.runs:
                run.font.size = Pt(10)
            if r == 0:
                sh = OxmlElement("w:shd")
                for a, v in (("val", "clear"), ("color", "auto"), ("fill", HEAD)):
                    sh.set(qn(f"w:{a}"), v)
                c._tc.get_or_add_tcPr().append(sh)
    gap = d.add_paragraph()
    gap.paragraph_format.space_after = Pt(4)
    gap.paragraph_format.line_spacing = .7


H1 = lambda s: d.add_paragraph(s, style="Heading 1")
H2 = lambda s: d.add_paragraph(s, style="Heading 2")

# ================================================================ the text
picture("muka.jpg", alt="Semua watak siri stickman berdiri sebaris di kampung waktu senja", after=6)
d.add_paragraph("Dokumentasi Stickman", style="Title")
d.add_paragraph("Panduan tetap untuk semua video stickman. Yang berubah hanya cerita.", style="Subtitle")
p("Stickman dalam video “Satu Payung” kini dijadikan satu siri. Watak, cara mereka bergerak, suara, muzik, sari kata dan semakan kualiti sudah dikunci dalam satu "
  "skill bernama **stickman-video**. Setiap kali anda minta video baharu, Claude guna skill itu dan hanya menulis cerita baharu.")

H1("Cara minta video baharu")
p("Satu ayat sudah cukup. Contoh:", keep=True)
bullets("“Buat video stickman: anak yang malu dengan kerja ayahnya.”",
        "“Buat video stickman pasal menantu yang jaga mak mertua, tapi tak pernah dihargai. Akhirnya dia dihargai.”",
        "“Buat sambungan Satu Payung.”",
        "“Buat video stickman 60 saat, dan buat versi iklan sekali.”",
        "“Gabungkan semua episod Satu Payung jadi satu filem penuh.”",
        "“Buat Dua Pilihan episod 3: Hari Pertama.”")
p("Kalau anda ceritakan jalan cerita atau penamat, itu yang diikut. Kalau tidak, ini yang dipakai:", keep=True)
table(["Perkara", "Kalau tidak disebut", "Contoh permintaan lain"],
      [["Panjang", "1 hingga 3 minit, ikut keperluan cerita", "“buat 45 saat”, “boleh sampai 5 minit”"],
       ["Bentuk", "Menegak 9:16, 1080 x 1920", "-"],
       ["Saiz fail", "Kecil, sekitar 6 hingga 12 MB seminit", "“kecilkan lagi”"],
       ["Bahasa", "Bahasa Melayu harian, sari kata dalam video", "“guna loghat Utara”"],
       ["Gaya cerita", "Menyentuh perasaan, bermaruah, berakhir dengan soalan untuk komen", "“buat lawak”, “ending gembira”"],
       ["Versi iklan", "Tidak dibuat", "“buat versi iklan sekali”"]],
      [3.0, 7.6, 6.4])

H1("Supaya sesi baharu sama dengan yang lama")
p("Claude tidak ingat perbualan dalam sesi lain. Yang membuat setiap video konsisten ialah apa yang disimpan dalam projek **DAJ**. Setiap sesi baharu membacanya sendiri:", keep=True)
table(["Yang dibaca", "Isinya"],
      [["Nota projek", "Permintaan video stickman mesti guna skill ini, dan balasan dalam Bahasa Melayu"],
       ["Skill stickman-video", "Watak, gerakan, suara, muzik, sari kata, dan cara kerja langkah demi langkah"],
       ["Buku siri", "Siapa setiap watak, apa sudah berlaku dalam setiap filem, barang penting, dan apa yang anda suka"],
       ["Fail filem lama", "Babak, latar dan pilihan rakaman suara, supaya sambungan memakai yang sama"]],
      [4.6, 12.4])
p("Sebelum melukis, Claude membuktikan bahawa semuanya masih sama:", keep=True)
bullets("**Lukisan:** semua helaian rujukan dilukis semula dan dibandingkan. Perubahan satu titik pun dijumpai.",
        "**Suara:** setiap suara dibandingkan dengan rakaman asal. Kalau bunyinya seperti orang lain, rakaman dihentikan.",
        "**Gerakan:** setiap bingkai diukur sebelum video dibuat.")
p("Apa yang anda buat setiap kali:", keep=True)
bullets("Buka sesi baharu di **claude.ai/code** dan pilih projek **DAJ**.",
        "Tulis permintaan. Untuk sambungan, sebut tajuknya: “Buat sambungan Satu Payung 4: ...”. Untuk cerita lain, sebut “watak dan gaya yang sama”.",
        "Selepas menonton, beritahu apa yang anda suka dan tidak suka. Itu ditulis dalam buku siri untuk sesi seterusnya.",
        st="List Number")
p("Biarkan cabang di sebelah nama projek pada pilihan asalnya, iaitu versi utama. Di situlah semua filem, buku siri dan skill yang terkini disimpan.")

H1("Yang tetap dan yang berubah")
table(["Sentiasa sama", "Berubah setiap video"],
      [["Bentuk stickman: kepala, badan, tangan, kaki, warna kulit, garis luar", "Cerita dan pengajarannya"],
       ["Cara berjalan, pusing, duduk, pegang barang dan peluk", "Apa yang berlaku dan di mana"],
       ["Pakaian dan warna setiap watak", "Watak mana yang muncul"],
       ["Sebelas suara watak dan warna sari katanya", "Siapa bercakap dan apa yang dikatakan"],
       ["Alat muzik, lagu tema, tahap bunyi", "Muzik mana untuk babak mana"],
       ["Semakan kualiti sebelum video dihantar", "Satu barang yang menjadi ingatan cerita, contohnya payung"]],
      [8.9, 8.1])

H1("Watak")
picture("1-watak.jpg", alt="Helaian 1: semua watak dengan saiz dan nama")
table(["Watak", "Ciri yang tidak berubah", "Suara", "Nama dalam skill"],
      [["Isteri", "Tudung merah jambu, baju ungu berbunga", "isteri", "wife, wife_apron"],
       ["Suami", "Rambut tercacak satu, lima pakaian: rumah, tapak bina, letih, kedai, kaya", "suami atau lelaki", "hub_home, hub_site, hub_tired, hub_shop, hub_rich"],
       ["Lelaki kaya", "Sut hitam, cermin mata hitam, misai", "kaya", "tycoon"],
       ["Perempuan lain", "Rambut panjang, gaun hijau, gincu merah", "perempuan", "woman"],
       ["Anak kecil, anak sekolah", "Rambut ikat dua, reben merah, baju kuning", "anak", "girl, girl_school"],
       ["Budak lelaki", "Baju oren, seluar biru", "budak", "boy"],
       ["Ibu tua", "Tudung kelabu, baju coklat, sedikit bongkok", "ibu", "mother"],
       ["Ayah tua", "Songkok, misai putih, baju biru", "bapa", "father"],
       ["Lelaki biasa", "Baju kuning tua, rambut sikat", "lelaki", "man"],
       ["Jiran, kawan", "Tudung hijau muda, baju biru", "ikut cerita", "neighbour"],
       ["Doktor, jururawat", "Kot putih, cermin mata, stetoskop. Tudung putih, baju biru", "ikut cerita", "doctor, nurse"]],
      [3.0, 6.6, 2.9, 4.5])

H2("Siri Satu Payung: siapa siapa")
picture("9-watak-siri.jpg", w=13.2, alt="Helaian 9: semua watak siri Satu Payung dengan nama suara, dan sembilan muka tambahan")
p("Sejak filem ketiga dalam siri ini mereka ada nama: isteri ialah **Mira**, anaknya **Shila**, suami barunya **Azli**. Dalam filem keempat, suami pertama bernama **Rizal** dan perempuan lain itu **Sofea**. Dalam filem kelima, lelaki kaya pertama bernama **Hakim**.", keep=True)
table(["Watak", "Ciri yang tidak berubah", "Suara", "Nama dalam skill"],
      [["Mira di rumah besar, dan sebagai pengantin", "Tudung dan muka yang sama, warna lebih pudar di rumah besar, apron di dapur. Mahkota kecil pada hari nikah", "isteri", "wife_rumah, wife_masak, pengantin"],
       ["Shila pada hari nikah, dan ke sekolah", "Baju merah jambu muda. Baju sekolah biru dengan beg biru", "anak", "girl_nikah, girl_seragam"],
       ["Azli, lelaki kaya kedua", "Janggut, rambut berombak. Sut krim di luar, baju hitam di rumah", "bos", "bos, bos_rumah, bos_nikah"],
       ["Pakcik tukang kebun", "Topi jerami, misai putih, baju hijau, tuala kecil di bahu", "bapa", "tukang_kebun"],
       ["Sofea, isteri pertama Azli", "Rambut panjang, gaun hijau yang makin pudar, gelang emas berlapis di atas lebam. Dialah “perempuan lain” dalam filem pertama", "perempuan", "sofea (dulu woman)"],
       ["Anak kecil Sofea", "Baju hijau muda, sentiasa dekat dengan kaki ibunya", "belum ada", "anak_sofea"],
       ["Rizal, suami pertama Mira", "Rambut tercacak yang sama. Kini buruh semula: jaket oren lusuh, topi keledar", "suami", "rizal, rizal_topi, rizal_sakit"],
       ["Hakim, lelaki kaya pertama", "Sut hitam, cermin mata hitam, misai, payung hitam besar", "kaya", "tycoon"],
       ["Polis", "Baju biru tua dan topi, tanpa lambang", "belum ada", "polis"]],
      [3.6, 6.2, 2.4, 4.8])
p("Watak baharu boleh ditambah bila cerita perlukannya. Rangka dan mukanya tetap sama, hanya pakaian dan rambut yang berbeza.")

H1("Emosi")
p("Ada lapan belas wajah asas, dan sembilan lagi di bawah helaian 9: menggoda, malu, tersipu, terharu, risau, takut, marah, mengamuk, kosong. Emosi ditunjukkan dengan mata, kening, mulut dan air mata sahaja.", keep=True)
picture("3-emosi.jpg", alt="Helaian 3: lapan belas emosi")

H1("Kenapa gerakan tidak cacat")
p("Setiap watak ada rangka seperti manusia: siku, lutut, bahu dan pinggang. Komputer mengira sendi, jadi anggota badan tidak boleh memanjang, terputus atau bertambah.", keep=True)
picture("2-rangka.jpg", alt="Helaian 2: rangka, ukuran dan had sendi")
bullets("**Panjang tulang tetap** dalam setiap pose dan setiap video.",
        "**Dua tangan, dua kaki, sentiasa.** Semasa berpeluk pun tiada tangan tambahan.",
        "**Tapak kaki yang memijak tanah tidak menggelongsor.** Setiap langkah dirancang dahulu.",
        "**Tangan mesti sampai** pada payung, bahu, meja atau tangan orang lain.",
        "**Gerakan mengambil masa.** Tangan 0.4 hingga 0.6 saat, wajah 0.4 saat, pusing badan 0.32 saat. Tiada lompatan.",
        "**Kain ikut badan.** Semasa duduk, baju menutup lutut dengan kemas.",
        "**Barang tidak hilang** antara babak, dan baju yang basah kekal basah.")
picture("4-gerakan.jpg", alt="Helaian 4: berjalan, pusing, duduk dan mencapai")

H1("Posisi dan sentuhan")
picture("5-posisi.jpg", alt="Helaian 5: memegang, memberi, memeluk, duduk, telefon, motosikal, katil")

H1("Barang")
picture("6-barang.jpg", alt="Helaian 6: barang yang sudah dilukis")

H1("Latar")
picture("7-latar.jpg", alt="Helaian 7: lapan belas latar")
p("Barang atau latar yang belum ada akan dilukis dalam gaya yang sama.")

H1("Bingkai, sari kata dan kamera")
picture("8-bingkai.jpg", w=15.5, alt="Helaian 8: susun atur skrin, warna sari kata dan jarak kamera")
bullets("Sari kata besar di bahagian bawah. Perkataan yang sedang disebut bertukar warna mengikut watak.",
        "Aksi penting tidak pernah terlindung di belakang sari kata.",
        "Kamera bergerak perlahan. Jarak bertukar antara babak supaya penonton tidak bosan.")

H1("Suara")
p("Semua suara dicipta oleh komputer daripada penerangan. Tiada suara orang sebenar ditiru. Contoh setiap suara ada dalam folder **Suara**.", keep=True)
table(["Suara", "Siapa", "Warna perkataan"],
      [["isteri", "Perempuan 30-an, pencerita atau isteri", "kuning"],
       ["lelaki", "Lelaki 30-an, pencerita atau anak lelaki", "kuning"],
       ["suami", "Lelaki 30-an yang merendah diri", "biru"],
       ["kaya", "Lelaki kaya, dalam dan yakin", "oren"],
       ["perempuan", "Perempuan muda, elegan dan dingin", "biru kehijauan"],
       ["ibu", "Mak yang sudah tua, lembut", "ungu"],
       ["bapa", "Ayah yang sudah tua, serak sedikit", "hijau"],
       ["anak", "Budak perempuan lima tahun", "merah jambu"],
       ["budak", "Budak lelaki lapan tahun", "oren muda"],
       ["bos", "Lelaki kaya 40-an, sangat dalam dan garau", "merah"],
       ["doktor", "Doktor lelaki, tenang dan lembut", "biru muda"]],
      [3.4, 9.2, 4.4])

H1("Muzik dan bunyi")
bullets("Lapan belas potongan muzik asli untuk lapan belas suasana, contohnya rumah yang hangat, kesunyian, harapan dan patah hati. Semuanya berkongsi lagu tema empat not yang sama.",
        "Bunyi persekitaran dan tapak kaki dibuat sendiri, tepat pada masa kaki mencecah tanah.",
        "Suara sentiasa sekurang-kurangnya 10 desibel lebih kuat daripada muzik dan bunyi hujan.",
        "Semua alat yang dipakai percuma dan sumber terbuka. Lesennya membenarkan video dipakai untuk iklan dan perniagaan.")

H1("Cara cerita dibina")
p("Bahagian inilah yang baharu setiap kali. Susunannya:", keep=True)
table(["Bahagian", "Tugasnya", "Contoh"],
      [["Pembuka, 3 hingga 6 saat", "Seluruh konflik dalam satu nafas", "“Setiap malam, mak telefon aku. Dan setiap malam... aku cakap aku sibuk.”"],
       ["Sebelum", "Kehidupan kecil yang hangat, barang cerita diperkenalkan", "Satu payung untuk tiga orang"],
       ["Ujian", "Seseorang membayar harga demi kasih sayang", "Gelang kahwin digadai"],
       ["Perubahan", "Rezeki, kerja atau masa mengubah keadaan", "Rumah makin besar, hati makin sunyi"],
       ["Kebenaran", "Ayat paling pedih, paling pendek", "“Awak dah tak sepadan dengan abang.”"],
       ["Titik balik", "Orang paling kecil atau barang itu memberi jawapan", "Anak memayungi ibunya"],
       ["Penutup", "Satu ayat yang diingat dan satu soalan untuk komen", "“Siapa yang masih ada mak?”"]],
      [4.2, 6.4, 6.4])
bullets("Pilih **satu barang** harian dan ulang sekurang-kurangnya tiga kali dengan makna yang berubah.",
        "Orang yang disakiti kekal bermaruah. Tiada balas dendam dan tiada keganasan.",
        "Watak rekaan sahaja, tanpa nama orang atau jenama sebenar.",
        "Tanya soalan yang betul-betul mengajak orang bercerita. Elakkan “share kalau setuju”, kerana Facebook mengurangkan sebaran ayat begitu.")

H1("Siri Dua Pilihan: dua skrin, satu orang")
p("Siri kedua ini ialah motivasi gaya perbandingan. Skrin terbahagi dua: **A di atas, B di bawah**. Orangnya sama, barangnya sama, masanya sama. Hanya satu pilihan kecil yang berbeza, dan hidup mereka berakhir dengan cara yang berbeza. "
  "Setiap video 30 hingga 60 saat, dengan **muzik dan teks sahaja**.", keep=True)
picture("11-bingkai-tenang.jpg", alt="Helaian 11: bingkai tenang dengan latar kosong, satu ayat di atas garisan, laluan senyap dan tiga warna latar")
p("Sejak episod 2, gambarnya sengaja tenang, supaya mata terus nampak dua pilihan itu:", keep=True)
bullets("Latar kosong satu warna. Tiada perabot, tiada orang di belakang, tiada hiasan.",
        "Kamera tidak bergerak. Seorang sahaja bergerak pada satu masa, dan yang seorang lagi pudar sedikit sementara menunggu.",
        "Satu ayat pada satu masa, sentiasa di tempat yang sama di atas garisan.",
        "Warna latar ialah pilihannya: **krim** belum memilih, **merah jambu** pilihan A, **hijau** pilihan B.")
p("Yang sama dalam setiap episod:", keep=True)
bullets("Gambar pertama serupa, atas dan bawah. Kemudian A nampak menang dahulu, dan B gagal tetapi mencuba lagi.",
        "Di hujung cerita, **sesuatu melintasi garisan tengah dan B menolong A**. Tiada sesiapa diejek, dan A boleh memilih semula.",
        "Soalan penutupnya sama: **“Kau A atau B?”** Itulah yang mengajak orang menulis komen.",
        "Semua tulisan berada di tengah skrin, jadi tidak ditutup butang Facebook. Fail yang sama sesuai untuk siaran biasa dan untuk iklan.")
table(["Episod", "Atas: A", "Bawah: B", "Apa jadi di hujung", "Keadaan"],
      [["1. Satu Jam", "Tengok video lucu setiap malam", "Belajar baiki telefon", "Tiga tahun kemudian telefon A rosak, dan B yang membaikinya di kedai sendiri", "Siap"],
       ["2. RM5 Sehari", "Habis untuk air manis", "Masuk tin", "Setahun jadi RM1,825. Bila motor rosak, A berhutang dan B buka tin. Tin kosong itu dihulur kepada A", "Siap"],
       ["3. Hari Pertama: Kosong", "Tiada pelanggan, terus tutup gerai", "Tiada pelanggan, esok buka lagi", "A akhirnya beratur di gerai B", "Cadangan"],
       ["4. Kejap, Ya", "Anak tunjuk lukisan, ayah tengok telefon", "Ayah letak telefon dan tengok lukisan itu", "Bila ayah sudah tua, anak A pula yang jawab “Kejap, ayah”", "Cadangan"],
       ["5. Rehat", "Kerja tanpa henti", "Rehat sekejap, esok sambung", "Yang nampak rajin jatuh sakit, dan B yang sampai", "Cadangan"]],
      [2.8, 3.6, 3.6, 4.6, 2.4])

H1("Semakan sebelum video dihantar")
bullets("**Reka bentuk:** sebelas helaian rujukan dilukis semula dan dibandingkan dengan yang asal.",
        "**Suara watak:** dibandingkan dengan rakaman asal, supaya orang yang sama yang bercakap.",
        "**Loghat:** setiap ayat diukur supaya berbunyi Melayu Malaysia, bukan Indonesia.",
        "**Gerakan:** setiap bingkai diukur. Tulang, tangan, lompatan, gelongsoran, jangkauan dan wajah yang terlindung semuanya disemak.",
        "**Mata:** setiap babak dilihat sebagai gambar, gerakan sukar dilihat bingkai demi bingkai.",
        "**Sambungan babak:** gambar terakhir setiap babak diletak di sebelah gambar pertama babak berikutnya, supaya tiada watak atau barang yang tiba-tiba melompat atau hilang.",
        "**Tulisan pada skrin terbahagi:** tidak menutup muka, tidak keluar dari kawasan selamat, dan cukup lama untuk dibaca.",
        "**Ketenangan Dua Pilihan:** hanya satu ayat dan satu gerakan pada satu masa, dan kamera tidak bergerak.",
        "**Sebutan:** komputer mendengar video siap dan menulis semula ayatnya. Ayat yang susah difahami dirakam semula.",
        "**Fail:** empat belas ujian, termasuk saiz, kekuatan bunyi, gambar dan bunyi seiring, serta tiada maklumat peribadi dalam fail.",
        st="List Number")

H1("Muat naik ke Facebook")
q = p("**Hidupkan label AI.** Suara dalam video dijana oleh AI dan kedengaran seperti manusia. Meta mahu audio begini ditandakan, walaupun gambarnya kartun. "
      "Video yang tidak ditandakan boleh hilang sebaran cadangan. ", "List Bullet")
link(q, "Peraturan Meta", "https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/")
p("Video siri **Dua Pilihan** tiada suara, jadi sebab itu tidak terpakai padanya. Kalau ragu, label itu boleh dihidupkan juga.", "List Bullet")
p("**Kapsyen:** setiap video dihantar bersama dua atau tiga cadangan kapsyen dengan satu soalan yang mengajak orang bercerita.", "List Bullet")
q = p("**Untuk iklan berbayar,** minta “versi iklan”. Meta mencadangkan 35% bahagian bawah skrin iklan Reels bebas daripada tulisan, jadi sari kata dinaikkan ke kawasan selamat. Dua Pilihan sudah mengikut kawasan itu. ", "List Bullet", after=8)
link(q, "Panduan iklan Reels", "https://www.facebook.com/business/ads-guide/update/video/facebook-facebook-reels/outcome-traffic")

H1("Episod")
p("Video dan skrip setiap episod ada dalam folder **Episod**. Setiap video baharu ditambah di situ:", keep=True)
p("Lajur pertama ialah nombor dalam siri Satu Payung. “DP” bermaksud siri Dua Pilihan. “Mak Masih Tunggu” ialah cerita lain, jadi tiada nombor.", keep=True)
table(["Siri", "Tajuk", "Cerita", "Barang", "Panjang", "Saiz"],
      [["1 (lama)", "Satu Payung", "Isteri menolak lelaki kaya demi suami yang miskin. Bila suami senang, dia pula yang ditolak.", "Payung", "2:49", "29.9 MB"],
       ["-", "Mak Masih Tunggu", "Anak yang selalu sibuk akhirnya balik kepada mak yang menunggu di sebelah telefon.", "Telefon", "0:45", "4.3 MB"],
       ["1", "Satu Payung (versi baharu)", "Anak sakit, lelaki kaya bayar bil hospital senyap-senyap. Isteri tahan diri, suami pula yang tewas.", "Payung yang dijahit", "2:47", "32 MB"],
       ["2", "Satu Payung 2: Bawah bumbung dia", "Selepas diceraikan, dia kahwin lagi supaya anaknya ada tempat berteduh. Bumbung besar itu berkunci dari luar.", "Payung merah lama", "4:11", "36.4 MB"],
       ["3", "Satu Payung 3: Selangkah lagi", "Azli membakar lukisan “KITA” dan payung lama. Mira lari, berhenti di pagar, dan berpatah balik... sampai dia terjumpa abunya.", "Payung yang hangus", "4:42", "37 MB"],
       ["4", "Satu Payung 4: Gelang yang ditebus", "Yang membuka pintu untuk Mira ialah perempuan yang merampas suaminya dulu. Di seberang jalan, bekas suaminya menghulur gelang kahwin yang sudah ditebus.", "Gelang kahwin", "5:27", "52 MB"],
       ["5", "Satu Payung 5: Payung terakhir", "Dua isteri Azli pergi ke balai polis bersama-sama. Azli mengamuk dalam hujan, dan Rizal melindungi Shila sampai dia rebah. Mira memaafkannya tanpa kembali kepadanya, dan Mahkamah Syariah meluluskan fasakh Mira dan Sofea.", "Payung hitam bertampal kuning", "5:01", "49 MB"],
       ["1-5", "Satu Payung (filem penuh)", "Kelima-lima episod dalam satu filem yang mengalir terus: satu pembuka, satu kad TAMAT. Nama watak keluar pada kad kecil, dan isteri pada telefon Azli kini Sofea.", "Payung", "20:03", "183 MB"],
       ["DP 1", "Dua Pilihan 1: Satu Jam", "Orang yang sama, satu jam setiap malam. A menonton video lucu, B belajar baiki telefon. Tiga tahun kemudian telefon A rosak, jatuh merentas garisan, dan B menyambutnya.", "Telefon", "0:54", "5.9 MB"],
       ["DP 2", "Dua Pilihan 2: RM5 Sehari", "Orang yang sama, RM5 yang sama setiap hari. A membeli air manis, B menyimpannya dalam tin. Bila motor mereka rosak, B bayar tunai, lalu menghulur tin kosong itu kepada A.", "Tin simpanan", "0:53", "3.3 MB"]],
      [1.5, 3.3, 6.1, 2.4, 1.8, 1.9])
p("Claude boleh memuat naik fail sehingga kira-kira 7 MB sahaja ke Drive. Bagi video yang lebih besar, yang disimpan ialah salinan kecil. "
  "Seret video penuh ke folder episod itu kalau mahu arkib yang lengkap.")

H1("Kalau mahu guna di luar projek DAJ")
p("Dalam projek DAJ tiada apa perlu dipasang. Untuk projek lain, simpan skill itu dalam akaun Claude anda, sekali sahaja:", keep=True)
bullets("Buka folder **Skill** dan muat turun fail **stickman-video.skill**.",
        "Di web, buka **claude.ai/customize/skills/yours**. Tekan **Add**, kemudian **Upload skill** (pada sesetengah akaun: **Upload plugin**), dan pilih fail itu.",
        "Pastikan skill itu dihidupkan, dan **Code execution and file creation** dihidupkan dalam Settings, Capabilities.",
        st="List Number")
bullets("Minta video dalam Claude Code, bukan dalam chat biasa. Rakaman suara perlukan komputer awan yang lebih besar.",
        "Environment “Default” paling mudah. “DAJ” juga membenarkan laman yang diperlukan, cuma pemasangannya lebih besar.",
        "Kalau skill dikemas kini, padam yang lama dalam akaun dan muat naik fail yang baharu.")

H1("Apa yang ada dalam folder ini")
table(["Folder", "Isi"],
      [["Gambar Rujukan", "Sebelas helaian reka bentuk dalam saiz penuh"],
       ["Suara", "Contoh sebelas suara, boleh didengar terus"],
       ["Skill", "Fail skill. Sesi baharu juga mengambil rakaman suara asal dari sini, jadi biarkan fail ini di tempatnya"],
       ["Versi lama", "Fail yang sudah diganti. Boleh dipadam bila-bila masa"],
       ["Episod", "Satu folder untuk setiap video: video dan skrip"]],
      [4.2, 12.8])

H1("Catatan versi")
table(["Versi", "Tarikh", "Perubahan"],
      [["1", "27 Disember 2026", "Skill pertama, dibina daripada video “Satu Payung”. Ditambah lima suara baharu, lapan belas latar dan lebih empat puluh barang. "
        "Baju kini menutup lutut semasa duduk dan menunggang motosikal, dan telefon tidak lagi melintasi muka."],
       ["2", "28 Disember 2026", "Semakan sebutan lebih ketat, halaman skrip dan salinan kecil untuk arkib. Filem “Satu Payung” versi baharu."],
       ["3", "29 Disember 2026", "Filem sehingga lima minit. Watak dan suara suami baru, sembilan muka tambahan, helaian 9. Buku siri, kunci suara, dan pilihan rakaman setiap filem "
        "disimpan supaya sesi baharu boleh menyambung dengan tepat."],
       ["4", "30 Disember 2026", "Nama watak: Mira, Shila, Azli. Pakcik tukang kebun, baju sekolah Shila dan apron Mira di helaian 9. Rumah besar pada waktu pagi, bilik Shila, "
        "taman, pagar dan jalan besar dalam filem ketiga boleh dipakai semula."],
       ["5", "31 Disember 2026", "Nama watak: Sofea dan Rizal. Anak kecil Sofea, dan baju buruh Rizal, di helaian 9. Lorong belakang, pintu hijau, rumah Sofea, tapak binaan dan kedai pajak "
        "dalam filem keempat boleh dipakai semula."],
       ["6", "1 Januari 2027", "Lelaki kaya pertama kini bernama Hakim. Suara doktor, baju hospital Rizal dan polis ditambah. Gerai kuih Mira dan Sofea, balai polis, mahkamah, Mahkamah Syariah dan payung bertampal kuning "
        "dalam filem kelima boleh dipakai semula. Suara boleh kedengaran seperti keluar dari telefon. "
        "Loghat setiap ayat dan sambungan antara babak kini disemak juga."],
       ["7", "1 Januari 2027", "Kelima-lima episod “Satu Payung” dalam satu filem penuh, dan cara menggabung episod untuk siri lain. Nama watak boleh keluar pada kad kecil."],
       ["8", "1 Januari 2027", "Siri baharu “Dua Pilihan”: skrin terbahagi dua, muzik dan teks sahaja, helaian 10. Garisan tengah boleh melentur, putus dan bercantum. "
        "Tulisan pada skrin kini disemak juga, dan halaman skrip menyenaraikan semua tulisan berserta masanya. Kedai baiki telefon dalam episod pertama boleh dipakai semula."],
       ["9", "2 Januari 2027", "Dua Pilihan kini lebih tenang, seperti yang diminta: latar kosong, kamera diam, satu gerakan dan satu ayat pada satu masa. Helaian 11 menunjukkannya, dan semakan baharu menjaganya. "
        "Episod 2, “RM5 Sehari”. Tin simpanan, duit RM5 dan air manis boleh dipakai semula."]],
      [1.6, 4.0, 11.4])

# page number at the foot
f = sec.footer.paragraphs[0]
f.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, s in (("begin", None), (None, "PAGE"), ("end", None)):
    r = f.add_run()
    r.font.size = Pt(9)
    if kind:
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
    else:
        e = OxmlElement("w:instrText")
        e.text = s
    r._r.append(e)

d.core_properties.author, d.core_properties.title, d.core_properties.comments = "", "Dokumentasi Stickman", ""
f = os.path.join(OUT, "panduan.docx")
d.save(f)
print(f, round(os.path.getsize(f) / 1e6, 2), "MB")
