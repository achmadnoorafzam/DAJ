#!/usr/bin/env python3
"""Christmas medley (public-domain melodies) arranged as MIDI, rendered with FluidSynth.

Melodies used (all public domain): Jingle Bells (Pierpont, 1857), Deck the Halls
(Welsh traditional), Joy to the World (Lowell Mason, 1839), We Wish You a Merry
Christmas (English traditional). The arrangement and the rendering are original,
so the resulting track has no third-party copyright.

Usage: python3 music.py OUT_DIR
Writes OUT_DIR/medley.mid, OUT_DIR/medley_raw.wav and OUT_DIR/sections.json
(section start/end times in seconds and every beat time, for cutting video to music).
"""
import json
import os
import random
import subprocess
import sys

import mido

TPB = 480  # ticks per beat
random.seed(17)

NOTE_BASE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def n(name):
    """'C#4' -> 61, 'Bb3' -> 58."""
    letter = name[0]
    acc = 0
    i = 1
    while i < len(name) and name[i] in '#b':
        acc += 1 if name[i] == '#' else -1
        i += 1
    octave = int(name[i:])
    return 12 * (octave + 1) + NOTE_BASE[letter] + acc


CHORD_IV = {
    '': [0, 4, 7], 'm': [0, 3, 7], '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11],
    'm7': [0, 3, 7, 10], 'sus4': [0, 5, 7], '6': [0, 4, 7, 9], 'dim': [0, 3, 6],
}


def chord_pcs(sym):
    root = sym[0]
    rest = sym[1:]
    acc = 0
    if rest[:1] in ('#', 'b'):
        acc = 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return (NOTE_BASE[root] + acc) % 12, CHORD_IV[rest]


def transpose_sym(sym, semis):
    names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
    root = sym[0]
    rest = sym[1:]
    acc = 0
    if rest[:1] in ('#', 'b'):
        acc = 1 if rest[0] == '#' else -1
        rest = rest[1:]
    pc = (NOTE_BASE[root] + acc + semis) % 12
    return names[pc] + rest


def voicing(sym, low, high):
    """All chord tones between low and high (MIDI numbers)."""
    root, ivs = chord_pcs(sym)
    pcs = {(root + iv) % 12 for iv in ivs}
    return [p for p in range(low, high + 1) if p % 12 in pcs]


def close_voicing(sym, center, size=4):
    root, ivs = chord_pcs(sym)
    pcs = [(root + iv) % 12 for iv in ivs]
    cands = []
    for p in range(center - 12, center + 13):
        if p % 12 in pcs:
            cands.append(p)
    cands.sort(key=lambda p: abs(p - center))
    out = sorted(cands[:size])
    return out


def bass_note(sym, low=n('E2')):
    root, _ = chord_pcs(sym)
    p = low + ((root - low) % 12)
    return p


def fifth_note(sym, low=n('E2')):
    root, ivs = chord_pcs(sym)
    pc = (root + 7) % 12
    p = low + ((pc - low) % 12)
    return p


class Song:
    def __init__(self):
        self.notes = []  # (start_tick, dur_tick, ch, pitch, vel)
        self.cc = []     # (tick, ch, control, value)
        self.prog = []   # (tick, ch, program)
        self.tempos = [] # (tick, bpm)
        self.timesigs = []  # (tick, num, den)

    def note(self, beat, dur, ch, pitch, vel, human=True):
        t = int(round(beat * TPB))
        d = max(1, int(round(dur * TPB)))
        if human and ch != 9:
            t += random.randint(-6, 6)
            vel += random.randint(-5, 5)
        elif human:
            t += random.randint(-3, 3)
            vel += random.randint(-4, 4)
        t = max(0, t)
        self.notes.append((t, d, ch, pitch, max(1, min(127, vel))))

    def program(self, beat, ch, prog):
        self.prog.append((int(round(beat * TPB)), ch, prog))

    def control(self, beat, ch, ctl, val):
        self.cc.append((int(round(beat * TPB)), ch, ctl, int(max(0, min(127, val)))))

    def ramp(self, beat0, beat1, ch, ctl, v0, v1, steps=24):
        for k in range(steps + 1):
            b = beat0 + (beat1 - beat0) * k / steps
            self.control(b, ch, ctl, v0 + (v1 - v0) * k / steps)

    def tempo(self, beat, bpm):
        self.tempos.append((int(round(beat * TPB)), bpm))

    def timesig(self, beat, num, den=4):
        self.timesigs.append((int(round(beat * TPB)), num, den))

    def melody(self, beat, seq, ch, vel=90, octave=0, legato=0.92, accent_first=True):
        b = beat
        for i, (name, dur) in enumerate(seq):
            if name != 'R':
                v = vel
                self.note(b, dur * legato, ch, n(name) + 12 * octave, v)
            b += dur
        return b

    def save(self, path, keep=None):
        """Write a type-1 MIDI file; keep(ch, pitch) filters notes (for rendering stems)."""
        mid = mido.MidiFile(ticks_per_beat=TPB)
        meta = mido.MidiTrack()
        mid.tracks.append(meta)
        ev = []
        for t, bpm in self.tempos:
            ev.append((t, 0, mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0)))
        for t, num, den in self.timesigs:
            ev.append((t, 0, mido.MetaMessage('time_signature', numerator=num, denominator=den, time=0)))
        ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for t, _, m in ev:
            m.time = t - last
            last = t
            meta.append(m)
        tracks = {}
        for t, ch, p in self.prog:
            tracks.setdefault(ch, []).append((t, 0, mido.Message('program_change', channel=ch, program=p, time=0)))
        for t, ch, c, v in self.cc:
            tracks.setdefault(ch, []).append((t, 1, mido.Message('control_change', channel=ch, control=c, value=v, time=0)))
        for t, d, ch, p, v in self.notes:
            if keep is not None and not keep(ch, p):
                continue
            tracks.setdefault(ch, []).append((t, 3, mido.Message('note_on', channel=ch, note=p, velocity=v, time=0)))
            tracks.setdefault(ch, []).append((t + d, 2, mido.Message('note_off', channel=ch, note=p, velocity=0, time=0)))
        for ch in sorted(tracks):
            tr = mido.MidiTrack()
            evs = sorted(tracks[ch], key=lambda e: (e[0], e[1]))
            last = 0
            for t, _, m in evs:
                m.time = t - last
                last = t
                tr.append(m)
            mid.tracks.append(tr)
        mid.save(path)


