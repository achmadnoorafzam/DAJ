"""Edit decision list for the Christmas reel (all times in output seconds).

Source ids follow the review contact sheets, each sorted by file name:
  Vnn = n-th video and Inn = n-th photo of the first Drive folder ("DAJ"),
  Pnn = n-th photo of the second Drive folder (Canon EOS 90D: guests, speeches, stalls).
Music sections (see music.py / sections.json): A 0-16 intro, B 16-20, C 20-52 Jingle Bells,
D 52-92 Deck the Halls (+4-bar tag), E 92-100 build, F 100-124.44 Joy to the World (108 bpm),
G 124.44-156.44 Jingle Bells (A), H 156.44-170.94 We Wish You, I 170.94-176.94 coda.
"""

FPS = 30

D0 = 52.0               # Deck the Halls: hall, guests, speeches
E0 = 92.0               # build into the tree lighting
F0 = E0 + 8.0           # Joy to the World hit (tree revealed)
FB = 4 * 60 / 108       # one 4/4 bar at 108 bpm
G0 = F0 + 11 * FB       # 124.444  Jingle Bells reprise: greetings
H0 = G0 + 32.0          # 156.444  We Wish You + finale
DURATION = 177.5        # 2:57.5 (under the 3-minute limit)


def fbar(k):
    return F0 + k * FB


def gbar(k):
    return G0 + 2.0 * k


L2R = [(0.0, 0.0), (1.0, 1.0)]   # pan from the left edge to the right edge of a landscape photo
R2L = [(0.0, 1.0), (1.0, 0.0)]

