for n,o in m.st.LIGHTS.items(): print(n,o.data.type,round(o.data.energy,1),[round(v,2) for v in o.data.color],o.visible_diffuse,o.visible_volume_scatter)
print(m.st.CEILING[-1].name, [ (k.name) for k in bpy.data.materials if 'lens' in k.name][:20])
