#!/usr/bin/env python3
"""The music of "The Murder That Was Never Fiction", written as notes. Original; nothing is quoted.

ONE PIECE, TWO IDEAS, one key (D), one bar of five beats (about 66 to the minute, a bar is about 4.5 s).

The clock   strokes on beats 1 and 3 of five (2 + 3): patient and a little lame, so it never ticks. A low D with its open
            fifth, and an answer in bare fourths and fifths (A, G, A, C) that never arrives. It has no third, so it is
            neither major nor minor: nobody lives there. Felt piano, low strings that breathe once and stop. It belongs to
            the night, not to the man: it never quickens for him and never swells at what he plans, and there is no half
            step in it, nothing that creeps. (In the listening sketches the answer still had a B flat.)
Maria       a tune in eight bars. It brings the one note the clock does not have: the third. Two versions to choose from:
  carol     solo violin. Short, short, short, long in every bar, as carol singers sing. D with a lowered seventh and, once,
            a raised fourth (the scale of many songs of the Carpathians); the cadence falls 2, flat 7, 1.
  lullaby   solo cello. Long, short, long, a cradle. D minor with a bright sixth; the last chord turns to major.
Both stand over the same bars and come home the same way, so either can be dropped into the whole piece. In both the first
three lines stay open and only the last one comes home.

The first versions of both were thrown away: one began with the notes of "La donna e mobile", the other with those of the
Ukrainian song "Tykho nad richkoyu". These two were compared with 207,000 notated melodies and with every part of 254,000
public-domain scores (any key, any octave, any speed): the longest run of notes in the same order and close rhythm that they
share with any of them is seven, never eight.

The clock counts 2 + 3, the carol 3 + 2: they can sound together and never agree.
"""
import numpy as np

import engine as E

TEMPO = 66.0
BAR = 5 * 60 / TEMPO