# ---------------------------------------------------------------- melodies
JB = [  # Jingle Bells chorus, key G, 16 bars of 4/4
    ('B4', 1), ('B4', 1), ('B4', 2),
    ('B4', 1), ('B4', 1), ('B4', 2),
    ('B4', 1), ('D5', 1), ('G4', 1.5), ('A4', 0.5),
    ('B4', 4),
    ('C5', 1), ('C5', 1), ('C5', 1.5), ('C5', 0.5),
    ('C5', 1), ('B4', 1), ('B4', 1), ('B4', 0.5), ('B4', 0.5),
    ('B4', 1), ('A4', 1), ('A4', 1), ('B4', 1),
    ('A4', 2), ('D5', 2),
    ('B4', 1), ('B4', 1), ('B4', 2),
    ('B4', 1), ('B4', 1), ('B4', 2),
    ('B4', 1), ('D5', 1), ('G4', 1.5), ('A4', 0.5),
    ('B4', 4),
    ('C5', 1), ('C5', 1), ('C5', 1.5), ('C5', 0.5),
    ('C5', 1), ('B4', 1), ('B4', 1), ('B4', 0.5), ('B4', 0.5),
    ('D5', 1), ('D5', 1), ('C5', 1), ('A4', 1),
    ('G4', 4),
]
JB_CH = [  # per bar: list of (chord, beats)
    [('G', 4)], [('G', 4)], [('G', 4)], [('G', 2), ('G7', 2)],
    [('C', 4)], [('G', 4)], [('A7', 4)], [('D7', 4)],
    [('G', 4)], [('G', 4)], [('G', 4)], [('G', 2), ('G7', 2)],
    [('C', 2), ('Cm', 2)], [('G', 2), ('E7', 2)], [('A7', 2), ('D7', 2)], [('G', 4)],
]

DH = [  # Deck the Halls, key G, 16 bars
    ('D5', 1.5), ('C5', 0.5), ('B4', 1), ('A4', 1),
    ('G4', 1), ('A4', 1), ('B4', 1), ('G4', 1),
    ('A4', 0.5), ('B4', 0.5), ('C5', 0.5), ('A4', 0.5), ('B4', 1.5), ('A4', 0.5),
    ('G4', 1), ('F#4', 1), ('G4', 2),
    ('D5', 1.5), ('C5', 0.5), ('B4', 1), ('A4', 1),
    ('G4', 1), ('A4', 1), ('B4', 1), ('G4', 1),
    ('A4', 0.5), ('B4', 0.5), ('C5', 0.5), ('A4', 0.5), ('B4', 1.5), ('A4', 0.5),
    ('G4', 1), ('F#4', 1), ('G4', 2),
    ('A4', 1.5), ('B4', 0.5), ('C5', 1), ('A4', 1),
    ('B4', 1.5), ('C5', 0.5), ('D5', 1), ('A4', 1),
    ('B4', 0.5), ('C#5', 0.5), ('D5', 1), ('E5', 0.5), ('F#5', 0.5), ('G5', 1),
    ('F#5', 1), ('E5', 1), ('D5', 2),
    ('D5', 1.5), ('C5', 0.5), ('B4', 1), ('A4', 1),
    ('G4', 1), ('A4', 1), ('B4', 1), ('G4', 1),
    ('E5', 0.5), ('E5', 0.5), ('E5', 0.5), ('E5', 0.5), ('D5', 1.5), ('C5', 0.5),
    ('B4', 1), ('A4', 1), ('G4', 2),
]
DH_CH = [
    [('G', 3), ('D7', 1)], [('G', 1), ('D7', 1), ('G', 2)], [('Am', 1), ('D7', 1), ('G', 2)], [('G', 1), ('D7', 1), ('G', 2)],
    [('G', 3), ('D7', 1)], [('G', 1), ('D7', 1), ('G', 2)], [('Am', 1), ('D7', 1), ('G', 2)], [('G', 1), ('D7', 1), ('G', 2)],
    [('D7', 2), ('Am', 1), ('D7', 1)], [('G', 3), ('D7', 1)], [('A7', 1), ('D', 1), ('A7', 2)], [('D', 1), ('A7', 1), ('D', 1), ('D7', 1)],
    [('G', 3), ('D7', 1)], [('G', 1), ('D7', 1), ('G', 2)], [('C', 2), ('G', 1), ('D7', 1)], [('G', 1), ('D7', 1), ('G', 2)],
]

