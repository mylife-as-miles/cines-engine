import bpy, sys, math
from mathutils import Vector
blend, out = sys.argv[-3], sys.argv[-2]
views = eval(sys.argv[-1])   # list of (name, loc, aim, lens) ; name 'shot' uses scene camera
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "OBJECT"
for o in bpy.data.objects:
    if o.type == "MESH":
        h = hash(o.name) % 1000 / 1000.0
        o.color = (0.55 + 0.3 * h, 0.55 + 0.2 * ((h * 7) % 1), 0.6, 1)
        n = o.name.lower()
        if "dawn" in n: o.color = (0.85, 0.8, 0.7, 1)
        if n.startswith("key"): o.color = (0.3, 0.5, 0.9, 1)
        if "haze" in n or "air" in n: o.hide_render = True
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.use_motion_blur = False
frame = int(sys.argv[-4]) if sys.argv[-4].isdigit() else 1
sc.frame_set(frame)
shot = sc.camera
for name, loc, aim, lens in views:
    if name == "shot":
        sc.camera = shot
    else:
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01
        co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
        co.location = loc
        co.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.camera = co
    sc.render.filepath = f"{out}_{name}.png"
    bpy.ops.render.render(write_still=True)