SHOTS = [
    # ---------------------------------------------------------------- A: title + invitation
    dict(t0=0.0, t1=4.0, src='V02', inp=0.2, layout='full', zoom=(1.0, 1.06), tin=('fade', 0.9)),
    dict(t0=4.0, t1=16.0, src='I03', layout='full', zoom=(1.22, 1.0), center=((0.5, 0.30), (0.5, 0.52)),
         tin=('dissolve', 0.8), blur=[(4.0, 0.0), (7.9, 0.0), (8.9, 18.0), (16.0, 22.0)],
         dark=[(4.0, 1.0), (7.9, 1.0), (8.9, 0.55), (16.0, 0.5)]),
    # ---------------------------------------------------------------- B: mascot
    dict(t0=16.0, t1=20.0, src='V00', inp=0.8, layout='full', zoom=(1.0, 1.05), tin=('dissolve', 0.5)),
    # ---------------------------------------------------------------- C: bazaar and stalls (Jingle Bells)
    dict(t0=20.0, t1=24.0, src='V04', inp=0.0, layout='full', zoom=(1.04, 1.0), tin=('flash', 0), punch=True),
    dict(t0=24.0, t1=28.0, src='V03', inp=14.0, layout='full', zoom=(1.0, 1.05), tin=('cut', 0)),
    dict(t0=28.0, t1=30.0, src='P08', layout='band', band_h=1200, pan=L2R, tin=('dissolve', 0.3)),
    dict(t0=30.0, t1=32.0, src='P09', layout='band', band_h=1200, pan=R2L, tin=('dissolve', 0.3)),
    dict(t0=32.0, t1=36.0, src='V31', inp=1.5, layout='full', zoom=(1.0, 1.04), tin=('cut', 0)),
    dict(t0=36.0, t1=38.0, src='V14', inp=4.0, layout='full', zoom=(1.0, 1.05), tin=('cut', 0)),
    dict(t0=38.0, t1=40.0, src='P10', layout='band', band_h=1200, pan=R2L, tin=('dissolve', 0.3)),
    dict(t0=40.0, t1=42.0, src='V18', inp=2.0, layout='full', zoom=(1.0, 1.04), tin=('cut', 0)),
    dict(t0=42.0, t1=44.0, src='P11', layout='band', band_h=1200, pan=L2R, tin=('dissolve', 0.3)),
    dict(t0=44.0, t1=46.0, src='V19', inp=6.0, layout='full', zoom=(1.0, 1.05), tin=('cut', 0), punch=True),
    dict(t0=46.0, t1=48.0, src='P12', layout='band', band_h=1200, pan=R2L, tin=('dissolve', 0.3)),
    dict(t0=48.0, t1=52.0, src='V30', inp=12.0, layout='full', zoom=(1.0, 1.05), tin=('cut', 0)),
    # ---------------------------------------------------------------- D: hall, guests, speeches (Deck the Halls)
    dict(t0=52.0, t1=54.0, src='P07', layout='band', band_h=1240, pan=L2R, tin=('dissolve', 0.6)),
    dict(t0=54.0, t1=56.0, src='V07', inp=6.2, layout='full', zoom=(1.0, 1.04), tin=('dissolve', 0.4)),
    dict(t0=56.0, t1=60.0, src='V06', inp=0.0, layout='full', zoom=(1.0, 1.06), tin=('dissolve', 0.5)),
    dict(t0=60.0, t1=62.0, src='P00', layout='band', band_h=1240, pan=L2R, tin=('dissolve', 0.5)),
    dict(t0=62.0, t1=66.0, src='P01', layout='band', band_h=1340, pan=R2L, tin=('dissolve', 0.5)),
    dict(t0=66.0, t1=70.0, src='V10', inp=0.0, layout='full', zoom=(1.0, 1.05), tin=('dissolve', 0.5)),
    dict(t0=70.0, t1=74.0, src='P02', layout='band', band_h=1340, pan=L2R, tin=('dissolve', 0.5)),
    dict(t0=74.0, t1=78.0, src='P03', layout='band', band_h=1340, pan=R2L, tin=('dissolve', 0.5)),
    dict(t0=78.0, t1=80.0, src='V12', inp=0.0, layout='full', zoom=(1.0, 1.04), tin=('dissolve', 0.4)),
    dict(t0=80.0, t1=84.0, src='P04', layout='band', band_h=1340, pan=L2R, tin=('dissolve', 0.4)),
    dict(t0=84.0, t1=86.0, src='P05', layout='band', band_h=1240, pan=R2L, tin=('dissolve', 0.4)),
    dict(t0=86.0, t1=90.0, src='P06', layout='band', band_h=1340, pan=L2R, tin=('dissolve', 0.5)),
    dict(t0=90.0, t1=92.0, src='V11', inp=6.0, layout='full', zoom=(1.0, 1.05), tin=('dissolve', 0.5)),
    # ---------------------------------------------------------------- E + F: tree lighting (build -> Joy to the World)
    dict(t0=E0, t1=fbar(5), src='V13', inp=0.0, layout='band', band_h=1296,
         pan=[(0.0, 0.0), (5.6, 1.0), (8.0, 0.5), (14.0, 0.5), (fbar(5) - E0, 0.2)], pan_abs=True,
         tin=('dissolve', 0.6)),
    dict(t0=fbar(5), t1=fbar(7), src='I16', layout='band', band_h=1340, pan=L2R, tin=('dissolve', 0.5)),
    dict(t0=fbar(7), t1=fbar(9), src='V05', inp=0.0, layout='full', zoom=(1.0, 1.05), tin=('dissolve', 0.5)),
    dict(t0=fbar(9), t1=G0, src='I20', layout='band', band_h=1340, pan=R2L, tin=('dissolve', 0.5)),
    # ---------------------------------------------------------------- G: greetings (Jingle Bells reprise)
    # the carolers' greeting (V28, with location sound) sits early, so that it ends well before 2:30
    dict(t0=gbar(0), t1=gbar(2), src='V25', inp=1.5, layout='full', zoom=(1.04, 1.0), tin=('flash', 0), punch=True),
    dict(t0=gbar(2), t1=gbar(4), src='V24', inp=30.8, layout='full', zoom=(1.0, 1.04), tin=('cut', 0)),
    dict(t0=gbar(4), t1=gbar(6), src='V21', inp=32.5, layout='full', zoom=(1.0, 1.05), tin=('cut', 0)),
    dict(t0=gbar(6), t1=gbar(10), src='V28', inp=0.0, layout='band', band_h=1296, pan=L2R, tin=('dissolve', 0.4)),
    dict(t0=gbar(10), t1=gbar(12), src='I04', layout='band', band_h=1340, pan=L2R, tin=('dissolve', 0.3)),
    dict(t0=gbar(12), t1=gbar(13), src='V26', inp=3.5, layout='full', zoom=(1.0, 1.04), tin=('cut', 0)),
    dict(t0=gbar(13), t1=gbar(15), src='V27', inp=5.5, layout='full', zoom=(1.0, 1.05), tin=('cut', 0)),
    dict(t0=gbar(15), t1=H0, src='V27', inp=18.0, layout='full', zoom=(1.04, 1.0), tin=('cut', 0)),
    # ---------------------------------------------------------------- H + I: finale
    dict(t0=H0, t1=H0 + 3.0, src='V32', inp=1.0, layout='full', zoom=(1.0, 1.05), tin=('flash', 0), punch=True),
    dict(t0=H0 + 3.0, t1=DURATION, src='V33', inp=0.0, layout='full', zoom=(1.0, 1.08), tin=('dissolve', 0.6),
         blur=[(H0 + 3.0, 0.0), (H0 + 14.16, 0.0), (H0 + 15.16, 6.0), (DURATION, 7.0)],
         dark=[(H0 + 3.0, 1.0), (H0 + 14.16, 1.0), (H0 + 15.16, 0.62), (DURATION, 0.6)]),
]

