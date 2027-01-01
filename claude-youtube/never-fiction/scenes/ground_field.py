"""ground_field: a distance field of everything that stands on the ground, so that things grow out of a place instead of lying on it.

The author's idea (1 January 2027): let every part of a place know what is near it. A field for a game covers hundreds of metres in
6 cm cells and is asked anew for every picture; a film stands still, so ours covers only what the camera sees, in 1 cm cells, and is
measured once. Light, shade and bounce need no field here: Cycles follows the real surfaces.

    F = Field((x0, y0, x1, y1), ground=street.ground)      # cuts all meshes just above the ground, measures the distance to the cuts
    F.weather("flags", "joint dirt", "concrete")           # ground: damp, dirt, then moss toward whatever stands there
    F.foot("galvanised", rise=0.14)                        # what stands there: splashed mud and moss at its foot
    F.grit(1500)                                           # small stones and crumbs that collect along it
"""
import math

import bpy
import numpy as np

LEVELS = (0.010, 0.030, 0.055)                              # metres above the ground at which the meshes are cut


def distances(hit, reach=60):
    """Exact distance in cells from every cell to the nearest hit, up to `reach` cells (farther is `reach` or a little more)."""
    h, w = hit.shape; g = np.where(hit, 0.0, 4.0 * reach).astype(np.float32)
    for y in range(1, h): g[y] = np.minimum(g[y], g[y - 1] + 1)
    for y in range(h - 2, -1, -1): g[y] = np.minimum(g[y], g[y + 1] + 1)
    g *= g; out = g.copy()
    for k in range(1, min(reach, w - 1) + 1):
        np.minimum(out[:, k:], g[:, :-k] + k * k, out=out[:, k:]); np.minimum(out[:, :-k], g[:, k:] + k * k, out=out[:, :-k])
    return np.sqrt(out)


