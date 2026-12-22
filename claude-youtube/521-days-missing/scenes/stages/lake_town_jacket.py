"""lake_town's jacket: a plain denim jacket lying flat and empty on the concrete of the drive. Cut from flat pattern pieces
(body and sleeves front and back, a collar with a stand and a pointed leaf), laid out on its back with one front thrown open,
one sleeve out and the other folded down over the front, then dropped a couple of centimetres and settled by a cloth
simulation, so its folds are the cloth's own. Slate denim outside, a dark green plaid lining, an open metal zip, patch
flaps on the chest, a waistband, cuffs, top-stitching. No logo, no label, no text; nothing in or on it.

    V, F, ... = shape()      the settled jacket, cached beside the stage's renders (settled again when its code changes)
    build(at, turn, zfun)    puts it on the ground
"""
import hashlib
import inspect
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import lake_town_geo as g
import lake_town_mats as mt

M = mt.M
# ---------------------------------------------------------------- the pattern (metres; x across, y from hem to collar)
H = 0.0125                                                        # the cloth's grid
NECK, SHO, ARM = (0.088, 0.668), (0.248, 0.624), (0.294, 0.386)
CUF_O, CUF_I = (0.660, 0.156), (0.566, 0.078)
HEM, SIDE = (0.276, 0.0), (0.286, 0.2)
NECK_F, NECK_B = 0.590, 0.646                                     # the neck's low point, front and back
BAND, CUFF = 0.046, 0.054                                         # the waistband's and the cuffs' depth
STAND, LEAF = 0.026, 0.066                                        # the collar's stand and its leaf
AXIS = np.array(CUF_O) - np.array(SHO)
AXIS = AXIS / np.linalg.norm(AXIS)                                # the right sleeve's direction on the pattern


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _chain(P, step=H):
    """Points along a polyline, evenly spaced, its corners kept."""
    out = [np.array(P[0], float)]
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return out


def _curve(a, c, b, n=8):
    a, b, c = np.array(a), np.array(b), np.array(c)
    return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b) for t in np.linspace(0, 1, n)]


def _half(front):
    """One half panel (x >= 0) as named edge chains and its triangles."""
    mid = (0.0, NECK_F) if front else (0.0, NECK_B)
    E = {
        "hem": _chain([(0.0, 0.0), HEM]),
        "side": _chain([HEM, SIDE, ARM]),
        "under": _chain([ARM, CUF_I]),
        "cuff": _chain([CUF_I, CUF_O]),
        "outer": _chain([CUF_O, (0.450, 0.440), SHO]),
        "shoulder": _chain([SHO, NECK]),
        "neck": _chain(_curve(NECK, (0.074, NECK_F + 0.004) if front else (0.060, NECK_B + 0.001), mid)),
        "mid": _chain([mid, (0.0, 0.0)]),
    }
    P, tags, loop = [], {}, []
    for k in ("hem", "side", "under", "cuff", "outer", "shoulder", "neck", "mid"):
        ids = []
        for i, p in enumerate(E[k]):
            if i == 0 and loop:
                ids.append(loop[-1])
            elif k == "mid" and i == len(E[k]) - 1:
                ids.append(0)
            else:
                loop.append(len(P))
                ids.append(len(P))
                P.append(p)
        tags[k] = ids
    poly = np.array(P)
    edges = [(loop[i], loop[(i + 1) % len(loop)]) for i in range(len(loop))]
    # inside: a slightly shaken triangular grid
    rs = np.random.RandomState(5 if front else 6)
    xs, ys = np.arange(0.0, 0.69, H), np.arange(0.0, 0.70, H * 0.866)
    G = np.array([(x + (j % 2) * H / 2, y) for j, y in enumerate(ys) for x in xs]) + rs.uniform(-0.0012, 0.0012, (len(xs) * len(ys), 2))
    x, y = G[:, 0], G[:, 1]
    inside = np.zeros(len(G), bool)
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
    d = np.min(np.linalg.norm(G[:, None] - poly[None], axis=2), axis=1)
    A = np.concatenate([poly, G[inside & (d > H * 0.62)]])
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in A], edges, [loop], 1, 1e-6)
    back = {}
    for new, src in enumerate(ov):
        for s in src:
            back[s] = new
    return np.array(v), [tuple(t) for t in f], {k: [back[i] for i in ids] for k, ids in tags.items()}


def pattern():
    """The jacket flat: U (pattern x, y), L (+1 front, -1 back, 0 a seam), F, face panel (0 fr, 1 fl, 2 br, 3 bl), chains."""
    U, L, F, FP, ch = [], [], [], [], {}
    index = {}
    for pi, (front, mirror) in enumerate(((True, False), (True, True), (False, False), (False, True))):
        v, f, t = _half(front)
        v = v.copy()
        if mirror:
            v[:, 0] *= -1
        share = set()
        for k in ("side", "under", "outer", "shoulder"):
            share |= set(t[k])
        mid, m = set(t["mid"]), {}
        for i, p in enumerate(v):
            key = ("seam", round(p[0], 5), round(p[1], 5)) if i in share else (("cb", round(p[1], 5)) if i in mid and not front else None)
            if key is not None and key in index:
                m[i] = index[key]
                L[m[i]] = 0 if key[0] == "seam" else -1
                continue
            m[i] = len(U)
            U.append(tuple(p))
            L.append(1 if front else -1)
            if key is not None:
                index[key] = m[i]
        for a, b, c in f:
            tri = (m[a], m[b], m[c])
            F.append(tri if front != mirror else tri[::-1])
            FP.append(pi)
        nm = ("f" if front else "b") + ("l" if mirror else "r")
        for k, ids in t.items():
            ch[f"{nm}_{k}"] = [m[i] for i in ids]
    U, L = np.array(U), np.array(L, float)
    left = U[:, 0] < -1e-6
    left[ch["fl_mid"]] = True
    return U, L, F, FP, left, ch


