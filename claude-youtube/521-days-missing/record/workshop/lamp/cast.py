import os, sys
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (ST + "/stages", ST, ST + "/../../noir-kit"): sys.path.insert(0, p)
import bpy, setkit as sk; from mathutils import Vector
sys.argv = ["shoot.py", "--", "lantern", "window", "/tmp/x.png"]; sk.reset(); import lantern as L; L.build()
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); w = bpy.data.objects["window_wall"]; m = w.data
print("wall faces", len(m.polygons), "bounds", [tuple(round(c, 2) for c in b) for b in (w.bound_box[0], w.bound_box[6])], "mats", [x.name for x in m.materials]); print("first quads", [[tuple(round(c, 2) for c in m.vertices[i].co) for i in p.vertices] for p in list(m.polygons)[13:16]])
c = Vector((0, -7.6, 1.62))
for x, z in ((0, 3.9), (4.2, 2.0), (-4.2, 2.0), (3.0, 3.8), (0, 2.0), (4.3, 0.9)):
    d = (Vector((x, 1.5, z)) - c).normalized(); h = sc.ray_cast(dg, c, d); print((x, z), h[0], h[4].name if h[0] else None, [round(v, 2) for v in h[1]])
