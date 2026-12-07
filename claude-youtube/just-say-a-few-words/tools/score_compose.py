#!/usr/bin/env python3
"""POV: Someone Says Just Say a Few Words: the score, written note by note as data on the narration clock.

    /home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_compose.py      (from the production folder)

Writes audio/score/score_events.json (TWELVE's sampler: upright piano, grand piano, cello; rendered by
tools/score_render.py with TWELVE's bank read in place) and audio/score/score_gm.json (the band that bank lacks,
General MIDI through fluidsynth and FluidR3_GM: kalimba, marimba, highlife guitar, acoustic bass, pizzicato strings,
clarinet, bassoon, muted trumpet, horns and brass, vibraphone, glockenspiel, xylophone, celesta, harp, a karaoke organ,
timpani, hand percussion). tools/score_build.py renders both and masters out/score.wav. The plan, section by section,
is audio/score/SCORE.md. (The method is Starts Next Monday's tools/score_compose.py, itself TWELVE's and The D-Word's:
the helpers below are Monday's; the sections, stop-downs and checks are this episode's.)

Nothing here is a typed time. Every section, stop-down, lick and sting hangs off a spoken word: `on()` is where a
phrase starts, snapped to the narration's envelope (out/vo/narration.wav), and `pause_after()` / `pause_before()` are
the breaths around it, also from the envelope (words.json's word ends run on into the pauses). Re-time the voice and
the score follows.

All in E-flat major (C minor is its relative). The wedding is a warm Afro-pop groove (a kalimba hook, highlife guitar,
congas and shaker, a bouncing bass); the walk to the mic is a comic tension in C minor that grows until it stops dead
on "Silence."; the three mistakes are cheeky (a walking bass, a muted trumpet in the breaths, a honk for each mistake:
one, two, three); the life story is a long-winded celesta waltz that sags into the cold rice; the rescue plan is steady
and sincere (a layer joins at each step); the demo speech lifts gently; back at the wedding the groove comes home and
the video ends on its own E-flat chord on the end screen. The music stops dead (the clock's own pause) on "Silence.",
"Quick pause.", "Why? Nobody asked.", "Okay, pause the clock." and "The rice is cold." Leads play only in the
narrator's breaths.

The checks at the end print `checks: all clear` or the problems found.
"""
import json, os, re, sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def P(*a):
    return os.path.join(ROOT, *a)


OUT_SAMP = P('audio', 'score', 'score_events.json')
OUT_GM = P('audio', 'score', 'score_gm.json')
END_SCREEN = 8.0

# ==== the narration: words, and speech spans from the envelope =========================================================
WORDS = json.load(open(P('audio', 'vo', 'words.json')))['words']


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


TOK = [norm(w['w']) for w in WORDS]


def _speech():
    y, sr = sf.read(P('out', 'vo', 'narration.wav'), dtype='float32', always_2d=True)
    y = y.mean(1)
    h = int(0.01 * sr)
    n = len(y) // h
    db = 10 * np.log10((y[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1) + 1e-12)
    thr = max(-50.0, float(np.percentile(db[db > -70], 90)) - 32.0)
    act = db > thr
    spans, i = [], 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]:
                j += 1
            if spans and i * 0.01 - spans[-1][1] < 0.15:
                spans[-1][1] = j * 0.01
            else:
                spans.append([i * 0.01, j * 0.01])
            i = j
        else:
            i += 1
    # a span under 0.15 s is a breath or a click, not a word
    return [[round(a, 2), round(b, 2)] for a, b in spans if b - a >= 0.15], len(y) / sr


SPEECH, NARR = _speech()
TOTAL = round(NARR + END_SCREEN, 3)
LAST_WORD_END = SPEECH[-1][1]


def find(phrase, near=None):
    q = [norm(x) for x in phrase.split()]
    hits = [i for i in range(len(TOK) - len(q) + 1) if TOK[i:i + len(q)] == q]
    if not hits:
        raise SystemExit('score_compose: no words %r in words.json' % phrase)
    if near is None and len(hits) > 1:
        raise SystemExit('score_compose: %r is said %d times (%s); give near=' % (
            phrase, len(hits), ', '.join('%.2f' % WORDS[i]['t0'] for i in hits)))
    i = hits[0] if near is None else min(hits, key=lambda k: abs(WORDS[k]['t0'] - near))
    return i, i + len(q) - 1


def on(phrase, near=None):
    """Where the phrase starts: its first word, snapped to the end of the breath before it when there is one."""
    i, _ = find(phrase, near)
    t0 = WORDS[i]['t0']
    c = [s0 for s0, _ in SPEECH if t0 - 0.45 <= s0 <= t0 + 0.3]
    return round(min(c, key=lambda s0: abs(s0 - t0)), 3) if c else t0


def span_end(phrase, near=None):
    """Where the voice stops after the phrase's last word (the envelope, not words.json)."""
    _, j = find(phrase, near)
    t = WORDS[j]['t0'] + 0.05
    for s0, s1 in SPEECH:
        if s0 <= t < s1:
            return s1
    nxt = [s1 for s0, s1 in SPEECH if t <= s0 <= t + 0.5]     # words.json put the word a little early
    return nxt[0] if nxt else max(s1 for s0, s1 in SPEECH if s1 <= t)


def pause_after(phrase, near=None):
    e = span_end(phrase, near)
    nxt = [s0 for s0, _ in SPEECH if s0 >= e]
    return e, (nxt[0] if nxt else TOTAL)


def pause_before(phrase, near=None):
    t = on(phrase, near)
    prev = [s1 for _, s1 in SPEECH if s1 <= t + 1e-6]
    return (prev[-1] if prev else 0.0), t


def pauses_between(t0, t1, min_len):
    out = []
    for k in range(len(SPEECH) - 1):
        a, b = SPEECH[k][1], SPEECH[k + 1][0]
        if b - a >= min_len and a >= t0 and b <= t1:
            out.append((a, b))
    return out


def speaking(t0, t1):
    """Seconds of speech inside [t0, t1]."""
    return sum(max(0.0, min(t1, s1) - max(t0, s0)) for s0, s1 in SPEECH)


# ==== pitch, chords ===================================================================================================
PC = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9,
      'Bb': 10, 'B': 11, 'Cb': 11}
EB_MAJOR = {3, 5, 7, 8, 10, 0, 2}


def m(name):
    if isinstance(name, (int, np.integer)):
        return int(name)
    mt = re.fullmatch(r'([A-G][b#]?)(-?\d)', name)
    return 12 * (int(mt.group(2)) + 1) + PC[mt.group(1)]


# chord -> (bass pitch class, chord pitch classes)
CH = {'Eb': (3, [3, 7, 10]), 'Ab': (8, [8, 0, 3]), 'Bb': (10, [10, 2, 5]), 'Cm': (0, [0, 3, 7]),
      'Fm': (5, [5, 8, 0]), 'Gm': (7, [7, 10, 2]), 'Bb7': (10, [10, 2, 5, 8]), 'Abmaj7': (8, [8, 0, 3, 7]),
      'Fm7': (5, [5, 8, 0, 3]), 'Gm7': (7, [7, 10, 2, 5]), 'Cm7': (0, [0, 3, 7, 10]), 'Eb/G': (7, [3, 7, 10]),
      'Bb/D': (2, [10, 2, 5]), 'Ab/Eb': (3, [8, 0, 3]), 'Bbsus': (10, [10, 3, 5]), 'Eb6': (3, [3, 7, 10, 0]),
      'Ebmaj7': (3, [3, 7, 10, 2]), 'Abadd9': (8, [8, 0, 3, 10]), 'Ab6': (8, [8, 0, 3, 5]),
      'C7': (0, [0, 4, 7, 10]), 'G7': (7, [7, 11, 2, 5]), 'Cm/Bb': (10, [0, 3, 7])}


def tones(ch, lo, hi):
    pcs = CH[ch][1]
    return [k for k in range(m(lo), m(hi) + 1) if k % 12 in pcs]


def root(ch, lo='G1', hi='F#2'):
    b = CH[ch][0]
    return next(k for k in range(m(lo), m(hi) + 1) if k % 12 == b)


def chord_at(prog, bar, step=0):
    c = prog[bar % len(prog)]
    if isinstance(c, tuple):
        return c[0] if step < 8 else c[1]
    return c


# ==== the clock of each section ========================================================================================
class Grid:
    """Whole bars of 4/4 from t0 to t1 (the tempo is fitted so they fit), 16 steps a bar, a little 16th swing."""

    def __init__(s, name, t0, t1, bpm, swing=0.10):
        n = max(1, int(round((t1 - t0) / (240.0 / bpm))))
        s.name, s.t0, s.t1, s.n = name, t0, t1, n
        s.bar = (t1 - t0) / n
        s.bpm = 240.0 / s.bar
        s.swing = swing
        s.st = s.bar / 16

    def t(s, bar, step=0.0):
        sw = s.swing * s.st if (abs(step - round(step)) < 1e-6 and int(round(step)) % 2 == 1) else 0.0
        return s.t0 + bar * s.bar + step * s.st + sw

    def bars(s, t0=None, t1=None):
        """Bars whose downbeat lies in [t0, t1)."""
        t0 = s.t0 if t0 is None else t0
        t1 = s.t1 if t1 is None else t1
        return [b for b in range(s.n) if t0 - 1e-6 <= s.t(b) < t1 - 1e-6]


