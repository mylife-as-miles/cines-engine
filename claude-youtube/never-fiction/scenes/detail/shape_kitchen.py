"""The outlines of her_kitchen: the runner gets a turned and sewn hem that is not ruled, with a few loose ends; the edge of the
table has been knocked by chairs for years."""
import math

import bpy
import numpy as np

from detail import shape_tools as t
from detail.shape_tools import N3, Eyes, bite, objects, rng, smooth

HEM, STEP = 0.0075, 0.0105


def runner(eyes, rs):
    """Cloth folded over once along all four sides and sewn by hand."""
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
        sew(ob, P, N, us, vs, W, L, rs)
        ends(ob, P, us, vs, eyes, rs)


def standing(xy, z):
    """How far a place on the table is from the nearest thing that stands on it."""
    d = np.full(xy.shape[:-1], 1.0)
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name.startswith(("runner", "k_", "steam", "smoke", "cast_")):
            continue
        M, B = t.world(o), np.array(o.bound_box)
        B = B @ M[:3, :3].T + M[:3, 3]
        a, b = B.min(0), B.max(0)
        if a[2] < z + 0.012 and b[2] > z - 0.004 and (b - a)[:2].max() < 0.5:
            d = np.minimum(d, np.linalg.norm(np.maximum(np.maximum(a[:2] - xy, xy - b[:2]), 0), axis=-1))
    return d


def sew(ob, P, N, us, vs, W, L, rs):
    """Small stitches along the fold, by hand: not all the same length."""
    def at(u, v):
        a, b = np.interp(u, us, np.arange(len(us))), np.interp(v, vs, np.arange(len(vs)))
        i, j = np.minimum(a.astype(int), len(us) - 2), np.minimum(b.astype(int), len(vs) - 2)
        f, g = (a - i)[:, None], (b - j)[:, None]
        return [(X[j, i] * (1 - f) + X[j, i + 1] * f) * (1 - g) + (X[j + 1, i] * (1 - f) + X[j + 1, i + 1] * f) * g for X in (P, N)]
    lines = []
    for side in range(4):
        long_ = L if side < 2 else W
        s = 0.006
        while s < long_ - 0.008:
            l = rs.uniform(0.0020, 0.0031)
            q = s + np.array((0.0, 0.25, 0.75, 1.0)) * l
            off = 0.0066 + rs.normal(0, 0.00022)
            c = np.full(4, off if side % 2 == 0 else (W if side < 2 else L) - off)
            p, n = at(c, q) if side < 2 else at(q, c)
            lines.append(p + n * (np.array((0.0004, 0.0011, 0.0011, 0.0004)) + 0.0002)[:, None])
            s += l + rs.uniform(0.0011, 0.0019)
    V, Q = t.tubes("runner_stitches", lines, 0.00024, None, sides=5)
    o = t.new_object("runner_stitches", V, Q, list(ob.data.materials), like=ob, sharp=None)
    uv = o.data.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.full(len(o.data.loops) * 2, 0.016, np.float32))


def ends(ob, P, us, vs, eyes, rs):
    """Three loose ends of yarn beside the cloth, where nothing stands."""
    lines, top = [], float(np.median(P[..., 2]))
    want = [(s, v) for v in rs.permutation(np.arange(0.06, vs[-1] - 0.06, 0.03)) for s in (0, -1)]
    for s, v in want:
        j = int(np.argmin(np.abs(vs - v)))
        p, out = P[j, s].copy(), P[j, s] - P[j, s + 1 if s == 0 else s - 1]
        out[2] = 0
        out /= np.linalg.norm(out)
        if len(lines) == 3 or eyes.scale(p)[0] < 1.0 or not t.clear(p + out * 0.012, 0.022, ("runner", "k_table", "k_", "cast_")):
            continue
        if any(np.linalg.norm(p - q[0]) < 0.12 for q in lines):
            continue
        lines.append(t.thread(p - out * 0.0015 - (0, 0, 0.0002), out + rs.normal(0, 0.5, 3), rs.uniform(0.012, 0.026), rs, z=top - 0.00045))
    if lines:
        V, Q = t.tubes("runner_threads", lines, 0.00019, None, sides=5)
        o = t.new_object("runner_threads", V, Q, list(ob.data.materials), like=ob, sharp=None)
        o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.full(len(o.data.loops) * 2, 0.016, np.float32))


def saucers(eyes):
    """Thrown by hand: its rim is not quite round or level, and one small piece of it is gone on the side towards us."""
    from romania_table_kit import lathe_geo
    for ob in objects("ash_saucer"):
        V, M = t.points(ob), t.world(ob)
        r = np.hypot(V[:, 0], V[:, 1])
        k = (np.abs(V[:, 1]) < 1e-7) & (V[:, 0] >= -1e-9)
        A, F = lathe_geo(np.column_stack([r[k], V[k, 2]]), 420)
        rr, R = np.hypot(A[:, 0], A[:, 1]), r.max()
        a = np.arctan2(A[:, 1], A[:, 0])
        w = np.clip(rr / R, 0, 1) ** 4
        A[:, :2] *= (1 + 0.009 * w * np.sin(2 * a + 0.6) + 0.004 * w * np.sin(5 * a + 2))[:, None]
        A[:, 2] += w * (0.00045 * np.sin(2 * a - 1.0) + 0.0003 * np.sin(3 * a + 1.2))
        e = np.asarray(eyes.c[0]["loc"], float) - M[:3, 3]
        b = math.atan2(e[1], e[0]) - 0.40
        z = A[rr > R * 0.985][:, 2].max()
        A = bite((math.cos(b) * (R + 0.0010), math.sin(b) * (R + 0.0010), z + 0.0006), (0.0042, 0.0042, 0.0032), 0.22, 3, 420.0)(A)
        F = [np.asarray(f) for f in (F if isinstance(F, list) else [F])]
        T = np.concatenate([np.full(len(f), f.shape[1]) for f in F])
        old = ob.data
        ob.data = t.build(old.name, A, np.concatenate([f.ravel() for f in F]), np.concatenate([[0], np.cumsum(T)[:-1]]), np.zeros(len(T), int), list(old.materials), None, None, 50)


