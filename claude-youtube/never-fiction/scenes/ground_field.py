"""ground_field: a distance field of everything that stands on the ground, so that things grow out of a place instead of lying on it.

The author's idea (1 January 2027): let every part of a place know what is near it. A field for a game covers hundreds of metres in
6 cm cells and is asked anew for every picture; a film stands still, so ours covers only what the camera sees, in 1 cm cells, and is
measured once. Light, shade and bounce need no field here: Cycles follows the real surfaces.

    F = Field((x0, y0, x1, y1), ground=street.ground)      # cuts all meshes just above the ground, measures the distance to the cuts
    F.weather("flags", "joint dirt", "concrete")           # ground: damp, leaf mould, a green film, then moss toward whatever stands there
    F.foot("galvanised", rise=0.14)                        # what stands there: splashed mud and green at its foot
    F.cushions()                                           # the thickest moss as real small cushions, with an outline and a shadow
    F.grit(1500)                                           # small stones and crumbs that collect along it

How much grows where is worked out once, in numbers, and kept in one picture (red mould, green moss, blue damp, alpha the ground's height);
a material only reads it and adds one fine noise for the ragged edge. Joints between slabs are the stage's own affair: nothing is added in them.

    F.pave(("flags",), ("kerb",), ("road",), gutter)       # the paving itself: grime along the slabs' edges, damp that dries in patches, lichen, gum, silt in the gutter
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
    def tint(s, k, a, by):
        """A colour multiplied by another, by k."""
        n = s.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); s.put(n.inputs[0], k); s.put(n.inputs[6], a); s.put(n.inputs[7], by); return n.outputs[2]
    def lerp(s, k, a, b):
        n = s.new("ShaderNodeMix", data_type="FLOAT"); s.put(n.inputs[0], k); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return n.outputs[0]


def picture(name, px):
    """Four maps of 0..1 as one picture of bytes: a float one of a street takes 36 MB and its packed copy as much again, and a denoiser that
    runs out of memory says nothing and leaves the grain in."""
    im = bpy.data.images.new(name, px.shape[1], px.shape[0], alpha=True, is_data=True); im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(px.ravel()); im.update(); return im


def _was(sock):
    """What fed this socket before: its link, or its number."""
    if sock.is_linked: return sock.links[0].from_socket
    v = sock.default_value
    return tuple(v) if hasattr(v, "__len__") else float(v)


class Field:
    def __init__(s, box, ground=lambda x, y: np.zeros_like(x), cell=0.01, skip=("leaf", "leaves", "grass", "puddle", "kerb"), name="ground field", on=()):
        """on: names of the meshes that are walked on; what is strewn lies on them, also where one slab has sunk."""
        s.box, s.cell, s.ground, s.on, s.bvh = box, cell, ground, on, None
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
        s.d = distances(hit, int(0.6 / cell)) * cell
        gx, gy = np.meshgrid(x0 + (np.arange(s.w) + .5) * cell, y0 + (np.arange(s.h) + .5) * cell)
        s.z = np.asarray(ground(gx, gy), np.float32)
        s.name, s.grown = name, {}

    def _slice(s, me, M, hit, levels=LEVELS):
        me.calc_loop_triangles(); nt = len(me.loop_triangles)
        if not nt: return 0
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        t = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        x0, y0, x1, y1 = s.box; h = v[:, 2] - np.asarray(s.ground(v[:, 0], v[:, 1])); H = h[t]
        xs, ys = v[t, 0], v[t, 1]
        ok = (H.min(1) < levels[-1] + 1e-6) & (H.max(1) > levels[0] - 1e-6) & (xs.max(1) > x0) & (xs.min(1) < x1) & (ys.max(1) > y0) & (ys.min(1) < y1)
        t, H = t[ok], H[ok]; total = 0
        for L in levels:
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

    def sunk(s, x, y, grain=0.03):
        """How far the real paving lies above or below the smooth ground at these points: the middle one of nine rays in each small square, so a joint does not count."""
        from mathutils.bvhtree import BVHTree
        x, y = np.asarray(x, float), np.asarray(y, float)
        if not s.on or not x.size: return np.zeros_like(x)
        if s.bvh is None:
            sq = 0.25; near = np.zeros((int((s.box[3] - s.box[1]) / sq) + 3, int((s.box[2] - s.box[0]) / sq) + 3), np.int32); cx = lambda v: np.clip(((v - s.box[0]) / sq).astype(int), 0, near.shape[1] - 2); cy = lambda v: np.clip(((v - s.box[1]) / sq).astype(int), 0, near.shape[0] - 2)
            near[cy(y.ravel()) + 1, cx(x.ravel()) + 1] = 1; near = near.cumsum(0).cumsum(1); V, F, n = [], [], 0                     # only the paving under these points
            for o in bpy.data.objects:
                if o.type != "MESH" or o.hide_render or o.name.split(".")[0] not in s.on: continue
                me = o.data; M = np.array(o.matrix_world); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
                me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); a, b = v[t, 0], v[t, 1]
                t = t[(a.max(1) > s.box[0]) & (a.min(1) < s.box[2]) & (b.max(1) > s.box[1]) & (b.min(1) < s.box[3])]; i0, i1, j0, j1 = cy(v[t, 1].min(1)), cy(v[t, 1].max(1)) + 1, cx(v[t, 0].min(1)), cx(v[t, 0].max(1)) + 1
                t = t[near[i1, j1] - near[i0, j1] - near[i1, j0] + near[i0, j0] > 0]
                if not len(t): continue
                u, i = np.unique(t, return_inverse=True)
                V += v[u].tolist(); F += (i.reshape(-1, 3) + n).tolist(); n += len(u)
            s.bvh = BVHTree.FromPolygons(V, F, all_triangles=True) if F else False
        if not s.bvh: return np.zeros_like(x)
        q, inv = np.unique(np.stack([np.floor(x.ravel() / grain), np.floor(y.ravel() / grain)], 1), axis=0, return_inverse=True); a = (np.arange(3) + 0.5) / 3; ox, oy = (k.ravel() for k in np.meshgrid(a, a))
        X, Y = (q[:, :1] + ox) * grain, (q[:, 1:] + oy) * grain; Z = np.asarray(s.ground(X, Y), float) + np.zeros_like(X); r = np.zeros_like(X)
        for i in np.ndindex(*X.shape):
            h = s.bvh.ray_cast((X[i], Y[i], Z[i] + 0.05), (0, 0, -1), 0.10)[0]; r[i] = h.z - Z[i] if h else 0.0
        s.bvh = None; return np.median(r, 1)[inv].reshape(x.shape)

    # ---- how much grows where
    def _fbm(s, size, seed, octaves=4):
        """Smooth noise over the map, about 0..1; size: metres of its largest lumps."""
        rs = np.random.RandomState(seed); out = np.zeros((s.h, s.w), np.float32); amp, tot = 1.0, 0.0
        for k in range(octaves):
            c = max(size / 2 ** k / s.cell, 1.01); g = rs.uniform(0, 1, (int(s.h / c) + 3, int(s.w / c) + 3)).astype(np.float32)
            y, x = np.arange(s.h) / c, np.arange(s.w) / c; iy, ix = y.astype(int), x.astype(int); fy, fx = y - iy, x - ix
            fy, fx = (fy * fy * (3 - 2 * fy))[:, None].astype(np.float32), (fx * fx * (3 - 2 * fx))[None].astype(np.float32)
            a = g[iy][:, ix] * (1 - fx) + g[iy][:, ix + 1] * fx; b = g[iy + 1][:, ix] * (1 - fx) + g[iy + 1][:, ix + 1] * fx
            out += amp * (a * (1 - fy) + b * fy); tot += amp; amp *= 0.55
        return np.clip((out / tot - 0.5) * 1.7 + 0.5, 0, 1)

    def grow(s, dirt=0.16, moss=0.085, damp=0.42, seed=0):
        """Measure mould, moss and damp for these reaches (metres, where each goes farthest) and keep them as one picture."""
        key = (dirt, moss, damp, seed)
        if key in s.grown: return s.grown[key]
        near = lambda d, to: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / np.maximum(to, 1e-4), 0, 1))
        broad, mid = s._fbm(1.1, seed + 1), s._fbm(0.16, seed + 2)
        D = near(s.d, dirt * (0.06 + 0.60 * broad ** 1.5 + 0.55 * mid)) ** 0.7
        place = np.clip((s._fbm(0.75, seed + 3) - 0.36) / 0.22, 0, 1)                                 # moss takes some stretches and leaves others
        G = near(s.d, moss * (0.15 + 0.35 * broad + 0.75 * s._fbm(0.07, seed + 4))) ** 0.6 * place
        W = near(s.d, damp * (0.30 + 0.45 * broad + 0.40 * mid))
        s.low, s.tall = float(s.z.min()) - 1e-3, float(np.ptp(s.z)) + 2e-3
        px = np.stack([D, G, W, (s.z - s.low) / s.tall], 2).astype(np.float32)
        for q in (px[0], px[-1], px[:, 0], px[:, -1]): q[:, :3] = 0.0                                 # beyond the map nothing grows
        im = picture(f"{s.name} {len(s.grown)}", px)
        s.grown[key] = (im, D, G, W); return s.grown[key]

    # ---- what the materials read
    def _read(s, N, im):
        x0, y0, x1, y1 = s.box; P = N.new("ShaderNodeNewGeometry").outputs["Position"]
        m = N.new("ShaderNodeMapping", vector_type="TEXTURE"); N.put(m.inputs["Vector"], P)
        m.inputs["Location"].default_value = (x0, y0, 0); m.inputs["Scale"].default_value = (x1 - x0, y1 - y0, 1)
        t = N.new("ShaderNodeTexImage", image=im, interpolation="Linear", extension="EXTEND"); N.put(t.inputs["Vector"], m.outputs[0])
        c = N.new("ShaderNodeSeparateColor"); N.put(c.inputs[0], t.outputs["Color"])
        z = N.new("ShaderNodeSeparateXYZ"); N.put(z.inputs[0], P)
        return P, c.outputs, N.math("SUBTRACT", z.outputs[2], N.math("ADD", N.math("MULTIPLY", t.outputs["Alpha"], s.tall), s.low))

    def _mats(s, names): return [m for m in bpy.data.materials if m.use_nodes and any(m.name == n or m.name.startswith((n + ".", n + " ")) for n in names)]

    def _skins(s, mat): return [n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]

    def _lay(s, N, b, fine, dirt, moss, damp, film):
        """Damp darkens, a film of algae greens, mould covers, moss sits on top and has a height. Neither mould nor moss shines."""
        col = _was(b.inputs["Base Color"])
        col = N.tint(N.math("MULTIPLY", damp, 0.80), col, (0.44, 0.45, 0.43, 1))
        col = N.tint(N.math("MULTIPLY", film, 0.85), col, (0.52, 0.78, 0.34, 1))
        col = N.mix(N.math("MULTIPLY", dirt, 0.92), col, N.mix(fine, (0.010, 0.008, 0.006, 1), (0.052, 0.042, 0.029, 1)))
        col = N.mix(moss, col, N.mix(fine, (0.014, 0.026, 0.005, 1), (0.085, 0.118, 0.026, 1)))
        N.put(b.inputs["Base Color"], col); cover = N.math("MAXIMUM", dirt, moss); bare = N.math("SUBTRACT", 1.0, cover)
        ro = N.lerp(N.math("MULTIPLY", damp, 0.5), _was(b.inputs["Roughness"]), 0.42)
        N.put(b.inputs["Roughness"], N.lerp(cover, ro, 0.93)); N.put(b.inputs["Specular IOR Level"], N.lerp(cover, _was(b.inputs["Specular IOR Level"]), 0.22))
        N.put(b.inputs["Coat Weight"], N.math("MULTIPLY", _was(b.inputs["Coat Weight"]), bare))
        up = N.new("ShaderNodeBump"); up.inputs["Distance"].default_value = 0.005; up.inputs["Strength"].default_value = 0.9
        N.put(up.inputs["Height"], N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", dirt, 0.4), moss), N.math("ADD", N.math("MULTIPLY", fine, 0.8), 0.25)))
        if b.inputs["Normal"].is_linked: N.put(up.inputs["Normal"], _was(b.inputs["Normal"]))
        N.put(b.inputs["Normal"], up.outputs[0])

    def weather(s, *names, **reach):
        """Ground materials. dirt, moss, damp: how far from a thing each reaches where it reaches farthest, in metres."""
        im = s.grow(**reach)[0]
        for mat in s._mats(names):
            N = _Nodes(mat); P, (d, g, w), h = s._read(N, im); low = N.near(N.math("ABSOLUTE", h), 0.10)     # only near the ground: a sill of the same concrete stays clean
            fine = N.noise(P, 210, 3); rag = N.math("MULTIPLY", N.math("SUBTRACT", fine, 0.5), 0.9)
            D = N.math("MULTIPLY", N.ramp(N.math("ADD", d, rag), 0.26, 0.74), low); G = N.math("MULTIPLY", N.ramp(N.math("ADD", g, rag), 0.34, 0.60), low)
            D, G = N.math("MULTIPLY", D, N.ramp(d, 0.0, 0.08)), N.math("MULTIPLY", G, N.ramp(g, 0.0, 0.08)); W = N.math("MULTIPLY", w, low)
            F = N.math("MULTIPLY", N.ramp(w, 0.25, 0.85), N.ramp(N.noise(P, 21, 4), 0.38, 0.66))
            for b in s._skins(mat): s._lay(N, b, fine, D, G, W, N.math("MULTIPLY", F, low))

    def pave(s, slabs, kerbs=(), road=(), gutter=None, seams=("flags",), lichen=26, gum=0.9, seed=11, damp=1.0):
        """The paving away from walls: slabs are darker and duller along some of their edges, dry in patches, carry lichen; the gutter keeps silt.
        slabs, kerbs, road: materials; seams: the meshes whose outlines are the joints; gutter(x, y): metres from the kerb's face out into the road, below 0 on the footway;
        lichen, gum: spots for each square metre; damp: 0 where the slabs have their own patches."""
        hit = np.zeros((s.h, s.w), bool)
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render and o.name.split(".")[0] in seams: s._slice(o.data, np.array(o.matrix_world), hit, (-0.012,))
        near = lambda d, to: (lambda t: t * t * (3 - 2 * t))(np.clip(1 - d / np.maximum(to, 1e-4), 0, 1)); step = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
        d = distances(hit, int(0.32 / s.cell)) * s.cell; broad, mid = s._fbm(0.9, seed), s._fbm(0.10, seed + 1)
        E = near(d, 0.010 + 0.066 * step(0.35, 0.85, broad) * (0.25 + 1.1 * mid)) ** 0.8 * (0.35 + 0.65 * step(0.30, 0.60, broad))
        W = step(0.10, 0.50, near(d, 0.03 + 0.27 * step(0.45, 0.80, s._fbm(0.62, seed + 2)) * (0.55 + 0.9 * s._fbm(0.09, seed + 3)))); G = np.zeros_like(E); X = s.box[0] + (np.arange(s.w) + .5) * s.cell; Y = s.box[1] + (np.arange(s.h) + .5) * s.cell; out = np.ones_like(E)
        if gutter:
            road_ = np.asarray(gutter(*np.meshgrid(X, Y)), np.float32); G = near(road_, 0.05 + 0.24 * broad + 0.10 * mid) ** 0.6 * (road_ > -0.03); out = np.clip(-road_ / 0.02, 0, 1)
        rs = np.random.RandomState(seed); P = np.zeros_like(E); area = (s.box[2] - s.box[0]) * (s.box[3] - s.box[1]); bed = step(0.50, 0.72, s._fbm(0.45, seed + 4)) ** 1.5; n = int(area * (lichen * 5 + gum))
        for k, (x, y) in enumerate(zip(rs.uniform(0, s.w - 1, n), rs.uniform(0, s.h - 1, n))):                     # lichen + , gum -
            old = k >= area * gum
            if old and rs.uniform() > bed[int(y), int(x)]: continue
            r = (0.005 + 0.017 * rs.uniform() ** 2.5 if old else rs.uniform(0.009, 0.017)) / s.cell; q = int(r + 2); i0, i1, j0, j1 = max(int(y) - q, 0), min(int(y) + q + 1, s.h), max(int(x) - q, 0), min(int(x) + q + 1, s.w)
            jj, ii = np.meshgrid(np.arange(j0, j1), np.arange(i0, i1)); a = np.arctan2(ii - y, jj - x); v = np.clip(r * (1 + 0.16 * np.sin(3 * a + k) + 0.10 * np.sin(5 * a + 2 * k)) - np.hypot(ii - y, jj - x) + 0.5, 0, 1); z = P[i0:i1, j0:j1]
            np.copyto(z, np.maximum(z, v * rs.uniform(0.45, 1.0)) if old else np.where(v > 0, -v, z))
        px = np.stack([E * out, G, W * out * damp, P * out * 0.5 + 0.5], 2).astype(np.float32)                         # spots: above one half lichen, below it gum
        for q in (px[0], px[-1], px[:, 0], px[:, -1]): q[:] = (0.0, 0.0, 0.0, 0.5)
        im = picture(s.name + " paving", px); s.silt = G if not gutter else G * (road_ > 0.006)                       # crumbs lie in the gutter, never on the kerb's rounded edge
        for mat in s._mats((*slabs, *kerbs, *road)):
            N = _Nodes(mat); P_ = N.new("ShaderNodeNewGeometry").outputs["Position"]; m = N.new("ShaderNodeMapping", vector_type="TEXTURE"); N.put(m.inputs["Vector"], P_); m.inputs["Location"].default_value = (*s.box[:2], 0); m.inputs["Scale"].default_value = (s.box[2] - s.box[0], s.box[3] - s.box[1], 1)
            t = N.new("ShaderNodeTexImage", image=im, interpolation="Linear", extension="EXTEND"); N.put(t.inputs["Vector"], m.outputs[0]); c = N.new("ShaderNodeSeparateColor"); N.put(c.inputs[0], t.outputs["Color"]); e, g_, w = c.outputs; p = N.math("SUBTRACT", N.math("MULTIPLY", t.outputs["Alpha"], 2.0), 1.0)
            fine = N.noise(P_, 190, 3); rag = N.math("MULTIPLY", N.math("SUBTRACT", fine, 0.5), 0.8)
            for b in s._skins(mat):
                col, ro = _was(b.inputs["Base Color"]), _was(b.inputs["Roughness"])
                if s._mats(road) and mat in s._mats(road):                                                # silt: fine, dark, dull, a little higher than the tarmac
                    k = N.ramp(N.math("ADD", g_, rag), 0.24, 0.66); col = N.mix(N.math("MULTIPLY", k, 0.95), col, N.mix(fine, (0.011, 0.009, 0.007, 1), (0.060, 0.050, 0.037, 1))); ro = N.lerp(k, ro, 0.95)
                    N.put(b.inputs["Coat Weight"], N.math("MULTIPLY", _was(b.inputs["Coat Weight"]), N.math("SUBTRACT", 1.0, k))); N.put(b.inputs["Specular IOR Level"], N.lerp(k, _was(b.inputs["Specular IOR Level"]), 0.15)); h = N.math("MULTIPLY", k, N.math("ADD", N.math("MULTIPLY", fine, 0.8), 0.3))
                else:
                    k = N.ramp(N.math("ADD", e, N.math("MULTIPLY", rag, 0.9)), 0.16, 0.80); col = N.tint(1.0, col, (1.07, 1.07, 1.06, 1)); col = N.tint(N.math("MULTIPLY", w, 0.50), col, (0.56, 0.57, 0.56, 1)); ro = N.lerp(N.math("MULTIPLY", w, 0.5), ro, 0.48)
                    col = N.mix(N.math("MULTIPLY", k, 0.78), col, N.mix(fine, (0.020, 0.018, 0.014, 1), (0.075, 0.070, 0.056, 1))); ro = N.lerp(k, ro, 0.93)
                    old, new = N.ramp(N.math("ADD", p, N.math("MULTIPLY", rag, 0.7)), 0.25, 0.55), N.ramp(N.math("MULTIPLY", p, -1.0), 0.3, 0.7); col = N.mix(N.math("MULTIPLY", old, 0.72), col, N.mix(fine, (0.20, 0.21, 0.18, 1), (0.47, 0.48, 0.42, 1))); col = N.mix(N.math("MULTIPLY", new, 0.8), col, (0.045, 0.045, 0.047, 1))
                    ro = N.lerp(old, ro, 0.95); h = N.math("SUBTRACT", N.math("ADD", N.math("MULTIPLY", old, 0.35), N.math("MULTIPLY", new, 0.3)), N.math("MULTIPLY", N.math("MULTIPLY", k, fine), 0.3))
                N.put(b.inputs["Base Color"], col); N.put(b.inputs["Roughness"], ro); u = N.new("ShaderNodeBump"); u.inputs["Distance"].default_value = 0.004; u.inputs["Strength"].default_value = 0.8; N.put(u.inputs["Height"], h)
                if b.inputs["Normal"].is_linked: N.put(u.inputs["Normal"], _was(b.inputs["Normal"]))
                N.put(b.inputs["Normal"], u.outputs[0])

    def foot(s, *names, rise=0.14, moss=0.05):
        """What stands there: splashed mud, a green film fading upward, and some moss at the very bottom."""
        im = s.grow()[0]
        for mat in s._mats(names):
            N = _Nodes(mat); P, (d, g, w), h = s._read(N, im); in_ = N.ramp(w, 0.0, 0.05); h = N.math("MAXIMUM", h, 0.0); mid = N.ramp(N.noise(P, 17, 4), 0.28, 0.74); fine = N.noise(P, 210, 3)
            up = lambda k, c, to: N.near(h, N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", mid, k), c), to))
            D = N.math("MULTIPLY", N.ramp(N.math("ADD", up(.8, .2, rise), N.math("MULTIPLY", N.math("SUBTRACT", fine, .5), .8)), .30, .80), 0.85)
            G = N.ramp(N.math("ADD", up(1.0, .1, moss), N.math("MULTIPLY", N.math("SUBTRACT", fine, .5), .8)), .42, .66)
            D, G, W, F = (N.math("MULTIPLY", q, in_) for q in (D, G, N.near(h, rise * 2.2), N.math("MULTIPLY", N.near(h, rise * 1.8), mid)))
            for b in s._skins(mat): s._lay(N, b, fine, D, G, W, F)

    def cushions(s, high=0.011, over=0.40, seed=7, where=None, keep=lambda x, y: np.ones_like(x, bool)):
        """The thickest moss as a shape of its own. high: metres of the tallest; over: how thick it must be to become one; keep(x, y): where the ground is stone, not grass."""
        G = s.grow()[2]; k = np.clip((G - over) / (1 - over), 0, 1); x = s.box[0] + (np.arange(s.w) + .5) * s.cell; y = s.box[1] + (np.arange(s.h) + .5) * s.cell; X, Y = np.meshgrid(x, y)
        if where: k = k * ((X > where[0]) & (X < where[2]) & (Y > where[1]) & (Y < where[3]))
        k = k * keep(X, Y); lump = s._fbm(0.035, seed, 3); z = s.z - 0.004 + (high + 0.004) * np.sqrt(k) * (0.35 + 0.65 * lump)
        q = (k[:-1, :-1] > 0) | (k[1:, :-1] > 0) | (k[:-1, 1:] > 0) | (k[1:, 1:] > 0); iy, ix = np.nonzero(q)
        if not len(iy): return None
        V = np.stack([iy * s.w + ix, iy * s.w + ix + 1, (iy + 1) * s.w + ix + 1, (iy + 1) * s.w + ix], 1); u, inv = np.unique(V, return_inverse=True); ux, uy = X.ravel()[u], Y.ravel()[u]
        me = bpy.data.meshes.new("moss"); me.from_pydata(np.stack([ux, uy, z.ravel()[u] + s.sunk(ux, uy)], 1).tolist(), [], inv.reshape(-1, 4).tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(iy), bool))
        m = bpy.data.materials.new("moss cushion"); m.use_nodes = True; N = _Nodes(m); b = s._skins(m)[0]; P = N.new("ShaderNodeNewGeometry").outputs["Position"]; f = N.ramp(N.noise(P, 430, 3), .28, .74)
        col = N.mix(f, (0.012, 0.022, 0.004, 1), (0.105, 0.140, 0.030, 1)); N.put(b.inputs["Base Color"], N.mix(N.ramp(N.noise(P, 9, 3), .45, .70), col, N.mix(f, (0.016, 0.018, 0.005, 1), (0.125, 0.115, 0.034, 1))))
        b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.2; u = N.new("ShaderNodeBump"); u.inputs["Distance"].default_value = 0.0035; N.put(u.inputs["Height"], f); N.put(b.inputs["Normal"], u.outputs[0])
        me.materials.append(m); o = bpy.data.objects.new("moss", me); bpy.context.scene.collection.objects.link(o); return o

    def grit(s, count=1500, size=(0.0016, 0.0062), reach=0.05, seed=4, where=None, along=None):
        """Small stones and crumbs, thick along things, thin away from them. where: only in this box; along: a map of its own, how thick where."""
        rs = np.random.RandomState(seed); k = np.exp(-s.d / reach) * (s.d > s.cell * .5) if along is None else along.astype(np.float64); g = rs.uniform(0, 1, (s.h // 9 + 2, s.w // 9 + 2)); k *= np.kron(g, np.ones((9, 9)))[:s.h, :s.w] ** 2
        if where:
            X = s.box[0] + (np.arange(s.w) + .5) * s.cell; Y = s.box[1] + (np.arange(s.h) + .5) * s.cell; k *= ((X > where[0]) & (X < where[2]))[None] * ((Y > where[1]) & (Y < where[3]))[:, None]
        c = np.cumsum(k.ravel()); i = np.searchsorted(c, rs.uniform(0, c[-1], count)); iy, ix = np.divmod(i, s.w)
        x = s.box[0] + (ix + rs.uniform(0, 1, count)) * s.cell; y = s.box[1] + (iy + rs.uniform(0, 1, count)) * s.cell; z = np.asarray(s.ground(x, y)) + (s.sunk(x, y) if along is None else 0.0)
        f = (1 + 5 ** .5) / 2; V = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]) / math.hypot(1, f)
        T = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        r = size[0] + (size[1] - size[0]) * rs.uniform(0, 1, count) ** 3; W = V[None] * rs.uniform(.65, 1.2, (count, 12, 1)) * np.stack([np.ones(count), rs.uniform(.6, 1, count), rs.uniform(.4, .8, count)], 1)[:, None]
        a = rs.uniform(0, 6.283, count); ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; W = np.stack([W[..., 0] * ca - W[..., 1] * sa, W[..., 0] * sa + W[..., 1] * ca, W[..., 2]], 2) * r[:, None, None] + np.stack([x, y, z + r * .25], 1)[:, None]
        me = bpy.data.meshes.new("grit"); me.from_pydata(W.reshape(-1, 3).tolist(), [], (T[None] + np.arange(count)[:, None, None] * 12).reshape(-1, 3).tolist())
        m = bpy.data.materials.new("grit"); m.use_nodes = True; N = _Nodes(m); b = s._skins(m)[0]
        N.put(b.inputs["Base Color"], N.mix(N.math("POWER", N.new("ShaderNodeNewGeometry").outputs["Random Per Island"], 1.8), (0.026, 0.023, 0.018, 1), (0.21, 0.19, 0.16, 1))); b.inputs["Roughness"].default_value = 0.75
        me.materials.append(m); o = bpy.data.objects.new("grit", me); bpy.context.scene.collection.objects.link(o); return o
