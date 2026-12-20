#!/usr/bin/env python3
"""Mutant World's score so far (the 2:14: part 1, then part 2's take A2), made from two pieces already played in code
in this repo: Kensuke Ushio's "Crybaby" (Countermelody's piano arrangement, music/crybaby/) and "D.V.M.N."
(Freontwel's orchestral transcription, music/dvmn/). Both are Ushio's music from Devilman Crybaby; the notes stay out
of git, and this file holds only the cue sheet: which bars play, in which order, at which tempo and key, and where on
the film clock.

    PY=/root/leonxlnx/earshot/.venv/bin/python
    $PY -I score_cues.py render WORKDIR                 # the four cues, from the two renderers (about 4 min)
    $PY -I score_cues.py mix WORKDIR FILM.wav OUT.wav   # the score on the film clock, under the film's sound

FILM.wav is the film's own sound (build_mix.py original_wind_film: the takes' audio and the wind). The mix writes
OUT.wav (the film with the score), OUT_score.wav (the score alone, on the same clock) and prints the checks.

The cues (film clock, s):
  1  Crybaby, bars 3-10, in A minor (a tone down), from 2.11: under the opening, the knocks, "I heard you" and the
     beating. Bar 10 ends on the pick-up into the tune, and the downbeat it leads to is the neck crack (28.83): the
     piano's dampers fall there and the crack lands in silence.
  2  Crybaby, bars 11-14 (the tune), from 33.41, as she lies in the mud and the knocks come again, to the wind's
     cut at 46.74: the phrase ends where the wind falls silent.
  3  D.V.M.N., 23 bars at 65.81 bpm (Ushio's 66, a hair slower), bar line on the HIT (69.42) and on the street
     (124.12). In order: the drums' intro (3-4) faded in under the blast; the build (13-16) from the cords tearing,
     its flute run on the last beat landing on the whip; the tune (17-18) on the HIT, faded out before her face;
     a bar's rest; the chant (33-35) with the orbs and the standoff; bar 41 under Gaku's line, its run into the tune
     (42-46, the choir at 46) as the fight starts; the drum break (29-30) from his catch through the still glass;
     the ostinato's last bar (57) in the office, its cymbal roll into the crash (58) on the street, and the strings'
     last A (58-59) dying under the piano. The four-bar harmony cycle (Am | G | F#m7b5 | Fmaj7 G7) is kept across
     every join.
  4  Crybaby, bars 10-12, in A minor, a second performance (seed 73): bar 10 from the hand in the car, the tune's
     downbeat on the uppercut (128.33), its second long note held under the roof to the end.
The music is 25 dB down under each line, moving over more than a second; it enters softly and builds.
"""
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
CRY = os.path.join(REPO, 'music', 'crybaby', 'tools', 'render.py')
DV = os.path.join(REPO, 'music', 'dvmn', 'tools', 'render.py')
SR = 48000
FPS = 24
FRAMES = 1081 + 1081 + 1064                  # part 1 take A, take B, part 2 take A2
T_END = FRAMES / FPS                         # 134.4167 s

# ------------------------------------------------------------------ the picture's times (film clock, s)
A2 = (1081 + 1081) / FPS                     # 90.0833: part 2 starts
CRACK = 28.83                                # part 1 A: the neck jerk, then silence
TUNE1 = 33.41                                # after the mud has rained back over her
WIND_CUT = 46.74                             # part 1 B 1.70: the wind falls to near silence
BLAST = 48.25                                # B 3.21: colour back, the earth blasts up
HIT = 69.42                                  # B 24.375: both tips strike his back
STREET = A2 + 34.04                          # A2's cut 13 (its cuts land 0.708 s before the written times)
UPPERCUT = A2 + 38.25                        # A2's second impact frame: his fist lifts her chin
LINES = [(9.04, 10.40), (26.45, 28.15), (90.90, 92.90)]   # "I heard you", "Still want to get up?", "That was ten percent."