# ---------------------------------------------------------------- laying it out
LAY = dict(open_top=(-0.070, 0.650), open_hem=(-0.196, 0.0), open_r=0.022,      # the line the left front is folded back on
           out=0.62, fold_dir=-98.0, fold_r=0.030, elbow=-0.16,                 # the sleeves
           shrink=0.965, wave=0.0085, long=0.215, small=0.35, loft=0.018)


def lay(x, y, L, left, d_seam):
    """Pattern points (front layer L > 0, back L < 0, seam 0) -> the jacket laid out on its back, before it is dropped."""
    p = LAY
    x, y, L = x.astype(float).copy(), y.astype(float).copy(), L.astype(float)
    full = p["loft"] * (1 - np.exp(-d_seam / 0.030))
    h = np.where(L > 0.5, full, np.where(L < -0.5, 0.0, full * 0.5 + 0.004))
    sho, arm = np.array(SHO), np.array(ARM)
    z = h.copy()

    def sleeve(sx):
        """distance out along the sleeve from the armhole, for the side sx"""
        q = np.stack([x * sx, y], 1)
        t = (arm - sho) / np.linalg.norm(arm - sho)
        n = np.array((-t[1], t[0]))
        n = n if n[0] > 0 else -n
        return (q - sho) @ n
    # the left sleeve swung out from under the arm (the top of the shoulder gathers, nothing is stretched)
    d = sleeve(-1)
    k = (x < -0.2) & (d > -0.02)
    f = _smooth((d[k] + 0.02) / 0.15)
    th = p["out"] * f
    ox, oy = 0.285, 0.402
    px, py = -x[k] - ox, y[k] - oy
    c, s = np.cos(th), np.sin(th)
    x[k], y[k] = -(ox + px * c - py * s), oy + px * s + py * c
    # the right sleeve: a slight bend at the elbow, then folded back down over the front
    d = sleeve(1)
    k = (x > 0.2) & (d > 0.25)
    e = np.array(SHO) + AXIS * 0.30
    th = p["elbow"] * _smooth((d[k] - 0.22) / 0.16)
    px, py = x[k] - e[0], y[k] - e[1]
    c, s = np.cos(th), np.sin(th)
    x[k], y[k] = e[0] + px * c - py * s, e[1] + px * s + py * c
    ax = math.radians(p["fold_dir"] / 2 - math.degrees(math.atan2(-AXIS[1], AXIS[0])) / 2)
    t = np.array((math.cos(ax), math.sin(ax)))                     # down the fold line
    n = np.array((-t[1], t[0]))                                    # out along the sleeve
    o = np.array(ARM) + (0.004, 0.0)
    s = (np.stack([x, y], 1) - o) @ n
    k = (s > 0) & (x > 0.2)
    R = p["fold_r"]
    ang = np.minimum(s[k] / R, math.pi)
    rest = np.maximum(s[k] - R * math.pi, 0.0)
    u = (R - z[k]) * np.sin(ang) - rest
    base = np.stack([x[k], y[k]], 1) - np.outer(s[k], n)
    q = base + np.outer(u, n)
    x[k], y[k], z[k] = q[:, 0], q[:, 1], R - (R - z[k]) * np.cos(ang) + 0.004 * (ang > 3.1)
    # the left front folded back on itself: its lining up
    a, b = np.array(p["open_top"]), np.array(p["open_hem"])
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array((-t[1], t[0]))
    n = n if n[0] > 0 else -n                                      # toward the opening
    s = (np.stack([x, y], 1) - a) @ n
    k = (L > 0.5) & left & (s > 0)
    R = p["open_r"]
    ang = np.minimum(s[k] / R, math.pi)
    rest = np.maximum(s[k] - R * math.pi, 0.0)
    base = np.stack([x[k], y[k]], 1) - np.outer(s[k], n)
    q = base + np.outer(R * np.sin(ang) - rest, n)
    x[k], y[k] = q[:, 0], q[:, 1]
    z[k] = z[k] + R - R * np.cos(ang)
    return x, y, z


