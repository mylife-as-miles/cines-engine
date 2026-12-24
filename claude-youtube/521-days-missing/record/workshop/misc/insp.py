import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    print(o.type,o.name,o.parent.name if o.parent else None, len(o.data.vertices) if o.type=='MESH' else '', [m.type for m in o.modifiers], tuple(round(x,3) for x in o.dimensions))
