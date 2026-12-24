import sys, os, importlib
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, P)
sys.path.insert(0, os.path.join(P, "stages"))
import bpy
import setkit as sk
sk.reset()
mod = importlib.import_module("detention_corridor")
mod.build(cast=False)
import detention_corridor_set as st
print("LIGHTS", sorted((n, round(o.data.energy, 1)) for n, o in st.LIGHTS.items()))
for n in ("cd6_win_night", "cd0_win_night", "near_leak", "cell_close_night", "vd_floor_wedge"):
    o = st.LIGHTS[n]
    from mathutils import Vector
    d = o.matrix_world.to_3x3() @ Vector((0, 0, -1))
    print(n, tuple(round(v, 3) for v in o.location), "dir", tuple(round(v, 3) for v in d))
print("objects", len(bpy.data.objects))
