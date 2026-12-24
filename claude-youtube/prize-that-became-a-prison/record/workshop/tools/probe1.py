import sys, os, math
ROOT = "/home/user/cines-engine/claude-youtube"
sys.path.insert(0, ROOT + "/noir-kit")
import bpy
from mathutils import Vector, Matrix
import setkit as sk
sk.reset()
import cast as castkit, rigged
h = castkit.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
rig = rigged.rig_of(h)
body = bpy.data.objects[h["body"]]
print("rig obj rot", tuple(rig.rotation_euler), "scale", tuple(rig.scale), "holder scale", tuple(h.scale), "ks", h.get("ks"))
names = [b.name for b in rig.pose.bones]
print([n for n in names if any(k in n for k in ("hand", "forearm", "upper_arm", "head", "neck", "f_index", "thumb", "palm"))][:80])
rigged.pose_figure(h, {})
bpy.context.view_layer.update()
mw = rig.matrix_world
for bn in ("head", "hand_fk.L", "forearm_fk.L", "upper_arm_fk.L", "f_index.01_master.L"):
    if bn in rig.pose.bones:
        pb = rig.pose.bones[bn]
        M = mw @ pb.matrix
        print(bn, "head", tuple(round(c, 3) for c in (mw @ pb.head)), "tail", tuple(round(c, 3) for c in (mw @ pb.tail)),
              "X", tuple(round(c, 2) for c in M.to_3x3().normalized().col[0]), "Y", tuple(round(c, 2) for c in M.to_3x3().normalized().col[1]), "Z", tuple(round(c, 2) for c in M.to_3x3().normalized().col[2]))
print("groups with hand", [g.name for g in body.vertex_groups if "hand" in g.name or "palm" in g.name or g.name.startswith("DEF-f_") or "thumb" in g.name][:40])
print("modifiers", [(m.name, m.type) for m in body.modifiers])
