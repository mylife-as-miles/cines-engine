"""Clay check for the girl_room stage without Cycles: build it as shoot.py does, then for each named camera ray-cast a
small grey image (face normals against a fixed key plus a little ambient), and for the doorway also the hall_wedge's
direct light alone (cone, shadow, cosine, falloff). Writes PGM files to the scratchpad only."""
import math
import os
import sys

ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
cams = args[0].split(",")
out = args[1]
W, H = int(args[2]), int(args[3])

sk.reset()
import girl_room as gr  # noqa: E402
gr.build(cast=False)
hz = bpy.data.objects.get("room_haze")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
RECV = {n for v in gr.WEDGE_RECEIVERS.values() for n in v}


def trace(dg, o, d, dist=1e9):
    s = o.copy()
    for _ in range(8):
        ok, loc, nrm, _i, ob, _m = sc.ray_cast(dg, s, d, distance=dist)
        if not ok:
            return None
        if "glass" in ob.name or ob.name.startswith("hall_dome"):
            dist -= (loc - s).length
            s = loc + d * 1e-3
            continue
        return loc, nrm, ob
    return None


for n in cams:
    c = gr.CAMERAS[n]
    for ob in [ob for ob in bpy.data.objects if ob.type == "CAMERA"]:
        bpy.data.objects.remove(ob)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=None, fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    gr.apply_camera(n)
    if hz is not None:
        hz.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = cam.evaluated_get(dg)
    mw = ev.matrix_world
    tr, br, bl, tl = [mw @ v for v in ev.data.view_frame(scene=sc)]
    o = mw.translation
    key = Vector((-0.4, -0.6, 0.7)).normalized()
    wedge = bpy.data.objects.get("hall_wedge")
    use_w = wedge is not None and wedge.data.energy > 0
    if use_w:
        lp = wedge.matrix_world.translation
        ax = wedge.matrix_world.to_3x3() @ Vector((0, 0, -1))
        half = wedge.data.spot_size / 2
        blend = wedge.data.spot_blend
    clay, lit = bytearray(), bytearray()
    for j in range(H):
        fy = (j + 0.5) / H
        for i in range(W):
            fx = (i + 0.5) / W
            p = tl.lerp(tr, fx).lerp(bl.lerp(br, fx), fy)
            d = (p - o).normalized()
            h = trace(dg, o, d)
            if h is None:
                clay.append(0)
                lit.append(0)
                continue
            loc, nrm, ob = h
            if nrm.dot(d) > 0:
                nrm = -nrm
            v = 0.12 + 0.88 * max(0.0, nrm.dot(key))
            clay.append(int(255 * min(1.0, v * (0.55 if ob.name.startswith("jacket") else 0.85))))
            e = 0.0
            if use_w and ob.name in RECV:
                to = lp - loc
                dd = to.length
                ln = to / dd
                ang = math.acos(max(-1.0, min(1.0, (-ln).dot(ax))))
                if ang < half and nrm.dot(ln) > 0:
                    t = (half - ang) / max(1e-4, half * blend)
                    sm = min(1.0, t)
                    sm = sm * sm * (3 - 2 * sm)
                    if trace(dg, loc + nrm * 2e-3, ln, dd - 0.06) is None:
                        pw = 1.0 if ob.name == "floor" else 0.3
                        e = pw * sm * nrm.dot(ln) / (dd * dd)
            lit.append(int(255 * min(1.0, e * 2.5 + (0.08 if ob.name in RECV else 0.03) * max(0.0, nrm.dot(key)))))
    if hz is not None:
        hz.hide_viewport = False
    for tag, buf in (("clay", clay), ("wedge", lit)):
        if tag == "wedge" and not use_w:
            continue
        fn = f"{out}_{n}_{tag}.pgm"
        with open(fn, "wb") as f:
            f.write(f"P5 {W} {H} 255\n".encode())
            f.write(bytes(buf))
        print("WROTE", fn, flush=True)
