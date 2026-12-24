import bpy, sys
cols = [(1.0,0.30,0.02),(1.0,0.25,0.01),(1.0,0.21,0.0),(1.0,0.17,0.0)]
veils = [0.0, 0.03, 0.06]
strengths = [0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.4]
V = (0.86, 0.89, 0.93)
rows = [(c, v) for c in cols for v in veils]
img = bpy.data.images.new("lut", len(strengths), len(rows), float_buffer=True)
px = []
for c, v in rows:
    for s in strengths:
        px += [c[i]*s + V[i]*v for i in range(3)] + [1.0]
img.pixels = px
sc = bpy.context.scene
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Base Contrast"
sc.view_settings.exposure = -1.5
sc.render.image_settings.file_format = "PNG"
img.save_render(sys.argv[-1], scene=sc)
