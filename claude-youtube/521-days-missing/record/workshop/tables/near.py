from mathutils import Vector
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type not in ('MESH','CURVE','LIGHT') or o.hide_render: continue
    if o.type=='LIGHT': lo=hi=o.matrix_world.translation
    else:
        P=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
    if hi[1]>5.0 and hi[2]>2.3 and hi[1]<9 and lo[0]>-7 and hi[0]<7: print('NEAR',o.name,[round(v,2) for v in lo],[round(v,2) for v in hi])