# ------------------------------------------------------------------------------------------------ Maria's tune
# eight bars: (beat, beats, pitch, how); how: "soft" a new bow, "leg" slurred
TUNE = {
    "carol": [                                                            # one small reach (a step down, a third up); in the third line it comes twice, falling
        [(0, 1, "D4", "soft"), (1, 1, "C4", "leg"), (2, 1, "E4", "leg"), (3, 2, "F#4", "leg")],
        [(0, 1, "G4", "soft"), (1, 1, "F#4", "leg"), (2, 1, "A4", "leg"), (3, 2, "E4", "leg")],
        [(0, 1, "B4", "soft"), (1, 1, "C5", "leg"), (2, 1, "G4", "leg"), (3, 2, "A4", "leg")],
        [(0, 1, "G4", "soft"), (1, 1, "B4", "leg"), (2, 1, "A4", "leg"), (3, 2, "E4", "leg")],
        [(0, 1, "C5", "soft"), (1, 1, "B4", "leg"), (2, 1, "D5", "leg"), (3, 2, "A4", "leg")],
        [(0, 1, "A4", "soft"), (1, 1, "G#4", "leg"), (2, 1, "B4", "leg"), (3, 2, "F#4", "leg")],
        [(0, 1, "D4", "soft"), (1, 1, "C4", "leg"), (2, 0.88, "E4", "leg"), (2.88, 0.12, "G4", "leg"), (3, 2, "F#4", "leg")],
        [(0, 2, "E4", "soft"), (2, 1, "C4", "leg"), (3, 3.4, "D4", "leg")],
    ],
    "lullaby": [                                                          # one small swing (a third down, a step up), or its mirror, in every bar
        [(0, 2, "F3", "soft"), (2, 1, "D3", "leg"), (3, 2, "E3", "leg")],
        [(0, 2, "F3", "soft"), (2, 1, "A3", "leg"), (3, 2, "G3", "leg")],
        [(0, 2, "G3", "soft"), (2, 1, "E3", "leg"), (3, 2, "F3", "leg")],
        [(0, 2, "C4", "soft"), (2, 1, "A3", "leg"), (3, 2, "B3", "leg")],
        [(0, 2, "D4", "soft"), (2, 1, "B3", "leg"), (3, 2, "C4", "leg")],
        [(0, 2, "G3", "soft"), (2, 1, "B3", "leg"), (3, 2, "A3", "leg")],
        [(0, 2, "F3", "soft"), (2, 1, "D3", "leg"), (3, 2, "E3", "leg")],
        [(0, 2, "E3", "soft"), (2, 1, "C3", "leg"), (3, 3.4, "D3", "leg")],
    ],
}
# how each bar is sung: (beat, dB) inside the bar
SHAPE = {
    "carol": [[(0, -5), (1, -4.5), (2, -3), (3.2, -1.8), (4.9, -6)], [(0, -3.5), (2, -1.8), (3.1, -3.5), (4.9, -8)],
              [(0, -3.5), (1, -2), (2, -3), (3.2, -2.2), (4.9, -5.5)], [(0, -3.6), (1, -2.2), (3, -4), (4.9, -8)],
              [(0, -3.2), (2, -1.6), (3.1, -2.2), (4.9, -4.5)], [(0, -2.8), (2, -1.8), (3.1, -3), (4.9, -6.5)],
              [(0, -5), (1, -5), (3.1, -3.2), (4.9, -6)], [(0, -5), (1.6, -5.5), (3, -5.2), (4.2, -5.5), (7.2, -15)]],
    "lullaby": [[(0, -4), (1, -2.2), (2.4, -3.5), (3.5, -2.6), (4.9, -6.5)], [(0, -3.8), (2.4, -1.8), (3.5, -2.2), (4.9, -6)],
                [(0, -3.8), (1, -2), (2.4, -3.2), (3.5, -2.4), (4.9, -5.6)], [(0, -2.8), (1, -1.5), (2.4, -2.6), (3.6, -1.7), (4.9, -4.6)],
                [(0, -2.2), (1, -0.9), (2.4, -2.2), (3.5, -1.6), (4.9, -5)], [(0, -3.2), (2.4, -2.2), (3.4, -3.2), (4.9, -7)],
                [(0, -4.5), (1, -3.4), (2.4, -4.6), (3.5, -4), (4.9, -6.5)], [(0, -6), (1, -5.6), (3, -7), (4, -7), (6.4, -18)]],
}
# the strings under it: (bar, beat, beats, bass, [upper voices]). The first bars stand on one held D, as village singers hold one,
# and on bare fifths, so the only third in the room is the tune's; then the chords fill up and the bass moves
# (carol: F, F sharp, E, A, D; lullaby: by step, F, G, A and down again).
CHORDS = {
    "carol": [
        (0, 0, 5, "D2", ["D3", "A3"]), (1, 0, 3, "D2", ["D3", "A3"]), (1, 3, 2, "D2", ["C3", "G3"]),
        (2, 0, 3, "D2", ["C3", "G3"]), (2, 3, 2, "D2", ["D3", "A3"]), (3, 0, 3, "G2", ["D3", "G3"]), (3, 3, 2, "E2", ["E3", "B3"]),
        (4, 0, 3, "F2", ["F3", "A3", "C4"]), (4, 3, 2, "F#2", ["A3", "D4"]), (5, 0, 3, "E2", ["E3", "B3"]), (5, 3, 2, "A2", ["D3", "A3", "D4"]),
        (6, 0, 5, "D2", ["D3", "A3"]), (7, 0, 3, "C2", ["C3", "E3", "G3"]), (7, 3, 3, "D2", ["D3", "F#3"]),
    ],
    "lullaby": [
        (0, 0, 5, "D2", ["D4", "A4"]), (1, 0, 3, "D2", ["D4", "A4"]), (1, 3, 2, "D2", ["D4", "G4"]),
        (2, 0, 3, "D2", ["C4", "G4"]), (2, 3, 2, "D2", ["D4", "A4"]), (3, 0, 3, "F2", ["C4", "F4", "A4"]), (3, 3, 2, "G2", ["D4", "G4"]),
        (4, 0, 3, "G2", ["D4", "G4", "B4"]), (4, 3, 2, "A2", ["C4", "E4", "A4"]), (5, 0, 3, "G2", ["D4", "G4"]), (5, 3, 2, "F2", ["C4", "F4"]),
        (6, 0, 3, "D2", ["D4", "A4"]), (6, 3, 2, "C2", ["C4", "G4"]), (7, 0, 3, "A2", ["C4", "E4"]), (7, 3, 3, "D2", ["D4", "F#4"]),
    ],
}
# the soft piano under it, written out: (bar, beat, beats, [pitches], dB); what starts with "-" is a bass the clock can take over
HANDS = {
    "carol": [
        (0, 0, 3, "-D2 D3", -8), (0, 1, 1.9, "A3", -12), (0, 3, 2, "D3 A3", -12), (0, 4, 1.4, "D4", -15),
        (1, 0, 3, "-D2 A3", -10), (1, 1, 1.9, "D4", -14), (1, 3, 2, "E3 G3", -12), (1, 4, 1.4, "C4", -14),
        (2, 0, 3, "-D2 G3", -9), (2, 1, 1.9, "C4 E4", -12), (2, 3, 2, "F#3 A3", -11), (2, 4, 1.4, "D4", -15),
        (3, 0, 3, "G2 D3", -8), (3, 1, 1.9, "G3 B3", -11), (3, 3, 2, "E2 E3", -9), (3, 4, 1.0, "G3 B3", -13),
        (4, 0, 3, "F2 F3", -7), (4, 1, 1, "A3", -11), (4, 2, 1, "C4 F4", -11), (4, 3, 2, "F#2 A3", -9), (4, 4, 1.4, "D4 F#4", -12),
        (5, 0, 3, "E2 E3", -7), (5, 1, 1.9, "B3 E4", -11), (5, 3, 2, "A2 D3", -9), (5, 4, 1.4, "A3 D4", -13),
        (6, 0, 5, "D2 D3", -9), (6, 1, 1.9, "A3", -13), (6, 4, 1.4, "A3 D4", -15),
        (7, 0, 3, "C2 C3", -12),
    ],
    "lullaby": [
        (0, 0, 5, "-D2 D3", -8), (0, 1, 1.9, "A3 D4", -12), (0, 4, 1.3, "A3 D4", -14),
        (1, 0, 3, "-D2 D3", -9), (1, 1, 1.8, "A3 D4", -12), (1, 3, 2, "B3", -13), (1, 4, 1.3, "D4 G4", -14),
        (2, 0, 5, "-D2 D3", -8), (2, 1, 1.9, "C4 G4", -12), (2, 4, 1.3, "D4 A4", -14),
        (3, 0, 3, "F2", -7), (3, 1, 1.9, "F4 A4", -12), (3, 3, 2, "G2", -9), (3, 4, 1.3, "D4 G4", -14),
        (4, 0, 3, "G2", -7), (4, 1, 1.9, "G4 B4", -11), (4, 3, 2, "A2", -9), (4, 4, 1.3, "E4 A4", -13),
        (5, 0, 3, "G2", -8), (5, 1, 1.9, "D4 G4", -12), (5, 3, 2, "F2", -9), (5, 4, 1.3, "C4 F4", -14),
        (6, 0, 3, "D2", -8), (6, 1, 1.9, "D4 F4", -13), (6, 3, 2, "C2", -11), (6, 4, 1.3, "C4 G4", -15),
        (7, 0, 3, "A2", -11), (7, 1, 1.9, "C4 E4", -15),
    ],
}
VOICE = {"carol": dict(bank="violin", layer="p", pan=-0.14, vib=None, slide=0.35, lp=2600),
         "lullaby": dict(bank="cello", layer="p", pan=0.12, vib=(5.1, 12.0, 0.28), slide=0.45, lp=1700)}
