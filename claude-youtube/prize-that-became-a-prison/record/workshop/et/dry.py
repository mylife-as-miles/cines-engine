"""Build the evidence table without rendering; report where key things land in each camera's frame."""
import importlib
import os
import sys
import time

STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, os.path.dirname(STAGES))
sys.path.insert(0, STAGES)
import bpy  # noqa
from bpy_extras.object_utils import world_to_camera_view  # noqa
from mathutils import Vector  # noqa
import setkit as sk  # noqa

t0 = time.time()
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
print(f"DRY build {time.time() - t0:.1f} s", flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()

KEYS = ["lamp_bulb", "fx_push", "desk-lamp", "open_folder", "sheet_a", "letter", "passport_front", "pass_1", "pass_2", "photo_1", "photo_2",
        "photo_3", "envelope", "receipt", "receipt_c4", "mug", "pen", "highlighter", "file-folders", "laptop", "laptop_screen",
        "handbag-tote", "handbag-satchel", "handbag-shoulder", "passport_c2_front"]


def pts_of(o):
    if o.type == "EMPTY":
        ps = []
        for c in o.children_recursive:
            if c.type == "MESH":
                ps += [c.matrix_world @ Vector(b) for b in c.bound_box]
        return ps
    return [o.matrix_world @ Vector(b) for b in o.bound_box]


names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(mod.CAMERAS)
for n in names:
    c = mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    mod.apply_camera(n)
    bpy.context.view_layer.update()
    print(f"CAM {n} beat {c['beat']}")
    for k in KEYS:
        o = bpy.data.objects.get(k)
        if o is None or o.hide_render:
            continue
        ps = pts_of(o)
        if not ps:
            continue
        uv = [world_to_camera_view(sc, cam, p) for p in ps]
        u0, u1 = min(p.x for p in uv), max(p.x for p in uv)
        v0, v1 = min(p.y for p in uv), max(p.y for p in uv)
        d = min(p.z for p in uv)
        vis = "IN" if u0 >= 0 and u1 <= 1 and v0 >= 0 and v1 <= 1 else ("OUT" if u1 < 0 or u0 > 1 or v1 < 0 or v0 > 1 or d < 0 else "CUT")
        print(f"   {k:18s} {vis:3s} x {u0:+.2f}..{u1:+.2f}  y {v0:+.2f}..{v1:+.2f}  dist {d:.2f}")
    fx = bpy.data.objects.get(c.get("focus") or "")
    if fx:
        p = world_to_camera_view(sc, cam, fx.matrix_world.translation)
        print(f"   focus {c['focus']} at ({p.x:.2f}, {p.y:.2f}) dist {p.z:.2f}")
