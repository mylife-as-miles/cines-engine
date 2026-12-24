import json, sys, time
from pathlib import Path
ROOT = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0, str(ROOT / "gfx3"))
from gl import FPS, GL, finish
import shots_page
shot, t = sys.argv[1], float(sys.argv[2])
e = {s["id"]: s for s in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["shots"]}[shot]
g = GL(1920, 1080); f = shots_page.make(shot, g, e["frames"] / FPS)
P = None
orig = shots_page.Page.render; acc = {"render": 0.0, "n": 0}
def timed(self, *a, **k):
    t0 = time.process_time(); w0 = time.time(); r = orig(self, *a, **k); self.g.c.finish(); acc["render"] += time.time() - w0; acc["n"] += 1; return r
shots_page.Page.render = timed
f(t, 6)
t0 = time.time(); c0 = time.process_time(); r = f(t + 1 / FPS, 6); t1 = time.time(); c1 = time.process_time(); acc["render"] = 0; acc["n"] = 0
r = f(t, 6); t2 = time.time(); c2 = time.process_time(); im = finish(r["hdr"], 1, **r.get("finish", {})); t3 = time.time(); c3 = time.process_time()
print(shot, t, "frame wall %.1f cpu %.1f | moments %d render-wall %.1f | finish wall %.1f cpu %.1f" % (t2 - t1, c2 - c1, acc["n"], acc["render"], t3 - t2, c3 - c2))
