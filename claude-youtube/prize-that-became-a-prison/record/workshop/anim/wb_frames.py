import bpy, sys
from mathutils import Vector
blend, out, frames, views = sys.argv[-4], sys.argv[-3], [int(v) for v in sys.argv[-2].split(",")], eval(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "OBJECT"
for o in bpy.data.objects:
    if o.type == "MESH":
        n = o.name.lower()
        o.color = (0.6, 0.6, 0.62, 1)
        if n.startswith("dawn"): o.color = (0.85, 0.78, 0.65, 1)
        if "suitcase" in n or "tripo" in n or "grip rail" in n: o.color = (0.3, 0.45, 0.85, 1)
        if "haze" in n or "air" in n: o.hide_render = True
for o in bpy.data.objects["extra-bag-closed"].children_recursive:
    if o.type == "MESH": o.color = (0.85, 0.3, 0.3, 1)
for o in bpy.data.objects["dawn-suitcase"].children_recursive:
    if o.type == "MESH": o.color = (0.3, 0.45, 0.85, 1)
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.render.use_motion_blur = False
shot = sc.camera
cams = {}
for name, loc, aim, lens in views:
    if name == "shot": cams[name] = shot; continue
    cd = bpy.data.cameras.new(name); cd.lens = lens
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc; co.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cams[name] = co
for f in frames:
    sc.frame_set(f)
    for name, cam in cams.items():
        sc.camera = cam
        sc.render.filepath = f"{out}_{name}_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
