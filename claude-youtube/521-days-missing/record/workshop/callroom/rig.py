import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk; sk.reset(); import cast_link
for cid,pose in (("agent_a","seated"),("agent_b","stand"),("agent_c","stand")):
    w=cast_link.place(cid,pose)
    for o in w.objects:
        print("OBJ",cid,o.name,o.type,"parent",o.parent and o.parent.name,o.parent_type,o.parent_bone,"mods",[(m.type,getattr(m,"object",None) and m.object.name) for m in o.modifiers],"verts",len(o.data.vertices) if o.type=="MESH" else "","vg",len(o.vertex_groups) if o.type=="MESH" else "","hide",o.hide_render,"mats",[s.material and s.material.name for s in o.material_slots][:8])
    arm=bpy.data.objects.get(cid+"_rig")
    if arm: print("BONES",cid,[b.name for b in arm.data.bones if any(k in b.name.lower() for k in ("head","neck","eye","jaw","spine","facial"))][:40])
