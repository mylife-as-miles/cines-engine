"""How much cheaper 32 samples is than 128 on one frame (the basis of the 32 spp + OptiX denoise estimate): the same
frame at 1, 32 and 128 samples at 480x270 on the CPU, with the file's adaptive threshold, in one process with
persistent data. Adaptive sampling stops converged pixels early, so 128 costs less than 4x 32.

    flock /tmp/cines_render.lock <bpy python> -I scenes/anim_moves3/spp_ratio.py -- <blend> <frame> [cam_<id>]
"""
import json
import os
import sys
import time

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
blend, frame = a[0], int(a[1])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend), load_ui=False, use_scripts=True)
sc = bpy.context.scene
if len(a) > 2:
    sc.camera = bpy.data.objects[a[2]]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 270, 100
sc.cycles.device = "CPU"
sc.render.threads_mode = "AUTO"
min_k = float(sc.get("min_k", 0.0))
tmp = f"/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/m3/.ratio-{os.getpid()}.png"
res = {}
for label, f, spp in (("warm", frame - 1, 1), ("one", frame, 1), ("s32", frame, 32), ("s128", frame, 128),
                      ("same", frame, 1)):
    sc.cycles.samples = spp
    sc.cycles.adaptive_min_samples = int(round(spp * min_k))
    if sc.frame_current != f:
        sc.frame_set(f)
    sc.render.filepath = tmp
    c0 = time.process_time()
    bpy.ops.render.render(write_still=True)
    res[label] = time.process_time() - c0
os.remove(tmp)
s32, s128 = res["s32"] - res["same"], res["s128"] - res["same"]
out = dict(blend=blend, frame=frame, cam=a[2] if len(a) > 2 else None, cpu=res, sampling_32=s32, sampling_128=s128,
           ratio=s128 / max(1e-6, s32), threshold=sc.cycles.adaptive_threshold)
print("RATIO " + json.dumps(out), flush=True)
