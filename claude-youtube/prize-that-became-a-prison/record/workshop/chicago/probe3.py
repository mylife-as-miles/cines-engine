import sys, os, time
R = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, R); sys.path.insert(0, R + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
cast = "--cast" in sys.argv
sk.reset()
t0 = time.time()
import chicago_night as mod
mod.build(cast=cast)
print("PROBE build", round(time.time() - t0, 1), "s")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
def bb(name):
    o = bpy.data.objects[name]
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts
pts = {
 "lamp_shade_top": Vector((-2.79, -0.36, 1.435)), "lamp_shade_bot": Vector((-2.79, -0.36, 1.18)),
 "console_front_near": Vector((-2.6, -1.45, 0.78)), "console_front_far": Vector((-2.6, -0.05, 0.78)),
 "door_near_top": Vector((-3.0, 0.49, 2.13)), "door_far_bottom": Vector((-3.0, 1.41, 0.0)),
 "case_top": Vector((-2.42, 1.12, 0.66)), "case_bottom": Vector((-2.42, 1.12, 0.0)), "case_handle": Vector((-2.42, 1.12, 1.0)),
 "corner_floor": Vector((-2.97, 2.45, 0.0)), "corner_top": Vector((-2.97, 2.45, 2.62)),
 "dawn_feet": Vector((0.51, 1.98, 0.0)), "dawn_head": Vector((0.51, 1.98, 1.68)),
 "chair": Vector((1.95, 1.05, 0.8)), "column_left": Vector((2.6, 1.95, 1.4)), "print": Vector((-3.0, -0.83, 1.66)),
 "ctable": Vector((-0.25, 0.45, 0.4)), "downtown": Vector((-420, 1350, 0)),
}
if cast:
    h = mod._STATE["dawn"]
    dg = bpy.context.evaluated_depsgraph_get()
    allp = []
    for o in [h] + list(h.children_recursive):
        if o.type == "MESH":
            ev = o.evaluated_get(dg); me = ev.to_mesh(); allp += [o.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
    lo = Vector([min(p[i] for p in allp) for i in range(3)]); hi = Vector([max(p[i] for p in allp) for i in range(3)])
    print("PROBE dawn bbox", [round(v,3) for v in lo], [round(v,3) for v in hi])
    pts["dawn_head"] = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, hi.z)); pts["dawn_feet"] = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))
    print("PROBE mug", [round(v, 3) for v in bpy.data.objects["mug"].location])
for n, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    print("PROBE cam", n)
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, p)
        inside = 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0
        print(f"   {k:20s} x {v.x:5.2f} y {v.y:5.2f} {'IN' if inside else '--'}")
