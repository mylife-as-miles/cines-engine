"""apply(who, 'p6') : the fitted hand from p6.json, and a phone with round corners in the place of the plain slab"""
import json, math, bpy, bmesh
from mathutils import Matrix, Vector
HOME = "$WORK/gmr/ear/"
def apply(who, name):
    d = json.load(open(HOME + name + ".json")); arm = bpy.data.objects["parent_rig"]; A = arm.matrix_world.copy(); Ai = A.inverted()
    now = {n: arm.pose.bones[n].matrix.copy() for n in d["segments"]}
    for n, X in d["segments"].items():
        arm.pose.bones[n].matrix = Ai @ Matrix(X) @ A @ now[n]; bpy.context.view_layer.update()
    for p in who.phones: p.hide_render = True
    w, h, t = d["size"]; bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = "ear phone"; o.scale = (w, h, t); bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > t * .5], offset=.0095, segments=8, profile=.5, affect="EDGES"); bm.to_mesh(o.data); bm.free()
    b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = .0018, 3, "ANGLE", math.radians(50)
    for p in o.data.polygons: p.use_smooth = True
    o.matrix_world = Matrix(d["phone"]); m = bpy.data.materials.new("ear phone"); m.use_nodes = True; s = m.node_tree.nodes["Principled BSDF"]; s.inputs["Base Color"].default_value = (.012, .013, .016, 1); s.inputs["Roughness"].default_value = .35; o.data.materials.append(m)
