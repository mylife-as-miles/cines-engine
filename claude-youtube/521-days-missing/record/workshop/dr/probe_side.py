import sys, time, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import desert_road as dr
dr.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
def px(pt):
    p = world_to_camera_view(sc, sc.camera, Vector(pt))
    return (round(p.x * 960), round((1 - p.y) * 540), round(p.z, 1))
n = "day_side"; c = dr.CAMERAS[n]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=4, clip_end=c["clip_end"])
cam["stage_camera"] = n
dr.apply_camera(n)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
print("cam", c["loc"], "shift", sc.camera.data.shift_y)
for k, h in dr.V.items():
    if h.hide_render: continue
    xs, ys = [], []
    for o in dr.cars.REG[h.name]["parts"]:
        if o.type not in ("MESH", "CURVE") or o.hide_render: continue
        oe = o.evaluated_get(dg)
        for cc in oe.bound_box:
            p = world_to_camera_view(sc, sc.camera, oe.matrix_world @ Vector(cc))
            xs.append(p.x * 960); ys.append((1 - p.y) * 540)
    print(k, [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))])
tp = dr.st.OBJ["tposts"]
# fence posts: evaluate instance positions near the view
for y in np.arange(290, 335, 5.0):
    zg = dr._gz(-20.0, y)
    print("post y", y, "foot", px((-20, y, zg)), "top", px((-20, y, zg + 1.1)))
d = Vector(c["aim"]) - Vector(c["loc"]); d.z = 0; d.normalize()
L = Vector(c["loc"])
print("horizon", px((L.x + d.x * 20000, L.y + d.y * 20000, L.z)))
for dist in (3000, 3900, 9000, 21000):
    print("hill ring", dist, px((L.x + d.x * dist, L.y + d.y * dist, 80 if dist < 5000 else 250)))
print("ground at 8m", px((L.x + d.x * 8, L.y + d.y * 8, dr._gz(L.x + d.x * 8, L.y + d.y * 8))))
print("TOTAL", time.time() - t0)
