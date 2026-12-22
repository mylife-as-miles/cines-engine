"""Vegetation and small ground dressing for the house exterior, built with numpy (one mesh per group, no per-plant
Python loops), so thousands of plants build in seconds.

    bunchgrass(name, centres, m, ...)   dry high-desert bunchgrass: clumps of 30-80 curved, tapering blades that fan
                                         out from a tight base, outer blades leaning and drooping more, some of them
                                         stems with a head; per-vertex "h" (0 root .. 1 tip) and "tone" attributes for
                                         the material. Also cheatgrass (low, loose), rabbitbrush (a dome of flower
                                         heads) and loose straw on the ground, by its arguments
    shrubs(name, plants, m, ...)        sagebrush / juniper masses: several jittered, squashed, turned icosphere lumps
                                         per plant, so no two read alike; "tone" and "hh" (height in the plant)
    stones(name, pts, m, ...)           half-buried small stones
    Noise2(seed)                        2D value noise with fbm, for terrain and scatter masks
    scatter(rng, rect, peak, mask)      candidate points kept with probability mask(x, y) (clusters, bare patches)
"""
import math

import bpy
import bmesh
import numpy as np


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesh(name, V, blocks, m, point_attrs=None, smooth=True):
    """V (n, 3); blocks: list of int arrays (faces, k) with k corners each (mixed sizes allowed across blocks)."""
    V = np.asarray(V, np.float32).reshape(-1, 3)
    blocks = [np.asarray(b, np.int32) for b in blocks if len(b)]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    idx = np.concatenate([b.ravel() for b in blocks])
    sizes = np.concatenate([np.full(len(b), b.shape[1], np.int32) for b in blocks])
    starts = np.zeros(len(sizes), np.int32)
    starts[1:] = np.cumsum(sizes)[:-1]
    me.loops.add(len(idx))
    me.loops.foreach_set("vertex_index", idx)
    me.polygons.add(len(sizes))
    me.polygons.foreach_set("loop_start", starts)
    me.update(calc_edges=True)
    if smooth:
        try:
            me.shade_smooth()
        except AttributeError:
            me.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
    for k, vals in (point_attrs or {}).items():
        at = me.attributes.new(k, "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(vals, np.float32).ravel())
    if isinstance(m, (list, tuple)):
        for mm in m:
            me.materials.append(mm)
    else:
        me.materials.append(m)
    return _link(bpy.data.objects.new(name, me))


# ---------------------------------------------------------------- noise and scatter
class Noise2:
    def __init__(self, seed):
        self.g = np.random.RandomState(seed).rand(256, 256)

    def __call__(self, x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        g = self.g
        a = g[xi & 255, yi & 255]
        b = g[(xi + 1) & 255, yi & 255]
        c = g[xi & 255, (yi + 1) & 255]
        d = g[(xi + 1) & 255, (yi + 1) & 255]
        return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy

    def fbm(self, x, y, octaves=4):
        s, amp, tot = 0.0, 1.0, 0.0
        for o in range(octaves):
            s = s + amp * self(np.asarray(x) * 2 ** o + 17.3 * o, np.asarray(y) * 2 ** o - 9.1 * o)
            tot += amp
            amp *= 0.5
        return s / tot


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def scatter(rng, rect, peak, mask):
    """Uniform candidates at `peak` per m2 over rect (x0, x1, y0, y1), each kept with probability mask(x, y)."""
    x0, x1, y0, y1 = rect
    n = int(max(0.0, (x1 - x0) * (y1 - y0) * peak))
    x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)
    keep = rng.uniform(size=n) < np.clip(mask(x, y), 0.0, 1.0)
    return x[keep], y[keep]


# ---------------------------------------------------------------- bunchgrass
_ROWS = np.array([0.0, 0.3, 0.55, 0.78, 1.0])
_WID = np.array([1.0, 0.92, 0.75, 0.45])


def bunchgrass(name, C, m, scale=(0.5, 1.5), blades=(30, 80), height=(0.2, 0.6), seed=1, lean=1.0, tone=(0.0, 1.0),
               heads=0.10, spread=1.0, size=None):
    """C (n, 3) clump base points (x, y, z). Returns one mesh with every blade of every clump. `heads`: the share of
    blades that are taller stems carrying a seed or flower head; `spread`: the base's width; `size`: a scale per clump
    in place of a random one."""
    C = np.asarray(C, float).reshape(-1, 3)
    if not len(C):
        return None
    rng = np.random.RandomState(seed)
    n = len(C)
    k = rng.uniform(scale[0], scale[1], n)
    if size is not None:
        k = np.asarray(size, float)
    nb = rng.randint(blades[0], blades[1] + 1, n)
    nb = np.maximum(4, (nb * np.clip(k, 0.4, 1.2)).astype(int))
    ctone = rng.uniform(tone[0], tone[1], n)
    own = np.repeat(np.arange(n), nb)
    N = len(own)
    kk = k[own]
    ra = rng.uniform(0, 2 * math.pi, N)
    rmax = 0.07 * kk * spread
    rr = np.minimum(np.abs(rng.normal(0, 0.032, N)) * kk * spread, rmax)
    out = rr / rmax
    bx = C[own, 0] + rr * np.cos(ra)
    by = C[own, 1] + rr * np.sin(ra)
    bz = C[own, 2] - 0.015
    h = rng.uniform(height[0], height[1], N) * kk * (1.0 - 0.3 * out) * rng.uniform(0.75, 1.15, N)
    az = ra + rng.normal(0, 0.35, N)
    th0 = (rng.uniform(0.03, 0.25, N) + 0.55 * out ** 1.3) * lean
    bend = rng.uniform(0.25, 1.3, N) * (0.35 + out) * lean
    w = rng.uniform(0.0022, 0.004, N) * (0.75 + 0.25 * kk)
    head = np.random.RandomState(seed + 900).uniform(size=N) < heads
    h = np.where(head, h * 1.28, h)
    bend = np.where(head, bend * 0.7, bend)
    wid = np.where(head[:, None], np.array([0.62, 0.55, 0.60, 2.3]), _WID)      # a stem that opens into a head
    # integrate the blade's centreline (angle from vertical grows along it), midpoint rule per segment
    P = np.zeros((N, 5, 2))
    for j in range(4):
        sa, sb = _ROWS[j], _ROWS[j + 1]
        ang = np.minimum(th0 + bend * (sa + sb) / 2, 2.0)
        P[:, j + 1, 0] = P[:, j, 0] + np.sin(ang) * (sb - sa) * h
        P[:, j + 1, 1] = P[:, j, 1] + np.cos(ang) * (sb - sa) * h
    dx, dy = np.cos(az), np.sin(az)
    tw = az + rng.normal(0, 0.25, N)                      # a little twist: width axis not quite square to the lean
    px, py = -np.sin(tw), np.cos(tw)
    V = np.zeros((N, 9, 3), np.float32)
    for j in range(4):
        cx = bx + dx * P[:, j, 0]
        cy = by + dy * P[:, j, 0]
        cz = bz + P[:, j, 1]
        ww = w * wid[:, j]
        V[:, 2 * j, 0], V[:, 2 * j, 1], V[:, 2 * j, 2] = cx - px * ww, cy - py * ww, cz
        V[:, 2 * j + 1, 0], V[:, 2 * j + 1, 1], V[:, 2 * j + 1, 2] = cx + px * ww, cy + py * ww, cz
    V[:, 8, 0], V[:, 8, 1], V[:, 8, 2] = bx + dx * P[:, 4, 0], by + dy * P[:, 4, 0], bz + P[:, 4, 1]
    base = (np.arange(N) * 9)[:, None]
    quads = np.concatenate([base + np.array([0, 1, 3, 2]), base + np.array([2, 3, 5, 4]),
                            base + np.array([4, 5, 7, 6])])
    tris = base + np.array([6, 7, 8])
    hv = np.tile(np.array([0, 0, 0.3, 0.3, 0.55, 0.55, 0.78, 0.78, 1.0], np.float32), N)
    btone = np.clip(ctone[own] + rng.normal(0, 0.16, N), 0, 1)
    dead = rng.uniform(size=N) < 0.12                      # a few old grey or bleached blades in every clump
    btone[dead] = rng.choice([0.0, 1.0], dead.sum())
    tv = np.repeat(btone.astype(np.float32), 9)
    return mesh(name, V.reshape(-1, 3), [quads, tris], m, {"h": hv, "tone": tv})


# ---------------------------------------------------------------- shrubs (sage, juniper): lumpy masses
def _ico(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    tv = np.array([v.co[:] for v in bm.verts])
    tf = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
    bm.free()
    return tv, tf


def shrubs(name, plants, m, seed=1, lumps=(4, 7), sub=1, shape="sage", jitter=0.3, leaves=None):
    """plants (n, 5): x, y, z, width (m), height (m). sage: lumps in a low irregular mound, flat-ish top, open base;
    juniper: lumps stacked up a ragged cone. Every lump jittered per vertex, squashed and turned. leaves: (material,
    leaves per m2 of width squared, width factor per plant) covers the lumps, drawn in to a dark core, with small upright
    leaf sprigs, so a bush near a lens has an edge of leaves and light between them."""
    P = np.asarray(plants, float).reshape(-1, 5)
    if not len(P):
        return None
    rng = np.random.RandomState(seed)
    tv, tf = _ico(sub)
    n = len(P)
    nl = rng.randint(lumps[0], lumps[1] + 1, n)
    own = np.repeat(np.arange(n), nl)
    L = len(own)
    W, H = P[own, 3], P[own, 4]
    if shape == "juniper":
        u = rng.uniform(0.0, 1.0, L) ** 0.8               # height fraction of the lump centre
        rad_h = W * 0.5 * (1.0 - 0.75 * u)                 # cone: narrower higher up
        a = rng.uniform(0, 2 * math.pi, L)
        off = rad_h * rng.uniform(0.0, 0.55, L)
        cz = P[own, 2] + H * (0.12 + 0.78 * u)
        lr = rad_h * rng.uniform(0.55, 0.95, L) + 0.18 * H * (1 - u) * 0.3
        sq = rng.uniform(0.85, 1.35, L)
    else:
        a = rng.uniform(0, 2 * math.pi, L)
        off = W * 0.5 * np.sqrt(rng.uniform(0.0, 1.0, L)) * 0.62
        lr = W * rng.uniform(0.2, 0.34, L)
        sq = rng.uniform(0.55, 0.85, L)
        cz = P[own, 2] + np.maximum(H - lr * sq * 0.95, lr * sq * 0.55) * rng.uniform(0.62, 1.0, L)
    cx = P[own, 0] + off * np.cos(a)
    cy = P[own, 1] + off * np.sin(a)
    k = len(tv)
    rot = rng.uniform(0, 2 * math.pi, L)
    cr, sr = np.cos(rot), np.sin(rot)
    jit = 1.0 + jitter * rng.uniform(-1, 1, (L, k))
    ex = rng.uniform(0.85, 1.2, L)                         # a little stretch along one horizontal axis
    lx = tv[None, :, 0] * lr[:, None] * jit * ex[:, None]
    ly = tv[None, :, 1] * lr[:, None] * jit
    lz = tv[None, :, 2] * lr[:, None] * jit * sq[:, None]
    X = cx[:, None] + lx * cr[:, None] - ly * sr[:, None]
    Y = cy[:, None] + lx * sr[:, None] + ly * cr[:, None]
    Z = np.maximum(cz[:, None] + lz, P[own, 2][:, None] - 0.06)     # flatten anything below the ground
    if leaves is not None:
        _leaves(name + "_leaves", P, own, np.stack([cx, cy, cz], 1), np.stack([lr * ex, lr, lr * sq], 1), rot, leaves, seed)
        X, Y, Z = cx[:, None] + (X - cx[:, None]) * 0.66, cy[:, None] + (Y - cy[:, None]) * 0.66, cz[:, None] + (Z - cz[:, None]) * 0.66
        Z = np.maximum(Z, P[own, 2][:, None] - 0.06)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = (tf[None, :, :] + (np.arange(L) * k)[:, None, None]).reshape(-1, 3)
    ptone = rng.uniform(0, 1, n)
    tone = np.repeat(np.clip(ptone[own] + rng.normal(0, 0.08, L), 0, 1), k)
    hh = np.clip(((Z - P[own, 2][:, None]) / np.maximum(H[:, None], 0.05)).ravel(), 0, 1)
    return mesh(name, V, [F], m, {"tone": tone, "hh": hh})


def _leaves(name, P, own, C, R, rot, leaves, seed):
    """Leaf sprigs over the lumps (centres C, radii R, turned rot) of the plants P: each a narrow blade of two segments
    standing out from its lump and turning up."""
    m, density, wide = leaves
    rng = np.random.RandomState(seed + 500)
    W = P[own, 3]
    share = R[:, 0] * R[:, 1] / np.maximum(W * W * 0.075, 1e-6)
    wide = np.broadcast_to(np.asarray(wide, float), (len(P),))
    nb = np.maximum(12, density * W * W * share / 9.0 / np.maximum(wide[own], 1.0) ** 1.3).astype(int)
    o = np.repeat(np.arange(len(own)), nb)
    n = len(o)
    d = rng.normal(size=(n, 3))
    d[:, 2] = np.abs(d[:, 2]) * 0.9 - 0.25
    d /= np.linalg.norm(d, axis=1)[:, None]
    q = d * R[o] * rng.uniform(0.50, 0.96, n)[:, None]
    c, s = np.cos(rot[o]), np.sin(rot[o])
    b = C[o] + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]], 1)
    out = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1)
    t = out * 0.75 + rng.normal(0, 0.30, (n, 3))
    t[:, 2] += 0.75
    t /= np.linalg.norm(t, axis=1)[:, None]
    sz = np.clip(W[o], 0.45, 1.3)
    ln = rng.uniform(0.055, 0.135, n) * (0.55 + 0.45 * sz)
    side = np.cross(t, rng.normal(size=(n, 3)))
    side /= np.linalg.norm(side, axis=1)[:, None]
    w = (rng.uniform(0.0035, 0.0065, n) * wide[own][o])[:, None]
    bend = np.stack([out[:, 0], out[:, 1], np.full(n, 0.25)], 1) * (ln * rng.uniform(-0.05, 0.28, n))[:, None]
    mid = b + t * (ln * 0.55)[:, None]
    tip = b + t * ln[:, None] + bend
    V = np.stack([b - side * w * 0.6, b + side * w * 0.6, mid - side * w, mid + side * w, tip], 1)
    ok = np.minimum(V[:, :, 2].min(1), tip[:, 2]) > P[own, 2][o] - 0.02
    V = V[ok].astype(np.float32)
    n = len(V)
    i = (np.arange(n) * 5)[:, None]
    dep = np.linalg.norm(q[ok] / R[o][ok], axis=1)                          # inner leaves are darker and older
    hb = np.clip((dep - 0.5) / 0.46, 0, 1) * 0.35 + 0.08
    hv = np.stack([hb, hb, hb + 0.25, hb + 0.25, hb + 0.55], 1).ravel()
    tone = np.clip(rng.uniform(0.15, 0.85, len(P))[own][o][ok] + rng.normal(0, 0.16, n), 0, 1)
    mesh(name, V.reshape(-1, 3), [i + np.array([0, 1, 3, 2]), i + np.array([2, 3, 4])], m,
         {"h": hv.astype(np.float32), "tone": np.repeat(tone.astype(np.float32), 5)})


