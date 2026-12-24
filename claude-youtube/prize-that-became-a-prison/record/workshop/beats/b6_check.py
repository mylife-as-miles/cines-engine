import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_beats")
import beats_common as BC
C = BC.C
import bpy
BC.set_clock()
bpy.ops.wm.open_mainfile(filepath="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/anim_beats/blend/B6_tote.blend")
tote = bpy.data.objects["handbag-tote"]
tm = [o for o in tote.children_recursive if o.type == "MESH" and o.name != "tote front hem"]
suit = [bpy.data.objects["OfficerA_male_elegantsuit01"]]
body = [bpy.data.objects["OfficerA_body"]]
fr = list(range(1, 129, 6)) + [128]
C.clearance(tm, suit, fr, "tote vs officer suit")
C.clearance(tm, body, fr, "tote vs officer body (hand)")
from mathutils import Vector
sc = bpy.context.scene
for f in (1, 64, 128):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    def tris(objs):
        out = []
        for o in objs:
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
            vs = [mw @ v.co for v in me.vertices]
            out.append((vs, [list(p.vertices) for p in me.polygons]))
            ev.to_mesh_clear()
        return out
    from mathutils.bvhtree import BVHTree
    (tv, tp), = tris([tm[0]]) if len(tm) == 1 else [tris(tm)[0]]
    (sv, sp), = tris(suit)
    a = BVHTree.FromPolygons(tv, tp); b = BVHTree.FromPolygons(sv, sp)
    pairs = a.overlap(b)
    cs = [sum((tv[i] for i in tp[p]), Vector()) / len(tp[p]) for p, _ in pairs]
    ss = [sum((sv[i] for i in sp[q]), Vector()) / len(sp[q]) for _, q in pairs]
    if cs:
        lo = Vector([min(c[i] for c in cs) for i in range(3)]); hi = Vector([max(c[i] for c in cs) for i in range(3)])
        print(f"PAIRS frame {f}: {len(pairs)} tote tris in {tuple(round(v,3) for v in lo)}..{tuple(round(v,3) for v in hi)}; suit tris z {min(c.z for c in ss):.3f}..{max(c.z for c in ss):.3f}")
    # depth: how far suit verts go inside: distance from suit verts near the tote to the tote surface
    import math
    ins = 0
    for q in set(q for _, q in pairs):
        pass
print("TOTE meshes", [o.name for o in tm])