def _slack(x, y, z):
    """Shorter than the cloth is, so that it settles into its own folds; the same wave through every layer."""
    A, w = LAY["wave"], 2 * math.pi
    ph = 1.1 * np.sin(x * 5.0 + 0.7) + 0.9 * np.sin(y * 4.5 + x * 3.0 + 2.0)
    k1 = 0.55 + 0.45 * np.sin(x * 6.0 - y * 5.0 + 1.0)
    wz = A * (np.sin(w * (y * 0.80 + x * 0.60) / LAY["long"] + ph) + 0.75 * np.sin(w * (x * 0.94 - y * 0.34) / (LAY["long"] * 1.15) + 1.3 * np.sin(y * 6.0) + 0.4)
              + LAY["small"] * k1 * np.sin(w * (y * 0.62 + x * 0.78) / 0.088 + 1.6 * np.sin(x * 7.0 + 1.0)))
    k = LAY["shrink"]
    return x * k, y * k, z + wz + 2.3 * A


def sew():
    """Pattern to a laid-out 3D shape: -> V (start), F, face panel, U (pattern), chains; the collar is built on the neck."""
    U, L, F, FP, left, ch = pattern()
    seam = np.where(L == 0)[0]
    ds = np.array([np.min(np.hypot(U[seam, 0] - a, U[seam, 1] - b)) for a, b in U])
    ds = np.where(L == 0, 0.0, ds)
    x, y, z = lay(U[:, 0], U[:, 1], L, left, ds)
    # ---- the collar: at each point of the neck's edge its own frame (h: off the body, into the neck; o: the outer side)
    ring = ch["fr_neck"][::-1] + ch["br_neck"][1:] + ch["bl_neck"][::-1][1:] + ch["fl_neck"][1:]
    n = len(ring)
    P = U[ring]
    lay_L = np.array([1.0 if (i < len(ch["fr_neck"]) - 1 or i > n - len(ch["fl_neck"])) else -1.0 for i in range(n)])
    lf = np.array([i >= n - len(ch["fl_neck"]) for i in range(n)])
    T = np.gradient(P, axis=0)
    for i in range(n):                                             # tangents within one panel only
        j = i + 1 if i + 1 < n and lay_L[min(i + 1, n - 1)] == lay_L[i] else i - 1
        T[i] = (P[j] - P[i]) * (1 if j > i else -1)
    T /= np.linalg.norm(T, axis=1)[:, None]
    hole = np.array((0.0, (NECK_F + NECK_B) / 2 + 0.018))
    N2 = np.stack([-T[:, 1], T[:, 0]], 1)
    N2 *= np.sign(((hole - P) * N2).sum(1))[:, None]
    e = 1e-3
    ds_r = np.full(n, 0.03)

    def L3(Q):
        a, b, c = lay(Q[:, 0], Q[:, 1], lay_L, lf, ds_r)
        return np.stack([a, b, c], 1)
    B0 = L3(P)
    h3 = (L3(P + N2 * e) - B0) / e
    t3 = (L3(P + T * e) - B0) / e
    o3 = np.cross(t3, h3) * lay_L[:, None]
    o3 *= np.where(np.abs(o3).max(1) > 0, 1, 1)[:, None]
    # outer side: up on the front that lies in place, down on the back and on the front that is folded over
    sgn = np.where(lf, -1.0, np.where(lay_L > 0, 1.0, -1.0))
    o3 = np.stack([np.zeros(n), np.zeros(n), sgn], 1)
    for c in (len(ch["fr_neck"]) - 1, n - len(ch["fl_neck"])):       # round the shoulder it turns over sideways
        for i in range(max(0, c - 4), min(n, c + 5)):
            a = (i - c) / 4.0
            side = np.array((1.0 if c < n / 2 else -1.0, 0.0, 0.0))
            if c < n / 2:
                th = (a + 1) / 2 * math.pi
                o3[i] = np.array((0, 0, 1.0)) * math.cos(th) + side * math.sin(th)
    for _ in range(3):
        h3[1:-1] = (h3[:-2] + 2 * h3[1:-1] + h3[2:]) / 4
    h3 /= np.linalg.norm(h3, axis=1)[:, None]
    base = np.stack([x[ring], y[ring], z[ring]], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    prof, step = [], 0.0095                                        # arc lengths up the collar: stand, turn, leaf
    r = 0.0055
    turn = math.pi * r
    endness = np.abs(2 * s / s[-1] - 1)
    tot = STAND + turn + LEAF + 0.020 * endness ** 5
    rows = int(round((STAND + turn + LEAF) / step))
    V = [(a, b, c) for a, b, c in zip(x, y, z)]
    UU, LL, lft = [tuple(p) for p in U], list(L), list(left)
    F, FP = list(F), list(FP)
    prev = list(ring)
    tdir = np.gradient(base, axis=0)
    tdir /= np.linalg.norm(tdir, axis=1)[:, None]
    for q in range(1, rows + 1):
        cur = []
        for i in range(n):
            a = tot[i] * q / rows
            if a <= STAND:
                off = h3[i] * a
            elif a <= STAND + turn:
                w = (a - STAND) / r
                off = h3[i] * (STAND + r * math.sin(w)) + o3[i] * (r - r * math.cos(w))
            else:
                b_ = a - STAND - turn
                off = h3[i] * (STAND - b_) + o3[i] * (2 * r + 0.10 * b_)
                off = off + tdir[i] * (-1 if i < n / 2 else 1) * 0.30 * b_ * endness[i] ** 4      # the leaf's points
            cur.append(len(V))
            V.append(tuple(base[i] + off))
            UU.append((s[i], 1.0 + a))
            LL.append(lay_L[i])
            lft.append(bool(lf[i]))
        for i in range(n - 1):
            F += [(prev[i], cur[i], cur[i + 1]), (prev[i], cur[i + 1], prev[i + 1])]
            FP += [4, 4]
        prev = cur
        ch[f"collar{q}"] = cur
    ch["neck"], ch["collar_top"], ch["collar_rows"] = ring, prev, [rows]
    ch["collar_fr"] = [ring[0]] + [ch[f"collar{q}"][0] for q in range(1, rows + 1)]
    ch["collar_fl"] = [ring[-1]] + [ch[f"collar{q}"][-1] for q in range(1, rows + 1)]
    V = np.array(V)
    X, Y, Z = _slack(V[:, 0], V[:, 1], V[:, 2])
    V = np.stack([X, Y - 0.30, Z - Z.min() + 0.010], 1)
    return V, np.array(F), np.array(FP), np.array(UU), np.array(LL), ch


def settle(V0, F, stiff, frames=40):
    """Blender's cloth: lined denim, self-collision, friction on the concrete; `stiff`: 0..1 per point (bands, collar)."""
    me = bpy.data.meshes.new("jacket_sim")
    me.from_pydata([tuple(v) for v in V0], [], [tuple(int(i) for i in f) for f in F])
    ob = bpy.data.objects.new("jacket_sim", me)
    bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name="stiff")
    for i, w in enumerate(stiff):
        if w > 0.01:
            vg.add([i], float(w), "REPLACE")
    gm = bpy.data.meshes.new("jacket_floor")
    gm.from_pydata([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("jacket_floor", gm)
    bpy.context.scene.collection.objects.link(fl)
    fl.modifiers.new("col", "COLLISION")
    fl.collision.thickness_outer = 0.004
    fl.collision.cloth_friction = 22.0
    mod = ob.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality = 9
    s.mass = 0.32
    s.tension_stiffness = s.compression_stiffness = 30.0
    s.shear_stiffness = 9.0
    s.bending_model = "ANGULAR"
    s.bending_stiffness = 7.0
    s.vertex_group_bending = "stiff"
    s.bending_stiffness_max = 45.0
    s.bending_damping = 0.8
    s.tension_damping = s.compression_damping = s.shear_damping = 9.0
    s.air_damping = 2.5
    c = mod.collision_settings
    c.collision_quality = 4
    c.distance_min = 0.004
    c.use_self_collision = True
    c.self_distance_min = 0.0022
    c.self_friction = 9.0
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    sc = bpy.context.scene
    old = sc.frame_current, sc.frame_start, sc.frame_end
    sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(ev.data.vertices) * 3, np.float32)
    ev.data.vertices.foreach_get("co", co)
    sc.frame_start, sc.frame_end = old[1], old[2]
    sc.frame_set(old[0])
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(fl)
    return co.reshape(-1, 3)


def stiffness(U, FP, F):
    """Where the cloth is several layers thick: collar, waistband, cuffs, the edges of the fronts."""
    w = np.zeros(len(U))
    col = U[:, 1] >= 1.0
    w[col] = 1.0
    body = ~col
    w[body] = np.maximum(w[body], _smooth((BAND + 0.012 - U[body, 1]) / 0.012) * (np.abs(U[body, 0]) < 0.30))
    q = (np.stack([np.abs(U[:, 0]), U[:, 1]], 1) - (np.array(CUF_O) + CUF_I) / 2) @ -AXIS
    w[body] = np.maximum(w[body], (_smooth((CUFF + 0.012 - q) / 0.012) * (np.abs(U[:, 0]) > 0.40))[body])
    fr = np.zeros(len(U), bool)
    fr[np.unique(F[FP < 2])] = True
    w[fr & body] = np.maximum(w[fr & body], 0.7 * _smooth((0.030 - np.abs(U[fr & body, 0])) / 0.012))
    return w


def shape():
    """The settled jacket (kept beside the stage's renders; settled again when its code changes)."""
    V0, F, FP, U, L, ch = sew()
    src = "".join(inspect.getsource(f) for f in (_half, pattern, lay, _slack, sew, settle, stiffness))
    src += repr((H, NECK, SHO, ARM, CUF_O, CUF_I, HEM, SIDE, NECK_F, NECK_B, BAND, CUFF, STAND, LEAF, sorted(LAY.items())))
    key = hashlib.sha1(src.encode()).hexdigest()[:12]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "stages", "lake_town")
    p = os.path.join(d, f"cache_jacket_{key}.npz")
    if os.path.exists(p):
        V = np.load(p)["V"]
    else:
        V = settle(V0, F, stiffness(U, FP, F))
        os.makedirs(d, exist_ok=True)
        np.savez_compressed(p, V=V.astype(np.float32))
    return V.astype(float), F, FP, U, L, ch