LEAN = {"carol": {1: -0.015, 2: 0.012, 3: 0.04}, "lullaby": {2: 0.045, 3: 0.02}}   # beats: no singer is a clock
ANSWER = [("A2", "E4"), ("G2", "D4"), ("A2", "E4"), ("C3", "G4")]         # the second stroke of the clock, four bars round


class Clock:
    """Bars of five to seconds: starts[i] is where bar i begins, the last entry is the end."""

    def __init__(self, starts):
        self.s = np.asarray(starts, float)

    def t(self, bar, beat=0.0):
        bar = bar + int(np.floor(beat / 5))
        beat = beat % 5
        if bar < 0:
            return self.s[0] + (bar * 5 + beat) * (self.s[1] - self.s[0]) / 5
        if bar >= len(self.s) - 1:
            d = self.s[-1] - self.s[-2]
            return self.s[-1] + ((bar - len(self.s) + 1) * 5 + beat) * d / 5
        return self.s[bar] + beat / 5 * (self.s[bar + 1] - self.s[bar])

    def d(self, bar, beat, beats):
        return self.t(bar, beat + beats) - self.t(bar, beat)


class Score:
    """Collects what is played, stem by stem. Parts are functions, so that a stem can be rendered without the others."""
    STEMS = ("pulse", "low", "pad", "melody")

    def __init__(self, dur, seed=1611, only=None):
        self.dur, self.seed, self.only, self.parts, self.sheet = dur, seed, only, [], []

    def rng(self, label):
        return np.random.default_rng([self.seed, sum(ord(c) * (i + 7) for i, c in enumerate(label))])

    def add(self, stem, label, fn, **how):
        """fn(rng) -> (start second, stereo); how: gain, pan, wet, lo, hi, width."""
        if self.only is None or stem in self.only:
            self.parts.append((stem, label, fn, how))

    def note(self, who, t, d, p):
        self.sheet.append((float(t), float(d), E.m(p), who))

    def render(self, stem):
        bus = E.Bus(self.dur)
        for s, label, fn, how in self.parts:
            if s == stem:
                bus.add(fn(self.rng(label)), **how)
        return bus.render(E.room())


