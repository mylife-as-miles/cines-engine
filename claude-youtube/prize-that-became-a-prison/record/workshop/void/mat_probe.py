import sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes"); sys.path.insert(0, ROOT + "/scenes/stages")
import bpy
import setkit as sk, people
sk.reset()
h = people.dawn_prison()
import void_stage as vs
vs.cloth(h, "female_casualsuit01", rough=0.86, bump=0.28)
for nm in ("DawnPrison_female_casualsuit01", "DawnPrison_body", "DawnPrison_shoes04"):
    ob = bpy.data.objects[nm]
    for s in ob.material_slots:
        m = s.material
        print("MAT", nm, m.name, m.blend_method if hasattr(m, "blend_method") else "", flush=True)
        for n in m.node_tree.nodes:
            extra = ""
            if n.type == "BSDF_PRINCIPLED":
                extra = {k: (tuple(n.inputs[k].default_value) if hasattr(n.inputs[k].default_value, "__len__") else n.inputs[k].default_value, n.inputs[k].is_linked) for k in ("Base Color", "Roughness", "Specular IOR Level", "Sheen Weight", "Sheen Tint", "Alpha", "Normal", "Coat Weight", "Subsurface Weight", "Emission Strength", "Metallic")}
            if n.type == "TEX_IMAGE":
                extra = n.image.name if n.image else None
            print("  NODE", n.type, n.name, extra)
        for l in m.node_tree.links:
            print("  LINK", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
# normals check: fraction of garment faces whose normal points away from body centre axis
import mathutils
ob = bpy.data.objects["DawnPrison_female_casualsuit01"]
me = ob.data
out = 0; tot = 0
for p in me.polygons:
    c = p.center
    axis = mathutils.Vector((0, 0.0, c.z))
    radial = (c - axis); radial.z = 0
    if radial.length < 1e-4: continue
    tot += 1
    if p.normal.dot(radial) > 0: out += 1
print("NORMALS outward fraction (rough)", out / tot, "faces", tot)
