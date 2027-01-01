#!/usr/bin/env python3
"""The whole score, cue by cue, for the film as timing.json says it runs. Notes, not files: change a time, run it again.

    <python with numpy, scipy, numba> audio/score/score.py [--tune carol|lullaby|both] [--only maria,gold] [--sheet]
        -> out/score/<tune>/{pulse,low,pad,melody}.flac   four stems, as long as the film, 48 kHz 24 bit
           out/score/<tune>/score.flac                    their sum
           out/score/<tune>/cues.json                     where each cue starts and ends, how loud it is
           out/score/<tune>/listen.mp3                    the music alone, to listen to on a phone
    --sheet writes nothing but prints the cue sheet.

What the music does (times come from timing.json, by the names in "at"):
  no music before the title. It comes in with it, softly, and has settled when the card goes.
  1  Maria           her tune, plain: one instrument, a soft piano. Another instrument takes it up from further off. The fourth
                     line begins, stops on its second-last step, and the clock is there.
  2  A Student       nothing of hers. One low line; then the clock, patient. It is gone when the metal door comes down.
                     When she arrives there is one held note; then no music.
  3  The Same Night  the clock and pieces of her tune in the same bars. Each piece gets a little further, none arrives. Two
                     seconds of nothing after "The phone doesn't ring". The clock stops for good when he is arrested.
  4  Twelve Pages    one low note to a page. Nothing under the interview. Then the cut to gold: everything plays, and her tune
                     gets as far as the beginning of its last line. Nothing at the empty chair. Under her photograph the
                     last line, alone: the only time that it ends.
  Nothing ever plays under a real recording; this file checks that itself. No cue swells at what he plans, none quickens for him.
"""
import argparse
import hashlib
import inspect
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import engine as E
import music as M

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "out/score")
PRE, TAIL = 1.0, 4.5                                                      # seconds kept before and after each cue
CUES = []
# the second voice of the tune: where the violin sings first, a cello answers an octave lower, and the other way round
OTHER = {"carol": (dict(bank="cello", layer="p", pan=0.18, vib=(5.0, 11.0, 0.3), slide=0.4, lp=1700), -12),
         "lullaby": (dict(bank="violin", layer="p", pan=-0.20, vib=None, slide=0.35, lp=2600), 12)}
ONE = [("A2", "E4")]                                                      # the clock's answer while her tune sounds: no B flat against her B


def cue(name, start, end, out=1.0, ring=0.0):
    """start, end: names of turns in timing.json. The cue is silent at `end`: its last `out` seconds fade. With ring > 0 the
    room may sound that many seconds longer."""
    def keep(fn):
        CUES.append(dict(name=name, start=start, end=end, out=out, ring=ring, fn=fn))
        return fn
    return keep


class Cue:
    """What a cue function gets: the score it writes into, the tune, and clocks that start at a turn of the film."""

    def __init__(self, c, at, which):
        self.at, self.which, self.t0, self.t1 = at, which, at[c["start"]], at[c["end"]]
        self.sc = M.Score(self.t1 - self.t0 + PRE + TAIL, seed=1611 + sum(map(ord, c["name"])))
        self.name = c["name"]

    def T(self, turn, plus=0.0):
        """a turn of the film in this cue's own seconds"""
        return (self.at[turn] if isinstance(turn, str) else turn) + plus - self.t0 + PRE

    def clock(self, turn, plus=0.0, bar=M.BAR, n=40):
        """bars of five, the first one beginning at this turn"""
        return M.Clock(self.T(turn, plus) + np.arange(n + 1) * bar)

    def q(self, ck, turn, plus=0.0):
        """(bar, beat) of a turn on a clock"""
        x = (self.T(turn, plus) - ck.s[0]) / (ck.s[1] - ck.s[0]) * 5
        return int(np.floor(x / 5)), x % 5

    def beats(self, ck, seconds):
        return seconds / (ck.s[1] - ck.s[0]) * 5


