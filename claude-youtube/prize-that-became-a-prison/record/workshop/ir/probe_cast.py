import sys, os, math, time
P="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P)
import bpy
from mathutils import Vector, Matrix
import setkit as sk, people, rigged
sk.reset()
t=time.time()
d = people.dawn()
a = people.officer("OfficerA", 0)
print("build", time.time()-t)
for h in (d, a):
    rig = rigged.rig_of(h); body = bpy.data.objects[h["body"]]
    print("==", h.name, "body mw", [round(v,3) for v in body.matrix_world.to_scale()], "rig scale", rig.scale[:], "ks", h["ks"])
    print(" children", sorted(o.name for o in h.children_recursive if o.type=="MESH"))
    pb = rig.pose.bones
    for b in ("upper_arm_fk.L","forearm_fk.L","hand_fk.L","upper_arm_fk.R","forearm_fk.R","hand_fk.R","head","neck","chest","DEF-spine.006","f_index.01_master.L","f_index.01.L"):
        if b in pb:
            p=pb[b]; print(f"  {b:20s} head {tuple(round(c,3) for c in rig.matrix_world @ p.head)} tail {tuple(round(c,3) for c in rig.matrix_world @ p.tail)} len {p.length*rig.scale[0]:.3f}")
    hb = pb["head"]; m=hb.matrix.to_3x3()
    print("  head local axes x,y,z in arm space", [tuple(round(c,2) for c in m.col[i]) for i in range(3)])
    for o in h.children_recursive:
        if o.type=="MESH" and ("suit" in o.name or "elegant" in o.name):
            print("  garment", o.name, [ (md.name, md.type) for md in o.modifiers], [s.material.name for s in o.material_slots if s.material])
            m0=o.material_slots[0].material
            print("   nodes", [(n.type, n.name) for n in m0.node_tree.nodes])
    for o in bpy.data.objects:
        if o.name.startswith(h["body"]) or o.name.startswith(h.name):
            if "bun" in o.name or "eye" in o.name:
                bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
                print("  ", o.name, "parent", o.parent.name if o.parent else None, o.parent_bone, "bbox z", round(min(p.z for p in bb),3), round(max(p.z for p in bb),3), "y", round(min(p.y for p in bb),3), round(max(p.y for p in bb),3))
    print("  body mods", [(md.name, md.type) for md in body.modifiers])