# ------------------------------------------------------------------------------------------------ the clock
def pulse(sc, ck, bars, level=0.0, second=True, strings=True, colour=True, tag="", bass="D", answers=ANSWER, first=0):
    """The clock over these bars. level: dB, a number or one per bar."""
    lv = np.broadcast_to(level, (len(bars),))
    pn, st = [], []
    for i, b in enumerate(bars):
        v = float(lv[i])
        lo = (bass if isinstance(bass, str) else bass[i % len(bass)])
        t = ck.t(b)
        pn += [(t, ck.d(b, 0, 4.6), lo + "2", v - 5), (t + 0.012, ck.d(b, 0, 4.2), lo + "3", v - 9), (t + 0.02, ck.d(b, 0, 2.4), "A3", v - 15)]
        st += [(t - 0.06, ck.d(b, 0, 1.9), lo + "2", v - 3), (t - 0.04, ck.d(b, 0, 1.8), "A2", v - 6)]
        sc.note("clock", t, ck.d(b, 0, 2), lo + "2")
        if second:
            a, up = answers[(i + first) % len(answers)]
            t = ck.t(b, 2)
            pn += [(t, ck.d(b, 2, 2.9), a, v - 8), (t + 0.015, ck.d(b, 2, 2.6), E.m(a) + 12, v - 14)]
            if colour:
                pn.append((t + 0.03, ck.d(b, 2, 2.8), up, v - 17))
            st += [(t - 0.06, ck.d(b, 2, 2.1), a, v - 6)]
            sc.note("clock", t, ck.d(b, 2, 3), a)
    sc.add("pulse", "keys" + tag, lambda r: E.keys([(t + r.normal(0, 0.006), d, p, g + r.normal(0, 0.5)) for t, d, p, g in pn], r, soft=1.15),
           gain=0.0, pan=-0.10, wet=0.36, lo=45)
    if strings:
        sc.add("pulse", "breath" + tag, lambda r: E.held("celli", st, r, "v1", a=0.42, r=1.15), gain=-3.5, pan=0.16, wet=0.50, lo=52, hi=3000)


def metal(sc, ck, hits, tag="", gain=0.0):
    """Bowed metal: (bar, beat, beats, pitch, dB, pan)."""
    for i, (b, q, n, p, v, pan) in enumerate(hits):
        sc.note("metal", ck.t(b, q), ck.d(b, q, n), p)
        sc.add("pad", f"metal{tag}{i}", lambda r, b=b, q=q, n=n, p=p, v=v: E.held("metal", [(ck.t(b, q), ck.d(b, q, n), p, v)], r, None, a=1.3, r=2.4, turn=9),
               gain=gain, pan=pan, wet=0.72, lo=180, hi=7500)


