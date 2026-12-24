import sys
R = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, R); sys.path.insert(0, R + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import chicago_night as mod
mod.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
cam_name = sys.argv[sys.argv.index("--") + 1]
c = mod.CAMERAS[cam_name]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
bpy.context.view_layer.update()
fr = cam.data.view_frame(scene=sc)  # tr, br, bl, tl in camera space
tr, br, bl, tl = fr
dg = bpy.context.evaluated_depsgraph_get()
for (u, v) in [(0.85, 0.5), (0.75, 0.3), (0.95, 0.8), (0.7, 0.9), (0.45, 0.45), (0.3, 0.6)] + [tuple(map(float, s.split(","))) for s in sys.argv[sys.argv.index("--") + 2:]]:
    p = bl + (br - bl) * u + (tl - bl) * v
    d = (cam.matrix_world.to_3x3() @ p).normalized()
    o = cam.matrix_world.translation.copy()
    hits = []
    for _ in range(6):
        hit, loc, nor, idx, ob, _m = sc.ray_cast(dg, o + d * 1e-3, d)
        if not hit: hits.append("miss"); break
        hits.append(f"{ob.name}@{(loc - cam.matrix_world.translation).length:.2f}")
        if not ob.name.startswith("glass"): break
        o = loc
    print(f"RAY {u:.2f},{v:.2f}: " + " -> ".join(hits))
