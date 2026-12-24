# Find where a night frame goes NaN: night_nan.py SHOT t sub
import json, sys
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np
from gl import FPS, GL
import shots_night
shot, t, sub = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); w, h = 960, 540
E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}; g = GL(w, h)
f = shots_night.make(shot, g, E[shot]["frames"] / FPS); P = shots_night._P[id(g)]
orig = P.render
def spy(fbo, S, j):
    orig(fbo, S, j); ct = np.frombuffer(P.ct.read(), np.float32).reshape(h, w, 4); vt = np.frombuffer(P.vt.read(), np.float32).reshape(h, w, 2)
    bad = ~np.isfinite(ct).all(-1); badv = ~np.isfinite(vt).all(-1)
    print("moment: colour non-finite", bad.sum(), "velocity non-finite", badv.sum(), "max |v|", np.nanmax(np.abs(vt[np.isfinite(vt)])) if np.isfinite(vt).any() else None,
          "where", np.argwhere(bad)[:3].tolist(), np.argwhere(badv)[:3].tolist(), "alpha there", ct[bad][:3, 3].tolist() if bad.any() else None, flush=True)
P.render = spy
r = f(round(t * FPS) / FPS, sub); a = r["hdr"]; print("hdr non-finite", (~np.isfinite(a)).any(-1).sum())
