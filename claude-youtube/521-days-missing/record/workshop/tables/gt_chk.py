import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
for n in ('two','shadow','top','pair'):
    c=m.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    cam=sk.camera(c['loc'],c['aim'],lens=c.get('lens',35),focus=c.get('focus'),fstop=c.get('fstop',4.0)); cam['stage_camera']=n
    m.apply_camera(n); bpy.context.view_layer.update()
    print(n,'exposure',c.get('exposure',m.EXPOSURE),[(l.name,round(l.data.energy,2),round(l.data.spot_blend,2) if l.data.type=='SPOT' else '',l.hide_render,l.visible_glossy,l.visible_diffuse) for l in (*m.S['lamp_spots'],m.S['night'],m.S['edge'])])
    print('   shown',sorted(g for g,o in m.G.items() if not o[0].hide_render))
    w=bpy.data.objects['room_wall']
    if n=='two':
        sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=960,540
        print('   wall in frame',[tuple(round(v,2) for v in w2c(sc,cam,w.matrix_world@v.co)) for v in w.data.vertices])
        print('   normal',w.data.polygons[0].normal, 'wash lights',[(o.name,tuple(round(v,2) for v in o.location)) for o in bpy.data.objects if o.name.startswith('room_wash')])
        print('   positions',{k['object']:k['base_center_px'] for k in m.frame_metadata('two',sc,(1920,1080))['pawns']} if False else '')
