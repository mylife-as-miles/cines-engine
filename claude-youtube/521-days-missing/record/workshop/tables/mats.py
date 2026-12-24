us={}
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and not o.hide_render and o.visible_camera:
        for s in o.material_slots:
            if s.material: us.setdefault(s.material.name,[]).append(o.name)
for k,v in us.items():
    m_=bpy.data.materials[k]; b=[n for n in m_.node_tree.nodes if n.type=='BSDF_PRINCIPLED']; 
    print('MAT',k,len(v),v[:4],[tuple(round(x,3) for x in q.inputs['Base Color'].default_value[:3]) if not q.inputs['Base Color'].is_linked else 'linked' for q in b])