JW = [  # Joy to the World, key D (2/4 bars concatenated), 40 beats
    ('D5', 1), ('C#5', 0.75), ('B4', 0.25),
    ('A4', 1.5), ('G4', 0.5),
    ('F#4', 1), ('E4', 1),
    ('D4', 1.5), ('A4', 0.5),
    ('B4', 1.5), ('B4', 0.5),
    ('C#5', 1.5), ('C#5', 0.5),
    ('D5', 1.5), ('D5', 0.5),
    ('D5', 0.5), ('C#5', 0.5), ('B4', 0.5), ('A4', 0.5),
    ('A4', 0.75), ('G4', 0.25), ('F#4', 0.5), ('D5', 0.5),
    ('D5', 0.5), ('C#5', 0.5), ('B4', 0.5), ('A4', 0.5),
    ('A4', 0.75), ('G4', 0.25), ('F#4', 0.5), ('F#4', 0.5),
    ('F#4', 0.5), ('F#4', 0.5), ('F#4', 0.5), ('F#4', 0.25), ('G4', 0.25),
    ('A4', 1.5), ('G4', 0.25), ('F#4', 0.25),
    ('E4', 0.5), ('E4', 0.5), ('E4', 0.5), ('E4', 0.25), ('F#4', 0.25),
    ('G4', 1.5), ('F#4', 0.25), ('E4', 0.25),
    ('D4', 0.5), ('D5', 1), ('B4', 0.5),
    ('A4', 0.75), ('G4', 0.25), ('F#4', 0.5), ('G4', 0.5),
    ('F#4', 1), ('E4', 1),
    ('D4', 4),
]
JW_CH = [  # per 2/4 bar
    [('D', 2)], [('D', 1.5), ('A7', 0.5)], [('D', 1), ('A7', 1)], [('D', 1.5), ('A7', 0.5)],
    [('G', 2)], [('A', 2)], [('D', 2)], [('D', 1), ('G', 1)],
    [('A7', 1), ('D', 1)], [('D', 1), ('G', 1)], [('A7', 1), ('D', 1)], [('D', 2)],
    [('D', 2)], [('A7', 2)], [('A7', 2)], [('D', 1), ('G', 1)],
    [('D', 1.5), ('A7', 0.5)], [('D', 1), ('A7', 1)], [('D', 4)],
]

WW_PICK = [('E4', 1)]
WW = [  # We Wish You a Merry Christmas, key A, 8 bars of 3/4
    ('A4', 1), ('A4', 0.5), ('B4', 0.5), ('A4', 0.5), ('G#4', 0.5),
    ('F#4', 1), ('F#4', 1), ('F#4', 1),
    ('B4', 1), ('B4', 0.5), ('C#5', 0.5), ('B4', 0.5), ('A4', 0.5),
    ('G#4', 1), ('E4', 1), ('E4', 1),
    ('C#5', 1), ('C#5', 0.5), ('D5', 0.5), ('C#5', 0.5), ('B4', 0.5),
    ('A4', 1), ('F#4', 1), ('E4', 0.5), ('E4', 0.5),
    ('F#4', 1), ('B4', 1), ('G#4', 1),
    ('A4', 3),
]
WW_CH = [[('A', 3)], [('D', 3)], [('B7', 3)], [('E', 3)], [('C#7', 3)], [('F#m', 3)], [('D', 1), ('E7', 2)], [('A', 3)]]


def seq_from(seq, beat_from, beat_to=None):
    """Sub-sequence of (name, dur) notes starting at beat_from (must fall on a note boundary)."""
    out, b = [], 0.0
    for name, d in seq:
        if b >= beat_from - 1e-6 and (beat_to is None or b < beat_to - 1e-6):
            out.append((name, d))
        b += d
    return out


def tr_seq(seq, semis):
    out = []
    for name, d in seq:
        if name == 'R':
            out.append((name, d))
        else:
            p = n(name) + semis
            out.append((p, d))
    return out


def play_seq(song, beat, seq, ch, vel, octave=0, legato=0.92, semis=0, vel_shape=None):
    b = beat
    for i, (name, d) in enumerate(seq):
        if name != 'R':
            p = (n(name) if isinstance(name, str) else name) + semis + 12 * octave
            v = vel
            if vel_shape:
                v = vel_shape(b - beat, v)
            # gentle metric accent
            frac = (b - beat) % 1.0
            if abs(frac) < 1e-6:
                v += 4
            song.note(b, d * legato, ch, p, v)
        b += d
    return b


def chord_timeline(chs, semis=0):
    """Flatten [[(sym, beats),...] per bar] -> list of (beat_offset, beats, sym)."""
    out = []
    b = 0.0
    for bar in chs:
        for sym, d in bar:
            out.append((b, d, transpose_sym(sym, semis) if semis else sym))
            b += d
    return out


# ---------------------------------------------------------------- channels
CH_LEAD, CH_DBL, CH_STR, CH_PNO, CH_BASS, CH_HARP, CH_BRASS, CH_CHOIR, CH_TIMP, CH_DRUM, CH_TREM, CH_PIZZ, CH_FLUTE, CH_BELLS, CH_HORN = range(15)

GM = dict(musicbox=10, celesta=8, glock=9, tubular=14, piano=0, epiano=4, strings=48, strings2=49,
          slowstr=49, trem=44, pizz=45, harp=46, timp=47, choir=52, voice=53, trumpet=56,
          trombone=57, horn=60, brass=61, flute=73, piccolo=72, clarinet=71, oboe=68,
          acbass=32, contrabass=43, revcym=119, orchhit=55, vibes=11)

DR = dict(kick=36, snare=38, rim=37, clap=39, chh=42, ohh=46, crash=49, crash2=57, ride=51, splash=55,
          tamb=54, jingle=83, belltree=84, tri_open=81, tri_mute=80, cowbell=56, tom_hi=50, tom_lo=45, tom_mid=47)


