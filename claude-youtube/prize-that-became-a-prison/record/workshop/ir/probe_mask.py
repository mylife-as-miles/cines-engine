import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import people
for h in (people.officer("OfficerA", 0, cap=False), people.dawn()):
    body = bpy.data.objects[h["body"]]
    for md in body.modifiers:
        if md.type == "MASK":
            vg = body.vertex_groups.get(md.vertex_group)
            n = sum(1 for v in body.data.vertices if vg and any(g.group == vg.index and g.weight > 0 for g in v.groups))
            print(h.name, md.name, "group", md.vertex_group, "verts in group", n, "invert", md.invert_vertex_group, "render", md.show_render, "threshold", md.threshold)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eb = body.evaluated_get(dg).to_mesh()
    print(h.name, "body verts", len(body.data.vertices), "evaluated", len(eb.vertices))
    bt = BVHTree.FromPolygons([body.matrix_world @ v.co for v in eb.vertices], [list(p.vertices) for p in eb.polygons])
    suit = [o for o in h.children_recursive if "suit" in o.name][0]
    es = suit.evaluated_get(dg).to_mesh()
    # for suit vertices: is there body surface just outside (within 3 mm along the suit normal)?
    poke = 0; tot = 0
    for v in list(es.vertices)[::7]:
        p = suit.matrix_world @ v.co; nrm = (suit.matrix_world.to_3x3() @ v.normal).normalized()
        hit = bt.ray_cast(p - nrm * 0.0005, nrm, 0.004)
        tot += 1; poke += hit[0] is not None
    print(h.name, suit.name, "suit samples", tot, "with body surface within 4 mm outside:", poke, f"({100*poke/tot:.0f}%)")
