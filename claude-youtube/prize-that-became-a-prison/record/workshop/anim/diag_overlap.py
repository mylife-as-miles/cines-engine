import bpy, sys
from mathutils.bvhtree import BVHTree
from collections import Counter
blend, frame = sys.argv[-2], int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False, use_scripts=True)
sc = bpy.context.scene; sc.frame_set(frame)
dg = bpy.context.evaluated_depsgraph_get()
d = bpy.data.objects["Dawn"]
def tri_bvh(o):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    vs = [ev.matrix_world @ v.co for v in me.vertices]; ps = [list(p.vertices) for p in me.polygons]
    cen = [sum((vs[i] for i in p), vs[0]*0) / len(p) for p in ps]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps), cen
duf = [o for o in bpy.data.objects["extra-bag-closed"].children_recursive if o.type == "MESH"]
case = [o for o in bpy.data.objects["dawn-suitcase"].children_recursive if o.type == "MESH"]
for grp, gname in ((duf, "duffel"), (case, "case")):
    for g in grp:
        gb, gc = tri_bvh(g)
        for o in d.children_recursive:
            if o.type != "MESH" or not o.visible_camera: continue
            ob, oc = tri_bvh(o)
            pairs = ob.overlap(gb)
            if pairs:
                pts = [oc[i] for i, _ in pairs]
                z = sorted(p.z for p in pts); x = sorted(p.x for p in pts); y = sorted(p.y for p in pts)
                print(gname, o.name, len(pairs), "z", round(z[0],3), round(z[-1],3), "x", round(x[0],3), round(x[-1],3), "y", round(y[0],3), round(y[-1],3))