def build():
    s = Song()
    # mix: volume (7), pan (10), reverb (91), chorus (93)
    setup = {
        CH_LEAD: (GM['musicbox'], 100, 64, 70, 10),
        CH_DBL: (GM['celesta'], 80, 80, 80, 20),
        CH_STR: (GM['strings'], 92, 54, 90, 30),
        CH_PNO: (GM['piano'], 84, 74, 50, 0),
        CH_BASS: (GM['acbass'], 100, 64, 25, 0),
        CH_HARP: (GM['harp'], 86, 40, 80, 10),
        CH_BRASS: (GM['brass'], 90, 70, 60, 10),
        CH_CHOIR: (GM['choir'], 80, 64, 100, 30),
        CH_TIMP: (GM['timp'], 100, 60, 70, 0),
        CH_DRUM: (0, 96, 64, 40, 0),
        CH_TREM: (GM['trem'], 90, 50, 90, 20),
        CH_PIZZ: (GM['pizz'], 96, 84, 60, 0),
        CH_FLUTE: (GM['flute'], 92, 44, 70, 10),
        CH_BELLS: (GM['tubular'], 80, 70, 100, 0),
        CH_HORN: (GM['horn'], 88, 58, 75, 10),
    }
    for ch, (prog, vol, pan, rev, cho) in setup.items():
        if ch != CH_DRUM:
            s.program(0, ch, prog)
        s.control(0, ch, 7, vol)
        s.control(0, ch, 10, pan)
        s.control(0, ch, 91, rev)
        s.control(0, ch, 93, cho)
        s.control(0, ch, 11, 127)

    sections = []
    beat = 0.0
    s.tempo(0, 120)
    s.timesig(0, 4)

    # ============================================================ A: INTRO (8 bars, music box)
    A0 = beat
    # bell tree sweeps + suspended pad
    s.note(A0, 2, CH_DRUM, DR['belltree'], 70)
    s.note(A0 + 16, 2, CH_DRUM, DR['belltree'], 60)
    s.ramp(A0, A0 + 8, CH_STR, 11, 30, 100)
    s.program(A0, CH_STR, GM['strings2'])
    chords = chord_timeline(JB_CH[:8])
    for off, d, sym in chords:
        for p in close_voicing(sym, n('G4'), 3):
            s.note(A0 + off, d * 0.98, CH_STR, p - 12, 58, human=False)
        s.note(A0 + off, d * 0.98, CH_STR, bass_note(sym, n('G2')), 50, human=False)
    # music box melody (first 8 bars of chorus) + celesta an octave up, softly
    play_seq(s, A0, seq_from(JB, 0, 32), CH_LEAD, 78, octave=1, legato=0.95)
    play_seq(s, A0, seq_from(JB, 0, 32), CH_DBL, 46, octave=1, legato=0.6)
    # harp rolling arpeggios in 8ths
    for off, d, sym in chords:
        tones = voicing(sym, n('G3'), n('D5'))
        k = 0
        t = 0.0
        while t < d - 1e-6:
            idx = [0, 1, 2, 3, 2, 1, 2, 3][k % 8] % len(tones)
            s.note(A0 + off + t, 0.9, CH_HARP, tones[idx], 52 + (6 if k % 4 == 0 else 0))
            t += 0.5
            k += 1
    # soft triangle on bar 5-8 downbeats
    for bar in range(4, 8):
        s.note(A0 + bar * 4, 1, CH_DRUM, DR['tri_open'], 40)
    beat = A0 + 32
    sections.append(('A_intro', A0, beat))

    # ============================================================ B: TRANSITION (2 bars)
    B0 = beat
    for i in range(32):  # sleigh bell 16ths crescendo
        s.note(B0 + i * 0.25, 0.2, CH_DRUM, DR['jingle'], int(35 + 70 * i / 31))
    for i in range(24, 32):  # snare roll last 2 beats
        s.note(B0 + 6 + (i - 24) * 0.25, 0.2, CH_DRUM, DR['snare'], int(50 + 8 * (i - 24)))
    s.program(B0, CH_TREM, GM['trem'])
    for p in [n('D3'), n('A3'), n('C4'), n('F#4')]:
        s.note(B0, 8, CH_TREM, p, 70, human=False)
    s.ramp(B0, B0 + 8, CH_TREM, 11, 40, 120)
    # timpani on D
    for i in range(16):
        s.note(B0 + 4 + i * 0.25, 0.25, CH_TIMP, n('D2'), int(50 + 4 * i), human=False)
    # pickup brass "hey" figure: D-E-F#-G rising on beat 4
    for i, p in enumerate(['D4', 'E4', 'F#4']):
        s.note(B0 + 6.5 + i * 0.5, 0.45, CH_BRASS, n(p), 92)
    beat = B0 + 8
    sections.append(('B_transition', B0, beat))

    # ============================================================ C: JINGLE BELLS (G, 16 bars)
    C0 = beat

    def jingle_section(start, semis, energy=1.0, reprise=False):
        s.program(start, CH_LEAD, GM['trumpet'])
        s.program(start, CH_DBL, GM['glock'])
        s.program(start, CH_STR, GM['strings'])
        s.program(start, CH_BASS, GM['acbass'])
        s.control(start, CH_STR, 11, 110)
        # crash on downbeat
        s.note(start, 2, CH_DRUM, DR['crash'], 100)
        s.note(start, 1, CH_DRUM, DR['kick'], 110)
        chords = chord_timeline(JB_CH, semis)
        # melody: trumpet lead; glock octave up; strings join 2nd half
        play_seq(s, start, JB, CH_LEAD, int(92 * energy), legato=0.85, semis=semis)
        play_seq(s, start, JB, CH_DBL, int(62 * energy), octave=1, legato=0.5, semis=semis)
        play_seq(s, start + 32, seq_from(JB, 32), CH_STR, int(76 * energy), octave=0, legato=0.95, semis=semis)
        if reprise:
            play_seq(s, start, seq_from(JB, 0, 32), CH_FLUTE, 70, octave=1, legato=0.8, semis=semis)
            s.program(start, CH_CHOIR, GM['choir'])
            play_seq(s, start + 32, seq_from(JB, 32), CH_CHOIR, 62, octave=0, legato=0.98, semis=semis)
        # piano oom-pah + bass walking (root / fifth)
        for off, d, sym in chords:
            t = 0.0
            while t < d - 1e-6:
                b = start + off + t
                if (off + t) % 2 < 1e-6:
                    bp = bass_note(sym, n('E2')) if ((off + t) % 4) < 1e-6 else fifth_note(sym, n('E2'))
                    s.note(b, 0.9, CH_BASS, bp, 96)
                    s.note(b, 0.45, CH_PNO, bass_note(sym, n('E3')), 70)
                else:
                    for p in close_voicing(sym, n('E4'), 3):
                        s.note(b, 0.4, CH_PNO, p, 64)
                    if (off + t) % 4 == 3:  # walking passing note into the next bar
                        s.note(b + 0.5, 0.45, CH_BASS, bass_note(sym, n('E2')) + 2, 78)
                t += 1.0
        # brass/horn pads
        for off, d, sym in chords:
            for p in close_voicing(sym, n('D4'), 3):
                s.note(start + off, d * 0.95, CH_HORN, p - 12, int(52 * energy))
        # drums: kick 1&3, snare 2&4, sleigh bells 8ths (accent on beats), closed hats
        nbars = 16
        for bar in range(nbars):
            b0 = start + bar * 4
            for bt in range(4):
                if bt in (0, 2):
                    s.note(b0 + bt, 0.5, CH_DRUM, DR['kick'], 96)
                else:
                    s.note(b0 + bt, 0.5, CH_DRUM, DR['snare'], int(64 * energy))
                    if reprise:
                        s.note(b0 + bt, 0.5, CH_DRUM, DR['clap'], 58)
                for e8 in (0, 0.5):
                    s.note(b0 + bt + e8, 0.4, CH_DRUM, DR['jingle'], 88 if e8 == 0 else 62)
                    s.note(b0 + bt + e8, 0.3, CH_DRUM, DR['chh'], 46 if e8 == 0 else 34)
            if bar % 4 == 3:  # fill at the end of each 4-bar phrase
                for k, nt in enumerate([DR['snare'], DR['snare'], DR['tom_hi'], DR['tom_mid']]):
                    s.note(b0 + 3 + k * 0.25, 0.25, CH_DRUM, nt, 70 + 6 * k)
            if bar in (4, 8, 12):
                s.note(b0, 1.5, CH_DRUM, DR['crash'], 84)
        # "hey!" brass stab on bar 8 beat 3 (with the melody D5)
        hey = start + 7 * 4 + 2
        for p in close_voicing(transpose_sym('D7', semis), n('A4'), 4):
            s.note(hey, 0.5, CH_BRASS, p, 104)
        s.note(hey, 1, CH_DRUM, DR['crash2'], 96)
        # ending: bar 16 brass chord
        end = start + 15 * 4
        for p in close_voicing(transpose_sym('G', semis), n('B4'), 4):
            s.note(end, 3.5, CH_BRASS, p, 96)
        return start + 64

    beat = jingle_section(C0, 0)
    sections.append(('C_jingle', C0, beat))

    # ============================================================ D: DECK THE HALLS (C major, 16 bars + 4-bar tag)
    D0 = beat
    semis = 5  # G -> C
    # the last phrase ("Troll the ancient Yuletide carol...") is repeated as a 4-bar tag, giving the
    # hall / speeches part of the video 8 more seconds
    dh = DH + seq_from(DH, 48, 64)
    dh_ch = DH_CH + DH_CH[12:16]
    d_bars = len(dh_ch)
    s.program(D0, CH_LEAD, GM['flute'])
    s.program(D0, CH_DBL, GM['celesta'])
    s.program(D0, CH_STR, GM['strings'])
    s.program(D0, CH_HARP, GM['harp'])
    s.note(D0, 2, CH_DRUM, DR['belltree'], 72)
    s.note(D0, 1.5, CH_DRUM, DR['crash'], 70)
    chords = chord_timeline(dh_ch, semis)
    play_seq(s, D0, dh, CH_LEAD, 86, legato=0.88, semis=semis)            # flute, bright register
    play_seq(s, D0, dh, CH_DBL, 46, octave=1, legato=0.5, semis=semis)
    # second half: strings take the melody an octave lower, flute stays
    play_seq(s, D0 + 32, seq_from(dh, 32), CH_STR, 72, legato=0.95, semis=semis - 12)
    # soft cymbal + bell tree marking the start of the tag
    s.note(D0 + 64, 1.5, CH_DRUM, DR['crash'], 62)
    s.note(D0 + 64, 2, CH_DRUM, DR['belltree'], 60)
    # pizzicato bass + offbeat pizz chords, harp arps
    for off, d, sym in chords:
        t = 0.0
        while t < d - 1e-6:
            b = D0 + off + t
            pos = (off + t) % 4
            if pos in (0, 2):
                s.note(b, 0.5, CH_PIZZ, bass_note(sym, n('C3')), 92)
                s.note(b, 0.8, CH_BASS, bass_note(sym, n('E2')), 80)
            else:
                for p in close_voicing(sym, n('E4'), 3):
                    s.note(b, 0.3, CH_PIZZ, p, 66)
            t += 1.0
        tones = voicing(sym, n('C4'), n('G5'))
        t = 0.0
        k = 0
        while t < d - 1e-6:
            s.note(D0 + off + t, 0.5, CH_HARP, tones[[0, 2, 1, 3][k % 4] % len(tones)], 50)
            t += 0.5
            k += 1
    # light percussion: sleigh bells on beats, triangle on 2 & 4, soft kick
    for bar in range(d_bars):
        b0 = D0 + bar * 4
        for bt in range(4):
            s.note(b0 + bt, 0.4, CH_DRUM, DR['jingle'], 64 if bt % 2 == 0 else 50)
            if bt in (1, 3):
                s.note(b0 + bt, 0.5, CH_DRUM, DR['tri_mute'], 40)
            if bt == 0 and bar >= 8:
                s.note(b0 + bt, 0.5, CH_DRUM, DR['kick'], 70)
    # horn countermelody from the second verse on (sustained chord tones)
    for off, d, sym in chords:
        if off >= 32 - 1e-6:
            for p in close_voicing(sym, n('G3'), 2):
                s.note(D0 + off, d * 0.95, CH_HORN, p, 56)
    beat = D0 + 4 * d_bars
    sections.append(('D_deck', D0, beat))

    # ============================================================ E: BUILD (4 bars on A7)
    E0 = beat
    s.program(E0, CH_TREM, GM['trem'])
    rise = ['A2', 'E3', 'A3', 'C#4', 'E4', 'G4', 'A4']
    for i, p in enumerate(rise):
        s.note(E0 + i * 2, 16 - i * 2, CH_TREM, n(p), 60 + i * 6, human=False)
    s.ramp(E0, E0 + 16, CH_TREM, 11, 50, 127)
    for i in range(64):  # timpani roll crescendo on A
        s.note(E0 + i * 0.25, 0.25, CH_TIMP, n('A2'), int(36 + i * 1.2), human=False)
    for i in range(32):  # snare roll in the last 2 bars
        s.note(E0 + 8 + i * 0.25, 0.2, CH_DRUM, DR['snare'], int(30 + i * 2.6))
    s.program(E0 + 12, CH_BELLS, GM['revcym'])
    s.note(E0 + 12, 4, CH_BELLS, n('C5'), 100, human=False)
    s.note(E0 + 14, 2, CH_DRUM, DR['belltree'], 90)
    # rising choir
    for i, p in enumerate(['E4', 'G4', 'A4', 'C#5']):
        s.note(E0 + i * 4, 4, CH_CHOIR, n(p), 50 + i * 10)
    beat = E0 + 16
    sections.append(('E_build', E0, beat))

    # ============================================================ F: JOY TO THE WORLD (D, 108 bpm)
    F0 = beat
    s.tempo(F0, 108)
    s.program(F0, CH_BELLS, GM['tubular'])
    s.program(F0, CH_LEAD, GM['brass'])
    s.program(F0, CH_DBL, GM['glock'])
    s.program(F0, CH_STR, GM['strings'])
    s.program(F0, CH_CHOIR, GM['choir'])
    s.control(F0, CH_STR, 11, 127)
    s.control(F0, CH_TREM, 11, 0)
    # big hit bar: D major tutti + cymbal + timpani + bells
    s.note(F0, 4, CH_DRUM, DR['crash'], 120)
    s.note(F0, 4, CH_DRUM, DR['crash2'], 110)
    s.note(F0, 1, CH_DRUM, DR['kick'], 120)
    for p in [n('D2'), n('A2'), n('D3')]:
        s.note(F0, 3.8, CH_BASS, p, 100, human=False)
    for p in close_voicing('D', n('F#4'), 4):
        s.note(F0, 3.8, CH_BRASS, p, 110)
        s.note(F0, 3.8, CH_STR, p + 12, 90)
        s.note(F0, 3.8, CH_CHOIR, p, 80)
    for i, p in enumerate(['D5', 'A4', 'F#4', 'D4']):
        s.note(F0 + i * 0.5, 2.5, CH_BELLS, n(p) + 12, 96 - i * 6)
    for i in range(8):
        s.note(F0 + i * 0.25, 0.25, CH_TIMP, n('D2'), 110 - i * 6, human=False)
    # glissando sparkle on glock
    for i, p in enumerate(range(n('D5'), n('D7') + 1, 2)):
        s.note(F0 + 1 + i * 0.08, 0.3, CH_DBL, p, 60)
    M0 = F0 + 4
    # melody: brass section + strings octave up + choir; glock sparkle
    play_seq(s, M0, JW, CH_LEAD, 104, legato=0.92)
    play_seq(s, M0, JW, CH_STR, 84, octave=1, legato=0.97)
    play_seq(s, M0, JW, CH_CHOIR, 70, octave=0, legato=0.98)
    play_seq(s, M0, JW, CH_DBL, 48, octave=1, legato=0.4)
    chords = chord_timeline(JW_CH)
    for off, d, sym in chords:
        b = M0 + off
        bn = bass_note(sym, n('D2'))
        s.note(b, d * 0.95, CH_BASS, bn, 100)
        if bn - 12 >= n('E1'):
            s.note(b, d * 0.95, CH_BASS, bn - 12, 70)
        for p in close_voicing(sym, n('A3'), 4):
            s.note(b, d * 0.96, CH_HORN, p, 70)
        # timpani on chord roots at phrase points
        if off % 4 == 0:
            s.note(b, 0.5, CH_TIMP, bass_note(sym, n('D2')), 92, human=False)
        # harp arpeggio up
        tones = voicing(sym, n('D3'), n('A5'))
        nsteps = int(d / 0.25)
        for k in range(nsteps):
            s.note(b + k * 0.25, 0.6, CH_HARP, tones[(k * 2) % len(tones)], 54)
    for bar in range(10):
        b0 = M0 + bar * 4
        s.note(b0, 1, CH_DRUM, DR['kick'], 100)
        s.note(b0 + 2, 1, CH_DRUM, DR['kick'], 86)
        s.note(b0 + 1, 0.5, CH_DRUM, DR['snare'], 60)
        s.note(b0 + 3, 0.5, CH_DRUM, DR['snare'], 66)
        for e8 in range(8):
            s.note(b0 + e8 * 0.5, 0.4, CH_DRUM, DR['jingle'], 70 if e8 % 2 == 0 else 50)
        if bar in (0, 4, 8):
            s.note(b0, 2, CH_DRUM, DR['crash'], 92)
    # tubular bells on the final chord
    endb = M0 + 36
    for i, p in enumerate(['D5', 'A4', 'F#4', 'D4']):
        s.note(endb + i * 0.25, 3.5, CH_BELLS, n(p), 90)
    s.note(endb, 3.5, CH_DRUM, DR['crash'], 100)
    s.note(endb, 3.0, CH_TIMP, n('D2'), 100, human=False)
    for k, nt in enumerate([DR['snare'], DR['snare'], DR['tom_hi'], DR['tom_mid'], DR['tom_lo'], DR['snare'], DR['snare'], DR['snare']]):
        s.note(M0 + 38 + k * 0.25, 0.25, CH_DRUM, nt, 70 + 5 * k)
    beat = M0 + 40
    sections.append(('F_joy', F0, beat))

    # ============================================================ G: JINGLE BELLS REPRISE (A major)
    G0 = beat
    s.tempo(G0, 120)
    # short pickup inside the last joy bar is not needed; launch with a fill on the downbeat
    beat = jingle_section(G0, 2, energy=1.1, reprise=True)
    sections.append(('G_jingle2', G0, beat))

    # ============================================================ H: WE WISH YOU (A, 3/4)
    H0 = beat
    # pickup on the last beat of the previous bar
    s.note(H0 - 1, 0.9, CH_BRASS, n('E4'), 96)
    s.note(H0 - 1, 0.9, CH_STR, n('E5'), 80)
    s.timesig(H0, 3)
    s.program(H0, CH_LEAD, GM['brass'])
    s.program(H0, CH_DBL, GM['glock'])
    s.program(H0, CH_CHOIR, GM['choir'])
    s.note(H0, 3, CH_DRUM, DR['crash'], 110)
    play_seq(s, H0, WW, CH_LEAD, 104, legato=0.9)
    play_seq(s, H0, WW, CH_STR, 86, octave=1, legato=0.95)
    play_seq(s, H0, WW, CH_CHOIR, 74, legato=0.98)
    play_seq(s, H0, WW, CH_DBL, 56, octave=1, legato=0.4)
    play_seq(s, H0, WW, CH_FLUTE, 64, octave=1, legato=0.85)
    chords = chord_timeline(WW_CH)
    for off, d, sym in chords:
        t = 0.0
        while t < d - 1e-6:
            b = H0 + off + t
            pos = (off + t) % 3
            if pos < 1e-6:
                s.note(b, 0.9, CH_BASS, bass_note(sym, n('E2')), 100)
                s.note(b, 0.5, CH_DRUM, DR['kick'], 100)
                s.note(b, 0.5, CH_TIMP, bass_note(sym, n('E2')), 80, human=False)
            else:
                for p in close_voicing(sym, n('E4'), 3):
                    s.note(b, 0.45, CH_PNO, p, 70)
                    s.note(b, 0.45, CH_PIZZ, p, 60)
                s.note(b, 0.4, CH_DRUM, DR['snare'] if pos > 1.5 else DR['chh'], 56)
            s.note(b, 0.4, CH_DRUM, DR['jingle'], 84 if pos < 1e-6 else 60)
            s.note(b + 0.5, 0.3, CH_DRUM, DR['jingle'], 50)
            t += 1.0
        for p in close_voicing(sym, n('C#4'), 3):
            s.note(H0 + off, d * 0.95, CH_HORN, p - 12, 74)
    s.note(H0 + 12, 2, CH_DRUM, DR['crash'], 90)
    # final bar ("year!") extended into a big ending chord with timpani roll + bells
    END0 = H0 + 21
    s.timesig(END0, 4)
    s.note(END0, 2, CH_DRUM, DR['crash'], 120)
    s.note(END0, 2, CH_DRUM, DR['crash2'], 110)
    for i in range(24):
        s.note(END0 + i * 0.25, 0.25, CH_TIMP, n('A2'), int(70 + i * 1.5), human=False)
    for p in [n('A1'), n('A2')]:
        s.note(END0, 7.5, CH_BASS, p, 100, human=False)
    for p in close_voicing('A', n('C#5'), 4):
        s.note(END0, 7.5, CH_BRASS, p, 100)
        s.note(END0, 7.5, CH_STR, p + 12, 86)
        s.note(END0, 7.5, CH_CHOIR, p, 80)
        s.note(END0, 7.5, CH_HORN, p - 12, 70)
    s.note(END0 + 6, 2, CH_DRUM, DR['crash'], 110)
    s.note(END0 + 6, 1, CH_TIMP, n('A2'), 120, human=False)
    for i, p in enumerate(['A5', 'E5', 'C#5', 'A4']):
        s.note(END0 + 6 + i * 0.2, 4, CH_BELLS, n(p), 92 - i * 5)
    s.ramp(END0 + 6, END0 + 8, CH_STR, 11, 127, 60)
    sections.append(('H_wewish', H0, END0 + 8))
    # ============================================================ I: CODA (music box, 3 bars)
    I0 = END0 + 8
    s.program(I0 - 0.5, CH_LEAD, GM['musicbox'])
    s.program(I0 - 0.5, CH_DBL, GM['celesta'])
    s.control(I0, CH_LEAD, 11, 127)
    coda = [('C#5', 0.5), ('C#5', 0.5), ('C#5', 1), ('C#5', 0.5), ('C#5', 0.5), ('C#5', 1),
            ('C#5', 0.5), ('E5', 0.5), ('A4', 0.75), ('B4', 0.25), ('C#5', 3)]
    play_seq(s, I0, coda, CH_LEAD, 72, octave=1, legato=0.95)
    play_seq(s, I0, coda, CH_DBL, 40, octave=2, legato=0.5)
    for p in close_voicing('A', n('C#4'), 3):
        s.note(I0, 8, CH_STR, p, 40)
    s.note(I0 + 8, 3, CH_DRUM, DR['belltree'], 64)
    s.note(I0 + 8.5, 3, CH_DRUM, DR['tri_open'], 50)
    sections.append(('I_coda', I0, I0 + 12))
    return s, sections


