"""Original score for the 9:16 v2 edit (D major -> E major, 88 BPM, 4/4).

Bars 1-36 keep the first score (intro, theme, taiko section).  New: an award-ceremony build (37-44),
the climax moved to the award reveal (45-52), a reflective section under Datuk's speech (53-89),
then the outro and final chord.  The bar map comes from story_v2.py, so picture and music stay locked.
Writes a multi-track MIDI file rendered later with FluidSynth + FluidR3_GM (MIT licence).
"""
import random, sys
import mido
from story_v2 import AWARD, CLOSE, LAST, REVEAL, SPEECH, SPEECH_INTRO

BPM, TPB = 88, 480
random.seed(7)
mid = mido.MidiFile(ticks_per_beat=TPB)
events = {}            # channel -> list of (tick, msg)
NOTE = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def n(s):                      # 'F#4' -> midi number
    name, octv = (s[:-1], int(s[-1])) if s[-2] not in '-' else (s[:-2], -int(s[-1]))
    return 12 * (octv + 1) + NOTE[name]
def T(bar, beat=0.0):          # bar is 1-based, beat 0-based (float)
    return int(round(((bar - 1) * 4 + beat) * TPB))
def add(ch, tick, msg):
    events.setdefault(ch, []).append((tick, msg))
def note(ch, pitch, bar, beat, dur, vel, human=0.012):
    p = n(pitch) if isinstance(pitch, str) else pitch
    jitter = int(random.gauss(0, human) * TPB) if human else 0
    t0 = max(0, T(bar, beat) + jitter)
    t1 = t0 + max(30, int(dur * TPB) - 12)
    v = max(1, min(127, int(vel + random.gauss(0, 3))))
    add(ch, t0, mido.Message('note_on', channel=ch, note=p, velocity=v))
    add(ch, t1, mido.Message('note_off', channel=ch, note=p, velocity=0))
def cc(ch, bar, beat, num, val):
    add(ch, T(bar, beat), mido.Message('control_change', channel=ch, control=num, value=int(max(0, min(127, val)))))
def ramp(ch, num, bar0, beat0, bar1, beat1, v0, v1, steps=24):
    for i in range(steps + 1):
        f = i / steps
        tb = (bar0 - 1) * 4 + beat0 + f * (((bar1 - 1) * 4 + beat1) - ((bar0 - 1) * 4 + beat0))
        add(ch, int(round(tb * TPB)), mido.Message('control_change', channel=ch, control=num, value=int(v0 + (v1 - v0) * f)))

# ---------------- instruments ----------------
PIANO, STR1, STR2, KOTO, FLUTE, CHOIR, BASS, TIMP, TAIKO, DRUM, PAD, CELESTA, HARP, HORN, PIZZ = range(15)
CH = {PIANO:0, STR1:1, STR2:2, KOTO:3, FLUTE:4, CHOIR:5, BASS:6, TIMP:7, TAIKO:8, DRUM:9, PAD:10, CELESTA:11, HARP:12, HORN:13, PIZZ:14}
setup = {  # program, volume, pan, reverb, chorus
    PIANO:  (0,   100, 64, 70, 10),
    STR1:   (48,  92,  40, 100, 30),
    STR2:   (49,  80,  88, 100, 40),
    KOTO:   (107, 84,  86, 80, 10),
    FLUTE:  (73,  88,  56, 85, 10),
    CHOIR:  (52,  74,  64, 110, 40),
    BASS:   (43,  92,  64, 60, 0),
    TIMP:   (47,  100, 54, 70, 0),
    TAIKO:  (116, 108, 64, 60, 0),
    DRUM:   (0,   92,  64, 55, 0),
    PAD:    (89,  62,  64, 100, 60),
    CELESTA:(8,   70,  92, 100, 20),
    HARP:   (46,  88,  36, 90, 10),
    HORN:   (60,  84,  70, 90, 10),
    PIZZ:   (45,  80,  50, 70, 0),
}
for inst, (prog, vol, pan, rev, cho) in setup.items():
    ch = CH[inst]
    if ch != 9:
        add(ch, 0, mido.Message('program_change', channel=ch, program=prog))
    for num, val in ((7, vol), (10, pan), (91, rev), (93, cho), (11, 127)):
        add(ch, 0, mido.Message('control_change', channel=ch, control=num, value=val))

