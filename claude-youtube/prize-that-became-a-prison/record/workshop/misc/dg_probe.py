"""Probe gate-seating and dawn-suitcase geometry: dims, back side, seat height (no render)."""
import os
import sys

sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import props  # noqa: E402
import setkit as sk  # noqa: E402

sk.reset()


def info(name, size, axis):
    h = props.load(name, size=size, axis=axis, loc=(0, 0, 0))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    tris = []
    for o in h.children_recursive:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        base = len(pts)
        pts += [mw @ v.co for v in me.vertices]
        me.calc_loop_triangles()
        tris += [tuple(base + i for i in t.vertices) for t in me.loop_triangles]
        ev.to_mesh_clear()
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    print(f"PROBE {name}: dims {h['dims']} lo {tuple(round(v,3) for v in lo)} hi {tuple(round(v,3) for v in hi)} verts {len(pts)}")
    tree = BVHTree.FromPolygons(pts, tris)
    return h, pts, tree, lo, hi


h, pts, tree, lo, hi = info("gate-seating", 2.4, "long")
# height bands: mean y of points per band
for z0 in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
    band = [p for p in pts if z0 <= p.z < z0 + 0.1]
    if band:
        ys = [p.y for p in band]
        xs = [p.x for p in band]
        print(f"PROBE band z {z0:.1f}: n {len(band)} y mean {sum(ys)/len(ys):+.3f} y range {min(ys):+.3f}..{max(ys):+.3f} x {min(xs):+.2f}..{max(xs):+.2f}")
# top surfaces by downward ray grid along x at y=0 and y=+-0.15
for y in (-0.2, -0.1, 0.0, 0.1, 0.2):
    row = []
    for x in [-1.05, -0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.05]:
        r = tree.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)))
        row.append(round(r[0].z, 3) if r[0] else None)
    print(f"PROBE top z at y {y:+.2f}: {row}")
# horizontal rays from -Y and +Y at seat-back height to see where the back is
for z in (0.5, 0.6, 0.7, 0.8):
    for x in (-0.9, -0.3, 0.3, 0.9):
        a = tree.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
        b = tree.ray_cast(Vector((x, 2, z)), Vector((0, -1, 0)))
        print(f"PROBE z {z} x {x}: from -Y hit y {round(a[0].y,3) if a[0] else None}, from +Y hit y {round(b[0].y,3) if b[0] else None}")
# arms / dividers: rays along x at z 0.6
for y in (-0.15, 0.0, 0.1):
    hits = []
    o = Vector((-1.5, y, 0.62))
    for _ in range(20):
        r = tree.ray_cast(o, Vector((1, 0, 0)))
        if r[0] is None:
            break
        hits.append(round(r[0].x, 3))
        o = r[0] + Vector((0.01, 0, 0))
    print(f"PROBE x hits at y {y} z 0.62: {hits}")
for m in bpy.data.materials:
    print("PROBE mat", m.name)

bpy.data.objects.remove(h)
c, pts, tree, lo, hi = info("dawn-suitcase", 0.66, "z")
for z0 in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]:
    band = [p for p in pts if z0 <= p.z < z0 + 0.1]
    if band:
        print(f"PROBE case z {z0:.1f}: x {min(p.x for p in band):+.3f}..{max(p.x for p in band):+.3f} y {min(p.y for p in band):+.3f}..{max(p.y for p in band):+.3f}")
