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
SCRATCH = os.environ.get('SCORE_SCRATCH', '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/score')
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
    'synth_bass': (-12, 0.0), 'hybrid_hit': (-8, 0.0), 'hat': (-24, 0.22), 'kick': (-6, 0.0),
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


UNPITCHED = {'taiko', 'bdrum', 'drum_lo', 'snare', 'crash', 'susp', 'gong', 'woodblock', 'hat'}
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
        self.dips = []
        self.part = None                      # 'release': what follows an ultimate's hit stop (its own file)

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
            self._add(ev)

    def _add(self, ev, beds=False):
        if self.part:
            ev['part'] = self.part
        (self.beds if beds else self.events).append(ev)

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
        self._add(ev, beds=True)

    def riser(self, end, dur, midi=62, gain=0.0, **kw):
        self._add(dict({'t': round(end - dur, 5), 'dur': round(dur, 4), 'inst': 'riser', 'midi': m(midi),
                        'vel': 1.0, 'gain_db': MIX['riser'][0] + gain, 'pan': 0.0}, **kw))

    def sub_hit(self, t, midi, length=1.4, gain=0.0, drop=12.0):
        self._add({'t': round(t, 5), 'dur': length, 'inst': 'sub_hit', 'midi': m(midi), 'vel': 1.0,
                   'gain_db': MIX['sub_hit'][0] + gain, 'pan': 0.0, 'drop': drop})

    def roll(self, t0, t1, inst, v0, v1, rate=8, **kw):
        """a roll built of single strokes, `rate` per beat (8 = 32nds), crescendo v0 -> v1"""
        n = max(1, int(round((t1 - t0) / (self.B / rate))))
        for i in range(n):
            k = i / max(1, n - 1)
            self.perc(t0 + i * self.B / rate, inst, v0 + (v1 - v0) * k ** 1.3, dur=0.6, jitter=0.003, **kw)

    def auto(self, inst, points):
        au = {'inst': inst, 'points': [[round(a, 4), b] for a, b in points]}
        if self.part:
            au['part'] = self.part
        self.automation.append(au)

    def dip(self, t, depth, pre, inn=0.02, out=0.008, back=0.002, inst='ALL'):
        """a stop-down into a hit on t: `inst` (a group, or ALL: the whole mix and its room) falls `depth` dB over
        `inn` s, ending `pre` s before t, holds, and is back by t - back (the hit is heard against near silence)"""
        self.dips.append((inst, [(t - pre - inn, 0.0), (t - pre, -depth), (t - out, -depth), (t - back, 0.0)]))

    def hole(self, t, depth, length, inn=0.012, out=0.12, inst='ALL'):
        """room left after t for an effect: `inst` falls `depth` dB within `inn` s after t, holds `length` s,
        and comes back over `out` s"""
        self.dips.append((inst, [(t, 0.0), (t + inn, -depth), (t + length, -depth), (t + length + out, 0.0)]))

    def _automation(self):
        """the automation with the dips and holes folded in: per group, its own curve plus the deepest dip there"""
        out, groups = [], {}
        for au in self.automation:
            if au.get('part'):
                out.append(au)                                  # a part's own automation, on its own clock
                continue
            groups.setdefault(au['inst'], []).extend(au['points'])
        for inst, _ in self.dips:
            groups.setdefault(inst, [])
        for inst, base in groups.items():
            mine = [p for i, p in self.dips if i == inst]
            if not mine:
                out.append({'inst': inst, 'points': sorted(base)})
                continue
            ts = sorted({round(a, 4) for a, _ in base} | {round(a, 4) for p in mine for a, _ in p} | {0.0})
            bt = sorted(base)
            vals = []
            for t in ts:
                b = float(np.interp(t, [a for a, _ in bt], [v for _, v in bt])) if bt else 0.0
                d = min(float(np.interp(t, [a for a, _ in p], [v for _, v in p], left=0.0, right=0.0)) for p in mine)
                vals.append([t, round(b + d, 2)])
            out.append({'inst': inst, 'points': vals})
        return out

    def data(self, extra=None):
        d = {'name': self.name, 'sr': 48000, 'length_s': round(self.length, 4), 'seed': self.seed,
             'events': sorted(self.events, key=lambda e: e['t']), 'beds': self.beds, 'automation': self._automation(),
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


def timp_note(root):
    """the timpani's pitch for a root: in the drums' octave (D2 - F#3)"""
    tp = root + 12
    while tp > m('F#3'):
        tp -= 12
    while tp < m('D2'):
        tp += 12
    return tp


def cut_hit(c, t, root, vel=0.9, brass=None, crack=0.8, crash=False, timp=True):
    """the hit on a picture cut: taiko, bass drum, snare crack, a designed hit and the timpani on t, low strings on
    the root, `brass` (a list of notes) stabbed in trombones and tuba. Every part starts on its attack (the renderer
    moves each note earlier by the time its recording takes to speak)."""
    root = m(root)
    c.perc(t, 'taiko', vel, jitter=0)
    c.perc(t, 'bdrum', vel * 0.85, jitter=0)
    c.perc(t, 'snare', vel * 0.72, jitter=0)
    c.note(t, 'hybrid_hit', root - 12 if root >= m('C3') else root, 1.0, vel, jitter=0, crack=crack)
    if timp:
        c.note(t, 'timp', timp_note(root), 2.5, vel * 0.92, jitter=0)
    c.note(t, 'cb_spic', root, c.B * .4, vel * 0.92, jitter=0.002)
    c.note(t, 'vc_spic', root + 12, c.B * .4, vel * 0.88, jitter=0.002)
    if brass:
        lo = [n for n in brass]
        c.chord(t, 'tbn_stac', lo, c.B * .36, vel, players=2, jitter=0.002)
        c.note(t, 'tuba_stac', min(lo) - 12, c.B * .36, vel * 0.92, jitter=0.002)
    if crash:
        c.perc(t, 'crash', vel * 0.62 * crash, dur=3.5)


def pickup(c, t, vel=0.6, low=True):
    """a fill into a cut, on the rush beat: a snare drag (two grace strokes and the stroke) and a low drum"""
    c.perc(t - 0.05, 'snare', vel * 0.45, jitter=0, dur=0.4)
    c.perc(t - 0.026, 'snare', vel * 0.55, jitter=0, dur=0.4)
    c.perc(t, 'snare', vel * 0.85, jitter=0, dur=0.6)
    if low:
        c.perc(t, 'drum_lo', vel * 0.9, jitter=0)


# ---------------------------------------------------------------------------------------------- the intro

CUT_DIP = (8.0, 0.16)                  # every cut: the whole mix 8 dB down for the 160 ms before it (a stop-down)
HERO_DIP = (11.0, 0.16)                # the hero shots and the banter's drop: the lift before them stops short, 11 dB down
CALL_DIP = (14.0, 0.17)                # the booms (the two cards, VERSUS, ROUND, FIGHT): the build stops short, 14 dB down
SNAP_DIP = (5.0, 0.05)                 # every snap: a 50 ms breath before it, 5 dB, so its attack reads in a full bar
INTRO_PHASES = ('bgs', 'rival', 'faceoff', 'banter', 'versus', 'round', 'fight')


def compose_intro(T):
    """Every cut is a hit (a drum, a designed hit, low brass) heard against a short stop-down; every snap has its own
    short attack; the paper rushes are drum pickups on the half beat before the cut, so nothing swells across a cut.

    Two entrances come first, twelve beats each, and the same music serves every pairing, so nothing in them is one
    fighter's own: the arrival (a hit, then tension: a tremolo, a pulse and a low line that climbs a fourth to the
    insert), the insert (the dominant, an accent on the detail, a one-beat lift), the hero shot (the big hit and a
    three-note call whose last note lands on the gesture) and the card (the boom, the name's hit a beat later, a tail
    that hands over). The player's is D Dorian and bright (cellos and horns, a call that climbs to the octave, G major
    on the gesture, D major on the card); the opponent's answers it in D Phrygian (the hybrid pulse, trombones and
    tuba, a gong, the tremolo a semitone up on the second shot, the call bent to E-flat, D minor on the card).
    Then the face-off (the two leading notes meet on the dominant), the exchange (a question in horns over cellos, a
    reply in trombones over the hybrid pulse, the climb again, four times as fast, for the demonstration, one dry hit
    on the drop and the music stops dead until the pickup into VERSUS) and the calls: VERSUS (B-flat), ROUND (A) and
    FIGHT (D), the score's motif in the brass, FIGHT the biggest hit."""
    I = T['intro']
    bt = I['beat']
    f = lambda fr: fr / FPS                                                         # noqa: E731
    B = bt / FPS
    cues = I['cues']
    P = {p['id']: (p['start'], p['end']) for p in I['phases']}
    missing = [p for p in INTRO_PHASES if p not in P]
    at = lambda k: [q['at'] for q in cues if q['kind'] == k]                        # noqa: E731
    drums, booms, snaps, rushes, halts = at('drum'), at('boom'), at('snap'), at('rush'), at('halt')
    if missing or len(booms) < 5 or not halts:
        sys.exit('compose_intro: written for two entrances (a boom on each card), a face-off, the exchange with its '
                 'halt, and VERSUS, ROUND, FIGHT; the intro now has phases %s, %d booms, %d halts: rewrite the cue'
                 % (', '.join(p['id'] for p in I['phases']), len(booms), len(halts)))
    cuts = sorted(drums + booms)
    vs, rnd, fight = booms[-3:]
    c = Cue('intro', f(I['frames']) + 3.4, 101, B)
    for q in cues:
        c.mark(f(q['at']), '%s: %s' % (q['kind'], q.get('what', '')))
    within = lambda fr, ph: P[ph][0] <= fr < P[ph][1]                               # noqa: E731
    inside = lambda xs, ph: [x for x in xs if within(x, ph)]                        # noqa: E731
    next_cut = lambda fr: min([x for x in cuts if x > fr], default=None)            # noqa: E731
    stop = 0.13                                                                     # builds end this far before a hit

    def shape(ph):
        """an entrance's cuts: the arrival's (one, or two when it is cut again), the insert, the hero shot, the card"""
        card = inside(booms, ph)[0]
        d = [x for x in inside(drums, ph) if x < card]
        return d[:-2], d[-2], d[-1], card

    def steps(t0, t1, per):
        """(index, time) of every 1/per beat from t0 up to t1"""
        return [(i, t0 + i * B / per) for i in range(int(round((t1 - t0) / (B / per) - 1e-6)))]

    def crowded(t):
        """a short note here would sit in the stop-down before a cut"""
        nxt = min((f(x) for x in cuts if f(x) > t + 1e-6), default=None)
        return nxt is not None and nxt - t < CUT_DIP[1] + 0.01

    def low_pulse(t0, t1, root, lv=1.0, dark=False, grow=0.0):
        """the pulse under a shot: cellos in eighths, accented 3 + 3 + 2, over plucked basses (the player's); or the
        hybrid pulse, a synth bass in sixteenths with the semitone above on every other beat, over the double basses
        (the opponent's). `grow` adds to the level across the span (a crescendo)."""
        r = m(root)
        n = max(1, len(steps(t0, t1, 4)))
        if dark:
            for i, t in steps(t0, t1, 4):
                if crowded(t) and i % 4:
                    continue                                              # the stop-down before a cut stays clear
                v = lv + grow * i / n
                nb = r + 1 if i % 8 == 6 and r % 12 != 3 else r           # D to E-flat, A to B-flat: the grind
                c.note(t, 'synth_bass', nb, B * .2, [0.85, .5, .62, .5][i % 4] * v, jitter=0)
                if i % 2 == 0:
                    c.note(t, 'cb_spic', r, B * .4, [0.6, .42, .5, .42][(i // 2) % 4] * v)
        else:
            for i, t in steps(t0, t1, 2):
                v = lv + grow * 2 * i / n
                c.note(t, 'vc_spic', r + 12, B * .4, [0.55, .4, .4, .52, .4, .4, .52, .42][i % 8] * v)
                if i % 8 in (0, 3, 6):
                    c.note(t, 'cb_pizz', r, B * .8, 0.56 * v)

    def lift(t0, t1, top, lv=1.0, dark=False, riser=None, swell=True):
        """a build on the dominant from t0 that stops short at t1: A held in the brass and cellos, a timpani roll, a
        violin tremolo (`top`), a snare roll over its second half, sixteenths underneath; `riser`: its gain in dB"""
        span = t1 - t0
        a = span - 0.05 if swell else 0.02
        c.note(t0, 'tbn_sus', 'A2', span, 0.6 * lv, players=2, attack=a, release=0.04)
        c.note(t0, 'tuba_sus', 'A1', span, 0.56 * lv, attack=a, release=0.04)
        c.note(t0, 'hn_sus', 'A3', span, 0.64 * lv, players=2, attack=a, release=0.04)
        c.note(t0, 'vc_sus', 'A4', span, 0.52 * lv, attack=a, release=0.04)
        c.note(t0 + 0.02, 'timp_roll', 'A2', span - 0.02, 0.8 * lv, attack=span - 0.05, release=0.03)
        c.chord(t0, 'vln_trem', top, span, 0.58 * lv, attack=span - 0.05, release=0.03)
        c.roll(t0 + min(B / 2, span / 2), t1, 'snare', 0.22, 0.8 * lv)
        n16 = int(span / (B / 4))
        for i in range(n16):
            v = (0.5 + 0.4 * i / max(1, n16)) * lv
            if dark:
                c.note(t0 + i * B / 4, 'synth_bass', 'A1', B * .2, v, jitter=0)
            else:
                c.note(t0 + i * B / 4, 'cb_spic', 'A1', B * .2, v * 0.9)
                c.note(t0 + i * B / 4, 'vc_spic', 'A2', B * .2, v * 0.85)
        if riser is not None:
            c.riser(t1, span, midi='A4', gain=riser)

    def tick(t, on=True, notes='A4 D5'):
        """the player's snap: a woodblock, plucked violins, a spiccato viola third"""
        c.perc(t, 'woodblock', 0.75 if on else 0.6, dur=0.5, jitter=0, gain=4)
        c.chord(t, 'vln_pizz', ms(notes) if on else ms(notes)[-1:], B * .3, 0.7 if on else 0.6, jitter=0.002)
        c.chord(t, 'vla_spic', [n - 12 for n in ms(notes)], B * .35, 0.5)

    def blade(t, on=True):
        """the opponent's snap: a snare and a low drum, and on the beat a designed hit (a gesture cut with a blade)"""
        c.perc(t, 'snare', 0.85 if on else 0.7, jitter=0, gain=4)
        c.perc(t, 'drum_lo', 0.7 if on else 0.6, jitter=0)
        if on:
            c.note(t, 'hybrid_hit', 'D2', 0.6, 0.72, gain=-4, jitter=0, crack=1.0)

    def name_hit(t, tbn, root='D2', vel=0.86):
        """a name landing: taiko, timpani, snare and a designed hit on the root, the trombones' notes above it"""
        c.perc(t, 'taiko', vel, jitter=0); c.note(t, 'timp', timp_note(m(root)), 2.5, vel * 0.88, jitter=0)
        c.chord(t, 'tbn_stac', ms(tbn), B * .4, vel * 0.98, players=2)
        c.note(t, 'cb_spic', root, B * .4, vel * 0.93)
        c.perc(t, 'snare', vel * 0.93, jitter=0, gain=3)
        c.note(t, 'hybrid_hit', root, 0.8, vel * 0.93, gain=-3, jitter=0)

    entrances = {ph: shape(ph) for ph in ('bgs', 'rival')}
    bd = inside(drums, 'banter')                                          # the opener, the answer, the demonstration, the drop
    drop = halts[0]
    deep = {e[2] for e in entrances.values()} | {drop}

    # the stop-downs: every cut after the first is heard against near silence
    for x in cuts:
        if x == 0:
            continue
        depth, pre = CALL_DIP if x in booms else HERO_DIP if x in deep else CUT_DIP
        c.dip(f(x), depth, pre)
    for x in snaps:
        c.dip(f(x), SNAP_DIP[0], SNAP_DIP[1], inn=0.015, out=0.006, back=0.001)
    # the rushes: a drum pickup on the half beat before each cut (a reversed cymbal would swell across the cut)
    for r in rushes:
        nc = next_cut(r)
        if nc is None or nc - r > bt:
            continue
        if within(r, 'bgs'):
            pickup(c, f(r), 0.52, low=nc in deep or nc in booms or not within(nc, 'bgs'))
        elif within(r, 'banter') and nc < vs:
            pickup(c, f(r), 0.5, low=nc >= bd[2])
        else:
            pickup(c, f(r), 0.66)

    # ---- the two entrances
    def entrance(ph, dark):
        s, e = P[ph]
        arrive, insert, hero, card = entrances[ph]
        ts, ti, th, tc, te = f(s), f(insert), f(hero), f(card), f(e)
        # the arrival: a hit, the pulse, the haze (a tremolo that swells), a low line that climbs to the insert
        seq = arrive + [insert]
        for k, d in enumerate(arrive):
            again = k > 0 and dark                                        # the opponent's second shot: a step up
            cut_hit(c, f(d), 'Eb2' if again else 'D2', (0.9 if dark else 0.8) - 0.04 * k,
                    brass=ms('Bb2 Eb3') if again else ms('Bb2 D3') if dark else ms('D3 A3'),
                    crack=1.0 if dark else 0.6)
            if k == 0:
                c.note(f(d), 'piano', 'D1', 2.0, 0.66 if dark else 0.6)
                c.perc(f(d), 'gong' if dark else 'susp', 0.3 if dark else 0.42, dur=5.0)
            t0, t1 = f(d), f(seq[k + 1])
            low_pulse(t0, t1, 'Eb2' if again else 'D2', 1.0 + 0.1 * k, dark, grow=0.3)
            c.chord(t0, 'vln_trem', ms('Bb4 Eb5') if again else ms('A4 D5'), t1 - t0 - 0.02,
                    0.38 + 0.08 * k + (0.0 if dark else 0.03), attack=min(1.2, (t1 - t0) * 0.6), release=0.12)
        c.note(ts, 'cb_sus', 'D2', ti - ts, 0.46 if dark else 0.4, attack=0.05, release=0.3)
        La = (insert - s) / bt
        pos = [La - 3, La - 2, La - 1, La - 0.5, La]
        for k, n in enumerate(ms('D3 Eb3 F3 G3') if dark else ms('D3 E3 F3 G3')):
            t0, d = ts + pos[k] * B, (pos[k + 1] - pos[k]) * B * 0.98
            v = (0.52 if dark else 0.46) + 0.1 * k
            kw = {'attack': 0.06, 'release': 0.03 if k == 3 else 0.1}
            if dark:
                c.note(t0, 'tbn_sus', n, d, v, players=2, **kw); c.note(t0, 'tuba_sus', n - 12, d, v * 0.9, **kw)
            else:
                c.note(t0, 'hn_sus', n, d, v, players=2, **kw)
            c.note(t0, 'vc_sus', n, d, v * 0.9, **kw)
        for b in range(1, int(La)):                                       # a heartbeat on the beats between the cuts
            if s + b * bt not in cuts:
                c.perc(ts + b * B, 'taiko', (0.46 if dark else 0.4) + 0.08 * b)
        # the insert: the line arrives on the dominant, held (suspended, or under a tritone); the detail's accent
        cut_hit(c, ti, 'A1', 0.9 if dark else 0.82, brass=ms('A2 E3'), crack=0.9 if dark else 0.7)
        low_pulse(ti, th, 'A1', 0.9, dark)
        end = th - stop
        if dark:
            c.chord(ti, 'tbn_sus', ms('A2 E3'), end - ti, 0.5, players=2, attack=0.03, release=0.04)
            c.note(ti, 'tuba_sus', 'A1', end - ti, 0.46, attack=0.03, release=0.04)
        else:
            c.chord(ti, 'hn_sus', ms('E3 A3 D4'), end - ti, 0.44, players=2, attack=0.03, release=0.04)
            c.note(ti, 'vc_sus', 'A3', end - ti, 0.44, attack=0.03, release=0.04)
        c.chord(ti, 'vln_trem', ms('Bb4 E5') if dark else ms('A4 E5'), end - ti, 0.5, attack=end - ti - 0.05,
                release=0.03)
        for k, sn in enumerate(x for x in snaps if insert <= x < hero):
            if dark:
                blade(f(sn), k == 0)
                if k == 0:
                    c.note(f(sn), 'tbn_stac', 'Bb2', B * .4, 0.84, players=2)
                    c.note(f(sn), 'tuba_stac', 'Bb1', B * .4, 0.78)
            else:
                tick(f(sn), k == 0, 'E5 A5')
                if k == 0:
                    c.note(f(sn), 'glock', 'E7', 1.2, 0.62, jitter=0); c.note(f(sn), 'piano', 'A6', 1.0, 0.46)
                    c.chord(f(sn), 'hn_stac', ms('A3 E4'), B * .4, 0.74, players=2)
                    c.perc(f(sn), 'drum_lo', 0.62, jitter=0)
        l0 = max(ti, th - B)                                               # one beat of lift into the hero shot
        c.note(l0 + 0.02, 'timp_roll', 'A2', end - l0 - 0.02, 0.72, attack=end - l0 - 0.07, release=0.03)
        c.roll(th - B / 2, end, 'snare', 0.2, 0.7)
        # the hero shot: the haze blows off on the big hit; the call, its last note on the gesture
        if dark:                                                           # low and dark: no trumpets, no violins
            cut_hit(c, th, 'D2', 0.98, brass=ms('D3 A3'), crack=1.0, crash=0.8)
            c.perc(th, 'gong', 0.5, dur=6.0); c.sub_hit(th, 'D1', gain=-2.0)
            c.note(th, 'piano', 'D1', 2.0, 0.8); c.note(th, 'piano', 'D2', 2.0, 0.74)
            c.chord(th, 'hn_stac', ms('D3 F3 A3'), B * .6, 0.9, players=2)
            c.chord(th, 'vla_spic', ms('A3 D4'), B * .5, 0.8)
        else:
            tutti_hit(c, th, 'Dm', 0.9, 'cut', top='D5')
            c.note(th, 'hybrid_hit', 'D2', 1.0, 0.86, jitter=0, crack=0.7)
            c.perc(th, 'snare', 0.66, jitter=0)
        gest = [x for x in snaps if hero <= x < card]
        tg = f(gest[0]) if gest else th + B
        tl = max(tg, tc - B)                                               # where the lift into the card begins
        if dark:                                                           # D A E-flat: the fifth, then the semitone above the tonic
            call = [('tbn', 2, ms('D3 A3 Eb4'), 1.0), ('tuba', 1, ms('D2 A2 Eb3'), 0.9), ('hn', 3, ms('D3 A3 Bb3'), 0.9)]
            dbl = [('vc_spic', ms('D3 A3 Eb4'), 0.8), ('cb_spic', ms('D2 A2 Eb3'), 0.85)]
        else:                                                              # D A D: the fifth, then the octave
            call = [('tpt', 2, ms('D4 A4 D5'), 0.9), ('hn', 3, ms('D3 A3 D4'), 0.94)]
            dbl = [('vc_spic', ms('D3 A3 D4'), 0.8), ('vln_spic', ms('D5 A5 D6'), 0.72)]
        for k, t in enumerate((th, (th + tg) / 2, tg)):
            for inst, pl, ns, v in call:
                c.note(t, inst + '_stac', ns[k], B * .45, 0.9 * v, players=pl)
                if k == 2:
                    c.note(t + 0.03, inst + '_sus', ns[k], tl - t - 0.05, 0.8 * v, players=pl, attack=0.03, release=0.2)
            for inst, ns, v in dbl:
                c.note(t, inst, ns[k], B * .45, 0.88 * v)
        on = 'Eb/D' if dark else 'G'                                       # the gesture: the Phrygian second over D, or the Dorian fourth
        stab(c, tg, on, 0.86, size=0.8 if dark else 1.0)
        c.perc(tg, 'taiko', 0.8, jitter=0); c.note(tg, 'timp', timp_note(bass(on)), 2.5, 0.74, jitter=0)
        c.perc(tg, 'snare', 0.7, jitter=0, gain=3)
        if dark:
            c.note(tg, 'hybrid_hit', 'D2', 0.8, 0.8, gain=-3, jitter=0)
        else:
            c.note(tg, 'glock', 'D7', 1.2, 0.6, jitter=0)
        for sn in gest[1:]:                                                # the air is clear: a lighter stab
            stab(c, f(sn), 'Gm' if dark else 'A', 0.84, size=0.8, brass=False)
            c.perc(f(sn), 'drum_lo', 0.74, jitter=0); c.perc(f(sn), 'snare', 0.7, jitter=0, gain=3)
            if not dark:
                c.note(f(sn), 'glock', 'E7', 1.0, 0.55, jitter=0); c.perc(f(sn), 'susp', 0.4, dur=3.0)
        lift(tl, tc - stop, ms('A4 E5 Bb5') if dark else ms('A4 C#5 E5'), 1.0, dark, riser=-6, swell=False)
        # the card: the boom as it slams in (D major for the player, D minor and more gong for the opponent), the
        # name's hit a beat later, a tail that hands over
        if dark:
            tutti_hit(c, tc, 'Dm', 0.92, 'big', hold=0.9, top='F5', gong=0.62)
        else:
            tutti_hit(c, tc, 'D', 0.92, 'big', hold=0.9, top='A5', gong=0.36)
        c.note(tc, 'hybrid_hit', 'D2', 1.2, 0.95, jitter=0, crack=1.0 if dark else 0.8)
        names = [x for x in snaps if card <= x < e]
        for k, sn in enumerate(names):
            if k:                                                          # held: the entrance's own snap, light
                c.perc(f(sn), 'drum_lo', 0.7, jitter=0)
                if dark:
                    c.perc(f(sn), 'snare', 0.78, jitter=0, gain=4)
                else:
                    tick(f(sn), True, 'D5 A5'); c.note(f(sn), 'glock', 'D7', 1.0, 0.5, jitter=0)
                continue
            name_hit(f(sn), 'Bb2 Eb3' if dark else 'D3 A3')
            if dark:
                c.note(f(sn), 'tuba_stac', 'D2', B * .4, 0.8)
            else:
                c.chord(f(sn), 'tpt_stac', ms('A4 D5 F#5'), B * .4, 0.8); c.note(f(sn), 'glock', 'A6', 1.2, 0.55, jitter=0)
        t0 = f(names[-1]) if names else tc + B
        low_pulse(t0, te, 'D2', 0.8, dark)
        c.note(t0, 'cb_sus', 'D2', te - t0 - 0.02, 0.4, attack=0.1, release=0.2)
        if dark:
            c.chord(t0, 'vln_trem', ms('A4 D5'), te - t0 - 0.02, 0.38, attack=0.3, release=0.12)
        else:                                                              # the major third sinks to the minor: the hand-over
            mid = (t0 + te) / 2
            c.chord(t0, 'vln_trem', ms('F#5 A5'), mid - t0, 0.4, attack=0.2, release=0.15)
            c.chord(mid, 'vln_trem', ms('F5 A5'), te - mid - 0.02, 0.36, attack=0.1, release=0.12)

    entrance('bgs', False)
    entrance('rival', True)

    # ---- the face-off: the low B-flat falls to A as the G# rises to A: they meet on the dominant, then a one-beat
    # lift into the exchange
    s3, e3 = P['faceoff']
    fd = inside(drums, 'faceoff')
    if fd:
        t = f(fd[0])
        cut_hit(c, t, 'D2', 0.9, brass=ms('Bb2 D3'), crack=0.9)
        c.note(t, 'piano', 'D1', 2.0, 0.62)
        c.note(t + .5 * B, 'tbn_stac', 'Bb2', B * .4, 0.86, players=2)
        c.note(t + .5 * B, 'tuba_stac', 'Bb1', B * .4, 0.8)
    meet = f(fd[1]) if len(fd) > 1 else f(s3) + B
    up = meet - B / 2                                                 # the wink on the rush beat, then the cut
    c.note(up, 'hn_stac', 'G#3', B * .4, 0.8, players=2)
    c.note(up, 'vc_spic', 'G#4', B * .4, 0.68)
    c.note(up, 'vln_spic', 'G#5', B * .4, 0.62)
    cut_hit(c, meet, 'A1', 0.92, brass=ms('A2 E3'), crack=0.9)
    lift(meet, f(next_cut(fd[-1] if fd else s3)) - stop, ms('A4 E5 A5'), 0.9, True, swell=False)
    for s in inside(snaps, 'faceoff'):
        c.note(f(s), 'glock', 'E7', 1.2, 0.7, jitter=0); c.note(f(s), 'piano', 'A6', 1.0, 0.5)    # the glint
        c.perc(f(s), 'woodblock', 0.6, dur=0.4, jitter=0, gain=2)

    # ---- the exchange: silent subtitles, played straight until the drop. The opener: a question in horns and low
    # violins over the cellos' pulse. The answer (on the half beat): the hybrid pulse, the reply in trombones and
    # tuba, its E-flat on the snap. The demonstration: the entrances' climb four times as fast, in both colours, a
    # stab on its peak, a lift. The drop: one dry hit, and the music stops dead.
    to, ta, td, tx = (f(x) for x in bd[:4])
    bs = inside(snaps, 'banter')
    cut_hit(c, to, 'D2', 0.8, brass=ms('D3 A3'), crack=0.6)
    c.note(to, 'piano', 'D1', 2.0, 0.56)
    low_pulse(to, ta, 'D2', 1.0)
    c.note(to, 'cb_sus', 'D2', ta - to - 0.02, 0.38, attack=0.05, release=0.2)
    lean = next((f(x) for x in bs if to < f(x) < ta), to + B)
    for t0, t1, n in ((lean - B / 2, lean, 'D3'), (lean, lean + 1.5 * B, 'A3'), (lean + 1.5 * B, ta - 0.05, 'B3')):
        if t1 - t0 > 0.1:                                             # D, A, and the Dorian B left hanging
            c.note(t0, 'hn_sus', n, (t1 - t0) * 0.97, 0.5, players=2, attack=0.04, release=0.12)
            c.note(t0, 'vln_sus', m(n) + 12, (t1 - t0) * 0.97, 0.42, attack=0.05, release=0.12)
    for x in bs:
        if to < f(x) < ta:
            tick(f(x), (x - bd[0]) % bt == 0)
    cut_hit(c, ta, 'D2', 0.84, brass=ms('Bb2 D3'), crack=0.9)
    low_pulse(ta, td, 'D2', 0.9, True)
    c.note(ta, 'cb_sus', 'D2', td - ta - 0.02, 0.42, attack=0.05, release=0.2)
    land = next((f(x) for x in bs if ta < f(x) < td), ta + B)
    c.note(land - B / 2, 'tbn_stac', 'A2', B * .4, 0.8, players=2); c.note(land - B / 2, 'tuba_stac', 'A1', B * .4, 0.74)
    for t0, t1, n in ((land, land + B, 'Eb3'), (land + B, td - 0.05, 'D3')):    # A, E-flat! and down onto D
        if t1 - t0 > 0.1:
            c.note(t0, 'tbn_sus', n, (t1 - t0) * 0.97, 0.6, players=2, attack=0.03, release=0.12)
            c.note(t0, 'tuba_sus', m(n) - 12, (t1 - t0) * 0.97, 0.54, attack=0.03, release=0.12)
    for x in bs:
        if ta < f(x) < td:
            blade(f(x))
    cut_hit(c, td, 'D2', 0.92, brass=ms('D3 A3'), crack=0.9, crash=0.7)
    c.chord(td, 'hn_stac', ms('D3 A3 D4'), B * .45, 0.7, players=2)
    peak = next((f(x) for x in bs if td < f(x) < tx), td + B)
    low_pulse(td, peak, 'D2', 0.8, False, grow=0.2)
    low_pulse(td, peak, 'D2', 0.6, True, grow=0.3)
    c.chord(td, 'vln_trem', ms('D5 A5'), peak - td - 0.03, 0.5, attack=peak - td - 0.08, release=0.03)
    for k, n in enumerate(ms('D3 E3 F3 G3')):
        t = td + k * (peak - td) / 4
        c.note(t, 'hn_stac', n, B * .22, 0.66 + 0.07 * k, players=3); c.note(t, 'tbn_stac', n, B * .22, 0.66 + 0.07 * k, players=2)
        c.note(t, 'vc_spic', n, B * .22, 0.6 + 0.07 * k)
    stab(c, peak, 'A', 0.88)
    c.perc(peak, 'taiko', 0.84, jitter=0); c.note(peak, 'timp', 'A2', 2.5, 0.78, jitter=0)
    c.perc(peak, 'snare', 0.74, jitter=0, gain=3); c.perc(peak, 'crash', 0.5, dur=3.0)
    lift(peak, tx - stop, ms('A4 C#5 E5'), 0.95, True, swell=False)
    # the drop: taiko, bass drum, snare, timpani, a designed hit and the low instruments on D, nothing above; then the
    # halt: 0.19 s after the hit every instrument and its room is shut off (40 ms), and stays off until the pickup into
    # VERSUS. Only the punchline's snap, a woodblock, is heard in the silence.
    c.perc(tx, 'taiko', 0.9, jitter=0); c.perc(tx, 'bdrum', 0.8, jitter=0); c.perc(tx, 'snare', 0.7, jitter=0)
    c.note(tx, 'hybrid_hit', 'D1', 0.5, 0.9, jitter=0, crack=0.6)
    c.note(tx, 'timp', 'D2', 1.0, 0.85, jitter=0)
    c.note(tx, 'tuba_stac', 'D2', B * .4, 0.9, jitter=0.002); c.note(tx, 'tbn_stac', 'D3', B * .4, 0.84, players=2, jitter=0.002)
    c.note(tx, 'cb_spic', 'D2', B * .4, 0.92, jitter=0.002); c.note(tx, 'vc_spic', 'D3', B * .4, 0.86, jitter=0.002)
    c.note(tx, 'piano', 'D1', 0.5, 0.7, jitter=0)
    c.mark(tx + 0.23, 'the halt: silence from here')
    for x in bs:
        if f(x) > tx:
            c.perc(f(x), 'woodblock', 0.75, dur=0.5, jitter=0, gain=6)

    # ---- VERSUS (Bb) - ROUND (A) - FIGHT (D): the heroic statement of the score's motif in the brass
    tv, tr, tf = f(vs), f(rnd), f(fight)
    back = tv - B                                                     # the music comes back: a one-beat lift into VERSUS
    lift(back, tv - stop, ms('A4 E5 A5'), 1.0, True, riser=-4)
    c.mark(back, 'the music comes back')
    halted = sorted({e.get('bus', e['inst']) for e in c.events + c.beds} - {'woodblock'})
    for inst in halted:
        c.hole(tx + 0.19, 80.0, back - 0.012 - (tx + 0.19), inn=0.04, out=0.01, inst=inst)
    tutti_hit(c, tv, 'Bb', 0.96, 'big', hold=1.6, top='D5', gong=0.55)
    c.note(tv, 'hybrid_hit', 'Bb1', 1.2, 1.0, jitter=0)
    hero = [(0, 'D', .5), (.5, 'A', .5), (1, 'G', .25), (1.25, 'F', .25), (1.5, 'E', .25), (1.75, 'F', .25)]
    for b, n, d in hero:
        t = tv + b * B
        for inst, octv, v, pl in (('tpt_stac', 5, 0.92, 2), ('hn_stac', 3, 0.94, 3), ('vln_spic', 5, 0.72, 1),
                                  ('vc_spic', 4, 0.7, 1)):
            c.note(t, inst, '%s%d' % (n, octv), d * B * 0.9, v, players=pl)
    for s in (x for x in snaps if within(x, 'versus')):
        if (s - vs) % bt == 0:
            c.perc(f(s), 'taiko', 0.86, jitter=0); c.note(f(s), 'timp', 'F2', 2.5, 0.76, jitter=0)
            c.chord(f(s), 'tbn_stac', ms('Bb2 F3'), B * .4, 0.84, players=2)
            c.note(f(s), 'cb_spic', 'Bb1', B * .4, 0.8)
            c.perc(f(s), 'snare', 0.8, jitter=0, gain=3)
            c.note(f(s), 'hybrid_hit', 'Bb1', 0.8, 0.8, gain=-3, jitter=0)
        else:
            c.perc(f(s), 'drum_lo', 0.7, jitter=0)
    for i in range(int((rnd - vs) / bt * 2)):
        t = tv + i * B / 2
        if tr - t < CALL_DIP[1] + 0.12:
            break
        c.note(t, 'cb_spic', 'Bb1', B * .4, 0.7 if i % 2 == 0 else 0.55)
        c.note(t, 'vc_spic', 'Bb2', B * .4, 0.66 if i % 2 == 0 else 0.5)
        c.note(t, 'synth_bass', 'Bb1', B * .3, 0.8 if i % 2 == 0 else 0.6, jitter=0)
    # ROUND: the wink G# onto A, held over A major under a snare roll; the whole band builds into FIGHT
    tutti_hit(c, tr, 'A', 0.9, 'cut', hold=0.0, top='C#5', crash=True)
    c.note(tr, 'hybrid_hit', 'A1', 1.0, 0.95, jitter=0)
    for inst, octv, v, pl in (('tpt_stac', 5, 0.9, 2), ('hn_stac', 3, 0.9, 3), ('vln_spic', 5, 0.7, 1),
                              ('vc_spic', 4, 0.7, 1)):
        c.note(tr, inst, 'G#%d' % octv, B * .44, v, players=pl)
    span = tf - stop - tr - B / 2
    for inst, n, v, pl in (('tpt_sus', 'A5', 0.7, 2), ('hn_sus', 'A3', 0.76, 3), ('vln_trem', 'A5', 0.58, 1),
                           ('vc_sus', 'A4', 0.6, 1)):
        c.note(tr + B / 2, inst, n, span, v, players=pl, attack=0.03, release=0.04)
    c.chord(tr + 0.02, 'tbn_sus', ms('A2 C#3 E3'), tf - stop - tr - 0.02, 0.64, players=2, attack=span,
            release=0.04)
    c.note(tr + 0.02, 'tuba_sus', 'A1', tf - stop - tr - 0.02, 0.58, attack=span, release=0.04)
    c.chord(tr, 'vln_trem', ms('C#5 E5'), tf - stop - tr, 0.48, attack=span, release=0.03)
    n16 = int((fight - rnd) / bt * 4)
    for i in range(n16):
        t = tr + i * B / 4
        if tf - t < stop + 0.01:
            break
        k = i / max(1, n16 - 1)
        if i % 2 == 0 or k > 0.5:
            c.note(t, 'cb_spic', 'A1', B * .2, 0.55 + 0.35 * k)
            c.note(t, 'vc_spic', 'A2', B * .2, 0.5 + 0.35 * k)
        c.note(t, 'synth_bass', 'A1', B * .2, 0.5 + 0.45 * k, jitter=0)
    c.roll(tr + B / 2, tf - stop, 'snare', 0.2, 0.9)
    c.note(tr + B / 2, 'timp_roll', 'A2', span, 0.86, attack=span - 0.04, release=0.03)
    c.riser(tf - stop, tf - stop - tr, midi='A4', gain=-2)
    # FIGHT: the button, on D, the motif's conclusion on top
    fight_button(c, tf)
    c.note(tf, 'hybrid_hit', 'D2', 1.4, 1.0, jitter=0)
    c.mark(tf, 'FIGHT hit')
    # the entrances, VERSUS and ROUND 2 dB under the FIGHT button; the face-off and the exchange as they were
    t3 = f(s3)
    c.auto('ALL', [[0, -2], [t3 - 0.012, -2], [t3 - 0.004, 0], [tv - 0.012, 0], [tv - 0.004, -2], [tf - 0.012, -2],
                   [tf - 0.004, 0], [tf + 2.6, 0], [c.length - 0.02, -40]])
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
        # ---- violas: a spiccato ostinato in sixteenths everywhere, accented 3 + 3 + 2 (the bite is on the accents)
        for i in range(16):
            b = i / 4
            if last_of_phrase and b >= 3:
                break
            ch = chord_at(bar, b)
            v = voicing(ch, 'A3', 'A4')
            n = [v[0], v[-1], v[1], v[-1]][i % 4] if len(v) >= 2 else v[0]
            acc = i in (0, 6, 12)
            c.note(bt(bar, b), 'vla_spic', n, B * .2, (0.68 if acc else 0.46) * (0.92 if S == 'A' else 1.0))
        # ---- the hybrid pulse: a synth bass on the root, eighths in A and B, sixteenths in C and D
        per = 4 if S in 'CD' else 2
        for i in range(4 * per):
            b = i / per
            if last_of_phrase and b >= 3:
                break
            lo = bass(chord_at(bar, b))
            acc = (i * (4 // per)) in (0, 6, 12)
            c.note(bt(bar, b), 'synth_bass', lo, B / per * .7, 0.86 if acc else 0.58, jitter=0)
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
    # ---- A: stabs with bite on the 3 + 3 + 2 accents (low brass, short), so the round opens driving
    for bar in (1, 3, 5, 7):
        for b in (1.5, 3):
            ch = chord_at(bar, b)
            c.chord(bt(bar, b), 'tbn_stac', voicing(ch, 'A2', 'F3', top=2), B * .3, 0.8, players=2)
            c.note(bt(bar, b), 'tuba_stac', bass(ch), B * .3, 0.72)
            c.chord(bt(bar, b), 'hn_stac', voicing(ch, 'F3', 'D4', top=2), B * .3, 0.68, players=2)
    # ---- the balance: every section within a couple of LU of the others, so no wrap and no section drops away
    lv = {'A': 2.6, 'B': 1.0, 'C': 0.4, 'D': -0.8}
    pts = [[0.0, lv['A']]]
    for bar, (s0, s1) in ((9, 'AB'), (17, 'BC'), (25, 'CD')):
        pts += [[bt(bar) - B, lv[s0]], [bt(bar) - 0.01, lv[s1]]]
    pts += [[c.length, lv['D']]]
    c.auto('ALL', pts)
    # a gentle dip around 2.5 kHz is applied when mastering (the voice's room)
    return c, {'loopSeconds': L, 'tail': tail, 'preroll_s': 0.1}


def drums_bar(c, t0, S, bar):
    """one bar of the stage theme's drums: the floor (a hybrid kick on every beat, the snare on two and four, closed
    hats in sixteenths above 7 kHz, out of the voice's way) under the taiko groove (3 + 3 + 2) and the low drums;
    the last bar of a phrase leaves its fourth beat to the fill"""
    B = c.B
    six = lambda i: t0 + i * B / 4                                                # noqa: E731
    fill = bar % 8 == 0
    lift = {'A': 0.92, 'B': 0.96, 'C': 1.0, 'D': 1.0}[S]
    if S == 'A':
        pat = {0: 0.86, 6: 0.66, 8: 0.8, 11: 0.5, 14: 0.64}
        lo = {3: 0.46, 7: 0.42, 10: 0.46, 13: 0.44}
        snare = {7: 0.22, 15: 0.24, 10: 0.2}
    elif S == 'B':
        pat = {0: 0.86, 6: 0.62, 8: 0.8, 11: 0.48, 14: 0.64}
        lo = {3: 0.45, 7: 0.42, 10: 0.45, 13: 0.42, 15: 0.38}
        snare = {2: 0.2, 7: 0.22, 10: 0.2, 15: 0.26}
    elif S == 'C':
        pat = {0: 0.95, 3: 0.62, 6: 0.7, 8: 0.86, 10: 0.6, 11: 0.66, 14: 0.7}
        lo = {2: 0.42, 5: 0.4, 13: 0.45, 15: 0.42}
        snare = {6: 0.22, 14: 0.24}
    else:
        pat = {0: 0.92, 3: 0.66, 6: 0.72, 8: 0.88, 11: 0.64, 14: 0.72}
        lo = {2: 0.46, 5: 0.44, 7: 0.42, 10: 0.46, 13: 0.48, 15: 0.46}
        snare = {2: 0.22, 7: 0.24, 10: 0.22, 15: 0.3}
    for i, v in pat.items():
        if not (fill and i >= 12):
            c.perc(six(i), 'taiko', v)
    for i, v in lo.items():
        if not (fill and i >= 12):
            c.perc(six(i), 'drum_lo', v)
    for i, v in snare.items():
        if not (fill and i >= 12):
            c.perc(six(i), 'snare', v)
    # the floor
    for i in (0, 4, 8, 12):
        if fill and i >= 12:
            continue
        c.note(six(i), 'kick', 'D1', 0.3, (0.9 if i in (0, 8) else 0.8) * lift, jitter=0)
    for i in (4, 12):
        if fill and i >= 12:
            continue
        c.perc(six(i), 'snare', 0.7 * lift, gain=3, jitter=0.001)
    for i in range(16):
        if fill and i >= 12:
            continue
        c.perc(six(i), 'hat', (0.62 if i % 4 == 2 else 0.5 if i % 2 == 0 else 0.36) * lift, dur=0.14 if i % 4 == 2 else 0.05,
               jitter=0.002)
    c.perc(six(0), 'bdrum', 0.6 if S in 'AB' else 0.74)
    if S in 'CD':
        c.perc(six(8), 'bdrum', 0.58)


# ---------------------------------------------------------------------------------------------- the ultimates

def ult_grid(U, bt):
    """an ultimate's clock: beat 0 on the impact frame, counted back; returns grid(b) in seconds from frame 0"""
    I = U['impact']
    return lambda b: (I + b * bt) / FPS


RELEASE_FRAMES = 8          # an ultimate's release (its own file) starts 8 frames after the impact: the Tome's floor
STOP_S = 0.11               # the build stops this long before the impact (the stop-down)
RING_S = 3.2                # part A rings this long after the impact (the hit's room, the fermata)


def ult_extra(U, bt, c, g, resume_beat, release_t):
    return {'impactFrame': U['impact'], 'endFrame': U['end'], 'captureFrame': U['capture'],
            'resumeSeconds': round(g(resume_beat), 4), 'beatFrames': bt,
            'releaseFrame': U['impact'] + RELEASE_FRAMES, 'releaseSeconds': round(release_t, 4),
            'partSeconds': round(g(0) + RING_S, 4),
            'gridFrames': [U['impact'] + k * bt for k in range(-12, 8) if 0 <= U['impact'] + k * bt <= c.length * FPS]}


def ult_stop(c, t, pre=STOP_S, depth=30.0):
    """the stop-down into an impact: the whole mix and its room fall `depth` dB over 20 ms, `pre` s before the
    impact, and are back on it (the build is written to end there as well)"""
    c.dip(t, depth, pre, inn=0.02, out=0.004, back=0.0008)


def ult_impact(c, t, root, vel=1.0):
    """the score's accent on an ultimate's impact frame, low and short, after the stop-down: two taiko, bass drum,
    timpani, a sub hit, a designed hit without its crack, tuba, trombones and basses on the root, the piano's lowest
    octave. Nothing is held in the 1-4 kHz band: the 300 ms after the frame are the effect's. The basses and a sub
    drone take the root up 300 ms later and hold it through the hit stop (a fermata, in part A); between them the cue
    drops 9 dB (the hole). The release is part B, on its own frame."""
    root = m(root)
    sm = root
    while sm > m('E1') + 7:
        sm -= 12
    c.perc(t, 'taiko', vel, jitter=0)
    c.perc(t + 0.008, 'taiko', vel * 0.9, gain=-3, jitter=0)
    c.perc(t, 'bdrum', vel * 0.9, jitter=0)
    c.note(t, 'timp', timp_note(root), 3.0, vel * 0.9, jitter=0)
    c.sub_hit(t, sm, length=1.8, gain=-5.0)
    c.note(t, 'hybrid_hit', sm + 12, 1.5, vel, gain=-3, crack=0.0, jitter=0)
    c.note(t, 'tuba_stac', root, c.B * .4, vel, jitter=0)
    c.note(t, 'tbn_stac', root + 12, c.B * .4, vel * 0.78, players=2, jitter=0.002)
    c.note(t, 'cb_spic', root, c.B * .4, vel, jitter=0)
    c.note(t, 'vc_spic', root + 12, c.B * .4, vel * 0.86, jitter=0)
    c.note(t, 'piano', root - 12, 0.5, vel * 0.8, jitter=0)
    # the hole: 45 ms after the frame the whole cue (the ring included) drops 12 dB for 290 ms, then the fermata
    c.hole(t + 0.045, 12.0, 0.29, inn=0.015, out=0.1)
    c.note(t + 0.3, 'cb_sus', root, RING_S - 1.1, 0.5, attack=0.12, release=1.0, lead=False)
    c.note(t + 0.3, 'sub', sm, RING_S - 1.5, 0.9, attack=0.12, release=1.2)
    c.mark(t, 'impact: the score\'s accent (stop-down before, a 12 dB hole after)')


def ult_part_a_end(c, t):
    """part A's own fade: it ends RING_S after the impact (the release carries on in part B)"""
    c.auto('ALL', [[0, 0], [t + RING_S - 1.0, 0], [t + RING_S - 0.02, -40]])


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
    end = g(0) - STOP_S                                                   # where the build stops
    # the summons: the bass and a dark horn chord swell in under "Class is now in session.", then a soft gavel
    t = g(first)
    c.note(0.0, 'cb_sus', 'D2', g(-1) - 0.0, 0.46, attack=0.25, release=0.3)
    c.note(0.0, 'tuba_sus', 'D2', g(first + 2), 0.4, attack=0.3, release=0.4)
    c.chord(0.0, 'hn_sus', ms('D3 A3 D4 F4'), g(first + 2), 0.38, attack=0.35, release=0.4)
    c.chord(0.0, 'vln_trem', ms('D5 F5'), g(-4), 0.26, attack=0.45, release=0.4)
    c.perc(t, 'taiko', 0.5, jitter=0); c.note(t, 'timp', 'D2', 3.0, 0.5, jitter=0)
    c.perc(t, 'gong', 0.26, dur=6); c.note(t, 'piano', 'D1', 3.0, 0.5)
    # the frame (beat -5): the pulse begins, low and dark, the hybrid bass under the basses
    for i in range(int((-1 - (first + 1)) * 2)):
        tt = g(first + 1) + i * B / 2
        b = first + 1 + i / 2
        ch = 'Dm' if b < -3 else ('Bb' if b < -2 else 'A')
        c.note(tt, 'cb_spic', bass(ch), B * .4, [0.8, .56, .56, .76, .56, .56, .76, .6][i % 8])
        c.note(tt, 'vc_spic', bass(ch) + 12, B * .4, [0.76, .5, .5, .7, .5, .5, .7, .56][i % 8])
        c.note(tt, 'synth_bass', bass(ch), B * .3, [0.8, .5, .5, .72, .5, .5, .72, .56][i % 8], jitter=0)
    for b in range(first + 1, -1):
        ch = 'Dm' if b < -3 else ('Bb' if b < -2 else 'A')
        c.perc(g(b), 'taiko', 0.74 + 0.04 * (b - first)); c.perc(g(b + 0.75), 'drum_lo', 0.5)
        c.note(g(b), 'timp', timp_note(bass(ch)), 2.0, 0.7)
    # the motif, compressed into the lecture rhythm, dark in the horns: D A | G F E F (the orbit, over Bb) | G# A
    t = g(-4)
    for b, n, d in ((0, 'D4', .5), (.5, 'A4', .5), (1, 'G4', .25), (1.25, 'F4', .25), (1.5, 'E4', .25),
                    (1.75, 'F4', .25), (2, 'G#4', .5)):
        c.note(t + b * B, 'hn_stac', m(n) - 12, d * B * .95, 0.84, players=3)
        c.note(t + b * B, 'vc_spic', n, d * B * .95, 0.66)
        c.note(t + b * B, 'vla_spic', n, d * B * .95, 0.5)
    c.chord(g(-3), 'tbn_sus', ms('Bb2 D3 F3'), B * .95, 0.62, players=2, attack=0.03, release=0.2)
    c.note(g(-3), 'tuba_sus', 'Bb1', B * .95, 0.58, attack=0.03, release=0.2)
    # the fall: A held in the horns, timpani roll, rising tremolo, snare roll, swell and riser; all stop short
    span = end - g(-1.5)
    c.note(g(-1.5), 'hn_sus', 'A3', span, 0.8, players=3, attack=0.03, release=0.03)
    c.note(g(-1.5), 'vc_sus', 'A4', span, 0.66, attack=0.03, release=0.03)
    c.note(g(-1.5), 'tpt_sus', 'A5', span, 0.6, players=2, attack=span * 0.8, release=0.03)
    c.chord(g(-2), 'tbn_sus', ms('A2 C#3 E3'), end - g(-2), 0.7, players=2, attack=end - g(-2) - 0.1, release=0.03)
    c.note(g(-2), 'tuba_sus', 'A1', end - g(-2), 0.66, attack=end - g(-2) - 0.1, release=0.03)
    c.note(g(-2), 'timp_roll', 'A2', end - g(-2), 0.9, attack=end - g(-2) - 0.06, release=0.02)
    c.chord(g(-2), 'vln_trem', ms('A4 C#5 E5 A5'), end - g(-2), 0.66, attack=end - g(-2) - 0.05, release=0.02)
    c.roll(g(-1), end, 'snare', 0.3, 0.95)
    for i in range(int((end - g(-1)) / (B / 4))):
        c.note(g(-1) + i * B / 4, 'synth_bass', 'A1', B * .2, 0.55 + 0.35 * i / 4, jitter=0)
    c.swell(end, end - g(-2.5), gain=0, after=0.03)
    c.riser(end, end - g(-2.5), midi='A4', gain=0)
    # the impact: low and short, on the frame; the fermata rings through the hit stop
    ult_stop(c, g(0))
    ult_impact(c, g(0), 'D2')
    ult_part_a_end(c, g(0))
    # the release (part B, from the floor, frame 181): D minor blooms in the brass and strings, a gong under it
    tr = (U['impact'] + RELEASE_FRAMES) / FPS
    c.part = 'release'
    c.perc(tr, 'gong', 0.6, dur=7.0)
    hold = 2.4 * B
    c.chord(tr, 'tbn_sus', ms('A2 D3 F3'), hold, 0.74, players=2, attack=0.16, release=0.6)
    c.note(tr, 'tuba_sus', 'D2', hold, 0.7, attack=0.16, release=0.7)
    c.chord(tr, 'hn_sus', ms('D3 A3 D4 F4'), hold, 0.76, players=2, attack=0.16, release=0.7)
    c.note(tr, 'hn_sus', 'D5', 2.0 * B, 0.8, players=3, attack=0.18, release=0.9)
    c.chord(tr, 'tpt_sus', ms('A4 D5'), hold, 0.6, attack=0.2, release=0.5)
    c.chord(tr, 'vln_trem', ms('A5 D6 F6'), hold, 0.62, attack=0.16, release=0.8)
    c.note(tr, 'vc_sus', 'D3', hold, 0.66, attack=0.14, release=0.7)
    c.note(tr, 'cb_sus', 'D2', 4 * B, 0.55, attack=0.14, release=1.2)
    c.note(tr, 'tuba_sus', 'D1', 3 * B, 0.48, attack=0.16, release=1.2)
    c.note(g(2), 'timp', 'D2', 3.0, 0.5)                                      # a last, soft stroke under "return"
    c.auto('ALL', [[0, 0], [g(0) + 2.2 - tr, 0], [c.length - tr - 0.02, -40]])
    c.part = None
    return c, ult_extra(U, bt, c, g, max(2, math.ceil((U['end'] + 30 - U['impact']) / bt)), tr)


def compose_exam(T):
    """G minor throughout: the exam bell, the clock speeding up over i - i - VI - V, the impact on i; the release
    (part B) under "Unfortunately, you have failed." is i with the minor third on top, then VI - iv - V, and the tag:
    the lecture's wink (C# to D) falling to B-flat and G over a G minor chord, light and dry: the cheek."""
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
    end = g(0) - STOP_S
    # the bell: the exam begins (G minor, struck high)
    c.chord(0.0, 'glock', ms('G6 D7'), 2.0, 0.6, jitter=0)
    c.chord(0.0, 'piano', ms('G5 Bb5 D6'), 2.5, 0.46, jitter=0)
    c.note(0.0, 'timp', 'G2', 3.0, 0.5, jitter=0)
    c.note(0.0, 'cb_sus', 'G1', g(-4 + 1), 0.36, attack=0.3, release=0.3)
    first = -int(U['impact'] // bt)                                       # -4 (frame 20)
    # the clock: crotchets, quavers, semiquavers, then sextuplets: it speeds up into the grading
    rates = {first: 1, first + 1: 2, first + 2: 4, first + 3: 6}
    for b in range(first, 0):
        r = rates.get(b, 6)
        for k in range(r):
            tt = g(b) + k * B / r
            if tt < end - 0.01:
                c.perc(tt, 'woodblock', 0.55 + 0.1 * (b - first) / 3 + (0.08 if k == 0 else 0), dur=0.4)
    # the stern ground: G pedal in the low strings, horns in G minor, E-flat, then D major (the grading)
    harm = {first: 'Gm', first + 1: 'Gm', first + 2: 'Eb', first + 3: 'D'}
    for b in range(first, 0):
        ch = harm[b]
        lo = {'Gm': m('G1'), 'Eb': m('Eb2'), 'D': m('D2')}[ch]
        per = 2 if b < first + 2 else 4
        for i in range(per):
            tt = g(b) + i * B / per
            if tt >= end - 0.01:
                break
            c.note(tt, 'cb_spic', lo, B / per * .85, 0.7 + 0.05 * (b - first))
            c.note(tt, 'vc_spic', lo + 12, B / per * .85, 0.66 + 0.05 * (b - first))
            c.note(tt, 'synth_bass', lo, B / per * .7, 0.6 + 0.08 * (b - first), jitter=0)
        c.perc(g(b), 'taiko', 0.62 + 0.06 * (b - first))
        c.note(g(b), 'timp', timp_note(lo), 2.0, 0.62 + 0.05 * (b - first))
        tones = {'Gm': ms('G3 Bb3 D4'), 'Eb': ms('G3 Bb3 Eb4'), 'D': ms('F#3 A3 D4')}[ch]
        dd = min(B * .97, end - g(b))
        c.chord(g(b), 'hn_sus', tones, dd, 0.52 + 0.07 * (b - first), players=2, attack=0.04, release=0.04)
        c.chord(g(b), 'tbn_sus', [x - 12 for x in tones[:2]], dd, 0.48 + 0.07 * (b - first), players=2,
                attack=0.04, release=0.04)
        if ch == 'Gm':
            c.note(g(b), 'vln_sus', 'Bb5', dd, 0.4, attack=0.05, release=0.04)     # the minor third, held high
    c.chord(g(-1), 'tpt_sus', ms('F#4 A4 D5'), end - g(-1), 0.6, attack=(end - g(-1)) * .8, release=0.02)
    c.chord(g(-1), 'vln_trem', ms('D5 F#5 A5'), end - g(-1), 0.6, attack=(end - g(-1)) * .9, release=0.02)
    c.note(g(-1), 'timp_roll', 'D2', end - g(-1), 0.85, attack=(end - g(-1)) * .9, release=0.02)
    c.roll(g(-1), end, 'snare', 0.35, 0.95)
    c.swell(end, end - g(-2), gain=0, after=0.03)
    c.riser(end, end - g(-2), midi='D5', gain=-1)
    # collapse: the impact on G
    ult_stop(c, g(0))
    ult_impact(c, g(0), 'G1')
    ult_part_a_end(c, g(0))
    # the release (part B): G minor with B-flat on top, under the line; then E-flat, C minor, D; the tag
    tr = (U['impact'] + RELEASE_FRAMES) / FPS
    c.part = 'release'
    seq = [(tr, 2, 'Gm', ms('G3 Bb3 D4'), ms('D5 G5 Bb5')), (g(2), 1, 'Eb', ms('G3 Bb3 Eb4'), ms('Eb5 G5 Bb5')),
           (g(3), 1, 'Cm', ms('G3 C4 Eb4'), ms('Eb5 G5 C6')), (g(4), 1, 'D', ms('F#3 A3 D4'), ms('D5 F#5 A5'))]
    for t, beats, ch, mid, top in seq:
        d = (g(4 + 1) - 0.04 - t) if ch == 'D' else (g(2) - tr if ch == 'Gm' else beats * B) * 0.98
        lo = {'Gm': 'G1', 'Eb': 'Eb2', 'Cm': 'C2', 'D': 'D2'}[ch]
        att = 0.16 if t == tr else 0.06
        c.chord(t, 'hn_sus', mid, d, 0.56, players=2, attack=att, release=0.3)
        c.chord(t, 'vln_sus', top, d, 0.46, attack=att, release=0.3)
        c.note(t, 'cb_sus', lo, d, 0.5, attack=att, release=0.4)
        c.note(t, 'vc_sus', m(lo) + 12, d, 0.48, attack=att, release=0.4)
        c.note(t, 'tbn_sus', m(lo) + 12, d, 0.44, players=2, attack=att, release=0.3)
    c.note(tr, 'tpt_sus', 'Bb4', g(2) - tr, 0.5, attack=0.2, release=0.3)
    c.perc(tr, 'gong', 0.42, dur=6.0)
    # the tag, after the line: the wink C# - D, then B-flat - G over G minor: light and dry
    for b, n, d, v in ((tag_b, 'C#6', .25, 0.62), (tag_b + .25, 'D6', .25, 0.6), (tag_b + .5, 'Bb5', .5, 0.7),
                       (tag_b + 1, 'G5', .5, 0.8)):
        c.note(g(b), 'vln_pizz', n, d * B, v); c.note(g(b), 'piano', n, 0.4, v * 0.7)
    c.chord(g(tag_b + 1), 'piano', ms('G3 Bb3 D4 G4'), 1.2, 0.56)
    c.chord(g(tag_b + 1), 'vc_pizz', ms('G2 D3'), 0.6, 0.6)
    c.note(g(tag_b + 1), 'glock', 'G6', 1.2, 0.66); c.perc(g(tag_b + 1), 'woodblock', 0.5, dur=0.4)
    # and under it, very soft, the last word: G minor held (its own group, out of the fades above)
    for inst, notes, v in (('cb_sus', ['G1'], 0.4), ('vc_sus', ['G2', 'D3'], 0.36), ('hn_sus', ['Bb3', 'D4'], 0.34),
                           ('vln_sus', ['G4', 'Bb4'], 0.3)):
        c.chord(g(tag_b + 1), inst, ms(' '.join(notes)), 1.9, v, attack=0.08, release=0.9, bus='tag_pad')
    c.mark(g(tag_b), 'tag (the lecture wink, in G minor)')
    c.auto('ALL', [[0, 0], [g(tag_b) - 0.1 - tr, 0], [g(tag_b) - 0.05 - tr, 0], [c.length - tr - 0.02, -40]])
    c.auto('hn_sus', [[0, 0], [g(4) - tr, 0], [g(tag_b) - tr, -12]])
    c.auto('vln_sus', [[0, 0], [g(4) - tr, 0], [g(tag_b) - tr, -12]])
    c.auto('tbn_sus', [[0, 0], [g(4) - tr, 0], [g(tag_b) - tr, -12]])
    c.part = None
    return c, ult_extra(U, bt, c, g, tag_b + 2, tr)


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
    conv = min(stages.get('convergence', U['impact'] - 6) / FPS, g(0) - STOP_S)
    # suspension: D Lydian shimmer, arpeggios in glockenspiel and piano over open fifths
    arp = ms('D5 A5 E6 G#6 A6 E6 G#5 A5')
    for b in range(first, -2):
        for k in range(4):
            n = arp[(4 * (b - first) + k) % len(arp)]
            c.note(g(b) + k * B / 4, 'glock' if k % 2 == 0 else 'piano', n, 0.8, 0.4 + 0.04 * (b - first))
    c.chord(0.0, 'vln_trem', ms('A5 E6'), g(-2), 0.3, attack=0.6, release=0.5)
    c.chord(0.0, 'hn_sus', ms('D3 A3'), g(-3), 0.34, attack=0.6, release=0.4)
    c.note(0.0, 'cb_sus', 'D2', conv, 0.38, attack=0.8, release=0.03)
    # the framework: a pulse enters, the hybrid bass with it
    for b in range(first + 1, 0):
        per = 2 if b < -2 else 4
        for i in range(per):
            if g(b) + i * B / per >= conv - 0.01:
                break
            c.note(g(b) + i * B / per, 'cb_spic', 'D2', B / per * .85, 0.6 + 0.06 * (b - first))
            c.note(g(b) + i * B / per, 'vc_spic', 'D3', B / per * .85, 0.56 + 0.06 * (b - first))
            c.note(g(b) + i * B / per, 'synth_bass', 'D2', B / per * .7, 0.55 + 0.07 * (b - first), jitter=0)
        if g(b) < conv - 0.01:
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
    # the lift, and a breath at convergence: everything stops, then the impact
    c.note(g(-1.5), 'hn_sus', 'A3', conv - g(-1.5) - 0.01, 0.82, players=3, attack=0.03, release=0.02)
    c.note(g(-1.5), 'vc_sus', 'A4', conv - g(-1.5) - 0.01, 0.66, attack=0.03, release=0.02)
    c.chord(g(-2), 'tbn_sus', ms('A2 C#3 E3'), conv - g(-2) - 0.01, 0.7, players=2, attack=conv - g(-2) - 0.1,
            release=0.02)
    c.note(g(-2), 'timp_roll', 'A2', conv - g(-2) - 0.01, 0.9, attack=conv - g(-2) - 0.06, release=0.02)
    c.roll(g(-1), conv - 0.01, 'snare', 0.3, 0.9)
    c.riser(conv, conv - g(-2.5), midi='A4', gain=0)
    c.swell(conv, conv - g(-2.5), gain=0, after=0.02)
    ult_stop(c, g(0), pre=g(0) - conv)
    ult_impact(c, g(0), 'D2')
    ult_part_a_end(c, g(0))
    # the release (part B): D major with G# on top (Lydian), the whole band; held through "Proof complete."
    tr = (U['impact'] + RELEASE_FRAMES) / FPS
    c.part = 'release'
    hold = 3.0 * B
    c.perc(tr, 'gong', 0.5, dur=7.0)
    c.chord(tr, 'tbn_sus', ms('A2 D3 F#3'), hold, 0.72, players=2, attack=0.16, release=0.6)
    c.note(tr, 'tuba_sus', 'D2', hold, 0.66, attack=0.16, release=0.7)
    c.chord(tr, 'hn_sus', ms('D3 A3 D4 F#4'), hold, 0.74, players=2, attack=0.16, release=0.8)
    c.note(tr, 'tpt_sus', 'G#5', hold, 0.62, attack=0.2, release=1.0)
    c.chord(tr, 'tpt_sus', ms('A4 D5'), hold, 0.56, attack=0.2, release=0.8)
    c.chord(tr, 'vln_trem', ms('G#5 A5 D6'), 4 * B, 0.64, attack=0.16, release=1.2)
    c.chord(tr + 0.02, 'glock', ms('D7 G#6'), 2.0, 0.6)
    c.note(tr, 'vc_sus', 'D3', hold, 0.62, attack=0.14, release=0.8)
    c.note(tr, 'cb_sus', 'D2', 4 * B, 0.55, attack=0.14, release=1.2)
    for k2, n in enumerate(ms('A6 G#6 E6 D6 A5')):                           # the proof: a falling sparkle
        c.note(g(1) + k2 * B / 4, 'glock', n, 1.0, 0.5 - 0.04 * k2)
    c.auto('ALL', [[0, 0], [g(0) + 2.4 - tr, 0], [c.length - tr - 0.02, -40]])
    c.part = None
    return c, ult_extra(U, bt, c, g, max(2, math.ceil((U['end'] + 30 - U['impact']) / bt)), tr)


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
    # a little air over it: a high, very soft tremolo E and a cymbal breathed in and out (muted, not muffled)
    c.note(hd(1), 'vln_trem', 'E6', 5 * D, 0.16, attack=1.2, release=1.2)
    c.swell(hd(4), 1.6, gain=-12, after=1.4, vel=0.35)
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
