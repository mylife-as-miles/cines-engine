"""What each new camera name switches (dev stage, no render): names.py <asked names> ; env CAR may contradict them"""
import os, sys
S, RT = os.environ["S"], os.environ["ROOT"]; D = S + "/dev"
names = sys.argv[1]
sys.path[:0] = [D + "/scenes/stages", RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit"]
sys.argv = ["x", "--", "lake_town", names, "x"]
import bpy, setkit as sk
sk.reset()
import lake_town as lt
assert lt.__file__.startswith(D)
lt.build()
sc = bpy.context.scene
for n in names.split(","):
    c = lt.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    f = c.get("focus"); f = f if f and f in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=f, fstop=c.get("fstop", 4.0), clip_end=c["clip_end"]); cam["stage_camera"] = n
    o = sk.plate_optics(n, sc, (3840, 2160)); o["blur"] = bool(cam.data.dof.use_dof)          # as scenes/depth.py reads them
    lt.apply_camera(lt.which_camera())
    cols = {k.name: not k.hide_render for k in sc.collection.children}; lays = bpy.context.view_layer.layer_collection.children
    r = sc.render
    print("NAME", n, "| suv", cols.get("suv", "not built"), "| quad", cols.get("quad", "not built"), "| town seen", ("aerial" in lays and not lays["aerial"].indirect_only and cols["aerial"]), "| clear film", r.film_transparent, "| border", r.use_border,
          "| optics", o["focus_m"], o["fstop"], o["blur"], "| dof", cam.data.dof.use_dof, round(cam.data.dof.focus_distance, 3), round(cam.data.dof.aperture_fstop, 2),
          "| lamps", {l["name"]: round(l["ob"].data.energy, 3) for l in lt.g.LIGHTS if l["name"].startswith(("quad", "first"))}, flush=True)
