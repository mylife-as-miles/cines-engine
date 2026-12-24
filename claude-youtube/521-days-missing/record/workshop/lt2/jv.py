"""look at the jacket: jv.py stage(start|settled) turns out  -- ray casts, one BVH, plain light"""
import sys, time, math, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"
sys.path[:0] = [R, os.environ["ROOT"] + "/scenes", os.environ["ROOT"] + "/../noir-kit"]
mode, turns, out = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], sys.argv[3]
W_, H_ = 620, 250
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import lake_town_jacket as J
t = time.time()
if mode == "start":
    V0, F, FP, U, L, ch = J.sew()
else:
    V0, F, FP, U, L, ch = J.shape()
print("SHAPE", round(time.time() - t, 1), "s", len(V0), "points", len(F), "faces", V0.min(0).round(3), V0.max(0).round(3), flush=True)
cen = (V0.min(0) + V0.max(0)) / 2
V0 = V0 - np.array([cen[0], cen[1], 0])
def view(V, eye, aim, f, W, H, sun):
    bv = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f_) for f_ in F])
    eye, aim = np.array(eye, float), np.array(aim, float)
    d = aim - eye; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1)) if abs(d[2]) < .99 else np.array((1., 0, 0)); r /= np.linalg.norm(r); u = np.cross(r, d)
    img = np.zeros((H, W, 3), np.float32)
    N0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    VN = np.zeros_like(V)
    for k in range(3): np.add.at(VN, F[:, k], N0)
    VN /= np.linalg.norm(VN, axis=1)[:, None] + 1e-12
    Lg = Vector(sun).normalized()
    for j in range(H):
        for i in range(W):
            D = Vector(d * f + r * (i - W / 2 + .5) - u * (j - H / 2 + .5)).normalized()
            h = bv.ray_cast(Vector(eye), D)
            if h[0] is None:
                p = Vector(eye) + D * (-eye[2] / D.z) if D.z < 0 else Vector(eye)
                s = bv.ray_cast(p + Vector((0, 0, .002)), Lg, 3)
                img[j, i] = np.array((.42, .40, .37)) * (0.9 if s[0] is None else 0.38)
                continue
            fi = h[2]; a, b, c = V[F[fi]]; p = np.array(h[0])
            T = np.linalg.lstsq(np.stack([a, b, c], 1), p, rcond=None)[0] if False else None
            v0, v1, v2 = b - a, c - a, p - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; dn = d00 * d11 - d01 * d01 + 1e-18
            B = (d11 * d20 - d01 * d21) / dn; C = (d00 * d21 - d01 * d20) / dn; bc = np.array((1 - B - C, B, C))
            n = bc @ VN[F[fi]]; n /= np.linalg.norm(n) + 1e-12
            back = N0[fi] @ np.array(D) > 0
            if back: n = -n
            uv = bc @ U[F[fi]]
            if back:
                q = (np.abs(((uv / 0.065) % 1) - .5) < .17)
                col = np.array((.10, .20, .14)) * (0.55 if q[0] else 1) * (0.55 if q[1] else 1)
                if abs((uv[0] / .065) % 1 - .02) < .03 or abs((uv[1] / .065) % 1 - .02) < .03: col = np.array((.30, .36, .28))
            else:
                col = np.array((.22, .29, .38))
                if uv[1] < 1 and (uv[1] < J.BAND or FP[fi] == 4): col = col * .85
                if FP[fi] < 2 and abs(uv[0]) < .009: col = np.array((.75, .75, .72))
            s = bv.ray_cast(h[0] + Vector(n) * 0.003, Lg, 3)
            l = max(0, float(n @ np.array(Lg)))
            img[j, i] = col * ((1.5 * l if s[0] is None else 0) + np.array((.30, .33, .40)) * (0.6 + 0.4 * n[2]))
    return img
rows = []
for a in turns:
    a = math.radians(a); c, q = math.cos(a), math.sin(a)
    V = np.stack([V0[:, 0] * c - V0[:, 1] * q, V0[:, 0] * q + V0[:, 1] * c, V0[:, 2]], 1)
    rows.append(view(V, (0, -2.95, 1.38), (0, 0, 0.02), 1280 * 3.26 / 3.0, W_, H_, (0.79, -0.54, 0.29)))
if "top" in sys.argv:
    rows.append(view(V0, (0, 0.0, 3.0), (0, 0.0001, 0.0), 1280, W_, 420, (0.5, -0.5, 0.45)))
img = np.concatenate(rows, 0); img = np.clip(img, 0, 1) ** (1 / 2.2)
im = bpy.data.images.new("v", img.shape[1], img.shape[0]); a = np.ones((*img.shape[:2], 4), np.float32); a[..., :3] = img[::-1]
im.pixels.foreach_set(a.ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save(); print("WROTE", out, round(time.time() - t, 1))
