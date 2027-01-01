#!/usr/bin/env python3
"""The whole score, cue by cue, for the film as the cut says it runs. Notes, not files: change a time, run it again.

    <python with numpy, scipy, numba> audio/score/score.py [--tune carol|lullaby|both] [--cut edit/cut.json] [--only maria,gold] [--sheet]
        -> out/score/<tune>/score.flac    the music alone, as long as the film, each cue at its level in ../cues.json, not dipped
           out/score/<tune>/listen.mp3    the same to listen to on a phone
           out/score/<tune>/cues.json     where each cue starts and ends, how loud it is, what the checks say
    --sheet writes nothing but prints the cue sheet. Without --cut the times come from timing.json (the script's own).
    The film's music, dipped under the voices, is made by ../tools/parts.py, which uses this file.

What the music does (times come from the cut, by the names in timing.py):
  no music before the title. It comes in with it, softly, and has settled when the card goes.
  1  Maria           her tune, plain: one instrument, a soft piano. Another instrument takes it up from further off. The fourth
                     line begins, stops on its second-last step, and the clock is there.
  2  A Student       nothing of hers. One plain low line of cellos, later the clock, patient. No deep basses, no high metal, no
                     half steps: nothing that says "be afraid of him" or "look at him". It is gone when the metal door comes
                     down. When she arrives the clock has stopped and there is one open fifth, her colour; then no music.
  3  The Same Night  the clock and pieces of her tune in the same bars. Each piece gets a little further, none arrives. Two
                     seconds of nothing after "The phone doesn't ring". The clock stops for good when he is arrested.
  4  Twelve Pages    one soft low note to a page. Nothing under the interview. Then the cut to gold: everything plays. It ends with
                     Ina Suci's last word; two seconds of room. Under the headlines only what belongs under her tune, without
                     the tune. Under her photograph the last line: the only time that it ends.
  Nothing ever plays under a real recording; this file checks that itself. No stroke of the clock falls on a cut.
"""
import argparse
import hashlib
import inspect
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import engine as E
import music as M
import timing

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "out/score")
LEVELS = os.path.join(ROOT, "audio/cues.json")
PRE, TAIL = 1.0, 4.5                                                      # seconds kept before and after each cue
CUES = []
# the second voice of the tune: where the violin sings first, a cello answers an octave lower, and the other way round
OTHER = {"carol": (dict(bank="cello", layer="p", pan=0.18, vib=(5.0, 11.0, 0.3), slide=0.4, lp=1700), -12),
         "lullaby": (dict(bank="violin", layer="p", pan=-0.20, vib=None, slide=0.35, lp=2600), 12)}
ONE = [("A2", "E4")]                                                      # the clock's answer while her tune sounds: always the same
# the low line of chapter 2: whole steps, fourths and fifths, so it walks and never creeps (pitch, beats)
PLAIN = [("D3", 3), ("C3", 2), ("A2", 5), ("C3", 3), ("D3", 2), ("G2", 5), ("A2", 5), ("D3", 5), ("C3", 5), ("G2", 3), ("A2", 2), ("D3", 5), ("A2", 5)]


def cue(name, start, end, out=1.0):
    """start, end: names of turns in timing.py. The cue is silent at `end`: its last `out` seconds fade. Where the next cue begins
    at that very moment it may ring on for two seconds under it."""
    def keep(fn):
        CUES.append(dict(name=name, start=start, end=end, out=out, fn=fn))
        return fn
    return keep


