import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
settings = [("now 0.09", 0.09, None), ("0.03 spec .2", 0.03, (0.2, 0.85)), ("0.018 spec .2", 0.018, (0.2, 0.85))]
for i, (lab, t, st) in enumerate(settings):
    h = people.man(f"G{i}", tone=(t, t, t * 1.1))
    h.location = (i * 0.95 - 0.95, 0, 0)
    if st:
        ob = bpy.data.objects[f"G{i}_male_casualsuit05"]
        for s in ob.material_slots:
            b = next(n for n in s.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Specular IOR Level"].default_value, b.inputs["Roughness"].default_value = st
sk.area_light("key", (0, -2.0, 3.0), (1.2, 1.2), 500, rot=(0.55, 0, 0))
sk.box("floor", (8, 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -4.4, 1.5), (0, 0, 1.2), lens=40)
sk.render("$WORK/fabric_test2.png", 16, (720, 400), exposure=-1.0)
