import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk; sk.reset(); import cast_link
for cid,pose in (("agent_a","seated"),("agent_c","stand")):
    w=cast_link.place(cid,pose)
    o=bpy.data.objects[cid+"_Fitted_body"]
    for s in o.material_slots:
        m=s.material; print("MAT",cid,m.name,"users",m.users)
        for n in m.node_tree.nodes:
            ins=[(i.name, "<-"+i.links[0].from_node.name+"."+i.links[0].from_socket.name if i.links else ([round(v,4) for v in i.default_value] if hasattr(i.default_value,"__len__") and not isinstance(i.default_value,str) else (round(i.default_value,4) if isinstance(i.default_value,float) else i.default_value))) for i in n.inputs if i.links or (n.type=="BSDF_PRINCIPLED" and i.name in ("Roughness","Subsurface Weight","Subsurface Scale","Subsurface Radius","Specular IOR Level","Coat Weight","Sheen Weight","Normal"))]
            print("  NODE",n.type,n.name,getattr(n,"image",None) and (n.image.name,tuple(n.image.size)),getattr(n,"operation",""),ins)
    rig=bpy.data.objects[cid+"_rig"]
    for b in ("neck_01","neck_02","head"):
        pb=rig.pose.bones[b]; print("BONE",cid,b,"head",[round(v,3) for v in rig.matrix_world@pb.head],"tail",[round(v,3) for v in rig.matrix_world@pb.tail],"mode",pb.rotation_mode,"x",[round(v,2) for v in (rig.matrix_world.to_3x3()@pb.matrix.to_3x3()).col[0]],"cons",[c.type for c in pb.constraints])
