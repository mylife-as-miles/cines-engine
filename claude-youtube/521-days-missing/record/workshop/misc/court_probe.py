"""Ray-cast probe for the courtroom stage (no rendering): builds the set, then for each camera casts one ray per
pixel, shades it with sun visibility (window grid) and a flat ambient, and writes a small PNG plus frame stats.

    $BPY -I court_probe.py -- <outdir> <cam,cam|all> [WxH] [key=value overrides for courtroom_set / courtroom]
"""
import json
import math
import os
import subprocess
import sys

ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import courtroom as mod  # noqa: E402
import courtroom_set as st  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
outdir, cams = a[0], a[1]
W, H = (int(v) for v in (a[2] if len(a) > 2 and "x" in a[2] else "320x180").split("x"))
for kv in a[2:]:
    if "=" in kv:
        k, v = kv.split("=", 1)
        tgt = st if hasattr(st, k.split(".")[0]) else mod
        if "." in k:
            k0, k1 = k.split(".")
            getattr(tgt, k0)[k1] = float(v)
        else:
            setattr(tgt, k, eval(v))
os.makedirs(outdir, exist_ok=True)
sk.reset()
mod.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sun = bpy.data.objects["sun"]
to_sun = (sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
skip_shadow = {o.name for o in bpy.data.objects if o.type == "MESH" and (not o.visible_shadow or o.name.startswith("haze"))}
skip_primary = {o.name for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("haze") or "_glass" in o.name
                                                                            and o.name.startswith("win"))}


def albedo(ob, mat):
    n = (mat.name if mat else "").lower()
    on = ob.name
    if on == "sky":
        return None
    if on.startswith("out_"):
        return 0.02
    for k, v in (("walnut top", 0.55), ("walnut", 0.45), ("smoked oak", 0.24), ("plaster", 0.5), ("runner", 0.14),
                 ("carpet", 0.26), ("leather", 0.12), ("plinth", 0.07), ("reveal", 0.06), ("frame", 0.08),
                 ("shade", 0.6), ("blank", 0.6), ("glass", 0.3), ("water", 0.3), ("screen", 0.03), ("kit", 0.06),
                 ("card", 0.1)):
        if k in n:
            return v
    return 0.35


def cast(dg, o, d, skip, dist=200.0):
    for _ in range(12):
        hit, loc, nor, _i, ob, _m = sc.ray_cast(dg, o, d, distance=dist)
        if not hit:
            return None
        if ob.name in skip:
            o = loc + d * 1e-3
            continue
        return loc, nor, ob
    return None


names = list(mod.CAMERAS) if cams == "all" else cams.split(",")
stats = {}
for n in names:
    c = mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mw = cam.matrix_world
    tr, br, bl, tl = [mw @ v for v in cam.data.view_frame(scene=sc)]
    org = mw.translation.copy()
    px = bytearray()
    cnt = {}
    chair_box = [W, H, -1, -1]
    lit_n = 0
    for j in range(H):
        for i in range(W):
            u, v = (i + 0.5) / W, (j + 0.5) / H
            p = tl + (tr - tl) * u + (bl - tl) * v
            d = (p - org).normalized()
            r = cast(dg, org, d, skip_primary)
            col = (0, 0, 0)
            key = "void"
            if r is not None:
                loc, nor, ob = r
                if nor.dot(d) > 0:
                    nor = -nor
                slot = ob.active_material
                al = albedo(ob, slot)
                key = ob.name.split("_")[0].rstrip("0123456789.+-")
                if ob.parent is not None and ob.parent.parent is not None and ob.parent.parent.name.startswith(("judge", "chair", "jury", "witness", "clerk")):
                    key = ob.parent.parent.name.split("_")[0]
                for anc in (ob.parent, getattr(ob.parent, "parent", None)):
                    if anc is not None and anc.name.startswith("judge-chair"):
                        key = "JUDGECHAIR"
                if al is None:
                    col = (235, 240, 250)
                else:
                    nl = nor.dot(to_sun)
                    lit = 0.0
                    if nl > 0:
                        s = cast(dg, loc + nor * 2e-3, to_sun, skip_shadow, 60.0)
                        lit = 1.0 if s is None else 0.0
                    val = al * (0.16 + 1.9 * lit * nl)
                    g = int(min(255, 255 * val ** (1 / 2.2)))
                    col = (g, g, g)
                    if lit:
                        lit_n += 1
                        col = (min(255, g + 40), min(255, g + 30), g)
                if key == "JUDGECHAIR":
                    col = (col[0] // 2, col[1] // 2, min(255, col[2] + 90))
                    chair_box = [min(chair_box[0], i), min(chair_box[1], j), max(chair_box[2], i), max(chair_box[3], j)]
            cnt[key] = cnt.get(key, 0) + 1
            px += bytes(col)
    path = os.path.join(outdir, f"probe_{n}.ppm")
    with open(path, "wb") as f:
        f.write(f"P6 {W} {H} 255\n".encode() + bytes(px))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", "scale=iw*2:ih*2:flags=neighbor",
                    path.replace(".ppm", ".png")], check=True)
    os.remove(path)
    tot = W * H
    stats[n] = {"top": sorted(((k, round(v / tot, 3)) for k, v in cnt.items()), key=lambda kv: -kv[1])[:14],
                "sunlit_frac": round(lit_n / tot, 3),
                "judge_chair_box_frac": [round(chair_box[0] / W, 3), round(chair_box[1] / H, 3),
                                         round(chair_box[2] / W, 3), round(chair_box[3] / H, 3)]}
print("PROBE", json.dumps(stats, indent=1))
