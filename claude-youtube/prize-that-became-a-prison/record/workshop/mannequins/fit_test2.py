import sys, math, bpy, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
t0 = time.time()
dawn = cast.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
trousers = fit.garment(dawn, O + "scrubs_clothing.glb", recolour=(0.03, 0.03, 0.035), part="lower", top_at="waist", sleeves=False)
coat = fit.garment(dawn, O + "female_overcoat.glb", recolour=(0.16, 0.115, 0.075), over=trousers)
cast.blouse_v(dawn)
cast.shoes(dawn)
print("FIT", round(time.time() - t0, 1), "s;", len(trousers), "+", len(coat), "pieces")
rigged.pose_figure(dawn, {"head": (20, 0), "chest": (5, 0), "l_arm": (10, 6, 22), "r_arm": (8, 6, 18)})
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.25, 0.25, 0.26)))
for loc, en in (((-2, -3, 4), 500), ((3, -1, 3), 160), ((0, 3, 3), 350)):
    l = sk.area_light("k", loc, (2, 2), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((1.3, -3.0, 1.35), (0.0, 0, 0.95), lens=42)
sk.render(sys.argv[-1], 20, (960, 720), exposure=0.0, world=0.1)
bpy.data.objects["aim"].location = (0, 0, 1.0); bpy.context.scene.camera.location = (-1.6, 2.4, 1.4)
sk.render(sys.argv[-1].replace(".png", "_back.png"), 20, (960, 720), exposure=0.0, world=0.1)
