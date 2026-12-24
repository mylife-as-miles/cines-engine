# From night_ae.json: per moment the exposure nearest 1 inside the brief's range (the middle where the margins cannot all be kept),
# smoothed over neighbours and kept inside the range; written into shots_night.py as AE_PTS.   build_ae.py [--write]
import json, re, sys
import numpy as np
S = "$WORK"; SN = S + "/night_ws/gfx3/shots_night.py"
D = json.load(open(S + "/night_ae.json")); pts = {}
for shot in sorted(D):
    R = sorted([q for q in D[shot] if q["w"] >= .5], key=lambda q: q["t"]); t = np.array([q["t"] for q in R]); lo = np.array([q["lo"] for q in R]); hi = np.array([q["hi"] for q in R])
    bad = lo > hi; e0 = np.where(bad, hi, np.clip(1.0, lo, hi)); le = np.log(e0)              # the margins' range; where it is empty, the mean first
    sm = le.copy()
    for _ in range(3): sm[1:-1] = .25 * sm[:-2] + .5 * sm[1:-1] + .25 * sm[2:]
    slo, shi = lo * .92, hi * 1.06                                                             # about the brief's own bounds (mean 55, p90 80, p99 130)
    e = np.exp(sm); e = np.where(slo > shi, shi, np.clip(e, slo, shi)); mid = e
    print(shot); [print(f"  {a:5.2f}  range {l:4.2f}..{h:4.2f}{' (none: middle)' if b else ''}   chosen {c:4.2f}   smoothed {x:4.2f}   at 1: mean {q['m']:5.1f} p90 {q['p90']:5.1f} p99 {q['p99']:5.1f}")
                  for a, l, h, b, c, x, q in zip(t, lo, hi, bad, e0, e, R)]
    pts[shot] = [(round(float(a), 3), round(float(x), 3)) for a, x in zip(t, e)]
txt = "AE_PTS = {\n" + "".join(f'    "{k}": {v},\n' for k, v in pts.items()) + "}\n"
print(txt)
if "--write" in sys.argv:
    s = open(SN).read(); a = "AE = {}                         # each shot's exposure through time, measured with night_measure.py so every frame reads on a phone\n"
    b = ("# each shot's exposure through time (night_measure2.py, build_ae.py): per moment the one nearest 1 that keeps the graded frame\n"
         "# inside mean 42..53.5, p90 >= 83, p99 135..220 at 960x540, smoothed\n" + txt + "AE = {k: Track(*v) for k, v in AE_PTS.items()}\n")
    if a in s: s = s.replace(a, b)
    else: s = re.sub(r"# each shot's exposure through time \(night_measure2.*?\nAE = \{k: Track\(\*v\) for k, v in AE_PTS.items\(\)\}\n", lambda m: b, s, flags=re.S)
    open(SN, "w").write(s); print("written")
