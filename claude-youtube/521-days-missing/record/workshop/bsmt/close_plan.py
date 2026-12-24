"""Where a camera over her shoulder sees the phone's screen and her hands, and nothing of her face (counted without her hair as cover)."""
import math
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def world(o, dg):
    e = o.evaluated_get(dg); d = e.data
    P = np.empty((len(d.vertices) if o.type == "MESH" else len(d.points)) * 3, np.float32); d.attributes["position"].data.foreach_get("vector", P)
    M = np.array(e.matrix_world); return P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], d
def run(who, table=True):
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, n = [], [], 0; parts = {}
    for o in who.objects:
        if o.type != "MESH" or o.hide_render: continue
        P, d = world(o, dg); parts[o.name] = P
        d.calc_loop_triangles(); T = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get("vertices", T)
        print(f"PLAN {o.name}: {len(P)} vertices, x {P[:,0].min():.2f}..{P[:,0].max():.2f} y {P[:,1].min():.2f}..{P[:,1].max():.2f} z {P[:,2].min():.2f}..{P[:,2].max():.2f}, materials {[s.name for s in o.material_slots]}", flush=True)
        if o in who.phones or any(w in o.name.lower() for w in ("lash", "brow", "tear")): continue
        V.append(P); F.append(T.reshape(-1, 3) + n); n += len(P)
    bvh = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
    H = [world(o, dg)[0] for o in who.objects if o.type == "CURVES" and "brow" not in o.name.lower() and "lash" not in o.name.lower()]
    H = np.concatenate(H) if H else np.zeros((0, 3), np.float32)
    H = H[:: max(1, len(H) // 60000)]
    kd = KDTree(len(H)); [kd.insert(p, i) for i, p in enumerate(H.tolist())]; kd.balance()
    c, nrm, (w, l) = who.screen_world(); f = who.front()
    eyes = [P for n_, P in parts.items() if "eye" in n_.lower() and "lash" not in n_.lower() and "brow" not in n_.lower()]
    body = next(P for n_, P in parts.items() if "body" in n_.lower())
    eye = np.concatenate(eyes).mean(0) if eyes else None
    rig = bpy.data.objects.get(who.cid + "_rig"); hb = rig.pose.bones["head"]; hm = rig.matrix_world
    head = np.array((hm @ hb.head + hm @ hb.tail) / 2)
    print("PLAN phone", [round(v, 3) for v in c], "normal", [round(v, 3) for v in nrm], "size", round(w, 4), round(l, 4), "front", [round(v, 3) for v in f], "head", head.round(3), "eyes", None if eye is None else eye.round(3), flush=True)
    ff = (np.array(eye) - head) if eye is not None else np.array(f); ff /= np.linalg.norm(ff)
    d = body - head; r = np.linalg.norm(d, axis=1); face = body[(r < 0.17) & ((d @ ff) / np.maximum(r, 1e-6) > math.cos(math.radians(80)))]
    face = face[:: max(1, len(face) // 400)]
    hands = body[np.linalg.norm(body - np.array(c), axis=1) < 0.13]; hands = hands[:: max(1, len(hands) // 150)]
    # the screen's own axes
    rm = who.phones[0].matrix_world.to_3x3(); ax = sorted((rm.col[i].normalized() for i in range(3)), key=lambda a: abs(a.dot(nrm)))[:2]
    s = [(rm.col[i].length * who.phones[0].dimensions[i] / max(who.phones[0].scale[i], 1e-6)) for i in range(3)]
    bb = [Vector(q) for q in who.phones[0].bound_box]; W = [who.phones[0].matrix_world @ q for q in bb]
    ext = lambda a: max(q.dot(a) for q in W) - min(q.dot(a) for q in W)
    a, b = sorted(ax, key=ext)
    scr = [c + a * (u * w * 0.46) + b * (v * l * 0.46) + nrm * 0.004 for u in np.linspace(-1, 1, 5) for v in np.linspace(-1, 1, 9)]
    def clear(p, q, hair=True):
        p, q = Vector(p), Vector(q); v = q - p; L = v.length; v.normalize()
        if bvh.ray_cast(p, v, L - 0.004)[0] is not None: return False
        if hair:
            for t in np.arange(0.0, L, 0.012):
                x = p + v * t
                if (x - Vector(head)).length < 0.45 and kd.find(x)[2] < 0.010: return False
        return True
    az0 = math.atan2(f.x, -f.y); out = []
    for az in range(105, 256, 10):
        for el in (30, 40, 50, 58, 64, 70, 75, 80, 85, 88):
            for dist in (0.9, 1.25):
                A, E = az0 + math.radians(az), math.radians(el)
                cam = c + Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))) * dist
                if cam.z > 2.2: continue
                sv = np.mean([clear(cam, q) for q in scr]); 
                if sv < 0.04: continue
                hv = np.mean([clear(cam, q) for q in hands]); fv = np.mean([clear(cam, q, False) for q in face]); fh = np.mean([clear(cam, q) for q in face])
                out.append((sv, hv, fv, fh, az, el, dist, tuple(round(x, 3) for x in cam), round((cam - c).normalized().dot(nrm), 2)))
    print(f"PLAN {len(out)} places see something of the screen; face points {len(face)}, hand points {len(hands)}", flush=True)
    for t in sorted(out, key=lambda t: (t[3] > 0.0, t[2] > 0.0, -t[0] - 0.4 * t[1]))[:26]:
        print("PLAN screen %.2f hands %.2f face (no hair) %.3f face %.3f  az %d el %d dist %.2f loc %s cos %.2f" % t, flush=True)
    return out
