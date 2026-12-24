"""Diagnose Dawn's seated pose: per mesh, the lowest point under the hips and the soles (no render)."""
import sys

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, ROOT + "/../../noir-kit")
sys.path.insert(0, ROOT)
sys.path.insert(0, ROOT + "/stages")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import rigged  # noqa: E402
import setkit as sk  # noqa: E402

sk.reset()
import departure_gate as dg  # noqa: E402

d = dg.dawn()
rig = rigged.rig_of(d)
for thigh, shin in ((90, 0), (84, 8)):
    rigged.pose_figure(d, dg.UPPER)
    dg.lap_hands(d)
    dg.sit_legs(d, thigh, shin)
    bpy.context.view_layer.update()
    pb = rig.pose.bones
    hip = sum((rig.matrix_world @ pb[f"thigh_fk.{k}"].head for k in "LR"), Vector()) / 2
    knee = rig.matrix_world @ pb["shin_fk.L"].head
    ankle = rig.matrix_world @ pb["foot_fk.L"].head
    print(f"DIAG thigh {thigh} shin {shin}: hip {tuple(round(v, 3) for v in hip)} knee {tuple(round(v, 3) for v in knee)} "
          f"ankle {tuple(round(v, 3) for v in ankle)}")
    dgph = bpy.context.evaluated_depsgraph_get()
    for o in [d] + list(d.children_recursive):
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dgph)
        me = ev.to_mesh()
        pts = [o.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        seat = [p for p in pts if hip.y - 0.12 < p.y < hip.y + 0.25 and abs(p.x - hip.x) < 0.24 and p.z < hip.z]
        sole = [p for p in pts if p.y < hip.y - 0.3]
        s_lo = min(seat, key=lambda p: p.z) if seat else None
        f_lo = min(sole, key=lambda p: p.z) if sole else None
        print(f"DIAG   {o.name:32s} seat-low {tuple(round(v, 3) for v in s_lo) if s_lo else '-'} "
              f"sole-low {tuple(round(v, 3) for v in f_lo) if f_lo else '-'}")
