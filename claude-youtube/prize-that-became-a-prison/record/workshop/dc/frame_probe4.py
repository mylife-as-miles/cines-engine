"""Build the stage without rendering and report where key points land in each camera (u, v in 0..1, v up)."""
import sys, os, time
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import detention_corridor as dc
dc.build()
print("BUILD", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
st = dc.st
pts = {
 "chair": {"shade_top": (0, 15.15, st.PEND_Z + 0.24), "bulb": (0, 15.15, st.PEND_Z + 0.1), "shade_rim_L": (-0.2, 15.15, st.PEND_Z), "shade_rim_R": (0.2, 15.15, st.PEND_Z),
           "env": (dc.ENVELOPE[0], dc.ENVELOPE[1], st.TOP), "chair_top": (dc.CHAIR[0], dc.CHAIR[1] + 0.2, 0.82),
           "chair_foot": (dc.CHAIR[0] + 0.25, dc.CHAIR[1] + 0.2, 0.0), "table_nearL": (-0.55, 14.8, st.TOP), "table_nearR": (0.55, 14.8, st.TOP),
           "table_farL": (-0.55, 15.5, st.TOP), "clock": (-1.05, st.RY1, 1.98), "backdoor_top": (st.BD_X, st.RY1, 2.1), "backdoor_L": (st.BD_X - 0.46, st.RY1, 1.0)},
 "door": {"win_tl": (1.30, 7.42, 1.71), "win_br": (1.30, 7.78, 1.29), "hinge_top": (1.25, 8.1, 1.7), "hatch": (1.06, 7.6, 0.95), "frame_edge_far": (1.25, 8.17, 1.5), "frame_edge_near": (1.25, 7.03, 1.5)},
 "corridor": {"drain": (st.DRAIN[0], st.DRAIN[1], 0), "far_door_top": (0, st.Y1, 2.1), "far_door_bot": (0, st.Y1, 0), "fit1_near_end": (0, 2.35, st.H - 0.06), "fit0_far_end": (0, 1.25, st.H - 0.06), "end_wall_L": (-st.XW, st.Y1, 1.0)},
}
cands = {
 "I": dict(loc=(0.95, 13.45, 1.36), aim=(-0.05, 15.4, 1.05), lens=28, shift=(0, 0.1)),
 "J": dict(loc=(1.2, 13.6, 1.4), aim=(-0.1, 15.4, 1.02), lens=30, shift=(0, 0.12)),
 "K": dict(loc=(0.85, 13.4, 1.5), aim=(-0.05, 15.4, 1.0), lens=28, shift=(0, 0.12)),
 "L": dict(loc=(1.1, 13.5, 1.32), aim=(-0.05, 15.45, 1.08), lens=30, shift=(0, 0.11)),
}
for k, v in cands.items():
    dc.CAMERAS["chair_" + k] = v
    pts["chair_" + k] = pts["chair"]
for n, c in dc.CAMERAS.items():
    if n in ("corridor", "door", "chair"): continue
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    dc.apply_camera(n)
    bpy.context.view_layer.update()
    print("CAM", n)
    for k, p in pts.get(n, {}).items():
        co = world_to_camera_view(sc, cam, Vector(p))
        print(f"   {k:16s} u {co.x:6.3f} v {co.y:6.3f} depth {co.z:6.2f}")