def table(eyes, rs):
    """The same table top, its edge fine enough for a dozen small dents and a line that is worn rounder where somebody sits."""
    for ob in objects("k_table_top"):
        V, M = t.points(ob), t.world(ob)
        x, y, h = np.abs(V[:, 0]).max(), np.abs(V[:, 1]).max(), V[:, 2].max()
        r = 0.040
        sides = [2 * (y - r), r * math.pi / 2, 2 * (x - r), r * math.pi / 2] * 2
        mark = np.concatenate([[0], np.cumsum(sides)])

        def ring(s):
            k = np.clip(np.searchsorted(mark, s, side="right") - 1, 0, 7)
            f = s - mark[k]
            o = np.zeros((len(s), 4))                                                       # place and the way out
            for q in range(8):
                i = k == q
                turn = (q // 2) * math.pi / 2
                wx, wy = (x, y) if (q // 2) % 2 == 0 else (y, x)
                if q % 2 == 0:
                    a, b, n = np.full(i.sum(), wx), -(wy - r) + f[i], np.tile((1.0, 0.0), (i.sum(), 1))
                else:
                    w = f[i] / r
                    a, b, n = wx - r + r * np.cos(w), wy - r + r * np.sin(w), np.stack([np.cos(w), np.sin(w)], 1)
                c, d = math.cos(turn), math.sin(turn)
                o[i] = np.stack([a * c - b * d, a * d + b * c, n[:, 0] * c - n[:, 1] * d, n[:, 0] * d + n[:, 1] * c], 1)
            return o
        s = np.arange(0, mark[-1], 0.004)
        q = ring(s)
        seen = eyes.scale(np.column_stack([q[:, :2] + M[:2, 3], np.full(len(q), h)]))
        pick = s[seen > max(0.8, 0.35 * seen.max())]
        if not len(pick):
            continue
        dents = np.sort(rs.choice(pick, min(13, len(pick)), False))
        size = rs.uniform(0.0025, 0.0060, len(dents))
        fine = np.concatenate([np.arange(-1.9, 1.91, 0.24) * z + d for d, z in zip(dents, size)])
        base = np.arange(0, mark[-1], 0.010)
        s = np.unique(np.round(np.concatenate([base, mark[:-1], fine % mark[-1]]), 5))
        s = s[np.concatenate([[True], np.diff(s) > 2e-4])]
        q = ring(s)
        prof = np.array([(-0.0060, -0.0240), (-0.0020, -0.0222), (0.0, -0.0190), (0.0, -0.0140), (0.0, -0.0095), (0.0, -0.0070), (-0.0004, -0.0050),
                         (-0.0012, -0.0031), (-0.0024, -0.0016), (-0.0040, -0.0006), (-0.0060, 0.0), (-0.0085, 0.0), (-0.0120, 0.0), (-0.0200, 0.0)])
        e, z = prof[:, 0][:, None], prof[:, 1][:, None]
        worn = 0.5 + 0.5 * N3.sum(np.column_stack([q[:, :2], np.zeros(len(q))]), 5.0, 2)
        k = np.exp(-((z + 0.0022) / 0.0035) ** 2) * 0.0011 * worn                            # rounder here, less there
        R = np.stack([q[:, 0] + q[:, 2] * (e - k), q[:, 1] + q[:, 3] * (e - k), h + z - k * 0.7], -1)
        P = R.reshape(-1, 3)
        for d, w in zip(dents, size):
            c = ring(np.array([d]))[0]
            deep = rs.uniform(0.28, 0.45)
            low = rs.uniform(-0.0030, 0.0)
            out = np.array((c[2], c[3], 0.9)) / math.hypot(1.0, 0.9)
            m = np.array((c[0] - c[2] * 0.0018, c[1] - c[3] * 0.0018, h - 0.0018 + low)) + out * w * (1 - deep)
            P = bite(m, (w, w, w * rs.uniform(0.7, 1.1)), 0.16, int(1e4 * d), 300.0)(P)
        n, m = len(q), len(prof)
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij")
        jn = (j + 1) % n
        F = np.stack([i * n + j, i * n + jn, (i + 1) * n + jn, (i + 1) * n + j], -1).reshape(-1, 4)
        L = np.concatenate([F.ravel(), np.arange(n)[::-1], (m - 1) * n + np.arange(n)])
        S = np.concatenate([np.arange(len(F)) * 4, [F.size, F.size + n]])
        old = ob.data
        ob.data = t.build(old.name, P, L, S, np.zeros(len(S), int), list(old.materials), None, None, 50)
        for mod in [q for q in ob.modifiers if q.type == "BEVEL"]:
            ob.modifiers.remove(mod)


def dress(cam=None):
    eyes = Eyes("her_kitchen", cam, ("cups", "cups_close", "place", "place_dusk", "phone"))
    runner(eyes, rng("her_kitchen", "runner"))
    table(eyes, rng("her_kitchen", "table"))
    saucers(eyes)
