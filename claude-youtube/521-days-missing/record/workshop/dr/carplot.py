import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
import numpy as np
import setkit as sk
sk.reset()
import desert_road_mats as mt
import desert_road_cars as cars
mt.materials()
out = {}
for kind in ("patrol", "suv"):
    h = cars.vehicle("c_" + kind, kind)
    dg = bpy.context.evaluated_depsgraph_get()
    polys = []
    for o in cars.REG[h.name]["parts"]:
        if o.type not in ("MESH", "CURVE") or "archcut" in o.name:
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        V = np.array([(mw @ v.co)[:] for v in me.vertices])
        for p in me.polygons:
            mname = oe.material_slots[p.material_index].material.name if oe.material_slots else "?"
            polys.append((V[list(p.vertices)], mname, (mw.to_3x3() @ p.normal)[:]))
        oe.to_mesh_clear()
    out[kind] = polys
import pickle
pickle.dump(out, open("$WORK/dr/cars.pkl", "wb"))
print("ok", {k: len(v) for k, v in out.items()})
