import fcntl, os, sys
HERE = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(HERE, "..", "..", "noir-kit")); sys.path.insert(0, HERE)
pass
import bpy
import setkit as sk, people
sk.reset()
a = people.staff("Agent", 0)
for o in bpy.data.objects:
    if o.name.startswith("Agent_") and o.type == "MESH":
        for s in o.material_slots:
            m = s.material
            if not m: continue
            nodes = [(n.type, n.name) for n in m.node_tree.nodes] if m.use_nodes else None
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
            info = None
            if b:
                bc = b.inputs["Base Color"]
                info = (bc.is_linked and bc.links[0].from_node.type, tuple(round(c,3) for c in bc.default_value),
                        b.inputs["Alpha"].is_linked, round(b.inputs["Alpha"].default_value,2))
                mix = [n for n in m.node_tree.nodes if n.type == "MIX"]
                for mx in mix:
                    info += (mx.blend_type, [ (i.name, i.is_linked, tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in mx.inputs if i.enabled],)
            print("MAT", o.name, m.name, info)
            print("   NODES", nodes)
