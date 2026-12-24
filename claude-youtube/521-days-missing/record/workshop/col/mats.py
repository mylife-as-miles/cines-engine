import bpy,sys
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f)
    print('==',f.split('/')[-1])
    for m in bpy.data.materials:
        if not m.node_tree: continue
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b: print('  ',m.name,'no principled'); continue
        i=b.inputs['Base Color']
        print('  ',m.name,'|', i.links[0].from_node.bl_idname+':'+i.links[0].from_node.name if i.links else tuple(round(x,3) for x in i.default_value[:3]), '| rough', b.inputs['Roughness'].is_linked, 'sss', round(b.inputs['Subsurface Weight'].default_value,2), 'users',m.users)
    print('   images',[ (im.name,tuple(im.size)) for im in bpy.data.images][:14])
