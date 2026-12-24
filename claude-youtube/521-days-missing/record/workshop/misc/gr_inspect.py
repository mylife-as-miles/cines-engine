import sys, os
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes')
import bpy
from mathutils import Vector
import cast_link
for pose in ("call_hold","stand"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w=cast_link.place("parent",pose)
    print("=====",pose,"furniture",w.furniture)
    for o in w.objects:
        if o.type in("MESH","CURVES"):
            P=[o.matrix_world@Vector(c) for c in o.bound_box]
            lo=[round(min(p[i] for p in P),3) for i in range(3)];hi=[round(max(p[i] for p in P),3) for i in range(3)]
            print(o.name,o.type,lo,hi,[m.name for m in o.data.materials][:4], len(o.data.vertices) if o.type=="MESH" else len(o.data.curves))
    if w.phones: print("screen",w.screen_world())
    arm=bpy.data.objects["parent_rig"]
    for b in ("head","hand_l","hand_r","lowerarm_l","lowerarm_r","pelvis","spine_04","foot_l","foot_r"):
        p=arm.matrix_world@arm.pose.bones[b].head; print(b,[round(v,3) for v in p])
    print("libs",len(bpy.data.materials))
    for i in bpy.data.images: print("img",i.name,i.size[:],i.packed_file is not None)
