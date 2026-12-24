import os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit")); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import inspection_room as ir
ir.build(cast=True)
ir.apply_camera("wide")
bpy.context.view_layer.update()
for nm in ("OfficerA", "OfficerB"):
    h = bpy.data.objects[nm]
    rig = bpy.data.objects[h["rig"]]
    head = rig.matrix_world @ rig.pose.bones["DEF-spine.006"].head
    print("HEAD", nm, tuple(round(c, 3) for c in head))
    for o in h.children_recursive:
        if "tripo" in o.name or "hair" in o.name:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            print("  ", o.name, "hide_render", o.hide_render, "visible_camera", o.visible_camera, "bbox z", round(min(p.z for p in bb), 3), round(max(p.z for p in bb), 3),
                  "x", round(min(p.x for p in bb), 3), round(max(p.x for p in bb), 3), "y", round(min(p.y for p in bb), 3), round(max(p.y for p in bb), 3),
                  "scale", tuple(round(s, 3) for s in o.matrix_world.to_scale()))