def beats_to_seconds(song, beat):
    t = int(round(beat * TPB))
    tempos = sorted(song.tempos)
    sec = 0.0
    last_t, bpm = 0, 120
    for tt, b in tempos:
        if tt >= t:
            break
        sec += (tt - last_t) / TPB * 60.0 / bpm
        last_t, bpm = tt, b
    sec += (t - last_t) / TPB * 60.0 / bpm
    return sec


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    song, sections = build()
    mid = os.path.join(out, 'medley.mid')
    song.save(mid)
    info = {'sections': [], 'beats': []}
    for name, b0, b1 in sections:
        info['sections'].append({'name': name, 'start': round(beats_to_seconds(song, b0), 4),
                                 'end': round(beats_to_seconds(song, b1), 4), 'beat0': b0, 'beat1': b1})
    last = sections[-1][2]
    b = 0.0
    while b <= last + 1e-6:
        info['beats'].append(round(beats_to_seconds(song, b), 4))
        b += 1.0
    with open(os.path.join(out, 'sections.json'), 'w') as f:
        json.dump(info, f, indent=1)
    total = info['sections'][-1]['end'] + 3.0
    stems = render_stems(song, out)
    mix_stems(stems, os.path.join(out, 'medley_mix.wav'), total)
    for sct in info['sections']:
        print(f"{sct['name']:14s} {sct['start']:7.2f} -> {sct['end']:7.2f}")


