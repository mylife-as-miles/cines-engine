import bpy, math
from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 320, 136
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_specular_highlight = False
sh.show_shadows = False
cols = [(1,1,1,1),(0.5,0.5,0.5,1),(0.2,0.2,0.2,1),(0.9,0.45,0.2,1)]
for i,c in enumerate(cols):
    bpy.ops.mesh.primitive_plane_add(size=1.8, location=(i*2-3, 0, 0)); bpy.context.object.color = c
    bpy.ops.mesh.primitive_plane_add(size=1.8, location=(i*2-3, 0, 2.2), rotation=(math.radians(90),0,0)); bpy.context.object.color = c
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 35; cam.location = (0, -7, 6); cam.rotation_euler = (math.radians(50), 0, 0)
for name, ex in (('e0', 0.0), ('e15', 1.5)):
    sc.view_settings.exposure = ex
    sc.render.filepath = f'/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/pv_test/c_{name}.png'
    bpy.ops.render.render(write_still=True)
    im = Image.open(sc.render.filepath).convert('RGB')
    print(name, [im.getpixel((x, 100)) for x in (40, 120, 200, 280)], [im.getpixel((x, 40)) for x in (40, 120, 200, 280)])
print([l for l in dir(sh) if 'studio' in l or 'light' in l])
