import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/user/cines-engine/claude-youtube/noir-kit/assets/props/dawn-suitcase.glb")
for m in bpy.data.materials:
    for l in m.node_tree.links:
        print("LINK", l.from_node.type, l.from_socket.name, "->", l.to_node.type, l.to_socket.name)
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE": print("IMG", n.image.name, n.image.colorspace_settings.name)
ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
uv = ob.data.uv_layers
print("UV layers", [u.name for u in uv])
if uv:
    us = [d.uv for d in uv[0].data]
    print("u", min(u.x for u in us), max(u.x for u in us), "v", min(u.y for u in us), max(u.y for u in us))
print("attrs", [a.name for a in ob.data.attributes], "color attrs", [a.name for a in ob.data.color_attributes])
