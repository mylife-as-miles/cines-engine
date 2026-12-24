import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import props
h = props.load("dawn-suitcase", size=0.66, axis="z")
for img in bpy.data.images:
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32); img.pixels.foreach_get(px)
    print("IMGPX", img.name[:8], img.colorspace_settings.name, px.reshape(-1, 4)[:, :3].mean(0).round(3))
m = bpy.data.materials[0]
for l in m.node_tree.links:
    print("LINK", l.from_node.type, l.from_socket.name, "->", l.to_node.type, l.to_socket.name)
for n in m.node_tree.nodes:
    if n.type == "HUE_SAT": print("HSV", [(i.name, i.default_value if not hasattr(i.default_value, '__len__') else tuple(i.default_value)) for i in n.inputs])
ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
uv = np.empty(len(ob.data.loops) * 2, dtype=np.float32); ob.data.uv_layers[0].data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2); print("UV pct", np.percentile(uv, [1, 25, 50, 75, 99], axis=0).round(3).tolist())
