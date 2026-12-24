"""Dry build of relay_void: no render. Checks geometry, grounding, and projects the cameras."""
import os, sys, json
FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(FILM, "..", "noir-kit"))
sys.path.insert(0, os.path.join(FILM, "scenes"))
sys.path.insert(0, os.path.join(FILM, "scenes", "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import relay_void as rv
rv.build(cast=False)
sc = bpy.context.scene
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def bbox(names):
    lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(o.name.startswith(n) for n in names): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        for v in me.vertices:
            p = o.matrix_world @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        ev.to_mesh_clear()
    return [round(c,4) for c in lo], [round(c,4) for c in hi]
for grp in (["phone_body","screen_phone"], ["headset_"], ["handset_"], ["base_shell","base_well","base_pin"], ["base_cord"], ["line_0"],["line_1"],["line_2"]):
    print("BBOX", grp, bbox(grp))
lap = [o.name for o in bpy.data.objects if o.type=="MESH" and o.parent and o.parent.name.startswith("laptop")]
lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
h = bpy.data.objects["laptop"]
for o in h.children_recursive:
    if o.type!="MESH": continue
    for c in o.bound_box:
        p = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
print("BBOX laptop", [round(c,3) for c in lo], [round(c,3) for c in hi])
scr = bpy.data.objects["screen_laptop"]
print("screen_laptop centre", [round(c,3) for c in scr.matrix_world.translation], "normal", [round(c,3) for c in (scr.matrix_world.to_3x3() @ Vector((0,0,1)))])
res = (1280, 720)
for n, c in rv.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c.get("focus"), fstop=c["fstop"])
    cam["stage_camera"] = n
    bpy.context.view_layer.update()
    md = rv.frame_metadata(n, sc, res)
    if md and n in ("line_1111", "laptop"):
        print("META", n, json.dumps({k: md[k] for k in ("corners", "in_frame")}))
        if "sidecars" in md:
            for w in md["sidecars"]["words"]["words"]:
                print("  WORD", w["word"], w["pool_centre_px"], w["near_rim_px"], w["word_px"], w["max_width_px"], w["depth_m"])
            print("  LINE", md["sidecars"]["words"]["line_px"])
for m in rv.MASKS:
    print(m, [rv.seg_lit(m, k) for k in range(3)])
