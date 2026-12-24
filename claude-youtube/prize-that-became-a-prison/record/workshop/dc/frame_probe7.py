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
 "chair": {"shade_top": (0, 15.55, st.PEND_Z + 0.24), "bulb": (0, 15.55, st.PEND_Z + 0.1), "shade_rim_L": (-0.2, 15.55, st.PEND_Z), "shade_rim_R": (0.2, 15.55, st.PEND_Z),
           "env": (dc.ENVELOPE[0], dc.ENVELOPE[1], st.TOP), "chair_top": (dc.CHAIR[0], dc.CHAIR[1] + 0.2, 0.82),
           "chair_foot": (dc.CHAIR[0] + 0.25, dc.CHAIR[1] + 0.2, 0.0), "table_nearL": (-0.55, 15.2, st.TOP), "table_nearR": (0.55, 15.2, st.TOP),
           "table_farL": (-0.55, 15.9, st.TOP), "clock": (-1.05, st.RY1, 1.98), "backdoor_top": (st.BD_X, st.RY1, 2.1), "backdoor_L": (st.BD_X - 0.46, st.RY1, 1.0)},
 "door": {"win_tl": (1.30, 7.42, 1.71), "win_br": (1.30, 7.78, 1.29), "hinge_top": (1.25, 8.1, 1.7), "hatch": (1.06, 7.6, 0.95), "frame_edge_far": (1.25, 8.17, 1.5), "frame_edge_near": (1.25, 7.03, 1.5)},
 "corridor": {"drain": (st.DRAIN[0], st.DRAIN[1], 0), "far_door_top": (0, st.Y1, 2.1), "far_door_bot": (0, st.Y1, 0), "fit1_near_end": (0, 2.35, st.H - 0.06), "fit0_far_end": (0, 1.25, st.H - 0.06), "end_wall_L": (-st.XW, st.Y1, 1.0)},
}
E = (-0.07, 15.69, 0.742)
cands = {
 "V1": dict(loc=(0.25, 15.0, 1.12), aim=(-0.03, 15.82, 0.78), lens=40, shift=(0, 0.0)),
 "V2": dict(loc=(0.32, 14.95, 1.05), aim=(-0.02, 15.85, 0.8), lens=45, shift=(0, 0.0)),
 "V3": dict(loc=(0.18, 15.08, 1.2), aim=(-0.04, 15.85, 0.76), lens=38, shift=(0, 0.04)),
 "V4": dict(loc=(0.4, 15.0, 0.98), aim=(-0.02, 15.85, 0.82), lens=50, shift=(0, 0.0)),
}
W, D = 0.229, 0.162
import math
a = math.radians(13.0)
def env(u, w):
    return (E[0] + u * math.cos(a) - w * math.sin(a), E[1] + u * math.sin(a) + w * math.cos(a), E[2])
ep = {"env_c": E, "env_fl": env(-W/2, -D/2), "env_fr": env(W/2, -D/2), "env_bl": env(-W/2, D/2), "env_br": env(W/2, D/2),
      "chair_top": (0.07, 16.45, 0.82), "chair_seat_front": (0.07, 16.02, 0.43), "table_far_edge": (-0.07, 15.9, 0.74), "bulb": (0, 15.55, 1.56), "rim_near": (0.0, 15.35, 1.46)}
for k, v in cands.items():
    dc.CAMERAS["chair_" + k] = v
    pts["chair_" + k] = ep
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
