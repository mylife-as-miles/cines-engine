import sys, time, collections
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes"); sys.path.insert(0, ROOT + "/scenes/stages")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import void_stage as vs
t0 = time.time()
vs.build(cast="--nocast" not in sys.argv)
print("CHECK build", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects), flush=True)
for n, ob in vs.st.LIGHTS.items():
    li = ob.data
    print("CHECK light", n, li.type, round(li.energy), tuple(round(c, 2) for c in ob.location), tuple(round(c, 2) for c in ob.scale),
          round(__import__("math").degrees(li.spot_size), 1) if li.type == "SPOT" else "", ob.light_linking.receiver_collection.name if ob.light_linking.receiver_collection else "")
if "--nocast" not in sys.argv:
    # poke-through at render subdivision levels
    h = vs._STATE["cast"][0]
    body = bpy.data.objects[h["body"]]; gar = bpy.data.objects[h.name + "_female_casualsuit01"]
    saved = []
    for o in (body, gar):
        for m in o.modifiers:
            if m.type == "SUBSURF":
                saved.append((m, m.levels)); m.levels = m.render_levels
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ge = gar.evaluated_get(dg); gm = ge.to_mesh(); gw = gar.matrix_world
    bvh = BVHTree.FromPolygons([gw @ v.co for v in gm.vertices], [tuple(p.vertices) for p in gm.polygons])
    be = body.evaluated_get(dg); bme = be.to_mesh(); bw = body.matrix_world; n3 = bw.to_3x3()
    bands = collections.defaultdict(lambda: [0, 0, 0]); pk = []
    for v in bme.vertices:
        p = bw @ v.co
        loc, nrm, fi, dist = bvh.find_nearest(p, 0.04)
        if loc is None:
            continue
        n = (n3 @ v.normal).normalized()
        ho = bvh.ray_cast(p + n * 0.0005, n, 0.06); hi = bvh.ray_cast(p - n * 0.0005, -n, 0.06)
        b = bands[round(p.z * 10) / 10]; b[0] += 1
        if ho[0] is not None and (hi[0] is None or ho[3] <= hi[3]):
            b[1] += 1
        elif hi[0] is not None and hi[3] < 0.012:
            b[2] += 1
            pk.append(p)
    for z in sorted(bands):
        print(f"CHECK suit z {z:.1f}: near {bands[z][0]} covered {bands[z][1]} poking {bands[z][2]}")
    print("CHECK body evaluated verts", len(bme.vertices), "garment", len(gm.vertices))

    import statistics
    if pk:
        hx = h.location
        print("CHECK pokes", len(pk), "sample", [tuple(round(c - o, 3) for c, o in zip(p, hx)) for p in pk[::max(1, len(pk)//12)]])
