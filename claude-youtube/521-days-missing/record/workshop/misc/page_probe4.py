import sys; sys.path.insert(0, "gfx3")
import numpy as np, cv2
from gl import GL, finish
import shots_page as sp
g = GL(960, 540); f = sp.make("v2-04-09", g, 4.4167); P = sp._P[id(g)]
scene = [c.cell_contents for c in f.__closure__ if getattr(c.cell_contents, "__name__", "") == "scene"][0]
def shot(S):
    P.render(g.one, S, (0, 0)); return np.frombuffer(g.one.read(components=4, dtype="f4"), np.float32).reshape(540, 960, 4)[::-1, :, :3].copy()
S = scene(0.95); a = shot(S)
for k in ("close", ):
    S2 = scene(0.95); S2["sheets"][-1].pop("close"); b = shot(S2)
d = np.abs(a - b).sum(-1); print("max diff", d.max(), "frac>0.01", (d > .01).mean())
cv2.imwrite(sys.argv[1], np.clip(d * 20, 0, 1) * 255)
S3 = scene(0.95); S3["sheets"][-1]["shK"] = 0.0; c = shot(S3); d2 = np.abs(a - c).sum(-1); print("shadow diff", d2.max(), (d2 > .01).mean())
