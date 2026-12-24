import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
mode = sys.argv[sys.argv.index("--") + 1]
h = people.dawn_prison()
shirt = bpy.data.objects["DawnPrison_female_casualsuit01"]
for s in shirt.material_slots:
    m = s.material; b = m.node_tree.nodes["Principled BSDF"]
    print("BSDF", m.name, "alpha_linked", bool(b.inputs["Alpha"].links), "method", getattr(m, "surface_render_method", "?"), "blend", getattr(m, "blend_method", "?"))
    for k in ("Subsurface Weight", "Coat Weight", "Sheen Weight", "Specular IOR Level", "Emission Strength"):
        if k in b.inputs: print("   ", k, round(b.inputs[k].default_value, 3) if not b.inputs[k].links else "linked")
    if mode == "noalpha":
        for l in list(b.inputs["Alpha"].links): m.node_tree.links.remove(l)
        b.inputs["Alpha"].default_value = 1.0
sk.area_light("key", (0, -1.5, 2.6), (1.0, 1.0), 300, rot=(0.6, 0, 0))
sk.box("floor", (6, 6, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -2.6, 1.3), (0, 0, 1.15), lens=50)
sk.render(f"$WORK/garment_{mode}.png", 12, (360, 360), exposure=-1.0)
