"""Splat the head from a film camera: body split by region colour, hair cards opaque (or alpha-culled)."""
import sys, os, math, bpy, numpy as np
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import preview as pv
import tailor as tl
argv = sys.argv[sys.argv.index("--") + 1:]
blend, out, yaw, pitch, cx, cy, cz = argv[0], argv[1], *map(float, argv[2:7])
zoom = float(argv[7]) if len(argv) > 7 else 4.0
bpy.ops.wm.open_mainfile(filepath=blend)
cid = os.path.basename(blend).split("-")[0]
body = bpy.data.objects[f"{cid}_Fitted_body"]
arm = body.parent if body.parent and body.parent.type == "ARMATURE" else [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
# body split into region objects (evaluated, posed)
dg = bpy.context.evaluated_depsgraph_get()
names = {g.index: g.name for g in body.vertex_groups}
reg = []
for v in body.data.vertices:
    gs = sorted(((g.weight, names[g.group]) for g in v.groups), reverse=True)
    reg.append(tl._region(gs[0][1]) if gs else "torso")
reg = np.array(reg)
ev = body.evaluated_get(dg); me = ev.to_mesh()
co = np.array([body.matrix_world @ v.co for v in me.vertices])
polys = [tuple(p.vertices) for p in me.polygons]
ev.to_mesh_clear()
cols = {"head": (0.95, 0.3, 0.3), "neck": (0.3, 0.9, 0.3)}
objs = []
colors = {}
for r in ("head", "neck", "torso"):
    ps = [p for p in polys if all(reg[i] == r if r != "torso" else reg[i] not in ("head", "neck") for i in p)]
    m = bpy.data.meshes.new("_r_" + r); m.from_pydata([tuple(c) for c in co], [], ps); m.update()
    o = bpy.data.objects.new("_r_" + r, m); bpy.context.scene.collection.objects.link(o)
    objs.append(o); colors[o.name] = cols.get(r, (0.3, 0.3, 0.9))
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.name.startswith(cid) and o != body and "hair" in o.name.lower() or o.name.endswith("_cap") or "Hood" in o.name or "hoodie" in o.name.lower():
        if o.type == "MESH" and "brow" in o.name.lower():
            continue
        objs.append(o); colors[o.name] = (0.35, 0.22, 0.12) if "hair" in o.name.lower() else (0.6, 0.6, 0.6)
print("objs", [o.name for o in objs])
pv.splat(objs, out, yaw=yaw, pitch=pitch, colors=colors, zoom=zoom, center_world=(cx, cy, cz), size=(600, 600))
