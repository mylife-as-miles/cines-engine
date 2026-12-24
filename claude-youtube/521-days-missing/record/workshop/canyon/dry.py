import os, sys
os.environ["SEQ"] = "1"
H = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(H, "..", "..", "noir-kit")); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "stages"))
import bpy, numpy as np
import setkit as sk
sk.reset()
import canyon_river as cr
cr.build()
sc = bpy.context.scene
for n, c in cr.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    focus = c.get("focus"); focus = focus if focus and focus in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=focus, fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    cr.apply_camera(n)
    bpy.context.view_layer.update()
    md = cr.frame_metadata(n, sc, (1280, 720))
    print("CAM", n, "focus", focus, "->", None if md is None else {k: md[k] for k in md if k in ("frame_point_P", "corners", "screen_centre_px")})
    if n == "water_close":
        nd = cr.mt.M["sky_card"].node_tree.nodes if hasattr(cr, "mt") else None
import canyon_river_mats as mt
nd = mt.M["sky_card"].node_tree.nodes
print("card close", {k: round(nd[k].outputs[0].default_value, 3) for k in ("card_ax", "card_ay", "card_dx", "card_dy", "card_px", "card_py")})
print("visible land objs in close:", sum(1 for o in sc.objects if not o.hide_render and o.type == "MESH"))
