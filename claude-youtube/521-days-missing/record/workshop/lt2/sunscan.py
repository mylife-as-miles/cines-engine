import sys, math, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"; RT = os.environ["ROOT"]
sys.path[:0] = [R, RT + "/scenes", RT + "/../noir-kit"]
os.environ["TIME"] = "dawn"; sys.argv = ["x", "--", "lake_town", "driveway", "x"]
import bpy, numpy as np
from mathutils import Vector
import setkit as sk
sk.reset()
import lake_town as lt
lt.build()
c = lt.CAMERAS["driveway"]; co = sk.camera(c["loc"], c["aim"], c["lens"]); lt.apply_camera("driveway")
for cc in bpy.context.scene.collection.children: cc.hide_viewport = cc.hide_render
for o in bpy.data.objects:
    if "halo" in o.name: o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
rs = np.random.RandomState(0)
sets = {"jacket": [(x, y, 0.09) for x in np.linspace(-2.6, -1.5, 5) for y in np.linspace(-11.0, -10.2, 4)],
        "front": [(x, y, 0.13) for x in np.linspace(-6, -0.8, 7) for y in np.linspace(-10, -7, 4)],
        "drive": [(x, y, 0.16) for x in np.linspace(-6, -0.8, 7) for y in np.linspace(-6.5, 0.5, 6)],
        "garage": [(x, 0.85, z) for x in np.linspace(-6, -0.9, 8) for z in np.linspace(0.4, 2.9, 5)],
        "gable": [(x, 0.80, 3.1) for x in np.linspace(-5, -2, 5)],
        "lawnE": [(x, y, 0.2) for x in np.linspace(0.2, 5, 6) for y in np.linspace(-10, -4, 5)],
        "SUV": [(-11.0 + a, -0.8 + b, 1.0) for a in (1.05,) for b in np.linspace(-2.3, 2.3, 5)]}
print("az alt " + " ".join(f"{k:>7s}" for k in sets))
who = {}
for az in range(100, 171, 6):
    for alt in (13, 16, 19):
        a, h = math.radians(az), math.radians(alt); L = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))
        row = []
        for k, P in sets.items():
            n = 0
            for p in P:
                r = sc.ray_cast(dg, Vector(p), L)
                if r[0]:
                    if k in ("jacket", "front"): who.setdefault((az, alt), {}); who[az, alt][r[4].name] = who[az, alt].get(r[4].name, 0) + 1
                else: n += 1
            row.append(n / len(P))
        print(az, alt, " ".join(f"{v:7.2f}" for v in row), sorted(who.get((az, alt), {}).items(), key=lambda q: -q[1])[:5])
