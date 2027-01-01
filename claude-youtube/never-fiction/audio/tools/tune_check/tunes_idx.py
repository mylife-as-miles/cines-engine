"""A fast index over the 207,000 notated melodies: for every note the order of the next K steps (any key), so that a tune's runs are found at once.
build: writes tdb/*.npy ; Idx: loads them memory-mapped (a few hundred MB, shared)."""
import os, sys, pickle, json
import numpy as np
B = os.environ.get('TUNES', 'out/tunes') + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def build():
    import tunes_cand as C
    b = C.Base(); S = b.S.astype(np.int32); off = b.off; n = len(S); iv = np.zeros(n, np.int64); iv[:-1] = np.clip(np.diff(S), -9, 9) + 10
    last = np.zeros(n, bool); last[off[1:] - 1] = True; iv[last] = 0                       # 0 = the tune ends here
    np.save(B + 'tdb/S.npy', b.S); np.save(B + 'tdb/L.npy', b.L.astype(np.float32)); np.save(B + 'tdb/off.npy', off)
    json.dump([(b.db[k][0] or b.db[k][1], b.db[k][1]) for k in b.keep], open(B + 'tdb/names.json', 'w'))
    for K in (5, 6, 7):                                                                    # runs of 6, 7 and 8 notes
        code = np.zeros(n, np.int64); ok = np.ones(n, bool)
        for j in range(K):
            x = np.roll(iv, -j); x[n - j:] = 0; code = code * 20 + x; ok &= x > 0
        code[~ok] = -1; o = np.argsort(code, kind='stable'); o = o[code[o] >= 0]; np.save(B + f'tdb/c{K}.npy', code[o]); np.save(B + f'tdb/o{K}.npy', o.astype(np.int32))
    print(len(off) - 1, 'melodies', n, 'notes')


class Idx:
    def __init__(self):
        g = lambda f: np.load(B + f'tdb/{f}.npy', mmap_mode='r'); self.S, self.L, self.off = g('S'), g('L'), np.array(g('off'))
        self.c = {K: g(f'c{K}') for K in (5, 6, 7)}; self.o = {K: g(f'o{K}') for K in (5, 6, 7)}; self.names = json.load(open(B + 'tdb/names.json'))

    def tune(self, pos): return np.searchsorted(self.off, pos, 'right') - 1

    def at(self, q, K):
        """places where the K steps q[0..K] stand in the collection, in any rhythm"""
        code = 0
        for d in np.clip(np.diff(q[:K + 1]), -9, 9) + 10: code = code * 20 + int(d)
        a, b = np.searchsorted(self.c[K], [code, code + 1]); return self.o[K][a:b].astype(np.int64)

    def rhythm(self, pos, lq, K, tol, ends=True):
        """which of these places also keep the rhythm: each change of length within tol (log2); the last note of the run may be longer or shorter"""
        ok = np.ones(len(pos), bool)
        for j in range(K - (1 if ends else 0)): ok &= np.abs((self.L[pos + j + 1] - self.L[pos + j]) - (lq[j + 1] - lq[j])) <= tol
        return ok

    def longest(self, q, lq, tol=0.6, need=8):
        """runs of >= need notes in the same order and close rhythm: list of (notes, our first note, melody, place)"""
        K = need - 1; out = {}; n = len(q); order = np.zeros(n, int)
        for i in range(n - K):
            p = self.at(q[i:], K); order[i] = len(np.unique(self.tune(p))) if len(p) else 0
            p = p[self.rhythm(p, lq[i:], K, tol)] if len(p) else p
            for x in p:
                t = self.tune(x); r = need; end = self.off[t + 1]
                while i + r < n and x + r < end and q[i + r] - q[i + r - 1] == self.S[x + r] - self.S[x + r - 1] and abs((lq[i + r - 1] - lq[i + r - 2]) - (self.L[x + r - 1] - self.L[x + r - 2])) <= tol: r += 1
                if r > out.get(t, (0,))[0]: out[t] = (r, i, int(x))
        return sorted(((r, i, t, x) for t, (r, i, x) in out.items()), reverse=True), order

    def text(self, x, n): return " ".join("CDEFGAB"[v % 7] + f"{2.0 ** w:.2g}" for v, w in zip(self.S[x:x + n], self.L[x:x + n]))

    def opening(self, q, lq, K, tol=0.6, free=2):
        """melodies that BEGIN with our first K+1 notes (after at most `free` upbeat notes), close rhythm"""
        p = self.at(q, K); p = p[self.rhythm(p, lq, K, tol)]; t = self.tune(p); k = (p - self.off[t]) <= free; return list(zip(t[k], p[k]))


STEP = dict(C=0, D=1, E=2, F=3, G=4, A=5, B=6)


def parse(s, join=True):
    q, d, bar = [], [], []
    for b, z in enumerate(s.split("|")):
        for w in z.split():
            v = STEP[w[0]] + 7 * (w.count("'") - w.count(",")); l = float(w[1:].strip("',"))
            if join and q and q[-1] == v: d[-1] += l
            else: q.append(v); d.append(l); bar.append(b)
    return np.array(q), np.log2(np.array(d)), bar


def report(ix, name, s, top=4, tol=0.6):
    q, lq, bar = parse(s); r8, o8 = ix.longest(q, lq, tol, 8); r7, o7 = ix.longest(q, lq, tol, 7); op = {k: ix.opening(q, lq, k - 1, tol) for k in (6, 7, 8)}
    print(f"{name:16s}{len(q):3d} notes | same order and close rhythm: 7 notes {len(r7)}, 8 {len(r8)}, 9+ {sum(a[0] > 8 for a in r8)} | 8 in the same order, any rhythm: {o8.sum()} | begin so: 6 notes {len(op[6])}, 7 {len(op[7])}, 8 {len(op[8])}")
    seen = set()
    for r, i, t, x in r8 or r7:
        if ix.names[t][0][:9] in seen: continue
        seen.add(ix.names[t][0][:9]); print(f"      {r} notes, from our bar {bar[i] + 1}: {ix.names[t][0][:44]:44s} {ix.text(x, r)}")
        if len(seen) >= top: break
    for t, x in op[6][:3]: print(f"      begins so: {ix.names[t][0][:48]:48s} {ix.text(x, 10)}")


if __name__ == "__main__":
    if sys.argv[1] == "build": build()
    else:
        ix = Idx()
        for ln in open(sys.argv[1]):
            if ":" in ln: a, s = ln.strip().split(":", 1); report(ix, a, s, int(sys.argv[2]) if len(sys.argv) > 2 else 4)
