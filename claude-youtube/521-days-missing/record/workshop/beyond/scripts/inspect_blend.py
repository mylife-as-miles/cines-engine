import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    mats = [m.name if m else None for m in getattr(o.data, "materials", [])] if o.data else []
    print(o.type, o.name, "parent=", o.parent.name if o.parent else None, o.parent_bone or "", mats[:4], dict(o.items()) if o.keys() else "")
for m in bpy.data.materials:
    print("MAT", m.name, dict(m.items()) if m.keys() else "", [n.type for n in m.node_tree.nodes][:12] if m.use_nodes else "")
