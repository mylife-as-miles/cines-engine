import fcntl, os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy
import setkit as sk
sk.reset()
import cast as castkit
h = castkit.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
castkit.dress(h, ["female_casualsuit01", "shoes01"])
for nm in ("female_casualsuit01", "shoes01"):
    ob = bpy.data.objects[f"Dawn_{nm}"]
    b = ob.material_slots[0].material.node_tree.nodes["Principled BSDF"]
    for k in ("Roughness", "Metallic", "Specular IOR Level", "IOR", "Sheen Weight", "Coat Weight", "Transmission Weight", "Subsurface Weight", "Emission Strength"):
        i = b.inputs[k]
        print("BSDF", nm, k, i.default_value if not hasattr(i.default_value, "__len__") else tuple(i.default_value), "linked" if i.is_linked else "")
    for n in ob.material_slots[0].material.node_tree.nodes:
        if n.type == "BUMP":
            print("BUMP", nm, n.inputs["Strength"].default_value, n.inputs["Distance"].default_value)
        if n.type == "NORMAL_MAP":
            print("NMAP", nm, n.inputs["Strength"].default_value)
