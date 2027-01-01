"""The outline of her_kitchen that is seen: the linen runner. Its edge was ruled; now it has a turned hem and lies in shallow waves.
(Stitches, loose threads, dents in the table's edge and an uneven saucer were tried and taken out: no picture showed them.)"""
import bpy
import numpy as np
from mathutils.kdtree import KDTree

from detail import shape_tools as t
from detail.shape_tools import N3, objects, smooth


def runner():
    """Cloth folded over once along all four sides and sewn."""
    for ob in objects("runner"):
        me = ob.data
        V = t.points(ob)
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        li = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", li)
        UV = np.zeros((len(V), 2))
        UV[li] = uv.reshape(-1, 2)
        W, L = UV.max(0)
        nu = int((UV[:, 1] < 1e-6).sum())
        nv = len(V) // nu
        G = V.reshape(nv, nu, 3)
        edge = np.array((0.0, 0.0011, 0.0035, 0.0060, 0.0072, 0.0084))
        us = np.concatenate([edge, np.linspace(0, W, nu)[1:-1], W - edge[::-1]])
        vs = np.concatenate([edge, np.linspace(0, L, 2 * nv - 1)[2:-2], L - edge[::-1]])
        a, b = us / W * (nu - 1), vs / L * (nv - 1)                                         # the old cloth read between its points
        i, j = np.minimum(a.astype(int), nu - 2), np.minimum(b.astype(int), nv - 2)
        fa, fb = (a - i)[None, :, None], (b - j)[:, None, None]
        P = ((G[j][:, i] * (1 - fa) + G[j][:, i + 1] * fa) * (1 - fb) + (G[j + 1][:, i] * (1 - fa) + G[j + 1][:, i + 1] * fa) * fb)
        du, dv = np.gradient(P, us, axis=1), np.gradient(P, vs, axis=0)
        N = np.cross(du, dv)
        N /= np.linalg.norm(N, axis=2, keepdims=True)
        if N[..., 2].mean() < 0:
            N = -N
        U, Q = np.meshgrid(us, vs)
        eu, ev = np.minimum(U, W - U), np.minimum(Q, L - Q)
        e = np.minimum(eu, ev)
        thick = smooth(0.0, 0.0011, e + 0.0006) * (1 - smooth(0.0060, 0.0084, e))           # 1 where the cloth lies double
        thick *= smooth(0.0005, 0.0060, pressed(P, float(np.median(P[..., 2]))))             # and is pressed flat where a fork or a mug lies across it
        # sewn cloth pulls: the edge runs in and out by a millimetre or two, and puckers a little between the stitches
        sway = 0.0016 * N3.sum(np.stack([Q * 1.0, np.where(U > W / 2, 3.0, 8.0), 0 * Q], -1), 11.0, 3)
        end = 0.0018 * N3.sum(np.stack([U * 1.0, np.where(Q > L / 2, 5.0, 1.0), 0 * Q], -1), 12.0, 3)
        ru, rv = du / np.linalg.norm(du, axis=2, keepdims=True), dv / np.linalg.norm(dv, axis=2, keepdims=True)
        P = P + ru * (sway * (1 - smooth(0.0, 0.035, eu)))[..., None] + rv * (end * (1 - smooth(0.0, 0.035, ev)))[..., None]
        puck = 0.00035 * np.maximum(N3.at(np.stack([U * 1.0, Q, 0 * Q + 2.0], -1), 75.0), 0) * (1 - smooth(0.004, 0.016, e))
        P = P + N * (0.0005 * thick + puck)[..., None]
        # it was ironed some weeks ago: shallow waves along the free parts of its edges, none under what stands on it
        free = smooth(0.006, 0.045, standing(P[..., :2], float(np.median(P[..., 2]))))
        side = np.stack([Q * 1.0, np.where(U > W / 2, 2.0, 6.0), 0 * Q], -1)
        wave = 0.0042 * np.maximum(N3.at(side + 1.7, 12.0) + 0.15, 0) * np.exp(-eu / 0.030)
        wave = np.maximum(wave, 0.0050 * np.maximum(N3.at(np.stack([U * 1.0, np.where(Q > L / 2, 4.0, 1.0), 0 * Q], -1), 13.0) + 0.1, 0) * np.exp(-ev / 0.035))
        P[..., 2] += wave * free
        m, n = P.shape[:2]
        F = t.grid(m, n)
        flip = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]) @ N[0, 0] < 0
        F = F[:, ::-1] if flip else F
        flat = np.stack([U, Q], -1).reshape(-1, 2)
        new = t.build(me.name, P.reshape(-1, 3), F.ravel(), np.arange(len(F)) * 4, np.zeros(len(F), int), list(me.materials), None, flat[F.ravel()], None)
        ob.data = new
        g = ob.vertex_groups.new(name="hem")
        level = np.round(thick.ravel() * 8).astype(int)
        for q in range(1, 9):
            g.add(np.where(level == q)[0].tolist(), q / 8, "REPLACE")
        for mod in ob.modifiers:
            if mod.type == "SOLIDIFY":
                mod.vertex_group, mod.thickness_vertex_group, mod.thickness = "hem", mod.thickness / 0.0021, 0.0021


def things(z):
    """What stands or lies on the cloth, in any hour of this table, with its world box."""
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name.startswith(("runner", "k_", "steam", "smoke", "cast_")):
            continue
        M, B = t.world(o), np.array(o.bound_box)
        B = B @ M[:3, :3].T + M[:3, 3]
        a, b = B.min(0), B.max(0)
        if a[2] < z + 0.012 and b[2] > z - 0.004 and (b - a)[:2].max() < 0.5:
            yield o, M, a, b


def pressed(P, z):
    """How far each point of the cloth is from the underside of a thing that touches it."""
    S = [np.full((1, 3), 9.0)]
    for o, M, _, _ in things(z):
        V = t.points(o) @ M[:3, :3].T + M[:3, 3]
        C = np.array([np.mean(V[list(f.vertices)], 0) for f in o.data.polygons]).reshape(-1, 3)
        E = np.empty(len(o.data.edges) * 2, np.int32)
        o.data.edges.foreach_get("vertices", E)
        E = V[E.reshape(-1, 2)]
        W = np.concatenate([V, C] + [E[:, 0] + (E[:, 1] - E[:, 0]) * f for f in (0.2, 0.4, 0.6, 0.8)])
        S.append(W[W[:, 2] < z + 0.004])
    S = np.concatenate(S)
    S = np.unique(np.round(S[:, :2] / 0.0015).astype(int), axis=0) * 0.0015
    T = KDTree(len(S))
    for i, (x, y) in enumerate(S):
        T.insert((x, y, 0.0), i)
    T.balance()
    return np.array([T.find((x, y, 0.0))[2] for x, y in P[..., :2].reshape(-1, 2)]).reshape(P.shape[:-1])


def standing(xy, z):
    """How far a place on the table is from the nearest thing that stands on it."""
    d = np.full(xy.shape[:-1], 1.0)
    for _, _, a, b in things(z):
        d = np.minimum(d, np.linalg.norm(np.maximum(np.maximum(a[:2] - xy, xy - b[:2]), 0), axis=-1))
    return d


def dress(cam=None):
    runner()
