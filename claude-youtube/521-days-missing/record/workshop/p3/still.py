# Test stills of the page shots from the real gfx3 code, at low priority: still.py [--size WxH] [--sub N] [--tag T] SHOT:t,t ...
import sys, json, time, argparse
from pathlib import Path
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0, str(R / "gfx3"))
import cv2, numpy as np
from gl import FPS, GL, finish
import shots_page as sp
ap = argparse.ArgumentParser(); ap.add_argument("--size", default="960x540"); ap.add_argument("--sub", type=int, default=6); ap.add_argument("--tag", default="")
ap.add_argument("--stats", action="store_true"); ap.add_argument("jobs", nargs="+"); a = ap.parse_args(); w, h = map(int, a.size.split("x"))
E = {s["id"]: s for s in json.loads((R / "design/edit/EDL_v2.json").read_text())["shots"]}
D = Path("$WORK/p3/st"); D.mkdir(parents=True, exist_ok=True)
g = GL(w, h)
for job in a.jobs:
    shot, ts = job.split(":"); n = E[shot]["frames"]; t0 = time.time(); f = sp.make(shot, g, n / FPS)
    for s in ts.split(","):
        fr = min(round(float(s) * FPS), n - 1); t1 = time.time(); r = f(fr / FPS, a.sub); im = finish(r["hdr"], fr, **r.get("finish", {}))
        p = D / f"{shot}_{s}{a.tag}.png"; cv2.imwrite(str(p), im[..., ::-1])
        l = im.astype(np.float32) @ np.array([.299, .587, .114], np.float32)
        print(p.name, f"{time.time() - t1:.1f}s", f"mean {l.mean():.1f} p90 {np.percentile(l, 90):.0f} p99 {np.percentile(l, 99):.0f}", flush=True)
