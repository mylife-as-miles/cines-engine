import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import props, setkit as sk
sk.reset()
h = props.load("gate-seating", size=2.4, axis="long")
for o in h.children_recursive:
    if o.type == "MESH":
        print("MP mesh", o.name, len(o.data.vertices), [s.material.name for s in o.material_slots])
for m in bpy.data.materials:
    if not m.node_tree: continue
    for n in m.node_tree.nodes:
        extra = ""
        if n.type == "TEX_IMAGE" and n.image:
            extra = f"{n.image.name} {n.image.size[:]} cs={n.image.colorspace_settings.name}"
        if n.type == "NORMAL_MAP":
            extra = f"strength={n.inputs['Strength'].default_value}"
        print("MP node", m.name[:30], n.type, n.name, extra, [ (i.name, i.links[0].from_node.name) for i in n.inputs if i.is_linked])
