import bpy,sys,numpy as np
f=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.data.objects:
    d=o.data
    print(o.type,o.name,o.parent.name if o.parent else None,o.parent_type,o.parent_bone,
      (len(d.vertices),len(d.polygons)) if o.type=='MESH' else '', [m.name for m in o.modifiers][:4], [m.name for m in (d.materials if hasattr(d,'materials') else [])][:6], [a.name for a in d.attributes][:14] if o.type=='MESH' else '')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print([b.name for b in arm.data.bones if any(k in b.name for k in('head','neck','spine_05','FACIAL'))][:40],len(arm.data.bones))
for n in('neck_01','neck_02','head'):
    M=arm.matrix_world@arm.pose.bones[n].matrix; print(n,np.round(np.array(M),3).tolist())
    M=arm.matrix_world@arm.data.bones[n].matrix_local; print(' rest',np.round(np.array(M),3).tolist())
print(np.array(arm.matrix_world).tolist())