def stones(name, pts, m, seed=1, sub=1):
    """pts (n, 4): x, y, z, size (m). Squashed, jittered, half-buried."""
    P = np.asarray(pts, float).reshape(-1, 4)
    if not len(P):
        return None
    rng = np.random.RandomState(seed)
    tv, tf = _ico(sub)
    n, k = len(P), len(tv)
    r = P[:, 3] / 2
    jit = 1.0 + 0.22 * rng.uniform(-1, 1, (n, k))
    sx, sy, sz = rng.uniform(0.8, 1.25, n), rng.uniform(0.7, 1.1, n), rng.uniform(0.35, 0.7, n)
    rot = rng.uniform(0, 2 * math.pi, n)
    cr, sr = np.cos(rot), np.sin(rot)
    lx = tv[None, :, 0] * (r * sx)[:, None] * jit
    ly = tv[None, :, 1] * (r * sy)[:, None] * jit
    lz = tv[None, :, 2] * (r * sz)[:, None] * jit
    X = P[:, 0:1] + lx * cr[:, None] - ly * sr[:, None]
    Y = P[:, 1:2] + lx * sr[:, None] + ly * cr[:, None]
    Z = P[:, 2:3] + lz + (r * sz * 0.25)[:, None]
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = (tf[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 3)
    tone = np.repeat(rng.uniform(0, 1, n), k)
    return mesh(name, V, [F], m, {"tone": tone})