def low_line(sc, ck, notes, tag="", gain=0.0, deep=True):
    """The one voice of chapter 2: cellos, close to the string, each note tied into the next; basses an octave below.
    notes: (bar, beat, beats, pitch, dB)"""
    top = [(ck.t(b, q), ck.d(b, q, n) + 0.45, p, v) for b, q, n, p, v in notes]
    for b, q, n, p, v in notes:
        sc.note("low line", ck.t(b, q), ck.d(b, q, n), p)
    sc.add("low", "line" + tag, lambda r: E.held("celli", top, r, "v1", a=0.5, r=0.9, turn=8), gain=gain, pan=0.10, wet=0.42, lo=52, hi=1500)
    if deep:
        sub = [(t, d, E.m(p) - 12 if E.m(p) - 12 >= 26 else E.m(p), v - 2.5) for t, d, p, v in top]
        sc.add("low", "deep" + tag, lambda r: E.held("bass", sub, r, "v1", a=0.6, r=1.0, turn=7), gain=gain, pan=-0.04, wet=0.30, lo=40, hi=700)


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
@cue("maria", "title", "student", ring=1.4)
def maria(c):
    sc, w, ck = c.sc, c.which, c.clock("maria")
    # the title: up from nothing, two strokes of the clock in the middle of the card, and back down as it goes
    b, q = c.q(ck, "title", 0.35)
    card = c.beats(ck, c.T("maria") - c.T("title"))
    M.strings(sc, ck, [(b, q, card + 0.4, ["D3", "A3", "D4"], -14.5), (b, q + 1.3, card - 1.0, ["A4"], -19)], "title", a=2.5, r=3.0)
    M.metal(sc, ck, [(b, q + 0.2, card - 1.6, "D5", -17, 0.35), (b, q + 2.6, card - 2.4, "A5", -22, -0.35)], "title")
    M.pulse(sc, ck, [-1], -5.5, tag="title", colour=False, answers=ONE)
    M.drone(sc, ck, M.breathing(-card / 5 + 0.08, 12.4, "D2", -18, swing=4), "ison", a=2.4, r=3.0)
    # her tune, plain: three lines, and a soft piano
    M.tune(sc, ck, w, [0, 1, 2, 3, 4, 5], 0, level=-1.0, tag="one", last=2.3, enter=5.0, gain=1.0)
    M.hands(sc, ck, w, 0, bars=range(6), level=-1.5, tag="one")
    M.strings(sc, ck, [(4, 0, 10, ["A3"], -24)], "thread", a=3.0, r=3.0)
    # taken up from further off; an accordion two rooms away knows it too
    other(sc, ck, w, [0, 1, 2, 3], 6, -1.5, "two", far=0.3, last=2.2, enter=3.0)
    under(sc, ck, w, [0, 1, 2, 3], 6, -19.5, "two")
    up = 0 if w == "carol" else 12
    M.accordion(sc, ck, [(6 + i, q, n, E.m(p) + up, 62) for i in range(4) for q, n, p, _ in M.TUNE[w][i]], "two", gain=-18)
    # it is Saturday: the clock. The fourth line begins and waits on its second-last step
    M.pulse(sc, ck, [9, 10, 11], [-13, -10, -8], tag="sat", answers=ONE, colour=False)
    M.pulse(sc, ck, [12], -6.5, tag="five", answers=[("Bb2", "D4")])
    M.tune(sc, ck, w, [6, 7], 10, level=-1.0, tag="three", cut=1, last=3.7, enter=3.0, gain=1.0)
    M.strings(sc, ck, [(10, 0, 9, ["A3", "D4"], -20)], "wait", a=1.6, r=2.6)


# ================================================================================================ 2. A Student
@cue("student", "student", "door", out=0.8)
def student(c):
    sc, ck = c.sc, c.clock("student")
    low_line(sc, ck, [(0, 0, 3, "D3", -12), (0, 3, 2, "C3", -13), (1, 0, 5, "Bb2", -12), (2, 0, 3, "A2", -13), (2, 3, 2, "Bb2", -12), (3, 0, 5, "G2", -13),
                      (4, 0, 5, "A2", -14), (5, 0, 3, "D3", -13), (5, 3, 2, "C3", -14), (6, 0, 5, "Bb2", -13), (7, 0, 3, "A2", -14), (7, 3, 2, "G2", -14),
                      (8, 0, 5, "F2", -14), (9, 0, 5, "E2", -14)], "a")
    M.metal(sc, ck, [(3, 2, 7, "A5", -24, 0.3), (7, 1, 7, "E6", -27, -0.35)], "a")
    # he decides: the clock, and under it one held D. It stays as quiet as it came
    b = max(1, c.q(ck, "decision", -0.6)[0] + 1)
    last = c.q(ck, "door", -1.7)
    bars = list(range(b, last[0] + (1 if last[1] >= 2 else 0)))
    M.pulse(sc, ck, bars, [-9] + [-7] * (len(bars) - 1), tag="a")
    M.drone(sc, ck, M.breathing(b, last[0] + last[1] / 5 + 0.2, "D2", -18, swing=3), "a", a=1.8, r=1.2)
    M.metal(sc, ck, [(b + 1, 1, 7, "D5", -22, 0.35)], "b")