GRIDS = []


def grid(*a, **k):
    g = Grid(*a, **k)
    GRIDS.append(g)
    return g


# ==== notes ===========================================================================================================
GM, SAMP = [], []
RNG = np.random.default_rng(20261207)

MARIMBA, KALIMBA, VIBES, GLOCK, CELESTA, GUITAR = 12, 108, 11, 9, 8, 27
ABASS, PIZZ, HARP, TIMP = 32, 45, 46, 47
TPT, TBN, MUTE, HORN, BRASS, BASSOON, CLAR = 56, 57, 59, 60, 61, 70, 71
DRUM = -1
SHAKER, CONGA_LO, CONGA_MUTE, CONGA_OPEN, STICK, SNARE, CRASH, RIDE, SPLASH, KICK, CLAVES, WOOD_HI = \
    70, 64, 62, 63, 37, 38, 49, 51, 55, 36, 75, 76
LEAD_STEMS = {'reeds', 'mute', 'brass', 'chimes', 'harp'}


def hum_t(t, sd=0.006):
    return t + float(np.clip(RNG.normal(0, sd), -2.5 * sd, 2.5 * sd))


def hum_v(v, sd=0.06):
    return v * (1 + float(np.clip(RNG.normal(0, sd), -2 * sd, 2 * sd)))


CHROMATIC_CHORDS = {'C7', 'G7'}     # the two secondary dominants (E natural, B natural): the only chromatic chords


def g(stem, prog, t, dur, pitch, vel, exact=False, chrom=None, bends=None, cc=None, tag='', ch=None):
    k = m(pitch)
    t = t if exact else hum_t(t)
    v = int(np.clip(round(vel if exact else hum_v(vel)), 1, 127))
    if prog != DRUM and k % 12 not in EB_MAJOR and chrom is None:
        chrom = ch if ch in CHROMATIC_CHORDS else '?'
    GM.append(dict(t=round(max(0.0, t), 4), dur=round(dur, 4), stem=stem, prog=prog, midi=k, vel=v,
                   chrom=chrom if prog != DRUM and k % 12 not in EB_MAJOR else None,
                   bends=bends or [], cc=cc or [], tag=tag))


def dr(t, note, vel, dur=0.08, exact=False, stem='perc', tag=''):
    g(stem, DRUM, t, dur, note, vel, exact=exact, tag=tag)


def s(inst, t, dur, pitch, vel, attack=0.004, release=0.3, gain_db=0.0, pan=0.0, send=0.18, exact=False, tag='',
      ch=None, **kw):
    t = t if exact else hum_t(t, 0.008)
    v = float(np.clip(vel if exact else hum_v(vel, 0.05), 0.02, 1.0))
    k = m(pitch)
    e = dict(t=round(max(0.0, t), 4), dur=round(dur, 4), inst=inst, midi=k, vel=round(v, 3), attack=attack,
             release=release, gain_db=gain_db, pan=pan, reverb_send=send, tag=tag)
    chrom = kw.pop('chrom', None)
    if k % 12 not in EB_MAJOR:
        e['chrom'] = chrom or (ch if ch in CHROMATIC_CHORDS else '?')
    e.update(kw)
    SAMP.append(e)


def rolled(inst, t, dur, notes, vel, roll=0.045, **kw):
    """A chord rolled up from the bottom, its top note a little louder (the D-Word's hands)."""
    notes = sorted(m(x) for x in notes)
    for k, n in enumerate(notes):
        v = vel * (1.08 if k == len(notes) - 1 else 1.0)
        s(inst, t + k * roll, dur - k * roll, n, v, exact=True, **kw)


# ---- rhythm section patterns (bars of a Grid) -------------------------------------------------------------------------
def shaker(G, bars, v=1.0):
    for b in bars:
        for st in range(16):
            dr(G.t(b, st), SHAKER, [44, 26, 62, 28][st % 4] * v)


def congas(G, bars, v=1.0):
    pat = [(0, CONGA_LO, 66), (3, CONGA_MUTE, 46), (6, CONGA_OPEN, 60), (7, CONGA_OPEN, 44), (10, CONGA_MUTE, 50),
           (12, CONGA_LO, 58), (14, CONGA_OPEN, 54)]
    for b in bars:
        for st, n, vv in pat:
            dr(G.t(b, st), n, vv * v)


def sticks(G, bars, v=1.0):
    for b in bars:
        for st in (4, 12):
            dr(G.t(b, st), STICK, 52 * v)


def snare_roll(t0, t1, v0, v1, rate=0.048, note=SNARE):
    n = max(2, int((t1 - t0) / rate))
    for k in range(n):
        dr(t0 + k * rate, note, v0 + (v1 - v0) * k / (n - 1), dur=0.04, exact=True, tag='roll')


def timp_roll(t0, t1, pitch, v0, v1, rate=0.075):
    n = max(2, int((t1 - t0) / rate))
    for k in range(n):
        g('timp', TIMP, t0 + k * rate, rate * 1.4, pitch, v0 + (v1 - v0) * k / (n - 1), exact=True, tag='roll')


def cym_swell(t0, t1, v0, v1, rate=0.06):
    n = max(2, int((t1 - t0) / rate))
    for k in range(n):
        dr(t0 + k * rate, RIDE, v0 + (v1 - v0) * (k / (n - 1)) ** 1.5, dur=0.05, exact=True, tag='swell')


def bass_afro(G, bars, prog, v=1.0):
    for b in bars:
        c = chord_at(prog, b)
        r = root(c)
        nx = root(chord_at(prog, b + 1))
        fifth = r + 7 if r + 7 <= m('Bb2') else r - 5
        appr = nx + 2 if (nx + 2) % 12 in EB_MAJOR else nx + 1
        for st, n, d, vv in [(0, r, 2.6, 92), (3, r, 0.8, 58), (6, fifth, 1.6, 74), (10, r + 12, 0.8, 60),
                             (12, r, 1.6, 80), (14, appr, 1.6, 66)]:
            g('bass', ABASS, G.t(b, st), d * G.st, n, vv * v)


def bass_walk(G, bars, prog, v=1.0):
    for b in bars:
        c = chord_at(prog, b)
        r = root(c)
        pcs = CH[c][1]
        third = next(k for k in range(r + 1, r + 12) if k % 12 == pcs[1])
        fifth = next(k for k in range(r + 1, r + 12) if k % 12 == pcs[2])
        nx = root(chord_at(prog, b + 1))
        appr = nx - 1 if (nx - 1) % 12 in EB_MAJOR else nx + 1
        if abs(appr - fifth) > 7:
            appr = appr + 12 if appr < fifth else appr - 12
        chrom = None if appr % 12 in EB_MAJOR else 'approach'
        for k, n in enumerate([r, third, fifth, appr]):
            g('bass', ABASS, G.t(b, 4 * k), 3.3 * G.st, n, (86 if k == 0 else 70) * v, chrom=chrom if k == 3 else None,
              ch=c)


def bass_oompah(G, bars, prog, v=1.0):
    for b in bars:
        c = chord_at(prog, b)
        r = root(c)
        fifth = r + 7 if r + 7 <= m('Bb2') else r - 5
        for k, n in enumerate([r, fifth, r, fifth]):
            g('bass', ABASS, G.t(b, 4 * k), 2.2 * G.st, n, (88 if k % 2 == 0 else 64) * v)


def bass_long(G, bars, prog, v=1.0, halves=True):
    for b in bars:
        for st in ((0, 8) if halves else (0,)):
            c = chord_at(prog, b, st)
            g('bass', ABASS, G.t(b, st), (7.4 if halves else 15.4) * G.st, root(c), (78 if st == 0 else 64) * v)


def kalimba(G, bars, prog, v=1.0, lo='G4', hi='G5'):
    for b in bars:
        c = chord_at(prog, b)
        tt = tones(c, lo, hi)
        top = tones(c, hi, 'Eb6')[:1] or tt[-1:]
        fig = [tt[0], tt[-1], tt[1 % len(tt)], top[0], tt[1 % len(tt)], tt[-1], tt[0], tt[-1]]
        acc = [1.0, 0.7, 0.8, 1.0, 0.7, 0.85, 1.0, 0.7]
        for k, (n, a) in enumerate(zip(fig, acc)):
            if k == 5 and b % 2 == 1:
                continue
            g('kalimba', KALIMBA, G.t(b, 2 * k), 1.8 * G.st, n, 64 * a * v, ch=c)


def marimba(G, bars, prog, v=1.0, lo='Bb3', hi='Eb5'):
    for b in bars:
        for st, idx, vv in [(0, 0, 70), (3, -1, 52), (6, 1, 62), (8, -2, 50), (10, 0, 60), (13, -1, 50), (14, 1, 56)]:
            c = chord_at(prog, b, st)
            tt = tones(c, lo, hi)
            g('marimba', MARIMBA, G.t(b, st), 1.5 * G.st, tt[idx % len(tt)], vv * v, ch=c)


