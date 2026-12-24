import sys, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
import evidence_table as et
sk.reset()
et.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
def bb(obs):
    pts = []
    for o in obs:
        if o.type not in ("MESH", "CURVE"):
            continue
        ev = o.evaluated_get(dg)
        pts += [world_to_camera_view(sc, sc.camera, ev.matrix_world @ Vector(c)) for c in ev.bound_box]
    return (round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3), round(1 - max(p.y for p in pts), 3), round(1 - min(p.y for p in pts), 3)) if pts else None
c = et.CAMERAS["overhead"]
for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
    bpy.data.objects.remove(o)
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c.get("focus"), fstop=c.get("fstop", 4.0))
cam["stage_camera"] = "overhead"
et.apply_camera("overhead")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
groups = {}
for o in et.G["layout"] + et.G.get("record", []) + et.G.get("pen", []):
    if o.hide_render or o.type not in ("MESH", "CURVE"):
        continue
    root = o
    while root.parent:
        root = root.parent
    key = root.name.split("_")[0] if root.name.startswith(("folder", "stack", "mug", "binder")) else root.name
    groups.setdefault(key, []).append(o)
for k, obs in groups.items():
    print("%-12s x0 x1 y0 y1" % k, bb(obs))
print("lamp", bb([o for o in et._STATE["lamp_meshes"] if not o.hide_render]))
def zr(o):
    ev = o.evaluated_get(dg)
    if o.type != "MESH":
        return None
    zs = [(ev.matrix_world @ v.co).z - et.TOP for v in ev.data.vertices]
    return "%.4f %.4f" % (min(zs), max(zs))
for o in bpy.data.objects:
    if o.name.startswith(("page_c", "folder", "mug", "page_b")) and o.type == "MESH":
        print("Z", o.name, zr(o))
print("fill receivers", sorted(o.name for o in et._STATE.get("dressing_recv", [])) if et._STATE.get("dressing_recv") else "")
