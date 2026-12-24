# As night_measure.py, but cheaper: the bloom once per moment (scaled for the other exposures) and finish's per-pixel steps on
# every other pixel; grain left out. Checked against the real finish on the first moment of each shot.
#   night_measure2.py OUT.json SHOT:t0:t1:step ...
import json, sys, time
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np
from gl import FPS, GL, bloom, finish
import shots_night
shots_night.MEASURE = True
E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}
g = GL(960, 540); out = json.loads(Path(sys.argv[1]).read_text()) if Path(sys.argv[1]).exists() else {}
EG = np.array([.62, .76, .88, 1.0, 1.15, 1.35, 1.65]); a_, p_ = shots_night.CURVE
yy, xx = np.mgrid[0:540, 0:960].astype(np.float32); D = (((xx / 960 - .5) ** 2 * 1.1 + (yy / 540 - .5) ** 2) * 2)[::2, ::2]
def pix(a, vig, w):
    L = a @ np.array([.2126, .7152, .0722], np.float32) + 1e-6; T = L * (1 + L / 9.0) / (1 + L * .82); r = a * (T / L)[..., None]
    pk = r.max(-1, keepdims=True); r = np.where(pk > 1, 1 - (1 - np.minimum(r / pk, 1)) * np.exp(-(pk - 1) * .55), r)
    r = np.clip(r, 0, 1) ** (1 / 2.2); x = r * r * (3 - 2 * r); r = r + .22 * (x - r)
    l = r @ np.array([.299, .587, .114], np.float32); r += (l[..., None] - .5) * np.array([.022, .0, -.026], np.float32)
    r = np.clip(r * (1 - vig * D ** 1.2)[..., None], 0, 1)
    if w > 0: r = np.clip(r + a_ * w * (r - p_) * r * (1 - r) ** 2, 0, 1)
    L = (r @ np.array([.299, .587, .114], np.float32)) * 255; return L.mean(), np.percentile(L, 90), np.percentile(L, 99)
def real(hdr, fin, fr, w):
    x = finish(hdr, fr, **fin).astype(np.float32) / 255
    if w > 0: x = np.clip(x + a_ * w * (x - p_) * x * (1 - x) ** 2, 0, 1)
    L = (x @ np.array([.299, .587, .114], np.float32)) * 255; return L.mean(), np.percentile(L, 90), np.percentile(L, 99)
for job in sys.argv[2:]:
    shot, t0, t1, st = job.split(":"); t0, t1, st = float(t0), float(t1), float(st); T0 = time.time()
    f = shots_night.make(shot, g, E[shot]["frames"] / FPS); rows = out.get(shot, []); print(f"{shot} ready {time.time() - T0:.0f}s", flush=True); first = True
    for t in np.arange(t0, t1 + 1e-6, st):
        fr = round(t * FPS); T1 = time.time(); r = f(fr / FPS, 1); w = r["w"]; T2 = time.time()
        if w <= 0: continue
        fin = r["finish"]; A = bloom(np.maximum(r["hdr"], 0) * fin.get("exposure", 1.0), fin.get("glow", .10))[::2, ::2]
        S = np.array([pix(A * e ** w, fin.get("vig", .20), w) for e in EG]); le = np.log(EG)
        def at(col, v): return float(np.exp(np.interp(v, np.maximum.accumulate(S[:, col]) + np.arange(len(EG)) * 1e-4, le)))
        lo = max(at(0, 42.0), at(1, 83.0), at(2, 135.0)); hi = min(at(0, 53.5), at(2, 220.0)); s1 = S[3]
        chk = ""
        if first: rr = real(r["hdr"], fin, fr, w); chk = f"   real finish at 1: {rr[0]:5.1f} {rr[1]:5.1f} {rr[2]:5.1f}"; first = False
        rows = [q for q in rows if abs(q["t"] - fr / FPS) > 1e-3] + [dict(t=round(fr / FPS, 4), w=w, lo=lo, hi=hi, m=float(s1[0]), p90=float(s1[1]), p99=float(s1[2]))]
        print(f"{shot} {fr / FPS:5.2f} w {w:.2f}  at 1: {s1[0]:5.1f} {s1[1]:5.1f} {s1[2]:5.1f}   e {lo:4.2f}..{hi:4.2f}{'  NONE' if lo > hi else ''}   "
              f"render {T2 - T1:.0f}s stats {time.time() - T2:.0f}s{chk}", flush=True)
        out[shot] = sorted(rows, key=lambda q: q["t"]); Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
