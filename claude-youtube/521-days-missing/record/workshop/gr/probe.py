import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk, props
from mathutils import Vector
for name, size in (("dining-chair", 0.95), ("visitor-chair", 0.82), ("desk-lamp", 0.55)):
    sk.reset()
    h = props.load(name, size=size, axis="z")
    bpy.context.view_layer.update()
    ms = [o for o in h.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    nv = sum(len(o.data.vertices) for o in ms)
    print("PROBE", name, [round(v,3) for v in lo], [round(v,3) for v in hi], "verts", nv, "mats", [s.material.name for o in ms for s in o.material_slots][:4])
    # vertical profile: for chair, find seat height: z histogram of horizontal faces
    if "chair" in name:
        import collections
        hz = collections.Counter()
        cy = collections.defaultdict(list)
        for o in ms:
            mw = o.matrix_world
            for v in o.data.vertices:
                p = mw @ v.co
                hz[round(p.z, 2)] += 1
                cy[round(p.z,1)].append(p.y)
        for z in sorted(cy):
            ys = cy[z]; print("  z", z, "y range", round(min(ys),3), round(max(ys),3), "n", len(ys))
