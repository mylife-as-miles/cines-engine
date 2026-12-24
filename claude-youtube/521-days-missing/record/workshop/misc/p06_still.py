# 06-06 stills from the scratch copy of gfx3: p06_still.py t,t,... [WxH] [sub] -> scratchpad/p06/new_<t>.png
import json, sys, time
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import cv2
from gl import FPS, GL, finish
import shots_page
ts = [float(x) for x in sys.argv[1].split(",")]; w, h = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1920x1080").split("x")); sub = int(sys.argv[3]) if len(sys.argv) > 3 else 1
shot = "v2-06-06"; e = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}[shot]; dur = e["frames"] / FPS
t0 = time.time(); g = GL(w, h); f = shots_page.make(shot, g, dur); print(f"ready {time.time() - t0:.1f}s", flush=True)
o = Path("$WORK/p06")
for t in ts:
    t1 = time.time(); fr = round(t * FPS); r = f(fr / FPS, sub); im = finish(r["hdr"], fr, **r.get("finish", {}))
    p = o / f"new_{t:.2f}.png"; cv2.imwrite(str(p), im[..., ::-1]); print(p.name, f"{time.time() - t1:.1f}s", flush=True)