# accents that are not cuts
FLASHES = [F0]                                  # the big hit when the tree is revealed
SWEEPS = [15.6, D0 - 0.4, G0 - 0.54]            # glitter sweeps before section changes
LEAKS = [(D0 - 0.3, 1.2, 1), (E0 - 0.4, 1.0, -1), (H0 - 0.54, 1.0, 1)]
BURSTS = [(F0, 540, 420)]                       # sparkle burst (t, x, y)

GOLD = 'gold'


def div(width=380, gap=16):
    """Gold divider line with diamonds (rendered by fx.render_block)."""
    return dict(divider=True, width=width, gap_before=gap)


TEXTS = [
    dict(id='title', t0=0.5, t1=4.45, cy=900, anim='rise', shine=(1.2, 2.6), backdrop=(900, 600, 420), lines=[
        dict(text='Sambutan', font='script', size=190, style=GOLD),
        dict(text='Krismas', font='script', size=190, style=GOLD, gap_before=-92),
        div(440, 0),
        dict(text='UNIVERSAL CHRISTMAS BAZAAR', font='cinzel', size=46, style='cream', tracking=4, gap_before=10),
        dict(text='17 DISEMBER 2026', font='sans', size=30, style='white', tracking=8, gap_before=16),
    ]),
    dict(id='card1', t0=8.5, t1=12.1, cy=930, anim='rise', shine=(9.0, 10.6), lines=[
        dict(text='Jemputan daripada', font='serif_italic', size=58, style='cream'),
        dict(text='DATUK CHOK YUN KIONG', font='cinzel_bold', size=62, style=GOLD, gap_before=22),
        div(380, 14),
        dict(text='CEO / Managing Director', font='sans', size=38, style='white', gap_before=14),
        dict(text='Universal Group (Universal Motor)', font='sans', size=38, style='white'),
        dict(text='Presiden FMC Sabah', font='sans_semibold', size=40, style='white', gap_before=10),
    ]),
    dict(id='card2', t0=12.45, t1=15.95, cy=930, anim='rise', shine=(12.9, 14.5), lines=[
        dict(text='kepada', font='serif_italic', size=58, style='cream'),
        dict(text='DATUK MOHD AZIS', font='cinzel_bold', size=70, style=GOLD, gap_before=22),
        dict(text='BIN HJ JAMMAN', font='cinzel_bold', size=70, style=GOLD),
        div(380, 14),
        dict(text='Naib Presiden Parti Warisan', font='sans_semibold', size=40, style='white', gap_before=14),
        dict(text='merangkap Ketua Bahagian Warisan Sepanggar', font='sans', size=35, style='white'),
    ]),
    dict(id='cap_bazaar', t0=20.5, t1=25.2, cy=1660, anim='caption', lines=[
        dict(text='Kemeriahan', font='script', size=84, style=GOLD),
        dict(text='UNIVERSAL CHRISTMAS BAZAAR', font='cinzel', size=40, style='cream', tracking=3),
    ]),
    dict(id='cap_hall', t0=D0 + 0.6, t1=D0 + 7.4, cy=1700, anim='caption', lines=[
        dict(text='Suasana Majlis', font='script', size=84, style=GOLD),
        dict(text='& PERSEMBAHAN MUZIK', font='cinzel', size=40, style='cream', tracking=3),
    ]),
    dict(id='cap_speech', t0=70.4, t1=75.6, cy=1725, anim='caption', lines=[
        dict(text='Sesi Ucapan', font='script', size=84, style=GOLD),
        dict(text='BERSAMA TETAMU KEHORMAT', font='cinzel', size=40, style='cream', tracking=3),
    ]),
    dict(id='cap_tree', t0=F0 + 0.3, t1=F0 + 6.6, cy=1755, anim='caption', lines=[
        dict(text='Detik Pokok Krismas', font='script', size=80, style=GOLD),
        dict(text='DINYALAKAN', font='cinzel', size=40, style='cream', tracking=6),
    ]),
    dict(id='cap_greet', t0=G0 + 0.4, t1=G0 + 4.6, cy=1660, anim='caption', lines=[
        dict(text='Beramah Mesra', font='script', size=84, style=GOLD),
        dict(text='BERSAMA PENGUNJUNG', font='cinzel', size=40, style='cream', tracking=3),
    ]),
    # natural-sound subtitles
    dict(id='sub1', t0=gbar(2) + 1.0, t1=gbar(2) + 2.6, cy=1640, anim='sub', lines=[
        dict(text='\u201cMerry Christmas!\u201d', font='serif_italic', size=64, style='white')]),
    dict(id='sub2', t0=gbar(6) + 0.0, t1=gbar(6) + 1.45, cy=1760, anim='sub', lines=[
        dict(text='\u201cMerry Christmas!\u201d', font='serif_italic', size=64, style='white')]),
    dict(id='sub3', t0=gbar(6) + 1.55, t1=gbar(6) + 3.0, cy=1760, anim='sub', lines=[
        dict(text='\u201cHappy New Year!\u201d', font='serif_italic', size=64, style='white')]),
    dict(id='sub4', t0=gbar(6) + 3.35, t1=gbar(6) + 4.8, cy=1760, anim='sub', lines=[
        dict(text='\u201cHappy New Year!\u201d', font='serif_italic', size=64, style='white')]),
    dict(id='sub5', t0=gbar(6) + 6.2, t1=gbar(6) + 7.6, cy=1760, anim='sub', lines=[
        dict(text='\u201cMerry Christmas!\u201d', font='serif_italic', size=64, style='white')]),
    # finale
    dict(id='wish', t0=H0 + 3.4, t1=H0 + 10.26, cy=960, anim='rise', shine=(H0 + 4.56, H0 + 6.36),
         backdrop=(960, 620, 380), lines=[
        dict(text='Selamat Hari', font='script', size=150, style=GOLD),
        dict(text='Krismas', font='script', size=170, style=GOLD, gap_before=-62),
        div(420, 4),
        dict(text='& TAHUN BARU 2027', font='cinzel_bold', size=52, style='cream', tracking=5, gap_before=14),
    ]),
    dict(id='thanks', t0=H0 + 10.56, t1=H0 + 14.26, cy=960, anim='rise', backdrop=(960, 600, 300), lines=[
        dict(text='Terima kasih atas jemputan', font='serif_italic', size=60, style='cream'),
        div(380, 14),
        dict(text='DATUK CHOK YUN KIONG', font='cinzel_bold', size=60, style=GOLD, gap_before=14),
        dict(text='& UNIVERSAL GROUP', font='cinzel', size=44, style=GOLD, tracking=3),
    ]),
    dict(id='endcard', t0=H0 + 14.76, t1=DURATION + 1, cy=930, anim='rise', shine=(H0 + 15.56, H0 + 17.16), lines=[
        dict(text='Merry Christmas', font='script', size=150, style=GOLD),
        div(440, 0),
        dict(text='Ikhlas daripada', font='serif_italic', size=50, style='cream', gap_before=18),
        dict(text='DATUK MOHD AZIS', font='cinzel_bold', size=58, style=GOLD, gap_before=10),
        dict(text='BIN HJ JAMMAN', font='cinzel_bold', size=58, style=GOLD),
        dict(text='Naib Presiden Parti Warisan', font='sans_semibold', size=37, style='white', gap_before=18),
        dict(text='merangkap Ketua Bahagian Warisan Sepanggar', font='sans', size=33, style='white'),
    ]),
]

