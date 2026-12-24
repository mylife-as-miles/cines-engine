import bpy, time, sys
bpy.ops.wm.open_mainfile(filepath="out/ab_hk/blend/AB_HK.blend", load_ui=False)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
print("engines", [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
sc.render.resolution_x, sc.render.resolution_y = 320, 180
sc.eevee.taa_render_samples = 4
sc.frame_set(58)
sc.render.filepath = sys.argv[-1]
t = time.time()
bpy.ops.render.render(write_still=True)
print("EEVEE T", time.time() - t)
import gpu
print("GPU", gpu.platform.vendor_get(), gpu.platform.renderer_get(), gpu.platform.version_get(), gpu.platform.backend_type_get())