# ---------------------------------------------------------------- what it is made of
DENIM = dict(deep="#33465E", mid="#5C7189", worn="#A3B0BD", thread="#B9AE97", plaid="#1E3D2D", plaid_dark="#101C22", plaid_line="#7C9079", tape="#1B222C")


def denim(name, k=1.0):
    """Slate denim, washed and worn: pale where it is raised or sewn (the mesh's tone), a warp streak, a twill, a fuzz."""
    m, nt, b = mt._new(name)
    uv = mt._uv(nt)
    u, v, _ = mt._xyz(nt, uv)
    c = {n: mt.dim(mt.lin(DENIM[n]), k) for n in ("deep", "mid", "worn")}
    wash = mt._noise(nt, uv, 14.0, 6.0, 0.62)
    slub = mt._noise(nt, uv, 1.0, 4.0, 0.7, mapping=(520.0, 26.0, 1.0))
    col = mt._mix(nt, mt._maprange(nt, wash, 0.34, 0.66, 0.0, 1.0), mt.dim(c["mid"], 0.84), mt.dim(c["mid"], 1.14))
    col = mt._mix(nt, mt._maprange(nt, slub, 0.40, 0.72, 0.0, 0.42), col, c["worn"])
    t = mt.tone(nt)
    edge = mt._math(nt, "ADD", t, mt._maprange(nt, mt._noise(nt, uv, 60.0, 5.0, 0.7), 0.3, 0.7, -0.16, 0.16))
    col = mt._mix(nt, mt._maprange(nt, edge, 0.56, 0.95, 0.0, 0.85, smooth=True), col, c["worn"])
    col = mt._mix(nt, mt._maprange(nt, edge, 0.46, 0.10, 0.0, 0.70, smooth=True), col, c["deep"])
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    b.inputs["Specular IOR Level"].default_value = 0.22
    b.inputs["Sheen Weight"].default_value = 0.10
    b.inputs["Sheen Roughness"].default_value = 0.6
    tw = mt._math(nt, "SINE", mt._math(nt, "MULTIPLY", mt._math(nt, "ADD", u, v), 2 * math.pi / 0.0019))
    h = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", tw, 0.30), mt._math(nt, "ADD", slub, mt._math(nt, "MULTIPLY", mt._noise(nt, uv, 210.0, 4.0, 0.7), 1.4)))
    mt._bump(nt, b, h, 0.45, 0.0012)
    return m