def breathing(b0, b1, pitch, v, step=10, lap=4.5, swing=2.5):
    """One long low note as slow breaths that overlap: spans for drone(), from bar b0 to bar b1."""
    out, q, i = [], b0 * 5.0, 0
    while q < b1 * 5 - 1:
        n = min(step + lap, b1 * 5 - q)
        out.append((int(q // 5), q % 5, n, pitch, v - (swing if i % 2 else 0)))
        q, i = q + step, i + 1
    return out


def drone(sc, ck, spans, tag="", gain=0.0, a=1.6, r=2.2):
    """What everything stands on: (bar, beat, beats, pitch, dB); the bass up to E2, the cellos above."""
    for b, q, n, p, v in spans:
        sc.note("drone", ck.t(b, q), ck.d(b, q, n), p)
    lows = [(ck.t(b, q), ck.d(b, q, n), p, v) for b, q, n, p, v in spans if E.m(p) < 41]
    mids = [(ck.t(b, q), ck.d(b, q, n), p, v) for b, q, n, p, v in spans if E.m(p) >= 41]
    if lows:
        sc.add("low", "bass" + tag, lambda q: E.held("bass", lows, q, "v1", a=a, r=r, turn=7), gain=gain - 1, pan=0.0, wet=0.28, lo=42, hi=900)
    if mids:
        sc.add("low", "celli" + tag, lambda q: E.held("celli", mids, q, "v1", a=a, r=r), gain=gain, pan=0.08, wet=0.40, lo=52, hi=1800)


def strings(sc, ck, chords, tag="", gain=0.0, a=1.3, r=1.9, wet=0.58, lap=0.5):
    """Held strings in the middle: (bar, beat, beats, [pitches], dB); violas to A4, violins above, cellos below F3."""
    by = {"celli": [], "viole": [], "violini": []}
    for b, q, n, ps, v in chords:
        for p in ps:
            k = E.m(p)
            sc.note("strings", ck.t(b, q), ck.d(b, q, n), p)
            by["celli" if k < 53 else "viole" if k < 68 else "violini"].append((ck.t(b, q) - 0.25, ck.d(b, q, n) + lap, p, v))
    for name, pan, g, hi in (("celli", 0.14, 0, 2500), ("viole", 0.22, 0, 4200), ("violini", -0.3, -1.5, 6000)):
        if by[name]:
            sc.add("pad", name + tag, lambda rr, name=name: E.held(name, by[name], rr, "v1", a=a, r=r), gain=gain + g, pan=pan, wet=wet, lo=90, hi=hi)


# ------------------------------------------------------------------------------------------------ Maria
def sung(ck, which, bars, at, level=0.0, late=0.03, cut=None, last=None, enter=0.0):
    """Bars of the tune as notes and a level curve. at: the bar of the piece on which the first of them falls.
    cut: stop after so many notes of the last bar; last: beats the last note is held; enter: dB under which the first note begins."""
    notes, lev = [], []
    for i, b in enumerate(bars):
        src = TUNE[which][b]
        if cut and i == len(bars) - 1:
            src = src[:cut]
        for j, (q, n, p, how) in enumerate(src):
            end = i == len(bars) - 1 and j == len(src) - 1
            t = ck.t(at + i, q + LEAN[which].get(q, 0)) + late * (1.6 if q == 0 else 1.0)
            n = last if (end and last) else n
            nq = src[j + 1][0] if j + 1 < len(src) and not end else q + n
            d = ck.t(at + i, nq + LEAN[which].get(nq, 0)) + late - t
            if not end and q + n >= 5 - 1e-6:                              # the bow turns between bars, the line does not stop
                again = i + 1 < len(bars) and TUNE[which][bars[i + 1]][0][2] == p
                d -= 0.18 if again else 0.05 if b % 2 == 0 else 0.16
            notes.append((t, d, p, how))
        lev += [(ck.t(at + i, q) + late, v + level - (enter * max(0, 1 - q / 3.5) if i == 0 else 0)) for q, v in SHAPE[which][b]
                if not (cut and i == len(bars) - 1 and q > src[-1][0] + 1)]
    if cut or last:
        t, d = notes[-1][0], notes[-1][1]
        lev = [x for x in lev if x[0] < t + 0.4] + [(t + 0.4 * d, lev[-1][1]), (t + d, lev[-1][1] - 9)]
    return notes, sorted(lev)


def even(part, ns, lv, wet, most=3.5):
    """Recorded notes are never equally loud, and a room takes a little from some and gives to others. So each note is measured as
    it sounds in the room and brought back to where the curve wants it: no note of the tune falls out of the line."""
    t0, x = part
    for _ in range(2):
        y = x * np.float32(np.sqrt(1 - wet)) + E.reverb(x * np.float32(np.sqrt(wet)), E.room())[:len(x)]
        k = (E.kweight(y.astype(np.float64)) ** 2).sum(1)
        off = []
        for t, d, _, _ in ns:
            a, b = int((t + 0.12 * d - t0) * E.SR), int((t + 0.9 * d - t0) * E.SR)
            want = np.interp(np.linspace(t + 0.12 * d, t + 0.9 * d, 20), [q[0] for q in lv], [q[1] for q in lv]).mean()
            off.append(10 * np.log10(k[a:b].mean() + 1e-14) - want if d > 0.25 else np.nan)
        off = np.array(off)
        g = np.clip(np.nanmedian(off) - off, -most, most)
        for i in np.flatnonzero(np.isnan(g)):                            # a grace note goes with the note before it
            g[i] = g[i - 1] if i else 0.0
        pts = [(u, v) for (t, d, _, _), v in zip(ns, g) for u in (t + min(0.05, 0.3 * d), t + d - min(0.05, 0.3 * d))]
        x = x * E.amp(np.interp(np.arange(len(x)) / E.SR + t0, [q[0] for q in pts], [q[1] for q in pts]))[:, None].astype(np.float32)
    return t0, x


def tune(sc, ck, which, bars, at, level=0.0, far=0.0, tag="", cut=None, last=None, up=0, voice=None, gain=0.0, enter=0.0):
    """Maria's tune by the solo instrument. far: 0 in the room with us, 1 somewhere else in the house."""
    v = dict(VOICE[which], **(voice or {}))
    ns, lv = sung(ck, which, bars, at, level, cut=cut, last=last, enter=enter)
    ns = [(t, d, E.m(p) + up, how) for t, d, p, how in ns]
    for t, d, p, _ in ns:
        sc.note("tune", t, d, p)
    wet = 0.34 + 0.5 * far
    sc.add("melody", "tune" + tag, lambda r: even(E.line(v["bank"], ns, lv, sc.dur, r, v["layer"], v["vib"], v["slide"], lp=v["lp"]), ns, lv, wet),
           gain=gain - 5 * far, pan=v["pan"] * (1 + far), wet=wet, lo=120 if v["bank"] == "violin" else 60,
           hi=9000 - 5200 * far)


def hands(sc, ck, which, at, bars=range(8), level=0.0, tag="", bass_from=0, stem="melody"):
    """The soft piano under the tune. Before bar `bass_from` of the tune the clock is still there and plays the low notes itself."""
    ns = []
    for b, q, n, ps, v in HANDS[which]:
        if b in bars:
            for j, p in enumerate(ps.split()):
                if p[0] == "-" and b < bass_from:
                    continue
                ns.append((ck.t(at + b, q) + 0.016 * j, ck.d(at + b, q, n) + 0.22, p.lstrip("-"), level + v - (1.5 * j if q else 2.5 * j)))
    for t, d, p, _ in ns:
        sc.note("hands", t, d, p)
    sc.add(stem, "hands" + tag, lambda r: E.keys([(t + r.normal(0.004, 0.009), d, p, g + r.normal(0, 0.7)) for t, d, p, g in ns], r, soft=1.1),
           gain=0.0, pan=-0.08, wet=0.38, lo=42)


def accordion(sc, ck, notes, tag="", gain=0.0):
    """Someone else's accordion, two rooms away: (bar, beat, beats, pitch, velocity). It knows her tune, so it belongs to it."""
    ns = [(ck.t(b, q), ck.d(b, q, n), p, v) for b, q, n, p, v in notes]
    t0, t1 = min(x[0] for x in ns), max(x[0] + x[1] for x in ns)
    cc = [(t0, 20)] + [(t0 + 0.05 * k, 20 + 82 * float(E.ease(min(1, 0.05 * k / 1.6) * min(1, max(0, (t1 - t0 - 0.05 * k) / 1.8))))) for k in range(int((t1 - t0) / 0.05))]
    sc.add("melody", "accordion" + tag, lambda r: E.font(0, 21, ns, cc), gain=gain, pan=-0.42, wet=0.74, lo=170, hi=2300)


def cimbalom(sc, ck, rolls, tag="", gain=0.0):
    """A cimbalom far off: soft rolls (bar, beat, beats, [pitches], velocity) that swell and go."""
    def part(r):
        ns = []
        for b, q, n, ps, v in rolls:
            t, d = ck.t(b, q), ck.d(b, q, n)
            k, s = 0, 0.0
            while s < d:
                u = s / d
                ns.append((t + s, 0.5, E.m(ps[k % len(ps)]), v * (0.35 + 0.65 * np.sin(np.pi * min(1, u * 1.15)) ** 1.3) + r.normal(0, 3)))
                s += r.normal(0.088, 0.006)
                k += 1
        return E.font(0, 15, ns)
    sc.add("pad", "cimbalom" + tag, part, gain=gain, pan=0.45, wet=0.72, lo=200, hi=3200)
