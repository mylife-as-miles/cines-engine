import bpy, sys
cols = {"C0": (0.78, 0.87, 1.0), "C1": (0.70, 0.83, 1.0), "C2": (0.62, 0.78, 1.0), "C3": (0.55, 0.74, 1.0)}
strengths = [0.5, 1, 1.5, 2, 2.4, 2.8, 3.2, 4.2]
W, H = len(strengths), len(cols)
img = bpy.data.images.new("lut", W, H, float_buffer=True)
px = []
for name, c in cols.items():
    for s in strengths:
        px += [c[0]*s, c[1]*s, c[2]*s, 1.0]
img.pixels = px
sc = bpy.context.scene
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Base Contrast"
sc.view_settings.exposure = -1.5
sc.render.image_settings.file_format = "PNG"
img.save_render(sys.argv[-1], scene=sc)