def plaid(name="dark green plaid lining", p=0.062):
    """Brushed cotton: deep green, near-black bands both ways, one thin pale line each way."""
    m, nt, b = mt._new(name)
    uv = mt._uv(nt)
    u, v, _ = mt._xyz(nt, uv)
    g_, d_, l_ = (mt.lin(DENIM[k]) for k in ("plaid", "plaid_dark", "plaid_line"))
    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, uv, 40.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), mt.dim(g_, 0.85), mt.dim(g_, 1.2))

    def band(x, c, w, soft=0.0012):
        f = mt._math(nt, "FRACT", mt._math(nt, "ADD", mt._math(nt, "DIVIDE", x, p), 40.0))
        return mt._maprange(nt, mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", f, c)), w / p / 2 + soft / p, w / p / 2, 0.0, 1.0)
    for x in (u, v):
        col = mt._mix(nt, mt._math(nt, "MULTIPLY", band(x, 0.5, 0.024), 0.62), col, d_)
    for x in (u, v):
        col = mt._mix(nt, mt._math(nt, "MULTIPLY", band(x, 0.10, 0.0026, 0.0008), 0.55), col, l_)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.2
    b.inputs["Sheen Weight"].default_value = 0.12
    b.inputs["Sheen Roughness"].default_value = 0.5
    mt._bump(nt, b, mt._math(nt, "ADD", mt._noise(nt, uv, 700.0, 3.0, 0.7), mt._math(nt, "MULTIPLY", mt._noise(nt, uv, 60.0, 3.0, 0.6), 1.5)), 0.4, 0.0011)
    return m


def materials():
    M["denim"] = denim("slate denim")
    M["denim_band"] = denim("slate denim bands", 0.88)
    M["plaid"] = plaid()
    M["thread"] = mt.pbr("jacket thread", mt.lin(DENIM["thread"]), rough=(0.7, 0.85), nscale=90.0, cvar=0.25)
    M["tape"] = mt.pbr("zip tape", mt.lin(DENIM["tape"]), rough=(0.8, 0.92), nscale=300.0, cvar=0.2, bump=0.4, bscale=900.0)


# ---------------------------------------------------------------- the jacket on the ground
class Skin:
    """The settled cloth's outer surface, addressed by pattern coordinates."""
    def __init__(self, V, F, FP, U):
        self.V, self.U = V, U
        self.panels = [F[FP == k] for k in range(5)]
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        N = np.zeros_like(V)
        for k in range(3):
            np.add.at(N, F[:, k], n)
        self.N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)

    def at(self, panel, Q, lift=0.0):
        """Pattern points -> (world points, normals) on that panel; a point outside goes to the nearest triangle."""
        Q = np.atleast_2d(np.asarray(Q, float))
        T = self.panels[panel]
        a, b, c = (self.U[T[:, k]] for k in range(3))
        v0, v1 = b - a, c - a
        den = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        P, N = [], []
        for q in Q:
            w = q - a
            s = (w[:, 0] * v1[:, 1] - w[:, 1] * v1[:, 0]) / den
            t = (v0[:, 0] * w[:, 1] - v0[:, 1] * w[:, 0]) / den
            out = np.maximum(np.maximum(-s, -t), s + t - 1)
            i = int(np.argmin(out))
            bc = np.array((1 - s[i] - t[i], s[i], t[i]))
            P.append(bc @ self.V[T[i]])
            n = bc @ self.N[T[i]]
            N.append(n / (np.linalg.norm(n) + 1e-12))
        P, N = np.array(P), np.array(N)
        return P + N * lift, N


