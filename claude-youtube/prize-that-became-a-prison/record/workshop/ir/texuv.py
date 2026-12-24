import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import props
def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
for name in ["dawn-suitcase", "extra-bag-closed", "handbag-tote"]:
    before = set(bpy.data.materials)
    h = props.load(name, size=0.5, axis="z", loc=(0, 0, 0), sat=1.0, val=1.0)
    mats = [m for m in bpy.data.materials if m not in before]
    for m in mats:
        nt = m.node_tree
        print("MAT", name, [(n.type, n.name) for n in nt.nodes])
        for l in nt.links:
            print("   LINK", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
        im = next(n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("Color"))
        W, H = im.size
        arr = np.empty(W * H * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        arr = arr.reshape(H, W, 4)[:, :, :3]
        tot, acc = 0.0, np.zeros(3)
        for o in [c for c in h.children_recursive if c.type == "MESH"]:
            me = o.data
            uv = me.uv_layers.active.data
            for p in me.polygons:
                u = sum(uv[i].uv[0] for i in p.loop_indices) / p.loop_total
                v = sum(uv[i].uv[1] for i in p.loop_indices) / p.loop_total
                x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H)))
                a = p.area
                acc += a * arr[y, x]; tot += a
        mean = acc / tot
        print("SURF", name, "srgb-mean", mean.round(3), "linear", srgb2lin(mean).round(4))
