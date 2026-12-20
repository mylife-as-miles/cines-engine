#!/usr/bin/env python3
"""Mutant World's score so far (the 2:14: part 1, then part 2's take A2): two pieces, each played straight through.

  1  Kensuke Ushio's "Crybaby" (Countermelody's piano arrangement, played in code in music/crybaby/), from its main
     peak: bars 53-66, the second climax (rolled chords over the low strings) and then the tune once more, quietly,
     over the left hand alone. Its own key and tempo (B minor, 72). It starts on bar 53's downbeat 1.4 s into the
     film and its last bar ends on the blast (48.25 s), where her body changes.
  2  "A track after D.V.M.N." (music/dvmn-style/, an original in D.V.M.N.'s manner: none of Ushio's notes), from its
     start to the end of the film, as written. Its first bar is only a drone fading in, so it starts one bar before
     the blast, under Crybaby's last bar, and its first notes (the cell on glass, bar 2) sound on the blast: the
     intro under the transformation, the build from 1:05, the drop from 1:24.5 through the part 2 fight, the
     breakdown from 2:03 to the roof.

Nothing inside a piece is cut, reordered, faded out or timed to the picture: the author's notes on the first score
("you are forcing it ... it's cutting the flow. Keep the music flowing to the end", 20 December). The music dips
under each of the three lines with slow moves and comes straight back; the film's own sound is unchanged under it.

    PY=/root/leonxlnx/earshot/.venv/bin/python
    $PY -I score_cues.py render WORKDIR                 # Crybaby's bars; the original too, if it is not rendered
    $PY -I score_cues.py mix WORKDIR FILM.wav OUT.wav   # the score on the film clock, under the film's sound

FILM.wav is the film's own sound (build_mix.py original_wind_film: the takes' audio and the wind). The mix writes
OUT.wav (the film with the score), OUT_score.wav (the score alone, on the same clock) and prints the checks.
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
STYLE = os.path.join(REPO, 'music', 'dvmn-style', 'tools', 'compose.py')
STYLE_WAV = os.path.join(REPO, 'music', 'dvmn-style', 'out', 'dvmn_style.wav')
SR = 48000
FPS = 24
FRAMES = 1081 + 1081 + 1064                  # part 1 take A, take B, part 2 take A2
T_END = FRAMES / FPS                         # 134.4167 s
A2 = (1081 + 1081) / FPS                     # 90.0833: part 2 starts
BLAST = 48.25                                # part 1 B 3.21: colour back, the earth blasts up
LINES = [(9.04, 10.40), (26.45, 28.15), (90.90, 92.90)]   # "I heard you", "Still want to get up?", "That was ten percent."

CRY_BARS = (53, 66)                          # the second climax (53-62), then the tune once more, quietly (63-66)
DIP = -15.0                                  # dB under each line
RAMP = 1.2                                   # s, down before the line and back up after it
STYLE_BAR = 4 * 60 / 99.4                    # s, one bar of the original (99.4 BPM)
STYLE_AT = BLAST - STYLE_BAR                 # its bar 2, the first notes, on the blast

# levels: each piece's loudness (LUFS) over a stretch of it, before the dips
LEVEL = {'crybaby': (-28.0, (2.0, 34.0)),    # its climax
         'style': (-22.5, (86.0, 122.5))}    # its first drop, under the part 2 fight


def run(cmd, env=None):
    print('+', ' '.join(cmd), env or '', flush=True)
    subprocess.run(cmd, check=True, env={**os.environ, **(env or {})})


def render(work):
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, 'crybaby.wav')
    if not os.path.exists(out):
        run([sys.executable, '-I', CRY], {'CRY_BARS': '%d-%d' % CRY_BARS, 'CRY_SEED': '72', 'CRY_OUT': out})
    if not os.path.exists(STYLE_WAV):
        run([sys.executable, '-I', STYLE])


def dips(n):
    pts = [(0.0, 0.0)]
    for a, b in LINES:
        pts += [(a - RAMP, 0.0), (a, DIP), (b, DIP), (b + RAMP, 0.0)]
    pts += [(T_END - 0.5, 0.0), (T_END, -30.0)]          # the film's last half second, as the wind
    t = np.arange(n) / SR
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


def place(y, t0, n):
    out = np.zeros((n, 2))
    i0 = int(round(t0 * SR))
    a, b = max(0, i0), min(n, i0 + len(y))
    out[a:b] = y[a - i0:b - i0]
    return out


def mix(work, film_path, out_path):
    film, sr = sf.read(film_path, dtype='float64')
    assert sr == SR and abs(len(film) / SR - T_END) < 1e-3, (sr, len(film) / SR)
    n = len(film)
    meter = pyln.Meter(SR)
    cry, s1 = sf.read(os.path.join(work, 'crybaby.wav'), dtype='float64')
    bars = json.load(open(os.path.join(work, 'crybaby.json')))['bars']
    t_cry = BLAST - bars[str(CRY_BARS[1] + 1)]          # its last bar ends on the blast
    style, s2 = sf.read(STYLE_WAV, dtype='float64')
    assert s1 == s2 == SR
    parts = {'crybaby': place(cry, t_cry, n), 'style': place(style, STYLE_AT, n)}
    report = {'crybaby_bar53': round(t_cry + bars[str(CRY_BARS[0])], 3), 'style_start': round(STYLE_AT, 3), 'style_bar2': BLAST}
    score = np.zeros((n, 2))
    for name, x in parts.items():
        lo, hi = LEVEL[name][1]
        g = LEVEL[name][0] - lufs(meter, x[int(lo * SR):int(hi * SR)])
        score += x * 10 ** (g / 20)
        report[name + '_gain_db'] = round(g, 1)
        print(f'{name}: gain {g:+.1f} dB to {LEVEL[name][0]} LUFS over {lo}-{hi} s')
    print(f'Crybaby bar 53 at {report["crybaby_bar53"]:.3f} s, bar 67 (the blast) at {BLAST}; the original from {STYLE_AT:.3f}, its bar 2 on the blast')
    score *= dips(n)[:, None]
    total = film + score
    gs = limit(total, -2.0)
    red = -20 * np.log10(gs + 1e-12)
    total *= gs[:, None]
    base = os.path.splitext(out_path)[0]
    sf.write(out_path, total.astype(np.float32), SR, subtype='PCM_24')
    sf.write(base + '_score.wav', (score * gs[:, None]).astype(np.float32), SR, subtype='PCM_24')
    print(f'film {lufs(meter, film):.1f} LUFS; score alone {lufs(meter, score):.1f}; with the score '
          f'{lufs(meter, total):.1f}; limiter max {red.max():.1f} dB, over 1 dB on {(red > 1).mean() * 100:.2f}%')
    for i, (a, b) in enumerate(LINES):
        seg = score[int(a * SR):int(b * SR)]; fs = film[int(a * SR):int(b * SR)]
        db = lambda v: 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-12)   # noqa: E731
        print(f'  line {i + 1} {a:6.2f}-{b:6.2f}: score {db(seg):6.1f} dBFS rms, film {db(fs):6.1f}')
    json.dump(report, open(base + '_cues.json', 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'render':
        render(sys.argv[2])
    elif sys.argv[1] == 'mix':
        mix(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