@cue("booked", "booked", "no_words_1", out=1.2)
def booked(c):
    sc, ck = c.sc, c.clock("booked", 0.1)
    low_line(sc, ck, [(0, 0, 5, "D3", -14), (1, 0, 3, "F3", -14), (1, 3, 2, "E3", -14), (2, 0, 5, "D3", -14), (3, 0, 3, "Bb2", -14), (3, 3, 2, "A2", -14)], "b")
    M.metal(sc, ck, [(1, 3, 7, "A5", -25, -0.3), (4, 1, 7, "E6", -27, 0.35)], "c")
    a, z = c.q(ck, "contact", -0.3)[0] + 1, c.q(ck, "she_arrived", -0.6)
    bars = list(range(a, z[0] + (1 if z[1] >= 2 else 0)))
    M.pulse(sc, ck, bars, [-9] + [-8] * (len(bars) - 1), tag="b")
    # she arrives: the clock has stopped. One low note, and for the home that was minutes away one high one
    M.drone(sc, ck, [(a, 0, c.beats(ck, c.T("no_words_1", -1.4) - ck.t(a)), "D2", -18)], "b", a=1.8, r=1.3)
    b, q = c.q(ck, "no_words_1", -3.6)
    M.strings(sc, ck, [(b, q, c.beats(ck, 2.2), ["A4", "D5"], -20)], "home", a=1.0, r=1.1)


@cue("never_found", "never_found", "call_999", out=0.9)
def never_found(c):
    sc, ck = c.sc, c.clock("never_found", 0.15)
    low_line(sc, ck, [(0, 0, 5, "D3", -14), (1, 0, 3, "Bb2", -14), (1, 3, 2, "A2", -14), (2, 0, 4, "G2", -14)], "c")
    M.pulse(sc, ck, [0, 1, 2], [-8, -8, -8], tag="c", first=1)


@cue("owner", "owner", "bodycam", out=0.9)
def owner(c):
    sc, ck = c.sc, c.clock("owner", 0.15)
    z = c.q(ck, "bodycam", -1.6)
    low_line(sc, ck, [(0, 0, 5, "D3", -14), (1, 0, 3, "C3", -14), (1, 3, 2, "Bb2", -14), (2, 0, 5, "A2", -14), (3, 0, max(1.2, z[1]), "A2", -15)][:z[0] + 2], "d")
    M.pulse(sc, ck, list(range(z[0])), -8, tag="d")
    M.pulse(sc, ck, [z[0]], -8.5, second=z[1] > 2, tag="d2", answers=ONE)
    M.metal(sc, ck, [(1, 1, 7, "D5", -24, 0.3)], "d")


# ================================================================================================ 3. The Same Night
@cue("same_night", "hospital", "no_ring", out=0.45)
def same_night(c):
    sc, w, ck = c.sc, c.which, c.clock("same_night")
    b, q = c.q(ck, "hospital", 0.2)
    low_line(sc, ck, [(b, q, 5 - q + (5 if b < -4 else 0), "D3", -14), (-3, 0, 5, "Bb2", -14), (-2, 0, 5, "A2", -14), (-1, 0, 5.5, "D3", -15)], "e")
    # the hospital clock becomes a kitchen clock: the same strokes, and now there is somebody in the room
    M.pulse(sc, ck, [-1, 0, 1], [-9, -7.5, -8], tag="e", answers=ONE)
    M.pulse(sc, ck, [2], -10, second=False, tag="e2")
    M.drone(sc, ck, [(-1, 0, 12.5, "D2", -18)], "e", a=1.5, r=0.9)
    M.strings(sc, ck, [(0, 0.2, 11, ["A3", "D4"], -19.5)], "e", a=1.6, r=1.0)
    M.tune(sc, ck, w, [0], 0, level=-1.0, tag="f1", last=2.1, enter=3.0, gain=0.5)
    M.tune(sc, ck, w, [1], 1, level=-2.0, tag="f2", cut=3 if w == "carol" else 2, last=2.0, gain=0.5)


