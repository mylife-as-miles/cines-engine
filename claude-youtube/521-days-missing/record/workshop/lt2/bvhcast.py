"""One BVH for a scene of many instances (the town from the air): real meshes as they are, tree crowns as lumpy
ellipsoids, cars as boxes. ray_cast() answers like Scene.ray_cast."""
import math, time
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


def tris(me):
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    p = np.empty(n, np.int32); me.loop_triangles.foreach_get("polygon_index", p)
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
    return v.reshape(-1, 3), t.reshape(-1, 3), p


def ico(sub=2):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return V, F


class Caster:
    def __init__(self, sc):
        t0 = time.time()
        VV, FF, self.ob, self.pi, self.oi = [], [], [], [], []
        n = 0; cache = {}; SV, SF = ico(2); rs = np.random.RandomState(4)
        lump = [1 + 0.16 * np.sin(SV @ rs.normal(size=3) * 4 + k) + 0.12 * np.sin(SV @ rs.normal(size=3) * 7 + 2 * k) for k in range(8)]

        def put(V, F, P, ob):
            nonlocal n
            VV.append(np.asarray(V, np.float32)); FF.append(np.asarray(F, np.int64) + n); n += len(V)
            self.pi.append(np.asarray(P, np.int32)); self.oi.append(np.full(len(F), len(self.ob), np.int32)); self.ob.append(ob)
        for c in sc.collection.children:
            if c.hide_render: continue
            for ob in c.objects:
                if ob.hide_viewport: continue
                M = np.array(ob.matrix_world)
                if ob.type == "EMPTY" and ob.instance_collection:
                    b = max((o for o in ob.instance_collection.objects if o.type == "MESH"), key=lambda o: o.dimensions.length)
                    V = np.array([(x, y, z) for z, k in ((0.35, 1), (0.95, 1), (1.45, .55)) for x, y in ((-2.2 * k, -.9 * k), (2.2 * k, -.9 * k), (2.2 * k, .9 * k), (-2.2 * k, .9 * k))])
                    F = [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4) for a in (0, 4) for i in range(4)] + [(a + i, a + 4 + (i + 1) % 4, a + 4 + i) for a in (0, 4) for i in range(4)] + [(8, 9, 10), (8, 10, 11)]
                    put(V @ M[:3, :3].T + M[:3, 3], F, np.zeros(len(F)), b); continue
                if ob.type != "MESH" or not len(ob.data.polygons): continue
                me = ob.data
                if ob.name[:2] == "at" and ob.name[2:3].isdigit():
                    if ob.name.endswith("_w"): continue
                    if me.name not in cache:
                        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
                        lo, hi = np.percentile(co, 3, 0), np.percentile(co, 97, 0); cache[me.name] = ((lo + hi) / 2, (hi - lo) / 2, "spruce" in me.name)
                    c0, h, sp = cache[me.name]; k = lump[rs.randint(8)][:, None]
                    V = SV * k
                    if sp: V = V * np.array((1, 1, 1.0)) * np.where(V[:, 2:] > 0, np.array([[1, 1, 1]]) * 1.0, 1.0); V[:, :2] *= np.clip(0.95 - 0.75 * V[:, 2:], 0.12, 1.3)
                    V = V * h + c0
                    put(V @ M[:3, :3].T + M[:3, 3], SF, np.zeros(len(SF)), ob); continue
                if me.name not in cache: cache[me.name] = tris(me)
                V, F, P = cache[me.name]
                put(V @ M[:3, :3].T + M[:3, 3], F, P, ob)
        V = np.concatenate(VV); F = np.concatenate(FF); self.pi = np.concatenate(self.pi); self.oi = np.concatenate(self.oi)
        print("BVH", len(V), "points", len(F), "triangles", round(time.time() - t0, 1), "s", flush=True)
        self.t = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True, epsilon=0.0)
        self.mw = [o.matrix_world.copy() for o in self.ob]
        print("BVH built", round(time.time() - t0, 1), "s", flush=True)

    def ray_cast(self, dg, O, D, distance=1e9):
        p, n, i, d = self.t.ray_cast(O, D, distance)
        if p is None: return False, None, None, None, None, None
        k = self.oi[i]
        return True, p, n, int(self.pi[i]), self.ob[k], self.mw[k]
