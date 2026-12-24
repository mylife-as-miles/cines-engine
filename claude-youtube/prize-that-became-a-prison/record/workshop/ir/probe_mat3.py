import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
import setkit as sk
sk.reset()
import inspection_room as ir
a = ir.officer("OfficerA", 0)
for o in [o for o in a.children_recursive if o.type == "MESH"]:
    for s in o.material_slots:
        m = s.material
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        src = b.inputs["Base Color"].links[0].from_node if b and b.inputs["Base Color"].is_linked else None
        col = None
        if src is not None and src.type == "MIX":
            col = tuple(round(c, 3) for c in src.inputs[7].default_value)
        print(o.name, "slot link", s.link, m.name, "users", m.users, "spec", round(b.inputs["Specular IOR Level"].default_value, 3) if b else None,
              "sheen", round(b.inputs["Sheen Weight"].default_value, 3) if b else None, "rough", round(b.inputs["Roughness"].default_value, 3) if b else None,
              "base", (src.type, src.name, col) if src else tuple(round(c, 3) for c in b.inputs["Base Color"].default_value) if b else None)
    print("   data mats", [mm.name if mm else None for mm in o.data.materials], "obj mats", [s.material.name for s in o.material_slots])
