import sys
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/stages",R,R+"/../../noir-kit"]
import bpy, numpy as np, setkit as sk, cast_link
sk.reset(); who=cast_link.place("teen","sit_floor",loc=(0,0,0),turn_deg=0)
for o in who.objects: print(o.name,o.type,len(o.vertex_groups) if o.type=="MESH" else "", [m.type for m in o.modifiers][:8], len(getattr(o.data,"materials",[])))
b=next(o for o in who.objects if "body" in o.name.lower())
print([g.name for g in b.vertex_groups][:80]); print([m.name for m in b.data.materials]); print(b.data.shape_keys)
