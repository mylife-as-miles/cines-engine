"""Longest runs of a tune inside the 254,000 PDMX scores (every part's top line): python -I pdmx_scan.py <candfile> [least notes, default 8] [regex for a closer look]"""
import os, sys, json, re
import numpy as np
from numba import njit
B = os.environ.get('TUNES', 'out/tunes') + '/'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tunes_idx as T


@njit(nogil=True)
def runs(S, L, off, q, lq, tol, need, use, best, pos, at):
    """per line: the longest run (close rhythm) -> best, place, our first note; use: lines to look at"""
    nq = len(q)
    for t in range(len(off) - 1):
        if not use[t]: continue
        a, b = off[t], off[t + 1]
        for x in range(a, b - need + 1):
            for i in range(nq - need + 1):
                if S[x + 1] - S[x] != q[i + 1] - q[i] or S[x + 2] - S[x + 1] != q[i + 2] - q[i + 1]: continue
                if i > 0 and x > a and S[x] - S[x - 1] == q[i] - q[i - 1] and abs((L[x] - L[x - 1]) - (lq[i] - lq[i - 1])) <= tol: continue
                r = 2
                while i + r < nq and x + r < b and S[x + r] - S[x + r - 1] == q[i + r] - q[i + r - 1] and (abs((L[x + r - 1] - L[x + r - 2]) - (lq[i + r - 1] - lq[i + r - 2])) <= tol): r += 1
                if r > best[t]: best[t] = r; pos[t] = x; at[t] = i


S, L = np.fromfile(B + 'pdb/S.i1', np.int8).astype(np.int16), np.fromfile(B + 'pdb/L.f4', np.float32); off = np.load(B + 'pdb/off.npy'); names = json.load(open(B + 'pdb/names.json'))
need = int(sys.argv[2]) if len(sys.argv) > 2 else 8; rx = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
txt = lambda x, n: " ".join("CDEFGAB"[v % 7] + f"{2.0 ** w:.2g}" for v, w in zip(S[x:x + n], L[x:x + n]))
print(len(names), 'lines', len(S), 'notes')
for l in open(sys.argv[1]):
    if ':' not in l: continue
    nm, s = l.split(':', 1); q, lq, bar = T.parse(s); n = len(names); best, pos, at = np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int64)
    use = np.ones(n, np.bool_)
    runs(S, L, off, q.astype(np.int16), lq.astype(np.float32), .6, 5, use, best, pos, at)
    print('==', nm, '| lines with a run of', {k: int((best == k).sum()) for k in range(6, 16) if (best == k).any()}); seen = set()
    for t in sorted(np.flatnonzero(best >= need), key=lambda t: -best[t])[:60]:
        k = names[t][0][:12]
        if k in seen: continue
        seen.add(k); print(f"   {best[t]} notes, our bar {bar[at[t]] + 1}, its note {pos[t] - off[t] + 1}: {names[t][0][:70]} | {txt(pos[t], best[t])}")
    op = [t for t in np.flatnonzero((best >= 6) & (at == 0)) if pos[t] - off[t] <= 2]; print('   begin with our first 6 or more notes:', [names[t][0][:50] for t in op][:30])
    if rx:
        for t in range(n):
            if rx.search(names[t][0]): print(f"      closer look: {best[t]} notes | {names[t][0][:60]} | {txt(off[t], 14)}")