BELL_NOTES = {DR['jingle'], DR['tamb'], DR['tri_open'], DR['tri_mute'], DR['belltree']}
STEMS = {
    # name: (filter, gain_db, highpass_hz)
    'lead':    (lambda ch, p: ch in (CH_LEAD, CH_DBL, CH_FLUTE), 0.0, 150),
    'strings': (lambda ch, p: ch in (CH_STR, CH_TREM, CH_PIZZ, CH_CHOIR), -1.0, 90),
    'keys':    (lambda ch, p: ch in (CH_PNO, CH_HARP, CH_BELLS), 0.0, 120),
    'brass':   (lambda ch, p: ch in (CH_BRASS, CH_HORN), -3.5, 100),
    'bass':    (lambda ch, p: ch in (CH_BASS, CH_TIMP), -1.5, 30),
    'drums':   (lambda ch, p: ch == CH_DRUM and p not in BELL_NOTES, -1.0, 35),
    'bells':   (lambda ch, p: ch == CH_DRUM and p in BELL_NOTES, -5.0, 2500),
}


def render_stems(song, out):
    sf2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
    paths = {}
    for name, (flt, _, _) in STEMS.items():
        mid = os.path.join(out, f'stem_{name}.mid')
        wav = os.path.join(out, f'stem_{name}.wav')
        song.save(mid, keep=flt)
        subprocess.run(['fluidsynth', '-ni', '-q', '-r', '48000', '-g', '0.5',
                        '-o', 'synth.reverb.room-size=0.72', '-o', 'synth.reverb.damp=0.35',
                        '-o', 'synth.reverb.width=0.9', '-o', 'synth.reverb.level=0.75',
                        '-o', 'synth.chorus.level=1.2',
                        '-F', wav, sf2, mid], check=True)
        paths[name] = wav
    return paths