# snow density over time: (t, density, intensity)
SNOW = [(0.0, 1.0, 0.9), (16.0, 1.0, 0.9), (20.0, 0.55, 0.65), (D0, 0.7, 0.75), (E0, 0.6, 0.7),
        (F0, 1.0, 0.9), (G0, 0.55, 0.65), (G0 + 24.0, 0.45, 0.55), (H0, 1.0, 0.9), (DURATION, 1.0, 1.0)]
BOKEH = [(0.0, 0.0), (7.5, 0.0), (8.8, 1.0), (15.6, 1.0), (16.4, 0.0), (H0 + 14.16, 0.0), (H0 + 15.36, 1.0),
         (DURATION, 1.0)]

# natural sound: (src, src_in, src_out, out_t, gain_db)
NAT = [
    ('V13', 0.0, 3.2, E0, -3.0),                  # "Wow!" as the tree lights come on
    ('V24', 31.55, 33.25, gbar(2) + 0.75, 0.0),   # "Merry Christmas!"
    ('V28', 0.0, 7.75, gbar(6), 0.0),             # "Merry Christmas! Happy New Year!..." (ends 2:24)
]
# no location sound at all from 2:30 to the end (music only), at the owner's request;
# the fireworks clip (V33) never contributes sound
NAT_MUTE_FROM = 150.0
assert all(src != 'V33' for src, *_ in NAT), 'the fireworks clip must stay silent'
# music ducking: (t0, t1, depth_db)
DUCK = [
    (E0 + 0.5, E0 + 1.6, -5.0),                   # let the "Wow!" through
    (gbar(2) + 0.7, gbar(2) + 2.5, -9.0),
    (gbar(6) - 0.1, gbar(6) + 7.45, -10.0),
]
