# Stills of the coloured night shots from the workspace copy, several shots in one process:
#   night_still.py [--size 960x540] [--sub 3] [--tag x] SHOT:t,t,... [SHOT:t,...]  -> out/gfx3/page/test/night/
import argparse, json, sys, time
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import cv2, numpy as np
from gl import FPS, GL, finish
import shots_night
ap = argparse.ArgumentParser(); ap.add_argument("jobs", nargs="+"); ap.add_argument("--size", default="960x540"); ap.add_argument("--sub", type=int, default=3); ap.add_argument("--tag", default="")
a = ap.parse_args(); w, h = map(int, a.size.split("x"))
E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}
t0 = time.time(); g = GL(w, h); o = WS / "out/gfx3/page/test/night"; o.mkdir(parents=True, exist_ok=True)
for job in a.jobs:
    shot, ts = job.split(":"); f = shots_night.make(shot, g, E[shot]["frames"] / FPS); print(f"{shot} ready {time.time() - t0:.1f}s", flush=True)
    for t in (float(x) for x in ts.split(",")):
        t1 = time.time(); fr = round(t * FPS); r = f(fr / FPS, a.sub); im = r["img"] if "img" in r else finish(r["hdr"], fr, **r.get("finish", {}))
        L = im.astype(np.float32) @ np.array([.299, .587, .114], np.float32)
        p = o / f"{shot}_{t:.2f}{a.tag}.png"; cv2.imwrite(str(p), im[..., ::-1])
        print(f"{p.name} {time.time() - t1:.1f}s  mean {L.mean():.1f} p90 {np.percentile(L, 90):.1f} p99 {np.percentile(L, 99):.1f}", flush=True)