# ---------------- harmony ----------------
CHORDS = {
 'Dmaj9': ('D2', ['D3','A3','C#4','E4','F#4']),  'D':  ('D2', ['D3','A3','D4','F#4','A4']),
 'Bm7':   ('B1', ['B2','F#3','A3','D4','F#4']),  'Bm': ('B1', ['B2','F#3','B3','D4','F#4']),
 'Gmaj7': ('G1', ['G2','D3','F#3','B3','D4']),   'G':  ('G1', ['G2','D3','G3','B3','D4']),
 'A7sus4':('A1', ['A2','E3','G3','D4','E4']),    'A':  ('A1', ['A2','E3','A3','C#4','E4']),
 'A7':    ('A1', ['A2','E3','G3','C#4','E4']),   'A/C#':('C#2', ['C#3','A3','C#4','E4','A4']),
 'F#m/A': ('A1', ['A2','F#3','A3','C#4','F#4']), 'F#m7':('F#1', ['F#2','C#3','E3','A3','C#4']),
 'Em7':   ('E2', ['E3','B3','D4','G4','B4']),    'D/F#':('F#2', ['F#2','D3','A3','D4','F#4']),
 'F#m':   ('F#1', ['F#2','C#3','F#3','A3','C#4']),
 # E major
 'Amaj7': ('A1', ['A2','E3','G#3','C#4','E4']),  'B7':  ('B1', ['B2','F#3','A3','D#4','F#4']),
 'G#m7':  ('G#1', ['G#2','D#3','F#3','B3','D#4']),'C#m7':('C#2', ['C#3','G#3','B3','E4','G#4']),
 'F#m7E': ('F#1', ['F#2','C#3','E3','A3','C#4']), 'E':   ('E1', ['E2','B2','E3','G#3','B3']),
 'Eadd9': ('E1', ['E2','B2','F#3','G#3','B3','E4']), 'B7sus4':('B1', ['B2','F#3','A3','E4','F#4']),
 'B/D#':  ('D#2', ['D#3','F#3','B3','D#4','F#4']), 'E/G#': ('G#1', ['G#2','E3','B3','E4','G#4']),
 'B':     ('B1', ['B2','F#3','B3','D#4','F#4']),
}
def up(p, k=12):
    return n(p) + k

prog = {}   # bar -> list of (beat, chord)
def setbar(bar, *chs):
    prog[bar] = [(0, chs[0])] if len(chs) == 1 else [(0, chs[0]), (2, chs[1])]
def run(bar0, chords):
    for i, c in enumerate(chords):
        setbar(bar0 + i, c)

run(1, ['Dmaj9', 'Bm7', 'Gmaj7', 'A7sus4'])
run(5, ['D', 'A/C#', 'Bm', 'F#m/A', 'G'])
setbar(10, 'Em7', 'A7sus4'); setbar(11, 'D'); setbar(12, 'A7sus4', 'A7')
HYMN_D = ['Gmaj7', 'A7', 'F#m7', 'Bm7', 'Em7', 'A7', 'Dmaj9', 'D']
run(13, HYMN_D + HYMN_D)
run(29, ['Bm', 'G', 'A', 'F#m', 'Bm', 'G', 'Em7', 'A7sus4'])
setbar(36, 'Em7', 'A7sus4')                       # back home to D for the award build
run(AWARD, ['D', 'A/C#', 'Bm', 'G', 'Em7', 'D/F#', 'G'])
setbar(AWARD + 7, 'A7sus4', 'B7')                 # pivot into E for the reveal
HYMN_E = ['Amaj7', 'B7', 'G#m7', 'C#m7', 'F#m7E', 'B7', 'E', 'E']
run(REVEAL, HYMN_E)                               # climax 45-52
setbar(SPEECH - 1, 'Eadd9')                       # breath under the speech title
P1, P2, P3, P4, P5 = SPEECH, SPEECH + 8, SPEECH + 16, SPEECH + 24, SPEECH + 28
run(P1, ['E', 'B/D#', 'C#m7', 'Amaj7', 'E/G#', 'F#m7E', 'Amaj7', 'B7sus4'])
run(P2, HYMN_E[:6] + ['Eadd9', 'E'])
run(P3, HYMN_E)
run(P4, ['C#m7', 'Amaj7', 'E/G#', 'B7sus4'])
run(P5, HYMN_E)
assert P5 + 8 == CLOSE, (P5, CLOSE)
run(CLOSE, ['Amaj7', 'B7sus4', 'C#m7', 'Eadd9'])
setbar(LAST, 'Eadd9')

def segs(bar):
    lst = prog[bar]
    return [(bt, (lst[i + 1][0] if i + 1 < len(lst) else 4) - bt, c) for i, (bt, c) in enumerate(lst)]

