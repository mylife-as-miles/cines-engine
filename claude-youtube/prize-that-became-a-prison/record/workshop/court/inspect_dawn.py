import os, sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(P, "..", "noir-kit"))
sys.path.insert(0, os.path.join(P, "scenes"))
sys.path.insert(0, os.path.join(P, "scenes", "stages"))
import bpy
import setkit as sk
sk.reset()
import people
h = people.dawn_prison()
for o in [h] + list(h.children_recursive):
    mats = [s.material.name if s.material else None for s in getattr(o, "material_slots", [])]
    print("OBJ", o.name, o.type, "hide_render", o.hide_render, "mats", mats)
    if o.type == "MESH":
        print("   mods", [(m.name, m.type, m.show_render, getattr(m, "vertex_group", None), getattr(m, "invert_vertex_group", None)) for m in o.modifiers])
        print("   nverts", len(o.data.vertices), "vgroups", len(o.vertex_groups))
for m in bpy.data.materials:
    if "casual" in m.name.lower():
        print("MAT", m.name, m.blend_method if hasattr(m, "blend_method") else "", )
        for n in m.node_tree.nodes:
            ins = []
            for i in n.inputs:
                if i.is_linked:
                    ins.append(f"{i.name}<-{i.links[0].from_node.name}.{i.links[0].from_socket.name}")
            print("    NODE", n.name, n.type, ins)
for m in bpy.data.materials:
    if "casual" in m.name.lower() or "shoes" in m.name.lower():
        mix = m.node_tree.nodes.get("Mix")
        if mix:
            print("MIXNODE", m.name, mix.data_type, mix.blend_type)
            for i in mix.inputs:
                if i.enabled or True:
                    dv = i.default_value
                    try: dv = tuple(dv)
                    except TypeError: pass
                    print("    in", i.name, i.type, i.enabled, dv)
        dt = m.node_tree.nodes.get("diffuseTexture")
        if dt and dt.image:
            print("   IMG", dt.image.filepath, dt.image.size[:], dt.image.channels)
for m in bpy.data.materials:
    if "casual" in m.name.lower():
        for l in m.node_tree.links:
            print("LINK", l.from_node.name, l.from_socket.name, l.from_socket.type, "en", l.from_socket.enabled, "->", l.to_node.name, l.to_socket.name, l.to_socket.type, "en", l.to_socket.enabled, "valid", l.is_valid, "muted", l.is_muted)