@cue("he_tries", "he_tries", "detective", out=1.0)
def he_tries(c):
    sc, w, ck = c.sc, c.which, c.clock("he_tries", 0.15)
    z = c.q(ck, "detective", -1.8)
    n = z[0] + 1
    M.pulse(sc, ck, list(range(n)), [-9.5, -8, -8.5, -8.5] + [-8] * (n - 4) if n >= 4 else [-9] * n, second=z[1] >= 2, tag="f", answers=ONE)
    M.drone(sc, ck, M.breathing(0.2, z[0] + z[1] / 5, "D2", -18, swing=3), "f", a=1.6, r=1.0)
    M.strings(sc, ck, [(0, 2.5, 7.5, ["A3", "D4"], -20)], "f", a=2.0, r=1.6)
    M.tune(sc, ck, w, [2, 3], 2, level=-0.5, tag="f3", cut=3 if w == "carol" else 2, last=2.2, enter=3.0, gain=1.0)
    M.hands(sc, ck, w, 0, bars=[2, 3], level=-3.5, tag="f3", bass_from=9)
    up = [x[4] for x in M.CHORDS[w] if x[0] in (2, 3)]
    M.strings(sc, ck, [(2, 0, 3, up[0], -18), (2, 3, 2, up[1], -18), (3, 0, 5, up[2], -18), (4, 0, max(2.0, (z[0] - 4) * 5 + z[1]), ["A3", "D4"], -19)], "f3", a=1.2, r=1.6)