class Cue:
    """What a cue function gets: the score it writes into, the tune, and clocks that start at a turn of the film."""

    def __init__(self, c, at, which, cuts=()):
        self.at, self.which, self.t0, self.t1 = at, which, at[c["start"]], at[c["end"]]
        self.sc = M.Score(self.t1 - self.t0 + PRE + TAIL, seed=1611 + sum(map(ord, c["name"])))
        self.name, self.cuts = c["name"], [x for x in cuts if self.t0 - 0.3 < x < self.t1 + 0.3]

    def T(self, turn, plus=0.0):
        """a turn of the film in this cue's own seconds"""
        return (self.at[turn] if isinstance(turn, str) else turn) + plus - self.t0 + PRE

    def clock(self, turn, plus=0.0, bar=M.BAR, n=60, strokes=None):
        """bars of five, the first one beginning at this turn. strokes: the beats on which the clock strikes; then the bars may
        begin up to 0.9 s later, so that no stroke falls on a cut of the picture"""
        t = self.T(turn, plus)
        if strokes and self.cuts:
            def near(d):
                r = (np.array([self.T(x) for x in self.cuts])[:, None] - t - d - np.array(strokes) * bar / 5) % bar
                return float(np.maximum(0, 0.28 - np.minimum(r, bar - r)).sum()) + 0.01 * d
            t += min(np.arange(0, 0.91, 0.05), key=near)
        return M.Clock(t + np.arange(n + 1) * bar)

    def n(self, ck, turn, plus=0.0):
        """beats from the clock's start to a turn"""
        return (self.T(turn, plus) - ck.s[0]) / (ck.s[1] - ck.s[0]) * 5

    def q(self, ck, turn, plus=0.0):
        """(bar, beat) of a turn on a clock"""
        x = self.n(ck, turn, plus)
        return int(np.floor(x / 5)), x % 5

    def beats(self, ck, seconds):
        return seconds / (ck.s[1] - ck.s[0]) * 5


def low_line(sc, ck, notes, tag="", gain=0.0):
    """The one voice of chapter 2: cellos, close to the string, each note tied into the next. notes: (bar, beat, beats, pitch, dB)"""
    top = [(ck.t(b, q), ck.d(b, q, n) + 0.45, p, v) for b, q, n, p, v in notes]
    for b, q, n, p, v in notes:
        sc.note("low line", ck.t(b, q), ck.d(b, q, n), p)
    sc.add("low", "line" + tag, lambda r: E.held("celli", top, r, "v1", a=0.7, r=1.0, turn=8), gain=gain, pan=0.10, wet=0.42, lo=52, hi=1400)


def walk(c, ck, start, end, level=-14.0, tag="", seq=PLAIN, grey=-25.0):
    """The low line from one beat of the clock to another, however far that is; the last note is held. Over it two violas on an open
    fifth, very soft: daylight, not fog."""
    x, notes, i = start, [], 0
    while x < end - 0.8:
        p, n = seq[i % len(seq)]
        n = end - x if end - x - n < 1.6 else n
        notes.append((int(np.floor(x / 5)), x % 5, n, p, level - (1.5 if i % 2 else 0)))
        x, i = x + n, i + 1
    low_line(c.sc, ck, notes, tag)
    M.strings(c.sc, ck, [(int(np.floor(start / 5)), start % 5 + 1, end - start - 1, ["A3", "D4"], grey)], "grey" + tag, a=3.0, r=2.0)


def under(sc, ck, which, bars, at, level, tag="", bass=None, a=1.1, r=1.6):
    """The strings that belong to these bars of the tune, from bar `at` of the cue. bass: dB of the basses, None: none."""
    ch = [(at + bars.index(b), q, n, lo, up) for b, q, n, lo, up in M.CHORDS[which] if b in bars]
    M.strings(sc, ck, [(b, q, n, up, level) for b, q, n, lo, up in ch], tag, a=a, r=r)
    if bass is not None:
        M.drone(sc, ck, [(b, q, n + 0.35, lo, bass) for b, q, n, lo, up in ch], tag, a=min(a, 1.2), r=r)


def other(sc, ck, which, bars, at, level, tag, **how):
    v, up = OTHER[which]
    M.tune(sc, ck, which, bars, at, level=level, up=up, voice=v, tag=tag, **how)


