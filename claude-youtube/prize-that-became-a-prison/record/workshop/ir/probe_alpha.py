import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy, numpy as np
import setkit as sk
sk.reset()
import people
a = people.officer("OfficerA", 0, cap=False)
d = people.dawn()
for on in ("OfficerA_male_elegantsuit01", "Dawn_female_elegantsuit01", "OfficerA_body", "Dawn_body"):
    ob = bpy.data.objects[on]
    print("==", on, "mods", [(m.name, m.type, getattr(m, "show_render", None)) for m in ob.modifiers])
    for s in ob.material_slots:
        m = s.material
        if not m: continue
        nt = m.node_tree
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                im = n.image
                px = np.array(im.pixels[:]).reshape(-1, 4)
                print("  ", m.name, n.name, im.name, im.size[:], "alpha_mode", im.alpha_mode, "alpha mean", round(px[:, 3].mean(), 3), "min", round(px[:, 3].min(), 3), "frac<0.99", round((px[:, 3] < 0.99).mean(), 3), "rgb mean", px[:, :3].mean(0).round(3))
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        print("   alpha linked", b.inputs["Alpha"].is_linked, "blend", getattr(m, "blend_method", None), "surface_render_method", getattr(m, "surface_render_method", None))
