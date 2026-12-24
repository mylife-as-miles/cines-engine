import sys, math, bpy, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast
sk.reset()
t0 = time.time()
people = [("Dawn", dict(gender=0.0, height_cm=168, age=0.45, hair="bun"), {"head": (12, 0)}),
          ("Officer", dict(gender=1.0, height_cm=178, age=0.4, hair="short"), {}),
          ("Tim", dict(gender=1.0, height_cm=182, age=0.55, hair="short"), {"head": (4, 10)}),
          ("Gene", dict(gender=1.0, height_cm=172, age=0.95, weight=0.58, muscle=0.35, hair="short"), {"head": (8, 0), "chest": (6, 0)})]
for i, (n, kw, pose) in enumerate(people):
    hd = cast.person(n, location=(-1.5 + i * 1.0, 0, 0), **kw)
    rigged.pose_figure(hd, pose)
    print("BUILT", n, round(time.time() - t0, 1), "s")
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.25, 0.25, 0.26)))
for loc, en in (((-3, -5, 5), 1100), ((5, -3, 3), 350), ((0, 5, 4), 700)):
    l = sk.area_light("k", loc, (4, 4), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((0.0, -6.0, 1.05), (0.0, 0, 0.9), lens=45)
sk.render(sys.argv[-1], 20, (1600, 700), exposure=0.0, world=0.1)
cam = bpy.context.scene.camera; bpy.data.objects["aim"].location = (-1.0, 0, 1.45); cam.location = (-0.2, -2.2, 1.55); cam.data.lens = 60
sk.render(sys.argv[-1].replace(".png", "_heads.png"), 20, (1600, 700), exposure=0.0, world=0.1)
