import bpy, sys
veils = [0.0, 0.03, 0.06, 0.1, 0.15, 0.22, 0.3]
strengths = [1.0, 1.3, 1.6, 2.0, 2.4, 3.0, 3.6, 4.5]
A = (1.0, 0.30, 0.02); V = (0.86, 0.89, 0.93)
img = bpy.data.images.new("lut", len(strengths), len(veils), float_buffer=True)
px = []
for v in veils:
    for s in strengths:
        px += [A[i]*s + V[i]*v for i in range(3)] + [1.0]
img.pixels = px
sc = bpy.context.scene
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Base Contrast"
sc.view_settings.exposure = -1.5
sc.render.image_settings.file_format = "PNG"
img.save_render(sys.argv[-1], scene=sc)
