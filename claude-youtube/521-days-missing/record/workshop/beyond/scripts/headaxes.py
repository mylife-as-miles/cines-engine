import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import beyond_rig as br
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    h, arm, meshes = br.load("/home/user/BeyondEngine/Projects/521-cast/editor/" + f, "x")
    M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
    print("AX", f, "x", np.round(M.col[0], 2), "y", np.round(M.col[1], 2), "z", np.round(M.col[2], 2))
