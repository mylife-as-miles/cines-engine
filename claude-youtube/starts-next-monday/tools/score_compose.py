#!/usr/bin/env python3
"""POV: Your Entire Life Starts Next Monday: the score, written note by note as data on the narration clock.

    /home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_compose.py      (from the production folder)

Writes audio/score/score_events.json (TWELVE's sampler: upright piano, grand piano, cello; rendered by
tools/score_render.py with TWELVE's bank read in place) and audio/score/score_gm.json (the band that bank lacks,
General MIDI through fluidsynth and FluidR3_GM: marimba, kalimba, acoustic bass, pizzicato strings, clarinet,
bassoon, muted trumpet, brass, vibraphone and glockenspiel, timpani, hand percussion). tools/score_build.py renders
both and masters out/score.wav. The plan, section by section, is audio/score/SCORE.md.

Nothing here is a typed time. Every section, stop-down, lick and sting hangs off a spoken word: `on()` is where a
phrase starts, snapped to the narration's envelope (out/vo/narration.wav), and `pause_after()` / `pause_before()` are
the breaths around it, also from the envelope (words.json's word ends run on into the pauses). Re-time the voice and
the score follows.

All in E-flat major (C minor is its relative). Afro-pop, light: a kalimba and marimba figure, shaker and congas, an
acoustic bass that bounces or walks, pizzicato strings, the upright piano's oom-pah. The brain's calm lines are a
clarinet (a bassoon nods with him); the preparation trap's cheek is a muted trumpet; Monday you gets brass. The
ARRIVALS board has its own three-note chime (vibraphone and glockenspiel), rising while he is expected and arriving,
falling when he is postponed, left hanging on "never arrives". Leads play only in the narrator's breaths.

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


# ==== the stop-downs (the music stops dead and the joke lands in silence) ==============================================
STOPS = []   # (name, cut, resume, the line that must land in silence)


def stop(name, cut, resume, line):
    STOPS.append(dict(name=name, cut=round(cut, 3), resume=round(resume, 3), line=line))


# ======================================================================================================================
# 1  THE PLAYFUL SETUP   0:00 to "Let me introduce you"
# ======================================================================================================================
A1 = on('Let me introduce')
S1 = grid('1 setup', 0.0, A1, 110)
P1 = ['Eb', 'Ab', 'Cm', 'Bb', 'Eb', 'Ab', 'Cm', 'Bb', 'Ab', 'Bb']
t_stay = on('Stay with me')
kalimba(S1, range(S1.n), P1, 0.85)
shaker(S1, range(1, S1.n), 0.8)
bass_afro(S1, range(1, S1.n), P1, 0.9)
upright_bounce(S1, S1.bars(S1.t(2)), P1, 0.8)
marimba(S1, S1.bars(t_stay - 0.3), P1, 0.8)
congas(S1, S1.bars(t_stay - 0.3), 0.8)
# "Monday is clean.": the dream bubble sparkles (a glockenspiel run up the E-flat pentatonic, in the breath)
a, b = pause_after('Monday is clean')
lick('chimes', GLOCK, a + 0.04, [(k * 0.06, 0.3, n, 52 + 4 * k) for k, n in
                                 enumerate(['Bb5', 'C6', 'Eb6', 'F6', 'G6', 'Bb6'])])
# "why Monday never arrives": the board drops in; its chime, rising, hopeful, left on the fifth: EXPECTED
a, b = pause_after('why Monday never arrives')
chime(a + 0.03, ['Eb5', 'G5', 'Bb5'], step=0.1, until=b)
# "the lie your brain tells you": the brain's clarinet says hello (two lazy notes)
a, b = pause_after('your brain tells you')
lick('reeds', CLAR, a + 0.04, [(0.0, 0.16, 'Bb4', 70), (0.18, 0.28, 'G4', 62)])
# into the introduction: a marimba run up in the last breath
a, b = pause_before('Let me introduce')
run = ['Bb4', 'C5', 'D5', 'Eb5', 'F5', 'G5']
lick('marimba', MARIMBA, a + 0.05, [(k * min(0.1, (b - a - 0.25) / 6), 0.12, n, 60 + 5 * k) for k, n in enumerate(run)])

# ======================================================================================================================
# 2  MONDAY YOU: the grand entrance, the legend, the record scratch; the preparations "like a president"
# ======================================================================================================================
# "Let me introduce you to Monday you." over a snare and timpani roll; the brass's ta-DAA lands in the breath after it
hit_a, hit_b = pause_after('introduce you to Monday you')
snare_roll(A1 + 0.05, hit_a - 0.02, 18, 62)
timp_roll(A1 + 0.4, hit_a - 0.02, 'Bb1', 30, 70)
g('brass', BRASS, hit_a + 0.02, 0.1, 'Bb4', 88, exact=True, tag='pickup')
brass_hit(hit_a + 0.14, ['Eb4', 'G4', 'Bb4', 'Eb5'], min(0.45, hit_b - hit_a))

A2 = on('Monday you wakes')
SCRATCH = on('There is only one problem')
S2 = grid('2 Monday you', A2, SCRATCH, 112)
P2 = ['Eb', 'Ab', 'Eb/G', 'Bb', 'Eb']
bass_oompah(S2, range(S2.n), P2, 0.95)
upright_bounce(S2, range(S2.n), P2, 0.9)
pizz_chops(S2, range(S2.n), P2, 0.9)
shaker(S2, range(S2.n), 0.7)
sticks(S2, range(S2.n), 0.9)
for b in range(S2.n):
    g('timp', TIMP, S2.t(b, 0), 0.3, 'Eb2' if b % 2 == 0 else 'Bb1', 64)
# every achievement gets a tiny brass "pah!" in the breath after it (wakes at five, water, pages, emails, strangers)
legend_a, legend_b = pause_after('Monday you is a legend')
for k, (a, b) in enumerate(pauses_between(A2 + 0.5, legend_a - 0.5, 0.28)):
    top = [['G4', 'Bb4', 'Eb5'], ['Ab4', 'C5', 'Eb5'], ['G4', 'Bb4', 'Eb5'], ['Bb4', 'D5', 'F5'], ['Bb4', 'Eb5', 'G5']][k % 5]
    for n in top:
        g('brass', BRASS, a + 0.03, 0.14, n, 76, exact=True, tag='pah')
# "Monday you is a legend.": ta-da-DAAA, held into the record scratch, which stops the band dead
lick('brass', TPT, legend_a + 0.03, [(0.0, 0.1, 'G4', 82), (0.12, 0.1, 'Bb4', 86)])
brass_hit(legend_a + 0.27, ['Eb4', 'G4', 'Bb4', 'Eb5', 'G5'], SCRATCH - legend_a - 0.27 + 0.02, 1.05)
stop('scratch', SCRATCH, pause_after('does not exist')[0], 'There is only one problem.')

# "Monday you does not exist.": the IMAGINARY sting, a muted trumpet deflating (wah-waaah), in the breath after it
a, b = pause_after('does not exist')
lick('mute', MUTE, a + 0.02, [(0.0, 0.17, 'G4', 92)])
lick('mute', MUTE, a + 0.21, [(0.0, 0.5, 'Gb4', 88)], chrom='wah',
     bends=[(0.12 + k * 0.03, -int(4096 * k / 10)) for k in range(11)])
# "You invented him": two pizzicato question marks, then a roll under "preparing for his arrival like a president"
a, b = pause_after('You invented him')
lick('pizz', PIZZ, a + 0.05, [(0.0, 0.1, 'Eb5', 62), (0.28, 0.1, 'D5', 58)])
A2c = on('like a president')
pres_a, pres_b = pause_after('like a president')
snare_roll(b + 0.1, pres_a - 0.02, 14, 50)
timp_roll(b + 0.3, pres_a - 0.02, 'Bb1', 24, 58)
# the herald: three trumpet pickups and a fanfare chord, in the breath after "president"
lick('brass', TPT, pres_a + 0.02, [(k * 0.085, 0.07, 'Bb4', 86) for k in range(3)])
brass_hit(pres_a + 0.27, ['Eb4', 'G4', 'Bb4', 'Eb5'], min(0.4, pres_b - pres_a - 0.2), crash=False)
# the welcome table fills (notebook, gym clothes, 14 domains, a ring light, a colour-coded calendar): a regal bounce
# that grows, a roll under "Everything is ready", the big chord in the breath after "ready" held until "Except"
EXCEPT = on('Except you')
ready_a, ready_b = pause_after('Everything is ready')
cal_a, _ = pause_after('color-coded calendar')
S2c = grid('2 the preparations', pres_b, cal_a, 112)
P2c = ['Eb', 'Ab', 'Bb', 'Bb']
for b in range(S2c.n):
    grow = 0.8 + 0.3 * b / max(1, S2c.n - 1)
    bass_oompah(S2c, [b], P2c, grow)
    upright_bounce(S2c, [b], P2c, grow)
    pizz_chops(S2c, [b], P2c, grow)
    marimba(S2c, [b], P2c, 0.8 * grow)
    shaker(S2c, [b], 0.75 * grow)
    sticks(S2c, [b], grow)
snare_roll(cal_a, ready_a - 0.02, 26, 78)
timp_roll(cal_a + 0.2, ready_a - 0.02, 'Bb1', 40, 82)
g('bass', ABASS, cal_a, ready_a - cal_a - 0.05, 'Bb1', 74)
brass_hit(ready_a + 0.02, ['Eb4', 'G4', 'Bb4', 'Eb5', 'G5'], EXCEPT - ready_a - 0.06, 1.1)
g('bass', ABASS, ready_a + 0.02, EXCEPT - ready_a - 0.06, 'Eb2', 96, exact=True)
rolled('piano_upright', ready_a + 0.02, EXCEPT - ready_a - 0.06, ['Eb2', 'Bb2', 'Eb3', 'G4', 'Bb4', 'Eb5'], 0.3,
       roll=0.02, release=0.06)
# "Except you.": everything stops; the hard cut to the sofa, the pajamas, the cereal, in silence
MON_ARR = on('Monday arrives')
stop('except', EXCEPT - 0.03, MON_ARR, 'Except you.')

# ======================================================================================================================
# 3  MONDAY MORNING, AND THE CALM BRAIN
# ======================================================================================================================
BRAIN = on('And your brain')
S3a = grid('3 the morning', MON_ARR, BRAIN, 92)
# the board flips NOW ARRIVING: the chime, eager, four notes up
a, b = pause_after('Monday arrives')
chime(a + 0.02, ['Bb4', 'Eb5', 'G5', 'Bb5'], step=0.075, until=b)
# the alarm and the staring contest: a pizzicato clock, tick-tock, and a low bass "dum" in each stare
LOOK = on('You look at it')
for b_ in range(S3a.n):
    for k in range(4):
        tt = S3a.t(b_, 4 * k)
        if a + 0.35 < tt < LOOK - 0.2:
            g('pizz', PIZZ, tt, 0.1, 'Bb3' if k % 2 == 0 else 'Eb4', 46)
g('bass', ABASS, a + 0.35, LOOK - a - 0.45, 'Eb2', 54)
# "You look at it. It looks at you.": the staring contest is silent (the Engine's silence; its stare sting plays in it)
stop('stare', LOOK - 0.03, BRAIN, 'You look at it.')

DUE = on('Due to Monday')
S3 = grid('3 the calm brain', BRAIN, DUE, 88, swing=0.16)
P3 = ['Abmaj7', 'Gm7', 'Fm7', ('Bbsus', 'Bb7'), 'Abmaj7', ('Fm7', 'Bb7')]
upright_lazy(S3, range(S3.n), P3, 0.95)
bass_long(S3, range(S3.n), P3, 0.8)
for b in range(S3.n):
    for st in range(0, 16, 2):
        dr(S3.t(b, st), SHAKER, (40 if st % 4 == 2 else 24) * 0.8)
# the brain's calm voice: a clarinet in each breath (he speaks softly, he nods, he yawns); a bassoon agrees
brain_lines = [
    ('calmly says', [(0.0, 0.22, 'F4', 66), (0.24, 0.22, 'Eb4', 60), (0.48, 0.3, 'C4', 56)]),
    ('not a real Monday', [(0.0, 0.18, 'G4', 64), (0.2, 0.32, 'F4', 58)]),
    ("Let's do next Monday", [(0.0, 0.2, 'Bb4', 66), (0.22, 0.2, 'G4', 60), (0.44, 0.42, 'Eb4', 56)]),
    ('And you agree', [(0.0, 0.16, 'G4', 64), (0.2, 0.24, 'Eb4', 58)]),
    ('Of course you agree', [(0.0, 0.16, 'Bb3', 62), (0.2, 0.24, 'Eb4', 58)]),
]
for ph, seq in brain_lines:
    a, b = pause_after(ph)
    room = b - a - 0.08
    k = min(1.0, room / (seq[-1][0] + seq[-1][1]))
    lick('reeds', CLAR, a + 0.04, [(dt * k, d * k, n, v) for dt, d, n, v in seq])
a, b = pause_after('sounds so mature')
lick('reeds', BASSOON, a + 0.04, [(0.0, 0.18, 'Eb3', 74), (0.22, 0.18, 'F3', 70), (0.44, 0.32, 'G3', 72)])
lick('reeds', CLAR, a + 0.04, [(0.0, 0.18, 'G4', 50), (0.22, 0.18, 'Ab4', 48), (0.44, 0.32, 'Bb4', 50)])
# the board flips POSTPONED: the chime falls, to the minor
a, b = pause_after('gets postponed')
chime(a + 0.02, ['G5', 'Eb5', 'C5'], step=0.12, until=b)
# "Due to Monday.": stop. "Quick pause." is said into the same silence (the music is on pause)
RESUME4 = on('If you have ever started')
stop('due', DUE - 0.03, RESUME4, 'Due to Monday.')

# ======================================================================================================================
# 4  THE PREPARATION TRAP: the subscribe vamp, then cheeky and busy
# ======================================================================================================================
TRAP = on('Now the preparation trap')
S4a = grid('4 the subscribe vamp', RESUME4, TRAP, 104)
P4a = ['Eb', 'Ab', 'Eb', 'Bb']
kalimba(S4a, range(S4a.n), P4a, 0.7)
shaker(S4a, range(S4a.n), 0.6)
bass_afro(S4a, range(S4a.n), P4a, 0.75)
# the long breath after "Right now.": a conga fill and a marimba run up into the trap
a, b = pause_after('Right now')
for k in range(int((b - a - 0.15) / 0.11)):
    dr(a + 0.05 + k * 0.11, [CONGA_OPEN, CONGA_MUTE, CONGA_OPEN, CONGA_LO][k % 4], 50 + 3 * k, exact=True)
run = ['Bb3', 'C4', 'D4', 'Eb4', 'F4', 'G4', 'Ab4', 'Bb4']
lick('marimba', MARIMBA, b - 0.05 - len(run) * 0.09, [(k * 0.09, 0.1, n, 56 + 4 * k) for k, n in enumerate(run)])

WHY = on('And here is why you do it')
S4 = grid('4 the preparation trap', TRAP, WHY, 116)
P4 = ['Eb', 'Cm7', 'Fm7', 'Bb7', 'Eb', 'C7', 'Fm7', 'Bb7', 'Ab', 'Bb7', 'Eb']
bass_walk(S4, range(S4.n), P4, 0.95)
shaker(S4, range(S4.n), 0.85)
congas(S4, range(S4.n), 0.9)
sticks(S4, range(S4.n), 0.9)
marimba(S4, range(S4.n), P4, 0.75)
pizz_chops(S4, range(1, S4.n), P4, 0.8)
# the muted trumpet's cheek, one lick per breath (a run, a shrug, a fall), never over a word
trap_licks = [
    [(0.0, 0.1, 'Bb4', 84), (0.12, 0.1, 'C5', 82), (0.24, 0.24, 'Eb5', 92)],
    [(0.0, 0.08, 'G4', 80), (0.09, 0.08, 'Ab4', 80), (0.18, 0.08, 'Bb4', 82), (0.27, 0.08, 'C5', 84),
     (0.36, 0.18, 'Eb5', 90)],
    [(0.0, 0.14, 'Eb5', 86), (0.18, 0.4, 'Bb4', 80)],
    [(0.0, 0.1, 'F4', 82), (0.14, 0.18, 'Bb4', 88)],
    [(0.0, 0.1, 'G4', 82), (0.14, 0.18, 'C5', 88)],
    [(0.0, 0.1, 'Ab4', 82), (0.14, 0.1, 'Bb4', 84), (0.28, 0.2, 'Eb5', 90)],
    [(0.0, 0.1, 'Eb5', 84), (0.12, 0.1, 'D5', 82), (0.24, 0.1, 'C5', 80), (0.36, 0.1, 'Bb4', 78), (0.48, 0.3, 'G4', 76)],
]
shopping_a, _ = pause_after('It is shopping')   # the till rings there (an effect): no lick
k = 0
for a, b in pauses_between(TRAP + 0.5, WHY + 0.1, 0.45):
    if abs(a - shopping_a) < 0.05:
        continue
    if abs(a - pause_after('feels like progress')[0]) < 0.05:
        # STARTED 0%: the muted trumpet deflates, wah-wah-wah-waaah (the cue sheet's sad trombone is this)
        lick('mute', MUTE, a + 0.03, [(0.0, 0.16, 'Bb4', 88), (0.19, 0.16, 'A4', 84), (0.38, 0.16, 'Ab4', 82)],
             chrom='wah')
        lick('mute', MUTE, a + 0.6, [(0.0, min(0.4, b - a - 0.66), 'G4', 84)],
             bends=[(0.08 + j * 0.03, int(500 * np.sin(j * 1.3))) for j in range(10)])
        continue
    seq = trap_licks[k % len(trap_licks)]
    if seq[-1][0] + seq[-1][1] <= b - a - 0.06:
        lick('mute', MUTE, a + 0.03, seq)
        k += 1

# ======================================================================================================================
# 5  WHY YOU DO IT: softer and curious; tender on "fear in a nicer outfit"
# ======================================================================================================================
FEAR = on('Perfect Monday is just fear')
S5 = grid('5 why you do it', WHY, FEAR, 96, swing=0.0)
P5 = ['Cm', 'Ab', 'Fm', 'G7', 'Cm', 'Ab', 'Fm', 'Bb', 'Bb']
GUARD = on('So your brain protects you')
pizz_tiptoe(S5, range(S5.n), P5, 0.9)
for b in range(S5.n):
    c = chord_at(P5, b)
    if S5.t(b) < GUARD - 0.5:
        g('bass', ABASS, S5.t(b, 0), 3 * S5.st, root(c), 70, ch=c)
        g('bass', ABASS, S5.t(b, 8), 3 * S5.st, root(c), 56, ch=c)
    if b % 2 == 0:
        top = tones(c, 'C6', 'C7')
        g('celesta', CELESTA, S5.t(b, 0), 0.6, top[1 % len(top)], 54, ch=c)
        g('celesta', CELESTA, S5.t(b, 6), 0.5, top[0], 44, ch=c)
    rolled('piano_upright', S5.t(b, 0), 0.5 * S5.bar, tones(c, 'G3', 'G4')[:3], 0.16, roll=0.04, release=0.3,
           ch=c, pan=-0.1)
# the curious clarinet ("And here is why you do it.")
a, b = pause_after('why you do it')
lick('reeds', CLAR, a + 0.05, [(0.0, 0.2, 'C4', 60), (0.22, 0.2, 'Eb4', 62), (0.44, 0.2, 'G4', 64),
                               (0.66, 0.4, 'Ab4', 62)])
# the board flips NEVER ARRIVES: the chime falls to the fifth and is left there, unresolved
a, b = pause_after('it never happens')
chime(a + 0.03, ['Bb5', 'F5', 'D5'], step=0.14, until=b)
# "That one can be awkward.": the cricket gets the room (the band drops right down for it)
stop('awkward', on('That one can be awkward') - 0.03, on('That one can be seen'), 'That one can be awkward.')
# "So your brain protects you.": the bodyguard's walk, low and slinky, under it
for b in S5.bars(GUARD - 0.5):
    for st, n in [(0, 'C2'), (3, 'C2'), (6, 'G1'), (8, 'Bb1'), (11, 'C2'), (14, 'G1')]:
        g('bass', ABASS, S5.t(b, st), 1.4 * S5.st, n, 74)
# "Perfect Monday is just fear in a nicer outfit.": tender. The grand, rolled, with a cello under it
FIX = on('So here is the fix')
tl = FIX - FEAR
# (earshot heard the first version, minor chords rolled slowly, as a sad solo piano: now major, with a soft pulse of
# eighths and a celesta line falling home above the voice)
CH['Fm9'] = (5, [5, 8, 0, 3, 7])
for k, (c, n, cel) in enumerate([('Abadd9', 'Ab2', 'G5'), ('Eb/G', 'G2', 'F5'), ('Fm9', 'F2', 'Eb5'),
                                  ('Bbsus', 'Bb2', 'D5')]):
    t = FEAR + k * tl / 4
    rolled('piano', t, tl / 4 + 0.3, [root(c, 'Ab2', 'G3')] + tones(c, 'Bb3', 'Eb5')[:4], 0.2, roll=0.06,
           release=0.8, pan=0.05, send=0.3)
    for j in range(1, 4):
        for x in tones(c, 'Eb4', 'Bb4')[:2]:
            s('piano', t + j * tl / 16, tl / 16 - 0.03, x, 0.12, release=0.2, pan=0.05, send=0.3, exact=True)
    s('cello', t, tl / 4 - 0.02, n, 0.44, attack=0.25, release=0.7, gain_db=-1, pan=-0.2, send=0.3, lp_hz=2600)
    g('celesta', CELESTA, t + 0.05, tl / 4 - 0.1, cel, 46, exact=True)
s('piano', FEAR + 3 * tl / 4 + tl / 8, tl / 8, 'Ab4', 0.2, release=0.6, send=0.3, exact=True)   # sus4 -> 3: Bb7

# ======================================================================================================================
# 6  THE FIX: steadier and sincere; a layer joins at each step
# ======================================================================================================================
BRACE_CUT, _ = pause_after('you just started and')
S6 = grid('6 the fix', FIX, BRACE_CUT, 96, swing=0.06)
P6 = ['Eb', 'Bb/D', 'Cm', 'Ab', 'Eb/G', 'Ab', 'Fm7', 'Bb']
ONE = on('One Shrink it')
TWO = on('Two start ugly')
THREE = on('Three make tomorrow')
SEE = on('See you just started')
upright_steady(S6, S6.bars(None, SEE - 0.1), P6, 1.0)
for b in S6.bars(None, SEE - 0.1):
    for st in (0, 8):
        g('bass', ABASS, S6.t(b, st), 7.2 * S6.st, root(chord_at(P6, b, st)), 72 if st == 0 else 58)
shaker(S6, S6.bars(ONE - 0.2, SEE - 0.1), 0.55)
marimba(S6, S6.bars(TWO - 0.2, SEE - 0.1), P6, 0.55)
kalimba(S6, S6.bars(THREE - 0.2, SEE - 0.1), P6, 0.55)
for b in S6.bars(THREE - 0.2, SEE - 0.1):
    c = chord_at(P6, b)
    s('cello', S6.t(b, 0), S6.bar - 0.1, root(c, 'Eb2', 'D3'), 0.3, attack=0.3, release=0.6, gain_db=-4, pan=-0.2,
      send=0.25, lp_hz=2400)
# each step is announced by a little rising figure in the breath before it, one step higher each time
for k, ph in enumerate(['One Shrink it', 'Two start ugly', 'Three make tomorrow']):
    a, b = pause_before(ph)
    figs = [['Eb5', 'F5', 'G5'], ['F5', 'G5', 'Ab5'], ['G5', 'Ab5', 'Bb5']]
    lick('chimes', VIBES, max(a + 0.05, b - 0.62), [(j * 0.16, 0.3 if j == 2 else 0.14, n, 62 + 4 * j)
                                                   for j, n in enumerate(figs[k])])
a, b = pause_after('next step easy')
lick('chimes', VIBES, a + 0.1, [(0.0, 0.14, 'Bb4', 58), (0.18, 0.14, 'C5', 60), (0.36, 0.5, 'Eb5', 64)])
# "See, you just started and": you brace; a roll swells under it, and the band stops before the blast that never comes
a, b = pause_after('See', near=176.0)
snare_roll(a + 0.05, BRACE_CUT - 0.02, 12, 72)
timp_roll(a + 0.1, BRACE_CUT - 0.02, 'Bb1', 20, 78)
g('bass', ABASS, SEE, BRACE_CUT - SEE - 0.04, 'Bb1', 60)
NOW8 = on('Now Monday you he arrives')
stop('nothing', BRACE_CUT, NOW8, 'nothing exploded.')

# ======================================================================================================================
# 7  A WARM BUILD: Monday you arrives; "Finally"; to "The hero was whoever started first"
# ======================================================================================================================
WORD_CUT, _ = pause_after('says one word')
S7 = grid('7 he arrives', NOW8, WORD_CUT, 92, swing=0.06)
P7 = ['Ab', 'Bb', ('Gm', 'Cm')]
upright_steady(S7, range(S7.n), P7, 1.0)
bass_afro(S7, range(S7.n), P7, 0.75)
shaker(S7, range(S7.n), 0.55)
congas(S7, range(S7.n), 0.45)
for b in range(S7.n):
    for st in (0, 8):
        c = chord_at(P7, b, st)
        s('cello', S7.t(b, st), S7.bar / 2 - 0.08, root(c, 'Eb2', 'D3'), 0.34, attack=0.2, release=0.5, gain_db=-3,
          pan=-0.2, send=0.25, lp_hz=2600)
# the board flips ARRIVED: the chime goes all the way home
a, b = pause_after('he arrives at last')
chime(a + 0.02, ['Eb5', 'G5', 'Bb5', 'Eb6'], step=0.07, until=b)
# "and he says one word.": stop. "Finally," alone. Then back, warmer, building
FIN_A, FIN_B = pause_after('Finally')
stop('finally', WORD_CUT, FIN_A + 0.03, 'Finally,')
HERO = on('The hero was whoever')
S7b = grid('7 the build', FIN_A + 0.03, HERO, 100, swing=0.0)
P7b = [('Ab', 'Bb'), ('Cm', 'Bb/D')]
for b in range(S7b.n):
    for st in (0, 8):
        c = chord_at(P7b, b, st)
        rolled('piano', S7b.t(b, st), S7b.bar / 2 + 0.2, [root(c, 'Ab2', 'G3')] + tones(c, 'Bb3', 'Bb4')[:3],
               min(0.36, 0.22 + 0.04 * (2 * b + st / 8)), roll=0.04, release=0.5, send=0.28)
    for st in range(0, 16, 2):
        dr(S7b.t(b, st), SHAKER, (30 if st % 4 else 22) + 5 * b)
# (no double bass here: earshot heard the build with it as a heavy hip-hop bass; the cello and the piano carry it)
upright_steady(S7b, range(S7b.n), P7b, 0.7, lh=False)
for k, n in enumerate(['Ab2', 'Bb2', 'C3', 'D3']):
    s('cello', S7b.t(0) + k * S7b.bar / 2, S7b.bar / 2 - 0.02, n, 0.3 + 0.04 * k, attack=0.2, release=0.4,
      gain_db=-3, pan=-0.2, send=0.25, lp_hz=2600)
lick('brass', HORN, FIN_A + 0.06, [(0.0, min(1.0, FIN_B - FIN_A - 0.15), n, 60) for n in ['Ab3', 'C4', 'Eb4']])
cym_swell(S7b.t(S7b.n - 1, 8), HERO - 0.03, 8, 46)

# ======================================================================================================================
# 8  THE HERO, AND THE CLOSING PHRASE on its own E-flat chord on the end screen
# ======================================================================================================================
FINAL = round(TOTAL - 5.0, 3)
S8 = grid('8 the hero and the close', HERO, FINAL, 104, swing=0.08)
P8 = ['Eb', 'Ab/Eb', 'Eb', 'Ab', 'Cm', 'Bb', ('Ab', 'Bb')]
# the arrival on "The hero": a warm E-flat, the grand, the cello and the bass (no brass over the words)
rolled('piano', HERO, S8.bar * 2, ['Eb2', 'Bb2', 'G3', 'Bb3', 'Eb4', 'G4'], 0.36, roll=0.035, release=1.0, send=0.3)
s('cello', HERO, S8.bar * 2 - 0.1, 'Eb2', 0.42, attack=0.15, release=0.8, gain_db=-2, pan=-0.2, send=0.25, lp_hz=2600)
g('bass', ABASS, HERO, S8.bar - 0.05, 'Eb2', 64, exact=True)
g('bass', ABASS, S8.t(1), S8.bar - 0.05, 'Eb2', 76)
rolled('piano', S8.t(1), S8.bar, ['Ab2', 'C3', 'Eb3', 'Ab3', 'C4'], 0.26, roll=0.04, release=0.8, send=0.3)
dr(HERO, SPLASH, 40, exact=True)
lick('kalimba', KALIMBA, HERO + 0.1, [(k * 0.12, 0.9, n, 58) for k, n in enumerate(['Bb5', 'Eb6', 'G6'])])
# in the breath after "started first": the horns sing the hero home
a, b = pause_after('whoever started first')
lick('brass', HORN, a + 0.05, [(0.0, 0.3, 'G4', 78), (0.32, 0.3, 'Ab4', 80), (0.64, min(0.7, b - a - 0.75), 'Bb4', 84)])
lick('brass', HORN, a + 0.05, [(0.0, 0.3, 'Eb4', 66), (0.32, 0.3, 'Eb4', 66), (0.64, min(0.7, b - a - 0.75), 'G4', 70)])
# "Now tell me...": the setup's groove comes home, softly, under the question and the goodbye
for b in S8.bars(S8.t(2), S8.t(S8.n - 1)):
    pr = P8
    kalimba(S8, [b], pr, 0.7)
    shaker(S8, [b], 0.6)
    bass_afro(S8, [b], pr, 0.75)
    upright_bounce(S8, [b], pr, 0.75)
    if b >= 4:
        marimba(S8, [b], pr, 0.6)
        congas(S8, [b], 0.6)
# the closing phrase (the end screen): Ab, Bb, home
lastb = S8.n - 1
for st, c, top in [(0, 'Ab', ['Ab4', 'C5', 'Eb5']), (8, 'Bb', ['Bb4', 'D5', 'F5'])]:
    for n in top:
        g('brass', HORN, S8.t(lastb, st), 7.4 * S8.st, n, 74 if S8.t(lastb, st) > LAST_WORD_END else 50)
    rolled('piano', S8.t(lastb, st), 7.6 * S8.st, [root(c, 'Ab1', 'G2')] + tones(c, 'Eb3', 'D4')[:3], 0.3,
           roll=0.04, release=0.4, send=0.28)
    g('bass', ABASS, S8.t(lastb, st), 7.4 * S8.st, root(c), 84)
marimba(S8, [lastb], [('Ab', 'Bb')], 0.7)
for k, n in enumerate([CONGA_MUTE, CONGA_OPEN, CONGA_MUTE, CONGA_OPEN]):     # a light conga pickup into the chord
    dr(S8.t(lastb, 12 + k), n, 44 + 5 * k, exact=True)
# the last chord: E-flat, everyone, ringing out over the end screen
RING = TOTAL - FINAL - 0.9
rolled('piano', FINAL, RING, ['Eb1', 'Eb2', 'Bb2', 'Eb3', 'G3', 'Bb3', 'Eb4', 'G4', 'Bb4', 'Eb5'], 0.4, roll=0.03,
       release=0.4, send=0.32)
s('cello', FINAL, RING - 0.6, 'Eb2', 0.4, attack=0.1, release=0.8, gain_db=-3, pan=-0.2, send=0.3, lp_hz=2600)
for n in ['Eb4', 'G4', 'Bb4']:
    g('brass', HORN, FINAL, 2.2, n, 60, exact=True)
g('bass', ABASS, FINAL, 2.5, 'Eb1', 92, exact=True)
for n in ['Eb5', 'G5', 'Bb5', 'Eb6']:
    g('chimes', VIBES, FINAL + 0.05, 3.0, n, 58, exact=True)
g('marimba', MARIMBA, FINAL, 0.6, 'Eb4', 74, exact=True)
g('marimba', MARIMBA, FINAL, 0.6, 'Bb4', 70, exact=True)
g('kalimba', KALIMBA, FINAL, 1.2, 'Eb5', 70, exact=True)
dr(FINAL, SPLASH, 44, exact=True)
lick('kalimba', KALIMBA, FINAL + 0.12, [(k * 0.09, 0.8, n, 66) for k, n in enumerate(['Eb5', 'G5', 'Bb5', 'Eb6'])])

# ======================================================================================================================
# the master lane: stop-downs, the cricket's room, the ending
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
samp = {"sr": 48000, "length_s": TOTAL, "seed": 7, "events": [{k: v for k, v in e.items() if k not in ('tag', 'chrom')}
                                                            for e in SAMP],
        "beds": [], "automation": [{"inst": "ALL", "points": ALL}], "reverb": {"default": "room"}}
gm = {"sr": 48000, "length_s": TOTAL, "soundfont": "/usr/share/sounds/sf2/FluidR3_GM.sf2", "notes": GM,
      "all": ALL, "stops": STOPS, "speech": SPEECH,
      "sections": [dict(name=G.name, t0=round(G.t0, 3), t1=round(G.t1, 3), bars=G.n, bpm=round(G.bpm, 1))
                   for G in GRIDS]}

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
# the stop-downs: the line lands in silence, nothing is written across a stop
need = {'Except you.', 'Due to Monday.', 'nothing exploded.', 'Finally,'}
have = {st['line'] for st in STOPS}
if need - have:
    problems.append('missing stop-downs: %s' % sorted(need - have))
for st in STOPS:
    for e in GM + SAMP:
        if e['t'] < st['resume'] - 0.02 and e['t'] + e['dur'] > st['cut'] + 0.001:
            problems.append('%s at %.2f sounds across the stop "%s"' % (e.get('stem', e.get('inst')), e['t'], st['line']))
    i, j = find(st['line'].rstrip('.,'), near=st['cut'] + 1.0)
    line0 = WORDS[i]['t0']
    line1 = span_end(st['line'].rstrip('.,'), near=st['cut'] + 1.0)
    if not (st['cut'] <= on(st['line'].rstrip('.,'), near=st['cut'] + 1.0) + 0.02 and line1 <= st['resume'] + 0.02):
        problems.append('the stop "%s" (%.2f-%.2f) does not hold the whole line (%.2f-%.2f)' % (
            st['line'], st['cut'], st['resume'], line0, line1))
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

os.makedirs(os.path.dirname(OUT_SAMP), exist_ok=True)
json.dump(samp, open(OUT_SAMP, 'w'), indent=0)
json.dump(gm, open(OUT_GM, 'w'), indent=0)
if '-q' not in sys.argv:
    for G in GRIDS:
        print('%-26s %7.2f-%7.2f  %2d bars at %5.1f BPM' % (G.name, G.t0, G.t1, G.n, G.bpm))
    for st in STOPS:
        print('stop %-8s %7.2f-%7.2f  "%s" (%d notes of the band left out)' % (st['name'], st['cut'], st['resume'],
                                                                               st['line'], st['dropped']))
from collections import Counter
print('%d GM notes (%s); %d sampler notes (%s); last sound %.2f s of %.2f; %.1f%% of note-time diatonic' % (
    len(GM), ', '.join('%s %d' % kv for kv in sorted(Counter(e['stem'] for e in GM).items())), len(SAMP),
    ', '.join('%s %d' % kv for kv in sorted(Counter(e['inst'] for e in SAMP).items())), last, TOTAL, 100 * dia / allp))
print('checks: ' + ('all clear' if not problems else '\n  ' + '\n  '.join(problems)))
