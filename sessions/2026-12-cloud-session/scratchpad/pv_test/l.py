import bpy, math
from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 480, 204
sc.render.film_transparent = True
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_shadows = True; sh.shadow_intensity = 0.7; sh.studiolight_intensity = 1.45
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.5)); g = bpy.context.object; g.scale = (400, 400, 1); g.color = (0.7, 0.65, 0.55, 1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 3)); p = bpy.context.object; p.scale = (0.6, 0.6, 6); p.color = (0.2, 0.2, 0.2, 1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(6, 0, 0.5)); q = bpy.context.object; q.color = (0.8, 0.2, 0.2, 1)   # red marks +X
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 6, 0.5)); q = bpy.context.object; q.color = (0.2, 0.7, 0.3, 1)   # green marks +Y
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 24
import mathutils
for cname, pos, tgt in (('north', (0, -30, 8), (0, 0, 2)), ('down', (0, 0, 45), (0, 0.01, 0)), ('south', (0, 30, 8), (0, 0, 2))):
    cam.location = pos
    cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    for lname, ld in (('px', (0.5, 0.7, 0.0)), ('py', (0.0, 0.7, 0.5)), ('pz', (0.4, 0.75, 0.4))):
        sc.display.light_direction = ld
        sc.render.filepath = f'/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/pv_test/l_{cname}_{lname}.png'
        bpy.ops.render.render(write_still=True)
print('wsl', sh.use_world_space_lighting)
