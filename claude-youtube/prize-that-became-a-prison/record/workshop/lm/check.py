"""Build the stage without rendering; project key points into each camera; report."""
import sys, os, time
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, os.path.dirname(STAGES))
sys.path.insert(0, STAGES)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
cast = "--cast" in sys.argv
t0 = time.time()
sk.reset()
import leather_market as lm
lm.build(cast=cast)
print("CHECK build", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects), flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
pts = {k: Vector(v) for k, v in {
    "bag": (lm.BX, lm.BY, lm.TOP + 0.3), "counter_front_lo": (1.3, 4.15, 0.0), "counter_far": (1.3, 5.35, 0.9),
    "lane_batten": (0.88, 5.4, 2.86), "far_post_top": (1.25, 6.75, 3.1), "highbay": (0, 25.2, 5.6),
    "awning_edge_hero": (0.42, 5.4, 2.9), "rail_bags": (1.15, 5.4, 2.3), "back_wall_mid": (3.6, 5.4, 1.8),
    "side_far_mid": (2.5, 6.7, 1.8), "side_far_top": (2.5, 6.7, 2.7), "back_top": (3.6, 6.0, 2.7),
    "floor_near": (0, -3.0, 0), "puddle_reflect": (0.3, -2.1, 0)}.items()}
if cast:
    for n, h in lm._STATE["holders"].items():
        pass
for cname, c in lm.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    if cast:
        lm.apply_camera(cname)
    out = []
    P = dict(pts)
    if cast:
        for n, h in lm._STATE["holders"].items():
            if c.get("show") and n not in c["show"]:
                continue
            P[n + "_eye"] = lm.eye_centre(h)
            P[n + "_feet"] = Vector((h.location.x, h.location.y, 0.0))
        P["fx_dawn"] = bpy.data.objects["fx_dawn"].location.copy()
    for k, p in P.items():
        v = world_to_camera_view(sc, cam, p)
        if v.z > 0 and -0.1 < v.x < 1.1 and -0.1 < v.y < 1.1:
            out.append(f"{k}=({v.x * 1280:.0f},{(1 - v.y) * 720:.0f}) d{v.z:.1f}")
        else:
            out.append(f"{k}=off({v.x:.2f},{v.y:.2f})")
    print("CHECK", cname, " | ".join(out), flush=True)
# ray from each camera to the people: blocked?
if cast:
    dg = bpy.context.evaluated_depsgraph_get()
    for cname, c in lm.CAMERAS.items():
        for n, h in lm._STATE["holders"].items():
            e = lm.eye_centre(h)
            o = Vector(c["loc"])
            d = (e - o)
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, d.normalized(), distance=d.length - 0.3)
            print("CHECK ray", cname, n, "blocked by " + ob.name if hit else "clear", flush=True)
if cast:
    lm.apply_camera("purchase")
    for n, k in (("Organiser", "R"), ("Stallholder", "L")):
        h = lm._STATE["holders"][n]
        rig = lm._rig(h)
        pb = rig.pose.bones
        mw = rig.matrix_world
        hand = pb[f"hand_fk.{k}"]
        a = (mw.to_3x3() @ (hand.tail - hand.head)).normalized()
        fb = pb[f"f_middle.01_master.{k}"]
        f = (mw.to_3x3() @ (fb.tail - fb.head)).normalized()
        nrm = (f - a * f.dot(a)).normalized()
        hv = lm._hand_verts(h, k)
        pc = sum(hv["palm"], Vector()) / len(hv["palm"])
        print(f"CHECK hand {n}.{k}: palm normal {tuple(round(c, 2) for c in nrm)}, hand axis {tuple(round(c, 2) for c in a)}, "
              f"palm centre {tuple(round(c, 3) for c in pc)}, bag top there {lm.bag_top(pc.x, pc.y):.3f}, "
              f"min palm z {min(p.z for p in hv['palm']):.3f} min finger z {min(p.z for p in hv['fingers']):.3f}", flush=True)
    for y in (4.75, 4.8, 4.85, 4.9, 4.95, 5.0, 5.05, 5.1, 5.15):
        print("CHECK bag top y", y, [round(lm.bag_top(x, y), 3) for x in (1.3, 1.35, 1.45, 1.6, 1.75, 1.85, 1.95)])
