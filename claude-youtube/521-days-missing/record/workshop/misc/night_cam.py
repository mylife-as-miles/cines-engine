# Where the page is in a night shot's camera: night_cam.py SHOT t,t,...
import json, sys
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np
from gl import FPS
import shots_night as sn
class FakeP:
    def card(s, cid): return sn.sp.Page.card(s, cid) if False else {"hero": (0, 0, 10, 10)}
shot = sys.argv[1]; E = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}; dur = E[shot]["frames"] / FPS
W = sn.world(); M = W["M"]; corners = [sn.card_pt(M, q) for q in ((0, 0), (900, 0), (900, 580), (0, 580), (450, 290))]
# rebuild the shot's camera function by running its factory with a stub page that records scene()
import types
P = types.SimpleNamespace(card=lambda cid: {"hero": (40, 60, 300, 120)}, g=types.SimpleNamespace(h=540, w=960), _n=4)
f = sn.SHOTS[shot](P, shot, dur)
cl = f.__closure__; draw = [c.cell_contents for c in cl if getattr(c.cell_contents, "__name__", "") == "draw"][0]
scene = [c.cell_contents for c in draw.__closure__ if getattr(c.cell_contents, "__name__", "") == "scene"][0]
for t in (float(x) for x in sys.argv[2].split(",")):
    S = scene(t); cam = S["cam"]; Mv = cam.mat(960 / 540)
    out = []
    for p in corners:
        q = Mv @ np.array([*p, 1.0]); out.append("behind" if q[3] <= 0 else f"({q[0]/q[3]:+.2f},{q[1]/q[3]:+.2f})")
    gz = float(W["Z"](cam.eye[0], cam.eye[1])); print(f"t {t:.2f} eye {np.round(cam.eye).tolist()} (over the ground {cam.eye[2] - gz:.1f}, zW {W['zW']:.1f}) at {np.round(cam.at).tolist()} page {' '.join(out)}")
