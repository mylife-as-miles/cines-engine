import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
h = people.dawn_prison()
ob = bpy.data.objects["DawnPrison_female_casualsuit01"]
print("slots", [s.material.name if s.material else None for s in ob.material_slots], "mods", [m.type for m in ob.modifiers])
for s in ob.material_slots:
    m = s.material; nt = m.node_tree
    print("MAT", m.name, "nodes", [(n.name, n.type) for n in nt.nodes])
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    def chain(sock, d=0):
        for l in sock.links:
            n = l.from_node
            print("  " * d, "<-", n.name, n.type, l.from_socket.name)
            if d < 4:
                for i in n.inputs:
                    if i.links and i.name in ("Base Color", "Shader", "Color", "A", "B", "Surface", "Fac", "Factor"):
                        print("  " * d, "   input", i.name); chain(i, d + 1)
    print(" OUTPUT surface chain:"); chain(out.inputs["Surface"])
mix = ob.material_slots[0].material.node_tree.nodes["Mix"]
print("MIX data_type", mix.data_type, "blend", mix.blend_type)
for s in mix.inputs:
    dv = s.default_value
    try: dv = tuple(round(v, 3) for v in dv)
    except TypeError: dv = round(dv, 3)
    print("  IN", s.identifier, s.name, s.type, "enabled", s.enabled, "linked", s.is_linked, dv)
for s in mix.outputs:
    print("  OUT", s.identifier, s.name, s.type, "enabled", s.enabled, "linked", s.is_linked)
