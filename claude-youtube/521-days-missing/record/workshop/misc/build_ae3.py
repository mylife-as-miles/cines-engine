# From night_ae3.json (every frame at 480x270): per frame the weakest curve (1.6 .. 2.4) and then the exposure nearest 1 that keep the
# graded frame inside the brief with a small margin; the curve (up to 3.0) only rises where a frame's mean and its lights cannot both be kept
# otherwise. The exposure is smoothed inside each frame's own range (so it never pumps where it need not), the curve held over a few
# frames round where it is needed. Prints the worst frame of each shot, then writes AE_PTS / CA_PTS into shots_night.py.
#   build_ae3.py [--write] [JSON]
import json, os, re, sys
import numpy as np
S = "$WORK"; SN = os.environ.get("SN", S + "/night_ws/gfx3/shots_night.py")
args = [a for a in sys.argv[1:] if not a.startswith("--")]; D = json.load(open(args[0] if args else S + "/night_ae3.json"))
EG = np.array([.62, .76, .88, 1.0, 1.15, 1.35, 1.65]); LE = np.log(EG); CAS = np.array([1.6, 2.4])
LIFTED = ("v2-09-02", "v2-09-03")                                           # the ground lifted: mean up to 60 there
def margin(shot): return dict(mlo=42.0, mhi=58.8 if shot in LIFTED else 53.8, p90=82.5, p99lo=134.0, p99hi=221.0)
def brief(shot): return dict(mlo=38.0, mhi=60.0 if shot in LIFTED else 55.0, p90=80.0, p99lo=130.0, p99hi=225.0)
GL_ = np.linspace(LE[0], LE[-1], 241)                                       # fine grid of log exposure
CG = np.linspace(1.6, 3.0, 15)                                              # curve strengths tried: the curve is linear in its strength
                                                                            # (and monotone up to 4), so 2.4 .. 3.0 is extrapolated exactly


def table(Sg, ca):                                                          # stats over GL_ at curve ca: (241, 3)
    j = (ca - CAS[0]) / (CAS[1] - CAS[0]); A = Sg[0] + (Sg[1] - Sg[0]) * j
    return np.column_stack([np.interp(GL_, LE, A[:, c]) for c in range(3)])


def viol(T, b):                                                             # how far outside the bounds, in graded units
    m, p90, p99 = T[..., 0], T[..., 1], T[..., 2]
    return (np.maximum(b["mlo"] - m, 0) + np.maximum(m - b["mhi"], 0) + np.maximum(b["p90"] - p90, 0)
            + np.maximum(b["p99lo"] - p99, 0) + np.maximum(p99 - b["p99hi"], 0))


def gauss(x, sig):
    k = np.exp(-.5 * (np.arange(-int(4 * sig), int(4 * sig) + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(x, len(k) // 2, mode="edge"), k, "valid")


pts, cpts, report = {}, {}, []
for shot in sorted(D):
    R = [q for q in D[shot] if q.get("w", 0) >= .5 and "S" in q]            # where the night grade is at least half on (the page frames keep their look)
    if not R: continue
    t = np.array([q["t"] for q in R]); Sg = [np.array(q["S"], float) for q in R]; mg = margin(shot); bf = brief(shot); n = len(R)
    # the weakest curve that leaves some exposure inside the margins; where none does, the one that comes closest
    need = np.empty(n)
    for i in range(n):
        v = [viol(table(Sg[i], c), mg).min() for c in CG]; ok = [c for c, x in zip(CG, v) if x <= 0]
        need[i] = ok[0] if ok else CG[int(np.argmin(v))]
    ca = np.maximum(gauss(np.array([need[max(0, i - 2):i + 3].max() for i in range(n)]), 1.5), need)   # held round where needed
    # each frame's exposure range at its curve (where it has none, the point that comes closest), then the exposure nearest 1,
    # smoothed inside the ranges: Gaussian of .1 s, put back into the ranges, sixty times
    lo, hi, tgt = np.empty(n), np.empty(n), np.empty(n)
    for i in range(n):
        T = table(Sg[i], ca[i]); v = viol(T, mg); ok = np.where(v <= 0)[0]
        if len(ok): lo[i], hi[i] = GL_[ok[0]], GL_[ok[-1]]
        else: lo[i] = hi[i] = GL_[int(np.argmin(v))]
        tgt[i] = np.clip(0.0, lo[i], hi[i])
    x = tgt.copy()
    for _ in range(60): x = np.clip(gauss(x, 2.4), lo, hi)
    pred = np.array([[np.interp(x[i], GL_, table(Sg[i], ca[i])[:, c]) for c in range(3)] for i in range(n)])
    vb = viol(pred, bf); out = np.where(vb > 0)[0]
    room = np.array([min(p[0] - bf["mlo"], bf["mhi"] - p[0], p[1] - bf["p90"], p[2] - bf["p99lo"], bf["p99hi"] - p[2]) for p in pred])
    w_ = int(np.argmax(vb)) if len(out) else int(np.argmin(room)); step = np.abs(np.diff(x)).max() if n > 1 else 0.0
    print(f"{shot}: {n} frames, {len(out)} outside the brief; curve above 1.6 on {int((ca > 1.61).sum())} frames (up to {ca.max():.2f}); "
          f"exposure {np.exp(x.min()):.2f}..{np.exp(x.max()):.2f}, at most {100 * (np.exp(step) - 1):.1f} % a frame")
    for i in out[:12]: print(f"   OUT {t[i]:5.2f}  {pred[i][0]:5.1f} {pred[i][1]:5.1f} {pred[i][2]:5.1f}   curve {ca[i]:.2f} exposure {np.exp(x[i]):.2f}")
    report.append(f"WORST {shot} {t[w_]:.2f}s mean {pred[w_][0]:.1f} p90 {pred[w_][1]:.1f} p99 {pred[w_][2]:.1f}" + (f" ({len(out)} frames outside)" if len(out) else " (all inside)"))
    pts[shot] = [(round(float(a), 4), round(float(np.exp(b)), 4)) for a, b in zip(t, x)]
    cpts[shot] = [(round(float(a), 4), round(float(c), 3)) for a, c in zip(t, ca)]
print("\n".join(report))
txt = ("# each shot's exposure through time (night_measure3.py, build_ae3.py): every frame measured at 480x270; per frame the weakest curve\n"
       "# and the exposure nearest 1 that keep it inside mean 42..53.8 (58.8 in 09-02, 09-03), p90 >= 82.5, p99 134..221, smoothed\n"
       "AE_PTS = {\n" + "".join(f'    "{k}": {v},\n' for k, v in pts.items()) + "}\nAE = {k: Track(*v) for k, v in AE_PTS.items()}\n"
       "CA_PTS = {\n" + "".join(f'    "{k}": {v},\n' for k, v in cpts.items()) + "}\nCA = {k: Track(*v) for k, v in CA_PTS.items()}\n")
if "--write" in sys.argv:
    s = open(SN).read()
    pat = (r"# each shot's exposure through time \(night_measure.*?\nAE = \{k: Track\(\*v\) for k, v in AE_PTS.items\(\)\}\n"
           r"(CA_PTS = \{.*?\nCA = \{k: Track\(\*v\) for k, v in CA_PTS.items\(\)\}\n)?")
    s2, k = re.subn(pat, lambda m: txt, s, count=1, flags=re.S); assert k == 1, "exposure block not found"
    open(SN, "w").write(s2); print("written")
