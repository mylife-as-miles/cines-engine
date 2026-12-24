import sys, bpy, collections
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("BONES", len(arm.data.bones))
print(" ".join(b.name for b in arm.data.bones))
body=bpy.data.objects['Fitted body']
dom=collections.Counter()
names={g.index:g.name for g in body.vertex_groups}
for v in body.data.vertices:
    if v.groups:
        g=max(v.groups,key=lambda g:g.weight); dom[names[g.group]]+=1
print("BODY_GROUPS", len(body.vertex_groups), "dominant:", dom.most_common(80))
print("UV", [u.name for u in body.data.uv_layers], "attrs", [a.name for a in body.data.attributes])
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, o.parent.name if o.parent else None, o.parent_type, o.parent_bone, [m.type for m in o.modifiers])