class _Nodes:
    def __init__(s, mat): s.t = mat.node_tree
    def new(s, kind, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, clamp=False):
        n = s.new("ShaderNodeMath", operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return n.outputs[0]
    def near(s, d, to):
        """1 at the thing, 0 from `to` on, smooth."""
        n = s.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.put(n.inputs["Value"], d)
        for k, v in (("From Min", 0.0), ("From Max", to), ("To Min", 1.0), ("To Max", 0.0)): s.put(n.inputs[k], v)
        return n.outputs["Result"]
    def ramp(s, v, a, b):
        n = s.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.put(n.inputs["Value"], v)
        for k, q in (("From Min", a), ("From Max", b), ("To Min", 0.0), ("To Max", 1.0)): s.put(n.inputs[k], q)
        return n.outputs["Result"]
    def noise(s, p, scale, detail=3.0):
        n = s.new("ShaderNodeTexNoise"); s.put(n.inputs["Vector"], p); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; return n.outputs[0]
    def mix(s, k, a, b):
        n = s.new("ShaderNodeMix", data_type="RGBA"); s.put(n.inputs[0], k); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def lerp(s, k, a, b):
        n = s.new("ShaderNodeMix", data_type="FLOAT"); s.put(n.inputs[0], k); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return n.outputs[0]


def _was(sock):
    """What fed this socket before: its link, or its number."""
    if sock.is_linked: return sock.links[0].from_socket
    v = sock.default_value
    return tuple(v) if hasattr(v, "__len__") else float(v)


class Field:
    def __init__(s, box, ground=lambda x, y: np.zeros_like(x), cell=0.01, skip=("leaf", "leaves", "grass", "puddle", "kerb"), name="ground field"):
        s.box, s.cell, s.ground = box, cell, ground
        x0, y0, x1, y1 = box
        s.w, s.h = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
        hit = np.zeros((s.h, s.w), bool); s.cut = {}
        dep = bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type != "MESH" or o.hide_render or any(k in o.name.lower() for k in skip): continue
            c = np.array([o.matrix_world @ v for v in map(__import__("mathutils").Vector, o.bound_box)])
            if c[:, 0].max() < x0 or c[:, 0].min() > x1 or c[:, 1].max() < y0 or c[:, 1].min() > y1: continue
            e = o.evaluated_get(dep); me = e.to_mesh()
            n = s._slice(me, np.array(o.matrix_world), hit)
            e.to_mesh_clear()
            if n: s.cut[o.name] = n
        s.hit = hit
        s.d = distances(hit) * cell
        gx, gy = np.meshgrid(x0 + (np.arange(s.w) + .5) * cell, y0 + (np.arange(s.h) + .5) * cell)
        s.z = np.asarray(ground(gx, gy), np.float32)
        px = np.ones((s.h, s.w, 4), np.float32); px[..., 0], px[..., 1], px[..., 2] = s.d, s.z, 0.0
        for q in (px[0], px[-1], px[:, 0], px[:, -1]): q[:, 0] = np.maximum(q[:, 0], 2.0)          # beyond the map nothing is near
        s.img = bpy.data.images.new(name, s.w, s.h, float_buffer=True, is_data=True)
        s.img.pixels.foreach_set(px.ravel()); s.img.update(); s.img.pack()

    def _slice(s, me, M, hit):
        me.calc_loop_triangles(); nt = len(me.loop_triangles)
        if not nt: return 0
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        t = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        x0, y0, x1, y1 = s.box; h = v[:, 2] - np.asarray(s.ground(v[:, 0], v[:, 1])); H = h[t]
        xs, ys = v[t, 0], v[t, 1]
        ok = (H.min(1) < LEVELS[-1]) & (H.max(1) > LEVELS[0]) & (xs.max(1) > x0) & (xs.min(1) < x1) & (ys.max(1) > y0) & (ys.min(1) < y1)
        t, H = t[ok], H[ok]; total = 0
        for L in LEVELS:
            q = (H.min(1) < L) & (H.max(1) >= L)
            if not q.any(): continue
            T, D = t[q], H[q] - L; P = np.full((len(T), 3, 2), np.nan)
            for k in range(3):
                i, j = k, (k + 1) % 3; a, b = D[:, i], D[:, j]; c = (a < 0) != (b < 0); f = (a / np.where(c, a - b, 1.0))[:, None]
                P[:, k] = np.where(c[:, None], v[T[:, i], :2] * (1 - f) + v[T[:, j], :2] * f, np.nan)
            bad = np.isnan(P[..., 0]); keep = bad.sum(1) == 1; P, bad = P[keep], bad[keep]
            g = np.where(bad[:, 0], 1, 0); e = np.where(bad[:, 2], 1, 2); r = np.arange(len(P)); A, B = P[r, g], P[r, e]
            n = np.maximum(np.ceil(np.linalg.norm(B - A, axis=1) / (s.cell * .5)).astype(int), 1) + 1
            idx = np.repeat(r, n); u = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / np.repeat(np.maximum(n - 1, 1), n)
            p = A[idx] * (1 - u[:, None]) + B[idx] * u[:, None]
            ix, iy = ((p[:, 0] - x0) / s.cell).astype(int), ((p[:, 1] - y0) / s.cell).astype(int); o = (ix >= 0) & (ix < s.w) & (iy >= 0) & (iy < s.h)
            hit[iy[o], ix[o]] = True; total += int(o.sum())
        return total

    # ---- what the materials read
    def _read(s, N):
        x0, y0, x1, y1 = s.box; P = N.new("ShaderNodeNewGeometry").outputs["Position"]
        m = N.new("ShaderNodeMapping", vector_type="TEXTURE"); N.put(m.inputs["Vector"], P)
        m.inputs["Location"].default_value = (x0, y0, 0); m.inputs["Scale"].default_value = (x1 - x0, y1 - y0, 1)
        t = N.new("ShaderNodeTexImage", image=s.img, interpolation="Linear", extension="EXTEND"); N.put(t.inputs["Vector"], m.outputs[0])
        c = N.new("ShaderNodeSeparateColor"); N.put(c.inputs[0], t.outputs["Color"])
        z = N.new("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], P)
        return P, c.outputs[0], N.math("SUBTRACT", z.outputs[2], c.outputs[1])

    def _mats(s, names): return [m for m in bpy.data.materials if m.use_nodes and any(m.name == n or m.name.startswith((n + ".", n + " ")) for n in names)]

    def _skins(s, mat): return [n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]

    def _lay(s, N, b, P, dirt, moss, damp):
        """Damp darkens and shines, dirt covers, moss sits on top and has a height."""
        fine = N.noise(P, 190, 3); col = _was(b.inputs["Base Color"])
        col = N.mix(N.math("MULTIPLY", damp, 0.50), col, (0.012, 0.012, 0.011, 1))
        col = N.mix(N.math("MULTIPLY", dirt, 0.90), col, N.mix(fine, (0.016, 0.014, 0.010, 1), (0.058, 0.049, 0.036, 1)))
        col = N.mix(N.math("MULTIPLY", moss, 0.94), col, N.mix(fine, (0.016, 0.030, 0.007, 1), (0.062, 0.094, 0.024, 1)))
        ro = N.lerp(N.math("MULTIPLY", damp, 0.6), _was(b.inputs["Roughness"]), 0.34)
        N.put(b.inputs["Roughness"], N.lerp(N.math("MAXIMUM", dirt, moss), ro, 0.92)); N.put(b.inputs["Base Color"], col)
        up = N.new("ShaderNodeBump"); up.inputs["Distance"].default_value = 0.006; up.inputs["Strength"].default_value = 0.9
        N.put(up.inputs["Height"], N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", dirt, 0.5), moss), N.math("ADD", N.math("MULTIPLY", fine, 0.8), 0.25)))
        if b.inputs["Normal"].is_linked: N.put(up.inputs["Normal"], _was(b.inputs["Normal"]))
        N.put(b.inputs["Normal"], up.outputs[0])

    def weather(s, *names, dirt=0.16, moss=0.085, damp=0.42):
        """Ground materials. dirt, moss, damp: how far from a thing each reaches where it reaches farthest, in metres."""
        for mat in s._mats(names):
            N = _Nodes(mat); P, d, h = s._read(N); low = N.near(N.math("MAXIMUM", h, 0.0), 0.10)     # only near the ground: a sill of the same concrete stays clean
            big, mid = N.ramp(N.noise(P, 1.7, 3), 0.34, 0.68), N.ramp(N.noise(P, 13, 4), 0.30, 0.72)
            reach = lambda m, k=.22: N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", N.math("MULTIPLY", big, 0.45), 1.0), N.math("ADD", N.math("MULTIPLY", mid, 0.55 - k), k)), m)
            D = N.math("MULTIPLY", N.near(d, reach(dirt)), low); W = N.math("MULTIPLY", N.near(d, reach(damp, .35)), low)
            G = N.math("MULTIPLY", N.math("MULTIPLY", N.near(d, reach(moss, .10)), N.ramp(N.noise(P, 3.1, 4), 0.44, 0.58)), low)
            for b in s._skins(mat): s._lay(N, b, P, D, G, W)

    def foot(s, *names, rise=0.14, moss=0.05):
        """What stands there: splashed mud, and some moss at the very bottom."""
        for mat in s._mats(names):
            N = _Nodes(mat); P, d, h = s._read(N); h = N.math("MAXIMUM", h, 0.0); mid = N.ramp(N.noise(P, 17, 4), 0.28, 0.74)
            D = N.near(h, N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", mid, 0.8), 0.2), rise)); G = N.math("MULTIPLY", N.near(h, N.math("MULTIPLY", N.math("ADD", mid, 0.1), moss)), N.ramp(N.noise(P, 6, 3), 0.46, 0.60))
            for b in s._skins(mat): s._lay(N, b, P, D, G, N.near(h, rise * 2.2))

    def grit(s, count=1500, size=(0.0016, 0.0062), reach=0.05, seed=4, where=None):
        """Small stones and crumbs, thick along things, thin away from them. where: only in this box."""
        rs = np.random.RandomState(seed); k = np.exp(-s.d / reach) * (s.d > s.cell * .5); g = rs.uniform(0, 1, (s.h // 9 + 2, s.w // 9 + 2)); k *= np.kron(g, np.ones((9, 9)))[:s.h, :s.w] ** 2
        if where:
            X = s.box[0] + (np.arange(s.w) + .5) * s.cell; Y = s.box[1] + (np.arange(s.h) + .5) * s.cell; k *= ((X > where[0]) & (X < where[2]))[None] * ((Y > where[1]) & (Y < where[3]))[:, None]
        c = np.cumsum(k.ravel()); i = np.searchsorted(c, rs.uniform(0, c[-1], count)); iy, ix = np.divmod(i, s.w)
        x = s.box[0] + (ix + rs.uniform(0, 1, count)) * s.cell; y = s.box[1] + (iy + rs.uniform(0, 1, count)) * s.cell; z = np.asarray(s.ground(x, y))
        f = (1 + 5 ** .5) / 2; V = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]) / math.hypot(1, f)
        T = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        r = size[0] + (size[1] - size[0]) * rs.uniform(0, 1, count) ** 3; W = V[None] * rs.uniform(.65, 1.2, (count, 12, 1)) * np.stack([np.ones(count), rs.uniform(.6, 1, count), rs.uniform(.4, .8, count)], 1)[:, None]
        a = rs.uniform(0, 6.283, count); ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; W = np.stack([W[..., 0] * ca - W[..., 1] * sa, W[..., 0] * sa + W[..., 1] * ca, W[..., 2]], 2) * r[:, None, None] + np.stack([x, y, z + r * .25], 1)[:, None]
        me = bpy.data.meshes.new("grit"); me.from_pydata(W.reshape(-1, 3).tolist(), [], (T[None] + np.arange(count)[:, None, None] * 12).reshape(-1, 3).tolist())
        m = bpy.data.materials.new("grit"); m.use_nodes = True; N = _Nodes(m); b = s._skins(m)[0]
        N.put(b.inputs["Base Color"], N.mix(N.math("POWER", N.new("ShaderNodeNewGeometry").outputs["Random Per Island"], 1.8), (0.026, 0.023, 0.018, 1), (0.21, 0.19, 0.16, 1))); b.inputs["Roughness"].default_value = 0.75
        me.materials.append(m); o = bpy.data.objects.new("grit", me); bpy.context.scene.collection.objects.link(o); return o