def guitar(G, bars, prog, v=1.0):
    """Highlife picking: thirds and sixths on the chord, short."""
    for b in bars:
        c = chord_at(prog, b)
        tt = tones(c, 'G4', 'Eb6')
        for st, idx in [(0, 2), (2, 0), (3, 1), (5, 2), (7, 3), (8, 1), (10, 2), (11, 0), (13, 1), (14, 3)]:
            g('guitar', GUITAR, G.t(b, st), 1.2 * G.st, tt[idx % len(tt)], 50 * v, ch=c)


def pizz_chops(G, bars, prog, v=1.0, lo='Bb3', hi='Bb4'):
    for b in bars:
        for st in (2, 6, 10, 14):
            c = chord_at(prog, b, st)
            for n in tones(c, lo, hi)[:3]:
                g('pizz', PIZZ, G.t(b, st), 0.9 * G.st, n, 50 * v, ch=c)


def pizz_tiptoe(G, bars, prog, v=1.0, lo='C4', hi='C5'):
    for b in bars:
        c = chord_at(prog, b)
        tt = tones(c, lo, hi)
        fig = [(0, 0), (2, 1), (4, 2), (8, 1), (10, 2), (12, -1)]
        for st, idx in fig:
            g('pizz', PIZZ, G.t(b, st), 0.8 * G.st, tt[idx % len(tt)], 58 * v, ch=c)


def upright_bounce(G, bars, prog, v=1.0):
    """The upright's oom-pah: a low chord tone on 1 and 3, a chord on the off-beats."""
    for b in bars:
        for st in (0, 8):
            c = chord_at(prog, b, st)
            lo = [k for k in tones(c, 'Eb3', 'D4')][:1]
            s('piano_upright', G.t(b, st), 0.35 * G.bar / 2, lo[0], 0.34 * v, release=0.12, pan=-0.12, ch=c)
        for st in (2, 6, 10, 14):
            c = chord_at(prog, b, st)
            for n in tones(c, 'G4', 'F5')[:3]:
                s('piano_upright', G.t(b, st), 0.8 * G.st, n, 0.24 * v, release=0.1, pan=-0.12, ch=c)


def upright_lazy(G, bars, prog, v=1.0):
    for b in bars:
        c = chord_at(prog, b)
        rolled('piano_upright', G.t(b, 0), 0.55 * G.bar, [root(c, 'Ab2', 'G3')] + tones(c, 'Bb3', 'Bb4')[:3], 0.26 * v,
               roll=0.05, release=0.35, pan=-0.1)
        c2 = chord_at(prog, b, 8)
        for n in tones(c2, 'C4', 'C5')[:3]:
            s('piano_upright', G.t(b, 6), 1.6 * G.st, n, 0.18 * v, release=0.2, pan=-0.1)
        if c2 != c:
            rolled('piano_upright', G.t(b, 8), 0.45 * G.bar, [root(c2, 'Ab2', 'G3')] + tones(c2, 'Bb3', 'Bb4')[:3],
                   0.22 * v, roll=0.05, release=0.35, pan=-0.1)


def upright_steady(G, bars, prog, v=1.0, rh=True, lh=True):
    """Sincere: a soft pulse of eighths in the right hand, the bass note held in the left."""
    for b in bars:
        for st in ((0, 8) if lh else ()):
            c = chord_at(prog, b, st)
            s('piano_upright', G.t(b, st), 7.5 * G.st, root(c, 'Eb2', 'D3'), 0.30 * v, release=0.4, pan=-0.08)
        if rh:
            for st in range(0, 16, 2):
                c = chord_at(prog, b, st)
                for n in tones(c, 'Bb3', 'Ab4')[:3]:
                    s('piano_upright', G.t(b, st), 1.7 * G.st, n, (0.20 if st % 4 == 0 else 0.15) * v, release=0.15,
                      pan=-0.08)


def lick(stem, prog, t0, seq, v=1.0, **kw):
    """A lead phrase: (dt, dur, pitch, vel) from t0."""
    for dt, d, n, vv in seq:
        g(stem, prog, t0 + dt, d, n, vv * v, exact=True, **kw)


def chime(t, notes, step=0.11, v=1.0, ring=None, until=None):
    """The ARRIVALS board's chime: vibraphone, a glockenspiel an octave up, softly. It rings to `until` (the end of
    the breath) and no more than 0.2 s past it."""
    if ring is None:
        ring = max(0.2, until - t - (len(notes) - 1) * step + 0.15)
    for k, n in enumerate(notes):
        last = k == len(notes) - 1
        g('chimes', VIBES, t + k * step, ring if last else step * 1.6, n, (78 if last else 70) * v, exact=True,
          tag='board')
        g('chimes', GLOCK, t + k * step, 0.25, m(n) + 12, 34 * v, exact=True, tag='board')


def brass_hit(t, top, dur, v=1.0, crash=True, timp='Eb2', low=('Eb3', 'Bb3')):
    for n in top:
        g('brass', BRASS, t, dur, n, 100 * v, exact=True, tag='hit')
    g('brass', TPT, t, dur, top[-1], 84 * v, exact=True, tag='hit')
    for n in low:
        g('brass', TBN, t, dur, n, 92 * v, exact=True, tag='hit')
    if timp:
        g('timp', TIMP, t, 0.5, timp, 104 * v, exact=True, tag='hit')
    if crash:
        dr(t, CRASH, 96 * v, exact=True, tag='hit')
        dr(t, KICK, 90 * v, exact=True, tag='hit')



# ==== this episode's own instruments, figures and helpers ==============================================================
XYLO, ORGAN = 13, 16
LEAD_STEMS |= {'xylo', 'organ'}


class Waltz(Grid):
    """Whole bars of 3/4 (12 steps a bar), for the life story."""

    def __init__(s, name, t0, t1, bpm, swing=0.0):
        n = max(1, int(round((t1 - t0) / (180.0 / bpm))))
        s.name, s.t0, s.t1, s.n = name, t0, t1, n
        s.bar = (t1 - t0) / n
        s.bpm = 180.0 / s.bar
        s.swing = swing
        s.st = s.bar / 12


def waltz(*a, **k):
    G = Waltz(*a, **k)
    GRIDS.append(G)
    return G


def breath_lick(stem, prog, a, b, seq, v=1.0, lead=0.04, tail=0.06, **kw):
    """A lick fitted into the breath a..b: squeezed (never stretched) so its last note ends `tail` s before the voice."""
    end = seq[-1][0] + seq[-1][1]
    k = min(1.0, (b - a - lead - tail) / end)
    lick(stem, prog, a + lead, [(dt * k, d * k, n, vv) for dt, d, n, vv in seq], v, **kw)


def honks(a, b, n):
    """MISTAKE n: n quick muted-trumpet honks on B-flat4 and a sag to G4, one honk for each mistake, in the breath."""
    step = min(0.13, (b - a - 0.25) / (n + 1))
    seq = [(k * step, step * 0.7, 'Bb4', 88) for k in range(n)] + \
          [(n * step, max(0.08, min(0.3, b - a - 0.1 - n * step)), 'G4', 84)]
    lick('mute', MUTE, a + 0.03, seq, tag='honk')


def nervous(G, bars, prog, v=1.0):
    """The panic's pizzicato: scurrying eighths on the chord, the root on the beat."""
    for b in bars:
        c = chord_at(prog, b)
        tt = tones(c, 'G3', 'G4')
        for k, idx in enumerate([0, 2, 1, 2, 0, 2, 1, -1]):
            g('pizz', PIZZ, G.t(b, 2 * k), 0.9 * G.st, tt[idx % len(tt)], (62 if k % 2 == 0 else 46) * v, ch=c)


def bass_stab(G, bars, prog, v=1.0):
    """A sneaky bass: short root stabs on the off-beats, the fifth before the bar line."""
    for b in bars:
        c = chord_at(prog, b)
        r = root(c)
        fifth = r + 7 if r + 7 <= m('Bb2') else r - 5
        for st, n, vv in [(0, r, 88), (3, r, 58), (6, r, 72), (8, r, 84), (11, r, 58), (14, fifth, 70)]:
            g('bass', ABASS, G.t(b, st), 1.2 * G.st, n, vv * v, ch=c)


def bass_heart(G, bars, prog, v=1.0):
    """Lub-dub: the bass as a pounding heart (two quick notes on 1 and on 3)."""
    for b in bars:
        for st in (0, 8):
            c = chord_at(prog, b, st)
            g('bass', ABASS, G.t(b, st), 1.0 * G.st, root(c), 92 * v, ch=c)
            g('bass', ABASS, G.t(b, st + 2), 1.4 * G.st, root(c), 70 * v, ch=c)


def hook(G, bars, prog, v=1.0):
    """The wedding hook on the kalimba: an arpeggio up and a turn, a little brighter than the series' figure."""
    for b in bars:
        c = chord_at(prog, b)
        tt = tones(c, 'Bb4', 'Bb5')
        top = tones(c, 'C6', 'Eb6')[:1] or tt[-1:]
        fig = [(0, tt[0], 1.0), (2, tt[1], 0.75), (4, tt[2], 0.85), (6, top[0], 1.0), (7, tt[-1], 0.7),
               (10, tt[2], 0.85), (12, tt[1], 0.75), (14, tt[2], 0.8)]
        for st, n, a in fig:
            if st == 7 and b % 2 == 1:
                continue
            g('kalimba', KALIMBA, G.t(b, st), 1.8 * G.st, n, 66 * a * v, ch=c)


