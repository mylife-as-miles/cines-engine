import bpy, numpy as np
print(bpy.app.version_string)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# two variant objects in a hidden collection
col = bpy.data.collections.new("variants")
for i in range(2):
    me = bpy.data.meshes.new(f"v{i}")
    me.from_pydata([(0,0,0),(1,0,0),(0,1,0),(0,0,1+i)],[],[(0,1,2),(0,1,3),(1,2,3),(0,2,3)])
    ob = bpy.data.objects.new(f"v{i}", me)
    col.objects.link(ob)
# points
N = 1000
rs = np.random.RandomState(1)
P = rs.uniform(-10,10,(N,3)); P[:,2]=0
me = bpy.data.meshes.new("pts"); me.vertices.add(N); me.vertices.foreach_set("co", P.ravel().astype(np.float32))
a = me.attributes.new("variant","INT","POINT"); a.data.foreach_set("value", rs.randint(0,2,N).astype(np.int32))
r = me.attributes.new("rot","FLOAT_VECTOR","POINT"); R=np.zeros((N,3),np.float32); R[:,2]=rs.uniform(0,6.28,N); r.data.foreach_set("vector", R.ravel())
s = me.attributes.new("scl","FLOAT","POINT"); s.data.foreach_set("value", rs.uniform(0.5,1.5,N).astype(np.float32))
ob = bpy.data.objects.new("pts", me); sc.collection.objects.link(ob)
ng = bpy.data.node_groups.new("scatter","GeometryNodeTree")
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
iop = ng.nodes.new("GeometryNodeInstanceOnPoints")
ci = ng.nodes.new("GeometryNodeCollectionInfo")
print([i.name for i in ci.inputs], [i.name for i in iop.inputs])
ci.inputs["Collection"].default_value = col
ci.inputs["Separate Children"].default_value = True
ci.inputs["Reset Children"].default_value = True
def named(n, t):
    x = ng.nodes.new("GeometryNodeInputNamedAttribute"); x.data_type = t; x.inputs["Name"].default_value = n; return x.outputs["Attribute"]
ng.links.new(gi.outputs[0], iop.inputs["Points"])
ng.links.new(ci.outputs[0], iop.inputs["Instance"])
iop.inputs["Pick Instance"].default_value = True
ng.links.new(named("variant","INT"), iop.inputs["Instance Index"])
ng.links.new(named("rot","FLOAT_VECTOR"), iop.inputs["Rotation"])
ng.links.new(named("scl","FLOAT"), iop.inputs["Scale"])
ng.links.new(iop.outputs[0], go.inputs[0])
md = ob.modifiers.new("scatter","NODES"); md.node_group = ng
dg = bpy.context.evaluated_depsgraph_get()
n=0; names=set(); sz=[]
for inst in dg.object_instances:
    if inst.is_instance:
        n+=1; names.add(inst.object.name); sz.append(inst.matrix_world.to_scale().x)
print("instances", n, names, min(sz), max(sz))
