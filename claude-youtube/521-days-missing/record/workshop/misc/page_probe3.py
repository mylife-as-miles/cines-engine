import sys; sys.path.insert(0, "gfx3")
import numpy as np
from gl import GL, Camera
import shots_page as sp
g = GL(480, 270); f = sp.make("v2-04-09", g, 4.4167); P = sp._P[id(g)]
scene = [c.cell_contents for c in f.__closure__ if getattr(c.cell_contents, "__name__", "") == "scene"][0]
def probe(S, tag):
    P.render(g.one, S, (0, 0)); a = np.frombuffer(P.scene.read(components=4, dtype="f4"), np.float32).reshape(270, 480, 4)
    print(tag, "drawn frac", round(float((a[..., 3] < 1e4).mean()), 3))
for t in (2.4, 2.5, 2.55, 2.6, 3.0):
    probe(scene(t), t)
S = scene(2.6); c = S["cam"]
for d in (19.5, 25, 40):
    S["cam"] = Camera(c.at, d, 30, 27, 34); probe(S, f"dist {d}")
S["cam"] = Camera(c.at, 19.5, 30, 27, 34, near=1.0); probe(S, "near1")
