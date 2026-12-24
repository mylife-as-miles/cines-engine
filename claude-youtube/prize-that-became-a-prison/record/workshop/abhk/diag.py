import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="out/ab_hk/blend/AB_HK.blend", load_ui=False)
d = bpy.data.objects["Dawn"]
bag = bpy.data.objects[d["bag_L"]]
body = [o for o in d.children_recursive if o.type == "MESH" and o.visible_camera]
parts = [o for o in bag.children_recursive if o.type == "MESH" and not o.name.endswith("_handles")]
sc = bpy.context.scene
for f in (1, 16, 28, 58):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for p in parts:
        for b in body:
            hits = C._world_bvh([b], dg).overlap(C._world_bvh([p], dg))
            if hits:
                ev = b.evaluated_get(dg); me = ev.to_mesh()
                zs = [ (ev.matrix_world @ me.vertices[me.polygons[i].vertices[0]].co) for i, _ in hits[:200]]
                ev.to_mesh_clear()
                zz = sorted(v.z for v in zs)
                print(f, p.name, b.name, len(hits), "z", round(zz[0],3), round(zz[-1],3), "x", round(min(v.x for v in zs),3), round(max(v.x for v in zs),3))