def _dense(P, step=0.006):
    return np.array(_chain(P, step))


def build(at, turn, zfun):
    """The jacket at `at` on the ground zfun(x, y), turned by `turn` (0: its collar away to +y)."""
    materials()
    V, F, FP, U, L, ch = shape()
    c, s = math.cos(turn), math.sin(turn)
    cen = (V.min(0) + V.max(0)) / 2
    W = np.stack([(V[:, 0] - cen[0]) * c - (V[:, 1] - cen[1]) * s + at[0], (V[:, 0] - cen[0]) * s + (V[:, 1] - cen[1]) * c + at[1], V[:, 2]], 1)
    W[:, 2] += np.array([zfun(a, b) for a, b in W[:, :2]]) + 0.0015
    # the smooth surface that is drawn (the first points of a subdivided mesh are the old ones, moved)
    me = g.fast_mesh("jacket_smooth", W, F, [M["denim"]], uv=U, smooth=True)
    tmp = bpy.data.objects.new("jacket_smooth", me)
    bpy.context.scene.collection.objects.link(tmp)
    su = tmp.modifiers.new("s", "SUBSURF")
    su.levels = su.render_levels = 2
    ev = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(ev.data.vertices) * 3, np.float32)
    ev.data.vertices.foreach_get("co", co)
    X = co.reshape(-1, 3)[:len(W)].astype(float)
    bpy.data.objects.remove(tmp)
    sk_ = Skin(X, F, FP, U)
    # wear: raised folds, and every edge and seam
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    nb, cnt = np.zeros_like(X), np.zeros(len(X))
    for a, b in ((0, 1), (1, 0)):
        np.add.at(nb, E[:, a], X[E[:, b]])
        np.add.at(cnt, E[:, a], 1)
    cur = ((X - nb / cnt[:, None]) * sk_.N).sum(1)                 # > 0 on a ridge
    for _ in range(2):
        acc = np.zeros(len(X))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(acc, E[:, a], cur[E[:, b]])
        cur = 0.5 * cur + 0.5 * acc / cnt
    wear = 0.50 + np.clip(cur / 0.0011, -1, 1) * 0.30
    body = U[:, 1] < 1.0
    ax = np.abs(U[:, 0])
    q = (np.stack([ax, U[:, 1]], 1) - (np.array(CUF_O) + CUF_I) / 2) @ -AXIS
    ed = np.full(len(U), 9.0)
    ed[body] = np.minimum(ed[body], np.where(ax[body] < 0.30, U[body, 1], 9.0))
    ed[body] = np.minimum(ed[body], np.where(ax[body] > 0.40, q[body], 9.0))
    ed[body & (L > 0)] = np.minimum(ed[body & (L > 0)], ax[body & (L > 0)])
    rim = np.unique(np.concatenate([ch["collar_top"], ch["collar_fr"], ch["collar_fl"]]))
    ed[rim] = 0.0
    seam = np.where(L == 0)[0]
    wear += 0.30 * np.exp(-ed / 0.006)
    wear[seam] += 0.10
    mi = np.zeros(len(F), int)
    cx = np.abs(U[F][:, :, 0]).mean(1)
    cy = U[F][:, :, 1].mean(1)
    cq = (np.stack([cx, cy], 1) - (np.array(CUF_O) + CUF_I) / 2) @ -AXIS
    mi[(FP < 4) & (((cy < BAND) & (cx < 0.30)) | ((cx > 0.40) & (cq < CUFF)))] = 2
    mi[FP == 4] = 2
    me = g.fast_mesh("jacket", W, F, [M["denim"], M["plaid"], M["denim_band"], M["denim_band"]], tone=np.clip(wear, 0, 1), mi=mi, uv=U, smooth=True)
    ob = g.obj("jacket", me)
    su = ob.modifiers.new("smooth", "SUBSURF")
    su.levels, su.render_levels = 1, 2
    ds = np.array([np.min(np.hypot(U[seam, 0] - a, U[seam, 1] - b)) for a, b in U])
    vg = ob.vertex_groups.new(name="thick")                       # thin at a sewn fold, where the two layers meet
    for i, w in enumerate(np.where(body, np.clip(ds / 0.012, 0, 1), 1.0)):
        vg.add([i], float(w), "REPLACE")
    so = ob.modifiers.new("cloth thickness", "SOLIDIFY")
    so.thickness, so.offset, so.material_offset = 0.0036, -1.0, 1
    so.vertex_group, so.thickness_vertex_group = "thick", 0.08
    so.use_rim = True

    # ---- sewn work, all of it laid on the cloth by pattern coordinates
    def felled(name, panel, P, w=0.0095, lift=0.0014, m="denim", t=0.62):
        """A flat-felled seam or a turned edge: a low strip along a line."""
        Q = _dense(P)
        C, N = sk_.at(panel, Q)
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        S_ = np.cross(N, T)
        prof = ((-0.5 * w, -0.0006), (-0.5 * w + 0.0012, lift), (0.0, lift * 1.12), (0.5 * w - 0.0012, lift), (0.5 * w, -0.0006))
        VV = np.concatenate([C + S_ * a + N * h for a, h in prof])
        n, k = len(C), len(prof)
        FF = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
        uv = np.concatenate([Q + (0.3, a) for a, h in prof])
        g.obj(name, g.fast_mesh(name, VV, [f[::-1] for f in FF], [M[m]], tone=np.full(len(VV), t), uv=uv, smooth=True))

    def stitch(name, panel, P, lift=0.0007, r=0.00085):
        C, N = sk_.at(panel, _dense(P), lift)
        g.curve(name, C, r, M["thread"], res=1)

    def off(P, d):
        """A line moved sideways by d on the pattern."""
        P = np.asarray(P, float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        return P + np.stack([-T[:, 1], T[:, 0]], 1) * d
    arm_c = np.array(_curve(SHO, (0.224, 0.500), ARM, 14))
    cu0, cu1 = np.array(CUF_I), np.array(CUF_O)
    for pi, sx, nm in ((0, 1, "fr"), (1, -1, "fl"), (2, 1, "br"), (3, -1, "bl")):
        fx = np.array((sx, 1.0))
        front = pi < 2
        # armhole, cuff and waistband seams
        felled(f"jk_arm_{nm}", pi, arm_c * fx)
        for k, d in enumerate((-0.0030, 0.0030)):
            stitch(f"jk_arm_st{k}_{nm}", pi, off(arm_c, d) * fx, 0.0020)
        a, b = cu0 - AXIS * CUFF, cu1 - AXIS * CUFF
        felled(f"jk_cuff_{nm}", pi, [(a + (b - a) * 0.03) * fx, (b - (b - a) * 0.03) * fx], m="denim_band")
        stitch(f"jk_cuff_st_{nm}", pi, [(a + (b - a) * 0.03 + AXIS * 0.003) * fx, (b - (b - a) * 0.03 + AXIS * 0.003) * fx], 0.0020)
        a, b = cu0 - AXIS * 0.006, cu1 - AXIS * 0.006
        stitch(f"jk_cuff_ed_{nm}", pi, [(a + (b - a) * 0.03) * fx, (b - (b - a) * 0.03) * fx])
        x0 = 0.004 if front else 0.0
        felled(f"jk_band_{nm}", pi, [(x0 * sx, BAND), (0.272 * sx, BAND)], m="denim_band")
        stitch(f"jk_band_st_{nm}", pi, [(x0 * sx, BAND - 0.003), (0.272 * sx, BAND - 0.003)], 0.0020)
        stitch(f"jk_band_ed_{nm}", pi, [(x0 * sx, 0.006), (0.270 * sx, 0.006)])
        if not front:
            continue
        # placket, yoke, the two darts down from the flap
        for k, x in enumerate((0.005, 0.031)):
            stitch(f"jk_plk{k}_{nm}", pi, [(x * sx, BAND + 0.004), (x * sx, NECK_F - 0.006 if k == 0 else NECK_F - 0.001)])
        yk = [(0.032, 0.486), (0.120, 0.480), (0.226, 0.486)]
        felled(f"jk_yoke_{nm}", pi, np.array(yk) * fx)
        for k, d in enumerate((-0.0030, 0.0030)):
            stitch(f"jk_yoke_st{k}_{nm}", pi, (np.array(yk) + (0, d)) * fx, 0.0020)
        for j, D in enumerate((((0.090, 0.425), (0.076, 0.24), (0.066, BAND + 0.004)), ((0.182, 0.425), (0.160, 0.24), (0.138, BAND + 0.004)))):
            D = np.array(D)
            felled(f"jk_dart{j}_{nm}", pi, D * fx)
            for k, d in enumerate((-0.0030, 0.0030)):
                stitch(f"jk_dart{j}_st{k}_{nm}", pi, (D + (d, 0)) * fx, 0.0020)
        # the chest pocket's flap, its stitching and its button
        nu, nv = 15, 7
        uu, vv = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
        xa, xb, top = 0.078, 0.194, 0.478
        low = 0.438 - 0.017 * (1 - np.abs(2 * uu - 1))
        Q = np.stack([(xa + (xb - xa) * uu) * sx, top + (low - top) * vv], -1).reshape(-1, 2)
        lift = (0.0030 + 0.0030 * vv ** 2 + 0.0006 * np.sin(uu * 9.0)).reshape(-1)
        C, N = sk_.at(pi, Q)
        FV = C + N * lift[:, None]
        FF = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
        nrm = np.cross(FV[1] - FV[0], FV[nu] - FV[0])
        if nrm @ N[0] < 0:
            FF = [f[::-1] for f in FF]
        rim_ = np.minimum(np.minimum(uu, 1 - uu) * 0.116, (1 - vv) * 0.05).reshape(-1)
        fo = g.obj(f"jk_flap_{nm}", g.fast_mesh(f"jk_flap_{nm}", FV, FF, [M["denim"]], tone=np.clip(0.52 + 0.34 * np.exp(-rim_ / 0.004), 0, 1), uv=Q + (0.5, 0.2), smooth=True))
        sm = fo.modifiers.new("t", "SOLIDIFY")
        sm.thickness, sm.offset = 0.0030, -1.0
        ins = [(xa + 0.005, top - 0.004), (xa + 0.005, 0.4395), ((xa + xb) / 2, 0.4265), (xb - 0.005, 0.4395), (xb - 0.005, top - 0.004)]
        P_, N_ = sk_.at(pi, _dense(np.array(ins) * fx))
        yy = (top - _dense(np.array(ins))[:, 1]) / 0.05
        g.curve(f"jk_flap_st_{nm}", P_ + N_ * (0.0036 + 0.0030 * np.clip(yy, 0, 1) ** 2)[:, None], 0.00085, M["thread"], res=1)
        bt = Buf_()
        C, N = sk_.at(pi, [((xa + xb) / 2 * sx, 0.434)], 0.0058)
        bt.cyl(C[0], C[0] + N[0] * 0.0030, 0.0082, 0.0074, n=24)
        bt.cyl(C[0] + N[0] * 0.0030, C[0] + N[0] * 0.0036, 0.0050, 0.0046, n=20)
        C, N = sk_.at(pi, [(0.017 * sx, BAND / 2)], 0.0006)
        bt.cyl(C[0], C[0] + N[0] * 0.0030, 0.0082, 0.0074, n=24)
        bt.obj(f"jk_buttons_{nm}", M["zip"], smooth=True, angle=40)
    # the collar's edge stitched
    nr = ch["collar_rows"][0]
    row = np.array(ch[f"collar{nr - 1}"])
    P_ = X[row] + sk_.N[row] * 0.0007
    g.curve("jk_collar_st", P_[1:-1], 0.00085, M["thread"], res=1)
    # ---- the zip, open: tape and teeth down both fronts
    for pi, sx, nm in ((0, 1, "fr"), (1, -1, "fl")):
        y = np.arange(0.006, NECK_F - 0.004, 0.0036)
        A, N = sk_.at(pi, np.stack([np.full(len(y), 0.0005 * sx), y], 1))
        B, _ = sk_.at(pi, np.stack([np.full(len(y), 0.014 * sx), y], 1))
        O = A - B
        O /= np.linalg.norm(O, axis=1)[:, None]                    # off the edge, in the cloth's plane
        for _ in range(3):
            O[1:-1] = (O[:-2] + 2 * O[1:-1] + O[2:]) / 4
        O /= np.linalg.norm(O, axis=1)[:, None]
        T = np.gradient(A, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        A = A - N * 0.0020
        rows_ = np.concatenate([A + O * d + N * h for d, h in ((-0.006, -0.0004), (0.0, 0.0), (0.0055, 0.0), (0.0055, -0.0008), (-0.006, -0.0012))])
        n = len(y)
        FF = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(4) for i in range(n - 1)]
        g.obj(f"jk_tape_{nm}", g.fast_mesh(f"jk_tape_{nm}", rows_, FF, [M["tape"]], tone=np.full(len(rows_), 0.5), smooth=False))
        TV, TF = [], []
        for i in range(n):
            o_, t_, n_ = O[i], T[i], N[i]
            q = A[i] + o_ * 0.0062
            b0 = len(TV)
            for a, b_, h in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
                TV.append(q + o_ * a * 0.0024 + t_ * b_ * 0.00115 * (0.75 if a > 0 else 1.0) + n_ * h * 0.0014)
            TF += [tuple(b0 + k for k in f) for f in g._BOX_F]
        g.obj(f"jk_teeth_{nm}", g.fast_mesh(f"jk_teeth_{nm}", TV, TF, [M["zip"]], tone=np.full(len(TV), 0.5)))
        if nm == "fr":                                             # its slider, run right down, the tab lying on the cloth
            b_ = Buf_()
            i = 9
            q, o_, t_, n_ = A[i] + O[i] * 0.005, O[i], T[i], N[i]
            P8 = [q + t_ * a * 0.0065 + o_ * w * (0.0050 if a > 0 else 0.0038) + n_ * h * 0.0032 for h in (-1, 1) for a, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            b_.add(P8, g._BOX_F)
            C, NN = sk_.at(0, [(0.004, 0.044), (0.013, 0.070)], 0.0036)
            b_.beam(q + n_ * 0.0040, C[0], 0.0032, 0.0014, up=tuple(n_))
            b_.beam(C[0], C[1], 0.0078, 0.0016, up=tuple(NN[1]))
            b_.obj("jk_slider", M["zip"], bevel=0.0005)
    lo, hi = X.min(0), X.max(0)
    print(f"LAKE_TOWN jacket: {len(W)} points, {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} m, {hi[2] - lo[2]:.3f} m high", flush=True)
    return ob


def Buf_():
    return g.Buf(7)
