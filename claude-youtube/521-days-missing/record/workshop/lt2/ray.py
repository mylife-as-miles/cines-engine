import sys, os
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0] = [R, R + "/..", R + "/../../../noir-kit"]
Q = [(a.split(":")[0], [tuple(map(float, p.split(","))) for p in a.split(":")[1].split("/")]) for a in sys.argv[1:]]
sys.argv = ["x", "--", "lake_town", ",".join(q[0] for q in Q), "x"]
import bpy, numpy as np
from mathutils import Vector
import setkit as sk
sk.reset()
import lake_town as lt
lt.build()
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for cam, P in Q:
    c = lt.CAMERAS[cam]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    co = sk.camera(c["loc"], c["aim"], c["lens"]); co["stage_camera"] = cam
    lt.apply_camera(lt.which_camera())
    for cc in sc.collection.children: cc.hide_viewport = cc.hide_render
    for o in bpy.data.objects:
        if "halo" in o.name: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    M = np.array(co.matrix_world); tr, br, bl, tl = [np.array(v) for v in co.data.view_frame(scene=sc)]
    for x, y in P:
        D = Vector(M[:3, :3] @ (tl + (tr - tl) * x / 1920 + (bl - tl) * y / 1080)).normalized(); O = Vector(M[:3, 3])
        out = []
        for _ in range(3):
            h, p, n, fi, ob, mw = sc.ray_cast(dg, O + D * 0.02, D)
            if not h: out.append("sky"); break
            out.append((ob.name, tuple(round(v, 2) for v in p), round((p - O).length, 1))); O = p
        print("RAY", cam, (x, y), out, flush=True)
