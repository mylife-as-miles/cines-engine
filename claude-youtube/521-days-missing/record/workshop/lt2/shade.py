"""Where the sun falls in the driveway frame, for a list of sun directions: shade.py out.png az,alt az,alt ..."""
import sys, math, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"; RT = os.environ["ROOT"]
sys.path[:0] = [R, RT + "/scenes", RT + "/../noir-kit"]
out, suns = sys.argv[1], [tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]]
os.environ["TIME"] = "dawn"; os.environ["CAR"] = "1"; sys.argv = ["x", "--", "lake_town", "driveway", "x"]
import bpy, numpy as np
from mathutils import Vector
import setkit as sk
sk.reset()
import lake_town as lt
lt.build()
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
c = lt.CAMERAS["driveway"]; co = sk.camera(c["loc"], c["aim"], c["lens"]); lt.apply_camera("driveway")
for cc in sc.collection.children: cc.hide_viewport = cc.hide_render
for o in bpy.data.objects:
    if "halo" in o.name: o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
P = np.array(co.calc_matrix_camera(dg, x=1920, y=1080)); I = np.linalg.inv(P); M = np.array(co.matrix_world)
W, H = 320, 180
E = co.matrix_world.translation
G = {}
for j in range(H):
    for i in range(W):
        n = I @ np.array(((i + .5) / W * 2 - 1, 1 - (j + .5) / H * 2, 0.0, 1.0)); n = n[:3] / n[3]
        d = Vector(M[:3, :3] @ n).normalized()
        r = sc.ray_cast(dg, E, d)
        if r[0]:
            q = r[2] if r[2].dot(d) < 0 else -r[2]
            nm = r[4].name; al = 0.5
            if "jacket" in nm: al = 0.25
            elif nm.startswith("la") or "lawn" in nm or "tree" in nm or "spruce" in nm or "shrub" in nm: al = 0.12
            elif "suv" in nm: al = 0.08
            G[j, i] = (r[1] + q * 0.004, q, al, nm)
import subprocess
ims = []
for az, alt in suns:
    a, h = math.radians(az), math.radians(alt); L = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))
    im = np.zeros((H, W, 3)); im[:] = (150, 180, 210); n = dict(jacket=[0, 0], drive=[0, 0], garage=[0, 0])
    for (j, i), (p, q, al, nm) in G.items():
        k = max(0.0, q.dot(L)); lit = k > 0 and not sc.ray_cast(dg, p, L)[0]
        v = al * (0.35 * np.array((0.55, 0.75, 1.15)) + (2.1 * k * np.array((1.15, 0.95, 0.75)) if lit else 0)); im[j, i] = 255 * np.clip(v, 0, 1) ** (1 / 2.2)
        for kk, t in (("jacket", "jacket"), ("home_drive", "drive"), ("garage", "garage")):
            if nm.startswith(kk) and t in n: n[t][0] += lit; n[t][1] += 1
    print(az, alt, {k: round(a / max(1, b), 2) for k, (a, b) in n.items()}, flush=True); ims.append(im.astype(np.uint8))
    np.save(out + ".npy", np.stack(ims))