def waltz_band(G, bars, prog, v=1.0, tune=True, upright=True):
    """The life story's waltz: a pizzicato oom-pah-pah, the upright's soft chords on 2 and 3, a dutiful celesta tune
    that goes nowhere (down the chord and back, every bar the same shape)."""
    for b in bars:
        c = chord_at(prog, b)
        g('bass', ABASS, G.t(b, 0), 3.4 * G.st, root(c), 70 * v, ch=c)
        for st in (4, 8):
            for n in tones(c, 'G3', 'G4')[:3]:
                g('pizz', PIZZ, G.t(b, st), 1.4 * G.st, n, 42 * v, ch=c)
            if upright:
                s('piano_upright', G.t(b, st), 1.5 * G.st, tones(c, 'Bb3', 'Bb4')[1], 0.16 * v, release=0.12, pan=-0.1,
                  ch=c)
        if tune:
            tt = tones(c, 'Eb5', 'Eb6')
            for st, idx, vv in [(0, -1, 58), (4, 1, 48), (6, 0, 44), (8, 1, 50)]:
                g('celesta', CELESTA, G.t(b, st), (3.6 if st == 0 else 1.8) * G.st, tt[idx % len(tt)], vv * v, ch=c)


# ==== the stop-downs (the music stops dead and the joke lands in silence) ==============================================
STOPS = []   # (name, cut, resume, the line that must land in silence)


def stop(name, cut, resume, line):
    STOPS.append(dict(name=name, cut=round(cut, 3), resume=round(resume, 3), line=line))


# ======================================================================================================================
# 1  THE WEDDING: a warm Afro-pop groove from the first word to the MC's "Please come"
# ======================================================================================================================
PLEASE = on('Please come')
S1 = grid('1 the wedding', 0.0, PLEASE, 112)
P1 = ['Eb', 'Ab', 'Bb', 'Eb']
hook(S1, range(S1.n), P1, 0.9)
guitar(S1, range(S1.n), P1, 0.85)
shaker(S1, range(S1.n), 0.75)
bass_afro(S1, range(1, S1.n), P1, 0.9)
congas(S1, range(1, S1.n), 0.75)
upright_bounce(S1, range(2, S1.n), P1, 0.7)
# "You are at a wedding.": wedding bells in the breath (vibes and a glockenspiel, ding-dong, E-flat and B-flat)
a, b = pause_after('You are at a wedding')
breath_lick('chimes', VIBES, a, b, [(0.0, 0.18, 'Eb6', 70), (0.17, 0.25, 'Bb5', 64)])
breath_lick('chimes', GLOCK, a, b, [(0.0, 0.14, 'Eb6', 40), (0.17, 0.2, 'Bb5', 36)])
# "You are minding your own business.": a contented marimba run up
a, b = pause_after('minding your own business')
breath_lick('marimba', MARIMBA, a, b, [(k * 0.07, 0.1, n, 56 + 5 * k) for k, n in enumerate(['Eb5', 'F5', 'G5', 'Bb5', 'C6', 'Eb6'])])
# "Then the MC says your name.": the spotlight swings round; a ride swell into the band dropping out
a, b = pause_after('says your name')
cym_swell(a + 0.05, PLEASE - 0.05, 10, 58)

# ---- 1b  the MC's "Please come and say a few words": the band drops to a held breath, a ticking pizzicato ----------
STAY = on('Stay with me')
S1b = grid('1 the MC calls you', PLEASE, STAY, 104, swing=0.0)
# a game-show "thinking" hold: a pizzicato tick-tock on every beat, a plucked bass on 1 and 3, a soft shaker (earshot
# heard the first version, a held low B-flat under a timpani roll, as "an orchestral film trailer", dark and tense)
for b_ in range(S1b.n):
    for k in range(4):
        g('pizz', PIZZ, S1b.t(b_, 4 * k), 0.12, 'Bb3' if k % 2 == 0 else 'Eb4', 46 + 3 * b_)
        g('marimba', MARIMBA, S1b.t(b_, 4 * k + 2), 0.1, 'Bb4' if k % 2 == 0 else 'G4', 36 + 3 * b_)
    g('bass', ABASS, S1b.t(b_, 0), 1.6 * S1b.st, 'Bb1', 70)
    g('bass', ABASS, S1b.t(b_, 8), 1.6 * S1b.st, 'Eb2', 62)
    for st in range(0, 16, 2):
        dr(S1b.t(b_, st), SHAKER, 30 if st % 4 else 22)
# "...say a few words.": the comic "dun, dun" (pizzicato and bass, low) in the breath after it
a, b = pause_after('say a few words', near=9.5)
lick('bass', ABASS, a + 0.05, [(0.0, 0.18, 'Bb1', 96), (0.26, 0.3, 'Eb2', 100)])
lick('timp', TIMP, a + 0.05, [(0.0, 0.2, 'Bb1', 86), (0.26, 0.3, 'Eb2', 92)])
# "You have three minutes.": the clock's tick-tock on the xylophone
a, b = pause_after('You have three minutes')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.08, 'Bb5', 70), (0.2, 0.08, 'Eb5', 66)])
# "The clock starts now.": the tick-tock again, and the marimba hurries into the preview
a, b = pause_after('The clock starts now')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.08, 'Bb5', 72), (0.16, 0.08, 'Eb5', 68), (0.32, 0.08, 'Bb5', 72)])

# ---- 1c  the preview ("You will see the panic, the three mistakes, a rescue plan"): the groove back, lighter --------
THREE = on('Three minutes', near=23.8)
S1c = grid('1 the preview', STAY, THREE, 112)
P1c = ['Eb', 'Cm', 'Ab', 'Bb']
hook(S1c, range(S1c.n), P1c, 0.7)
shaker(S1c, range(S1c.n), 0.6)
bass_afro(S1c, range(S1c.n), P1c, 0.75)
marimba(S1c, range(1, S1c.n), P1c, 0.6)
# "the three mistakes everyone makes,": three xylophone notes falling
a, b = pause_after('mistakes everyone makes')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.07, 'Bb5', 70), (0.09, 0.07, 'G5', 66), (0.18, 0.12, 'Eb5', 64)], lead=0.03, tail=0.03)
# "...for the rest of your life.": a marimba run up, cut dead into "Three minutes."
a, b = pause_after('the rest of your life')
breath_lick('marimba', MARIMBA, a, b, [(k * 0.08, 0.1, n, 56 + 5 * k) for k, n in enumerate(['Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5'])])
g('perc', DRUM, b - 0.16, 0.06, SNARE, 56, exact=True)

