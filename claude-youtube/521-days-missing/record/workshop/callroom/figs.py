import sys, time
R="/home/user/cines-engine/claude-youtube/"
sys.path[:0]=[R+"noir-kit",R+"521-days-missing/scenes"]
import bpy
from mathutils import Vector
import setkit as sk, cast_link
sk.reset()
for cid,p,x in (("agent_a","seated",0),("agent_b","stand",3),("agent_c","stand",6)):
    t=time.time()
    w=cast_link.place(cid,p,loc=(x,0,0),furniture=True)
    print("==",cid,round(time.time()-t,1),"s objects",len(w.objects), "front", w.front())
    for k,v in w.furniture.items(): print("  F",k,v,[round(b-a,3) for a,b in zip(*v)])
    dg=bpy.context.evaluated_depsgraph_get()
    for o in w.objects:
        if o.type in("MESH","CURVES"):
            n=len(o.data.vertices) if o.type=="MESH" else len(o.data.points)
            ev=o.evaluated_get(dg)
            P=[ev.matrix_world@Vector(c) for c in ev.bound_box]
            lo=[round(min(q[i] for q in P),3) for i in range(3)];hi=[round(max(q[i] for q in P),3) for i in range(3)]
            print("  O",o.name,o.type,n,lo,hi,[m.type for m in o.modifiers],o.hide_render,[m.name if m else None for m in o.data.materials][:4])
        else: print("  O",o.name,o.type,o.hide_render)
    arm=bpy.data.objects.get(cid+"_rig")
    for b in ("pelvis","spine_04","head","hand_l","hand_r","lowerarm_l","lowerarm_r","foot_l","foot_r","calf_l","calf_r","middle_03_l","middle_03_r","upperarm_l","upperarm_r"):
        if b in arm.pose.bones:
            q=arm.matrix_world@arm.pose.bones[b].head; print("  B",b,[round(v,3) for v in q])
