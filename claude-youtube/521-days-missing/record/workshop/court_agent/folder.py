"""Project the defence folder at candidate spots into the table and wide cameras."""
import os, sys
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit")); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import courtroom as mod
mod.build()
st = mod.st
sc = bpy.context.scene
W, H = 1280, 720
sc.render.resolution_x, sc.render.resolution_y = W, H
h = bpy.data.objects["def_folder_" + [o.name for o in bpy.data.objects if o.name.startswith("file-folders")][0]] if False else None
hold = [o for o in bpy.data.objects if o.name.startswith("def_folder") and o.parent is None][0]
import math
def proj(cam):
    bpy.context.view_layer.update()
    pts = []
    for c in hold.children_recursive:
        if c.type == "MESH":
            pts += [c.matrix_world @ Vector(v) for v in c.bound_box]
    pr = [world_to_camera_view(sc, cam, p) for p in pts]
    xs = [p.x * W for p in pr]; ys = [(1 - p.y) * H for p in pr]
    return f"x {min(xs):6.0f}..{max(xs):6.0f} y {min(ys):5.0f}..{max(ys):5.0f}"
for cname in ("table", "wide"):
    c = mod.CAMERAS[cname]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c.get("focus"), fstop=c.get("fstop", 4))
    for x, y, t in [(-2.55, 0.05, 92), (-2.75, 0.1, 92), (-2.95, 0.1, 90), (-2.2, 0.2, 98), (-2.05, 0.22, 100)]:
        hold.location = (x, y, st.TABLE_Z); hold.rotation_euler[2] = math.radians(t)
        print(cname, (x, y, t), proj(cam), flush=True)
