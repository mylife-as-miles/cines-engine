import sys, os, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
orig = rigged.pose_figure
def spy(holder, pose=None):
    print("POSE", {k: tuple(round(x, 1) for x in v) if isinstance(v, tuple) else v for k, v in (pose or {}).items()})
    return orig(holder, pose)
rigged.pose_figure = spy
h = cast.person("Off", gender=1.0, height_cm=179, hair="short")
j = fit.garment(h, O + "uniform_jacket_raf.glb", recolour=(0.05, 0.07, 0.12), keep="all", decimate_to=36000, trim_neck=True)
for o in j:
    print("JACKET", o.name, len(o.data.polygons), "faces", [round(d, 3) for d in o.dimensions], "mods", [m.type for m in o.modifiers],
          "bound", o.modifiers["fit"].is_bound if "fit" in o.modifiers else None)
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.25, 0.25, 0.26)))
sk.area_light("k", (-1.5, -3, 3.5), (3, 3), 700).constraints.new("TRACK_TO").target = bpy.data.objects["floor"]
sk.camera((0.6, -3.0, 1.3), (0, 0, 1.1), lens=45)
sk.render(sys.argv[-1].replace(".png", "_fitpose.png"), 12, (640, 640), exposure=0.0, world=0.15)
rigged.pose_figure(h, {})
sk.render(sys.argv[-1], 12, (640, 640), exposure=0.0, world=0.15)
