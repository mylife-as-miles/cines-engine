import sys, os, math, time
ROOT = "/home/user/cines-engine/claude-youtube"
sys.path.insert(0, ROOT + "/noir-kit")
sys.path.insert(0, ROOT + "/prize-that-became-a-prison/scenes/stages")
sys.path.insert(0, ROOT + "/prize-that-became-a-prison/scenes")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
t0 = time.time()
import checkin_hall as ch
ch.build(cast=True)
print("BUILD", round(time.time() - t0, 1), "s")
d = bpy.data.objects["Dawn"]; a = bpy.data.objects["Agent"]
dg = bpy.context.evaluated_depsgraph_get()
def minz(names):
    out = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and any(o.name.startswith(n) for n in names):
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            if len(me.vertices):
                out[o.name] = round(min((ev.matrix_world @ v.co).z for v in me.vertices), 4)
            ev.to_mesh_clear()
    return out
print("MINZ", minz(["Dawn_", "Agent_"]))
right = Vector((0.978, 0.208, 0))
hv = ch._hand_verts(d, "L")
th = sum(hv["thumb"], Vector()) / len(hv["thumb"]); pc = sum(hv["palm"], Vector()) / len(hv["palm"])
print("THUMB side (+ = medial, palm down):", round((th - pc).dot(right), 3))
zs = [p.z for p in hv["palm"] + hv["fingers"]]
print("HAND z range", round(min(zs), 4), round(max(zs), 4), "ledge top", ch.LEDGE + 0.035, "palm y range", round(min(p.y for p in hv["palm"]), 3), round(max(p.y for p in hv["palm"]), 3))
hr = ch._hand_verts(d, "R")
disp = bpy.data.objects["scale_display"].matrix_world.translation
print("R hand to display min dist", round(min((p - disp).length for p in hr["palm"] + hr["fingers"]), 3), "R hand centre", tuple(round(c, 3) for c in sum(hr["palm"], Vector()) / len(hr["palm"])))
print("EYES dawn", tuple(round(c, 3) for c in ch.eye_centre(d)), "agent", tuple(round(c, 3) for c in ch.eye_centre(a)))
print("FACE dawn", tuple(round(c, 3) for c in ch.face_dir(d)), "agent", tuple(round(c, 3) for c in ch.face_dir(a)))
