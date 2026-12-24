import bpy
li = bpy.data.lights.new("t", "SPOT")
print("use_nodes" in dir(li), hasattr(li, "node_tree"))
try:
    li.use_nodes = True
    print("nodes:", [n.bl_idname for n in li.node_tree.nodes])
except Exception as e:
    print("ERR", e)
m = bpy.data.materials.new("x"); m.use_nodes = True
w = m.node_tree.nodes.new("ShaderNodeTexWave")
print(w.wave_type, w.bands_direction, w.wave_profile, [i.name for i in w.inputs])
v = m.node_tree.nodes.new("ShaderNodeTexVoronoi"); print([o.name for o in v.outputs])
s = m.node_tree.nodes.new("ShaderNodeVolumeScatter"); print([i.name for i in s.inputs])
print(bpy.app.version_string)
