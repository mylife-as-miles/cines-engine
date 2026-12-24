import os, sys, json, time
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
import setkit as sk
t = time.time()
sk.reset()
import evidence_table as et
et.build(cast=False)
print("BUILD", round(time.time() - t, 1), "s", flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
for n, c in et.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=c.get("focus"), fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    bpy.context.view_layer.update()
    et.apply_camera(n)
    md = et.frame_metadata(n, sc, (1280, 720))
    print("META", n, json.dumps({k: md[k] for k in ("focus_m",)}), json.dumps([p["corners"] for p in md["pages"]]), flush=True)
# where things sit
for name in ("page_main", "page_b", "page_c", "folder_front", "pen_root", "clip_b"):
    o = bpy.data.objects.get(name)
    if o:
        print("OBJ", name, tuple(round(v, 4) for v in o.matrix_world.translation), flush=True)