# ======================================================================================================================
# 2  THE WALK TO THE MIC: a comic tension in C minor that grows, layer by layer, until it stops dead on "Silence."
# ======================================================================================================================
WALK = on('You walk', near=37.0)
S2 = grid('2 the walk', THREE, WALK, 116)
P2 = ['Cm', 'G7', 'Cm', 'G7', 'Ab', 'G7']
CLAPS = on('Everyone claps')
# (earshot heard the first version, Cm Ab Fm G7 with the scurry in eighths, as "cheerful relaxed music" 77 %: now the
# tonic and its dominant in turn, a timpani from the first bar, and from "Everyone claps" the pizzicato in sixteenths,
# a repeated C that will not sit still)
for b in range(S2.n):
    grow = 0.78 + 0.3 * b / max(1, S2.n - 1)
    bass_stab(S2, [b], P2, grow)
    sticks(S2, [b], 0.8 * grow)
    g('timp', TIMP, S2.t(b, 0), 0.3, 'C2' if chord_at(P2, b) != 'G7' else 'G1', 62 * grow)
    if S2.t(b) < CLAPS - 0.4:
        nervous(S2, [b], P2, grow)
    else:
        c = chord_at(P2, b)
        for st in range(16):
            n = 'C4' if c != 'G7' else 'B3'
            g('pizz', PIZZ, S2.t(b, st), 0.6 * S2.st, n, (60 if st % 4 == 0 else 40) * grow, ch=c)
        for st in (0, 4, 8, 12):
            g('pizz', PIZZ, S2.t(b, st), 0.8 * S2.st, tones(c, 'G4', 'G5')[st // 4 % 2], 52 * grow, ch=c)
        congas(S2, [b], 0.85 * grow)
        shaker(S2, [b], 0.7 * grow)
# "Your legs forget how to be legs.": a wobbling bassoon (a trill that cannot stand up)
a, b = pause_after('how to be legs')
breath_lick('reeds', BASSOON, a, b, [(k * 0.07, 0.07, ['G3', 'Ab3'][k % 2], 78) for k in range(9)])
# "why is clapping so loud?": the brass honks back, too loud
a, b = pause_after('clapping so loud')
breath_lick('brass', BRASS, a, b, [(0.0, 0.12, 'C4', 84), (0.16, 0.24, 'Eb4', 90)])
# "Why is a child staring at you?": a pizzicato "dum" and a xylophone "tink"
a, b = pause_after('a child staring at you')
lick('bass', ABASS, a + 0.04, [(0.0, 0.2, 'C2', 92)])
breath_lick('xylo', XYLO, a + 0.16, b, [(0.0, 0.2, 'Eb6', 74)])
# "Why is the microphone so far away?": the aisle stretches (a ride swell), and a horn sags into the distance
FAR = on('Why is the microphone')
cym_swell(FAR + 0.2, pause_after('so far away')[0] - 0.05, 6, 40)
a, b = pause_after('so far away')
breath_lick('brass', HORN, a, b, [(0.0, 0.25, 'G4', 70), (0.3, 0.4, 'D4', 64)])

# ---- 2b  "You walk, it feels like 40 kilometers.": the desert trudge, half time, heavy feet ------------------------
TWO30 = on('Two minutes 30')
S2b = grid('2 the 40 km trudge', WALK, TWO30, 116, swing=0.0)
P2b = ['Cm', 'Fm']
for b in range(S2b.n):
    for st in (0, 8):
        c = chord_at(P2b, b, st)
        g('bass', ABASS, S2b.t(b, st), 3.0 * S2b.st, root(c), 92)
        g('timp', TIMP, S2b.t(b, st), 0.4, 'C2' if c == 'Cm' else 'F2', 76)
        for n in tones(c, 'G3', 'G4')[:3]:
            g('pizz', PIZZ, S2b.t(b, st + 4), 1.0 * S2b.st, n, 48)
    for st in range(0, 16, 4):
        dr(S2b.t(b, st + 2), SHAKER, 40)
# the breath after "40 kilometers.": the muted trumpet, exhausted (wah-wah, sagging)
a, b = pause_after('like 40 kilometers')
breath_lick('mute', MUTE, a, b, [(0.0, 0.18, 'G4', 84), (0.24, 0.5, 'F4', 80)],
            bends=[(0.3 + j * 0.03, -int(2400 * j / 12)) for j in range(13)])

# ---- 2c  "Two minutes 30, you are holding the microphone.": arrival; the brain's calm clarinet; "And then nothing," --
SIL = on('Silence')
S2c = grid('2 the microphone', TWO30, SIL, 124)
P2c = ['Cm', 'Ab', 'Bb', 'G7']
BRAIN = on('Your brain says')
EVEN = on('And then it says')
NOTHING = on('And then nothing')
for b in range(S2c.n):
    t = S2c.t(b)
    if t < BRAIN - 0.3:                                  # holding the mic: the full panic
        nervous(S2c, [b], P2c, 1.0)
        bass_stab(S2c, [b], P2c, 1.0)
        congas(S2c, [b], 0.9)
        sticks(S2c, [b], 0.9)
        g('timp', TIMP, t, 0.3, 'C2', 80)
    elif t < NOTHING - 0.3:                              # the brain, calm: the band thins to a pulse
        bass_long(S2c, [b], P2c, 0.7)
        for st in (0, 4, 8, 12):
            g('pizz', PIZZ, S2c.t(b, st), 0.12, 'G3' if st % 8 == 0 else 'C4', 40)
# "Two minutes 30,": a timpani and low brass "DUN" for the clock, in the breath
a, b = pause_after('Two minutes 30')
brass_hit(a + 0.04, ['C4', 'Eb4', 'G4'], min(0.3, b - a - 0.12), 0.85, crash=False, timp='C2', low=('C3', 'G3'))
# "...holding the microphone.": a vibes "ding" (you made it)
a, b = pause_after('holding the microphone')
breath_lick('chimes', VIBES, a, b, [(0.0, 0.12, 'Bb5', 64), (0.12, 0.25, 'Eb6', 70)])
# "Your brain says, don't worry, I have an opening.": the brain's calm clarinet (Starts Next Monday's brain)
a, b = pause_after('I have an opening')
breath_lick('reeds', CLAR, a, b, [(0.0, 0.2, 'Bb4', 66), (0.22, 0.2, 'G4', 60), (0.44, 0.3, 'Eb4', 56)])
lick('reeds', BASSOON, a + 0.04, [(0.0, 0.18, 'Eb3', 60)])
# "And then it says, good evening.": a polite little "good eve-ning" on the clarinet
a, b = pause_after('says good evening')
breath_lick('reeds', CLAR, a, b, [(0.0, 0.16, 'G4', 60), (0.2, 0.16, 'F4', 56), (0.4, 0.3, 'Eb4', 54)])
# "And then nothing,": a snare and timpani roll swelling under it, cut dead on "Silence."
snare_roll(NOTHING - 0.05, SIL - 0.04, 16, 70)
timp_roll(NOTHING, SIL - 0.04, 'G1', 22, 74)
g('bass', ABASS, NOTHING, SIL - NOTHING - 0.06, 'G1', 66, exact=True)
# "Silence." ... "The brain has left the building.": no music at all (the cricket, the tumbleweed, the EXIT door)
MIS1 = on('Mistake 1')
stop('silence', SIL - 0.03, MIS1, 'Silence.')

# ======================================================================================================================
# 3  THE MISTAKES, ONE AND TWO: cheeky and light (a walking bass, a muted trumpet in the breaths, a honk per mistake)
# ======================================================================================================================
QP = on('Quick pause')
S3 = grid('3 mistakes one and two', MIS1, QP, 116)
P3 = ['Eb', 'Gm7', 'Ab', 'Bb7', 'Eb', 'C7', 'Fm7', 'Bb7']
TRAP = on('A few words is a trap')
for b in range(S3.n):
    bass_walk(S3, [b], P3, 0.92)
    shaker(S3, [b], 0.75)
    sticks(S3, [b], 0.85)
    if b >= 1:
        marimba(S3, [b], P3, 0.7)
        congas(S3, [b], 0.7)
    if b >= 2:
        pizz_chops(S3, [b], P3, 0.75)
# "Mistake 1.": one honk
a, b = pause_after('Mistake 1')
honks(a, b, 1)
# "The previous speaker said everything I wanted to say.": a lick, and the clarinet copies it, note for note
a, b = pause_after('everything I wanted to say')
cp = [(0.0, 0.1, 'Bb4', 84), (0.12, 0.1, 'C5', 84), (0.24, 0.14, 'Eb5', 90)]
breath_lick('mute', MUTE, a, b, cp, tail=0.5)
breath_lick('reeds', CLAR, a + 0.44, b, cp, lead=0.04, tail=0.06, v=0.82)
# "You are the fifth.": a fifth, E-flat up to B-flat, on the vibes
a, b = pause_after('You are the fifth')
breath_lick('chimes', VIBES, a, b, [(0.0, 0.15, 'Eb5', 66), (0.17, 0.3, 'Bb5', 70)], lead=0.03, tail=0.03)
# "...they are mouthing it with you.": the karaoke organ plays the sing-along, a little drum fill under it
a, b = pause_after('mouthing it with you')
breath_lick('organ', ORGAN, a, b, [(0.0, 0.2, 'Bb4', 70), (0.24, 0.2, 'C5', 70), (0.48, 0.4, 'Eb5', 74)])
breath_lick('organ', ORGAN, a, b, [(0.0, 0.2, 'G4', 56), (0.24, 0.2, 'Ab4', 56), (0.48, 0.4, 'G4', 58)])
for k in range(6):
    dr(a + 0.5 + k * 0.07, SNARE, 40 + 6 * k, exact=True, tag='fill')
# "Mistake 2.": two honks
a, b = pause_after('Mistake 2')
honks(a, b, 2)
# "You believe a few words means a few words.": three notes (a few words = 3)
a, b = pause_after('means a few words')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.08, 'Eb5', 70), (0.11, 0.08, 'F5', 70), (0.22, 0.16, 'G5', 74)])
# "It does not.": the muted trumpet deflates (wah-waaah)
a, b = pause_after('It does not')
breath_lick('mute', MUTE, a, b, [(0.0, 0.15, 'G4', 92), (0.19, 0.32, 'Gb4', 88)], chrom='wah',
            bends=[(0.1 + k * 0.025, -int(4096 * k / 10)) for k in range(11)])
# "A few words is a trap with a microphone.": the trap snaps; a low brass and timpani "DUN", then the band stops
a, b = pause_after('trap with a microphone')
brass_hit(a + 0.14, ['C4', 'Eb4', 'Gb4'], min(0.35, b - a - 0.3), 0.8, crash=False, timp='C2', low=('C3', 'Gb3'))
for e in GM[-6:]:
    if e['midi'] % 12 == 6:
        e['chrom'] = 'trap'                               # the trap's diminished snap (G-flat)
# "Quick pause.": the music pauses with the clock
SUB = on('If you have ever')
stop('pause', QP - 0.03, SUB, 'Quick pause.')

# ======================================================================================================================
# 4  THE SUBSCRIBE VAMP, and "Okay, back to the clock."
# ======================================================================================================================
ONE30 = on('One minute 30')
S4 = grid('4 the subscribe vamp', SUB, ONE30, 104)
P4 = ['Eb', 'Ab', 'Eb', 'Bb']
hook(S4, range(S4.n), P4, 0.6)
shaker(S4, range(S4.n), 0.55)
bass_afro(S4, range(S4.n), P4, 0.7)
a, b = pause_after('back to the clock')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.07, 'Bb5', 70), (0.15, 0.07, 'Eb5', 66), (0.3, 0.07, 'Bb5', 70), (0.45, 0.07, 'Eb5', 66)], tail=0.4)
run = ['Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5']
lick('marimba', MARIMBA, b - 0.06 - len(run) * 0.06, [(k * 0.06, 0.08, n, 54 + 5 * k) for k, n in enumerate(run)])

