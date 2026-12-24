"""Build the cabin stage (no render) and probe cameras: projections and first hits."""
import importlib
import os
import sys
import time

STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, os.path.join(STAGES, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(STAGES, ".."))
sys.path.insert(0, STAGES)
import bpy  # noqa
from mathutils import Vector  # noqa
from bpy_extras.object_utils import world_to_camera_view  # noqa
import setkit as sk  # noqa

cast = "--nocast" not in sys.argv
t0 = time.time()
sk.reset()
mod = importlib.import_module("aircraft_cabin")
mod.build(cast=cast)
print(f"BUILD {time.time() - t0:.1f} s", flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()

pts = {}
if cast:
    d = bpy.data.objects["Dawn"]
    rig = bpy.data.objects[d["rig"]]
    pb = rig.pose.bones
    for b in ("head", "neck", "upper_arm_fk.R", "hand_fk.L", "hand_fk.R", "shin_fk.L"):
        if b in pb:
            pts["dawn_" + b] = rig.matrix_world @ pb[b].head
    pts["dawn_head_tail"] = rig.matrix_world @ pb["head"].tail
    body = bpy.data.objects[d["body"]]
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    vs = [body.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    top = max(vs, key=lambda v: v.z)
    pts["dawn_top"] = top
    hd = rig.matrix_world @ pb["head"].head
    face = [v for v in vs if (v - hd).length < 0.2 and v.z > hd.z]
    front = min(face, key=lambda v: v.x)
    pts["dawn_face_outmost"] = front
    print("DAWN head", tuple(round(c, 3) for c in hd), "top", tuple(round(c, 3) for c in top), flush=True)
pts["tip"] = bpy.data.objects["navlight"].location.copy()
pts["win"] = Vector((-2.99, mod.DAWN_WINDOW_Y, 1.12))
pts["lamp"] = bpy.data.objects[mod.READ].location.copy()

for n, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    print(f"--- {n}", flush=True)
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, p)
        o = cam.matrix_world.translation
        dvec = (p - o)
        hit, loc, nrm, idx, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, dvec.normalized(), distance=dvec.length - 0.01)
        print(f"  {k:22s} px ({v.x * 1280:7.1f}, {(1 - v.y) * 720:7.1f}) depth {v.z:6.2f}  blocked by {ob.name if hit else '-'}",
              flush=True)
    # a coarse grid of what the frame sees
    rows = []
    for yy in range(9):
        line = []
        for xx in range(16):
            u, w = (xx + 0.5) / 16, 1 - (yy + 0.5) / 9
            fr = cam.data.view_frame(scene=sc)
            # interpolate the frame corners (camera space)
            tr, br, bl, tl = fr
            top = tl.lerp(tr, u)
            bot = bl.lerp(br, u)
            pt = bot.lerp(top, w)
            dirw = (cam.matrix_world.to_3x3() @ pt).normalized()
            hit, loc, nrm, idx, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, dirw)
            line.append((ob.name[:7] if hit else "--").ljust(7))
        rows.append(" ".join(line))
    print("\n".join(rows), flush=True)
