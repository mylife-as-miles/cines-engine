# Test input for a wreck.py smoke test: a closed, bevelled hard-shell suitcase body 0.70 x 0.25 x 0.48 m.
import sys, bpy, bmesh
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x *= 0.48; v.co.y *= 0.25; v.co.z = (v.co.z + 0.5) * 0.70
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=3, affect="EDGES", profile=0.5)
me = bpy.data.meshes.new("case"); bm.to_mesh(me); bm.free()
me.uv_layers.new(name="UVMap")
ob = bpy.data.objects.new("case", me); bpy.context.scene.collection.objects.link(ob)
m = bpy.data.materials.new("shell"); m.use_nodes = True; me.materials.append(m)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
print("wrote", out)
