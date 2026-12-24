"""Projection-only check of the game table cameras (no render): builds the set, then for each camera prints the
pixel boxes of visible meshes, flags edge cuts and pawn overlaps."""
import os
import sys
import time

FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(FILM, "..", "noir-kit"))
sys.path.insert(0, os.path.join(FILM, "scenes"))
sys.path.insert(0, os.path.join(FILM, "scenes", "stages"))
import bpy  # noqa
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import setkit as sk

sk.reset()
t0 = time.time()
import game_table as gt
gt.build(cast=False)
print("build", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))
sc = bpy.context.scene
W, H = 1280, 720
sc.render.resolution_x, sc.render.resolution_y = W, H
TOP = gt.TOP
dg = None


def px(p):
    q = world_to_camera_view(sc, sc.camera, Vector(p))
    return (q.x * W, (1 - q.y) * H, q.z)


def bbox(ob):
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pts = [px(ev.matrix_world @ v.co) for v in ev.data.vertices]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(p[2] for p in pts)


which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(gt.CAMERAS)
for n in which:
    c = gt.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=c.get("focus"), fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    gt.apply_camera(gt.which_camera())
    bpy.context.view_layer.update()
    print("==", n, "loc", c["loc"], "aim", c["aim"], "lens", c.get("lens"))
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_camera
           and not o.name.startswith(("floor", "lamp_haze", "table_", "haze"))]
    boxes = {}
    for o in vis:
        b = bbox(o)
        if b[1] < 0 or b[0] > W or b[3] < 0 or b[2] > H:
            continue
        cut = b[0] < 0 or b[1] > W or b[2] < 0 or b[3] > H
        boxes[o.name] = b
        print(f"   {o.name:22s} x {b[0]:7.1f}-{b[1]:7.1f}  y {b[2]:6.1f}-{b[3]:6.1f}  d {b[4]:.3f}" + ("  CUT" if cut else ""))
    pw = [k for k in boxes if k.startswith(("pawn_", "two_", "loner", "chain_"))]
    for i, a in enumerate(pw):
        for b_ in pw[i + 1:]:
            A, B = boxes[a], boxes[b_]
            ox = min(A[1], B[1]) - max(A[0], B[0])
            oy = min(A[3], B[3]) - max(A[2], B[2])
            if ox > -4 and oy > -4:
                print(f"   OVERLAP {a} / {b_}: x {ox:.1f} y {oy:.1f}")
    tb = bbox(bpy.data.objects["table_top"])
    print(f"   table_top x {tb[0]:.0f}-{tb[1]:.0f} y {tb[2]:.0f}-{tb[3]:.0f}")
    if n == "ring":
        for nm in ("lamp_cord", "lamp_shade_outer", "lamp_bulb"):
            b = bbox(bpy.data.objects[nm])
            print(f"   {nm} x {b[0]:.0f}-{b[1]:.0f} y {b[2]:.0f}-{b[3]:.0f}")
        print("   centre", [round(v) for v in px((0, 0, TOP))[:2]], "bulb", [round(v) for v in px(gt.BULB)[:2]],
              "cord top", [round(v) for v in px((0, 0, TOP + 0.8))[:2]])
    if n == "shadow":
        po = gt.slot(gt.ODD)
        u = po.normalized()
        print("   odd base", [round(v) for v in px((po.x, po.y, TOP))[:2]], "wrong shadow tip",
              [round(v) for v in px(po - u * 0.04 + Vector((0, 0, TOP)))[:2]], "pool centre",
              [round(v) for v in px((0, 0, TOP))[:2]])
        for j in (gt.ODD - 1, gt.ODD + 1):
            pj = gt.slot(j)
            uj = pj.normalized()
            print(f"   slot {j} base", [round(v) for v in px((pj.x, pj.y, TOP))[:2]], "shadow tip",
                  [round(v) for v in px(pj + uj * 0.04 + Vector((0, 0, TOP)))[:2]])
        f = bpy.data.objects["shadow_focus"]
        fd = -(sc.camera.matrix_world.inverted() @ f.location).z
        for nm in (f"pawn_{gt.ODD - 1}", f"pawn_{gt.ODD}", f"pawn_{gt.ODD + 1}"):
            o = bpy.data.objects[nm]
            d = -(sc.camera.matrix_world.inverted() @ (o.location + Vector((0, 0, 0.02)))).z
            print(f"   depth {nm} {d:.3f} (focus {fd:.3f}, off {d - fd:+.3f})")
    if n.startswith("chain") and "matte" not in n:
        md = gt.frame_metadata(n, sc, (W, H))
        for p in md["pieces"]:
            print("   ", p["word"], p["base_center_px"], p["top_px"], p["word_anchor_px"])
    if n == "two":
        md = gt.frame_metadata(n, sc, (W, H))
        for p in md["pawns"]:
            print("   ", p["object"], p["base_center_px"], p["head_center_px"], p["base_edge_facing_other_px"])
        for nm in ("two_girl", "two_other"):
            o = bpy.data.objects[nm]
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            zs = [(ev.matrix_world @ v.co).z - TOP for v in ev.data.vertices]
            print(f"   {nm} lowest {min(zs) * 1000:.2f} mm, rot {[round(a, 3) for a in o.rotation_euler]}")
print("joint y", gt.JOINT_Y, "pair segment", [tuple(round(v, 4) for v in p[:2]) for p in gt.PAIR_AT])
