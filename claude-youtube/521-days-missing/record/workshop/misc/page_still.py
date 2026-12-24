# Stills of the page shots without touching render.py: page_still.py SHOT t,t,... [WxH] [sub] -> out/gfx3/page/test/
import json, sys, time
from pathlib import Path
ROOT = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0, str(ROOT / "gfx3"))
import cv2
from gl import FPS, GL, finish
import shots_page
shot, ts = sys.argv[1], [float(x) for x in sys.argv[2].split(",")]
w, h = map(int, (sys.argv[3] if len(sys.argv) > 3 else "960x540").split("x")); sub = int(sys.argv[4]) if len(sys.argv) > 4 else 3
e = {s["id"]: s for s in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["shots"]}[shot]
t0 = time.time(); g = GL(w, h); f = shots_page.make(shot, g, e["frames"] / FPS); print(f"ready {time.time() - t0:.1f}s", flush=True)
o = ROOT / "out/gfx3/page/test"; o.mkdir(parents=True, exist_ok=True)
for t in ts:
    t1 = time.time(); fr = round(t * FPS); r = f(fr / FPS, sub); im = finish(r["hdr"], fr, **r.get("finish", {}))
    p = o / f"{shot}_{t:.2f}.png"; cv2.imwrite(str(p), im[..., ::-1]); print(p, f"{time.time() - t1:.1f}s", flush=True)
