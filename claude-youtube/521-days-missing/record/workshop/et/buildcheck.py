import sys, os, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
import evidence_table as et
t0 = time.time()
sk.reset()
et.build(cast=False)
print("BUILD", round(time.time() - t0, 1), "s")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
def bbox_frame(obs):
    pts = []
    for o in obs:
        if o.type not in ("MESH", "CURVE"):
            continue
        ev = o.evaluated_get(dg)
        pts += [world_to_camera_view(sc, sc.camera, ev.matrix_world @ Vector(c)) for c in ev.bound_box]
    if not pts:
        return None
    return (round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3), round(1 - max(p.y for p in pts), 3), round(1 - min(p.y for p in pts), 3))
for n, c in et.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=c.get("focus"), fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    et.apply_camera(n)
    bpy.context.view_layer.update()
    print("CAM", n)
    for g, obs in et.G.items():
        vis = [o for o in obs if not o.hide_render]
        if vis:
            print("   ", g, "x0 x1 y0 y1", bbox_frame(vis))
    print("    lamp", bbox_frame([o for o in et._STATE["lamp_meshes"] if not o.hide_render]))
for nm in ("page_main", "stack_p_3", "binder", "pencil", "mug"):
    o = bpy.data.objects[nm]
    ev = o.evaluated_get(dg)
    zs = [(ev.matrix_world @ v.co).z for v in ev.data.vertices] if o.type == "MESH" else []
    if zs:
        print("Z", nm, "min %.5f max %.5f" % (min(zs) - et.TOP, max(zs) - et.TOP))