# ================================================================================================ 1. Maria
@cue("maria", "title", "student")
def maria(c):
    sc, w, ck = c.sc, c.which, c.clock("maria", 0.3)
    n = int(c.n(ck, "student") / 5)                                       # whole bars of the chapter, usually twelve
    # the title: up from nothing, two strokes of the clock in the middle of the card, and back down as it goes
    b, q = c.q(ck, "title", 0.35)
    card = c.beats(ck, c.T("maria") - c.T("title"))
    M.strings(sc, ck, [(b, q, card + 0.4, ["D3", "A3", "D4"], -14.5), (b, q + 1.3, card - 1.0, ["A4"], -19)], "title", a=2.5, r=3.0)
    M.metal(sc, ck, [(b, q + 0.2, card - 1.6, "D5", -17, 0.35), (b, q + 2.6, card - 2.4, "A5", -22, -0.35)], "title")
    M.pulse(sc, ck, [-1], -5.5, tag="title", colour=False, answers=ONE)
    M.drone(sc, ck, M.breathing(-card / 5 + 0.08, n + 0.3, "D2", -18, swing=4), "ison", a=2.4, r=3.0)
    # her tune, plain: three lines, and a soft piano
    M.tune(sc, ck, w, [0, 1, 2, 3, 4, 5], 0, level=-1.0, tag="one", last=2.3, enter=5.0, gain=1.0)
    M.hands(sc, ck, w, 0, bars=range(6), level=-1.5, tag="one")
    M.strings(sc, ck, [(4, 0, 10, ["A3"], -24)], "thread", a=3.0, r=3.0)
    # taken up from further off; an accordion two rooms away knows it too
    k = int(np.clip(n - 2 - 6, 2, 4))
    other(sc, ck, w, list(range(k)), 6, -1.5, "two", far=0.3, last=2.2, enter=3.0)
    under(sc, ck, w, list(range(k)), 6, -19.5, "two")
    up = 0 if w == "carol" else 12
    M.accordion(sc, ck, [(6 + i, q, d, E.m(p) + up, 62) for i in range(k) for q, d, p, _ in M.TUNE[w][i]], "two", gain=-18)
    if n - 2 > 6 + k:                                                     # a longer chapter: the strings wait
        M.strings(sc, ck, [(6 + k, 0, (n - 8 - k) * 5, ["A3", "D4"], -20)], "longer", a=1.6, r=2.0)
    # it is Saturday: the clock. The fourth line begins and waits on its second-last step
    M.pulse(sc, ck, [n - 3, n - 2, n - 1], [-13, -10, -8], tag="sat", answers=ONE, colour=False)
    M.pulse(sc, ck, [n], -9, tag="five", second=False)
    M.tune(sc, ck, w, [6, 7], n - 2, level=-1.0, tag="three", cut=1, last=3.7, enter=3.0, gain=1.0)
    M.strings(sc, ck, [(n - 2, 0, 9, ["A3", "D4"], -20)], "wait", a=1.6, r=2.6)


# ================================================================================================ 2. A Student
@cue("student", "student", "door", out=0.8)
def student(c):
    sc, ck = c.sc, c.clock("student", 0.5, strokes=(0, 2))
    walk(c, ck, 0, c.n(ck, "door", -0.7), -13, "a")
    # he decides: the clock. It stays as quiet as it came
    b, z = max(1, c.q(ck, "decision", 0.2)[0] + 1), c.q(ck, "door", -1.7)
    M.pulse(sc, ck, list(range(b, z[0] + (1 if z[1] >= 2 else 0))), -10, tag="a")


