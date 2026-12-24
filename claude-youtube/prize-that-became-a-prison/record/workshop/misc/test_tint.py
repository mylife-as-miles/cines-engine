import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
h = people.dawn_prison()
for o in h.children_recursive:
    if o.type != "MESH": continue
    for s in o.material_slots:
        m = s.material
        if not m or not m.node_tree: continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        lk = b.inputs["Base Color"].links if b else []
        src = lk[0].from_node.type if lk else None
        mixB = None
        if lk and lk[0].from_node.type == "MIX":
            mixB = tuple(round(v, 3) for v in lk[0].from_node.inputs["B"].default_value[:3])
        print("MAT", o.name, m.name, "base<-", src, "tint", mixB, "alpha_link", bool(b and b.inputs["Alpha"].links))
