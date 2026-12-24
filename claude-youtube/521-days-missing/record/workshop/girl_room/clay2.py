"""Clay check for girl_room without Cycles (round 1 fixes): build the stage as shoot.py does, then for each camera
ray-cast a small image: grey clay shaded by a fixed key plus the lamp spot's direct light (cone and shadow), tinted
by object class so parts can be told apart. Optional JSON of camera overrides. Writes PPM -> PNG in out_dir.

    $BPY -I clay2.py -- <cams|all> <out_dir> <W> <H> [overrides.json]
"""
import json
import math
import os
import subprocess
import sys
import time

ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out_dir = args[1]
W, H = int(args[2]), int(args[3])
over = json.load(open(args[4])) if len(args) > 4 else {}
os.makedirs(out_dir, exist_ok=True)

t0 = time.time()
sk.reset()
import girl_room as gr  # noqa: E402
gr.build(cast=False)
print(f"CLAY build {time.time() - t0:.1f} s", flush=True)
for k, v in over.items():
    base = dict(gr.CAMERAS.get(v.get("like", k), {}))
    base.update({kk: (tuple(vv) if isinstance(vv, list) else vv) for kk, vv in v.items() if kk != "like"})
    gr.CAMERAS[k] = base
cams = list(gr.CAMERAS) if args[0] == "all" else args[0].split(",")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
hz = bpy.data.objects.get("room_haze")

TINT = [("pack_zip", (0.9, 0.5, 0.5)), ("pack_pzip", (0.9, 0.5, 0.5)), ("pack_strap", (0.5, 0.9, 0.5)),
        ("pack_web", (0.4, 0.7, 0.4)), ("pack_buckle", (1, 1, 0.4)), ("pack_piping", (0.9, 0.7, 0.3)),
        ("pack_loop", (0.5, 0.9, 0.9)), ("pack", (0.55, 0.6, 0.75)), ("jacket", (0.35, 0.4, 0.6)),
        ("chair", (0.6, 0.55, 0.5)), ("hoodie", (0.8, 0.6, 0.9)), ("hamper", (0.7, 0.8, 0.6)),
        ("shelf_book", (0.6, 0.45, 0.4)), ("shelf", (0.85, 0.85, 0.8)), ("plant_leaf", (0.4, 0.8, 0.4)),
        ("plant", (0.85, 0.8, 0.75)), ("pen", (0.95, 0.6, 0.3)), ("phones", (0.5, 0.5, 0.9)),
        ("curtain", (0.75, 0.75, 0.95)), ("comforter", (0.9, 0.9, 0.9)), ("throw", (0.5, 0.55, 0.6)),
        ("pillow", (1, 1, 1)), ("cable", (1, 0.3, 0.3)), ("charger", (1, 0.3, 0.3)), ("desk_top", (0.8, 0.7, 0.55)),
        ("lamp", (0.3, 0.3, 0.3)), ("book", (0.6, 0.45, 0.4)), ("notebook", (0.6, 0.45, 0.4)),
        ("dusk", (0.4, 0.55, 0.9)), ("pole", (0.2, 0.2, 0.2)), ("neighbour", (0.25, 0.2, 0.2)), ("fence", (0.3, 0.3, 0.3)),
        ("floor", (0.55, 0.45, 0.35)), ("rug", (0.7, 0.7, 0.68)), ("closet", (0.7, 0.75, 0.7)), ("door", (0.75, 0.7, 0.7)),
        ("wall", (0.62, 0.62, 0.62)), ("hall", (0.55, 0.55, 0.55)), ("ceiling", (0.5, 0.5, 0.5))]


def tint(name):
    for pre, c in TINT:
        if name.startswith(pre):
            return c
    return (0.7, 0.7, 0.7)


def trace(dg, o, d, dist=1e9):
    s = o.copy()
    for _ in range(10):
        ok, loc, nrm, _i, ob, _m = sc.ray_cast(dg, s, d, distance=dist)
        if not ok:
            return None
        if "glass" in ob.name or ob.name.startswith("hall_dome") or ob.name == "room_haze" or ob.name == "lamp_bulb" \
                or ob.name == "pack_contact":
            dist -= (loc - s).length
            s = loc + d * 1e-4
            continue
        return loc, nrm, ob
    return None


for n in cams:
    c = gr.CAMERAS[n]
    for ob in [ob for ob in bpy.data.objects if ob.type == "CAMERA"]:
        bpy.data.objects.remove(ob)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=None, fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n if n in gr.TRIMS or n in gr.CAMERAS else n
    gr.apply_camera(c.get("like", n) if False else n)
    gr.report_camera(n, (1280, 720))
    if hz is not None:
        hz.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = cam.evaluated_get(dg)
    mw = ev.matrix_world
    tr, br, bl, tl = [mw @ v for v in ev.data.view_frame(scene=sc)]
    o = mw.translation
    key = Vector((-0.3, -0.7, 0.65)).normalized()
    sp = bpy.data.objects["lamp_spot"]
    lp = sp.matrix_world.translation
    ax = (sp.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    half = sp.data.spot_size / 2
    buf = bytearray()
    hits = {}
    for j in range(H):
        fy = (j + 0.5) / H
        for i in range(W):
            fx = (i + 0.5) / W
            p = tl.lerp(tr, fx).lerp(bl.lerp(br, fx), fy)
            d = (p - o).normalized()
            h = trace(dg, o, d)
            if h is None:
                buf += bytes((0, 0, 0))
                continue
            loc, nrm, ob = h
            hits[ob.name] = hits.get(ob.name, 0) + 1
            if nrm.dot(d) > 0:
                nrm = -nrm
            v = 0.1 + 0.55 * max(0.0, nrm.dot(key))
            to = lp - loc
            dd = to.length
            ln = to / dd
            ang = math.acos(max(-1.0, min(1.0, (-ln).dot(ax))))
            if ang < half and nrm.dot(ln) > 0:
                if trace(dg, loc + nrm * 1e-3, ln, dd - 0.03) is None:
                    v += 0.06 * nrm.dot(ln) / (dd * dd)
            tc = tint(ob.name)
            if ob.name.startswith("dusk"):
                v = 0.8
            buf += bytes(int(255 * min(1.0, v * t)) for t in tc)
    if hz is not None:
        hz.hide_viewport = False
    fn = os.path.join(out_dir, f"clay_{n}.ppm")
    with open(fn, "wb") as f:
        f.write(f"P6 {W} {H} 255\n".encode())
        f.write(bytes(buf))
    png = fn.replace(".ppm", ".png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", fn, png], check=True)
    os.remove(fn)
    top = sorted(hits.items(), key=lambda kv: -kv[1])[:30]
    tot = W * H
    print(f"CLAY {n}: " + ", ".join(f"{k} {v * 100 / tot:.1f}%" for k, v in top), flush=True)
print(f"CLAY done {time.time() - t0:.1f} s", flush=True)
