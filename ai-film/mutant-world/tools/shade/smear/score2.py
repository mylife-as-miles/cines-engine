import csv, numpy as np, sys
sys.path.insert(0, '/dev/shm/mw/lib'); import frames
R = list(csv.DictReader(open('feats.csv')))
K = [k for k in R[0] if k != 'frame']
A = {k: np.array([float(r[k]) for r in R]) for k in K}
bad = list(range(2557, 2596)) + list(range(2714, 2722)) + list(range(2336, 2344)) + list(range(2426, 2440)) + list(range(2908, 2912))
clean = list(range(1804, 1907)) + list(range(570, 680)) + list(range(1660, 1731)) + list(range(2724, 2745)) + list(range(482, 540)) + list(range(2260, 2300)) + list(range(1941, 2033))
# weight toward missing line work on the characters and streaked edges
use = {'ch_bink': 2.0, 'ch_unl': 1.5, 'streak': 1.0, 'unl_r': 0.7}
S = {}
for k in use:
    cm, bm = np.median(A[k][clean]), np.median(A[k][bad])
    S[k] = np.clip((A[k] - cm) / (bm - cm), -1, 2)
haschar = A['ch'] > 0.03
num = np.zeros(len(R)); den = np.zeros(len(R))
for k, wt in use.items():
    m = haschar if k.startswith('ch') else np.ones(len(R), bool)
    num += wt * S[k] * m; den += wt * m
score = num / den
score[~haschar] *= 0.6   # no character on screen: background-only smear matters less
sm = np.convolve(score, np.ones(3) / 3, mode='same')
np.save('score2.npy', sm)
L = frames.log()
cur = json_ranges = None
import json
try:
    cov = json.load(open(sys.argv[1]))
except Exception:
    cov = []
g = np.zeros(len(R), int)
for d in cov:
    g[d['start']:d['end'] + 1] = d['grade']
# runs above threshold
th = float(sys.argv[2]) if len(sys.argv) > 2 else 0.55
runs = []; s = None
for i in range(len(sm) + 1):
    on = i < len(sm) and sm[i] > th
    if on and s is None: s = i
    if not on and s is not None:
        runs.append((s, i - 1)); s = None
lines = []
for a, b in runs:
    seg = sm[a:b + 1]
    pk = a + int(np.argmax(seg))
    gs = sorted(set(g[a:b + 1]))
    lines.append('%4d-%4d n=%2d mean=%.2f peak=%d(%.2f) mygrade=%s  %s' % (a, b, b - a + 1, seg.mean(), pk, seg.max(), gs, L[a]['moment']))
open('score2_runs.txt', 'w').write('\n'.join(lines))
for f in (2560, 2716, 2582, 2592, 2952, 3087, 392, 555, 1320, 2810, 2995, 3060, 2540, 2600, 2604, 2960, 3090, 2687, 1850, 613):
    print(f, round(float(sm[f]), 2), {k: round(float(S[k][f]), 2) for k in use}, file=sys.stderr)
