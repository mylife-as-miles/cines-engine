"""Build the house_exterior stage (no render) and project key points into each camera at 1280x720."""
import os, sys, time
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit")); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t = time.time()
sk.reset()
import house_exterior as hx
hx.build(cast=False)
print("BUILD", round(time.time() - t, 1), "s, objects", len(bpy.data.objects))
nv = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
print("VERTS", nv)
st = hx.st
P = {
 "house_lf_ground": (st.HX0, st.HY0, 0), "house_rf_ground": (st.HX1, st.HY0, 0),
 "house_lb_ground": (st.HX0, st.HY1, 0), "house_rb_ground": (st.HX1, st.HY1, 0),
 "ridge_l": (st.HX0, st.RIDGE_Y, st.RIDGE), "ridge_r": (st.HX1, st.RIDGE_Y, st.RIDGE),
 "eave_lf": (st.HX0, st.HY0, st.EAVE), "eave_rf": (st.HX1, st.HY0, st.EAVE),
 "bwin_c": ((st.BWIN[0]+st.BWIN[1])/2, st.HY0, (st.BWIN[2]+st.BWIN[3])/2),
 "door_c": (-2.0, st.HY0, 1.77), "door_top": (-2.0, st.HY0, 2.78), "door_bot": (-2.0, st.HY0, 0.75),
 "porch_post_l": (-3.15, 10.6, 1.5), "porch_post_r": (-0.85, 10.6, 1.5),
 "step_front": (-2.0, 10.15, 0.0), "win0_r": (1.7, st.HY0, 1.8),
 "car": (st.CAR[0], st.CAR[1], 1.0), "lamp_head": (21.0, 2.75, 7.1), "pole_-26_top": (-26, 5.4, 9.8),
 "far_a": (-62, 22, 2), "far_c": (80, 44, 2), "far_e": (-30, -38, 2),
}
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
for n, c in hx.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    cam["stage_camera"] = n
    hx.apply_camera(n)
    bpy.context.view_layer.update()
    print("==", n, c["loc"], "lens", c.get("lens"), "shift", c.get("shift_y"))
    for k, p in P.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        if v.z > 0 and -0.1 < v.x < 1.1 and -0.1 < v.y < 1.1:
            print(f"   {k:16s} px ({v.x*1280:7.1f}, {(1-v.y)*720:6.1f})  dist {v.z:7.1f}")
    # horizon (level far point straight ahead)
    import math
    d = Vector(c["aim"]) - Vector(c["loc"]); d.z = 0; d.normalize()
    hp = Vector(c["loc"]) + d * 5000.0
    v = world_to_camera_view(sc, cam, hp)
    print(f"   horizon y {(1-v.y)*720:6.1f}")
