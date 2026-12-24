"""Framing check by ray casts (no render). usage: probe.py cam W out.png"""
import sys, time, fcntl, math, os
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0] = [R, R + "/..", R + "/../../../noir-kit"]
cams, W, out = sys.argv[1].split(","), int(sys.argv[2]), sys.argv[3]
sys.argv = ["x", "--", "lake_town", sys.argv[1], "x"]
# not a render: runs beside the queue at low priority, one process at a time
import bpy, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import setkit as sk
sk.reset()
import lake_town as lt
t = time.time(); lt.build(); print("BUILD", round(time.time() - t, 1), flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
H = W * 9 // 16
tot = 0
for c in sc.collection.children:
    n = 0
    for o in c.objects:
        if o.type == "MESH": n += len(o.data.polygons)
    print("COL", c.name, len(c.objects), "objs", n, "polys")
def dolight(P, N, dg, L):
    d = N.dot(L)
    if d <= 0: return 0.0
    h = sc.ray_cast(dg, P + N * 0.004, L, distance=60)
    return 0.0 if h[0] else d
for cam in cams:
    c = lt.CAMERAS[cam]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    co = sk.camera(c["loc"], c["aim"], c["lens"]); co["stage_camera"] = cam
    lt.apply_camera(lt.which_camera())
    for cc in sc.collection.children: cc.hide_viewport = cc.hide_render
    hid = [o for o in bpy.data.objects if o.name.endswith("halo") or "halo" in o.name]
    for o in hid: o.hide_viewport = True
    if os.environ.get('NOTREES'):
        import re
        for o in bpy.data.objects:
            if re.match(r'(at\d+_|acar)', o.name): o.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    M = np.array(co.matrix_world); fr = [np.array(v) for v in co.data.view_frame(scene=sc)]
    tr, br, bl, tl = fr
    img = np.zeros((H, W, 3), np.uint8); img[:] = (120, 140, 170)
    O = Vector(M[:3, 3]); names = {}
    moon = next((l["ob"] for l in lt.g.LIGHTS if l["group"] == "moon"), None)
    Lm = moon.matrix_world.to_3x3() @ Vector((0, 0, 1)) if moon else Vector((0, 0, 1))
    lamp = Vector(lt.house.H["lamp"]) if "lamp" in lt.house.H else None
    t = time.time()
    for y in range(H):
        for x in range(W):
            u, v = (x + .5) / W, (y + .5) / H
            d = tl + (tr - tl) * u + (bl - tl) * v
            D = Vector(M[:3, :3] @ d).normalized()
            hit, p, n, fi, ob, mw = sc.ray_cast(dg, O + D * 0.03, D)
            if not hit: continue
            names[ob.name] = names.get(ob.name, 0) + 1
            if n.dot(D) > 0: n = -n
            me = ob.data
            base = 0.35
            try:
                m = ob.material_slots[me.polygons[fi].material_index].material if fi < len(me.polygons) else ob.material_slots[0].material
                nm = m.name
                base = {"asphalt": .1, "shingle": .12, "lawn": .15, "brick": .25, "leaves": .2, "house trim": .9, "house siding": .6, "interior": .02}.get(next((k for k in ("asphalt", "shingle", "lawn", "brick", "leaves", "house trim", "house siding", "interior") if k in nm), ""), .4)
            except Exception: pass
            s = 0.18 + 0.12 * max(0, n.z) + 0.75 * dolight(p, n, dg, Lm)
            if lamp is not None and (p - lamp).length < 25:
                L = lamp + Vector((0, 0, 0)) - p; dd = L.length; L /= dd
                q = n.dot(L)
                if q > 0:
                    h = sc.ray_cast(dg, p + n * 0.004, L, distance=max(dd - 0.2, 0.01))
                    if not h[0]: s += min(2.0, q * 6 / dd ** 1.4)
            v_ = min(255, int(255 * (base * s) ** 0.6))
            img[y, x] = (v_, v_, v_)
    print("SHADE", cam, round(time.time() - t, 1))
    top = sorted(names.items(), key=lambda a: -a[1])[:40]
    print("SEEN", [(k, round(v / W / H * 100, 1)) for k, v in top])
    for k, p in lt.house.H.items():
        if isinstance(p, tuple) and len(p) == 3:
            q = w2c(sc, co, Vector(p)); print("PX", k, round(q.x * 1920), round((1 - q.y) * 1080), round(q.z, 1))
    im = bpy.data.images.new(cam, W, H); a = np.ones((H, W, 4), np.float32); a[..., :3] = (img[::-1] / 255.0)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = out.replace(".png", f"_{cam}.png"); im.file_format = "PNG"; im.save()
    print("WROTE", im.filepath_raw)