# ======================================================================================================================
# 5  MISTAKE THREE: THE LIFE STORY. The red zone, then a long-winded celesta waltz that sags into the cold rice
# ======================================================================================================================
BACK2009 = on('Let me take you back')
S5 = grid('5 one minute 30', ONE30, BACK2009, 124)
P5 = ['Cm', 'G7']
for b in range(S5.n):
    nervous(S5, [b], P5, 1.0)
    bass_stab(S5, [b], P5, 0.95)
    sticks(S5, [b], 0.9)
    g('timp', TIMP, S5.t(b, 0), 0.3, 'C2', 82)
a, b = pause_after('One minute 30')
brass_hit(a + 0.04, ['C4', 'Eb4', 'G4'], min(0.3, b - a - 0.12), 0.8, crash=False, timp='C2', low=('C3', 'G3'))
a, b = pause_after('Mistake 3')
honks(a, b, 3)
# "The life story.": a harp glissando down into the flashback
a, b = pause_after('The life story')
gl = ['Eb7', 'C7', 'Bb6', 'G6', 'F6', 'Eb6', 'C6', 'Bb5', 'G5', 'F5', 'Eb5']
breath_lick('harp', HARP, a, b, [(k * 0.05, 0.4, n, 58 + 2 * k) for k, n in enumerate(gl)])
# "Let me take you back to the year 2009.": the flashback waltz begins (sepia: celesta, pizzicato, the upright)
WHY = on('Why', near=95.6)
S5b = waltz('5 the flashback waltz', BACK2009, WHY, 120)
P5b = ['Eb', 'Bb7', 'Eb']
waltz_band(S5b, range(S5b.n), P5b, 0.85)
# "Why? Nobody asked.": stop
COUPLE = on('The couple did not')
stop('nobody', WHY - 0.03, COUPLE, 'Nobody asked.')

# ---- 5c  the life story drags on: the couple, the cake, the primary school teacher, Uncle's watch, the waiter -------
SAD = on('And the saddest part')
S5c = waltz('5 the life story', COUPLE, SAD, 126)
P5c = ['Eb', 'Bb7', 'Bb7', 'Eb', 'Ab', 'Eb', 'Bb7', 'Eb']
WAITER = on('A waiter walks past')
waltz_band(S5c, S5c.bars(None, WAITER - 0.2), P5c, 0.85)
# "A waiter walks past with a tray": the waiter's own little tiptoe takes over (staccato pizzicato, no tune)
for b in S5c.bars(WAITER - 0.2):
    c = chord_at(P5c, b)
    g('bass', ABASS, S5c.t(b, 0), 2.0 * S5c.st, root(c), 62, ch=c)
    for st, idx in [(0, 0), (2, 1), (4, 2), (6, 1), (8, 2), (10, -1)]:
        g('pizz', PIZZ, S5c.t(b, st), 0.7 * S5c.st, tones(c, 'Bb3', 'Bb4')[idx], 52, ch=c)
# the breaths of the life story: a bassoon yawns ("the couple did not ask"), the cake shrugs
a, b = pause_after('the couple did not ask')
breath_lick('reeds', BASSOON, a, b, [(0.0, 0.2, 'Bb2', 70), (0.24, 0.24, 'Eb3', 64)], tail=0.04)
a, b = pause_after('the cake did not ask')
breath_lick('reeds', BASSOON, a, b, [(0.0, 0.25, 'G3', 66), (0.3, 0.4, 'Eb3', 60)])
# "Uncle checks his watch,": tick-tock (xylophone)
a, b = pause_after('Uncle checks his watch')
breath_lick('xylo', XYLO, a, b, [(0.0, 0.06, 'Bb5', 62), (0.16, 0.06, 'Eb5', 58)], lead=0.03, tail=0.03)
# "someone's phone lights up.": a tiny glockenspiel ping
a, b = pause_after("someone's phone lights up")
breath_lick('chimes', GLOCK, a, b, [(0.0, 0.25, 'Bb6', 50)])
# "...more attention than you.": every head follows the waiter (xylophone, left, right, left)
a, b = pause_after('more attention than you')
breath_lick('xylo', XYLO, a, b, [(k * 0.16, 0.08, n, 64) for k, n in enumerate(['G5', 'Eb5', 'G5', 'Eb5'])])

# ---- 5d  "And the saddest part, the rice is getting cold": the waltz sags into C minor, slower, thinner -------------
OKAY = on('Okay pause the clock')
SADEND, _ = pause_after('watching the rice not you')
S5d = waltz('5 the rice is getting cold', SAD, SADEND, 100)
P5d = ['Cm', 'Fm', 'G7', 'Cm']
waltz_band(S5d, range(S5d.n), P5d, 0.7, upright=False)
for b in range(S5d.n):
    c = chord_at(P5d, b)
    s('cello', S5d.t(b, 0), S5d.bar - 0.08, root(c, 'C2', 'B2'), 0.3, attack=0.25, release=0.5, gain_db=-4, pan=-0.2,
      send=0.25, lp_hz=2400, ch=c)
# "...not you.": wah-wah-wah-waaah (the muted trumpet)
a, b = SADEND, OKAY
lick('mute', MUTE, a + 0.03, [(0.0, 0.15, 'Bb4', 86), (0.18, 0.15, 'A4', 82), (0.36, 0.15, 'Ab4', 80)], chrom='wah')
lick('mute', MUTE, a + 0.57, [(0.0, max(0.1, min(0.34, b - a - 0.66)), 'G4', 82)],
     bends=[(0.06 + j * 0.03, int(500 * np.sin(j * 1.3))) for j in range(9)])
# "Okay, pause the clock.": stop
PLAN = on('Here is the rescue plan')
stop('pause_clock', OKAY - 0.03, PLAN, 'pause the clock.')

# ======================================================================================================================
# 6  THE RESCUE PLAN: steadier and sincere; a layer joins at each step
# ======================================================================================================================
SHOW = on('Let me show you how')
S6 = grid('6 the rescue plan', PLAN, SHOW, 96, swing=0.06)
P6 = ['Eb', 'Bb/D', 'Ab', 'Bb', 'Eb', 'Ab', 'Fm7', 'Bb']
ST1 = on('Step one')
ST2 = on('Step two')
ST3 = on('Step three')
SECRET = on('That is the whole secret')
# (earshot heard the first version, rolled minor chords and a lone pulse, as half "a sad solo piano": now major-led,
# a soft shaker from the first bar, and a layer for each step: marimba at one, the kalimba at two, cello and congas at three)
upright_steady(S6, range(S6.n), P6, 1.0)
for b in range(S6.n):
    for st in (0, 8):
        g('bass', ABASS, S6.t(b, st), 7.2 * S6.st, root(chord_at(P6, b, st)), 72 if st == 0 else 58)
shaker(S6, range(S6.n), 0.45)
marimba(S6, S6.bars(ST1 - 0.3), P6, 0.5)
hook(S6, S6.bars(ST2 - 0.3), P6, 0.45)
congas(S6, S6.bars(ST3 - 0.3), 0.45)
for b in S6.bars(ST3 - 0.3):
    c = chord_at(P6, b)
    s('cello', S6.t(b, 0), S6.bar - 0.1, root(c, 'Eb2', 'D3'), 0.3, attack=0.3, release=0.6, gain_db=-4, pan=-0.2,
      send=0.25, lp_hz=2400)
# each step is announced by a kalimba figure in the breath before it, a step higher each time
for k, ph in enumerate(['Step one', 'Step two', 'Step three']):
    a, b = pause_before(ph)
    figs = [['Eb5', 'G5'], ['F5', 'Ab5'], ['G5', 'Bb5']]
    breath_lick('chimes', VIBES, max(a, b - 0.6), b, [(0.0, 0.16, figs[k][0], 62), (0.2, 0.3, figs[k][1], 68)], tail=0.08)
# "Three steps under 90 seconds.": three soft pizzicato notes
a, b = pause_after('under 90 seconds')
lick('pizz', PIZZ, a + 0.05, [(0.0, 0.1, 'Eb4', 54), (0.14, 0.1, 'G4', 56), (0.28, 0.14, 'Bb4', 58)])
# "One.": one clear note
a, b = pause_after('One', near=139.6)
breath_lick('chimes', VIBES, a, b, [(0.0, 0.5, 'Bb5', 70)])
# "That is the whole secret.": a small cadence on the vibes (a key turning home)
a, b = pause_after('That is the whole secret')
breath_lick('chimes', VIBES, a, b, [(0.0, 0.14, 'Bb4', 58), (0.18, 0.14, 'C5', 60), (0.36, 0.6, 'Eb5', 64)])

