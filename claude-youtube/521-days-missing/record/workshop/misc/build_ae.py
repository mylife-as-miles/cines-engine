# From night_ae.json: per moment the exposure nearest 1 inside the brief's range (the middle where the margins cannot all be kept),
# smoothed over neighbours and kept inside the range; written into shots_night.py as AE_PTS.   build_ae.py [--write]
import json, re, sys
import numpy as np
S = "$WORK"; SN = S + "/night_ws/gfx3/shots_night.py"
D = json.load(open(S + "/night_ae.json")); pts = {}
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.0), 1.0); return u * u * (3 - 2 * u)
NUDGE = {"v2-09-04": [(1.68, 1.73, 1.92, 2.00, .05)], "v2-09-05": [(.70, .75, .86, .92, .045)]}   # checked with the real grade: mean 55.4-55.7 there without it
for shot in sorted(D):
    R = sorted([q for q in D[shot] if q["w"] >= .5], key=lambda q: q["t"]); t = np.array([q["t"] for q in R]); lo = np.array([q["lo"] for q in R]); hi = np.array([q["hi"] for q in R])
    bad = lo > hi; e0 = np.where(bad, hi, np.clip(1.0, lo, hi)); le = np.log(e0)              # the margins' range; where it is empty, the mean first
    # smoothed in time, not by sample, so it never pumps: a Gaussian of .12 s on a 1/48 s grid, then at most 2.5 % a frame either way
    g = np.arange(t[0], t[-1] + 1e-9, 1 / 48); lg = np.interp(g, t, le); sg = .12 * 48; k = np.exp(-.5 * (np.arange(-int(4 * sg), int(4 * sg) + 1) / sg) ** 2); k /= k.sum()
    sm = np.convolve(np.pad(lg, len(k) // 2, mode="edge"), k, "valid"); m = np.log(1.03) / 2
    for a0, a1, b0, b1, d in NUDGE.get(shot, []):                                              # where the sky fills the frame, a little less: a slow dip of a few %
        sm += np.log(1 - d * np.array([ss(a0, a1, x) * (1 - ss(b0, b1, x)) for x in g]))
    for i in range(1, len(sm)): sm[i] = np.clip(sm[i], sm[i - 1] - m, sm[i - 1] + m)
    for i in range(len(sm) - 2, -1, -1): sm[i] = np.clip(sm[i], sm[i + 1] - m, sm[i + 1] + m)
    e = np.exp(np.interp(t, g, sm)); slo, shi = lo * .92, hi * 1.06                            # about the brief's own bounds (mean 55, p90 80, p99 130)
    print(shot); [print(f"  {a:5.2f}  range {l:4.2f}..{h:4.2f}{' (none: middle)' if b else ''}   chosen {c:4.2f}   smoothed {x:4.2f}{'  OUT of the brief ' + ('high' if x > sh else 'low') if (x > sh or x < sl) else ''}   at 1: mean {q['m']:5.1f} p90 {q['p90']:5.1f} p99 {q['p99']:5.1f}")
                  for a, l, h, b, c, x, sl, sh, q in zip(t, lo, hi, bad, e0, e, slo, shi, R)]
    gg = g[::4]; pts[shot] = [(round(float(a), 3), round(float(np.exp(x)), 3)) for a, x in zip(gg, sm[::4])]      # every two frames
txt = "AE_PTS = {\n" + "".join(f'    "{k}": {v},\n' for k, v in pts.items()) + "}\n"
print(txt)
if "--write" in sys.argv:
    s = open(SN).read(); a = "AE = {}                         # each shot's exposure through time, measured with night_measure.py so every frame reads on a phone\n"
    b = ("# each shot's exposure through time (night_measure2.py, build_ae.py): per moment the one nearest 1 that keeps the graded frame\n"
         "# inside mean 42..53.5, p90 >= 83, p99 135..220 at 960x540, smoothed\n" + txt + "AE = {k: Track(*v) for k, v in AE_PTS.items()}\n")
    if a in s: s = s.replace(a, b)
    else: s = re.sub(r"# each shot's exposure through time \(night_measure2.*?\nAE = \{k: Track\(\*v\) for k, v in AE_PTS.items\(\)\}\n", lambda m: b, s, flags=re.S)
    open(SN, "w").write(s); print("written")
