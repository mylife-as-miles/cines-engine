import sys, os, math, bpy, mathutils
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
h = cast.person("Off", gender=1.0, height_cm=179, hair="short")
j = fit.garment(h, O + "uniform_jacket_raf.glb", recolour=(0.05, 0.07, 0.12), keep="fewest", decimate_to=26000, trim_neck=True)
body = bpy.data.objects[h["body"]]
for m in body.modifiers:
    if m.name == "hide covered": m.show_render = False
glass = sk.mat("ghost", (0.9, 0.3, 0.2), 0.5); body.data.materials[0] = glass
body.data.materials[0].blend_method = "BLEND" if hasattr(body.data.materials[0], "blend_method") else None
b = body.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = 0.25
dg = bpy.context.evaluated_depsgraph_get()
for o in j:
    pts = [o.matrix_world @ v.co for v in o.evaluated_get(dg).to_mesh().vertices]
    print("JACKET z", round(min(p.z for p in pts), 3), round(max(p.z for p in pts), 3), "x", round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3),
          "y", round(min(p.y for p in pts), 3), round(max(p.y for p in pts), 3))
bp = [body.matrix_world @ v.co for v in body.evaluated_get(dg).to_mesh().vertices]
print("BODY z", round(min(p.z for p in bp), 3), round(max(p.z for p in bp), 3), "chest y range at 1.3m", round(min(p.y for p in bp if abs(p.z-1.3)<0.02), 3), round(max(p.y for p in bp if abs(p.z-1.3)<0.02), 3))
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.25, 0.25, 0.26)))
sk.area_light("k", (-1.5, -3, 3.5), (3, 3), 700).constraints.new("TRACK_TO").target = bpy.data.objects["floor"]
sk.camera((1.8, -2.4, 1.3), (0, 0, 1.15), lens=50)
sk.render(sys.argv[-1], 12, (640, 640), exposure=0.0, world=0.15)
