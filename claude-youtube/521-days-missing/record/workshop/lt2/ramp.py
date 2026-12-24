import bpy, numpy as np, sys
n = 4096
lin = 10 ** np.linspace(-5, 2, n)
im = bpy.data.images.new("r", n, 4, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"
a = np.ones((4, n, 4), np.float32); a[..., :3] = lin[None, :, None]; im.pixels.foreach_set(a.ravel())
sc = bpy.context.scene
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
im.save_render(sys.argv[1] + "/ramp.png", scene=sc)