# ======================================================================================================================
# 7  THE DEMO SPEECH: a gentle lift (the grand, the cello, a soft pulse; the kalimba and shaker join for the couple)
# ======================================================================================================================
BACKW = on('Back to the wedding')
S7 = grid('7 the demo speech', SHOW, BACKW, 88, swing=0.0)
P7 = ['Eb', 'Ab', 'Bb', 'Eb', 'Ab', 'Eb/G', 'Ab', 'Bb', 'Eb', 'Eb']
COUPLE2 = on('So to the couple')
CONGR = on('Congratulations')
UNDER = on('That is under 50 words')
# (earshot heard the first version, the grand's rolled chords every half bar over a cello, as "a sad solo piano", 94 %:
# now the upright's soft pulse of eighths, the grand once a bar and higher, a shaker from the start, the kalimba for the
# couple and the marimba for "Congratulations")
upright_steady(S7, range(S7.n), P7, 0.85)
for b in range(S7.n):
    t = S7.t(b)
    c = chord_at(P7, b)
    rolled('piano', t, S7.bar * 0.6, tones(c, 'Eb4', 'Eb5')[:3], 0.2 + (0.05 if t >= COUPLE2 - 0.3 else 0.0), roll=0.04,
           release=0.5, send=0.28)
    for st in (0, 8):
        g('bass', ABASS, S7.t(b, st), 7.0 * S7.st, root(chord_at(P7, b, st)), 60 if t < COUPLE2 - 0.3 else 70)
    for st in range(0, 16, 2):
        dr(S7.t(b, st), SHAKER, (24 if st % 4 else 30) + (6 if t >= COUPLE2 - 0.3 else 0))
    if t >= COUPLE2 - 0.3:
        hook(S7, [b], P7, 0.45)
        s('cello', t, S7.bar - 0.1, root(c, 'Eb2', 'D3'), 0.32, attack=0.3, release=0.6, gain_db=-4, pan=-0.2,
          send=0.25, lp_hz=2400)
    if t >= CONGR - 0.3:
        marimba(S7, [b], P7, 0.5)
# "Let me show you how it sounds.": the spotlight; a held breath on the vibes
a, b = pause_after('show you how it sounds')
breath_lick('chimes', VIBES, a, b, [(0.0, 0.5, 'G5', 52)], tail=0.3)
# "...enjoy the rice.": the toast lands: the horns, warm, and a cymbal for the glasses going up
a, b = pause_after('enjoy the rice')
lick('brass', HORN, a + 0.06, [(0.0, min(0.9, b - a - 0.2), n, 70) for n in ['Eb4', 'G4', 'Bb4']])
dr(a + 0.06, SPLASH, 44, exact=True)
lick('kalimba', KALIMBA, a + 0.1, [(k * 0.1, 0.8, n, 60) for k, n in enumerate(['Bb5', 'Eb6', 'G6'])])
# "...because you ended early.": a marimba run up into "Back to the wedding"
a, b = pause_after('you ended early')
run = ['Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5', 'Bb5']
lick('marimba', MARIMBA, b - 0.08 - len(run) * 0.07, [(k * 0.07, 0.1, n, 54 + 5 * k) for k, n in enumerate(run)])

# ======================================================================================================================
# 8  BACK TO THE WEDDING: the groove comes home; the walk back on a pounding heart; stop on "The rice is cold."
# ======================================================================================================================
RICE = on('The rice is cold')
S8 = grid('8 back to the wedding', BACKW, RICE, 112)
P8 = ['Eb', 'Ab', 'Bb', 'Eb', 'Cm', 'Ab', 'Bb']
HEART = on('You walk back')
BITE = on('You take one bite')
for b in range(S8.n):
    t = S8.t(b)
    if t < HEART - 0.3:
        hook(S8, [b], P8, 0.85)
        guitar(S8, [b], P8, 0.85)
        shaker(S8, [b], 0.75)
        bass_afro(S8, [b], P8, 0.9)
        congas(S8, [b], 0.8)
        upright_bounce(S8, [b], P8, 0.7)
    elif t < BITE - 0.3:                                  # "heart pounding": the bass beats lub-dub, the shaker hurries
        bass_heart(S8, [b], P8, 0.9)
        shaker(S8, [b], 0.6)
    else:                                                 # "You take one bite.": just the bass, softly
        g('bass', ABASS, t, 0.5 * S8.bar, root(chord_at(P8, b)), 60)
# "zero seconds.": the clock's bell rings in the breath (an effect): the band leaves it a beat (no lead)
# "and sit.": a soft pizzicato landing
a, b = pause_after('heart pounding and sit')
lick('pizz', PIZZ, a + 0.05, [(0.0, 0.2, 'Eb3', 66), (0.0, 0.2, 'Bb3', 56)])
# "The rice is cold.": stop
GREAT = on('but you were great')
stop('rice', RICE - 0.03, GREAT, 'The rice is cold.')

# ======================================================================================================================
# 9  "BUT YOU WERE GREAT.": the warm arrival; the groove home under the question; the close on its own chord
# ======================================================================================================================
FINAL = round(TOTAL - 5.0, 3)
S9 = grid('9 you were great and the close', GREAT, FINAL, 108, swing=0.08)
P9 = ['Eb', 'Ab/Eb', 'Eb', 'Ab', 'Cm', 'Bb', ('Ab', 'Bb')]
rolled('piano', GREAT, S9.bar * 2, ['Eb2', 'Bb2', 'G3', 'Bb3', 'Eb4', 'G4'], 0.36, roll=0.035, release=1.0, send=0.3)
s('cello', GREAT, S9.bar * 2 - 0.1, 'Eb2', 0.42, attack=0.15, release=0.8, gain_db=-2, pan=-0.2, send=0.25, lp_hz=2600)
g('bass', ABASS, GREAT, S9.bar - 0.05, 'Eb2', 66, exact=True)
dr(GREAT, SPLASH, 40, exact=True)
lick('kalimba', KALIMBA, GREAT + 0.1, [(k * 0.12, 0.9, n, 58) for k, n in enumerate(['Bb5', 'Eb6', 'G6'])])
# in the breath after "you were great.": the horns sing it home
a, b = pause_after('you were great')
breath_lick('brass', HORN, a, b, [(0.0, 0.3, 'G4', 78), (0.32, 0.3, 'Ab4', 80), (0.64, 0.5, 'Bb4', 84)])
breath_lick('brass', HORN, a, b, [(0.0, 0.3, 'Eb4', 66), (0.32, 0.3, 'Eb4', 66), (0.64, 0.5, 'G4', 70)])
# "Now tell me...": the wedding groove comes home, softly, under the question and the goodbye
# (earshot heard the first version, the groove from the third bar with the guitar from the fourth, as partly "mysterious":
# now the guitar and hook come in on the second bar, straight after the horns)
for b in S9.bars(S9.t(1), S9.t(S9.n - 1)):
    hook(S9, [b], P9, 0.7)
    guitar(S9, [b], P9, 0.75)
    shaker(S9, [b], 0.6)
    bass_afro(S9, [b], P9, 0.75)
    upright_bounce(S9, [b], P9, 0.7)
    if b >= 3:
        congas(S9, [b], 0.6)
        marimba(S9, [b], P9, 0.5)
# the closing phrase (the end screen): Ab, Bb, home
lastb = S9.n - 1
for st, c, top in [(0, 'Ab', ['Ab4', 'C5', 'Eb5']), (8, 'Bb', ['Bb4', 'D5', 'F5'])]:
    for n in top:
        g('brass', HORN, S9.t(lastb, st), 7.4 * S9.st, n, 74 if S9.t(lastb, st) > LAST_WORD_END else 50)
    rolled('piano', S9.t(lastb, st), 7.6 * S9.st, [root(c, 'Ab1', 'G2')] + tones(c, 'Eb3', 'D4')[:3], 0.3,
           roll=0.04, release=0.4, send=0.28)
    g('bass', ABASS, S9.t(lastb, st), 7.4 * S9.st, root(c), 84)
marimba(S9, [lastb], [('Ab', 'Bb')], 0.7)
guitar(S9, [lastb], [('Ab', 'Bb')], 0.6)
for k, n in enumerate([CONGA_MUTE, CONGA_OPEN, CONGA_MUTE, CONGA_OPEN]):     # a light conga pickup into the chord
    dr(S9.t(lastb, 12 + k), n, 44 + 5 * k, exact=True)
# the last chord: E-flat, everyone, ringing out over the end screen (wedding bells on top)
RING = TOTAL - FINAL - 0.9
rolled('piano', FINAL, RING, ['Eb1', 'Eb2', 'Bb2', 'Eb3', 'G3', 'Bb3', 'Eb4', 'G4', 'Bb4', 'Eb5'], 0.4, roll=0.03,
       release=0.4, send=0.32)
s('cello', FINAL, RING - 0.6, 'Eb2', 0.4, attack=0.1, release=0.8, gain_db=-3, pan=-0.2, send=0.3, lp_hz=2600)
for n in ['Eb4', 'G4', 'Bb4']:
    g('brass', HORN, FINAL, 2.2, n, 60, exact=True)
g('bass', ABASS, FINAL, 2.5, 'Eb1', 92, exact=True)
for n in ['Eb5', 'G5', 'Bb5', 'Eb6']:
    g('chimes', VIBES, FINAL + 0.05, 3.0, n, 58, exact=True)
lick('chimes', GLOCK, FINAL + 0.45, [(0.0, 0.6, 'Eb6', 40), (0.3, 0.9, 'Bb5', 36)])
g('marimba', MARIMBA, FINAL, 0.6, 'Eb4', 74, exact=True)
g('marimba', MARIMBA, FINAL, 0.6, 'Bb4', 70, exact=True)
g('kalimba', KALIMBA, FINAL, 1.2, 'Eb5', 70, exact=True)
g('guitar', GUITAR, FINAL, 0.8, 'G4', 56, exact=True)
dr(FINAL, SPLASH, 44, exact=True)
lick('kalimba', KALIMBA, FINAL + 0.12, [(k * 0.09, 0.8, n, 66) for k, n in enumerate(['Eb5', 'G5', 'Bb5', 'Eb6'])])

