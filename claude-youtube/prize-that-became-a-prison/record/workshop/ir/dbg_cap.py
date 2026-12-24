import os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit")); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
import setkit as sk, cast as castkit, props
sk.reset()
import inspection_room as ir
a = ir.officer("OfficerA", 179, 0.4)
b = ir.officer("OfficerB", 176, 0.5)
for h in (a, b):
    print("HOLDER", h.name, h.location[:])
for o in bpy.data.objects:
    if o.type == "MESH" and ("cap" in o.name.lower() or "tripo" in o.name.lower() or "Officer" in o.name):
        print("OBJ", o.name, "parent", o.parent.name if o.parent else None, o.parent_type, o.parent_bone, "loc", tuple(round(c, 3) for c in o.matrix_world.translation),
              "verts", len(o.data.vertices), "hide", o.hide_render, "mats", [m.name for m in o.data.materials])
