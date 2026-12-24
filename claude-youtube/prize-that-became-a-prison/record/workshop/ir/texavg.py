import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import colorsys
import props
for name in ["dawn-suitcase", "extra-bag-closed", "extra-bag-open", "handbag-tote", "handbag-satchel", "handbag-shoulder"]:
    before = set(bpy.data.materials)
    h = props.load(name, size=0.5, axis="z", loc=(0, 0, 0), sat=1.0, val=1.0)
    mats = [m for m in bpy.data.materials if m not in before]
    for m in mats:
        nt = m.node_tree
        imgs = [n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image]
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        info = []
        for im in imgs:
            # find which socket it feeds
            feeds = [l.to_socket.name + "@" + l.to_node.name for n in nt.nodes if n.type == "TEX_IMAGE" and n.image == im for l in n.outputs[0].links]
            px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]
            avg = px.mean(0)
            med = np.median(px, 0)
            info.append((im.name, im.colorspace_settings.name, feeds, [round(v, 3) for v in avg], [round(v, 3) for v in med], im.size[:]))
        print("PROP", name, m.name, "metal", round(b.inputs["Metallic"].default_value, 2) if b else None, "rough", round(b.inputs["Roughness"].default_value, 2) if b else None)
        for i in info:
            print("   ", i)
