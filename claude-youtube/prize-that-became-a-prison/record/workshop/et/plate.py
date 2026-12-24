import importlib, os, sys
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import setkit as sk
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
c = mod.CAMERAS["purses"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
mod.apply_camera("purses")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tote = bpy.data.objects["handbag-tote"]
meshes = [o for o in tote.children_recursive if o.type == "MESH"]
print("tote meshes", [(o.name, len(o.data.polygons), [s.material.name for s in o.material_slots]) for o in meshes])
o = meshes[0]
# camera ray through pixel
u, v = 743.75 / 960, 1 - 202.5 / 540
fr = cam.data.view_frame(scene=sc)
# view_frame: top-right, bottom-right, bottom-left, top-left (camera local)
tr, br, bl, tl = fr
p = bl + (br - bl) * u + (tl - bl) * v
d = (cam.matrix_world.to_3x3() @ p).normalized()
orig = cam.matrix_world.translation
inv = o.matrix_world.inverted()
lo, ld = inv @ orig, (inv.to_3x3() @ d).normalized()
me = o.data
tree = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons])
hit = tree.ray_cast(lo, ld)
print("hit", hit[0], "face", hit[2], "world", o.matrix_world @ hit[0])
poly = me.polygons[hit[2]]
uvl = me.uv_layers.active.data
vs = [me.vertices[i].co for i in poly.vertices]
uvs = [uvl[li].uv for li in poly.loop_indices]
uv = barycentric_transform(hit[0], vs[0], vs[1], vs[2], uvs[0].to_3d(), uvs[1].to_3d(), uvs[2].to_3d())
print("UV", uv)
# uv scale: UV units per metre near the hit
mw = o.matrix_world
wa = ((mw @ vs[1]) - (mw @ vs[0])).cross((mw @ vs[2]) - (mw @ vs[0])).length / 2
ua = (uvs[1] - uvs[0]).to_3d().cross((uvs[2] - uvs[0]).to_3d()).length / 2
print("uv per metre", (ua / wa) ** 0.5)
# local direction of the bag's x axis in UV: step 1 cm along the tote's local x in world and project
for n in [nd for nd in o.material_slots[0].material.node_tree.nodes if nd.type == "TEX_IMAGE"]:
    print("image", n.image.name, n.image.size[:], n.label, [l.to_socket.name for l in n.outputs[0].links])
