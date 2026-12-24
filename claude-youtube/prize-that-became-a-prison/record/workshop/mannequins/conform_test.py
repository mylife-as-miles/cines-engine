import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
def dawn(name, snug):
    h = cast.person(name, gender=0.0, height_cm=168, age=0.45, hair="bun")
    tr = fit.garment(h, O + "scrubs_clothing.glb", recolour=(0.03, 0.03, 0.035), part="lower", top_at="waist", sleeves=False,
                     snug=None if snug is None else 0.008)
    cast.blouse_v(h)
    fit.garment(h, O + "female_overcoat.glb", recolour=(0.16, 0.115, 0.075), over=tr, snug=None if snug is None else 0.012)
    cast.shoes(h)
    rigged.pose_figure(h, {"head": (10, 0), "l_arm": (5, 5, 14), "r_arm": (5, 5, 14)})
    return h
a = dawn("Before", None); a.location = (-0.45, 0, 0)
b = dawn("After", 0.012); b.location = (0.45, 0, 0)
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.22, 0.22, 0.23)))
for loc, en in (((-2, -3, 4), 500), ((3, -1, 3), 170), ((0, 3, 3), 350)):
    l = sk.area_light("k", loc, (2, 2), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((0.0, -3.3, 1.05), (0.0, 0, 0.92), lens=42)
sk.render(sys.argv[-1], 20, (1280, 900), exposure=0.0, world=0.1)
bpy.context.scene.camera.location = (2.2, -2.2, 1.2)
sk.render(sys.argv[-1].replace(".png", "_side.png"), 20, (1280, 900), exposure=0.0, world=0.1)
