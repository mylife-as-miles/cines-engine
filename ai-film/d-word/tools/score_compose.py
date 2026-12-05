#!/usr/bin/env python3
"""THE D-WORD score, Acts IV-VI and the end credits: two cues written as note lists for TWELVE's sampler.

    python tools/score_compose.py            -> audio/score/cueA_events.json, cueB_events.json
    python ../twelve/tools/score_render.py audio/score/cueA_events.json <wav>   (bank: ../twelve/audio/score/bank)

The theme is the intro song's vocal hook (C minor; transcribed roughly from the Lyria take by a salience pitch
track of its centre channel, then by ear-proxy against its chords), slowed to 64 BPM and played tender:
  A  "Ron's on the phone, / Chaz is laughing on his own"   Ab Bb F Eb | G C D Eb D C
  B  "Stan's the boss with a heart of stone"               C Eb D Bb | B Ab G
  C  "Nine to five forever, that's how eternity goes"      Bb D Eb F | C Eb G
Free and local: Salamander grand piano, VSCO-2-CE cello section, VSO2 contrabass (see TWELVE's bank CREDITS.md).
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'audio', 'score')
TAKE = 30.041667
BPM = 64.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT

N = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)


def m(name):
    """'Ab4' -> 68"""
    p, o = name[:-1], int(name[-1])
    return 12 * (o + 1) + N[p]


# the theme, (beat, beats, note) within its two bars
A1 = [(0, 1, 'Ab4'), (1, 1, 'Bb4'), (2, 2, 'F5'), (4, 3.5, 'Eb5')]
A2 = [(0, 1, 'G4'), (1, .5, 'C5'), (1.5, .5, 'D5'), (2, 1, 'Eb5'), (3, 1, 'D5'), (4, 3, 'C5')]
B = [(0, 1, 'C5'), (1, 1, 'Eb5'), (2, 1, 'D5'), (3, 1, 'Bb4'), (4, 1, 'B4'), (5, 1, 'Ab4'), (6, 2, 'G4')]
C = [(0, 1, 'Bb4'), (1, 1, 'D5'), (2, 1, 'Eb5'), (3, 1, 'F5'), (4, 1, 'C5'), (5, 1, 'Eb5'), (6, 3, 'G5')]

CH = {   # left-hand voicings, low to high
    'Abmaj7': ['Ab2', 'Eb3', 'G3', 'C4'],
    'Abmaj9': ['Ab2', 'Eb3', 'G3', 'Bb3'],
    'Fm9': ['F2', 'C3', 'Eb3', 'G3', 'Ab3'],
    'Cm9': ['C3', 'G3', 'Bb3', 'D4'],
    'Cmadd9': ['C3', 'G3', 'D4'],
    'Cm7': ['C3', 'G3', 'Bb3', 'Eb4'],
    'Abadd9': ['Ab2', 'Eb3', 'Bb3'],
    'Gsus': ['G2', 'D3', 'C4'],
    'G7b9': ['G2', 'F3', 'Ab3', 'B3'],
    'Bb7sus': ['Bb2', 'F3', 'Ab3', 'Eb4'],
    'Bb': ['Bb2', 'F3', 'D4'],
    'Ebmaj7': ['Eb3', 'Bb3', 'D4', 'G4'],
    'Ebmaj9': ['Eb2', 'Bb2', 'D4', 'F4', 'G4'],
    'unres': ['Ab2', 'Eb3', 'G3', 'Bb3', 'D4'],        # Abmaj9 with no root under the tune: the held, open end
}


class Cue:
    def __init__(self, seed):
        self.ev = []
        self.rng = np.random.default_rng(seed)

    def note(self, t, dur, inst, midi, vel, **kw):
        j = 0.0 if inst != 'piano' else float(self.rng.normal(0, 0.008))
        v = float(np.clip(vel + self.rng.normal(0, 0.02), 0.05, 1.0))
        e = dict(t=round(max(0.0, t + j), 4), dur=round(dur, 4), inst=inst, midi=midi if isinstance(midi, int) else m(midi),
                 vel=round(v, 3))
        e.update(kw)
        self.ev.append(e)

    def phrase(self, t0, ph, vel, beat=BEAT, octave=0, inst='piano', legato=1.15, **kw):
        for b, d, n in ph:
            mm = m(n) + 12 * octave
            # the tune leans: the long notes a touch softer than the moving ones, the top note a touch louder
            vv = vel * (1.08 if mm == max(m(x[2]) for x in ph) + 12 * octave else 1.0) * (0.92 if d >= 3 else 1.0)
            self.note(t0 + b * beat, d * beat * legato, inst, mm, vv, **kw)

    def chord(self, t0, name, vel, dur, roll=0.045, inst='piano', notes=None, **kw):
        for i, n in enumerate(notes or CH[name]):
            self.note(t0 + i * roll, dur, inst, m(n), vel * (1.0 if i == 0 else 0.85), **kw)

    def string(self, t0, dur, n, vel, attack=2.0, release=2.5, pan=0.0, **kw):
        self.note(t0, dur, 'cello', m(n), vel, attack=attack, release=release, pan=pan, **kw)


def cue_a():
    """K08 + 26.0 s to the end of K12: 4.04 + 4 x 30.04 = 124.21 s."""
    L = (TAKE - 26.0) + 4 * TAKE
    c = Cue(9)
    T = lambda bar, beat=0.0: bar * BAR + beat * BEAT + 0.6      # noqa: E731
    pv = 0.30          # the piano's tune, soft
    lh = 0.20          # its left hand, softer
    # under the end of take 8: two quiet notes from nothing
    c.chord(T(0), None, lh * 0.9, 7.0, roll=0.25, notes=['C3', 'G3'])
    c.note(T(0, 2.5), 3.0, 'piano', 'D4', 0.14)
    c.chord(T(1), None, lh, 7.0, roll=0.3, notes=['Ab2', 'Eb3'])
    # take 9 (from bar 1.1): the tune, alone
    c.phrase(T(2), A1, pv); c.chord(T(2), 'Abmaj7', lh, 3.6); c.chord(T(3), 'Fm9', lh, 3.6)
    c.chord(T(4), 'Cmadd9', lh * 0.9, 3.6)
    c.phrase(T(5), A2, pv); c.chord(T(5), 'Cm7', lh, 3.6); c.chord(T(6), 'Abadd9', lh, 3.6)
    c.chord(T(7), 'Gsus', lh, 7.0, roll=0.08, release=1.5)
    c.note(T(8, 2), 2.5, 'piano', 'D5', 0.16)
    # take 10 (from bar 9.1): the phone; B, with more room
    c.chord(T(9), 'Fm9', lh * 0.9, 3.6, roll=0.07)
    c.phrase(T(10), B, pv); c.chord(T(10), 'Cm7', lh, 3.6); c.chord(T(11), 'G7b9', lh, 3.6)
    c.chord(T(12), 'Abmaj7', lh * 0.9, 3.6)
    c.note(T(13), 2 * BEAT, 'piano', 'Eb5', pv * 0.8); c.note(T(13, 2), 2 * BEAT, 'piano', 'D5', pv * 0.75)
    c.chord(T(13), 'Fm9', lh * 0.9, 3.6)
    c.phrase(T(14), B[:5] + [(6, 2, 'Ab4')], pv * 0.9); c.chord(T(14), 'Cm7', lh, 3.6)
    c.chord(T(15), 'Gsus', lh, 3.6)
    c.chord(T(16), 'Abmaj9', lh * 0.85, 4.0, roll=0.09)
    # take 11 (from bar 17.1): comfortable busywork; the strings join, softly, and the left hand moves a little
    sv = 0.30
    c.phrase(T(17), A1, pv); c.phrase(T(19), A2, pv); c.phrase(T(21), C, pv * 1.05)
    c.note(T(23, 2), 2 * BEAT, 'piano', 'F5', pv * 0.8); c.note(T(24), 2 * BEAT, 'piano', 'Eb5', pv * 0.75)
    c.note(T(24, 2), 3 * BEAT, 'piano', 'D5', pv * 0.7)
    prog = ['Abmaj7', 'Fm9', 'Cm7', 'Abadd9', 'Bb7sus', 'Ebmaj7', 'Abmaj7', 'Gsus']
    for i, name in enumerate(prog):
        notes = CH[name]
        for k in range(4):           # a gentle broken chord, one note a beat
            n = notes[[0, 2, 1, 3 if len(notes) > 3 else 2][k]]
            c.note(T(17 + i, k), BEAT * 1.6, 'piano', n, lh * (1.0 if k == 0 else 0.8))
    bass = [('Ab2', 2), ('C3', 1), ('Ab2', 1), ('Bb2', 1), ('Eb3', 1), ('Ab2', 1), ('G2', 1)]
    upper = [('Eb4', 2), ('G4', 1), ('Ab4', 1), ('F4', 1), ('G4', 1), ('Eb4', 1), ('D4', 1.5)]
    b0 = 17
    for (n, d) in bass:
        c.string(T(b0) + 0.2, d * BAR, n, sv * 0.9, attack=2.5 if b0 == 17 else 1.2, release=2.0, pan=-0.25)
        b0 += d
    b0 = 17
    for (n, d) in upper:
        c.string(T(b0) + (1.5 if b0 == 17 else 0.3), d * BAR, n, sv * 0.85, attack=3.0 if b0 == 17 else 1.4,
                 release=3.5 if d == 1.5 else 1.8, pan=0.25)
        b0 += d
    # take 12 (from bar 25.1): the drawer, the badge; thinning to almost nothing
    c.chord(T(25), 'Fm9', lh * 0.8, 3.6, roll=0.08)
    c.note(T(25, 2), 2.5, 'piano', 'Eb5', 0.16)
    c.note(T(26, 3), 2.5, 'piano', 'C5', 0.14)
    c.chord(T(27), None, lh * 0.8, 9.5, roll=0.2, notes=['Ab2', 'Eb3'], release=2.5)
    c.note(T(28), 1.2, 'piano', 'Ab4', 0.15); c.note(T(28, 1), 5.5, 'piano', 'Bb4', 0.14, release=2.0)   # the tune's first two notes
    c.string(T(27) + 0.5, 2 * BAR, 'Ab2', 0.15, attack=4.0, release=3.0, pan=-0.2)   # a thread under the drawer
    # the held, unresolved chord, to the alarm
    t_end = T(30)
    c.chord(t_end, 'unres', 0.17, L - t_end + 1.0, roll=0.11)
    c.string(t_end + 0.5, L - t_end + 1.0, 'Ab2', 0.17, attack=4.0, release=1.0, pan=-0.2)
    c.string(t_end + 1.5, L - t_end + 1.0, 'Bb3', 0.15, attack=5.0, release=1.0, pan=0.2)
    auto = [{'inst': 'ALL', 'points': [[0, -32], [2.0, -20], [5.0, -9], [11.0, 0], [94.0, 0], [100.0, -3]]}]
    return dict(sr=48000, length_s=round(L, 3), seed=9, events=c.ev, automation=auto,
                reverb={'default': 'church'})


def cue_b():
    """K14 + 19.0 s: the theme under the hold, the black, the title, the credits. About 86 s."""
    c = Cue(14)
    T = lambda bar, beat=0.0: 1.0 + bar * BAR + beat * BEAT      # noqa: E731
    pv, lh = 0.30, 0.20
    # under "I don't know." (K14 20-21 s = cue 1-2): one low, quiet open fifth, then the tune after the line
    c.chord(T(0), None, lh * 0.8, 7.0, roll=0.3, notes=['C3', 'G3'])
    c.note(T(0, 2), BEAT * 1.15, 'piano', 'Ab4', pv * 0.85); c.note(T(0, 3), BEAT * 1.15, 'piano', 'Bb4', pv * 0.9)
    c.note(T(1), 2 * BEAT * 1.1, 'piano', 'F5', pv); c.note(T(1, 2), 2 * BEAT * 1.2, 'piano', 'Eb5', pv * 0.9)
    c.chord(T(1), 'Abmaj7', lh, 3.6)
    c.phrase(T(2), A2[:5], pv); c.chord(T(2), 'Cmadd9', lh, 3.6)
    # the black and the title: the C held over Ab major 9
    c.note(T(3), 4 * BEAT * 1.2, 'piano', 'C5', pv * 0.85); c.chord(T(3), 'Abmaj9', lh * 1.1, 4.5, roll=0.07)
    # the credits (from cue 15.04): warmer, fuller; strings under the piano, then the strings take the tune
    pv2, lh2, sv = 0.38, 0.26, 0.36
    c.phrase(T(4), A1, pv2); c.phrase(T(6), A2, pv2); c.phrase(T(8), B, pv2); c.phrase(T(10), C, pv2 * 1.05)
    prog = ['Abmaj7', 'Fm9', 'Cm7', 'Abadd9', 'Cm9', 'G7b9', 'Bb7sus', 'Ebmaj9',
            'Abmaj7', 'Fm9', 'Cm7', 'Abadd9']
    for i, name in enumerate(prog):
        c.chord(T(4 + i), name, lh2, BAR * 1.05, roll=0.05)
    bass = ['Ab2', 'F2', 'C3', 'Ab2', 'C3', 'G2', 'Bb2', 'Eb2', 'Ab2', 'F2', 'C3', 'Ab2']
    for i, n in enumerate(bass):
        c.string(T(4 + i) + 0.1, BAR, n, sv * 0.85, attack=2.5 if i == 0 else 1.0, release=1.5, pan=-0.3)
        c.note(T(4 + i) + 0.1, BAR, 'contrabass', m(n) - 12, sv * 0.75, attack=3.0 if i == 0 else 1.0,
               release=1.5, pan=-0.1)
    upper = ['Eb4', 'Eb4', 'G4', 'Ab4', 'G4', 'F4', 'F4', 'G4']
    for i, n in enumerate(upper):
        c.string(T(4 + i) + 0.3, BAR, n, sv * 0.8, attack=3.0 if i == 0 else 1.2, release=1.5, pan=0.3)
    # bars 12-15: the cellos sing the tune (an octave down), the piano answers above
    c.phrase(T(12), A1, 0.42, octave=-1, inst='cello', legato=1.0, attack=0.35, release=0.8, pan=0.2)
    c.phrase(T(14), A2, 0.42, octave=-1, inst='cello', legato=1.0, attack=0.3, release=1.2, pan=0.2)
    c.note(T(13, 2), BEAT * 2, 'piano', 'G5', pv2 * 0.7); c.note(T(13, 3), BEAT * 1.5, 'piano', 'F5', pv2 * 0.65)
    c.note(T(15, 1), BEAT * 3, 'piano', 'G5', pv2 * 0.7)
    # bar 16: the turn: Bb sus, held, then the band's swing comes back in on the piano
    c.chord(T(16), 'Bb7sus', lh2 * 1.1, BAR * 0.95, roll=0.06)
    c.note(T(16), BAR, 'piano', 'F5', pv2 * 0.8)
    c.string(T(16), BAR * 0.9, 'Bb2', sv * 0.8, attack=0.8, release=1.0, pan=-0.3)
    c.note(T(16), BAR * 0.9, 'contrabass', m('Bb1'), sv * 0.7, attack=0.8, release=1.0)
    c.string(T(16), BAR * 0.9, 'Ab3', sv * 0.7, attack=0.8, release=1.0, pan=0.3)
    # the swing tag: 120 BPM (the intro's own tempo), swung eighths, light; then one clean final chord
    t0 = T(17) + 0.1
    sb = 0.5
    sw = lambda bar, beat: t0 + (bar * 4 + beat) * sb      # noqa: E731
    swv = 0.40
    mel = [  # (bar, beat, beats, note); 'and' of a beat = +0.667 (swung)
        (0, 0, .6, 'Ab4'), (0, .667, .4, 'Bb4'), (0, 1, 1, 'F5'), (0, 2, 1.8, 'Eb5'),
        (1, 0, .6, 'G4'), (1, .667, .4, 'C5'), (1, 1, .6, 'D5'), (1, 1.667, .4, 'Eb5'), (1, 2, 1, 'D5'), (1, 3, 1, 'C5'),
        (2, 0, .9, 'C5'), (2, 1, .9, 'Eb5'), (2, 2, .9, 'D5'), (2, 3, .9, 'Bb4'),
        (3, 0, .9, 'B4'), (3, 1, .9, 'Ab4'), (3, 2, 1.8, 'G4'),
        (4, 0, .9, 'Bb4'), (4, 1, .9, 'D5'), (4, 2, .9, 'Eb5'), (4, 3, .9, 'F5'),
        (5, 0, .9, 'C5'), (5, 1, .9, 'Eb5'), (5, 2, 1.9, 'G5'),
    ]
    for bar, beat, d, n in mel:
        c.note(sw(bar, beat), d * sb, 'piano', m(n), swv * (0.85 if beat % 1 else 1.0), reverb_send=0.15)
    walk = [['Ab2', 'C3', 'Eb3', 'B2'], ['C3', 'D3', 'Eb3', 'E3'], ['F2', 'Ab2', 'A2', 'Bb2'], ['G2', 'B2', 'D3', 'A2'],
            ['Bb2', 'D3', 'F3', 'E3'], ['Eb3', 'G3', 'Bb2', 'A2']]
    for bar, ns in enumerate(walk):
        for k, n in enumerate(ns):
            c.note(sw(bar, k), 0.42, 'piano', m(n), 0.34 * (1.0 if k % 2 == 0 else 0.88), reverb_send=0.12)
    comp = ['Abmaj7', 'Cm7', 'Fm9', 'G7b9', 'Bb7sus', 'Ebmaj7']
    for bar, name in enumerate(comp):    # off-beat shell chords, like the band's piano stabs, very light
        for beat in (1.667, 3.667):
            for k, n in enumerate(CH[name][1:4]):
                c.note(sw(bar, beat) + k * 0.004, 0.18, 'piano', m(n), 0.20, reverb_send=0.12)
    # bar 6: "The D-Word!" as two stabs; bar 7: the final chord, C major, clean, ringing
    for beat, notes in ((0, ['Ab2', 'Eb3', 'C4', 'Ab4']), (1.667, ['G2', 'F3', 'B3', 'G4'])):
        for k, n in enumerate(notes):
            c.note(sw(6, beat) + k * 0.006, 0.3, 'piano', m(n), 0.42, reverb_send=0.15)
    tf = sw(7, 0)
    for k, n in enumerate(['C2', 'C3', 'G3', 'E4', 'G4', 'C5', 'E5']):
        c.note(tf + k * 0.012, 4.5, 'piano', m(n), 0.42 if k < 2 else 0.36, release=1.8)
    c.string(tf, 3.8, 'C3', 0.36, attack=0.12, release=2.2, pan=-0.3)
    c.string(tf, 3.8, 'G3', 0.32, attack=0.12, release=2.2, pan=0.3)
    c.string(tf, 3.8, 'E4', 0.30, attack=0.12, release=2.2, pan=0.15)
    c.note(tf, 3.8, 'contrabass', m('C2'), 0.36, attack=0.1, release=2.2)
    L = tf + 7.5
    auto = [{'inst': 'ALL', 'points': [[0, -26], [1.0, -20], [4.0, -10], [12.0, -4], [15.0, -2], [20.0, 0]]}]
    return dict(sr=48000, length_s=round(L, 3), seed=14, events=c.ev, automation=auto,
                reverb={'default': 'church'}, marks=dict(swing_tag_start=round(t0, 3), final_chord=round(tf, 3),
                                                         credits_from=15.04, bar_s=BAR))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, f in (('cueA_events.json', cue_a), ('cueB_events.json', cue_b)):
        d = f()
        json.dump(d, open(os.path.join(OUT, name), 'w'), indent=1)
        print(name, d['length_s'], 's,', len(d['events']), 'notes', d.get('marks', ''))
