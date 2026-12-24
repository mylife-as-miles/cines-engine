import os, sys, time
STAGES = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy, setkit as sk
sk.reset()
import girl_room_set as st, girl_room_props as pr
st.materials(); pr.props_materials(); st.shell(); st.rug(); st.desk()
chair, parts = st.chair()
pack = pr.backpack()
t = time.time()
j = pr.jacket(parts + [bpy.data.objects["chair_seat"]], extra=[pack[0]])
print("jacket sim", round(time.time() - t, 1))
me = j.data
uv = me.uv_layers[0].data
vuv = {}
for poly in me.polygons:
    for li in poly.loop_indices:
        vuv[me.loops[li].vertex_index] = tuple(uv[li].uv)
import collections
buck = collections.defaultdict(list)
for i, v in enumerate(me.vertices):
    u, vv = vuv[i]
    p = j.matrix_world @ v.co
    key = ("sleeve" if abs(u) > 0.25 else "body", round(vv, 1) if abs(u) <= 0.25 else round(u, 1))
    buck[key].append(p)
for k in sorted(buck):
    ps = buck[k]
    print(k, "n", len(ps), "y", round(min(p.y for p in ps), 3), round(max(p.y for p in ps), 3), "z", round(min(p.z for p in ps), 3), round(max(p.z for p in ps), 3))
rail = bpy.data.objects["chair_toprail"]
print("rail top", tuple(round(c, 3) for c in rail.matrix_world.translation))
