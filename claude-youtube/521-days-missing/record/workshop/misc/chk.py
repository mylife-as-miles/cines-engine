import sys, os
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit")); sys.path.insert(0, os.path.join(ROOT, "scenes")); sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
import bpy
import setkit as sk
sk.reset()
import courtroom as mod
mod.build(cast=False)
ch = bpy.data.objects["judge-chair"]
for o in ch.children_recursive:
    if o.type == "MESH":
        print("CHK", o.name, [s.material.name for s in o.material_slots], tuple(round(v,3) for v in o.dimensions))
for n in ("haze", "haze_high"):
    o = bpy.data.objects[n]; print("CHK", n, tuple(round(v,2) for v in o.location), tuple(round(v,2) for v in o.dimensions))
print("CHK lights", {k: round(v.data.energy,1) for k, v in __import__("courtroom_set").LIGHTS.items() if not k.startswith("can")})
print("CHK objects", len(bpy.data.objects))
