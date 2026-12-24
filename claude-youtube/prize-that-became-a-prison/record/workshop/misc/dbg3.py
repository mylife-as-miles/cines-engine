import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk
mode = sys.argv[sys.argv.index("--") + 1]
sk.reset()
import props
if mode == "raw":
    bpy.ops.import_scene.gltf(filepath=props.PROPS + "/dawn-suitcase.glb")
    obs = [o for o in bpy.data.objects if o.type == "MESH"]
    k = 0.66 / max(o.dimensions.z for o in obs)
    for o in bpy.data.objects:
        if o.parent is None and o.type != "CAMERA": o.scale = (k, k, k); o.location = (0, 0, 0.33)
else:
    props.load("dawn-suitcase", size=0.66, axis="z")
for m in bpy.data.materials:
    for img_node in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
        print("IMG", img_node.image.name[:10], img_node.image.packed_file is not None, img_node.image.has_data, img_node.image.source)
sk.area_light("key", (0.6, -1.2, 1.4), (0.8, 0.8), 300, rot=(0.9, 0, 0.45))
sk.box("floor", (4, 4, 0.01), (0, 0, -0.005), sk.mat("f", (0.2, 0.2, 0.2), 0.8))
sk.camera((0.9, -1.5, 0.8), (0, 0, 0.33), lens=50)
sk.render(f"dbg_{mode}.png", 8, (320, 320), exposure=0)
