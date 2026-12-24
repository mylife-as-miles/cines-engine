import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, fit
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
dawn = rigged.figure("Dawn", 1.68, rigged.Outfit(top=(0.2, 0.2, 0.21), bottom=(0.035, 0.035, 0.04)), location=(0, 0, 0))
coat = fit.garment(dawn, O + "female_overcoat.glb", recolour=(0.13, 0.095, 0.065))
print("FITTED", [o.name for o in coat], "pose from sleeves done")
bpy.context.view_layer.update()
rigged.pose_figure(dawn, {"head": (22, 0), "chest": (5, 0), "l_arm": (10, 6, 22), "r_arm": (8, 6, 18)})
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.3, 0.3, 0.3)))
for loc, en in (((-2, -3, 4), 500), ((3, -1, 3), 160), ((0, 3, 3), 350)):
    l = sk.area_light("k", loc, (2, 2), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((1.5, -3.4, 1.35), (0.0, 0, 0.95), lens=40)
sk.render(sys.argv[-1], 16, (960, 540), exposure=0.0, world=0.12)
