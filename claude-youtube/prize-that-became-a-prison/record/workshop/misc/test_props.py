import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1)
c = bpy.context.object
c.scale = (2.0, 6.0, 1.0); c.location = (5, 5, 3)
m = bpy.data.materials.new("m"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.2, 0.1, 1)
c.data.materials.append(m)
bpy.ops.export_scene.gltf(filepath="$WORK/t.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
import props
h = props.load("t", size=3.0, axis="long", loc=(1, 0, 0.86), turn_deg=0, path="$WORK/t.glb")
bpy.context.view_layer.update()
from mathutils import Vector
ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
pts = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
print("dims", list(h["dims"]))
print("x", round(min(p.x for p in pts),3), round(max(p.x for p in pts),3), "y", round(min(p.y for p in pts),3), round(max(p.y for p in pts),3), "z", round(min(p.z for p in pts),3), round(max(p.z for p in pts),3))
print("colour", tuple(round(v,3) for v in m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value) if False else [tuple(round(v,3) for v in n.inputs["Base Color"].default_value) for mm in bpy.data.materials if mm.use_nodes for n in mm.node_tree.nodes if n.type=="BSDF_PRINCIPLED"])
