import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import beyond_rig as br
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    h, arm, meshes = br.load(f, "x")
    from mathutils import Matrix
    nonid = [(pb.name, round((pb.matrix_basis - Matrix.Identity(4)).to_quaternion().angle if False else max(abs(v) for row in (pb.matrix_basis - Matrix.Identity(4)) for v in row),3)) for pb in arm.pose.bones]
    big = [n for n in nonid if n[1] > 1e-3]
    print(os.path.basename(f), "posed bones:", len(big), big[:8])
