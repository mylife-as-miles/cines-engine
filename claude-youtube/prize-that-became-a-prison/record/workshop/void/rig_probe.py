import sys, math
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes"); sys.path.insert(0, ROOT + "/scenes/stages")
import bpy
from mathutils import Vector
import setkit as sk, people, rigged
sk.reset()
h = people.dawn_prison()
body = bpy.data.objects[h["body"]]
rig = bpy.data.objects[h["rig"]]
pb = rig.pose.bones
print("LEGPROPS", [(b.name, {k: b[k] for k in b.keys() if isinstance(b[k], (int, float))}) for b in pb if b.name.startswith("thigh_parent")])
print("BONES", [b.name for b in pb if "thigh" in b.name or "shin" in b.name or "foot" in b.name][:40])
def report(tag):
    bpy.context.view_layer.update()
    mw = rig.matrix_world
    for k in ("L", "R"):
        hip = mw @ pb[f"DEF-thigh.{k}"].head
        knee = mw @ pb[f"DEF-shin.{k}"].head
        ank = mw @ pb[f"DEF-foot.{k}"].head
        a = (knee - hip).normalized(); b = (ank - knee).normalized()
        ang = math.degrees(a.angle(b))
        print(f"LEG {tag} {k}: hip {tuple(round(c,3) for c in hip)} knee {tuple(round(c,3) for c in knee)} ankle {tuple(round(c,3) for c in ank)} knee flex {ang:.1f}")
    for n in ("DEF-spine", "DEF-spine.003", "DEF-spine.006"):
        print(f"SPINE {tag} {n} {tuple(round(c,3) for c in mw @ pb[n].head)}")
report("rest")
POSE = {"head": (18, 3), "neck": (4, 0), "chest": (2.5, 0), "l_arm": (6, 7, 9), "r_arm": (7, 6, 9), "fingers": 16}
rigged.pose_figure(h, POSE)
report("posed")
# helpers vs body
gi = {g.name: g.index for g in body.vertex_groups}
for hname in ("helper-tongue", "helper-upper-teeth", "helper-lower-teeth", "helper-l-eye", "helper-genital"):
    n_both = sum(1 for v in body.data.vertices if any(e.group == gi[hname] and e.weight > 0.5 for e in v.groups) and any(e.group == gi["body"] and e.weight > 0.5 for e in v.groups))
    print("HELPER in body group", hname, n_both)
mask = body.modifiers["Hide helpers"]
print("HIDE HELPERS invert", mask.invert_vertex_group, mask.vertex_group, mask.mode, mask.threshold)
for o in h.children_recursive:
    if "eye" in o.name:
        bpy.context.view_layer.update()
        print("EYE", o.name, tuple(round(c, 3) for c in o.matrix_world @ Vector(sum((Vector(v.co) for v in o.data.vertices), Vector()) / len(o.data.vertices))))
lips = gi["lips"]
pts = [body.matrix_world @ v.co for v in body.data.vertices if any(e.group == lips and e.weight > 0.5 for e in v.groups)]
print("LIPS rest centre", tuple(round(c, 3) for c in sum(pts, Vector()) / len(pts)), len(pts))
print("HANDS groups", [g.name for g in body.vertex_groups if "hand" in g.name or "palm" in g.name][:10])
