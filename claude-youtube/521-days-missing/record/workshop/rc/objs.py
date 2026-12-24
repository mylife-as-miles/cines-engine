import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    print("OBJ",o.name,o.type,"parent",o.parent.name if o.parent else None,[m.type for m in o.modifiers],"prop",o.get("cast_prop"),len(getattr(o.data,'materials',[]) or []),"hide",o.hide_render)
print("COL",[c.name for c in bpy.data.collections]); print("NG",[n.name for n in bpy.data.node_groups]); print("IMG",[(i.name,tuple(i.size)) for i in bpy.data.images])
