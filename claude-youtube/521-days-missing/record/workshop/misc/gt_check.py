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
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
TOP = gt.TOP


def px(p):
    q = world_to_camera_view(sc, sc.camera, Vector(p))
    return (round(q.x, 3), round(1 - q.y, 3), round(q.z, 3))


def bbox_px(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    pts = [px(ev.matrix_world @ v.co) for v in ev.data.vertices] if ob.type == "MESH" else [px(ob.matrix_world.translation)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (round(min(xs), 3), round(max(xs), 3), round(min(ys), 3), round(max(ys), 3))


which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(gt.CAMERAS)
for n in which:
    c = gt.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=c.get("focus"), fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    gt.apply_camera(gt.which_camera())
    bpy.context.view_layer.update()
    print("==", n)
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_camera
           and not o.name.startswith(("floor", "lamp_haze", "table_"))]
    for o in vis:
        print("  ", o.name, bbox_px(o))
    if n in ("ring", "two", "top", "ring_out"):
        print("   table_top", bbox_px(bpy.data.objects["table_top"]))
    if n == "shadow":
        po = gt.slot(gt.ODD)
        u = po.normalized()
        print("   odd base", px((po.x, po.y, TOP)), "wrong shadow tip", px((po.x - u.x * 0.045, po.y - u.y * 0.045, TOP)))
        for j in (3, 5):
            pj = gt.slot(j)
            uj = pj.normalized()
            print(f"   slot {j} base", px((pj.x, pj.y, TOP)), "shadow tip", px((pj.x + uj.x * 0.045, pj.y + uj.y * 0.045, TOP)))
    if n.startswith("chain") and "matte" not in n:
        md = gt.frame_metadata(n, sc, (1280, 720))
        for p in md["pieces"]:
            print("   ", p["word"], p["base_center_px"], p["top_px"], p["word_anchor_px"])
    if n == "two":
        md = gt.frame_metadata(n, sc, (1280, 720))
        for p in md["pawns"]:
            print("   ", p["object"], p["base_center_px"], p["head_center_px"])
gh = bpy.data.objects["hidden_role_shadow"]
xs = [v.co for v in gh.data.vertices]
print("ghost z range", round(min(v.z for v in xs) - TOP, 4), round(max(v.z for v in xs) - TOP, 4),
      "xy", round(min(v.x for v in xs), 3), round(max(v.x for v in xs), 3), round(min(v.y for v in xs), 3), round(max(v.y for v in xs), 3))
for cname in ("not the table", "the table", "not the odd pawn", "no ghost", "rim 1"):
    co = bpy.data.collections[cname]
    print(cname, [(o.name) for o in co.objects], [e.light_linking.link_state for e in co.collection_objects])