# ======================================================================================================================
# the master lane: stop-downs, the ending
# ======================================================================================================================
ALL = [[0.0, -8.0], [1.8, 0.0]]
for st in STOPS:
    ALL += [[st['cut'] - 0.05, 0.0], [st['cut'], -120.0], [st['resume'] - 0.02, -120.0], [st['resume'], 0.0]]
ALL += [[TOTAL - 1.4, 0.0], [TOTAL - 0.3, -40.0], [TOTAL - 0.15, -120.0], [TOTAL, -120.0]]
ALL.sort(key=lambda p: p[0])
for k in range(1, len(ALL)):
    assert ALL[k][0] >= ALL[k - 1][0]

# a stop is dead silence, tails and all: notes that would ring into it are cut short at it, and the band's patterns
# lose what they would have played inside it
for st in STOPS:
    for e in GM + SAMP:
        if e['t'] < st['cut'] and e['t'] + e['dur'] > st['cut'] - 0.02:
            e['dur'] = round(max(0.03, st['cut'] - e['t'] - 0.02), 4)
    inside = lambda e: st['cut'] - 0.001 <= e['t'] < st['resume'] - 0.02
    st['dropped'] = sum(1 for e in GM + SAMP if inside(e))
    GM[:] = [e for e in GM if not inside(e)]
    SAMP[:] = [e for e in SAMP if not inside(e)]

# the sampler's instruments against each other (the GM band is balanced in tools/score_build.py)
INST_DB = {'piano': -4.0, 'piano_upright': 0.0, 'cello': 0.0}
for e in SAMP:
    e['gain_db'] = round(e['gain_db'] + INST_DB[e['inst']], 2)
GM.sort(key=lambda e: (e['t'], e['stem'], e['midi']))
SAMP.sort(key=lambda e: (e['t'], e['midi']))
samp = {"sr": 48000, "length_s": TOTAL, "seed": 7, "events": [{k: v for k, v in e.items() if k not in ('tag', 'chrom', 'ch')}
                                                            for e in SAMP],
        "beds": [], "automation": [{"inst": "ALL", "points": ALL}], "reverb": {"default": "room"}}
gm = {"sr": 48000, "length_s": TOTAL, "soundfont": "/usr/share/sounds/sf2/FluidR3_GM.sf2", "notes": GM,
      "all": ALL, "stops": STOPS, "speech": SPEECH,
      "sections": [dict(name=G.name, t0=round(G.t0, 3), t1=round(G.t1, 3), bars=G.n, bpm=round(G.bpm, 1),
                        meter='3/4' if isinstance(G, Waltz) else '4/4') for G in GRIDS]}

# ======================================================================================================================
# checks
# ======================================================================================================================
problems = []
GM_REL = 0.35       # a General MIDI note's release after its note-off (FluidR3's are mostly shorter)


def end_of(e):
    return e['t'] + e['dur'] + (e.get('release', GM_REL))


# key: every pitched note in E-flat major, but for the few written-in chromatic ones (each named)
for e in GM + SAMP:
    if e.get('prog', 0) == DRUM:
        continue
    if e['midi'] % 12 not in EB_MAJOR and e.get('chrom') in (None, '?'):
        problems.append('a note out of E-flat with no reason: %s at %.2f (%s)' % (e['midi'], e['t'], e.get('stem', e.get('inst'))))
pitched = [e for e in GM if e['prog'] != DRUM] + SAMP
dia = sum(e['dur'] for e in pitched if e['midi'] % 12 in EB_MAJOR)
allp = sum(e['dur'] for e in pitched)
if dia / allp < 0.97:
    problems.append('only %.1f%% of note-time is in E-flat major' % (100 * dia / allp))
fin = {e['midi'] % 12 for e in pitched if FINAL - 0.05 <= e['t'] < FINAL + 0.4}
if fin != {3, 7, 10}:
    problems.append('the last chord is not E-flat major: %s' % sorted(fin))
# no sound past the end
last = max(end_of(e) for e in GM + SAMP)
if last > TOTAL - 0.2:
    problems.append('sound until %.2f s; the video ends at %.2f' % (last, TOTAL))
if ALL[-1][1] > -100 or [p for p in ALL if p[0] >= TOTAL - 0.15 and p[1] > -100]:
    problems.append('the master lane is open at the end')
# every section and stop hangs off the words: a section starts at 0 or on a phrase's onset (or a stop's resume)
onsets = {round(s0, 2) for s0, _ in SPEECH}
for G in GRIDS:
    if G.t0 > 0.01 and round(G.t0, 2) not in onsets and not any(abs(G.t0 - st['resume']) < 0.01 for st in STOPS):
        problems.append('section "%s" starts at %.2f, not on a spoken phrase' % (G.name, G.t0))
# the stop-downs: the line lands in silence, nothing is written across a stop
need = {'Silence.', 'Nobody asked.', 'pause the clock.', 'The rice is cold.'}
have = {st['line'] for st in STOPS}
if need - have:
    problems.append('missing stop-downs: %s' % sorted(need - have))
for st in STOPS:
    for e in GM + SAMP:
        if e['t'] < st['resume'] - 0.02 and e['t'] + e['dur'] > st['cut'] + 0.001:
            problems.append('%s at %.2f sounds across the stop "%s"' % (e.get('stem', e.get('inst')), e['t'], st['line']))
    ln = st['line'].rstrip('.,')
    i, j = find(ln, near=st['cut'] + 1.0)
    line0 = WORDS[i]['t0']
    line1 = span_end(ln, near=st['cut'] + 1.0)
    if not (st['cut'] <= on(ln, near=st['cut'] + 1.0) + 0.02 and line1 <= st['resume'] + 0.02):
        problems.append('the stop "%s" (%.2f-%.2f) does not hold the whole line (%.2f-%.2f)' % (
            st['line'], st['cut'], st['resume'], line0, line1))
    if st['resume'] - st['cut'] < 0.8:
        problems.append('the stop "%s" is only %.2f s long' % (st['line'], st['resume'] - st['cut']))
# nothing loud in the voice's band under speech: leads only in the breaths, the band soft under the words
for e in GM:
    if e['stem'] in LEAD_STEMS and e['tag'] not in ('hit',):
        ov = speaking(e['t'] + 0.02, e['t'] + e['dur'])
        if ov > 0.25 or speaking(e['t'] + 0.02, e['t'] + 0.06) > 0.0:
            problems.append('lead %s %s at %.2f plays over %.2f s of words' % (e['stem'], e['midi'], e['t'], ov))
    if e['stem'] in LEAD_STEMS and e['tag'] == 'hit':
        if speaking(e['t'] + 0.02, e['t'] + 0.12) > 0.0:
            problems.append('brass hit at %.2f lands on a word' % e['t'])
    if e['prog'] != DRUM and 55 <= e['midi'] <= 90 and speaking(e['t'], e['t'] + e['dur']) > 0.1 and \
            e['stem'] not in LEAD_STEMS and e['vel'] > 80:
        problems.append('%s %s at %.2f is loud (vel %d) in the voice band under words' % (
            e['stem'], e['midi'], e['t'], e['vel']))
for e in SAMP:
    if 55 <= e['midi'] <= 90 and speaking(e['t'], e['t'] + e['dur']) > 0.1 and e['vel'] > 0.45:
        problems.append('%s %s at %.2f is loud (vel %.2f) in the voice band under words' % (
            e['inst'], e['midi'], e['t'], e['vel']))
# the mistakes are counted: one honk, two honks, three honks
for k, ph in [(1, 'Mistake 1'), (2, 'Mistake 2'), (3, 'Mistake 3')]:
    a, b = pause_after(ph)
    n_ = sum(1 for e in GM if e['tag'] == 'honk' and a <= e['t'] < b and e['midi'] == m('Bb4'))
    if n_ != k:
        problems.append('"%s" has %d honks, not %d' % (ph, n_, k))

os.makedirs(os.path.dirname(OUT_SAMP), exist_ok=True)
json.dump(samp, open(OUT_SAMP, 'w'), indent=0)
json.dump(gm, open(OUT_GM, 'w'), indent=0)
if '-q' not in sys.argv:
    for G in GRIDS:
        print('%-30s %7.2f-%7.2f  %2d bars at %5.1f BPM%s' % (G.name, G.t0, G.t1, G.n, G.bpm,
                                                              ' (3/4)' if isinstance(G, Waltz) else ''))
    for st in STOPS:
        print('stop %-12s %7.2f-%7.2f  "%s" (%d notes of the band left out)' % (st['name'], st['cut'], st['resume'],
                                                                                 st['line'], st['dropped']))
from collections import Counter
print('%d GM notes (%s); %d sampler notes (%s); last sound %.2f s of %.2f; %.1f%% of note-time diatonic' % (
    len(GM), ', '.join('%s %d' % kv for kv in sorted(Counter(e['stem'] for e in GM).items())), len(SAMP),
    ', '.join('%s %d' % kv for kv in sorted(Counter(e['inst'] for e in SAMP).items())), last, TOTAL, 100 * dia / allp))
print('checks: ' + ('all clear' if not problems else '\n  ' + '\n  '.join(problems)))
