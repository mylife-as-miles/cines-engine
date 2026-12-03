#!/usr/bin/env python3
"""BGS fight score: every cue written as notes, on the game's own clock. Writes one events JSON per cue for
score_render.py (and score_make.py, which renders, masters and installs them).

    python -I tools/score/score_compose.py [--out DIR] [--timing timing.json]

The intro and the three ultimates are composed from the game's code as it stands: tools/score/game_timing.mjs is
run here (node) and prints the intro's phases and cue frames and each ultimate's end, impact, stages and voice lines.
So a re-timed intro or ultimate is re-scored by running this again. The material (motifs, keys, arc) is described in
audio/score/SCORE_PLAN.md.

Clock: 60 Hz frames; a beat is the intro's 28 frames (128.571 BPM); a bar is 4 beats. Times in the JSON are seconds.
"""
import argparse, json, math, os, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/score'
FPS = 60.0

# ---------------------------------------------------------------------------------------------- notes

_PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def m(name):
    """'D4' -> 62, 'F#3', 'Bb2', 'Eb3' (C4 = 60)"""
    if isinstance(name, (int, float)):
        return name
    p = _PC[name[0]]
    i = 1
    while i < len(name) and name[i] in '#b':
        p += 1 if name[i] == '#' else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + p


def ms(s):
    return [m(x) for x in s.split()]


# triads by name: pitch classes and the bass note the double basses play (in the low octave they speak well in)
CHORDS = {
    'Dm': ('D F A', 'D2'), 'D': ('D F# A', 'D2'), 'Bb': ('Bb D F', 'Bb1'), 'C': ('C E G', 'C2'),
    'A': ('A C# E', 'A1'), 'Gm': ('G Bb D', 'G1'), 'F': ('F A C', 'F2'), 'Eb': ('Eb G Bb', 'Eb2'),
    'G': ('G B D', 'G1'), 'E': ('E G# B', 'E2'), 'E/D': ('E G# B', 'D2'), 'Eb/D': ('Eb G Bb', 'D2'), 'Asus': ('A D E', 'A1'), 'Dlyd': ('D F# A G#', 'D2'),
}


def pcs(chord):
    return [m(x + '4') % 12 for x in CHORDS[chord][0].split()]


def voicing(chord, lo, hi, top=None):
    """every chord tone between lo and hi (MIDI), optionally only up to `top` notes from the top"""
    lo, hi = m(lo), m(hi)
    ps = set(pcs(chord))
    v = [n for n in range(lo, hi + 1) if n % 12 in ps]
    return v[-top:] if top else v


def bass(chord):
    return m(CHORDS[chord][1])


# ---------------------------------------------------------------------------------------------- the band

# per instrument: level (dB, on top of the bank's own normalising) and seat (pan) on a concert stage seen from the
# hall: violins left, violas centre-right, cellos and basses right, horns left-centre, trumpets centre, trombones and
# tuba right, timpani and drums centre-back
MIX = {
    'vln_spic': (-7, -0.42), 'vla_spic': (-9, 0.12), 'vc_spic': (-6, 0.32), 'cb_spic': (-5, 0.48),
    'vln_pizz': (-7, -0.4), 'vc_pizz': (-6, 0.3), 'cb_pizz': (-4, 0.48),
    'vln_sus': (-7, -0.4), 'vln_trem': (-9, -0.38), 'vc_sus': (-6, 0.32), 'cb_sus': (-5, 0.46),
    'hn_sus': (-4, -0.22), 'hn_stac': (-4, -0.22), 'tpt_sus': (-6, 0.08), 'tpt_stac': (-6, 0.08),
    'tbn_sus': (-5, 0.28), 'tbn_stac': (-5, 0.28), 'tuba_sus': (-5, 0.42), 'tuba_stac': (-5, 0.42),
    'flute_stac': (-11, -0.12), 'glock': (-15, -0.28), 'piano': (-9, -0.08),
    'timp': (-2, -0.12), 'timp_roll': (-5, -0.12), 'taiko': (0, 0.0), 'bdrum': (0, 0.06), 'drum_lo': (-8, -0.18),
    'snare': (-11, 0.1), 'crash': (-5, 0.0), 'susp': (-8, 0.0), 'gong': (-5, 0.04), 'woodblock': (-14, 0.24),
    'cym_swell': (-11, 0.0), 'sub_hit': (-2, 0.0), 'riser': (-12, 0.0), 'sub': (-12, 0.0),
}
# the notes each instrument's recordings cover (from the bank); a note outside is moved by octaves into it. The VSCO
# horn has no recordings between C4 and D5, so horn notes in E-flat 4 to B4 go down an octave (write horn lines in
# the third octave, with the cellos or trumpets on the upper octave).
RANGE = {
    'timp': (38, 58), 'timp_roll': (38, 58), 'vln_spic': (55, 88), 'vln_pizz': (55, 88), 'vln_sus': (55, 88),
    'vln_trem': (55, 88), 'vla_spic': (48, 88), 'vc_spic': (36, 79), 'vc_pizz': (36, 79), 'vc_sus': (36, 79),
    'cb_spic': (28, 59), 'cb_pizz': (28, 59), 'cb_sus': (30, 59), 'hn_sus': (33, 77), 'hn_stac': (33, 77),
    'tbn_sus': (34, 67), 'tbn_stac': (34, 67), 'tpt_sus': (53, 86), 'tpt_stac': (53, 86), 'tuba_sus': (29, 62),
    'tuba_stac': (32, 62), 'flute_stac': (69, 98), 'glock': (79, 108), 'piano': (21, 96),
}
HORN_GAP = (63, 71)


def fold(inst, midi):
    lo, hi = RANGE.get(inst, (0, 127))
    while midi < lo:
        midi += 12
    while midi > hi:
        midi -= 12
    if inst.startswith('hn_') and HORN_GAP[0] <= midi <= HORN_GAP[1]:
        midi -= 12
    return midi


UNPITCHED = {'taiko', 'bdrum', 'drum_lo', 'snare', 'crash', 'susp', 'gong', 'woodblock'}
BRASS = {'hn_sus', 'hn_stac', 'tpt_sus', 'tpt_stac', 'tbn_sus', 'tbn_stac'}