def _read_wav(path):
    import numpy as np
    import wave
    with wave.open(path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, w.getnchannels())
    return sr, x.astype(np.float32) / 32768.0


def _highpass(x, sr, fc):
    import numpy as np
    # 2nd-order Butterworth high-pass (bilinear), applied twice -> 24 dB/oct
    w0 = np.tan(np.pi * fc / sr)
    k = 1 / (1 + np.sqrt(2) * w0 + w0 * w0)
    b = np.array([k, -2 * k, k])
    a = np.array([1, 2 * (w0 * w0 - 1) * k, (1 - np.sqrt(2) * w0 + w0 * w0) * k])
    y = x.copy()
    for _ in range(2):
        out = np.zeros_like(y)
        x1 = x2 = y1 = y2 = np.zeros(y.shape[1], dtype=np.float64)
        yy = y.astype(np.float64)
        o = np.zeros_like(yy)
        for i in range(len(yy)):
            xi = yy[i]
            yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
            x2, x1 = x1, xi
            y2, y1 = y1, yi
            o[i] = yi
        y = o.astype(np.float32)
    return y


def _highpass_fast(x, sr, fc):
    """Zero-phase FFT high-pass with a smooth (cosine) transition; fine for offline mixing."""
    import numpy as np
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, nfft, axis=0)
    f = np.fft.rfftfreq(nfft, 1 / sr)
    lo, hi = fc * 0.6, fc
    g = np.clip((f - lo) / (hi - lo), 0, 1)
    g = 0.5 - 0.5 * np.cos(np.pi * g)
    X *= g[:, None]
    return np.fft.irfft(X, nfft, axis=0)[:n].astype(np.float32)