@cue("booked", "booked", "no_words_1", out=1.2)
def booked(c):
    sc, ck = c.sc, c.clock("booked", 0.4, strokes=(0, 2))
    here = c.n(ck, "she_arrived", -0.2)
    walk(c, ck, 0, here, -13.5, "b")
    a, z = c.q(ck, "contact", 0.2)[0] + 1, c.q(ck, "she_arrived", -0.8)
    M.pulse(sc, ck, list(range(a, z[0] + (1 if z[1] >= 2 else 0))), -10, tag="b")
    # she arrives: the clock has stopped. An open fifth in her colour, and for the home that was minutes away one high note
    left = c.n(ck, "no_words_1", -1.5) - here
    M.strings(sc, ck, [(int(here // 5), here % 5, left, ["D3", "A3", "D4"], -18.5)], "here", a=1.6, r=1.3)
    b, q = c.q(ck, "no_words_1", -3.6)
    M.strings(sc, ck, [(b, q, c.beats(ck, 2.2), ["A4", "D5"], -20)], "home", a=1.0, r=1.1)


@cue("never_found", "never_found", "call_999", out=0.9)
def never_found(c):
    ck = c.clock("never_found", 0.5, strokes=(0, 2))
    walk(c, ck, 0, c.n(ck, "call_999", -0.8), -13.5, "c", PLAIN[2:])
    z = c.q(ck, "call_999", -1.6)
    M.pulse(c.sc, ck, list(range(1, z[0] + (1 if z[1] >= 2 else 0))), -10, tag="c", first=1)


@cue("owner", "owner", "bodycam", out=0.9)
def owner(c):
    ck = c.clock("owner", 0.5, strokes=(0, 2))
    walk(c, ck, 0, c.n(ck, "bodycam", -0.8), -13.5, "d")
    z = c.q(ck, "bodycam", -1.6)
    M.pulse(c.sc, ck, list(range(1, z[0] + (1 if z[1] >= 2 else 0))), -10, tag="d")


# ================================================================================================ 3. The Same Night
@cue("same_night", "hospital", "no_ring", out=0.45)
def same_night(c):
    sc, w, ck = c.sc, c.which, c.clock("same_night", 0.3, strokes=(0, 2))
    a = c.n(ck, "hospital", 0.3)
    walk(c, ck, a, 0, -14, "e")
    # the hospital clock becomes a kitchen clock: the same strokes, and now there is somebody in the room
    M.pulse(sc, ck, [-1, 0, 1], [-9.5, -7, -7], tag="e", answers=ONE)
    M.pulse(sc, ck, [2], -8.5, second=False, tag="e2")
    end = c.n(ck, "no_ring", -0.5)
    M.drone(sc, ck, [(-1, 0, end + 5, "D2", -18)], "e", a=1.5, r=0.9)
    M.strings(sc, ck, [(0, 0.2, end, ["A3", "D4"], -19.5)], "e", a=1.6, r=1.0)
    M.tune(sc, ck, w, [0], 0, level=-3.0, tag="f1", last=2.1, enter=2.0, gain=0.5)
    M.tune(sc, ck, w, [1], 1, level=-3.5, tag="f2", cut=3 if w == "carol" else 2, last=2.0, gain=0.5)


@cue("he_tries", "he_tries", "detective")
def he_tries(c):
    sc, w, ck = c.sc, c.which, c.clock("he_tries", 0.3, strokes=(0, 2))
    z = c.q(ck, "detective", -1.8)
    n = z[0] + 1
    M.pulse(sc, ck, list(range(n)), [-9.5, -7.5, -7.5, -7.5] + [-7] * (n - 4) if n >= 4 else [-8] * n, second=z[1] >= 2, tag="f", answers=ONE)
    M.drone(sc, ck, M.breathing(0.2, z[0] + z[1] / 5, "D2", -18, swing=3), "f", a=1.6, r=1.0)
    M.strings(sc, ck, [(0, 1.0, 9.0, ["A3", "D4"], -20)], "f", a=2.0, r=1.6)
    M.tune(sc, ck, w, [2, 3], 2, level=-3.5, tag="f3", cut=3 if w == "carol" else 2, last=2.2, enter=2.0, gain=1.0)
    M.hands(sc, ck, w, 0, bars=[2, 3], level=-5, tag="f3", bass_from=9)
    up = [x[4] for x in M.CHORDS[w] if x[0] in (2, 3)]
    M.strings(sc, ck, [(2, 0, 3, up[0], -18), (2, 3, 2, up[1], -18), (3, 0, 5, up[2], -18), (4, 0, max(2.0, (z[0] - 4) * 5 + z[1]), ["A3", "D4"], -19)], "f3", a=1.2, r=1.6)


@cue("guest", "three_calls", "no_words_2", out=0.9)
def guest(c):
    """The guest comes back and looks in. The music does not look: the clock and one open fifth, as before."""
    sc, w, ck = c.sc, c.which, c.clock("three_calls", 0.4, strokes=(0, 2))
    k = c.q(ck, "third_call", -2.3)[0] + 1                                # where the owner picks up the phone
    M.strings(sc, ck, [(0, 0.3, k * 5 - 0.5, ["D3", "A3"], -19), (0, 5, k * 5 - 6, ["D4"], -21)], "g", a=1.8, r=2.0)
    M.pulse(sc, ck, list(range(k)), [-8.5] + [-7.5] * (k - 1), tag="g")
    # somebody picks up the phone: her highest line, and it is broken off when they go in
    M.tune(sc, ck, w, [4, 5], k, level=-4.0, tag="f4", cut=1, last=1.0, enter=2.0, gain=1.0)
    ch = [x for x in M.CHORDS[w] if x[0] == 4]
    M.strings(sc, ck, [(k + b - 4, q, n, up, -17.5) for b, q, n, lo, up in ch], "f4", a=0.9, r=1.6)
    M.drone(sc, ck, [(k + b - 4, q, n + 0.3, lo, -17) for b, q, n, lo, up in ch], "f4", a=0.9, r=1.2)
    b, q = c.q(ck, "find_her", -0.8)
    M.strings(sc, ck, [(b, q, c.beats(ck, c.T("no_words_2", -1.2) - ck.t(b, q)), ["D3", "A3"], -19.5)], "g2", a=0.9, r=0.9)


@cue("her_name", "her_car", "books_again", out=0.7)
def her_name(c):
    sc, w, ck = c.sc, c.which, c.clock("her_name", 0.2)
    b, q = c.q(ck, "her_car", 0.4)
    z = c.q(ck, "books_again", -1.2)
    n = z[0] * 5 + z[1]
    M.strings(sc, ck, [(b, q, 5 - q if b < 0 else 2, ["D3", "A3"], -19.5), (0, 0, n, ["A3", "D4"], -19)], "h", a=1.5, r=1.5)
    M.drone(sc, ck, [(b, q, 5 - q if b < 0 else 2, "D2", -18), (0, 0, min(n, 9), "D2", -19)], "h", a=1.4, r=1.6)
    M.tune(sc, ck, w, [6, 7], 0, level=-0.5, tag="f5", cut=1, last=min(3.8, n - 5.2), enter=3.0, gain=1.0)
    M.hands(sc, ck, w, -6, bars=[6], level=-3.0, tag="f5")


@cue("books_again", "books_again", "arrest", out=0.9)
def books_again(c):
    """The last time that the clock is heard."""
    ck = c.clock("books_again", 0.5, strokes=(0, 2))
    walk(c, ck, 0, c.n(ck, "arrest", -0.9), -13.5, "i")
    z = c.q(ck, "arrest", -2.4)
    M.pulse(c.sc, ck, list(range(z[0] + (1 if z[1] >= 2 else 0))) or [0], -9, tag="i")


@cue("four", "his_name", "pages")
def four(c):
    """No clock any more. Strings, and the first thing that she sang, left open over the turn to the last chapter."""
    sc, w, ck = c.sc, c.which, c.clock("his_name", 2.0)
    k = c.clock("other_people", 0.2)
    n = c.beats(ck, k.t(0) - ck.t(0))
    M.drone(sc, ck, [(-1, 3.2, n + 2, "D2", -18)], "j", a=1.6, r=1.8)
    a = n / 3
    M.strings(sc, ck, [(0, 0, a, ["D3", "A3"], -19), (0, a, a, ["D3", "G3", "D4"], -18.5), (0, 2 * a, a + 0.3, ["E3", "A3", "D4"], -18)], "j", a=1.5, r=1.8)
    M.strings(sc, k, [(0, 0.2, 4.6, ["A3", "D4"], -19.5)], "k", a=1.2, r=1.8)
    M.tune(sc, k, w, [0], 0, level=-0.5, tag="f6", last=2.4, enter=3.0, gain=1.0)


# ================================================================================================ 4. Twelve Pages
@cue("pages", "pages", "interview", out=1.6)
def pages(c):
    """Bare: one soft low note to a page, an octave of the felt piano with one cello in it. It comes a second after the page has turned,
    never on the cut, and the steps go down. For the flowers, two violas. The last note rings until the recording is switched on."""
    sc, ck = c.sc, c.clock("pages", 0.3)
    keys, line = [], []
    turns = [("pages", "D"), ("first_story", "C"), ("untrue", "A"), ("pleads", "G"), ("doctors", "F"), ("sentence", "G"), ("screen_on", "D")]
    for i, (turn, p) in enumerate(turns):
        t = c.T(turn, 1.0)
        z = (c.T(turns[i + 1][0], 1.2) if i + 1 < len(turns) else c.T("interview", -1.2)) - t
        lo, hi = (2, 3) if p in "DC" else (1, 2)
        keys += [(t, 6.0, f"{p}{lo}", -10.5), (t + 0.02, 5.5, f"{p}{hi}", -13)]
        line.append((t - 0.4, z + 0.3, f"{p}{hi}", -17))
        sc.note("page", t, 5.5, f"{p}{lo}")
        sc.note("page", t, z, f"{p}{hi}")
    sc.add("pulse", "pages", lambda r: E.keys(keys, r, soft=1.15), pan=-0.08, wet=0.46, lo=40)
    sc.add("low", "pages", lambda r: E.held("celli", line, r, "v1", a=1.6, r=2.2, turn=8), pan=0.10, wet=0.46, lo=52, hi=1300)
    b, q = c.q(ck, "flowers", 0.6)
    M.strings(sc, ck, [(b, q, c.beats(ck, 6.5), ["A3", "D4"], -19)], "flowers", a=2.0, r=3.0)


@cue("gold", "gold", "gold_ends", out=0.8)
def gold(c):
    """The music stops being careful. Everything that knows the tune plays its first half; the last note is over before her words are."""
    sc, w = c.sc, c.which
    span = c.t1 - c.t0 - 0.05
    k = int(np.clip(round((span / M.BAR - 0.15)), 2, 6))                  # usually three bars; the tempo gives way a little
    bar = np.clip(span / (k + 0.16), 4.05, 5.0)
    ck = c.clock("gold", 0.05, bar=bar)
    bars, tail = list(range(k)), c.n(ck, "gold_ends", -0.85) - k * 5
    M.tune(sc, ck, w, bars, 0, level=0.5, tag="g", last=2.0 + max(-0.4, min(1.0, tail)), gain=3.0)
    other(sc, ck, w, bars[1:], 1, -2.0, "g2", far=0.15, last=2.0 + max(-0.5, min(0.8, tail)), enter=3.0, gain=0.5)
    M.hands(sc, ck, w, 0, bars=bars, level=0.5, tag="g")
    under(sc, ck, w, bars, 0, -14.0, "g", bass=-14.5, a=0.35, r=1.0)
    up = 0 if w == "carol" else 12
    M.accordion(sc, ck, [(i, q, d, E.m(p) - 12 + up, 66) for i in bars for q, d, p, _ in M.TUNE[w][i]], "g", gain=-14)
    M.cimbalom(sc, ck, [(1, 3.0, 1.9, ["G3", "C4"] if w == "carol" else ["D4", "G4"], 56)], "g", gain=-15)
    M.metal(sc, ck, [(0, 0.2, 6, "D5", -22, 0.3)], "g")


@cue("headlines", "headlines", "page_six", out=1.1)
def headlines(c):
    """What belongs under her tune, without the tune: piano and strings play lines three and four, and nobody sings."""
    sc, w, ck = c.sc, c.which, c.clock("headlines", 0.5)
    end, at, x = c.n(ck, "page_six", -1.3), 0, 4
    while at * 5 < end - 1.0:
        n = min(5.0, end - at * 5)
        b = x if x < 7 else 6
        ch = [(at, q, min(d, n - q), lo, up) for bb, q, d, lo, up in M.CHORDS[w] if bb == b and q < n - 0.8]
        M.strings(sc, ck, [(i, q, d, up, -19) for i, q, d, lo, up in ch], f"n{at}", a=1.5, r=1.7)
        M.drone(sc, ck, [(i, q, d + 0.35, lo, -20) for i, q, d, lo, up in ch], f"n{at}", a=1.5, r=1.7)
        if n >= 4:
            M.hands(sc, ck, w, at - b, bars=[b], level=-3.0, tag=f"n{at}", stem="pad")
        at, x = at + 1, x + 1 if x < 6 else 0


@cue("home", "photograph", "last_room", out=0.9)
def home(c):
    """The last line of the tune, alone. It begins as the tune began, and this time it comes home. The last note and its room are
    over when the picture changes."""
    sc, w = c.sc, c.which
    hold = 2.7
    ck = c.clock("photograph", 0.3, bar=(c.t1 - c.t0 - 0.3 - 1.5) / (8 + hold) * 5)
    M.tune(sc, ck, w, [6, 7], 0, level=0.0, tag="end", last=hold, enter=3.0, gain=3.0)
    roll = [("D2", -12), ("A2", -15), ("D3", -16), ("F#3", -16), ("A3", -18)]
    for p, _ in roll:
        sc.note("hands", ck.t(1, 3), 4, p)
    sc.add("melody", "hands-end", lambda r: E.keys([(ck.t(1, 3) + 0.09 * i, 7.0, p, g) for i, (p, g) in enumerate(roll)], r, soft=1.0), pan=-0.08, wet=0.44, lo=42)


# ------------------------------------------------------------------------------------------------ building
def shape(c, at):
    """The gain over a cue's own seconds: 1, and the fade at its end; where the next cue begins at once, two seconds more."""
    span = at[c["end"]] - at[c["start"]]
    n = int((span + PRE + TAIL) * E.SR)
    t = np.arange(n) / E.SR - PRE
    joined = any(0 <= at[d["start"]] - at[c["end"]] < 0.05 for d in CUES if d is not c)
    z, w = (span + 2.0, 2.0) if joined else (span, c["out"])
    return (np.cos(np.clip((t - z + w) / w, 0, 1) * np.pi / 2) ** 2).astype(np.float32)


def render(c, at, which, cuts=()):
    """The four stems of one cue, from the store if nothing has changed."""
    me = Cue(c, at, which, cuts)
    helpers = (low_line, walk, under, other, Cue.clock)
    key = hashlib.sha1(("".join(open(os.path.join(HERE, f)).read() for f in ("engine.py", "music.py")) + inspect.getsource(c["fn"]) + "".join(map(inspect.getsource, helpers))
                        + repr((OTHER, PLAIN, ONE, which, [round(x - me.t0, 3) for x in me.cuts]))
                        + json.dumps({k: round(v - me.t0, 3) for k, v in at.items() if me.t0 - 1 <= v <= me.t1 + 1})).encode()).hexdigest()[:12]
    d = os.path.join(OUT, "cues")
    files = {s: os.path.join(d, f"{c['name']}.{which}.{s}.{key}.flac") for s in M.Score.STEMS}
    c["fn"](me)
    out = {}
    for s in M.Score.STEMS:
        if not any(p[0] == s for p in me.sc.parts):
            continue
        if os.path.exists(files[s]):
            out[s] = E.read(files[s])
            continue
        out[s] = me.sc.render(s)
        old = sorted((f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(f"{c['name']}.{which}.{s}.")), key=lambda f: os.path.getmtime(os.path.join(d, f)))
        for f in old[:-3]:                                                # the last few versions stay: two cuts can be worked on in turn
            os.remove(os.path.join(d, f))
        E.write(files[s], out[s])
    return me, out


def play(T, which, levels, only=None):
    """Every cue: (cue, its Cue, {stem: samples at the cue's level}, first sample in the film, what was measured). levels:
    {cue: [LUFS where nobody speaks, LUFS under the words]}; only the first is used here."""
    at, cuts = T["at"], sorted(v[0] for v in T.get("shots", {}).values())
    for c in CUES:
        if only and c["name"] not in only:
            continue
        me, parts = render(c, at, which, cuts)
        g = shape(c, at)
        parts = {s: x[:len(g)] * g[:len(x), None] for s, x in parts.items()}
        total = np.zeros((len(g), 2), np.float32)
        for x in parts.values():
            total[:len(x)] += x
        _, mom, short = E.lufs(total)                                     # how loud the cue is where it is playing; no moment far over that
        loud = max(float(np.percentile(mom[mom > mom.max() - 20], 75)), float(short.max()) - 3)
        gain = E.amp(levels[c["name"]][0] - loud)
        rep = dict(cue=c["name"], start=round(me.t0, 2), end=round(me.t1, 2), seconds=round(me.t1 - me.t0, 2), level=levels[c["name"]], loudest_3s=round(float(short.max() + E.db(gain)), 1),
                   steepest=E.jumps(total)[:2], clicks=[round(t - PRE + me.t0, 2) for t in E.clicks(total)][:5])
        yield c, me, {s: x * np.float32(gain) for s, x in parts.items()}, int(round((me.t0 - PRE) * E.SR)), rep


def wrong(total, T):
    """Where there is music and should be none: under a real recording, and before the title."""
    bad = []
    spans = [(k, s + 0.02, e) for k, (kind, s, e, _) in T["lines"].items() if kind == "v"] + [("before the title", 0, T["at"]["title"])]
    for k, a, b in spans:
        x = total[int(a * E.SR):int(b * E.SR)]
        if len(x) and np.abs(x).max() > 10 ** (-66 / 20):
            bad.append((k, round(float(E.db(np.abs(x).max())), 1)))
    return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--tune", default="both", choices=["carol", "lullaby", "both"])
    a.add_argument("--cut", help="the edit's own file; without it timing.json")
    a.add_argument("--only", help="cue names, for a look at single cues (writes them to out/score/<tune>/try/)")
    a.add_argument("--sheet", action="store_true")
    a = a.parse_args()
    T = timing.from_cut(json.load(open(a.cut, encoding="utf8"))) if a.cut else json.load(open(os.path.join(HERE, "timing.json"), encoding="utf8"))
    at, levels = T["at"], json.load(open(LEVELS, encoding="utf8"))["music"]
    if a.sheet:
        for c in CUES:
            s, e = at[c["start"]], at[c["end"]]
            print(f"{int(s) // 60}:{s % 60:04.1f}-{int(e) // 60}:{e % 60:04.1f}  {c['name']:12s} {e - s:5.1f} s = {(e - s) / M.BAR:5.2f} bars")
        return
    for which in (["carol", "lullaby"] if a.tune == "both" else [a.tune]):
        folder = os.path.join(OUT, which)
        os.makedirs(os.path.join(folder, "try"), exist_ok=True)
        N, rep = int(round(T["length"] * E.SR)), []
        total = np.zeros((N, 2), np.float32)
        for c, me, parts, i, r in play(T, which, levels, a.only.split(",") if a.only else None):
            rep.append(r)
            print(json.dumps(r), flush=True)
            x = sum(np.pad(x, ((0, max(map(len, parts.values())) - len(x)), (0, 0))) for x in parts.values())
            if a.only:
                E.write(os.path.join(folder, "try", c["name"] + ".flac"), x)
            p, z = max(0, i), min(N, i + len(x))
            total[p:z] += x[p - i:z - i]
        if a.only:
            continue
        bad = wrong(total, T)
        E.write(os.path.join(folder, "score.flac"), total)
        json.dump(dict(tune=which, length=T["length"], whole=E.report(total, which), music_where_there_should_be_none=bad, cues=rep), open(os.path.join(folder, "cues.json"), "w"), indent=1)
        y, _ = E.limiter(total * E.amp(-18.0 - E.lufs(total)[0]), -1.5)
        wav = os.path.join(folder, "listen.part.wav")
        E.write(wav, y)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", "-id3v2_version", "3", "-metadata", f"title=The whole score, {which}",
                        os.path.join(folder, "listen.mp3")], check=True)
        os.remove(wav)
        print(which, "done; music where there should be none:", bad or "nowhere")


if __name__ == "__main__":
    main()
