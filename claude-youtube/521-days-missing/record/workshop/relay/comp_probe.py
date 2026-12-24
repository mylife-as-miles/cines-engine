import bpy
sc = bpy.context.scene
vl = bpy.context.view_layer
vl.use_pass_emit = True
tree = bpy.data.node_groups.new("t", "CompositorNodeTree")
tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = tree.nodes.new("CompositorNodeRLayers"); rl.scene = sc
print("RL outs", [o.name for o in rl.outputs if o.enabled])
gl = tree.nodes.new("CompositorNodeGlare")
print("GL ins", [(i.name, i.type, getattr(i,'default_value',None) if i.type!='RGBA' else None) for i in gl.inputs])
print("GL outs", [o.name for o in gl.outputs])
for t in ("ShaderNodeMix", "CompositorNodeMixRGB", "ShaderNodeVectorMath"):
    try:
        n = tree.nodes.new(t); print("OK", t, [i.name for i in n.inputs][:8])
    except Exception as e:
        print("NO", t, e)
