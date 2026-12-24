import bpy, sys
import numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
M = arm.matrix_world
for b in ("pelvis", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "foot_r", "upperarm_l", "lowerarm_l", "hand_l", "middle_01_l", "upperarm_r", "hand_r", "neck_01", "head"):
    pb = arm.pose.bones.get(b)
    if pb: print(b, [round(v, 3) for v in (M @ pb.head)])
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == "MESH" and any(k in o.name for k in ("hoodie", "trousers", "shoes", "body")):
        e = o.evaluated_get(dg); me = e.to_mesh()
        P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
        P = (np.array(e.matrix_world) @ np.c_[P, np.ones(len(P))].T).T[:, :3]
        print(o.name, len(P), "x", P[:, 0].min().round(3), P[:, 0].max().round(3), "y", P[:, 1].min().round(3), P[:, 1].max().round(3), "z", P[:, 2].min().round(3), P[:, 2].max().round(3))
        if "hoodie" in o.name or "trousers" in o.name:
            for z in (0.70, 0.78, 0.86, 0.94):
                q = P[np.abs(P[:, 2] - z) < 0.015]
                if len(q): print("   z", z, "x", q[:, 0].min().round(3), q[:, 0].max().round(3))
