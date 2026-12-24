import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
import setkit as sk
sk.reset()
import people
a = people.officer("OfficerA", 0, cap=False)
ob = bpy.data.objects["OfficerA_male_elegantsuit01"]
nt = ob.material_slots[0].material.node_tree
mix = nt.nodes["Mix"]
print("data_type", mix.data_type, "blend", mix.blend_type)
for s in mix.inputs:
    v = s.default_value
    print("  in", s.identifier, s.name, "enabled", s.enabled, tuple(v) if hasattr(v, "__len__") else v, "linked", s.is_linked)
for s in mix.outputs:
    print("  out", s.identifier, s.name, s.enabled, [ (l.to_node.name, l.to_socket.name, l.is_valid) for l in s.links])
for l in nt.links:
    print("LINK", l.from_node.name, l.from_socket.identifier, "->", l.to_node.name, l.to_socket.identifier, "valid", l.is_valid)
