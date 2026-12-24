import bpy
m = bpy.data.materials.new("t"); m.use_nodes = True; nt = m.node_tree
for t in ("ShaderNodeMix", "ShaderNodeTexBrick", "ShaderNodeBsdfPrincipled", "ShaderNodeTexWave", "ShaderNodeBump", "ShaderNodeTexVoronoi"):
    n = nt.nodes.new(t)
    if t == "ShaderNodeMix":
        n.data_type = "RGBA"
    print(t, [(s.name, s.type, s.enabled) for s in n.inputs], [(s.name, s.type) for s in n.outputs])
print(bpy.app.version_string)