SHIFT = -2                                   # Crybaby from B minor to A minor, D.V.M.N.'s key
BAR = (STREET - HIT) / 15                    # D.V.M.N.: 15 bars from the HIT to the street
BPM = 240.0 / BAR                            # 65.81
DV_BARS = [3, 4, 13, 14, 15, 16, 17, 18, 0, 33, 34, 35, 41, 42, 43, 44, 45, 46, 29, 30, 57, 58, 59]
DV_HIT_INDEX = 6                             # the plan's bar on the HIT (bar 17, the tune)
DV_LEAD = 0.5                                # the renderer's silence before its first bar

CUES = {
    'cry1': dict(kind='cry', bars='3-10', seed=72, anchor=(11, CRACK)),
    'cry2': dict(kind='cry', bars='11-14', seed=72, anchor=(11, TUNE1)),
    'dvmn': dict(kind='dv'),
    'cry3': dict(kind='cry', bars='10-12', seed=73, anchor=(11, UPPERCUT)),
}

# levels: each cue's loudness (LUFS) over a stretch where it plays at its full level, before the moves below
LEVEL = {'cry1': (-31.0, (12.0, 25.0)), 'cry2': (-31.0, (35.0, 45.0)), 'dvmn': (-24.0, (95.0, 113.0)),
         'cry3': (-25.5, (128.3, 134.0))}

# the moves (film time, dB), straight lines in dB between the points; flat before the first and after the last
MOVES = {
    'cry1': [(2.0, -10), (5.5, -2), (6.3, -5), (7.9, -5), (9.0, -25), (10.4, -25), (11.8, 0), (25.4, 0),
             (26.5, -25), (28.15, -25), (28.7, -12), (28.86, -12), (29.3, -80)],
    'cry2': [(33.3, -3), (36.0, 0), (37.6, 0), (38.3, -5), (39.4, -5), (40.4, 0), (46.70, 0), (47.05, -80)],
    'dvmn': [(48.30, -80), (49.5, -18), (52.0, -10), (54.8, -8), (62.0, -5), (69.3, 3), (73.3, 3), (75.6, -80),
             (80.2, -80), (80.5, -12), (83.0, -2), (86.5, 2), (89.8, 2), (90.9, -25), (92.6, -25), (93.9, -1),
             (95.0, 0), (113.0, 0), (113.3, 6), (115.6, 6), (116.4, 2), (118.9, 2), (120.3, 0), (124.4, 0), (125.5, -4), (128.2, -12),
             (130.5, -80)],
    'cry3': [(124.8, -12), (126.2, 0), (133.9, 0), (T_END, -40)],
}
TP_CEIL = -2.0                               # the film's true-peak ceiling (dBTP)


def run(cmd, env):
    print('+', ' '.join(cmd), {k: v for k, v in env.items() if k.startswith(('CRY_', 'DV_'))}, flush=True)
    subprocess.run(cmd, check=True, env={**os.environ, **env})


def render(work):
    os.makedirs(work, exist_ok=True)
    for name, c in CUES.items():
        out = os.path.join(work, name + '.wav')
        if os.path.exists(out):
            print(name, 'already rendered'); continue
        if c['kind'] == 'cry':
            run([sys.executable, '-I', CRY], {'CRY_BARS': c['bars'], 'CRY_TRANSPOSE': str(SHIFT),
                                              'CRY_SEED': str(c['seed']), 'CRY_OUT': out})
        else:
            plan = os.path.join(work, 'dvmn_plan.json')
            json.dump({'bars': DV_BARS, 'bpm': BPM}, open(plan, 'w'))
            run([sys.executable, '-I', DV], {'DV_PLAN': plan, 'DV_OUT': out, 'DV_TUNE': '1'})


def offset(work, name):
    """film time of the cue file's first sample"""
    c = CUES[name]
    if c['kind'] == 'dv':
        return HIT - DV_HIT_INDEX * BAR - DV_LEAD
    bars = json.load(open(os.path.join(work, name + '.json')))['bars']
    bar, t = c['anchor']
    return t - bars[str(bar)]


