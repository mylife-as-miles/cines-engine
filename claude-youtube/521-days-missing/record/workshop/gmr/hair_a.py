import sys, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[R, R+"/..", R+"/../../../noir-kit"]
import bpy, setkit as sk
from mathutils import Vector
sk.reset()
import gamer_room as g, gamer_room_set as st
g.build(cast=True)
sc=bpy.context.scene
for key in ("stand","call"):
    for o in g._CAST[key]["objects"]:
        if "hair" in o.name.lower() or "cap" in o.name.lower():
            m=o.material_slots[0].material if o.material_slots else None
            P=[o.matrix_world@Vector(c) for c in o.bound_box]
            lo=[round(min(p[k] for p in P),3) for k in range(3)]; hi=[round(max(p[k] for p in P),3) for k in range(3)]
            print("HAIR",key,o.name,o.type,"bbox",lo,hi,"mat",m.name if m else None, "curves",len(o.data.curves) if o.type=="CURVES" else None)
            if m:
                for n in m.node_tree.nodes:
                    print("   ",n.bl_idname,n.name,{i.name:(tuple(round(v,3) for v in i.default_value) if hasattr(i.default_value,"__len__") and not isinstance(i.default_value,str) else round(i.default_value,3) if isinstance(i.default_value,float) else i.default_value) for i in n.inputs if hasattr(i,"default_value") and not i.is_linked} if "Bsdf" in n.bl_idname or "RGB" in n.bl_idname or "Value" in n.bl_idname else "", [round(v,3) for v in n.outputs[0].default_value] if n.bl_idname=="ShaderNodeRGB" else "")
for cam in ("parent","parent_call"):
    c=g.CAMERAS[cam]; co=sk.camera(c["loc"],c["aim"],c["lens"],focus=c["focus"],fstop=c["fstop"]); co["stage_camera"]=cam
    g.apply_camera(cam)
    print("LIGHTS ON",cam,{n:round(o.data.energy,3) for n,o in st.LIGHTS.items() if not o.hide_render})
    for n in ("h_hair","k_hair","h_hand","k_open"):
        o=st.LIGHTS[n]
        if not o.hide_render: print("   ",n,"at",[round(v,3) for v in o.location],"receivers",[x.name for x in o.light_linking.receiver_collection.objects][:12] if o.light_linking.receiver_collection else None)
