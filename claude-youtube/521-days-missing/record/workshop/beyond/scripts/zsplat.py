"""Zoomed splat of a saved cast blend: objects in their material colours. args: blend out cid yaw pitch cx cy cz zoom [w h] [bone]"""
import sys, os, bpy, numpy as np
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import preview as pv
a = sys.argv[sys.argv.index("--") + 1:]
blend, out, cid = a[0], a[1], a[2]
yaw, pitch, cx, cy, cz, zoom = map(float, a[3:9])
size = (int(a[9]), int(a[10])) if len(a) > 10 else (600, 600)
bpy.ops.wm.open_mainfile(filepath=blend)
objs, cols = [], {}
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVES") or not (o.name.startswith(cid) or o.get("cast_prop")):
        continue
    if o.hide_render:
        continue
    objs.append(o)
    m = o.active_material
    c = (0.6, 0.6, 0.6)
    if m and m.node_tree:
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p:
            c = tuple(min(1, 0.15 + x ** (1 / 2.2)) for x in p.inputs[0].default_value[:3])
    if "body" in o.name:
        c = (0.85, 0.7, 0.62)
    if "hair" in o.name.lower() and "cap" not in o.name:
        c = (0.35, 0.22, 0.12)
    if o.name.endswith("_cap"):
        c = (0.1, 0.25, 0.6)
    cols[o.name] = c
pv.splat(objs, out, yaw=yaw, pitch=pitch, colors=cols, zoom=zoom, center_world=(cx, cy, cz), size=size)
print("SPLAT", out)
