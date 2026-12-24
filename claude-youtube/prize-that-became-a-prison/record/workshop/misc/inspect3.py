import fcntl, os, sys
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
lock = open("/tmp/cines_render.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)
import bpy
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import departure_gate as dg
h = dg.dawn()
body = bpy.data.objects[h["body"]]
me = body.data
for md in body.modifiers:
    if md.type == "MASK":
        g = body.vertex_groups.get(md.vertex_group)
        n = 0
        if g:
            gi = g.index
            n = sum(1 for v in me.vertices if any(x.group == gi and x.weight > 0 for x in v.groups))
        print("MASK", md.name, "group", md.vertex_group, "invert", md.invert_vertex_group, "members", n, "of", len(me.vertices))
bw = body.matrix_world
for nm in ("female_casualsuit01", "female_elegantsuit01"):
    ob = bpy.data.objects[f"Dawn_{nm}"]
    mw = ob.matrix_world
    verts = [mw @ v.co for v in ob.data.vertices]
    polys = [tuple(p.vertices) for p in ob.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    import collections
    hist = collections.Counter()
    legs = 0
    for v in me.vertices:
        p = bw @ v.co
        loc, nrm, idx, d = bvh.find_nearest(p)
        if d is None:
            continue
        hist[min(10, int(d * 100))] += 1
        if 0.15 < p.z < 0.8 and abs(p.x) < 0.25 and d < 0.03:
            legs += 1
    print("GARMENT", nm, "body verts by distance cm", sorted(hist.items()), "legs within 3cm", legs)
# which body verts in the leg region are masked by the casualsuit delete group
g = body.vertex_groups.get("Delete.female_casualsuit01") or None
print("groups sample", [g.name for g in body.vertex_groups][:12], len(body.vertex_groups))
