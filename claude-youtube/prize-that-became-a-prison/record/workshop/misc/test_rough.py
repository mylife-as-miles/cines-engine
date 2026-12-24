import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
h = people.dawn_prison()
for nm in ("DawnPrison_female_casualsuit01", "DawnPrison_body"):
    ob = bpy.data.objects[nm]
    for s in ob.material_slots:
        b = next(n for n in s.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        r = b.inputs["Roughness"]
        print("ROUGH", nm, s.material.name, "linked" if r.links else round(r.default_value, 3),
              "from", r.links[0].from_node.type if r.links else "", "spec", round(b.inputs["Specular IOR Level"].default_value, 3), "metal", b.inputs["Metallic"].links and "linked" or round(b.inputs["Metallic"].default_value, 3))
ob = bpy.data.objects["DawnPrison_female_casualsuit01"]
b = next(n for n in ob.material_slots[0].material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for l in list(b.inputs["Roughness"].links): ob.material_slots[0].material.node_tree.links.remove(l)
b.inputs["Roughness"].default_value = 0.92
b.inputs["Specular IOR Level"].default_value = 0.25
b.inputs["Sheen Weight"].default_value = 0.3
sk.area_light("key", (0, -1.5, 2.6), (1.0, 1.0), 300, rot=(0.6, 0, 0))
sk.box("floor", (6, 6, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -2.6, 1.3), (0, 0, 1.15), lens=50)
sk.render("$WORK/garment_matte.png", 12, (300, 300), exposure=-1.0)
