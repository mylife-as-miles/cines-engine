import sys, collections
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes"); sys.path.insert(0, ROOT + "/scenes/stages")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import void_stage as vs
h = vs.dawn()
body = bpy.data.objects[h["body"]]; gar = bpy.data.objects[h.name + "_female_casualsuit01"]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def bands(ob):
    e = ob.evaluated_get(dg); me = e.to_mesh(); mw = ob.matrix_world
    d = collections.defaultdict(list)
    for v in me.vertices:
        p = mw @ v.co
        d[round(p.z * 10) / 10].append(p)
    e.to_mesh_clear()
    return d
B, G = bands(body), bands(gar)
for z in sorted(set(B) | set(G)):
    b, g = B.get(z, []), G.get(z, [])
    print(f"BAND z {z:.1f}: body {len(b):6d} xr {min((p.x for p in b), default=0):+.2f}..{max((p.x for p in b), default=0):+.2f} | suit {len(g):5d} xr {min((p.x for p in g), default=0):+.2f}..{max((p.x for p in g), default=0):+.2f} yr {min((p.y for p in g), default=0):+.2f}..{max((p.y for p in g), default=0):+.2f}")
print("MATS", [(s.material.name, [n.type for n in s.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'], tuple(round(c,3) for c in next(n for n in s.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value), next(n for n in s.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].is_linked) for s in gar.material_slots])
print("GAR hide_render", gar.hide_render, "visible_camera", gar.visible_camera, "users_collection", [c.name for c in gar.users_collection], "parent", gar.parent.name if gar.parent else None)
# polygons facing: fraction of suit polygons whose normal points outward from nearest body point
