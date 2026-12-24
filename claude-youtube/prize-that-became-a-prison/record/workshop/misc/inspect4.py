import fcntl, os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy
import setkit as sk
sk.reset()
import departure_gate as dg
h = dg.dawn()
for nm in ("female_casualsuit01", "shoes01"):
    ob = bpy.data.objects[f"Dawn_{nm}"]
    for s in ob.material_slots:
        nt = s.material.node_tree
        mix = nt.nodes["Mix"]
        print("MAT", s.material.name, "data_type", mix.data_type, "blend", mix.blend_type)
        for i in mix.inputs:
            print("   in", i.identifier, i.name, i.type, i.enabled, tuple(i.default_value) if hasattr(i.default_value, "__len__") else i.default_value, i.is_linked)
        b = nt.nodes["Principled BSDF"]
        l = b.inputs["Base Color"].links[0]
        print("   base from", l.from_node.name, l.from_socket.identifier, "alpha linked", b.inputs["Alpha"].is_linked)
        img = nt.nodes["diffuseTexture"].image
        print("   image", img.name if img else None, img.size[:] if img else None, img.alpha_mode if img else None)
