import bpy, numpy as np, time
print(bpy.app.version_string)
t=time.time()
n=300000
V=np.random.rand(n*4,3).astype(np.float32)
F=np.arange(n*4).reshape(n,4)
me=bpy.data.meshes.new("t")
me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
me.polygons.add(n); me.polygons.foreach_set("loop_start", (np.arange(n)*4).astype(np.int32))
me.update(calc_edges=True)
print(len(me.polygons), me.polygons[5].loop_total, me.validate(), time.time()-t)
at=me.attributes.new("h","FLOAT","POINT"); at.data.foreach_set("value", np.random.rand(len(V)).astype(np.float32))
li=bpy.data.lights.new("x","AREA"); 
print([p for p in dir(li) if 'portal' in p.lower()], hasattr(li,'cycles') and [p for p in dir(li.cycles) if 'portal' in p])
ob=bpy.data.objects.new("o",me); print(hasattr(ob,'visible_shadow'), hasattr(ob,'visible_camera'))
