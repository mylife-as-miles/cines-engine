import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
import setkit as sk
sk.reset()
import inspection_room as ir
a = ir.officer("OfficerA", 0)
ob = bpy.data.objects["OfficerA_male_elegantsuit01"]
for s in ob.material_slots:
    m = s.material; nt = m.node_tree
    print("MAT", m.name)
    for n in nt.nodes:
        ins = {i.name: (tuple(round(x, 3) for x in i.default_value) if hasattr(i.default_value, "__len__") else round(i.default_value, 3)) for i in n.inputs if hasattr(i, "default_value") and not i.is_linked and i.name in ("Base Color", "Metallic", "Roughness", "Specular IOR Level", "Sheen Weight", "Sheen Tint", "Coat Weight", "Emission Strength", "Emission Color", "Transmission Weight", "Subsurface Weight", "A", "B", "Factor", "Fac", "Color1", "Color2", "Alpha", "IOR")}
        links = [(l.from_node.name, l.from_socket.name, l.to_socket.name) for l in nt.links if l.to_node == n]
        print("  ", n.type, n.name, ins, links)
    print("  blend", m.blend_method if hasattr(m, "blend_method") else None)
