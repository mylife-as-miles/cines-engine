import bpy, numpy as np, time, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 1280, 544
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'
sh.show_shadows = True; sh.shadow_intensity = 0.6
sh.show_cavity = True
print('studio', sh.studio_light, 'aa', sc.display.render_aa)
sc.display.render_aa = 'FXAA'
sc.display.light_direction = (-0.6, -0.3, 0.74)
def crowd(name, centres, size, col):
    n = len(centres); sx, sy, sz = size
    c = np.array([[-sx,-sy,0],[sx,-sy,0],[sx,sy,0],[-sx,sy,0],[-sx,-sy,sz],[sx,-sy,sz],[sx,sy,sz],[-sx,sy,sz]], dtype=np.float32) * np.array([0.5,0.5,1], dtype=np.float32)
    co = (centres[:, None, :] + c[None]).reshape(-1, 3)
    f = np.array([[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    idx = (np.arange(n)[:, None, None] * 8 + f[None]).reshape(-1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n*8); me.loops.add(len(idx)); me.polygons.add(n*5)
    me.vertices.foreach_set('co', co.ravel()); me.loops.foreach_set('vertex_index', idx)
    me.polygons.foreach_set('loop_start', np.arange(0, len(idx), 4))
    try: me.polygons.foreach_set('loop_total', np.full(n*5, 4))
    except Exception as e: print('loop_total', e)
    me.update(calc_edges=True); me.validate()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = col
    return ob, c
rng = np.random.default_rng(1)
g = np.stack(np.meshgrid(np.arange(160), np.arange(150)), -1).reshape(-1, 2).astype(np.float32) * 1.1
cen = np.concatenate([g - 90, np.zeros((len(g), 1), np.float32)], 1)
ob, c = crowd('army', cen, (0.5, 0.35, 1.8), (0.05, 0.05, 0.05, 1))
bpy.ops.mesh.primitive_plane_add(size=4000); bpy.context.object.color = (0.25, 0.3, 0.33, 1)
bpy.ops.mesh.primitive_uv_sphere_add(radius=12, location=(0, 0, 8)); bpy.context.object.color = (0.95, 0.7, 0.45, 0.5)
bpy.ops.mesh.primitive_cube_add(size=20, location=(40, 30, 10)); bpy.context.object.color = (0.7, 0.65, 0.54, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.lens = 40; cam.data.clip_start = 0.1; cam.data.clip_end = 40000
cam.location = (0, -120, 80); cam.rotation_euler = (math.radians(55), 0, 0)
for i in range(4):
    t0 = time.time()
    cen2 = cen + np.array([i*2.0, 0, 0], np.float32)
    ob.data.vertices.foreach_set('co', (cen2[:, None, :] + c[None]).reshape(-1)); ob.data.update()
    sc.render.filepath = f'/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/pv_test/t{i}.png'
    bpy.ops.render.render(write_still=True)
    print('frame', i, round(time.time()-t0, 2), 's', len(cen), 'soldiers')
sh.show_shadows = False
t0 = time.time(); sc.render.filepath = sc.render.filepath.replace('t3', 'tns'); bpy.ops.render.render(write_still=True); print('no shadows', round(time.time()-t0, 2))
