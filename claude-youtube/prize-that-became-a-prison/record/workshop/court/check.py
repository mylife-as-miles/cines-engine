import os, sys, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(P, "..", "..", "noir-kit"))
sys.path.insert(0, P)
sys.path.insert(0, os.path.join(P, "stages"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
cast = "--nocast" not in sys.argv
cams = [a for a in sys.argv[sys.argv.index("--") + 1:] if not a.startswith("--")] if "--" in sys.argv else []
sk.reset()
import courtroom as mod
st = mod.st
mod.build(cast=cast)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
PTS = {
 "cap_L_end": (-3.3, 4.275, 1.27), "cap_c_L": (-1.05, 4.155, 1.274), "cap_c_0": (0, 4.155, 1.274), "cap_c_R": (1.05, 4.155, 1.274),
 "cap_R_end": (3.3, 4.275, 1.27), "fascia_bot_0": (0, 4.18, 0.1), "fascia_bot_R": (3.0, 4.3, 0.1),
 "chair0_top": (st.CHAIR_X[0], st.CHAIR_Y, 1.81), "chair1_top": (0, st.CHAIR_Y, 1.89), "chair2_top": (st.CHAIR_X[2], st.CHAIR_Y, 1.81),
 "chair2_arm": (st.CHAIR_X[2] + 0.3, st.CHAIR_Y - 0.1, 1.12),
 "mic0": (st.CHAIR_X[0] + 0.1, st.BENCH_Y + 0.45, st.DESK_Z + 0.4), "mic1": (0.1, st.BENCH_Y + 0.45, st.DESK_Z + 0.4),
 "mic2": (st.CHAIR_X[2] + 0.1, st.BENCH_Y + 0.45, st.DESK_Z + 0.4),
 "niche_top": (0, 6.9, 3.62 + 0.69), "niche_bot": (0, 6.9, 3.62 - 0.69), "niche_L": (-0.69, 6.9, 3.62), "niche_R": (0.69, 6.9, 3.62),
 "dawn_head": (mod.DAWN[0], mod.DAWN[1], 1.72), "dawn_feet": (mod.DAWN[0], mod.DAWN[1], 0.1),
 "clerk_L": (st.CLERK[0] - 0.8, st.CLERK[1] - 0.35, 0.76), "clerk_R": (st.CLERK[0] + 0.8, st.CLERK[1] - 0.35, 0.76),
 "monitor_top": (st.CLERK[0] - 0.42, st.CLERK[1] + 0.08, 0.76 + 0.55),
 "ceil_panel_54n": (0, 4.8, 5.59), "ceil_panel_34": (0, 3.4, 5.6), "runner_near": (0, -6.9, 0.0), "clerk_mon": (1.7, 3.2, 1.14), "win_r_26": (5.6, 2.05, 4.95), "win_r_26b": (5.6, 2.05, 3.0), "win_r_54": (5.6, 4.85, 4.95),
}
for n, c in mod.CAMERAS.items():
    if cams and n not in cams:
        continue
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    cam = sc.camera
    out = []
    for k, p in PTS.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        if v.z > 0 and -0.1 < v.x < 1.1 and -0.1 < v.y < 1.1:
            out.append(f"{k}=({v.x*1280:.0f},{(1-v.y)*720:.0f})")
    print("PROJ", n, " ".join(out), flush=True)
