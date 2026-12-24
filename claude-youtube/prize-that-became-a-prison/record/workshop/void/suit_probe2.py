"""Probe Dawn's prison suit: modifier stacks, delete-group size, and how much body pokes through the garment."""
import os
import sys
import time

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes")
sys.path.insert(0, ROOT + "/scenes/stages")
import bpy  # noqa
from mathutils import Vector  # noqa
from mathutils.bvhtree import BVHTree  # noqa
import setkit as sk  # noqa
import people  # noqa
import rigged  # noqa

t0 = time.time()
sk.reset()
h = people.dawn_prison()
print("PROBE built", time.time() - t0, flush=True)
body = bpy.data.objects[h["body"]]
rig = bpy.data.objects[h["rig"]]
for o in [body] + [o for o in h.children_recursive if o.type == "MESH" and o is not body]:
    print("PROBE OBJ", o.name, "parent", o.parent.name if o.parent else None, o.parent_type,
          [(m.name, m.type, getattr(m, "vertex_group", ""), getattr(m, "object", None) and m.object.name,
            m.show_render, m.show_viewport) for m in o.modifiers])
gn = [g.name for g in body.vertex_groups]
print("PROBE groups", [g for g in gn if not g.startswith("DEF-") and not g.startswith("joint")][:80])
for g in body.vertex_groups:
    if g.name.startswith("Delete") or g.name.startswith("helper") or g.name in ("body",):
        n = sum(1 for v in body.data.vertices if any(e.group == g.index and e.weight > 0.5 for e in v.groups))
        print("PROBE group", g.name, n)

POSE = {"head": (20, 3), "neck": (8, 0), "chest": (6, 0), "l_arm": (7, 7, 14), "r_arm": (9, 6, 19), "fingers": 40}
rigged.pose_figure(h, POSE)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
gar = bpy.data.objects["DawnPrison_female_casualsuit01"]
ge = gar.evaluated_get(dg)
gm = ge.to_mesh()
mw = gar.matrix_world
V = [mw @ v.co for v in gm.vertices]
P = [tuple(p.vertices) for p in gm.polygons]
bvh = BVHTree.FromPolygons(V, P)
be = body.evaluated_get(dg)
bme = be.to_mesh()
bw = body.matrix_world
print("PROBE body eval verts", len(bme.vertices), "garment", len(gm.vertices), flush=True)

import collections
bands = collections.defaultdict(lambda: [0, 0, 0])
n3 = bw.to_3x3()
for v in bme.vertices:
    p = bw @ v.co
    loc, nrm, fi, dist = bvh.find_nearest(p, 0.04)
    if loc is None:
        continue
    n = (n3 @ v.normal).normalized()
    ho = bvh.ray_cast(p + n * 0.0005, n, 0.06)
    hi = bvh.ray_cast(p - n * 0.0005, -n, 0.06)
    zb = round(p.z * 10) / 10
    b = bands[zb]
    b[0] += 1
    if ho[0] is not None and (hi[0] is None or ho[3] <= hi[3]):
        b[1] += 1      # covered: garment just outside
    elif hi[0] is not None:
        b[2] += 1      # poke: garment behind the skin
for z in sorted(bands):
    print(f"PROBE z {z:.1f}: near {bands[z][0]} covered {bands[z][1]} poking {bands[z][2]}")