@cue("guest", "three_calls", "no_words_2", out=0.9)
def guest(c):
    sc, w, ck = c.sc, c.which, c.clock("three_calls", 0.1)
    g, k = c.q(ck, "guest", -0.5)[0] + 1, c.q(ck, "third_call", -2.3)[0] + 1       # where he comes back; where the owner picks up the phone
    M.strings(sc, ck, [(0, 0.3, g * 5 - 0.5, ["D3", "A3"], -19), (0, 5, g * 5 - 6, ["D4"], -21)], "g", a=1.8, r=2.0)
    M.pulse(sc, ck, list(range(k)), [-8.5] * g + [-10] * (k - g), tag="g")
    steps = [("D3", 5), ("C3", 3), ("Bb2", 2), ("A2", 5), ("G2", 5), ("A2", 5)]
    q, line = g * 5.0, []
    for p, n in steps:
        if q + n <= k * 5 + 0.01:
            line.append((int(q // 5), q % 5, n, p, -14.5))
            q += n
    low_line(sc, ck, line, "g")
    M.drone(sc, ck, [(0, 0.4, g * 5, "D2", -19)], "g", a=1.6, r=1.6)
    # somebody picks up the phone: her highest line, and it is broken off when they go in
    M.tune(sc, ck, w, [4, 5], k, level=-0.5, tag="f4", cut=1, last=1.0, enter=3.0, gain=1.0)
    ch = [x for x in M.CHORDS[w] if x[0] == 4]
    M.strings(sc, ck, [(k + b - 4, q, n, up, -17.5) for b, q, n, lo, up in ch], "f4", a=0.9, r=1.6)
    M.drone(sc, ck, [(k + b - 4, q, n + 0.3, lo, -17) for b, q, n, lo, up in ch], "f4", a=0.9, r=1.2)
    b, q = c.q(ck, "find_her", -0.8)
    M.drone(sc, ck, [(b, q, c.beats(ck, c.T("no_words_2", -1.0) - ck.t(b, q)), "D2", -19)], "g2", a=0.9, r=0.9)


@cue("her_name", "her_car", "books_again", out=0.7)
def her_name(c):
    sc, w, ck = c.sc, c.which, c.clock("her_name", 0.1)
    b, q = c.q(ck, "her_car", 0.35)
    z = c.q(ck, "books_again", -1.2)
    n = z[0] * 5 + z[1]
    M.strings(sc, ck, [(b, q, 5 - q if b < 0 else 2, ["D3", "A3"], -19.5), (0, 0, n, ["A3", "D4"], -19)], "h", a=1.5, r=1.5)
    M.drone(sc, ck, [(b, q, 5 - q if b < 0 else 2, "D2", -18), (0, 0, min(n, 9), "D2", -19)], "h", a=1.4, r=1.6)
    M.tune(sc, ck, w, [6, 7], 0, level=-0.5, tag="f5", cut=1, last=min(3.8, n - 5.2), enter=3.0, gain=1.0)
    M.hands(sc, ck, w, -6, bars=[6], level=-3.0, tag="f5")


@cue("books_again", "books_again", "arrest", out=0.9)
def books_again(c):
    """The last time that the clock is heard."""
    sc, ck = c.sc, c.clock("books_again", 0.1)
    z = c.q(ck, "arrest", -2.6)
    low_line(sc, ck, [(0, 0, 5, "D3", -14), (1, 0, max(2.0, (z[0] - 1) * 5 + z[1] + 1.2), "A2", -14)], "i")
    bars = list(range(z[0] + (1 if z[1] >= 2 else 0))) or [0]
    M.pulse(sc, ck, bars, -7.5, tag="i")


@cue("four", "his_name", "pages", ring=2.0)
def four(c):
    """No clock any more. Strings, and the first thing that she sang, left open over the turn to the last chapter."""
    sc, w, ck = c.sc, c.which, c.clock("his_name", 2.0)
    k = c.clock("other_people", 0.1)
    n = c.beats(ck, k.t(0) - ck.t(0))
    M.drone(sc, ck, [(-1, 3.2, n + 2, "D2", -18)], "j", a=1.6, r=1.8)
    a = n / 3
    M.strings(sc, ck, [(0, 0, a, ["D3", "A3"], -19), (0, a, a, ["D3", "G3", "D4"], -18.5), (0, 2 * a, a + 0.3, ["E3", "A3", "D4"], -18)], "j", a=1.5, r=1.8)
    M.strings(sc, k, [(0, 0.2, 4.2, ["A3", "D4"], -19.5)], "k", a=1.2, r=1.8)
    M.tune(sc, k, w, [0], 0, level=-0.5, tag="f6", last=2.4, enter=3.0, gain=1.0)


# ================================================================================================ 4. Twelve Pages
@cue("pages", "pages", "last_of_him", out=1.5)
def pages(c):
    """Bare: one low note to a page, an octave of the felt piano, and the steps go down. For the flowers, two violas."""
    sc, ck = c.sc, c.clock("pages", 0.3)
    notes = []
    for turn, lo, hi, v in (("pages", "D2", "D3", -7), ("first_story", "C2", "C3", -8.5), ("untrue", "Bb1", "Bb2", -8.5), ("pleads", "A1", "A2", -8.5),
                            ("doctors", "G1", "G2", -9), ("sentence", "A1", "A2", -8)):
        t = c.T(turn, 0.3 if turn == "pages" else 0.1)
        notes += [(t, 5.5, lo, v), (t + 0.02, 5.0, hi, v - 3.5)]
        sc.note("page", t, 5.5, lo)
        sc.note("page", t, 5.5, hi)
    sc.add("pulse", "pages", lambda r: E.keys(notes, r, soft=1.1), pan=-0.08, wet=0.46, lo=40)
    M.drone(sc, ck, [(0, 0.5, 9, "D2", -19)], "l", a=1.8, r=3.0)
    b, q = c.q(ck, "flowers", 0.4)
    M.strings(sc, ck, [(b, q, c.beats(ck, 6.5), ["A3", "D4"], -19)], "flowers", a=2.0, r=3.0)
    b, q = c.q(ck, "pleads", 0.3)
    M.drone(sc, ck, [(b, q, 11, "A1", -20)], "m", a=2.0, r=3.0)


@cue("gold", "gold", "page_six", out=1.1)
def gold(c):
    """The music stops being careful. Everything that knows the tune plays it; its last line begins and is not finished."""
    sc, w = c.sc, c.which
    span = c.t1 - c.t0
    n = int(np.clip(round((span + 0.6) / M.BAR), 5, 8))                   # usually seven bars, the tempo gives way a little
    ck = c.clock("gold", 0.05, bar=(span - 0.05) / n)
    bars = list(range(n))
    M.tune(sc, ck, w, bars, 0, level=0.5, tag="g", cut=1 if n == 8 else None, last=3.0 if n == 8 else 2.0, gain=3.0)
    other(sc, ck, w, bars[2:6], 2, -2.0, "g2", far=0.15, last=2.0, enter=3.0, gain=0.5)
    M.hands(sc, ck, w, 0, bars=[b for b in bars if b < 7], level=0.5, tag="g")
    under(sc, ck, w, bars, 0, -14.0, "g", bass=-14.5, a=0.35, r=1.5)
    up = 0 if w == "carol" else 12
    M.accordion(sc, ck, [(i, q, d, E.m(p) - 12 + up, 66) for i in bars[:6] for q, d, p, _ in M.TUNE[w][i]], "g", gain=-14)
    rolls = [(1, 3.0, 1.9, ["G3", "C4"] if w == "carol" else ["D4", "G4"], 56), (3, 3.0, 1.9, ["E4", "B3"] if w == "carol" else ["D4", "G4"], 56),
             (5, 3.0, 1.9, ["D4", "A3"] if w == "carol" else ["C4", "E4"], 54)]
    M.cimbalom(sc, ck, [x for x in rolls if x[0] < n], "g", gain=-15)
    M.metal(sc, ck, [(0, 0.2, 7, "D5", -22, 0.3), (4, 0, 6, "A5", -25, -0.3)], "g")


@cue("home", "photograph", "last_room", ring=3.5)
def home(c):
    """The last line of the tune, alone. It begins as the tune began, and this time it comes home."""
    sc, w = c.sc, c.which
    hold = 3.2
    ck = c.clock("photograph", 0.3, bar=(c.t1 - c.t0 - 0.5) / (8 + hold) * 5)
    M.tune(sc, ck, w, [6, 7], 0, level=0.0, tag="end", last=hold, enter=3.0, gain=3.0)
    roll = [("D2", -12), ("A2", -15), ("D3", -16), ("F#3", -16), ("A3", -18)]
    for p, _ in roll:
        sc.note("hands", ck.t(1, 3), 6, p)
    sc.add("melody", "hands-end", lambda r: E.keys([(ck.t(1, 3) + 0.09 * i, 7.0, p, g) for i, (p, g) in enumerate(roll)], r, soft=1.0), pan=-0.08, wet=0.44, lo=42)


# ------------------------------------------------------------------------------------------------ building
def shape(c, at):
    """The gain over a cue's own seconds: 1, and the fade at its end."""
    n = int((at[c["end"]] - at[c["start"]] + PRE + TAIL) * E.SR)
    t = np.arange(n) / E.SR - PRE
    span = at[c["end"]] - at[c["start"]]
    z = span + c["ring"]
    w = c["out"] if not c["ring"] else max(1.0, c["ring"] * 0.8)
    return (np.cos(np.clip((t - z + w) / w, 0, 1) * np.pi / 2) ** 2).astype(np.float32)


def render(c, at, which):
    """The four stems of one cue, from the store if nothing has changed."""
    key = hashlib.sha1(("".join(open(os.path.join(HERE, f)).read() for f in ("engine.py", "music.py")) + inspect.getsource(c["fn"]) + inspect.getsource(low_line)
                        + inspect.getsource(under) + inspect.getsource(other) + repr(OTHER) + which
                        + json.dumps({k: round(v - at[c["start"]], 3) for k, v in at.items() if at[c["start"]] - 1 <= v <= at[c["end"]] + 1})).encode()).hexdigest()[:12]
    d = os.path.join(OUT, "cues")
    files = {s: os.path.join(d, f"{c['name']}.{which}.{s}.{key}.flac") for s in M.Score.STEMS}
    me = Cue(c, at, which)
    c["fn"](me)
    n = me.sc.dur
    have = {s for s, _, _, _ in me.sc.parts}
    out = {}
    for s in M.Score.STEMS:
        if s not in have:
            continue
        if os.path.exists(files[s]):
            out[s] = E.read(files[s])
        else:
            x = me.sc.render(s)
            for old in [f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(f"{c['name']}.{which}.{s}.")]:
                os.remove(os.path.join(d, old))
            E.write(files[s], x)
            out[s] = x
    return me, out, n


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--tune", default="both", choices=["carol", "lullaby", "both"])
    a.add_argument("--only", help="cue names, for a look at single cues (writes them to out/score/<tune>/try/)")
    a.add_argument("--sheet", action="store_true")
    a.add_argument("--timing", default=os.path.join(HERE, "timing.json"))
    a = a.parse_args()
    T = json.load(open(a.timing, encoding="utf8"))
    at = T["at"]
    only = a.only.split(",") if a.only else None
    if a.sheet:
        for c in CUES:
            s, e = at[c["start"]], at[c["end"]]
            print(f"{int(s) // 60}:{s % 60:04.1f}-{int(e) // 60}:{e % 60:04.1f}  {c['name']:12s} {e - s:5.1f} s = {(e - s) / M.BAR:5.2f} bars")
        return
    for which in (["carol", "lullaby"] if a.tune == "both" else [a.tune]):
        folder = os.path.join(OUT, which)
        os.makedirs(folder, exist_ok=True)
        N = int(T["length"] * E.SR)
        stems = {s: np.zeros((N, 2), np.float32) for s in M.Score.STEMS} if not only else None
        rep = []
        for c in CUES:
            if only and c["name"] not in only:
                continue
            me, parts, _ = render(c, at, which)
            g = shape(c, at)
            i = int(round((me.t0 - PRE) * E.SR))
            total = np.zeros((len(g), 2), np.float32)
            for s, x in parts.items():
                x = x[:len(g)] * g[:len(x), None]
                total[:len(x)] += x
                if stems:
                    a0, b0 = max(0, i), min(N, i + len(x))
                    stems[s][a0:b0] += x[a0 - i:b0 - i]
            I, mom, short = E.lufs(total)
            rep.append(dict(cue=c["name"], start=me.t0, end=me.t1, seconds=round(me.t1 - me.t0, 2), lufs=round(I, 1), loudest_3s=round(float(short.max()), 1),
                            steepest=E.jumps(total)[:2], clicks=[round(t - PRE + me.t0, 2) for t in E.clicks(total)][:5]))
            print(json.dumps(rep[-1]), flush=True)
            if only:
                E.write(os.path.join(folder, "try", c["name"] + ".flac"), total)
        if only:
            continue
        for s, x in stems.items():
            E.write(os.path.join(folder, s + ".flac"), x)
        total = sum(stems.values())
        bad = []
        for k, (kind, s, e, _) in T["lines"].items():                     # nothing may sound under a real recording
            if kind == "v":
                x = total[int((s + 0.02) * E.SR):int(e * E.SR)]
                if len(x) and np.abs(x).max() > 10 ** (-66 / 20):
                    bad.append((k, round(float(E.db(np.abs(x).max())), 1)))
        x = total[:int(at["title"] * E.SR)]
        if np.abs(x).max() > 1e-4:
            bad.append(("before the title", round(float(E.db(np.abs(x).max())), 1)))
        E.write(os.path.join(folder, "score.flac"), total)
        json.dump(dict(tune=which, timing=os.path.relpath(a.timing, ROOT), length=T["length"], whole=E.report(total, which), music_where_there_should_be_none=bad, cues=rep),
                  open(os.path.join(folder, "cues.json"), "w"), indent=1)
        I, _, _ = E.lufs(total)
        y, _ = E.limiter(total * E.amp(-18.0 - I), -1.5)
        wav = os.path.join(folder, "listen.part.wav")
        E.write(wav, y)
        import subprocess
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", "-id3v2_version", "3", "-metadata", f"title=The whole score, {which}",
                        os.path.join(folder, "listen.mp3")], check=True)
        os.remove(wav)
        print(which, "done; music where there should be none:", bad or "nowhere")


if __name__ == "__main__":
    main()
