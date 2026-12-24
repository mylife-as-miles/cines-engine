import bpy, sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import cast_link
from mathutils import Vector
import numpy as np
for pose in ("sit_floor", "stand"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    who = cast_link.place("teen", pose)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    print("POSE", pose, "furniture", who.furniture)
    for o in who.objects:
        e = o.evaluated_get(dg)
        P = []
        if o.type == "MESH":
            v = np.empty(len(e.data.vertices)*3, np.float32); e.data.vertices.foreach_get("co", v); v = v.reshape(-1,3)
            M = np.array(o.matrix_world); P = v @ M[:3,:3].T + M[:3,3]
        elif o.type == "CURVES":
            v = np.empty(len(e.data.points)*3, np.float32); e.data.points.foreach_get("position", v); v = v.reshape(-1,3)
            M = np.array(o.matrix_world); P = v @ M[:3,:3].T + M[:3,3]
        mats = [m.name for m in o.data.materials] if hasattr(o.data, "materials") and o.data else []
        if len(P): print(f"  {o.name:28s}{o.type:8s}{len(P):8d}  min {np.round(P.min(0),3)} max {np.round(P.max(0),3)} {mats} mods {[m.type for m in o.modifiers]}")
        else: print(f"  {o.name:28s}{o.type:8s} -")
    if who.phones: print("  phone", [tuple(round(c,3) for c in x) if hasattr(x,'__len__') else x for x in who.screen_world()])
