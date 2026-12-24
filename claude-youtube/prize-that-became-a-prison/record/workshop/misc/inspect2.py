import fcntl, os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy
import setkit as sk
sk.reset()
import departure_gate as dg
h = dg.dawn()
for o in [h] + list(h.children_recursive):
    if o.type != "MESH":
        continue
    print("OBJ", o.name, "hide_render", o.hide_render, "mods", [(m.type, m.name, m.show_render) for m in o.modifiers])
    for i, s in enumerate(o.material_slots):
        m = s.material
        if not m:
            continue
        nt = m.node_tree
        out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        print("  slot", i, m.name, "blend", getattr(m, "blend_method", None), "surface_render_method", getattr(m, "surface_render_method", None))
        for n in nt.nodes:
            ins = [(l.from_node.name, l.from_socket.name, l.to_socket.name) for l in nt.links if l.to_node == n]
            print("     ", n.type, n.name, ins)
        cnt = sum(1 for p in o.data.polygons if p.material_index == i)
        print("   polys", cnt)
