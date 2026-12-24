import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
variants = ["as_is", "black_base", "black_nospec", "black_nonormal"]
for i, v in enumerate(variants):
    h = people.man(f"V{i}", tone=(0.03, 0.03, 0.032))
    h.location = (i * 0.9 - 1.35, 0, 0)
    ob = bpy.data.objects[f"V{i}_male_casualsuit05"]
    for s in ob.material_slots:
        nt = s.material.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if v != "as_is":
            for l in list(b.inputs["Base Color"].links): nt.links.remove(l)
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        if v in ("black_nospec", "black_nonormal"):
            b.inputs["Specular IOR Level"].default_value = 0.0
            b.inputs["Roughness"].default_value = 1.0
        if v == "black_nonormal":
            for l in list(b.inputs["Normal"].links): nt.links.remove(l)
        if i == 0:
            print("INPUTS linked:", [(inp.name, inp.links[0].from_node.type) for inp in b.inputs if inp.links])
            print("VALUES:", {k: (round(b.inputs[k].default_value, 3) if not hasattr(b.inputs[k].default_value, '__len__') else tuple(round(x, 3) for x in b.inputs[k].default_value)) for k in ("Roughness", "Metallic", "Specular IOR Level", "Sheen Weight", "Coat Weight", "Subsurface Weight", "Transmission Weight", "Emission Strength", "Emission Color", "Alpha")})
sk.area_light("key", (0, -2.0, 3.0), (1.2, 1.2), 500, rot=(0.55, 0, 0))
sk.box("floor", (8, 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -4.6, 1.5), (0, 0, 1.2), lens=38)
sk.render("$WORK/black_test.png", 16, (800, 400), exposure=-1.0)
