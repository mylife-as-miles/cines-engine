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
dgp = bpy.context.evaluated_depsgraph_get()
for o in [d] + list(d.children_recursive):
    if o.type != "MESH":
        continue
    ev = o.evaluated_get(dgp)
    me = ev.to_mesh()
    zs = [(o.matrix_world @ v.co).z for v in me.vertices]
    print("OBJ", o.name, "verts", len(me.vertices), "zmin", round(min(zs), 3) if zs else None, "zmax", round(max(zs), 3) if zs else None)
    ev.to_mesh_clear()
cam = Vector(dg.CAMERAS["seated"]["loc"])
rig = __import__("rigged").rig_of(d)
pb = rig.pose.bones
mw = rig.matrix_world
for k in "LR":
    a, b = mw @ pb[f"shin_fk.{k}"].head, mw @ pb[f"shin_fk.{k}"].tail
    for t in (0.2, 0.5, 0.8):
        p = a.lerp(b, t)
        for off in (Vector((0, 0.06, 0)), Vector((0.05, 0.04, 0)), Vector((0, 0, 0))):
            q = p + off
            hit, loc, n, idx, ob, mtx = bpy.context.scene.ray_cast(dgp, cam, (q - cam).normalized())
            if not hit:
                print("SHIN", k, t, "miss"); continue
            ev = ob.evaluated_get(dgp)
            me = ev.to_mesh()
            mi = me.polygons[idx].material_index if idx < len(me.polygons) else -1
            mat = ob.material_slots[mi].material.name if 0 <= mi < len(ob.material_slots) else "?"
            ev.to_mesh_clear()
            print("SHIN", k, t, ob.name, mat, "hit z", round(loc.z, 3), "dist to target", round((loc - q).length, 3))
