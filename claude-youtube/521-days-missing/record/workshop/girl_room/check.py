"""Build girl_room without rendering; print framing per camera, rest gaps and overlaps."""
import os, sys, time
STAGES = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, os.path.dirname(STAGES))
sys.path.insert(0, STAGES)
import bpy
import setkit as sk
from mathutils.bvhtree import BVHTree
t0 = time.time()
sk.reset()
import girl_room as g
g.build(cast=False)
print("BUILD", round(time.time() - t0, 1), "s", flush=True)
for n, c in g.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    cam["stage_camera"] = n
    g.apply_camera(n)
    g.report_camera(n, (1280, 720))
dg = bpy.context.evaluated_depsgraph_get()
def bvh(name):
    o = bpy.data.objects[name]
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    ev.to_mesh_clear()
    return t
pairs = [("pack_body", "chair_seat"), ("pack_body", "chair_leg1"), ("pack_body", "chair_leg3"), ("pack_body", "jacket"),
         ("pack_pocket", "jacket"), ("jacket", "chair_toprail"), ("pillow0", "pillow1"), ("pillow0", "headboard_ch3"),
         ("throw", "comforter"), ("cable", "lamp_base"), ("cable", "book_a_board_b"), ("lamp_shade", "lamp_arm_hi1"),
         ("pack_body", "bed_frame"), ("pack_body", "rug"), ("comforter", "headboard_ch5"), ("pillow1", "win_stool"),
         ("bottle", "lamp_base")]
for a, b in pairs:
    if a in bpy.data.objects and b in bpy.data.objects:
        print("OVERLAP", a, b, len(bvh(a).overlap(bvh(b))))
for name in ("comforter", "throw", "jacket"):
    o = bpy.data.objects[name]
    zs = [(o.matrix_world @ v.co) for v in o.data.vertices]
    print("CLOTH", name, "verts", len(zs), "x", round(min(p.x for p in zs), 3), round(max(p.x for p in zs), 3),
          "y", round(min(p.y for p in zs), 3), round(max(p.y for p in zs), 3), "z", round(min(p.z for p in zs), 3), round(max(p.z for p in zs), 3))
print("TOTAL", round(time.time() - t0, 1), "s")
