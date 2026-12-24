"""what does the camera see at these points: yray.py cam x,y x,y ...  (0..1 from the top left)"""
import os, sys
S, RT = os.environ["S"], os.environ["ROOT"]
cam = sys.argv[1]; pts = [tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]]
D = S + "/dev"
sys.path[:0] = [D + "/scenes/stages", RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit", S]
sys.argv = ["x", "--", "lake_town", cam, "x"]
import bpy, setkit as sk
from mathutils import Vector
sk.reset()
import lake_town as lt
lt.build()
c = lt.CAMERAS[cam]; o = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=c["fstop"], clip_end=c["clip_end"]); o["stage_camera"] = cam
lt.apply_camera(lt.which_camera())
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
fr = [o.matrix_world @ v for v in o.data.view_frame(scene=sc)]      # tr, br, bl, tl
tr, br, bl, tl = fr; O = o.matrix_world.translation
for x, y in pts:
    P = tl + (tr - tl) * x + (bl - tl) * y; d = (P - O).normalized(); q = O.copy(); seen = []
    for _ in range(9):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, q, d)
        if not ok: break
        if not ob.hide_render and not any(cc.hide_render for cc in ob.users_collection):
            seen.append((ob.name, ob.data.materials[ob.data.polygons[i].material_index].name if ob.type == "MESH" and i < len(ob.data.polygons) and ob.data.materials else "", tuple(round(v, 2) for v in loc)))
        q = loc + d * 0.002
    print("RAY", (x, y), seen[:6], flush=True)