def section(bar):
    if bar <= 4: return 'intro'
    if bar <= 12: return 'A'
    if bar <= 36: return 'BC'
    if bar < REVEAL: return 'AW'
    if bar < SPEECH - 1: return 'CL'
    if bar < SPEECH: return 'BR'
    if bar < P2: return 'S1'
    if bar < P3: return 'S2'
    if bar < P4: return 'S3'
    if bar < P5: return 'S4'
    if bar < CLOSE: return 'S5'
    if bar < LAST: return 'OUT'
    return 'LAST'

# ---------------- pad, strings, bass, choir (sustained) ----------------
PAD_V = dict(intro=52, A=44, BC=44, AW=46, CL=48, BR=52, S1=54, S2=52, S3=52, S4=54, S5=54, OUT=52, LAST=52)
STR_V = dict(intro=62, A=62, BC=70, AW=76, CL=84, BR=62, S1=56, S2=64, S3=70, S4=62, S5=76, OUT=64, LAST=64)
BASS_V = dict(A=74, BC=74, AW=84, CL=84, BR=56, S1=58, S2=64, S3=70, S4=62, S5=74, OUT=74, LAST=74)
for bar in range(1, LAST + 1):
    sec = section(bar)
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        dd = dur if bar < LAST else 7.5
        for p in voic[1:4]:
            note(CH[PAD], p, bar, bt, dd, PAD_V[sec], human=0)
        strings = bar >= 4
        if strings:
            sv = STR_V[sec]
            for p in voic:
                note(CH[STR1], p, bar, bt, dd, sv, human=0.004)
            if (13 <= bar < SPEECH - 1) or sec in ('S3', 'S5', 'OUT', 'LAST'):
                for p in voic[2:]:
                    note(CH[STR2], up(p), bar, bt, dd, sv - 8, human=0.004)
        if sec in BASS_V:
            note(CH[BASS], bass, bar, bt, dd, BASS_V[sec], human=0)
        choir = (bar in (11, 12) or AWARD + 4 <= bar < SPEECH - 1 or (sec == 'S3' and bar >= P3 + 2) or sec == 'S5'
                 or bar == LAST)
        if choir:
            cv = {'AW': 66, 'CL': 78, 'S3': 58, 'S5': 66, 'LAST': 72}.get(sec, 70)
            for p in voic[1:]:
                note(CH[CHOIR], p, bar, bt, dd, cv, human=0)

# a little more level under the speech (no voice-over there, the music carries it) - kept to the end
for inst, vol in ((PIANO, 118), (PAD, 78), (STR1, 104), (STR2, 92), (BASS, 100), (CHOIR, 84), (FLUTE, 96), (HORN, 94),
                  (CELESTA, 80), (HARP, 94), (KOTO, 90)):
    cc(CH[inst], SPEECH - 1, 0, 7, vol)

# expression swells (CC11)
ramp(CH[STR1], 11, 4, 0, 5, 0, 40, 110)
ramp(CH[STR1], 11, 9, 0, 11, 0, 90, 127)
ramp(CH[STR1], 11, 11, 0, 12, 0, 127, 105)
ramp(CH[STR1], 11, 27, 0, 29, 0, 100, 127)
ramp(CH[STR1], 11, 35, 0, 36, 0, 95, 110)
ramp(CH[STR1], 11, AWARD, 0, REVEAL, 0, 92, 127, steps=48)
ramp(CH[STR1], 11, SPEECH - 2, 0, SPEECH - 1, 0, 127, 70)
ramp(CH[STR1], 11, P1, 0, P1 + 4, 0, 70, 110)
ramp(CH[STR1], 11, P3 + 2, 0, P3 + 5, 2, 95, 127)
ramp(CH[STR1], 11, P3 + 6, 0, P4 + 1, 0, 127, 92)
ramp(CH[STR1], 11, P5 + 2, 0, P5 + 5, 0, 96, 127)
ramp(CH[STR1], 11, LAST, 0, LAST, 7.5, 115, 30, steps=30)
ramp(CH[STR2], 11, 13, 0, 14, 0, 60, 110)
ramp(CH[STR2], 11, SPEECH - 2, 0, SPEECH - 1, 0, 110, 60)
ramp(CH[STR2], 11, P3, 0, P3 + 2, 0, 70, 110)
ramp(CH[STR2], 11, LAST, 0, LAST, 7.5, 110, 20, steps=30)
ramp(CH[CHOIR], 11, AWARD + 4, 0, REVEAL, 0, 70, 120)
ramp(CH[CHOIR], 11, SPEECH - 2, 0, SPEECH - 1, 0, 120, 50)
ramp(CH[CHOIR], 11, P3 + 2, 0, P3 + 5, 0, 60, 110)
ramp(CH[CHOIR], 11, P3 + 6, 0, P4, 0, 110, 70)
ramp(CH[CHOIR], 11, P5, 0, P5 + 5, 0, 70, 120)
ramp(CH[CHOIR], 11, LAST, 0, LAST, 7.5, 120, 20, steps=30)
ramp(CH[PAD], 11, LAST, 0, LAST, 7.5, 127, 30, steps=30)

