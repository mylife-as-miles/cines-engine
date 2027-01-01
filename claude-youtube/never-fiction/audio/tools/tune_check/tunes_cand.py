"""How close is a candidate to anything notated? Notes with lengths; repeated notes are joined; any key, any speed.
For the first two bars, for every pair of bars and for each half: the nearest melodies, by notes AND rhythm."""
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit
import tunes_cmp as T
D = os.environ.get('TUNES', 'out/tunes') + '/tunes/'


def join(steps, durs):
    s, d = [], []
    for a, b in zip(steps, durs):
        if s and s[-1] == a: d[-1] += b
        else: s.append(a); d.append(b)
    return np.array(s, np.int16), np.array(d, np.float32)


@njit(cache=False)
def scan(q, qd, S, Dd, off, gap, mis, out_s, out_e, out_h, free):
    """for every tune the best alignment of q with it, in any key and at several speeds: an equal step earns 0.5 and up to
    another 0.5 for the same length; a wrong note costs 1, a left-out or added one 0.6"""
    n = len(q)
    R = np.array([0.25, 0.3333, 0.5, 0.6667, 1.0, 1.3333, 2.0])
    for k in range(len(off) - 1):
        t = S[off[k]:off[k + 1]]; ld = Dd[off[k]:off[k + 1]]; m = len(t)
        best, be, bh = 0.0, 0, 0.0
        lo = t.min() - q.max(); hi = t.max() - q.min()
        for o in range(lo, hi + 1):
            hit = 0                                            # can this key reach anything at all?
            for i in range(n):
                for j in range(m):
                    if t[j] == q[i] + o: hit += 1; break
            if hit < n * 0.7: continue
            for r in R:
                prev = np.zeros(m + 1); ph = np.zeros(m + 1)
                for j in range(m + 1): ph[j] = 0.0 if j <= free else -9.0
                for i in range(n):
                    cur = np.zeros(m + 1); ch = np.full(m + 1, -99.0); ch[0] = ph[0] - gap
                    a = q[i] + o; lq = qd[i] + np.log2(r)
                    for j in range(m):
                        g = 0.5 + 0.5 * max(0.0, 1 - abs(ld[j] - lq)) if t[j] == a else -mis
                        cur[j + 1] = max(prev[j] + g, prev[j + 1] - gap, cur[j] - gap, 0.0)
                        ch[j + 1] = max(ph[j] + g, ph[j + 1] - gap, ch[j] - gap)
                        if cur[j + 1] > best: best, be = cur[j + 1], j
                    prev = cur; ph = ch
                v = ph[:min(m + 1, n + free + 5)].max()
                if v > bh: bh = v
        out_s[k] = best; out_e[k] = be; out_h[k] = bh


class Base:
    def __init__(self):
        self.db = pickle.load(open(D + 'db_all.pkl', 'rb')); S, Q, off = [], [], [0]; self.keep = []
        for k, (n, s, t) in enumerate(self.db):
            x = [(a[0], a[2]) for a in t[:160] if a[0] is not None and a[2] > 0]
            if len(x) < 8: continue
            st, du = join([a for a, _ in x], [b for _, b in x]); S.append(st); Q.append(du); off.append(off[-1] + len(st)); self.keep.append(k)
        self.S, self.D, self.off = np.concatenate(S), np.concatenate(Q), np.array(off); self.L = np.log2(self.D)

    def near(self, q, qd, top=6, free=2):
        n = len(self.off) - 1; s, e, h = np.zeros(n), np.zeros(n, np.int64), np.zeros(n)
        scan(q, np.log2(qd), self.S, self.L, self.off, 0.6, 1.0, s, e, h, free)
        res = {}
        for name, v in (("anywhere", s), ("at its start", h)):
            r, seen = [], set()
            for k in np.argsort(-v)[:80]:
                nm, src, _ = self.db[self.keep[k]]
                if nm and nm[:12].lower() in seen: continue
                seen.add(nm[:12].lower()); a = self.off[k]
                i0, i1 = (max(a, a + e[k] - len(q) - 1), a + e[k] + 1) if name == "anywhere" else (a, a + len(q) + 3)
                r.append((v[k] / len(q), nm[:44] or src, " ".join("CDEFGAB"[x % 7] + f"{y:.2g}" for x, y in zip(self.S[i0:i1], self.D[i0:i1]))))
                if len(r) >= top: break
            res[name] = (r, [int((v / len(q) >= x).sum()) for x in (.95, .9, .85, .8)])
        return res


def cand(s):
    """'F1 A1 G1 E2 | ...' -> bars of (step, length); letters as in D; ' raises an octave, , lowers it"""
    bars = []
    for b in s.split("|"):
        x = []
        for w in b.split():
            o = 4 + w.count("'") - w.count(","); x.append((T.STEP[w[0]] + 7 * o, float(w[1:].strip("',"))))
        bars.append(x)
    return bars


def study(base, name, s, show=5, which=None):
    b = cand(s); print("=" * 12, name, "|", s, flush=True)
    sets = [("bars 1-2", b[:2]), ("bars 1-3", b[:3]), ("bars 1-4", b[:4]), ("bars 3-4", b[2:4]), ("bars 5-6", b[4:6]), ("bars 5-8", b[4:8]), ("bars 7-8", b[6:8])]
    for lab, x in sets:
        x = [y for z in x for y in z]
        if not x or (which and lab not in which): continue
        q, d = join([a for a, _ in x], [c for _, c in x]); r = base.near(q, d, show)
        for k, (rows, n) in r.items():
            if k == "at its start" and not lab.startswith("bars 1"): continue
            print(f"  {lab} ({len(q)} notes) {k}: >=.95:{n[0]} .9:{n[1]} .85:{n[2]} .8:{n[3]}"); [print(f"      {v:.2f} {nm:44s} {z}") for v, nm, z in rows]
        sys.stdout.flush()


if __name__ == "__main__":
    base = Base(); w = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    for ln in open(sys.argv[1]):
        if ln.strip(): nm, s = ln.strip().split(":", 1); study(base, nm, s, int(sys.argv[2]) if len(sys.argv) > 2 else 5, w)
