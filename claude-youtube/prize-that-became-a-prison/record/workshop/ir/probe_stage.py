"""Build the stage (no render), run each camera's setup, and print where key things land in each frame."""
import sys, os, time, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
cast = "--nocast" not in sys.argv
cams = [a for a in sys.argv[sys.argv.index("--") + 1:] if not a.startswith("--")] if "--" in sys.argv else []
t0 = time.time()
sk.reset()
import inspection_room as ir
ir.build(cast=cast)
print("BUILD", round(time.time() - t0, 1))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
def px(p):
    c = world_to_camera_view(sc, sc.camera, Vector(p))
    return (round(c.x * 1280), round((1 - c.y) * 720), round(c.z, 2))
def bb(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    q = [px(p) for p in pts if True]
    xs = [a for a, b, z in q]; ys = [b for a, b, z in q]
    return (min(xs), max(xs), min(ys), max(ys))
for hn, h in ir._STATE["holders"].items(): print("HOLDER", hn, tuple(round(c,3) for c in h.location))
for n in (cams or list(ir.CAMERAS)):
    c = ir.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    ir.apply_camera(n)
    bpy.context.view_layer.update()
    print("==", n)
    groups = {}
    for name, h in ir._STATE["props"].items():
        if not h.children_recursive[0].hide_render:
            groups[name] = [o for o in h.children_recursive if o.type == "MESH"]
    if cast and c.get("cast", True):
        for hn, h in ir._STATE["holders"].items():
            groups[hn] = [o for o in h.children_recursive if o.type == "MESH" and not o.name.endswith(("_eye0", "_eye1"))]
            print(f"   {hn} eyes px {px(ir.eye_centre(h))} z {ir.eye_centre(h).z:.3f}")
    sp = ir._STATE["scanner"]
    groups["scanner"] = [o for o in sp["holder"].children_recursive if o.type == "MESH"]
    groups["conveyor+"] = [o for o in sp["parts"] if o.type == "MESH"]
    groups["monitor"] = [sp["screen"]]
    for k in ("troffer_bench_lens", "door_glass", "luggage_tag", "luggage_tag_twine", "bench_top", "bin_body", "stack_tray0"):
        o = bpy.data.objects.get(k)
        if o: groups[k] = [o]
    for k, objs in groups.items():
        print(f"   {k:20s} {bb(objs)}")
    if n == "tag":
        case = ir._STATE["props"]["dawn-suitcase"]
        F = ir._case_frame()
        for lab, p in (("lid_front_edge_mid", (0.10, -0.012, 0.49)), ("left_pull", (0.1, -0.13, 0.42)), ("left_pull_hi", (0.09, -0.11, 0.45)), ("centre_pulls", (0.078, 0.0, 0.51)), ("centre_pulls_r", (0.08, 0.028, 0.51)), ("grip_peak", (-0.045, -0.012, 0.551)), ("tube_top", (-0.09, -0.15, 0.655))):
            print("   ", lab, px(F @ Vector(p)))
print("TOTAL", round(time.time() - t0, 1))
