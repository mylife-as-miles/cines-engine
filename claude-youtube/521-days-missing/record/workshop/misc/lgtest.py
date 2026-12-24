import bpy
sc = bpy.context.scene
sc.render.engine = "CYCLES"
vl = bpy.context.view_layer
lg = vl.lightgroups.add(name="amber")
tree = bpy.data.node_groups.new("comp", "CompositorNodeTree")
sc.compositing_node_group = tree
rl = tree.nodes.new("CompositorNodeRLayers")
rl.scene = sc
print("RL outputs", [(o.name, o.enabled) for o in rl.outputs])
rl.update()
print("RL outputs", [(o.name, o.enabled) for o in rl.outputs if 'mber' in o.name or o.name=='Image'])
ob = bpy.data.objects.new("x", None)
print("obj has lightgroup", hasattr(ob, "lightgroup"), hasattr(bpy.data.worlds.new("w"), "lightgroup"))