def moves(n, pts, t0=0.0):
    t = t0 + np.arange(n) / SR
    return 10 ** (np.interp(t, [p[0] for p in pts], [p[1] for p in pts]) / 20)


def tp_env(x):
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    return up[:len(x) * 4].reshape(-1, 4).max(1)


def limit(x, ceil_db, look=0.003, rel=0.08, blk=32):
    """a 4x oversampled true-peak limiter (3 ms look-ahead), as the film's own master"""
    c = 10 ** (ceil_db / 20); nb = -(-len(x) // blk)
    pk = np.pad(tp_env(x), (0, nb * blk - len(x))).reshape(nb, blk).max(1)
    need = np.minimum(1, c / (pk + 1e-12)); Lk = max(1, int(look * SR / blk))
    need = minimum_filter1d(need, 2 * Lk + 3); gg = np.empty(nb); cur = 1.0; ar = np.exp(-blk / (rel * SR))
    for i in range(nb):
        cur = need[i] if need[i] < cur else need[i] + (cur - need[i]) * ar
        gg[i] = cur
    gg = uniform_filter1d(gg, 2 * Lk + 1)
    return np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, gg)


def lufs(meter, x):
    try:
        return meter.integrated_loudness(x)
    except ValueError:
        return -99.0


def mix(work, film_path, out_path):
    film, sr = sf.read(film_path, dtype='float64')
    assert sr == SR and abs(len(film) / SR - T_END) < 1e-3, (sr, len(film) / SR)
    n = len(film)
    meter = pyln.Meter(SR)
    score = np.zeros((n, 2))
    report = {}
    for name in CUES:
        y, s2 = sf.read(os.path.join(work, name + '.wav'), dtype='float64')
        assert s2 == SR
        t0 = offset(work, name)
        i0 = int(round(t0 * SR))
        placed = np.zeros((n, 2))
        a, b = max(0, i0), min(n, i0 + len(y))
        placed[a:b] = y[a - i0:b - i0]
        lo, hi = LEVEL[name][1]
        g = LEVEL[name][0] - lufs(meter, placed[int(lo * SR):int(hi * SR)])
        placed *= 10 ** (g / 20) * moves(n, MOVES[name])[:, None]
        score += placed
        report[name] = dict(start=round(t0, 3), gain_db=round(g, 1))
        print(f'{name}: file starts at film {t0:8.3f} s; gain {g:+.1f} dB to {LEVEL[name][0]} LUFS over {lo}-{hi} s')
    total = film + score
    gs = limit(total, TP_CEIL)
    red = -20 * np.log10(gs + 1e-12)
    total *= gs[:, None]
    base = os.path.splitext(out_path)[0]
    sf.write(out_path, total.astype(np.float32), SR, subtype='PCM_24')
    sf.write(base + '_score.wav', (score * gs[:, None]).astype(np.float32), SR, subtype='PCM_24')
    print(f'film {lufs(meter, film):.1f} LUFS; score alone {lufs(meter, score):.1f}; with the score '
          f'{lufs(meter, total):.1f}; limiter max {red.max():.1f} dB, over 1 dB on {(red > 1).mean() * 100:.2f}%')
    # the score's level where the picture asks for silence, and under each line
    for lab, (a, b) in [('crack', (28.95, 29.75)), ('wind cut', (47.10, 48.25)), ('her face', (75.9, 79.9))] + \
            [(f'line {i + 1}', w) for i, w in enumerate(LINES)]:
        seg = score[int(a * SR):int(b * SR)]
        rms = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        film_rms = 20 * np.log10(np.sqrt(np.mean(film[int(a * SR):int(b * SR)] ** 2)) + 1e-12)
        print(f'  {lab:10s} {a:7.2f}-{b:6.2f}: score {rms:6.1f} dBFS rms, film {film_rms:6.1f}')
    json.dump(dict(report, bpm=BPM, bar=BAR), open(base + '_cues.json', 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'render':
        render(sys.argv[2])
    elif sys.argv[1] == 'mix':
        mix(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
