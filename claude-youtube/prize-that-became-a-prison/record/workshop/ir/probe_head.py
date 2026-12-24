import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import inspection_room as ir, rigged
d = ir.dawn()
ir.place(d, (-0.05, -0.8, 0), ir.facing(ir.DAWN, ir.OFFICER_A))
rig = rigged.rig_of(d)
for pose in ({}, {"head": (20, 0)}, {"head": (-20, 0)}, {"head": (0, 30)}, {"chest": (6, 0), "head": (20, 0)}):
    ir.apply_pose(d, dict(pose))
    hb = rig.pose.bones["head"]
    e = ir.eye_centre(d); f = ir.head_forward(d)
    print(pose, "eyes", tuple(round(c, 3) for c in e), "fwd", tuple(round(c, 2) for c in f),
          "head bone head", tuple(round(c, 3) for c in rig.matrix_world @ hb.head), "tail", tuple(round(c, 3) for c in rig.matrix_world @ hb.tail))
for o in bpy.data.objects:
    if "eye" in o.name: print(o.name, o.parent.name if o.parent else None, o.parent_type, o.parent_bone, tuple(round(c,3) for c in o.matrix_world.translation))
rigged.pose_figure(d, {"fingers": 30})
print("ground", ir.ground(d), "holder z", d.location.z)
dg = bpy.context.evaluated_depsgraph_get()
for o in [d] + list(d.children_recursive):
    if o.type != "MESH": continue
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    zs = [(o.matrix_world @ v.co).z for v in me.vertices]
    print("  ", o.name, round(min(zs), 3), round(max(zs), 3), len(zs))
    ev.to_mesh_clear()
