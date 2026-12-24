import sys
sys.path.insert(0, "$WORK/coverage_edit")
from data import *
from collections import defaultdict
tot = defaultdict(float); pres = defaultdict(lambda: defaultdict(float)); n = 0
for ch, rows in B.items():
    s = sum(r[1] for r in rows); c = defaultdict(float); p = defaultdict(float)
    for r in rows:
        n += 1; tot[r[3]] += r[1]; pres[r[2]][r[3]] += r[1]; c[r[3]] += r[1]; p[r[2]] += r[1]
    print(ch, s, dict(c), dict(p), PLAN[ch])
print(n, dict(tot), sum(tot.values()))
for k, v in pres.items(): print(k, dict(v), sum(v.values()))
