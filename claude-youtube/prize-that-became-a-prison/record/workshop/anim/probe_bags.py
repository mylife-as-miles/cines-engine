import os, sys, math, time
PROD = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
for p in (os.path.join(PROD, "..", "noir-kit"), os.path.join(PROD, "scenes"), os.path.join(PROD, "scenes", "stages")):
    sys.path.insert(0, p)
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
a = props.load("dawn-suitcase", size=0.66, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.35, val=0.5)
b = props.load("extra-bag-closed", size=0.75, axis="long", loc=(1.0, 0, 0), turn_deg=0, sat=0.5, val=0.25, rough_add=0.3)
bpy.context.view_layer.update()
for h in (a, b):
    ms = props.meshes(h)
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    print(h.name, "dims", h["dims"], "meshes", [(o.name, len(o.data.vertices)) for o in ms])
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
for i, (loc, aim) in enumerate((((0.5, -2.2, 0.9), (0.5, 0, 0.3)), ((-1.6, -1.2, 1.0), (0.5, 0, 0.3)), ((2.5, 1.5, 1.0), (0.5, 0, 0.3)))):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    sk.camera(loc, aim, lens=35)
    sc.render.filepath = f"{sys.argv[-1]}_{i}.png"
    t = time.time(); bpy.ops.render.render(write_still=True); print("WB", time.time() - t)
