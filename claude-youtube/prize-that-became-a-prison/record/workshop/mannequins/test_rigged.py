import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged
sk.reset()
rigged.figure("Dawn", 1.68, rigged.Outfit(top=(0.13, 0.095, 0.065), bottom=(0.04, 0.04, 0.045)),
              pose={"head": (22, 0), "chest": (6, 0), "l_arm": (10, 6, 22), "r_arm": (8, 6, 18)}, location=(-1.0, 0, 0))
rigged.figure("OfficerA", 1.80, rigged.Outfit(top=(0.03, 0.04, 0.065), bottom=(0.025, 0.03, 0.05), cap=True),
              pose={"r_arm": (68, 22, 6), "head": (8, 15)}, location=(0.1, 0, 0))
rigged.figure("Tim", 1.82, rigged.Outfit(top=(0.25, 0.26, 0.28), bottom=(0.06, 0.06, 0.07)),
              pose={"head": (5, 20), "l_arm": (5, 6, 8), "r_arm": (5, 6, 8)}, location=(1.1, 0, 0))
floor = sk.mat("floor", (0.3, 0.3, 0.3), 0.6)
sk.box("floor", (20, 20, 0.02), (0, 0, -0.01), floor)
for loc, en in (((-2, -3, 4), 500), ((3, -1, 3), 150), ((0, 3, 3), 350)):
    l = sk.area_light("k", loc, (2, 2), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((1.6, -4.4, 1.5), (0.0, 0, 0.95), lens=40)
sk.render(sys.argv[-1], 20, (960, 540), exposure=0.0, world=0.12)
