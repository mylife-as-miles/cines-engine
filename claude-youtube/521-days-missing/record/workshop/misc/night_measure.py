# Measure each night shot through time and find, per moment, the exposures that keep the graded frame inside the brief:
#   mean 42..53.5, p90 >= 83, p99 135..220 (the brief: mean 38..55, p90 > 80, p99 130..225), at 960x540.
#   night_measure.py OUT.json SHOT:t0:t1:step ...   (stills' size, sub 1; the shot's grade weight w comes from the shot)
import json, sys, time
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np
from gl import FPS, GL, finish
import shots_night
shots_night.MEASURE = True
E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}
g = GL(960, 540); out = {}; EG = np.array([.62, .76, .88, 1.0, 1.15, 1.35, 1.65]); a_, p_ = shots_night.CURVE
def stats(hdr, fin, fr, w, e):
    im = finish(hdr, fr, **{**fin, "exposure": fin.get("exposure", 1.0) * e ** w}); x = im.astype(np.float32) / 255
    if w > 0: x = np.clip(x + a_ * w * (x - p_) * x * (1 - x) ** 2, 0, 1)
    L = (x @ np.array([.299, .587, .114], np.float32)) * 255; return L.mean(), np.percentile(L, 90), np.percentile(L, 99)
for job in sys.argv[2:]:
    shot, t0, t1, st = job.split(":"); t0, t1, st = float(t0), float(t1), float(st); T0 = time.time()
    f = shots_night.make(shot, g, E[shot]["frames"] / FPS); rows = []; print(f"{shot} ready {time.time() - T0:.0f}s", flush=True)
    for t in np.arange(t0, t1 + 1e-6, st):
        fr = round(t * FPS); r = f(fr / FPS, 1); w = r["w"]
        if w <= 0: continue
        S = np.array([stats(r["hdr"], r["finish"], fr, w, e) for e in EG]); le = np.log(EG)
        def at(col, v): return float(np.exp(np.interp(v, np.maximum.accumulate(S[:, col]) + np.arange(len(EG)) * 1e-4, le)))   # where a statistic reaches v
        lo = max(at(0, 42.0), at(1, 83.0), at(2, 135.0)); hi = min(at(0, 53.5), at(2, 220.0))
        s1 = stats(r["hdr"], r["finish"], fr, w, 1.0)
        rows.append(dict(t=round(fr / FPS, 4), w=w, lo=lo, hi=hi, m=s1[0], p90=s1[1], p99=s1[2]))
        print(f"{shot} {fr / FPS:5.2f} w {w:.2f}  at 1: {s1[0]:5.1f} {s1[1]:5.1f} {s1[2]:5.1f}   e {lo:4.2f}..{hi:4.2f}{'  NONE' if lo > hi else ''}", flush=True)
    out[shot] = rows; Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
