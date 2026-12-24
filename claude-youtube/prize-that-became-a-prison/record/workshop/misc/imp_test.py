import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import props
h = props.load("dawn-suitcase", size=0.66, axis="z")
ms = [o for o in bpy.data.objects if o.type == "MESH"]
print("OK dims", list(h["dims"]), "faces", sum(len(o.data.polygons) for o in ms), "mats", [m.name for m in bpy.data.materials])
for m in bpy.data.materials:
    if m.node_tree:
        print(m.name, sorted({n.type for n in m.node_tree.nodes}))
        for img in bpy.data.images: print(" img", img.name, img.size[:])