# ---------------- piano ----------------
def piano_arp(bar, vel=58, pattern=(0, 1, 2, 3, 4, 3, 2, 1), oct_up=0):
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        tones = [n(p) + 12 * oct_up for p in voic]
        note(CH[PIANO], n(bass) + 12, bar, bt, dur, vel + 8)
        for k in range(int(dur * 2)):
            idx = pattern[k % len(pattern)] % len(tones)
            note(CH[PIANO], tones[idx] + 12, bar, bt + k * 0.5, 0.9, vel - 6 + (8 if k % 2 == 0 else 0))
for bar in range(1, 13):
    piano_arp(bar, vel=60 if bar <= 4 else 54)
for bar in range(13, 29):
    piano_arp(bar, vel=46)
for bar in range(REVEAL, SPEECH - 2):
    piano_arp(bar, vel=56, pattern=(0, 2, 4, 2, 1, 3, 4, 3))
for bar in range(SPEECH - 1, CLOSE):                      # under the speech
    sec = section(bar)
    v = dict(BR=52, S1=60, S2=54, S3=54, S4=62, S5=54)[sec]
    piano_arp(bar, vel=v, pattern=(0, 2, 4, 5, 4, 2, 1, 3) if sec in ('S1', 'S4', 'BR') else (0, 2, 4, 2, 1, 3, 4, 3))
for bar in range(CLOSE, LAST):
    piano_arp(bar, vel=50, pattern=(0, 2, 4, 5, 4, 2, 1, 3))
# award build: piano octaves on the strong beats
for bar in range(AWARD, REVEAL):
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        for b2 in (bt, bt + 2) if dur == 4 else (bt,):
            for p in (n(bass) + 12, n(bass) + 24, n(voic[2]) + 12, n(voic[3]) + 12):
                note(CH[PIANO], p, bar, b2, 1.6, 64)
for bar in range(1, LAST + 1):                              # sustain pedal per chord change
    for bt, dur, c in segs(bar):
        cc(CH[PIANO], bar, bt, 64, 0)
        cc(CH[PIANO], bar, bt + 0.05, 64, 110)
for p in ['E2', 'B2', 'E3', 'G#3', 'B3', 'F#4', 'G#4', 'B4', 'E5']:
    note(CH[PIANO], p, LAST, 0, 7.5, 62, human=0)

