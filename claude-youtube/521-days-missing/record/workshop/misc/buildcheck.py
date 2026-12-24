import os, sys, time
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
import setkit as sk
t0 = time.time()
sk.reset() if hasattr(sk, "reset") else None
import house_exterior as mod
mod.build(cast=False)
print("BUILD seconds", round(time.time() - t0, 1))
nv = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
print("objects", len(bpy.data.objects), "mesh verts", nv)
big = sorted(((len(o.data.vertices), o.name) for o in bpy.data.objects if o.type == "MESH"), reverse=True)[:14]
print(big)
import house_exterior_set as st, house_exterior_far as far
print("gz house", st.gzf(0, 16), "gz road_far cam", st.gzf(*far.CAM_XY), "bench at cam", float(far.bench_z(0.0, 0.0, st)))
for nm in ("wall_front_0", "bwin_glass", "door_leaf"):
    print(nm, nm in bpy.data.objects)
import resource
print("maxrss MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
