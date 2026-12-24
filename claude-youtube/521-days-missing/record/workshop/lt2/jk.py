import sys, time, math
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0] = [R, R + "/..", R + "/../../../noir-kit"]
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import lake_town_yard as y
t = time.time()
P, L, F, U, mi, ch = y._sew()
print("pattern", len(P), len(F), time.time() - t, flush=True)
P0 = y._pose(P, L, ch["left"])
V, F, U, mi, ch = y.jacket_shape()
print("settled", round(time.time() - t, 1), V.min(0), V.max(0), flush=True)
def view(V, eye, aim, f, W, H, out, up=(0, 0, 1)):
    bv = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f_) for f_ in F])
    eye, aim = np.array(eye, float), np.array(aim, float)
    d = aim - eye; d /= np.linalg.norm(d); r = np.cross(d, up); r /= np.linalg.norm(r); u = np.cross(r, d)
    img = np.full((H, W, 4), 0.75, np.float32); img[..., 3] = 1
    Lg = Vector((0.6, 0.35, 0.72)).normalized()
    N0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for j in range(H):
        for i in range(W):
            D = Vector(d * f + r * (i - W / 2 + .5) - u * (j - H / 2 + .5)).normalized()
            h = bv.ray_cast(Vector(eye), D)
            if h[0] is None:
                if D.z < 0:
                    p = Vector(eye) + D * (-eye[2] / D.z); s = bv.ray_cast(p + Vector((0, 0, .003)), Lg, 3)
                    if s[0] is not None: img[H - 1 - j, i, :3] = 0.45
                continue
            n = h[1]; back = Vector(N0[h[2]]).dot(D) > 0
            if n.dot(D) > 0: n = -n
            s = bv.ray_cast(h[0] + n * 0.003, Lg, 3)
            l = 0.25 + 0.15 * n.z + (0.6 * max(0, n.dot(Lg)) if s[0] is None else 0)
            base = np.array((0.75, 0.72, 0.6)) if back else (np.array((0.55, 0.4, 0.4)) if mi[h[2]] == 2 else np.array((0.38, 0.42, 0.55)))
            img[H - 1 - j, i, :3] = base * l
    im = bpy.data.images.new("v", W, H); im.pixels.foreach_set(img.ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save()
S = sys.argv[1]
view(P0, (0.3, -1.2, 2.2), (0, 0.05, 0.1), 700, 480, 360, S + "/jk0.png")
c = V.mean(0)
view(V, (c[0], c[1] - 0.01, 2.6), c, 900, 480, 400, S + "/jk1.png", up=(0, 1, 0))
c = V.mean(0)
view(V, (c[0] + 2.6 * math.sin(2.1), c[1] - 2.6 * math.cos(2.1) * -1, 1.2), c, 900, 560, 300, S + "/jk2.png")
view(V, (c[0] + 0.6, c[1] - 2.6, 1.0), c, 900, 560, 300, S + "/jk3.png")
print("done", round(time.time() - t, 1))
