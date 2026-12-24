import fcntl, os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import departure_gate as dg
import departure_gate_set as st
st.M.clear(); st.mt.M.clear(); st.materials(); st.seats()
z = dg.seat_height(dg.SEAT[0], dg.ROW_Y)
d = dg.dawn()
dg.place_seated(d, dg.SEAT, z)
cam = Vector(dg.CAMERAS["seated"]["loc"])
dgp = bpy.context.evaluated_depsgraph_get()
import collections
for zz in (0.25, 0.45, 0.55, 0.62, 0.8, 1.0, 1.2):
    row = []
    for x in (-0.8, -0.75, -0.7, -0.65, -0.6):
        for y in (2.75, 2.95, 3.1):
            t = Vector((x, y, zz))
            hit, loc, n, idx, ob, mtx = bpy.context.scene.ray_cast(dgp, cam, (t - cam).normalized())
            if hit and ob.name.startswith("Dawn"):
                mat = ob.material_slots[ob.data.polygons[idx].material_index].material.name if ob.type == "MESH" and idx < len(ob.data.polygons) else "?"
                row.append(f"{ob.name.replace('Dawn_','')}:{mat[-28:]}")
    print("Z", zz, collections.Counter(row).most_common(4))
