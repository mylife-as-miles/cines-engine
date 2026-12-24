import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, numpy as np
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("desk-lamp", size=0.55, axis="z")
o = [c for c in h.children_recursive if c.type == "MESH"][0]
nt = o.material_slots[0].material.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
for sock in ("Metallic", "Roughness", "Base Color"):
    inp = b.inputs[sock]
    print(sock, "linked" if inp.is_linked else inp.default_value, (inp.links[0].from_node.type, inp.links[0].from_socket.name) if inp.is_linked else "")
for n in nt.nodes:
    if n.type == "TEX_IMAGE":
        W, H = n.image.size
        a = np.empty(W * H * n.image.channels, np.float32); n.image.pixels.foreach_get(a); a = a.reshape(-1, n.image.channels)
        print(n.label, n.image.name, W, H, "channel means", a.mean(0).round(3), "p10", np.percentile(a, 10, axis=0).round(3), "p90", np.percentile(a, 90, axis=0).round(3))
