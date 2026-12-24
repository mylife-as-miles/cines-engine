import os, sys, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
import setkit as sk
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
t0 = time.time()
sk.reset()
import map_table as mod
mod.build(cast=False)
print("build s", round(time.time() - t0, 1))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
import map_table_set as st
for n, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"])
    cam["stage_camera"] = n
    bpy.context.view_layer.update()
    md = mod.frame_metadata(n, sc, (1280, 720))
    print("==", n, "focus", md["focus_m"], "H check px", md["homography_check_px"])
    print("  corners", md["corners"], md["in_frame"])
    print("  pins", {k: (v["paper_px"], v["head_px"]) for k, v in md["pins"].items()})
    print("  span", md["span"])
    # lamp parts and dressing in frame?
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name.startswith(("room_walls", "floor", "table", "page_map", "pinboard", "room_air", "window")):
            continue
        ev = ob.evaluated_get(dg)
        pts = [ev.matrix_world @ Vector(b) for b in ev.bound_box]
        qs = [world_to_camera_view(sc, sc.camera, p) for p in pts]
        ins = [q for q in qs if q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1]
        if ins and not ob.name.startswith(("pin_", "map_string")):
            full = len(ins) == len(qs)
            print(f"  in frame: {ob.name} {'whole' if full else 'PARTLY'} x {min(q.x for q in qs):.2f}..{max(q.x for q in qs):.2f} y {1-max(q.y for q in qs):.2f}..{1-min(q.y for q in qs):.2f}")
print("objects", len(bpy.data.objects), "verts", sum(len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices) for o in bpy.data.objects if o.type == "MESH"))