class Cue:
    """a list of notes on one clock (seconds); `beat` is the beat length; grid(b) puts beat b on the clock"""

    def __init__(self, name, length_s, seed, beat_s, origin_s=0.0):
        self.name = name
        self.length = float(length_s)
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.B = beat_s
        self.origin = origin_s
        self.events, self.beds, self.automation, self.marks = [], [], [], []

    def g(self, b):
        return self.origin + b * self.B

    def mark(self, t, what):
        self.marks.append([round(t, 4), what])

    def _jit(self, s):
        return float(self.rng.uniform(-s, s)) if s else 0.0

    def note(self, t, inst, midi, dur, vel, gain=0.0, pan=None, players=1, jitter=0.004, **kw):
        g0, p0 = MIX.get(inst, (0.0, 0.0))
        p = p0 if pan is None else pan
        n = max(1, int(players))
        for k in range(n):
            ev = {'t': round(max(0.0, t + self._jit(jitter) + (0.0 if k == 0 else self._jit(0.012))), 5),
                  'dur': round(max(0.02, dur), 4), 'inst': inst,
                  'vel': round(float(min(1.0, max(0.02, vel * (1 + self._jit(0.035))))), 3),
                  'gain_db': round(g0 + gain - (10 * math.log10(n) if n > 1 else 0.0), 2),
                  'pan': round(float(max(-1, min(1, p + (0 if k == 0 else (0.14 if k % 2 else -0.14) * ((k + 1) // 2))))), 3)}
            if inst not in UNPITCHED:
                ev['midi'] = fold(inst, m(midi))
                if k:
                    ev['tune'] = round(self._jit(0.07), 3)                       # a few cents apart, as players are
            elif midi is not None and not isinstance(midi, str):
                ev['tune'] = float(midi)
            ev.update(kw)
            self.events.append(ev)

    def chord(self, t, inst, notes, dur, vel, **kw):
        for n in notes:
            self.note(t, inst, n, dur, vel, **kw)

    def perc(self, t, inst, vel, dur=3.0, gain=0.0, tune=None, **kw):
        self.note(t, inst, tune, dur, vel, gain=gain, jitter=kw.pop('jitter', 0.002), **kw)

    def swell(self, peak_at, rise, gain=0.0, after=0.5, vel=None):
        ev = {'inst': 'cym_swell', 't': peak_at - rise, 'peak_at': round(peak_at, 5), 'rise': round(rise, 4),
              'after': after, 'gain_db': MIX['cym_swell'][0] + gain}
        if vel is not None:
            ev['vel'] = vel
        self.beds.append(ev)

    def riser(self, end, dur, midi=62, gain=0.0, **kw):
        self.events.append(dict({'t': round(end - dur, 5), 'dur': round(dur, 4), 'inst': 'riser', 'midi': m(midi),
                                 'vel': 1.0, 'gain_db': MIX['riser'][0] + gain, 'pan': 0.0}, **kw))

    def sub_hit(self, t, midi, length=1.4, gain=0.0, drop=12.0):
        self.events.append({'t': round(t, 5), 'dur': length, 'inst': 'sub_hit', 'midi': m(midi), 'vel': 1.0,
                            'gain_db': MIX['sub_hit'][0] + gain, 'pan': 0.0, 'drop': drop})

    def roll(self, t0, t1, inst, v0, v1, rate=8, **kw):
        """a roll built of single strokes, `rate` per beat (8 = 32nds), crescendo v0 -> v1"""
        n = max(1, int(round((t1 - t0) / (self.B / rate))))
        for i in range(n):
            k = i / max(1, n - 1)
            self.perc(t0 + i * self.B / rate, inst, v0 + (v1 - v0) * k ** 1.3, dur=0.6, jitter=0.003, **kw)

    def auto(self, inst, points):
        self.automation.append({'inst': inst, 'points': [[round(a, 4), b] for a, b in points]})

    def data(self, extra=None):
        d = {'name': self.name, 'sr': 48000, 'length_s': round(self.length, 4), 'seed': self.seed,
             'events': sorted(self.events, key=lambda e: e['t']), 'beds': self.beds, 'automation': self.automation,
             'reverb': {'default': 'hall', 'dry_insts': ['sub_hit', 'sub']}, 'marks': sorted(self.marks)}
        if extra:
            d.update(extra)
        return d


# ---------------------------------------------------------------------------------------------- shared figures

LECTURE = [(0, 0, .5), (.5, 7, .5), (1, 5, .25), (1.25, 3, .25), (1.5, 2, .25), (1.75, 3, .25), (2, 6, .5),
           (2.5, 7, .5), (3, 12, 1)]
# (beat, semitones above the tonic, beats): D A | G F E F | G# A | D  ("1 5 | 4 3 2 3 | #4 5 | 8")


def lecture(c, t0, tonic, insts, vel=0.7, scale=1.0, lydian=False, major=False, **kw):
    """the lecture form (one bar) from t0 on `tonic` (MIDI); insts = [(inst, octave shift, vel scale)]"""
    for b, st, d in LECTURE:
        if major and st == 3:
            st = 4                                                        # F# in the major form
        if lydian and st in (5, 3):
            st = {5: 6, 3: 4}[st]                                         # G# F# E F#: the cosmic form
        for inst, octv, vs in insts:
            acc = 1.0 if b in (0, 2, 3) else 0.86
            c.note(t0 + b * c.B * scale, inst, tonic + st + 12 * octv, d * c.B * scale * 0.95, vel * vs * acc, **kw)


def stab(c, t, chord, vel, size=1.0, brass=True, strings=True, low=True, dur=None):
    """a short tutti chord: staccato brass, spiccato strings, the bass; size scales who plays"""
    d = dur or c.B * 0.5
    if low:
        c.note(t, 'cb_spic', bass(chord), d, vel)
        c.note(t, 'vc_spic', bass(chord) + 12, d, vel)
    if strings:
        c.chord(t, 'vla_spic', voicing(chord, 'G3', 'D4', top=2), d, vel * 0.9)
        c.chord(t, 'vln_spic', voicing(chord, 'A4', 'A5', top=2 if size < 1 else 3), d, vel * 0.9)
    if brass:
        c.chord(t, 'tbn_stac', voicing(chord, 'Bb2', 'F3', top=2), d, vel, players=2)
        if size >= 1:
            c.chord(t, 'hn_stac', voicing(chord, 'E3', 'D4', top=3), d, vel * 0.92, players=2)
            c.chord(t, 'tpt_stac', voicing(chord, 'C5', 'A5', top=2), d, vel * 0.85, players=1)


def tutti_hit(c, t, chord, vel=1.0, size='big', hold=0.0, top=None, gong=None, crash=True, sub=True):
    """a hit on t: drums, timpani, a sub hit, the chord in brass and strings; `hold` beats of sustained brass after"""
    root = bass(chord)
    big = size in ('big', 'button')
    c.perc(t, 'taiko', vel * 0.98, jitter=0)
    if size == 'button':
        c.perc(t + 0.006, 'taiko', vel * 0.9, jitter=0, gain=-3)
    c.perc(t, 'bdrum', vel * (0.95 if big else 0.75), jitter=0)
    tp = root + 12
    while tp > m('F#3'):
        tp -= 12
    while tp < m('D2'):
        tp += 12
    c.note(t, 'timp', tp, 3.0, vel * 0.95, jitter=0)
    if crash:
        c.perc(t, 'crash', vel * (0.9 if big else 0.62), dur=5.0)
    if gong:
        c.perc(t, 'gong', gong, dur=7.0)
    if sub:
        sm = root
        while sm > m('E1') + 7:
            sm -= 12
        c.sub_hit(t, sm, gain=0.0 if big else -4.0)
    c.note(t, 'piano', root - 12, 2.0, vel * 0.85)
    c.note(t, 'piano', root, 2.0, vel * 0.8)
    c.note(t, 'tuba_stac', root, c.B * 0.6, vel)
    c.note(t, 'cb_spic', root, c.B * 0.5, vel)
    c.note(t, 'vc_spic', root + 12, c.B * 0.5, vel)
    c.chord(t, 'vla_spic', voicing(chord, 'G3', 'E4', top=2), c.B * 0.5, vel * 0.9)
    c.chord(t, 'tbn_stac', voicing(chord, 'A2', 'F3', top=3), c.B * 0.6, vel, players=2)
    c.chord(t, 'hn_stac', voicing(chord, 'E3', 'D4', top=3), c.B * 0.6, vel * 0.95, players=2 if big else 1)
    tpts = voicing(chord, 'C5', 'A5', top=2)
    if top is not None:
        tpts = [n for n in tpts if n < m(top)][-1:] + [m(top)]
    c.chord(t, 'tpt_stac', tpts, c.B * 0.6, vel * 0.92, players=2 if big else 1)
    c.chord(t, 'vln_spic', voicing(chord, 'A4', 'D6', top=3), c.B * 0.5, vel * 0.95)
    if hold:
        hd = hold * c.B
        c.chord(t + 0.03, 'tbn_sus', voicing(chord, 'A2', 'F3', top=3), hd, vel * 0.78, players=2, attack=0.03,
                release=0.5)
        c.note(t + 0.03, 'tuba_sus', root, hd, vel * 0.75, attack=0.03, release=0.6)
        c.chord(t + 0.03, 'hn_sus', voicing(chord, 'E3', 'D4', top=3), hd, vel * 0.78, players=2, attack=0.03,
                release=0.6)
        c.chord(t + 0.03, 'tpt_sus', tpts, hd, vel * 0.7, attack=0.03, release=0.5)
        c.chord(t + 0.02, 'vln_trem', voicing(chord, 'A4', 'D6', top=3), hd, vel * 0.7, attack=0.02, release=0.8)
        c.note(t + 0.02, 'vc_sus', root + 12, hd, vel * 0.7, attack=0.02, release=0.7)
        c.note(t + 0.02, 'cb_sus', root, hd, vel * 0.7, attack=0.02, release=0.7)


def rush(c, cut_t, rise, gain=0.0):
    """a reversed-cymbal rush peaking on the cut"""
    c.swell(cut_t, rise, gain=gain, after=0.12)


# ---------------------------------------------------------------------------------------------- the intro

def compose_intro(T):
    I = T['intro']
    bt = I['beat']
    f = lambda fr: fr / FPS                                                         # noqa: E731
    B = bt / FPS
    cues = I['cues']
    P = {p['id']: (p['start'], p['end']) for p in I['phases']}
    at = lambda k: [q['at'] for q in cues if q['kind'] == k]                        # noqa: E731
    drums, booms, snaps, rushes = at('drum'), at('boom'), at('snap'), at('rush')
    cuts = sorted(drums + booms)
    vs, rnd, fight = booms[0], booms[1], booms[-1]
    c = Cue('intro', f(I['frames']) + 3.4, 101, B)
    for q in cues:
        c.mark(f(q['at']), '%s: %s' % (q['kind'], q.get('what', '')))
    within = lambda fr, ph: P[ph][0] <= fr < P[ph][1]                               # noqa: E731
    next_cut = lambda fr: min([x for x in cuts if x > fr], default=None)            # noqa: E731

    # the rushes: a reversed cymbal into each cut (the three calls get the lifts below instead)
    for r in rushes:
        nc = next_cut(r)
        if nc is not None and nc not in booms:
            rush(c, f(nc), f(nc - r), gain=-3)
    if (s := next((r for r in rushes if next_cut(r) == rnd), None)) is not None:
        rush(c, f(rnd), f(rnd - s), gain=-5)

    # ---- BGS's cards: D Dorian, light (his line "I assume you have prepared adequately?" plays over them)
    s0, e0 = P['bgs']
    t0 = f(s0)
    for k, d in enumerate(x for x in drums if within(x, 'bgs')):
        t = f(d)
        if k == 0:
            c.perc(t, 'taiko', 0.78, jitter=0); c.perc(t, 'bdrum', 0.55, jitter=0)
            c.note(t, 'timp', 'D2', 3.0, 0.78, jitter=0); c.perc(t, 'crash', 0.5, dur=4.0)
            c.note(t, 'piano', 'D1', 2.0, 0.7); c.note(t, 'piano', 'D2', 2.0, 0.66)
            c.note(t, 'cb_spic', 'D2', B * .5, 0.8); c.note(t, 'vc_spic', 'D3', B * .5, 0.8)
            c.chord(t, 'hn_stac', ms('D3 A3 D4'), B * .5, 0.62, players=2)
        else:
            c.perc(t, 'taiko', 0.72, jitter=0); c.note(t, 'timp', 'A2', 3.0, 0.7, jitter=0)
            c.note(t, 'cb_spic', 'A1', B * .5, 0.72); c.note(t, 'vc_spic', 'A2', B * .5, 0.72)
            c.perc(t, 'susp', 0.4, dur=3.0)
    lecture(c, t0, m('D5'), [('vln_pizz', 0, 1.0), ('piano', 0, 0.62), ('glock', 1, 0.7)], vel=0.68)
    # the low strings tick in eighths, accented 3 + 3 + 2; the horns hold Dm, then E over D (the G# is the wink)
    for i in range(int((e0 - s0) / bt * 2)):
        c.note(t0 + i * B / 2, 'vc_spic', 'D3', B * .45, [0.55, .4, .4, .52, .4, .4, .52, .42][i % 8])
    for b0, b1, ch in ((0, 2, ms('D4 F4 A4')), (2, 3, ms('E4 G#4 B4')), (3, 4, ms('D4 F4 A4'))):
        if s0 + b0 * bt < e0:
            c.chord(t0 + b0 * B, 'hn_sus', ch, (min(b1 * bt, e0 - s0) - b0 * bt) / FPS, 0.34, attack=0.06,
                    release=0.25)
    c.note(t0, 'cb_sus', 'D2', f(e0 - s0), 0.36, attack=0.05, release=0.3)
    for s in (x for x in snaps if within(x, 'bgs')):
        c.chord(f(s), 'vla_spic', ms('A3 D4'), B * .4, 0.5)
        c.perc(f(s), 'woodblock', 0.42 if (s - s0) % bt == 0 else 0.3, dur=0.5)

    # ---- REQUIRED READING: a page-turn (a piano glissando up the scale) onto a stab when the book is thrown
    s1, e1 = P['book']
    t1 = f(s1)
    for d in (x for x in drums if within(x, 'book')):
        t = f(d)
        c.perc(t, 'taiko', 0.74, jitter=0); c.note(t, 'timp', 'G2', 3.0, 0.72, jitter=0)
        c.note(t, 'piano', 'G1', 2.0, 0.66); c.note(t, 'cb_spic', 'G1', B * .5, 0.74)
        c.note(t, 'vc_spic', 'G2', B * .5, 0.74); c.perc(t, 'susp', 0.38, dur=3.0)
    bsnaps = [x for x in snaps if within(x, 'book')]
    stab_at = f(bsnaps[0]) if bsnaps else t1 + B
    gl = ms('D4 E4 F4 G4 A4 Bb4 C5 D5 E5 F5 G5 A5 Bb5 C6')
    for i, n in enumerate(gl):
        c.note(t1 + 0.02 + i * (stab_at - t1 - 0.04) / len(gl), 'piano', n, 0.3, 0.38 + 0.3 * i / len(gl),
               jitter=0.002)
    for i, n in enumerate(ms('G4 A4 Bb4 C5')):
        c.note(t1 + i * B / 4, 'vln_spic', n, B * .24, 0.5 + 0.06 * i)
    for k, s in enumerate(bsnaps):
        if k == 0:
            stab(c, f(s), 'Gm', 0.8)
            c.note(f(s), 'glock', 'D7', 1.0, 0.6); c.perc(f(s), 'taiko', 0.6)
            c.note(f(s), 'vln_spic', 'D6', B * .4, 0.7)
        else:
            stab(c, f(s), 'Gm', 0.55, size=0.5, brass=False)
    c.chord(t1, 'hn_sus', ms('G3 Bb3 D4'), f(e1 - s1) * 0.5, 0.3, attack=0.05, release=0.2)

    # ---- the rival: D Phrygian; his motif Bb Bb A - Eb!, twice, its notes on his gestures, over a D pedal
    s2, e2 = P['rival']
    rd = [x for x in drums if within(x, 'rival')]
    for d in rd:
        t = f(d)
        c.perc(t, 'taiko', 0.9, jitter=0); c.perc(t, 'bdrum', 0.75, jitter=0)
        c.note(t, 'timp', 'D2', 3.0, 0.86, jitter=0); c.note(t, 'piano', 'D1', 2.0, 0.74)
        c.note(t, 'cb_spic', 'D2', B * .5, 0.85); c.note(t, 'tuba_stac', 'D2', B * .5, 0.8)
        c.perc(t, 'gong', 0.42 if d == rd[0] else 0.3, dur=5.0)
    c.note(f(s2), 'cb_sus', 'D2', f(e2 - s2), 0.5, attack=0.03, release=0.3)
    c.note(f(s2), 'vc_sus', 'D3', f(e2 - s2), 0.38, attack=0.03, release=0.3)
    c.chord(f(s2), 'vln_trem', ms('D5 A5'), f(e2 - s2), 0.3, attack=0.25, release=0.3)
    cell = [(0, 'Bb2', .5, 0.85), (.5, 'Bb2', .5, 0.8), (1, 'A2', .5, 0.82), (1.5, 'Eb3', .5, 1.0)]
    for k, d in enumerate(rd[:2]):
        for b, n, dur, v in cell:
            t = f(d) + b * B
            c.note(t, 'tbn_stac', n, dur * B, v, players=2)
            c.note(t, 'tuba_stac', m(n) - 12, dur * B, v * 0.9)
            c.note(t, 'cb_spic', m(n) - 12, dur * B, v * 0.85)
            c.note(t, 'vc_spic', n, dur * B, v * 0.8)
            if k == 1:
                c.note(t, 'hn_stac', m(n) + 12, dur * B, v * 0.85, players=2)
            if n == 'Eb3':
                c.perc(t, 'snare', 0.8); c.perc(t, 'taiko', 0.62)
    for s in (x for x in snaps if within(x, 'rival')):
        c.perc(f(s), 'snare', 0.55, jitter=0.002)

    # ---- the face-off: his Bb Bb falls to A as BGS's G# rises to A: they meet on the dominant, then the lift
    s3, e3 = P['faceoff']
    fd = [x for x in drums if within(x, 'faceoff')]
    if fd:
        t = f(fd[0])
        c.perc(t, 'taiko', 0.82, jitter=0); c.note(t, 'timp', 'D2', 3.0, 0.8, jitter=0)
        c.note(t, 'cb_spic', 'D2', B * .5, 0.8); c.note(t, 'piano', 'D1', 2.0, 0.66)
        for b, n in ((0, 'Bb2'), (.5, 'Bb2')):
            c.note(t + b * B, 'tbn_stac', n, B * .45, 0.85, players=2)
            c.note(t + b * B, 'tuba_stac', m(n) - 12, B * .45, 0.8)
    meet = f(fd[1]) if len(fd) > 1 else f(s3) + B
    c.note(meet - B / 4, 'hn_stac', 'G#3', B * .24, 0.78, players=2)
    c.note(meet - B / 4, 'vc_spic', 'G#4', B * .24, 0.66)
    c.note(meet - B / 4, 'vln_spic', 'G#5', B * .24, 0.6)
    c.perc(meet, 'taiko', 0.86, jitter=0); c.note(meet, 'timp', 'A2', 3.0, 0.84, jitter=0)
    c.note(meet, 'tbn_sus', 'A2', f(vs) - meet, 0.62, players=2, attack=0.02, release=0.2)
    c.note(meet, 'tuba_sus', 'A1', f(vs) - meet, 0.58, attack=0.02, release=0.2)
    c.note(meet, 'hn_sus', 'A3', f(vs) - meet, 0.66, players=2, attack=0.02, release=0.2)
    c.note(meet, 'vc_sus', 'A4', f(vs) - meet, 0.55, attack=0.02, release=0.2)
    c.note(meet, 'cb_spic', 'A1', B * .5, 0.82); c.note(meet, 'vc_spic', 'A2', B * .5, 0.8)
    # the lift: timpani roll, string tremolo, snare roll, cymbal swell and riser, all into VERSUS
    c.note(meet + 0.02, 'timp_roll', 'A2', f(vs) - meet - 0.02, 0.85, attack=f(vs) - meet - 0.05, release=0.05)
    c.chord(meet, 'vln_trem', ms('A4 E5 A5'), f(vs) - meet, 0.62, attack=f(vs) - meet - 0.05, release=0.05)
    c.roll(meet + B / 2, f(vs), 'snare', 0.25, 0.85)
    c.swell(f(vs), f(vs) - f(s3) - 0.05, gain=-2, after=0.4)
    c.riser(f(vs), f(vs) - f(s3), midi='A4', gain=-2)
    for s in (x for x in snaps if within(x, 'faceoff')):
        c.note(f(s), 'glock', 'E7', 1.2, 0.62); c.note(f(s), 'piano', 'A6', 1.0, 0.4)   # the glint

    # ---- VERSUS (Bb) - ROUND (A) - FIGHT (D): the heroic statement of BGS's motif in the brass
    tv, tr, tf = f(vs), f(rnd), f(fight)
    tutti_hit(c, tv, 'Bb', 0.96, 'big', hold=1.6, top='D5', gong=0.55)
    hero = [(0, 'D', .5), (.5, 'A', .5), (1, 'G', .25), (1.25, 'F', .25), (1.5, 'E', .25), (1.75, 'F', .25)]
    for b, n, d in hero:
        t = tv + b * B
        for inst, octv, v, pl in (('tpt_stac', 5, 0.9, 2), ('hn_stac', 3, 0.92, 3), ('vln_spic', 5, 0.72, 1),
                                  ('vc_spic', 4, 0.7, 1)):
            c.note(t, inst, '%s%d' % (n, octv), d * B * 0.95, v, players=pl)
    for s in (x for x in snaps if within(x, 'versus')):
        if (s - vs) % bt == 0:
            c.perc(f(s), 'taiko', 0.8); c.note(f(s), 'timp', 'F2', 2.5, 0.72)
            c.chord(f(s), 'tbn_stac', ms('Bb2 F3'), B * .4, 0.78, players=2)
            c.note(f(s), 'cb_spic', 'Bb1', B * .4, 0.78)
        else:
            c.perc(f(s), 'drum_lo', 0.6)
    for i in range(int((rnd - vs) / bt * 2)):
        t = tv + i * B / 2
        c.note(t, 'cb_spic', 'Bb1', B * .45, 0.7 if i % 2 == 0 else 0.55)
        c.note(t, 'vc_spic', 'Bb2', B * .45, 0.66 if i % 2 == 0 else 0.5)
    # ROUND: the wink G# onto A, held over A major under a snare roll; the whole band swells into FIGHT
    tutti_hit(c, tr, 'A', 0.9, 'cut', hold=0.0, top='C#5', crash=True)
    for inst, octv, v, pl in (('tpt_stac', 5, 0.9, 2), ('hn_stac', 3, 0.9, 3), ('vln_spic', 5, 0.7, 1),
                              ('vc_spic', 4, 0.7, 1)):
        c.note(tr, inst, 'G#%d' % octv, B * .48, v, players=pl)
    span = tf - tr - B / 2
    for inst, n, v, pl in (('tpt_sus', 'A5', 0.72, 2), ('hn_sus', 'A3', 0.78, 3), ('vln_trem', 'A5', 0.6, 1),
                           ('vc_sus', 'A4', 0.62, 1)):
        c.note(tr + B / 2, inst, n, span, v, players=pl, attack=0.03, release=0.12)
    c.chord(tr + 0.02, 'tbn_sus', ms('A2 C#3 E3'), tf - tr - 0.02, 0.66, players=2, attack=span, release=0.1)
    c.note(tr + 0.02, 'tuba_sus', 'A1', tf - tr - 0.02, 0.6, attack=span, release=0.1)
    c.chord(tr, 'vln_trem', ms('C#5 E5'), tf - tr, 0.5, attack=span, release=0.05)
    for i in range(int((fight - rnd) / bt * 4)):
        t = tr + i * B / 4
        k = i / max(1, (fight - rnd) / bt * 4 - 1)
        if i % 2 == 0 or k > 0.5:
            c.note(t, 'cb_spic', 'A1', B * .22, 0.55 + 0.35 * k)
            c.note(t, 'vc_spic', 'A2', B * .22, 0.5 + 0.35 * k)
    c.roll(tr + B / 2, tf, 'snare', 0.2, 0.95)
    c.note(tr + B / 2, 'timp_roll', 'A2', tf - tr - B / 2, 0.9, attack=tf - tr - B / 2 - 0.04, release=0.04)
    c.swell(tf, tf - tr - 0.05, gain=0, after=0.5)
    c.riser(tf, tf - tr + B / 2, midi='A4', gain=0)
    # FIGHT: the button, on D, the motif's conclusion on top
    fight_button(c, tf)
    c.mark(tf, 'FIGHT hit')
    c.auto('ALL', [[0, 0], [tv - 0.012, 0], [tv - 0.004, -2], [tf - 0.012, -2], [tf - 0.004, 0], [tf + 2.6, 0],
                   [c.length - 0.02, -40]])                 # VERSUS and ROUND 2 dB under the FIGHT button
    return c, {'fightHit': fight, 'beatFrames': bt}


def fight_button(c, t):
    B = c.B
    tutti_hit(c, t, 'Dm', 1.0, 'button', hold=0.9, top='D6', gong=0.8)
    c.note(t, 'vln_spic', 'D6', B * .6, 0.9); c.note(t, 'glock', 'D7', 1.5, 0.75)
    c.note(t, 'hn_sus', 'D5', B * 1.2, 0.85, players=3, attack=0.02, release=0.7)
    c.perc(t, 'susp', 0.7, dur=5.0)


def compose_fight(T):
    B = T['intro']['beat'] / FPS
    c = Cue('fight', 3.4, 202, B)
    fight_button(c, 0.0)
    for e in c.events:                                                  # the button starts on its first sample
        if e['t'] < 0.004 and e['inst'] in ('taiko', 'bdrum', 'timp', 'crash', 'sub_hit'):
            e['t'] = 0.0
    c.mark(0.0, 'FIGHT hit')
    c.auto('ALL', [[0, 0], [2.6, 0], [3.38, -40]])
    return c, {'fightHit': 0}


# ---------------------------------------------------------------------------------------------- the stage theme

LOOP_BARS = 32
HARMONY = (
    # A: groove and lecture (bars 1-8)
    ['Dm'], ['Dm'], ['Bb'], ['A'], ['Dm'], ['Dm'], ['Bb', 'C'], ['A'],
    # B: heroic (9-16)
    ['Dm', 'Bb'], ['A', 'Dm'], ['Dm', 'Bb'], ['A', 'Dm'], ['Dm'], ['A'], ['Bb', 'C'], ['A'],
    # C: the rival (17-24)
    ['Dm'], ['Eb/D'], ['Dm'], ['Eb/D'], ['Bb'], ['Gm'], ['Eb'], ['A'],
    # D: tutti (25-32)
    ['Dm', 'Bb'], ['A', 'Dm'], ['Dm', 'Bb'], ['A', 'Dm'], ['Dm'], ['Bb', 'C'], ['Dm'], ['A'],
)
SECTION = lambda bar: 'ABCD'[(bar - 1) // 8]                                    # noqa: E731


def chord_at(bar, beat):
    h = HARMONY[bar - 1]
    return h[0] if len(h) == 1 or beat < 2 else h[1]


def compose_loop(T):
    B = T['intro']['beat'] / FPS
    L = LOOP_BARS * 4 * B
    tail = 4.0
    c = Cue('loop', L + tail, 303, B)
    bt = lambda bar, beat=0.0: ((bar - 1) * 4 + beat) * B                          # noqa: E731
    acc8 = [0.82, .56, .56, .76, .56, .56, .76, .6]                               # 3 + 3 + 2
    for bar in range(1, LOOP_BARS + 1):
        S = SECTION(bar)
        c.mark(bt(bar), 'bar %d (%s, %s)' % (bar, S, '/'.join(HARMONY[bar - 1])))
        last_of_phrase = bar % 8 == 0
        # ---- low strings: eighths on the bass, 3 + 3 + 2; the cellos leap octaves in the tutti
        for i in range(8):
            b = i / 2
            ch = chord_at(bar, b)
            if last_of_phrase and b >= 3:
                continue
            lo = bass(ch)
            boost = {'A': 0.88, 'B': 0.95, 'C': 1.0, 'D': 1.0}[S]
            c.note(bt(bar, b), 'cb_spic', lo, B * .45, acc8[i] * boost)
            vc = lo + 12 + (12 if S == 'D' and i % 2 else 0)
            c.note(bt(bar, b), 'vc_spic', vc, B * .45, acc8[i] * 0.92 * boost)
        # ---- violas: sixteenths in B and D, eighths in A and C
        if S in 'BD':
            for i in range(16):
                b = i / 4
                if last_of_phrase and b >= 3:
                    break
                ch = chord_at(bar, b)
                v = voicing(ch, 'A3', 'A4')
                n = [v[0], v[-1], v[1], v[-1]][i % 4] if len(v) >= 2 else v[0]
                c.note(bt(bar, b), 'vla_spic', n, B * .22, 0.5 if i % 4 else 0.62)
        else:
            for i in range(8):
                b = i / 2
                if last_of_phrase and b >= 3:
                    break
                v = voicing(chord_at(bar, b), 'A3', 'F4')
                c.note(bt(bar, b), 'vla_spic', v[i % 2] if len(v) > 1 else v[0], B * .4, 0.46 if i % 2 else 0.54)
        # ---- drums
        drums_bar(c, bt(bar), S, bar)
        # ---- timpani on the bar's roots
        for b in ((0, 2) if S in 'BD' else (0,)):
            r = bass(chord_at(bar, b)) + 12
            while r > m('F#3'):
                r -= 12
            c.note(bt(bar, b), 'timp', r, 2.0, 0.7 if b == 0 else 0.58)
    # ---- crashes on the sections, swells into them, fills at the phrase ends
    for bar in (1, 9, 17, 25):
        c.perc(bt(bar), 'crash', 0.72 if bar != 1 else 0.6, dur=4.0)
    for bar in (9, 17, 25, 33):
        c.swell(bt(bar), 1.7, gain=-1, after=0.5)
        t0 = bt(bar - 1, 2)
        c.roll(t0, bt(bar), 'snare', 0.2, 0.75)
        c.note(bt(bar - 1, 2), 'timp_roll', 'A2', 2 * B - 0.03, 0.75, attack=2 * B - 0.1, release=0.03)
    for bar in (8, 16, 24, 32):
        # the pickup: a scale up into the next downbeat in the low strings, a timpani run
        run = ms('E2 F#2 G#2') if bar != 16 else ms('Bb1 B1 C#2')
        run = ms('A1 B1 C#2') if bar in (8, 32) else run
        for k, n in enumerate(run):
            t = bt(bar, 3.25 + k * 0.25)
            c.note(t, 'cb_spic', n, B * .22, 0.7 + 0.08 * k)
            c.note(t, 'vc_spic', n + 12, B * .22, 0.68 + 0.08 * k)
        c.note(bt(bar, 3), 'cb_spic', 'A1', B * .22, 0.8)
        c.note(bt(bar, 3), 'vc_spic', 'A2', B * .22, 0.78)
        for k in range(4):
            c.note(bt(bar, 3 + k * 0.25), 'timp', 'A2', 0.8, 0.55 + 0.1 * k)
        c.perc(bt(bar, 3.5), 'taiko', 0.7); c.perc(bt(bar, 3.75), 'taiko', 0.8)
        c.chord(bt(bar, 0), 'hn_sus', voicing('A', 'E3', 'C#5', top=3), 3 * B, 0.55, attack=0.05, release=0.3)
        c.chord(bt(bar, 0), 'tbn_sus', voicing('A', 'A2', 'E3', top=3), 3 * B, 0.5, players=2, attack=0.05,
                release=0.3)
        c.chord(bt(bar, 3), 'tbn_stac', ms('A2 E3'), B * .45, 0.8, players=2)
        c.chord(bt(bar, 3), 'hn_stac', ms('A3 C#4 E4'), B * .45, 0.78, players=2)
        c.chord(bt(bar, 0), 'vln_trem', voicing('A', 'A4', 'E5'), 3.5 * B, 0.5, attack=3 * B, release=0.1)

    # ---- A: groove; the lecture in pizzicato, piano and glockenspiel (bars 2 and 6), brass answers (3-4, 7)
    lecture(c, bt(2), m('D5'), [('vln_pizz', 0, 1.0), ('piano', 0, 0.55), ('glock', 1, 0.6)], vel=0.66)
    lecture(c, bt(6), m('D5'), [('vln_spic', 0, 0.85), ('flute_stac', 1, 0.6), ('glock', 1, 0.55)], vel=0.66)
    for bar in (1, 5):
        c.note(bt(bar), 'piano', 'D1', 2.5, 0.7); c.note(bt(bar), 'piano', 'D2', 2.5, 0.64)
    for bar, ch in ((3, 'Bb'), (7, 'Bb')):
        c.chord(bt(bar), 'hn_sus', voicing(ch, 'F3', 'D4'), 2 * B, 0.5, players=2, attack=0.04, release=0.3)
        c.note(bt(bar, 2), 'hn_sus', 'A3', 2 * B, 0.52, players=2, attack=0.04, release=0.3)       # Bb - A: a sigh
        c.chord(bt(bar), 'tbn_sus', ms('Bb2 F3'), 4 * B, 0.42, players=2, attack=0.05, release=0.3)
    c.chord(bt(4), 'hn_sus', ms('A3 C#4 E4'), 3 * B, 0.5, attack=0.05, release=0.3)
    c.chord(bt(7, 2), 'tpt_stac', ms('C5 E5'), B * .4, 0.62)
    c.chord(bt(7, 3.5), 'tpt_stac', ms('C5 E5'), B * .4, 0.66)

    # ---- B: the heroic form in the horns (9-10), with the trumpets (11-12); the strings argue (13-14)
    LONG = {'tpt_stac': 'tpt_sus', 'hn_stac': 'hn_sus', 'tbn_stac': 'tbn_sus', 'tuba_stac': 'tuba_sus',
            'vln_spic': 'vln_sus', 'vc_spic': 'vc_sus'}             # (the bank has no sustained flute)
    SHORT = {v: k for k, v in LONG.items()}
    def heroic(bar0, insts, vel):
        notes = [(0, 'D', 1.5, 0), (1.5, 'A', .5, 0), (2, 'G', .5, 0), (2.5, 'F', .5, 0), (3, 'E', .5, 0),
                 (3.5, 'F', .5, 0), (4, 'G#', .5, 0), (4.5, 'A', 1.5, 0), (6, 'D', 2, 1)]
        for b, n, d, up in notes:
            t = bt(bar0) + b * B
            for inst, octv, vs, pl in insts:
                inst = (LONG if d >= 1 else SHORT).get(inst, inst)    # long notes sustained, short ones detached
                kw = {'attack': 0.03, 'release': 0.35} if inst.endswith('_sus') or inst == 'vln_trem' else {}
                c.note(t, inst, '%s%d' % (n, octv + up), d * B * 0.96, vel * vs, players=pl, **kw)
    heroic(9, [('hn_sus', 3, 1.0, 3), ('vc_sus', 4, 0.78, 1)], 0.78)
    heroic(11, [('hn_sus', 3, 1.0, 3), ('vc_sus', 4, 0.78, 1), ('tpt_sus', 5, 0.86, 2)], 0.82)
    heroic(25, [('hn_sus', 3, 1.0, 3), ('vc_sus', 4, 0.8, 1), ('tpt_sus', 5, 0.9, 2), ('vln_spic', 5, 0.7, 1)], 0.9)
    heroic(27, [('hn_sus', 3, 1.0, 3), ('vc_sus', 4, 0.8, 1), ('tpt_sus', 5, 0.9, 2), ('vln_spic', 5, 0.66, 1),
                ('flute_stac', 6, 0.5, 1)], 0.92)
    for bar0 in (9, 11, 25, 27):                                             # trombones and tuba: the harmony
        for half in range(4):
            bar = bar0 + half // 2
            ch = chord_at(bar, (half % 2) * 2)
            t = bt(bar, (half % 2) * 2)
            c.chord(t, 'tbn_sus', voicing(ch, 'A2', 'F3', top=2), 2 * B * 0.95, 0.56 if bar0 < 20 else 0.66,
                    players=2, attack=0.03, release=0.25)
            c.note(t, 'tuba_sus', bass(ch), 2 * B * 0.95, 0.5 if bar0 < 20 else 0.6, attack=0.03, release=0.25)
    lecture(c, bt(13), m('D5'), [('vln_spic', 0, 1.0), ('flute_stac', 1, 0.55)], vel=0.72)
    for b, st, d in LECTURE:                                                    # the answer, on A, with D# its wink
        st2 = {0: 0, 7: 7, 5: 5, 3: 4, 2: 2, 6: 6, 12: 12}[st]
        c.note(bt(14) + b * B, 'vln_spic', m('A4') + st2, d * B * 0.95, 0.68)
        c.note(bt(14) + b * B, 'vla_spic', m('A3') + st2, d * B * 0.95, 0.5)
    for bar in (13, 14):
        ch = chord_at(bar, 0)
        for b in (0.5, 1.5, 2.5, 3.5):
            c.chord(bt(bar, b), 'hn_stac', voicing(ch, 'F3', 'D4', top=2), B * .3, 0.6, players=2)
    for bar, chs in ((15, ('Bb', 'C')),):
        for k, ch in enumerate(chs):
            c.chord(bt(bar, 2 * k), 'hn_sus', voicing(ch, 'F3', 'E4', top=3), 2 * B * 0.95, 0.62, players=2,
                    attack=0.03, release=0.25)
            c.chord(bt(bar, 2 * k), 'tpt_sus', voicing(ch, 'C5', 'G5', top=1), 2 * B * 0.95, 0.52, attack=0.03,
                    release=0.25)
            c.chord(bt(bar, 2 * k), 'vln_sus', voicing(ch, 'F5', 'C6', top=2), 2 * B * 0.95, 0.5, attack=0.04,
                    release=0.25)

    # ---- C: the rival's motif in the low brass, the BGS wink answers; Eb over D grinds
    cell = [(0, 'Bb2', .5, 0.88), (.5, 'Bb2', .5, 0.82), (1, 'A2', .5, 0.84), (1.5, 'Eb3', .5, 1.0)]
    for bar in (17, 19, 21, 23):
        shift = {17: 0, 19: 0, 21: 0, 23: -7}[bar]                           # 23: the same cell on G, over Eb
        for rep in (0, 2):
            for b, n, d, v in cell:
                if rep and b == 1.5 and bar in (19, 23):
                    continue
                t = bt(bar, rep + b)
                nn = m(n) + shift
                c.note(t, 'tbn_stac', nn, d * B, v, players=2)
                c.note(t, 'tuba_stac', nn - 12, d * B, v * 0.9)
                if n == 'Eb3':
                    c.perc(t, 'snare', 0.72)
            if bar in (21, 23):
                break
    for bar in (18, 20):
        for b in (0, 1.5, 3):
            c.chord(bt(bar, b), 'hn_stac', ms('Eb4 G4 Bb4'), B * .45, 0.74, players=2)
            c.chord(bt(bar, b), 'tpt_stac', ms('G4 Bb4'), B * .45, 0.6)
        c.chord(bt(bar), 'vln_trem', ms('Eb5 G5'), 4 * B, 0.46, attack=0.2, release=0.3)
    for bar in (17, 19):
        c.chord(bt(bar), 'vln_trem', ms('D5 A5'), 4 * B, 0.42, attack=0.15, release=0.3)
        c.note(bt(bar), 'piano', 'D1', 2.5, 0.72); c.note(bt(bar), 'piano', 'D2', 2.5, 0.66)
    for n, b in (('G#', 3), ('A', 3.5)):                                    # the wink, answering
        c.note(bt(20, b), 'hn_stac', n + '3', B * .45, 0.8, players=2)
        c.note(bt(20, b), 'vc_spic', n + '4', B * .45, 0.7)
        c.note(bt(20, b), 'tpt_stac', n + '4', B * .45, 0.66)
    for bar, ch in ((21, 'Bb'), (22, 'Gm'), (23, 'Eb')):
        c.chord(bt(bar), 'hn_sus', voicing(ch, 'F3', 'D5', top=3), 4 * B * 0.96, 0.62, players=2, attack=0.04,
                release=0.3)
        c.chord(bt(bar), 'vln_sus', voicing(ch, 'D5', 'Bb5', top=2), 4 * B * 0.96, 0.5, attack=0.05, release=0.3)
    for b, n, d in ((0, 'D5', 1.5), (1.5, 'A5', .5), (2, 'G5', .5), (2.5, 'F5', .5), (3, 'E5', .5), (3.5, 'F5', .5)):
        c.note(bt(22) + b * B, 'tpt_sus' if d >= 1 else 'tpt_stac', n, d * B * 0.96, 0.72, players=2,
               **({'attack': 0.03, 'release': 0.3} if d >= 1 else {}))
    # ---- D: tutti; the lecture in the trumpets and violins (29, 31), stabs 3 + 3 + 2
    lecture(c, bt(29), m('D5'), [('tpt_stac', 0, 0.85), ('vln_spic', 0, 0.8), ('flute_stac', 1, 0.5),
                                 ('glock', 1, 0.5)], vel=0.84)
    lecture(c, bt(31), m('D5'), [('tpt_stac', 0, 0.9), ('hn_stac', -2, 0.85), ('vc_spic', -1, 0.7),
                                 ('vln_spic', 0, 0.75), ('flute_stac', 1, 0.55)], vel=0.88)
    for bar in (29, 30, 31):
        for b in (0, 1.5, 3):
            ch = chord_at(bar, b)
            c.chord(bt(bar, b), 'tbn_stac', voicing(ch, 'A2', 'F3', top=2), B * .45, 0.8, players=2)
            c.note(bt(bar, b), 'tuba_stac', bass(ch), B * .45, 0.74)
    for k, ch in enumerate(('Bb', 'C')):
        c.chord(bt(30, 2 * k), 'hn_sus', voicing(ch, 'F3', 'E4', top=3), 2 * B * 0.95, 0.7, players=2,
                attack=0.03, release=0.25)
        c.chord(bt(30, 2 * k), 'tpt_sus', voicing(ch, 'C5', 'G5', top=2), 2 * B * 0.95, 0.62, attack=0.03,
                release=0.25)
        c.chord(bt(30, 2 * k), 'vln_sus', voicing(ch, 'F5', 'C6', top=2), 2 * B * 0.95, 0.56, attack=0.04,
                release=0.25)
    # a gentle dip around 2.5 kHz is applied when mastering (the voice's room)
    return c, {'loopSeconds': L, 'tail': tail}


def drums_bar(c, t0, S, bar):
    B = c.B
    six = lambda i: t0 + i * B / 4                                                # noqa: E731
    fill = bar % 8 == 0
    if S == 'A':
        pat = {0: 0.82, 6: 0.6, 8: 0.78, 11: 0.42, 14: 0.6}
        lo = {3: 0.42, 7: 0.38, 10: 0.42, 13: 0.4}
        snare = {12: 0.4, 7: 0.2, 15: 0.22} if bar % 2 == 0 else {12: 0.36, 15: 0.2}
    elif S == 'B':
        pat = {0: 0.86, 6: 0.62, 8: 0.8, 11: 0.48, 14: 0.64}
        lo = {3: 0.45, 7: 0.42, 10: 0.45, 13: 0.42, 15: 0.38}
        snare = {4: 0.5, 12: 0.55, 2: 0.2, 7: 0.22, 10: 0.2, 15: 0.26}
    elif S == 'C':
        pat = {0: 0.95, 3: 0.62, 6: 0.7, 8: 0.86, 10: 0.6, 11: 0.66, 14: 0.7}
        lo = {2: 0.42, 5: 0.4, 13: 0.45, 15: 0.42}
        snare = {12: 0.5, 6: 0.22, 14: 0.24}
    else:
        pat = {0: 0.95, 3: 0.68, 6: 0.74, 8: 0.9, 11: 0.66, 14: 0.74}
        lo = {2: 0.46, 5: 0.44, 7: 0.42, 10: 0.46, 13: 0.48, 15: 0.46}
        snare = {4: 0.6, 12: 0.64, 2: 0.22, 7: 0.24, 10: 0.22, 15: 0.3}
    for i, v in pat.items():
        if fill and i >= 12:
            continue
        c.perc(six(i), 'taiko', v)
    for i, v in lo.items():
        if fill and i >= 12:
            continue
        c.perc(six(i), 'drum_lo', v)
    for i, v in snare.items():
        if fill and i >= 12:
            continue
        c.perc(six(i), 'snare', v)
    c.perc(six(0), 'bdrum', 0.6 if S in 'AB' else 0.74)
    if S in 'CD':
        c.perc(six(8), 'bdrum', 0.58)


# ---------------------------------------------------------------------------------------------- the ultimates

def ult_grid(U, bt):
    """an ultimate's clock: beat 0 on the impact frame, counted back; returns grid(b) in seconds from frame 0"""
    I = U['impact']
    return lambda b: (I + b * bt) / FPS


def ult_extra(U, bt, c, g, resume_beat):
    return {'impactFrame': U['impact'], 'endFrame': U['end'], 'captureFrame': U['capture'],
            'resumeSeconds': round(g(resume_beat), 4), 'beatFrames': bt,
            'gridFrames': [U['impact'] + k * bt for k in range(-12, 8) if 0 <= U['impact'] + k * bt <= c.length * FPS]}


def compose_tome(T):
    U = T['ultimates']['tome-of-oblivion']
    bt = T['intro']['beat']
    B = bt / FPS
    g = ult_grid(U, bt)
    c = Cue('tome-of-oblivion', g(0) + 3.6, 404, B)
    for s in U['stages']:
        c.mark(s['frame'] / FPS, 'stage: ' + s['id'])
    for ln in U['lines']:
        c.mark(ln['frame'] / FPS, 'line: ' + ln['text'])
    c.mark(g(0), 'impact')
    first = -int(U['impact'] // bt)                                       # the first beat on the clock (-6)
    # the summons: a low gavel, the bass holding D, a dark horn chord (under "Class is now in session.")
    t = g(first)
    c.perc(t, 'taiko', 0.7, jitter=0); c.note(t, 'timp', 'D2', 3.0, 0.72, jitter=0); c.perc(t, 'gong', 0.4, dur=6)
    c.note(t, 'piano', 'D1', 3.0, 0.7)
    c.note(t, 'cb_sus', 'D2', g(-1) - t, 0.48, attack=0.05, release=0.3)
    c.note(t, 'tuba_sus', 'D2', g(first + 2) - t, 0.42, attack=0.1, release=0.4)
    c.chord(t, 'hn_sus', ms('D3 A3 D4 F4'), g(first + 2) - t, 0.4, attack=0.2, release=0.4)
    c.chord(t, 'vln_trem', ms('D5 F5'), g(-4) - t, 0.28, attack=0.4, release=0.4)
    # the frame (beat -5): the pulse begins, low and dark
    for i in range(int((-1 - (first + 1)) * 2)):
        tt = g(first + 1) + i * B / 2
        b = first + 1 + i / 2
        ch = 'Dm' if b < -3 else ('Bb' if b < -2 else 'A')
        c.note(tt, 'cb_spic', bass(ch), B * .45, [0.8, .56, .56, .76, .56, .56, .76, .6][i % 8])
        c.note(tt, 'vc_spic', bass(ch) + 12, B * .45, [0.76, .5, .5, .7, .5, .5, .7, .56][i % 8])
    for b in range(first + 1, -1):
        ch = 'Dm' if b < -3 else ('Bb' if b < -2 else 'A')
        c.perc(g(b), 'taiko', 0.74 + 0.04 * (b - first)); c.perc(g(b + 0.75), 'drum_lo', 0.5)
        r = bass(ch) + 12
        while r > m('F#3'):
            r -= 12
        c.note(g(b), 'timp', r, 2.0, 0.7)
    # the motif, compressed into the lecture rhythm, dark in the horns: D A | G F E F (the orbit, over Bb) | G# A
    t = g(-4)
    for b, n, d in ((0, 'D4', .5), (.5, 'A4', .5), (1, 'G4', .25), (1.25, 'F4', .25), (1.5, 'E4', .25),
                    (1.75, 'F4', .25), (2, 'G#4', .5)):
        c.note(t + b * B, 'hn_stac', m(n) - 12, d * B * .95, 0.84, players=3)
        c.note(t + b * B, 'vc_spic', n, d * B * .95, 0.66)
        c.note(t + b * B, 'vla_spic', n, d * B * .95, 0.5)
    c.chord(g(-3), 'tbn_sus', ms('Bb2 D3 F3'), B * .95, 0.62, players=2, attack=0.03, release=0.2)
    c.note(g(-3), 'tuba_sus', 'Bb1', B * .95, 0.58, attack=0.03, release=0.2)
    # the fall: A held in the horns, timpani roll, rising tremolo, snare roll, swell and riser into the impact
    span = g(0) - g(-1.5)
    c.note(g(-1.5), 'hn_sus', 'A3', span - 0.02, 0.8, players=3, attack=0.03, release=0.05)
    c.note(g(-1.5), 'vc_sus', 'A4', span - 0.02, 0.66, attack=0.03, release=0.05)
    c.note(g(-1.5), 'tpt_sus', 'A5', span - 0.02, 0.6, players=2, attack=span * 0.8, release=0.05)
    c.chord(g(-2), 'tbn_sus', ms('A2 C#3 E3'), g(0) - g(-2) - 0.02, 0.7, players=2, attack=g(0) - g(-2) - 0.1,
            release=0.05)
    c.note(g(-2), 'tuba_sus', 'A1', g(0) - g(-2) - 0.02, 0.66, attack=g(0) - g(-2) - 0.1, release=0.05)
    c.note(g(-2), 'timp_roll', 'A2', g(0) - g(-2) - 0.02, 0.9, attack=g(0) - g(-2) - 0.06, release=0.03)
    c.chord(g(-2), 'vln_trem', ms('A4 C#5 E5 A5'), g(0) - g(-2), 0.66, attack=g(0) - g(-2) - 0.05, release=0.03)
    c.roll(g(-1), g(0), 'snare', 0.3, 0.95)
    c.swell(g(0), g(0) - g(-2.5), gain=0, after=0.3)
    c.riser(g(0), g(0) - g(-2.5), midi='A4', gain=0)
    # the impact: D minor, everything, the motif's D on top; then it releases with the shot (a held ring)
    tutti_hit(c, g(0), 'Dm', 1.0, 'button', hold=2.4, top='D6', gong=0.9)
    c.note(g(0), 'hn_sus', 'D5', 2.0 * B, 0.85, players=3, attack=0.02, release=0.9)
    c.note(g(0), 'cb_sus', 'D2', 4 * B, 0.55, attack=0.02, release=1.2)
    c.note(g(0), 'tuba_sus', 'D1', 3 * B, 0.5, attack=0.02, release=1.2)
    c.note(g(2), 'timp', 'D2', 3.0, 0.5)                                      # a last, soft stroke under "return"
    c.auto('ALL', [[0, 0], [g(0) + 2.2, 0], [c.length - 0.02, -40]])
    return c, ult_extra(U, bt, c, g, resume_beat=max(2, math.ceil((U['end'] + 30 - U['impact']) / bt)))


def compose_exam(T):
    U = T['ultimates']['the-final-examination']
    bt = T['intro']['beat']
    B = bt / FPS
    g = ult_grid(U, bt)
    tag_b = 5
    c = Cue('the-final-examination', g(tag_b + 1) + 2.4, 505, B)
    for s in U['stages']:
        c.mark(s['frame'] / FPS, 'stage: ' + s['id'])
    for ln in U['lines']:
        c.mark(ln['frame'] / FPS, 'line: ' + ln['text'])
    c.mark(g(0), 'impact')
    # the bell: the exam begins (G minor, struck high)
    c.chord(0.0, 'glock', ms('G6 D7'), 2.0, 0.75, jitter=0)
    c.chord(0.0, 'piano', ms('G5 D6 G6'), 2.5, 0.55, jitter=0)
    c.perc(0.0, 'susp', 0.45, dur=3.0, jitter=0)
    c.note(0.0, 'timp', 'G2', 3.0, 0.62, jitter=0)
    first = -int(U['impact'] // bt)                                       # -4 (frame 20)
    # the clock: crotchets, quavers, semiquavers, then sextuplets: it speeds up into the grading
    rates = {first: 1, first + 1: 2, first + 2: 4, first + 3: 6}
    for b in range(first, 0):
        r = rates.get(b, 6)
        for k in range(r):
            c.perc(g(b) + k * B / r, 'woodblock', 0.55 + 0.1 * (b - first) / 3 + (0.08 if k == 0 else 0), dur=0.4)
    # the stern ground: G pedal in the low strings, horns in G minor, Eb, then D major (the grading)
    harm = {first: 'Gm', first + 1: 'Gm', first + 2: 'Eb', first + 3: 'D'}
    for b in range(first, 0):
        ch = harm[b]
        lo = {'Gm': m('G1'), 'Eb': m('Eb2'), 'D': m('D2')}[ch]
        for i in range(2 if b < first + 2 else 4):
            per = 2 if b < first + 2 else 4
            c.note(g(b) + i * B / per, 'cb_spic', lo, B / per * .9, 0.7 + 0.05 * (b - first))
            c.note(g(b) + i * B / per, 'vc_spic', lo + 12, B / per * .9, 0.66 + 0.05 * (b - first))
        c.perc(g(b), 'taiko', 0.66 + 0.06 * (b - first))
        r = lo + 12
        while r > m('F#3'):
            r -= 12
        c.note(g(b), 'timp', r, 2.0, 0.66 + 0.05 * (b - first))
        tones = {'Gm': ms('G3 Bb3 D4'), 'Eb': ms('G3 Bb3 Eb4'), 'D': ms('F#3 A3 D4')}[ch]
        c.chord(g(b), 'hn_sus', tones, B * .97, 0.52 + 0.07 * (b - first), players=2, attack=0.04, release=0.15)
        c.chord(g(b), 'tbn_sus', [x - 12 for x in tones[:2]], B * .97, 0.48 + 0.07 * (b - first), players=2,
                attack=0.04, release=0.15)
    c.chord(g(-1), 'tpt_sus', ms('F#4 A4 D5'), B - 0.02, 0.6, attack=B * .8, release=0.03)
    c.chord(g(-1), 'vln_trem', ms('D5 F#5 A5'), B, 0.6, attack=B * .9, release=0.03)
    c.note(g(-1), 'timp_roll', 'D2', B - 0.02, 0.85, attack=B * .9, release=0.03)
    c.roll(g(-1), g(0), 'snare', 0.35, 0.95)
    c.swell(g(0), g(0) - g(-2), gain=0, after=0.3)
    c.riser(g(0), g(0) - g(-2), midi='D5', gain=-1)
    # collapse: G minor, all of it ("Unfortunately, you have failed.")
    tutti_hit(c, g(0), 'Gm', 1.0, 'button', hold=2.0, top='D6', gong=0.75)
    c.note(g(0), 'cb_sus', 'G1', 4 * B, 0.5, attack=0.02, release=1.2)
    # the tag, after the line: the lecture's wink and conclusion in G (F# G | G), light and dry: cheek
    for b, n, d, v in ((tag_b, 'F#5', .25, 0.62), (tag_b + .25, 'G5', .25, 0.6), (tag_b + .5, 'D6', .5, 0.7),
                       (tag_b + 1, 'G6', .5, 0.8)):
        c.note(g(b), 'vln_pizz', n, d * B, v); c.note(g(b), 'piano', n, 0.4, v * 0.7)
        if b == tag_b + 1:
            c.note(g(b), 'glock', 'G6', 1.2, 0.7); c.perc(g(b), 'woodblock', 0.5, dur=0.4)
    c.mark(g(tag_b), 'tag (the lecture wink)')
    c.auto('ALL', [[0, 0], [g(0) + 2.2, 0], [g(tag_b) - 0.1, -10], [g(tag_b) - 0.05, 0], [c.length - 0.02, -40]])
    c.auto('hn_sus', [[0, 0], [g(0) + 0.6, 0], [g(tag_b), -14]])
    c.auto('tpt_sus', [[0, 0], [g(0) + 0.6, 0], [g(tag_b), -14]])
    return c, ult_extra(U, bt, c, g, resume_beat=tag_b + 2)


def compose_theory(T):
    U = T['ultimates']['the-theory-of-everything']
    bt = T['intro']['beat']
    B = bt / FPS
    g = ult_grid(U, bt)
    c = Cue('the-theory-of-everything', g(0) + 3.8, 606, B)
    stages = {s['id']: s['frame'] for s in U['stages']}
    for s in U['stages']:
        c.mark(s['frame'] / FPS, 'stage: ' + s['id'])
    for ln in U['lines']:
        c.mark(ln['frame'] / FPS, 'line: ' + ln['text'])
    c.mark(g(0), 'impact')
    first = -int(U['impact'] // bt)                                       # -5 (frame 14)
    conv = stages.get('convergence', U['impact'] - 6) / FPS
    # suspension: D Lydian shimmer, arpeggios in glockenspiel and piano over open fifths
    arp = ms('D5 A5 E6 G#6 A6 E6 G#5 A5')
    for b in range(first, -2):
        for k in range(4):
            n = arp[(4 * (b - first) + k) % len(arp)]
            c.note(g(b) + k * B / 4, 'glock' if k % 2 == 0 else 'piano', n, 0.8, 0.45 + 0.04 * (b - first))
    c.chord(0.0, 'vln_trem', ms('A5 E6'), g(-2), 0.3, attack=0.6, release=0.5)
    c.chord(0.0, 'hn_sus', ms('D3 A3'), g(-3), 0.34, attack=0.6, release=0.4)
    c.note(0.0, 'cb_sus', 'D2', g(0) - 0.12, 0.38, attack=0.8, release=0.05)
    # the framework: a pulse enters
    for b in range(first + 1, 0):
        per = 2 if b < -2 else 4
        for i in range(per):
            if g(b) + i * B / per >= conv - 0.01:
                break
            c.note(g(b) + i * B / per, 'cb_spic', 'D2', B / per * .9, 0.6 + 0.06 * (b - first))
            c.note(g(b) + i * B / per, 'vc_spic', 'D3', B / per * .9, 0.56 + 0.06 * (b - first))
        c.perc(g(b), 'taiko', 0.56 + 0.07 * (b - first))
        c.note(g(b), 'timp', 'D2', 2.0, 0.55 + 0.06 * (b - first))
    # the cosmic form of the motif in the horns: D A | G# F# E F# | G# A (the wink is the scale's own #4)
    t = g(-3)
    for b, n, d in ((0, 'D4', .5), (.5, 'A4', .5), (1, 'G#4', .25), (1.25, 'F#4', .25), (1.5, 'E4', .25),
                    (1.75, 'F#4', .25), (2, 'G#4', .5)):
        c.note(t + b * B, 'hn_stac' if d < .5 else 'hn_sus', m(n) - 12, d * B * .95, 0.8, players=3,
               **({'attack': 0.03, 'release': 0.2} if d >= .5 else {}))
        c.note(t + b * B, 'vc_spic' if d < .5 else 'vc_sus', n, d * B * .95, 0.64,
               **({'attack': 0.03, 'release': 0.2} if d >= .5 else {}))
    # the equation: spiccato sixteenths climbing the Lydian scale
    eq = stages.get('equation', U['impact'] - 42) / FPS
    lyd = ms('D4 E4 F#4 G#4 A4 B4 C#5 D5 E5 F#5 G#5 A5 B5 C#6 D6')
    k = 0
    tt = eq
    while tt < conv - 0.02:
        c.note(tt, 'vln_spic', lyd[min(k, len(lyd) - 1)], B * .22, 0.55 + 0.02 * k)
        c.note(tt, 'vla_spic', lyd[min(k, len(lyd) - 1)] - 12, B * .22, 0.48 + 0.02 * k)
        tt += B / 4
        k += 1
    # the lift, and a breath at convergence: everything stops, then the release
    c.note(g(-1.5), 'hn_sus', 'A3', conv - g(-1.5) - 0.01, 0.82, players=3, attack=0.03, release=0.02)
    c.note(g(-1.5), 'vc_sus', 'A4', conv - g(-1.5) - 0.01, 0.66, attack=0.03, release=0.02)
    c.chord(g(-2), 'tbn_sus', ms('A2 C#3 E3'), conv - g(-2) - 0.01, 0.7, players=2, attack=conv - g(-2) - 0.1,
            release=0.02)
    c.note(g(-2), 'timp_roll', 'A2', conv - g(-2) - 0.01, 0.9, attack=conv - g(-2) - 0.06, release=0.02)
    c.roll(g(-1), conv - 0.01, 'snare', 0.3, 0.9)
    c.riser(conv, conv - g(-2.5), midi='A4', gain=0)
    c.swell(conv, conv - g(-2.5), gain=0, after=0.02)
    # the release: D major with G# on top (Lydian), the whole band; held through "Proof complete."
    tutti_hit(c, g(0), 'D', 1.0, 'button', hold=3.0, top='A5', gong=0.8)
    c.note(g(0), 'tpt_sus', 'G#5', 3 * B, 0.66, players=1, attack=0.02, release=1.0)
    c.chord(g(0), 'vln_trem', ms('G#5 A5 D6'), 4 * B, 0.66, attack=0.02, release=1.2)
    c.chord(g(0), 'glock', ms('D7 G#6'), 2.0, 0.7)
    c.note(g(0), 'cb_sus', 'D2', 4 * B, 0.55, attack=0.02, release=1.2)
    for k2, n in enumerate(ms('A6 G#6 E6 D6 A5')):                           # the proof: a falling sparkle
        c.note(g(1) + k2 * B / 4, 'glock', n, 1.0, 0.5 - 0.04 * k2)
    c.auto('ALL', [[0, 0], [g(0) + 2.4, 0], [c.length - 0.02, -40]])
    return c, ult_extra(U, bt, c, g, resume_beat=max(2, math.ceil((U['end'] + 30 - U['impact']) / bt)))


# ---------------------------------------------------------------------------------------------- the result

def compose_victory(T):
    V = T['victory']
    bt = T['intro']['beat']
    B = bt / FPS
    land = V['land']
    g = lambda b: (land + b * bt) / FPS                                         # noqa: E731
    c = Cue('victory', g(4) + 3.6, 707, B)
    c.mark(g(0), 'BGS lands'); c.mark(V['reading'] / FPS, 'reading')
    # a pickup into his landing: a timpani run and snare
    for k in range(4):
        c.note(g(-1 + k * 0.25), 'timp', 'A2', 1.0, 0.5 + 0.08 * k)
    c.roll(g(-1), g(0), 'snare', 0.3, 0.75)
    c.swell(g(0), g(0) - 0.02, gain=-3, after=0.3)
    # the motif resolved in the brass: D A | G F# E F# | G# A | D, harmonised D - G - E - A - D (major)
    tutti_hit(c, g(0), 'D', 0.95, 'big', hold=0.0, top='D5', gong=0.5)
    harm = [(0, 'D'), (1, 'G'), (2, 'E'), (2.5, 'A'), (3, 'D')]
    for b, n, d in ((0, 'D', .5), (.5, 'A', .5), (1, 'G', .25), (1.25, 'F#', .25), (1.5, 'E', .25),
                    (1.75, 'F#', .25), (2, 'G#', .5), (2.5, 'A', .5)):
        for inst, octv, v, pl in (('tpt_stac', 5, 0.9, 2), ('hn_stac', 3, 0.9, 3), ('vln_spic', 5, 0.7, 1),
                                  ('vc_spic', 4, 0.7, 1)):
            c.note(g(b), inst, '%s%d' % (n, octv), d * B * 0.95, v, players=pl)
    for b, ch in harm[1:-1]:
        c.chord(g(b), 'tbn_stac', voicing(ch, 'A2', 'F#3', top=2), B * .45, 0.82, players=2)
        c.note(g(b), 'tuba_stac', bass(ch), B * .45, 0.8)
        c.note(g(b), 'cb_spic', bass(ch), B * .45, 0.8)
        c.note(g(b), 'vc_spic', bass(ch) + 12, B * .45, 0.75)
        c.perc(g(b), 'taiko', 0.7)
    # the conclusion: D major, held, on his reading
    t = g(3)
    tutti_hit(c, t, 'D', 1.0, 'big', hold=5.0, top='D6', gong=0.6, sub=True)
    c.note(t, 'tpt_sus', 'D6', 4 * B, 0.75, players=2, attack=0.02, release=1.0)
    c.note(t, 'hn_sus', 'D5', 5 * B, 0.85, players=3, attack=0.02, release=1.2)
    c.chord(t, 'vln_sus', ms('F#5 A5 D6'), 5 * B, 0.66, attack=0.03, release=1.2)
    c.note(t + B, 'timp_roll', 'D2', 3 * B, 0.6, attack=0.1, release=0.8)
    c.note(t, 'glock', 'D7', 1.5, 0.7)
    c.auto('ALL', [[0, 0], [t + 2.4, 0], [c.length - 0.02, -40]])
    return c, {'landFrame': land}


def compose_defeat(T):
    """Deflated, not comic. The rival's motif has the last word, quietly, in the low strings; BGS's motif comes back
    tired on a solo horn, half as fast again, over a falling lament bass (D C Bb A), and stops on E over A minor: the
    argument with no conclusion. A very quiet low D minor closes it. Soft dynamics throughout (the soft sample layers
    are darker), no gong, no brass fanfare."""
    bt = T['intro']['beat']
    B = bt / FPS
    D = 1.5 * B                                                                 # the tired beat (85.7 BPM)
    c = Cue('defeat', 8.6, 808, B)
    g = lambda b: 0.1 + b * B                                                   # noqa: E731
    # the rival's motif, low and quiet: it has the last word
    for b, n, d, v in ((0, 'Bb2', 1, 0.5), (1, 'Bb2', 1, 0.46), (2, 'A2', 2, 0.5)):
        c.note(g(b), 'vc_sus', n, d * B * .95, v, attack=0.05, release=0.5)
        c.note(g(b), 'cb_sus', m(n) - 12, d * B * .95, v * 0.9, attack=0.05, release=0.5)
        c.note(g(b), 'tbn_sus', n, d * B * .95, v * 0.62, players=1, attack=0.08, release=0.5)
    c.note(g(0), 'cb_sus', 'D2', 4 * B, 0.36, attack=0.15, release=1.2)
    c.note(g(0), 'timp_roll', 'D2', 2 * B, 0.4, attack=0.05, release=0.6)
    c.note(g(0), 'timp', 'D2', 2.5, 0.42)
    c.note(g(2), 'vln_sus', 'Eb5', 2 * B, 0.22, attack=0.3, release=0.6)         # a thin semitone above the D
    # BGS's motif, deflated: a solo horn, slow, D A G F E, over a falling bass; it stops on E
    h0 = g(4)
    hd = lambda b: h0 + b * D                                                   # noqa: E731
    for b, n, d, v in ((0, 'D3', 1, 0.46), (1, 'A3', 1.5, 0.48), (2.5, 'G3', .5, 0.42), (3, 'F3', 1, 0.4),
                       (4, 'E3', 2.4, 0.36)):
        c.note(hd(b), 'hn_sus', n, d * D * .97, v, players=1, attack=0.08, release=0.7)
    for b, d, bass_n, upper, v in ((0, 1, 'D2', 'D3 F3', 0.34), (1, 1.5, 'C2', 'C3 E3', 0.32),
                                   (2.5, 1.5, 'Bb1', 'Bb2 D3', 0.3), (4, 2.4, 'A1', 'A2 C3', 0.28)):
        c.note(hd(b), 'cb_sus', bass_n, d * D, v, attack=0.25, release=0.8)
        c.chord(hd(b), 'vc_sus', ms(upper), d * D, v * 0.9, attack=0.3, release=0.8)
    c.chord(hd(1), 'vln_sus', ms('E4 A4'), 3 * D, 0.2, attack=0.6, release=0.8)
    c.chord(hd(4), 'vln_sus', ms('A4 C5'), 2.4 * D, 0.18, attack=0.6, release=1.0)    # E over A minor: a question
    # the end: a very quiet low D minor and a soft timpani stroke
    te = hd(6.4)
    c.chord(te, 'vc_sus', ms('D2 A2 F3'), 1.6, 0.3, attack=0.35, release=1.2)
    c.note(te, 'cb_sus', 'D2', 1.6, 0.32, attack=0.35, release=1.2)
    c.note(te, 'timp', 'D2', 2.5, 0.32)
    c.mark(g(0), 'rival motif'); c.mark(h0, 'BGS motif, deflated'); c.mark(te, 'low D minor')
    c.auto('ALL', [[0, 0], [te + 1.0, 0], [c.length - 0.02, -40]])
    return c, {}


# ---------------------------------------------------------------------------------------------- main

COMPOSERS = {'intro': compose_intro, 'fight': compose_fight, 'loop': compose_loop,
             'tome-of-oblivion': compose_tome, 'the-final-examination': compose_exam,
             'the-theory-of-everything': compose_theory, 'victory': compose_victory, 'defeat': compose_defeat}


def timing(path=None):
    if path:
        return json.load(open(path))
    out = subprocess.run(['node', os.path.join(HERE, 'game_timing.mjs')], check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'audio', 'gen', 'score', 'events'))
    ap.add_argument('--timing')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    T = timing(a.timing)
    os.makedirs(a.out, exist_ok=True)
    json.dump(T, open(os.path.join(a.out, 'timing.json'), 'w'), indent=1)
    only = set(filter(None, a.only.split(',')))
    for name, fn in COMPOSERS.items():
        if only and name not in only:
            continue
        c, extra = fn(T)
        d = c.data(extra)
        json.dump(d, open(os.path.join(a.out, name + '.json'), 'w'), indent=0)
        print('%-26s %6.2f s %5d notes %3d beds' % (name, c.length, len(c.events), len(c.beds)))
        problems = check_bank(d)
        if problems:
            sys.exit('%s: %s' % (name, '; '.join(problems)))


def check_bank(d, path=os.path.join(ROOT, 'audio', 'score', 'bank', 'bank.json')):
    """every instrument a cue plays is in the bank, and every pitched note is within 3 semitones of a sample"""
    if not os.path.exists(path):
        return []
    B = json.load(open(path))['instruments']
    out = set()
    for e in d['events'] + d.get('beds', []):
        spec = B.get(e['inst'])
        if spec is None:
            out.add('no instrument %s in the bank' % e['inst'])
            continue
        keys = [int(k) for k in spec.get('samples', {})]
        if keys and e.get('midi') is not None and min(abs(k - e['midi']) for k in keys) > 3:
            out.add('%s %d is out of its range' % (e['inst'], e['midi']))
    return sorted(out)


if __name__ == '__main__':
    main()