def mix_stems(paths, out_wav, total_sec):
    import numpy as np
    import wave
    mix = None
    sr = 48000
    report = []
    for name, wav in paths.items():
        sr, x = _read_wav(wav)
        _, gain_db, hp = STEMS[name]
        x = _highpass_fast(x, sr, hp)
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x *= 10 ** (gain_db / 20)
        report.append(f'{name}: raw rms {20*np.log10(rms):.1f} dBFS, gain {gain_db:+.1f}')
        if mix is None:
            mix = np.zeros((int(total_sec * sr), 2), dtype=np.float32)
        m = min(len(mix), len(x))
        mix[:m] += x[:m]
    # gentle bus compression (RMS envelope, 2:1 above -18 dBFS), then soft clip guard
    env = np.sqrt(np.convolve((mix ** 2).mean(1), np.ones(int(0.05 * sr)) / int(0.05 * sr), mode='same') + 1e-12)
    lvl = 20 * np.log10(env)
    thr, ratio = -18.0, 2.0
    gr = np.where(lvl > thr, (lvl - thr) * (1 - 1 / ratio), 0.0)
    # smooth gain reduction (attack/release ~ 80 ms)
    k = int(0.08 * sr)
    gr = np.convolve(gr, np.ones(k) / k, mode='same')
    mix *= (10 ** (-gr / 20))[:, None].astype(np.float32)
    # fade the tail
    fade = int(2.5 * sr)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = float(np.max(np.abs(mix)) + 1e-9)
    mix *= 0.89 / peak
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print('\n'.join(report))


if __name__ == '__main__':
    main()
