import math
import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import props

SPECS = [("desk-lamp", 0.55, "z"), ("laptop", 0.33, "long"), ("file-folders", 0.34, "long"),
         ("handbag-tote", 0.35, "long"), ("handbag-satchel", 0.30, "long"), ("handbag-shoulder", 0.32, "long")]


def world_mesh(h):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    V, P = [], []
    for o in h.children_recursive:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh()
        b = len(V)
        V += [o.matrix_world @ v.co for v in me.vertices]
        P += [[b + i for i in p.vertices] for p in me.polygons]
        o.evaluated_get(dg).to_mesh_clear()
    return V, P


for name, size, axis in SPECS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    h = props.load(name, size=size, axis=axis)
    V, P = world_mesh(h)
    lo = Vector((min(v.x for v in V), min(v.y for v in V), min(v.z for v in V)))
    hi = Vector((max(v.x for v in V), max(v.y for v in V), max(v.z for v in V)))
    print("PROP", name, "dims", list(h["dims"]), "lo", [round(c, 3) for c in lo], "hi", [round(c, 3) for c in hi], "nverts", len(V))
    mats = set()
    for o in h.children_recursive:
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material:
                    b = next((n for n in s.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                    mats.add((s.material.name, tuple(round(x, 2) for x in b.inputs["Base Color"].default_value) if b else None,
                              b.inputs["Base Color"].is_linked if b else None))
    print("  mats", mats)
    # height slices: centroid of vertices in z bands
    H = hi.z - lo.z
    for k in range(10):
        z0, z1 = lo.z + H * k / 10, lo.z + H * (k + 1) / 10
        band = [v for v in V if z0 <= v.z < z1]
        if band:
            c = sum(band, Vector()) / len(band)
            bx0, bx1 = min(v.x for v in band), max(v.x for v in band)
            by0, by1 = min(v.y for v in band), max(v.y for v in band)
            print(f"  z {z0:.3f}-{z1:.3f} n {len(band):5d} c ({c.x:+.3f},{c.y:+.3f}) x[{bx0:+.3f},{bx1:+.3f}] y[{by0:+.3f},{by1:+.3f}]")
    if name == "desk-lamp":
        top = [v for v in V if v.z > lo.z + 0.6 * H]
        c = sum(top, Vector()) / len(top)
        tree = BVHTree.FromPolygons(V, P)
        esc = Vector()
        n = 0
        for i in range(40):
            for j in range(80):
                th = math.pi * (i + 0.5) / 40
                ph = 2 * math.pi * j / 80
                d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
                hit = tree.ray_cast(c, d)
                if hit[0] is None:
                    esc += d * math.sin(th)
                    n += 1
        print("  lamp head centroid", [round(x, 3) for x in c], "escaping", n, "mouth dir", [round(x, 3) for x in esc.normalized()])
        # try a few probe points along the head to find the shade cavity
        for zf in (0.7, 0.75, 0.8, 0.85, 0.9):
            band = [v for v in V if abs(v.z - (lo.z + zf * H)) < 0.01]
            if band:
                cc = sum(band, Vector()) / len(band)
                print(f"   zf {zf} band n {len(band)} c {[round(x, 3) for x in cc]}")