def melody(ch, bar, seq, vel, trans=0, human=0.008):
    beat = 0.0
    for p, d in seq:
        if p:
            note(ch, n(p) + trans, bar + int(beat // 4), beat % 4, d * 0.98, vel, human)
        beat += d

# section A melody (as the first score)
melA = [('A4',1),('D5',1),('F#5',1.5),('E5',.5), ('E5',2),('C#5',1),('A4',1), ('B4',1),('D5',1),('F#5',1.5),('E5',.5),
        ('C#5',2),('A4',2), ('B4',1),('D5',1),('G5',1.5),('F#5',.5), ('E5',2),('D5',1),('E5',1), ('F#5',4), ('E5',2),(None,2)]
melody(CH[PIANO], 5, melA, 74, trans=12)
melody(CH[CELESTA], 9, [('B4',1),('D5',1),('G5',1.5),('F#5',.5), ('E5',2),('D5',1),('E5',1), ('F#5',4)], 52, trans=12)
melody(CH[HORN], 11, [('F#4',4), ('E4',2), ('C#4',2)], 70)

theme1 = [('B4',1.5),('A4',.5),('B4',1),('D5',1), ('E5',1.5),('D5',.5),('B4',1),('A4',1), ('A4',1.5),('F#4',.5),('A4',1),('B4',1),
          ('F#4',3),('E4',.5),('F#4',.5), ('E4',1),('F#4',1),('A4',1),('B4',1), ('D5',1.5),('E5',.5),('D5',1),('B4',.5),('A4',.5),
          ('A4',4), (None,2),('A4',.5),('B4',.5),('D5',.5),('E5',.5)]
theme2 = [('F#5',1.5),('E5',.5),('D5',1),('E5',1), ('A5',1.5),('F#5',.5),('E5',1),('D5',1), ('E5',1.5),('D5',.5),('B4',1),('A4',1),
          ('B4',3),('A4',.5),('B4',.5), ('D5',1),('E5',1),('F#5',1),('A5',1), ('B5',1.5),('A5',.5),('F#5',1),('E5',1), ('D5',4), (None,4)]
theme3 = [('G#5',1.5),('F#5',.5),('E5',1),('F#5',1), ('B5',1.5),('G#5',.5),('F#5',1),('E5',1), ('F#5',1.5),('E5',.5),('C#5',1),('B4',1),
          ('C#5',3),('B4',.5),('C#5',.5), ('E5',1),('F#5',1),('G#5',1),('B5',1), ('C#6',1.5),('B5',.5),('G#5',1),('F#5',1), ('E5',4), (None,4)]
melody(CH[FLUTE], 13, theme1, 84)
melody(CH[FLUTE], 21, theme2, 90)
melody(CH[STR2], 21, theme2, 70, trans=-12, human=0.004)

def koto_run(bar, beat, notes, vel=70, step=0.25):
    for i, p in enumerate(notes):
        note(CH[KOTO], p, bar, beat + i * step, 0.8, vel - i * 2)
koto_run(3, 2, ['A5', 'B5', 'D6', 'E6', 'F#6'], 62)
koto_run(4, 2.5, ['E6', 'D6', 'B5', 'A5'], 58)
koto_run(8, 2, ['F#5', 'A5', 'B5', 'C#6'], 60)
koto_run(16, 3, ['A5', 'B5', 'D6', 'E6'], 66)
koto_run(19, 2, ['D6', 'B5', 'A5', 'F#5', 'E5', 'D5'], 64)
koto_run(24, 3, ['F#5', 'A5', 'B5', 'D6'], 68)
koto_run(27, 2, ['A5', 'B5', 'D6', 'E6', 'F#6', 'A6'], 70)

# ---------------- section C (29-36): ostinato drive ----------------
for bar in range(29, 37):
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        tones = [n(p) for p in voic]
        for k in range(int(dur * 4)):
            idx = [1, 3, 2, 4, 1, 3, 2, 4][k % 8]
            note(CH[STR2], tones[idx] + 12, bar, bt + k * 0.25, 0.22, 66 + (14 if k % 4 == 0 else 0), human=0.003)
        for k in range(int(dur * 2)):
            note(CH[PIZZ], n(bass) + (12 if k % 2 else 0), bar, bt + k * 0.5, 0.3, 74 + (10 if k % 2 == 0 else 0))
koto_lines = [['B5','D6','E6','F#6'], ['G5','A5','B5','D6'], ['A5','C#6','E6','A6'], ['F#5','A5','C#6','E6'],
              ['B5','D6','F#6','A6'], ['G5','B5','D6','G6'], ['E6','D6','B5','G5'], ['A5','B5','D6','E6']]
for i, line in enumerate(koto_lines):
    koto_run(29 + i, 0, line, 76, step=0.5)
    koto_run(29 + i, 2.5, list(reversed(line))[:3], 66, step=0.25)
melody(CH[FLUTE], 31, [('E5',2),('F#5',1),('A5',1), ('F#5',4), (None,8), ('E5',1),('D5',1),('B4',1),('D5',1), ('E5',4)], 86)
melody(CH[HORN], 33, [('B3',4), ('B3',2), ('D4',2), ('E4',4), ('E4',4)], 74)

# ---------------- award build (37-44): processional in D ----------------
fanfare = [('A4',1.5),('D5',.5),('F#5',2), ('E5',1.5),('C#5',.5),('A4',2), ('B4',1),('D5',1),('F#5',1),('B5',1), ('A5',3),('G5',.5),('F#5',.5),
           ('E5',1.5),('G5',.5),('B5',2), ('A5',1.5),('F#5',.5),('D5',2), ('G5',1),('F#5',1),('E5',1),('D5',1), ('E5',2),('F#5',2)]
melody(CH[HORN], AWARD, fanfare, 82, trans=-12)
melody(CH[STR2], AWARD, fanfare, 74, human=0.004)
melody(CH[FLUTE], AWARD + 4, fanfare[13:], 82, trans=0)
for bar in range(AWARD, REVEAL):
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        for k in range(int(dur * 2)):
            note(CH[PIZZ], n(bass) + (12 if k % 2 else 0), bar, bt + k * 0.5, 0.3, 70 + (10 if k % 2 == 0 else 0))
koto_run(AWARD + 3, 2.5, ['B5', 'D6', 'E6', 'F#6'], 64)

# ---------------- climax (45-52): the award, theme in E ----------------
melody(CH[FLUTE], REVEAL, theme3, 96)
melody(CH[STR2], REVEAL, theme3, 84, human=0.004)
melody(CH[HORN], REVEAL, theme3, 76, trans=-12)
for bar in range(REVEAL, SPEECH - 2):
    for bt, dur, c in segs(bar):
        bass, voic = CHORDS[c]
        for k in range(int(dur * 2)):
            note(CH[PIZZ], n(bass) + (12 if k % 2 else 0), bar, bt + k * 0.5, 0.3, 78)
koto_run(REVEAL + 3, 2, ['B5', 'C#6', 'E6', 'F#6', 'G#6'], 74)
koto_run(SPEECH - 2, 0, ['B6', 'G#6', 'F#6', 'E6', 'C#6', 'B5', 'G#5', 'F#5'], 66, step=0.375)
for p in ['E5', 'G#5', 'B5', 'E6']:
    note(CH[CELESTA], p, SPEECH - 2, 0.5, 5, 44, human=0)

# ---------------- under the speech (53-89) ----------------
melody(CH[CELESTA], SPEECH - 1, [('B4',1),('E5',1),('F#5',1),('G#5',1)], 40, trans=12)
mel1 = [('B4',2),('G#4',1),('E4',1), ('F#4',3),(None,1), ('E4',1),('G#4',1),('C#5',2), ('B4',4),
        ('G#4',2),('B4',1),('E5',1), ('C#5',3),(None,1), ('C#5',1),('B4',1),('A4',1),('C#5',1), ('B4',4)]
melody(CH[PIANO], P1, mel1, 72, trans=12)
melody(CH[STR2], P2, theme1, 78, trans=2, human=0.004)              # theme 1, now in E, on violins
melody(CH[FLUTE], P3, theme2, 82, trans=2)                           # theme 2 on flute
melody(CH[STR2], P3, theme2, 62, trans=-10, human=0.004)
mel4 = [('E4',2),('C#4',1),('B3',1), ('A3',3),('B3',1), ('G#3',2),('B3',1),('E4',1), ('F#4',4)]
melody(CH[PIANO], P4, mel4, 72, trans=12)
melody(CH[HORN], P5, theme3, 74, trans=-12)                          # the award theme, warmer and slower-feeling
melody(CH[STR2], P5, theme3, 74, human=0.004)
melody(CH[FLUTE], P5 + 4, theme3[15:], 80)            # second half of the theme, in time with horn + violins
ramp(CH[FLUTE], 11, P5 + 4, 0, P5 + 5, 0, 80, 127)
koto_run(P1 + 3, 2.5, ['G#5', 'B5', 'C#6', 'E6'], 50)
koto_run(P2 + 3, 2.5, ['F#5', 'G#5', 'B5', 'C#6'], 50)
koto_run(P4 + 1, 2, ['E6', 'C#6', 'B5', 'G#5', 'F#5'], 52)
for bar, vel in ((P2, 46), (P5 + 5, 50)):                            # celesta sparkle: the award named / the last line
    for i, p in enumerate(['E5', 'G#5', 'B5', 'E6', 'G#6']):
        note(CH[CELESTA], p, bar, i * 0.25, 2.5, vel - i * 2, human=0)

# ---------------- outro + final chord ----------------
melody(CH[PIANO], CLOSE, [('C#5',1),('B4',1),('G#4',2), ('F#4',1),('G#4',1),('B4',2), ('E5',3),('C#5',1), ('B4',2),('G#4',1),('F#4',1)], 66, trans=12)
melody(CH[CELESTA], CLOSE + 2, [('E5',1),('G#5',1),('B5',1),('E6',1), ('F#6',2),('G#6',2)], 48, trans=12)
for p in ['E5', 'G#5', 'B5', 'E6']:
    note(CH[CELESTA], p, LAST, 0, 6, 46, human=0)

# ---------------- harp glissandi (transitions) ----------------
def gliss(bar, beat, start, steps, scale, vel=66, span=1.0, down=False):
    sc = [n(p) for p in scale]
    allp = sorted({p + 12 * o for p in sc for o in range(-2, 4)})
    i0 = min(range(len(allp)), key=lambda i: abs(allp[i] - n(start)))
    for k in range(steps):
        idx = i0 - k if down else i0 + k
        if 0 <= idx < len(allp):
            note(CH[HARP], allp[idx], bar, beat + k * span / steps, 1.5, vel + k, human=0)
DMAJ = ['D4', 'E4', 'F#4', 'A4', 'B4']; EMAJ = ['E4', 'F#4', 'G#4', 'B4', 'C#5']
gliss(4, 3, 'D3', 14, DMAJ)
gliss(10, 3, 'A3', 16, DMAJ)
gliss(12, 3, 'D4', 14, DMAJ)
gliss(20, 3, 'A3', 14, DMAJ, span=0.9)
gliss(28, 3, 'D4', 14, DMAJ)
gliss(36, 3, 'A3', 16, DMAJ)
gliss(AWARD + 3, 3, 'D4', 14, DMAJ, vel=60)
gliss(REVEAL - 1, 3, 'B3', 16, EMAJ)
gliss(SPEECH - 2, 2, 'E6', 18, EMAJ, vel=56, span=1.6, down=True)
for b in (P2 - 1, P3 - 1, P5 - 1):
    gliss(b, 3, 'E4', 12, EMAJ, vel=50)
gliss(CLOSE - 1, 3, 'B3', 14, EMAJ, vel=56)
gliss(LAST - 1, 2, 'E3', 18, EMAJ, span=1.6)

# ---------------- percussion ----------------
KICK, SNARE, CRASH, CHINA, RIDE, SHAKER, TAMB, TRI_O, TOM_L, TOM_M, TOM_H, SPLASH = 35, 38, 49, 52, 51, 82, 54, 81, 41, 45, 48, 55
def drum(p, bar, beat, vel, d=0.25):
    note(9, p, bar, beat, d, vel, human=0.004)
def taiko(bar, beat, vel, pitch='C3'):
    note(CH[TAIKO], pitch, bar, beat, 0.9, vel, human=0.003)
def timp_roll(bar0, beat0, beats, v0, v1, pitch='A2'):
    total = int(beats * 6)
    for k in range(total):
        f = k / max(1, total - 1)
        note(CH[TIMP], pitch, bar0 + int((beat0 + k / 6) // 4), (beat0 + k / 6) % 4, 0.2, v0 + (v1 - v0) * f, human=0)

drum(TRI_O, 1, 0, 50, 2)
timp_roll(4, 2, 2, 30, 80, 'A2')
drum(CRASH, 5, 0, 60, 2)
for bar in range(7, 11):
    drum(KICK, bar, 0, 52)
for bar in range(9, 11):
    for k in range(8):
        drum(SHAKER, bar, k * 0.5, 34 + (8 if k % 2 == 0 else 0))
timp_roll(10, 2, 2, 40, 112, 'A2')
drum(CRASH, 11, 0, 118, 4); drum(CHINA, 11, 0, 80, 2); drum(KICK, 11, 0, 120)
taiko(11, 0, 124, 'C3'); taiko(11, 0, 110, 'G2'); note(CH[TIMP], 'D2', 11, 0, 2, 118, human=0)
taiko(11, 2.5, 80); taiko(11, 3, 96)
drum(SPLASH, 12, 3.5, 60)
for bar in range(13, 29):
    full = bar >= 21
    drum(KICK, bar, 0, 74 if full else 62)
    drum(KICK, bar, 2.5, 50 if full else 40)
    drum(KICK, bar, 3 if full else 2, 62 if full else 50)
    for k in range(8):
        drum(SHAKER, bar, k * 0.5, (52 if full else 42) + (10 if k % 2 == 1 else 0))
    if full:
        for k in (1, 3):
            drum(TAMB, bar, k, 54)
        taiko(bar, 0, 92); taiko(bar, 2, 70)
    if bar in (13, 21):
        drum(CRASH, bar, 0, 96 if full else 80, 2)
for k, (p, v) in enumerate([(TOM_H, 80), (TOM_H, 84), (TOM_M, 88), (TOM_M, 92), (TOM_L, 96), (TOM_L, 100), (TOM_L, 106), (KICK, 110)]):
    drum(p, 28, 2 + k * 0.25, v)
timp_roll(28, 2, 2, 50, 110, 'D2')
TAIKO_PAT = [(0, 120, 'C3'), (0.75, 70, 'C3'), (1.5, 88, 'G2'), (2, 108, 'C3'), (2.75, 70, 'C3'), (3, 96, 'G2'), (3.5, 84, 'C3')]
for bar in range(29, 37):
    for bt, v, p in TAIKO_PAT:
        taiko(bar, bt, v, p)
    drum(KICK, bar, 0, 90); drum(KICK, bar, 2, 80)
    for k in range(16):
        drum(SHAKER, bar, k * 0.25, 40 + (16 if k % 4 == 0 else 6 if k % 2 == 0 else 0))
    if bar % 2 == 1:
        drum(CHINA, bar, 0, 86, 1)
drum(CRASH, 29, 0, 108, 2)
timp_roll(36, 1, 3, 50, 116, 'A2')
for k in range(8):
    taiko(36, 2 + k * 0.25, 70 + k * 7)
# award build: processional snare, taiko on 1 and 3, timpani on the downbeats
drum(CRASH, AWARD, 0, 104, 3); note(CH[TIMP], 'D2', AWARD, 0, 2, 112, human=0); taiko(AWARD, 0, 118, 'G2')
for i, bar in enumerate(range(AWARD, REVEAL - 1)):
    g = 0.78 + 0.05 * i
    taiko(bar, 0, int(104 * g)); taiko(bar, 2, int(84 * g))
    for bt, v in ((0, 70), (1.5, 52), (2, 64), (2.75, 46), (3, 56), (3.5, 60), (3.75, 64)):
        drum(SNARE, bar, bt, int(v * g))
    if bar % 2 == 1:
        note(CH[TIMP], 'D2' if bar < AWARD + 4 else 'A2', bar, 0, 1.5, int(100 * g), human=0)
drum(CRASH, AWARD + 4, 0, 92, 2)
for k in range(16):                                   # snare roll into the reveal
    drum(SNARE, REVEAL - 1, k * 0.25, 50 + k * 3)
timp_roll(REVEAL - 1, 0, 4, 50, 122, 'B2')
for k in range(8):
    taiko(REVEAL - 1, 2 + k * 0.25, 72 + k * 6)
# climax
for bar in range(REVEAL, SPEECH - 2):
    drum(KICK, bar, 0, 100); drum(KICK, bar, 2, 88); drum(KICK, bar, 2.5, 60)
    taiko(bar, 0, 116); taiko(bar, 1.5, 76); taiko(bar, 2, 100); taiko(bar, 3.5, 80)
    for k in range(8):
        drum(TAMB, bar, k * 0.5, 50 + (14 if k % 2 == 1 else 0))
    if bar in (REVEAL, REVEAL + 4):
        drum(CRASH, bar, 0, 120, 3); drum(CHINA, bar, 0, 84, 2)
        note(CH[TIMP], 'E2', bar, 0, 1.5, 120, human=0)
drum(CRASH, SPEECH - 2, 0, 74, 4); note(CH[TIMP], 'E2', SPEECH - 2, 0, 2, 84, human=0)
# speech: only soft timpani swells and a cymbal on the emotional peaks
timp_roll(P3 + 3, 2, 2, 24, 64, 'B2')
note(CH[TIMP], 'E2', P3 + 4, 0, 2, 66, human=0)
timp_roll(P5 + 4, 1, 3, 24, 80, 'B2')
note(CH[TIMP], 'E2', P5 + 5, 0, 2, 78, human=0); drum(CRASH, P5 + 5, 0, 52, 4)
# outro + final
drum(CRASH, CLOSE, 0, 70, 4)
note(CH[TIMP], 'E2', CLOSE, 0, 2, 80, human=0)
timp_roll(LAST - 1, 1, 3, 20, 80, 'E2')
drum(CRASH, LAST, 0, 70, 6); note(CH[TIMP], 'E2', LAST, 0, 3, 100, human=0); taiko(LAST, 0, 96, 'G2')

# ---------------- write ----------------
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('time_signature', numerator=4, denominator=4, time=0))
mid.tracks.append(meta)
end_tick = T(LAST, 8)
for ch, evs in sorted(events.items()):
    tr = mido.MidiTrack()
    evs.sort(key=lambda e: (e[0], 0 if e[1].type == 'note_off' else 1))
    last = 0
    for t, m in evs:
        tr.append(m.copy(time=t - last)); last = t
    tr.append(mido.MetaMessage('end_of_track', time=max(0, end_tick - last)))
    mid.tracks.append(tr)
mid.save(sys.argv[1])
print("bars:", LAST, "seconds to final downbeat:", (LAST - 1) * 4 * 60 / BPM)
