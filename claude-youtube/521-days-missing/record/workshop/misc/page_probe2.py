import sys; sys.path.insert(0, "gfx3")
import numpy as np, moderngl
from gl import GL
import shots_page as sp
g = GL(480, 270); f = sp.make("v2-04-09", g, 4.4167); P = sp._P[id(g)]
import types
for t in (1.8, 2.3, 2.6):
    cl = f.__closure__; scene = [c.cell_contents for c in cl if callable(c.cell_contents) and getattr(c.cell_contents, "__name__", "") == "scene"][0]
    S = scene(t); cam = S["cam"]; print(t, "eye", np.round(cam.eye, 2), "at", np.round(cam.at, 1), "dist", round(cam.dist, 2), "dof", S["dof"])
    P.render(g.one, S, (0, 0)); a = np.frombuffer(P.scene.read(components=4, dtype="f4"), np.float32).reshape(270, 480, 4)[::-1]
    print("  alpha min/med", a[..., 3].min(), np.median(a[..., 3]), "rgb med", np.median(a[..., :3].reshape(-1, 3), 0), "nan", np.isnan(a).sum())
