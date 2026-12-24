S='$WORK'
import sys, os, json
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R]
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import cast_link
who=cast_link.place("teen","sit_floor")
dg=bpy.context.evaluated_depsgraph_get()
for o in who.objects:
    if o.type in("MESH","CURVES"):
        e=o.evaluated_get(dg)
        try:
            me=e.to_mesh() if o.type=="MESH" else None
            if me: P=[o.matrix_world@v.co for v in me.vertices]
            else: P=[o.matrix_world@Vector(p.position) for p in o.data.points][::7]
        except Exception as x: print(o.name,x); continue
        if not P: continue
        lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
        print(f"{o.name:28s} {o.type:6s} n={len(P):7d} lo={[round(v,3) for v in lo]} hi={[round(v,3) for v in hi]}")
    else: print(o.name,o.type)
print("furniture",who.furniture)
for ph in who.phones:
    c,n,s=who.screen_world(); print("phone",ph.name,[round(v,3) for v in c],[round(v,3) for v in n],[round(v,3) for v in s])
arm=bpy.data.objects.get("teen_rig")
if arm:
    for b in ("head","hand_l","hand_r","neck_01","pelvis","spine_03"):
        pb=arm.pose.bones.get(b)
        if pb: print(b,[round(v,3) for v in arm.matrix_world@pb.head],[round(v,3) for v in arm.matrix_world@pb.tail])
import numpy as np
out={}
for o in who.objects:
    if o.type=="MESH" and any(k in o.name for k in("trousers","shoes","hoodie","body","phone","eye","brow")):
        me=o.evaluated_get(dg).to_mesh(); out[o.name]=np.array([tuple(o.matrix_world@v.co) for v in me.vertices],np.float32)[::3 if len(me.vertices)>3000 else 1]
    if o.type=="CURVES": out[o.name]=np.array([tuple(o.matrix_world@Vector(p.position)) for p in o.data.points][::9],np.float32)
np.savez(S+"/bsmt/teen_pts.npz",**out)
