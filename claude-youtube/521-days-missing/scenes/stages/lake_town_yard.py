"""lake_town's driveway pieces: the jacket on the concrete (cut from flat pattern pieces, sewn, dropped and settled by a
cloth simulation, then lined, ribbed and seamed) and the plain dark SUV at the side street's kerb; and the soft branch in
the foreground of the window camera. The jacket is generic: no logo, no text, nothing in or on it.
"""
import hashlib
import inspect
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt

M = mt.M
JACKET = dict(at=(-2.20, -10.20), turn=math.radians(160.0))        # where it lies on the drive, and how it is turned
SUV_AT = (-11.0, -0.8, 90.8)

# ---------------------------------------------------------------- the jacket: pattern
H = 0.0135                                                        # the cloth's grid
NECK, SHO, ARM = (0.085, 0.675), (0.235, 0.628), (0.278, 0.395)
CUF_O, CUF_I = (0.628, 0.140), (0.532, 0.070)
HEM = (0.268, 0.0)


def _chain(P, step=H):
    """Points along a polyline, evenly spaced, both ends kept."""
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
    """One half panel (x >= 0) as named edge chains, its inner seam lines, and its triangles."""
    neck_mid = (0.0, 0.592) if front else (0.0, 0.652)
    E = {
        "hem": _chain([(0.0, 0.0), HEM]),
        "side": _chain([HEM, (0.272, 0.2), ARM]),
        "under": _chain([ARM, CUF_I]),
        "cuff": _chain([CUF_I, CUF_O]),
        "outer": _chain([CUF_O, (0.42, 0.44), SHO]),
        "shoulder": _chain([SHO, NECK]),
        "neck": _chain(_curve(NECK, (0.075, 0.60) if front else (0.06, 0.652), neck_mid)),
        "mid": _chain([neck_mid, (0.0, 0.0)]),
    }
    order = ("hem", "side", "under", "cuff", "outer", "shoulder", "neck", "mid")
    P, tags, loop = [], {}, []
    for k in order:
        c = E[k]
        ids = []
        for i, p in enumerate(c):
            if i == 0 and loop:
                ids.append(loop[-1])
                continue
            if k == "mid" and i == len(c) - 1:
                ids.append(0)
                continue
            loop.append(len(P))
            ids.append(len(P))
            P.append(p)
        tags[k] = ids
    poly = np.array(P)
    lines = {"armhole": _chain(_curve(SHO, (0.215, 0.50), ARM, 10))[1:-1]}
    if front:
        lines["pocket"] = _chain([(0.115, 0.135), (0.172, 0.275)])
    edges = [(loop[i], loop[(i + 1) % len(loop)]) for i in range(len(loop))]
    for k, c in lines.items():
        ids = list(range(len(P), len(P) + len(c)))
        P += c
        edges += list(zip(ids[:-1], ids[1:]))
        tags[k] = ids
    if "armhole" in tags:
        tags["armhole"] = [tags["shoulder"][0]] + tags["armhole"] + [tags["under"][0]]
    fixed = np.array(P)
    # interior points: a slightly shaken triangular grid
    rs = np.random.RandomState(5 if front else 6)
    xs, ys = np.arange(0.0, 0.66, H), np.arange(0.0, 0.70, H * 0.866)
    G = np.array([(x + (j % 2) * H / 2, y) for j, y in enumerate(ys) for x in xs]) + rs.uniform(-0.0012, 0.0012, (len(xs) * len(ys), 2))
    x, y = G[:, 0], G[:, 1]
    inside = np.zeros(len(G), bool)
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        c = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        inside ^= c
    d = np.min(np.linalg.norm(G[:, None] - fixed[None], axis=2), axis=1)
    G = G[inside & (d > H * 0.62)]
    A = np.concatenate([fixed, G])
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in A], edges, [loop], 1, 1e-6)
    v = np.array(v)
    back = {}
    for new, src in enumerate(ov):
        for s in src:
            back[s] = new
    return v, [tuple(t) for t in f], {k: [back[i] for i in ids] for k, ids in tags.items()}


def _pattern():
    """The whole jacket flat: V2 (pattern x, y), layer (+1 front, -1 back), F, uv, material, chains of seams."""
    V, L, F, chains = [], [], [], {}
    index = {}

    def add(front, mirror):
        v, f, t = _half(front)
        v = v.copy()
        if mirror:
            v[:, 0] *= -1
        share = set()
        for k in ("side", "under", "outer", "shoulder"):
            share |= set(t[k])
        mid = set(t["mid"])
        m = {}
        for i, p in enumerate(v):
            key = None
            if i in share:
                key = ("seam", round(p[0], 5), round(p[1], 5))
            elif i in mid and not front:
                key = ("cb", round(p[1], 5))
            if key is not None and key in index:
                m[i] = index[key]
                L[m[i]] = 0 if key[0] == "seam" else -1
                continue
            m[i] = len(V)
            V.append(tuple(p))
            L.append(1 if front else -1)
            if key is not None:
                index[key] = m[i]
        for a, b, c in f:
            tri = (m[a], m[b], m[c])
            F.append(tri if (front != mirror) else tri[::-1])
        nm = ("f" if front else "b") + ("l" if mirror else "r")
        for k, ids in t.items():
            chains[f"{nm}_{k}"] = [m[i] for i in ids]
    for fr in (True, False):
        for mi in (False, True):
            add(fr, mi)
    V, L = np.array(V), np.array(L, float)
    left = np.zeros(len(V), bool)                                  # the left front (its opening edge is at x = 0 too)
    left[[i for i in chains["fl_mid"]]] = True
    left |= V[:, 0] < -1e-6
    chains["left"] = left
    # materials: ribbed hem and cuffs, by place on the pattern
    cu = (np.array(CUF_O) + np.array(CUF_I)) / 2
    ax = np.array(CUF_O) - np.array(CUF_I)
    ax = np.array((-ax[1], ax[0])) / np.linalg.norm(ax)
    if ax.dot(np.array(SHO) - cu) < 0:
        ax = -ax
    C = V[np.array(F)].mean(1)
    Q = np.abs(C[:, 0])[:, None] * np.array([[1, 0]]) + C[:, 1:2] * np.array([[0, 1]])
    beyond = np.where(Q[:, 0] > 0.30, (Q - cu) @ ax, 9.0)
    mi = np.where((C[:, 1] < 0.052) & (np.abs(C[:, 0]) < 0.30), 2, np.where(beyond < 0.058, 3, 0))
    return V, L, F, list(mi), chains


def _sew():
    V, L, F, mi, ch = _pattern()
    uv = V.copy()
    # a rib's ridges run along the arm at the cuff: lay the cuff's uv square to it
    cu, ax = (np.array(CUF_O) + np.array(CUF_I)) / 2, np.array(CUF_O) - np.array(CUF_I)
    ax = ax / np.linalg.norm(ax)
    for f, m in zip(F, mi):
        if m == 3:
            for i in f:
                q = np.array((abs(V[i][0]), V[i][1])) - cu
                uv[i] = (q @ ax, q @ np.array((-ax[1], ax[0])))
    mi = [2 if m == 3 else m for m in mi]
    # the collar: a ribbed band on the neck's edge, front right round the back to front left
    ring = ch["fr_neck"][::-1] + ch["br_neck"][1:] + ch["bl_neck"][::-1][1:] + ch["fl_neck"][1:]
    P = [tuple(p) for p in V]
    Lz = list(L)
    U = [tuple(p) for p in uv]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[ring], axis=0), axis=1))]
    prev = ring
    rows = 6
    for r in range(1, rows + 1):
        cur = []
        for k, i in enumerate(ring):
            p = V[i]
            cur.append(len(P))
            P.append((p[0] * (1 - 0.02 * r), p[1] + 0.0112 * r))
            Lz.append(L[i])
            U.append((s[k], 1.0 + 0.0112 * r))
        for a in range(len(ring) - 1):
            F.append((prev[a], cur[a], cur[a + 1]))
            F.append((prev[a], cur[a + 1], prev[a + 1]))
            mi += [2, 2]
        prev = cur
    ch["collar_top"] = prev
    ch["collar_fr"] = [ring[0]] + [ring[0] * 0 + len(V) + r * len(ring) for r in range(rows)]
    ch["collar_fl"] = [ring[-1]] + [len(V) + r * len(ring) + len(ring) - 1 for r in range(rows)]
    ch["neck"] = ring
    lf = list(ch["left"])
    for r in range(rows):
        lf += [bool(V[i][0] < -1e-6 or k == len(ring) - 1) for k, i in enumerate(ring)]
    ch["left"] = np.array(lf)
    return np.array(P), np.array(Lz), np.array(F), np.array(U), np.array(mi), ch


def _pose(P, L, left):
    """The falling jacket: one front thrown open, one sleeve bent back over the body, the other flung out, the whole of
    it already gathered in waves (their length is the cloth's own, so it settles into folds, not stretch)."""
    x, y = P[:, 0].copy(), P[:, 1].copy()
    # how far inside the seams (a sleeve or body is a tube, not two glued sheets)
    puff = np.where(np.abs(L) > 0.5, 1.0, 0.0)
    z = L * (0.010 + 0.016 * puff * np.clip(np.sin(np.clip((0.30 - np.abs(x)) / 0.30, 0, 1) * 1.57), 0, 1))
    sho, arm = np.array(SHO), np.array(ARM)
    t = (arm - sho) / np.linalg.norm(arm - sho)
    nrm = np.array((-t[1], t[0]))
    if nrm[0] < 0:
        nrm = -nrm

    def beyond(sx):
        q = np.stack([x * sx, y], 1) - sho
        return np.maximum(q @ nrm, 0.0), q @ t
    # right sleeve (x > 0): rolled up and back over the chest
    d, a = beyond(1)
    k = (x > 0.2) & (d > 0.03)
    R = 0.055
    s = d[k] - 0.03
    ang = np.minimum(s / R, math.pi * 0.96)
    rest = np.maximum(s - R * math.pi * 0.96, 0.0)
    lift = z[k]
    u = 0.03 + (R - lift * 1.0) * np.sin(ang) - rest * math.cos(0.12)
    w = R - (R - lift) * np.cos(ang) + rest * 0.10
    a2 = a[k] * 0.92 + rest * 0.10
    base = sho + np.outer(a2, t) + np.outer(u, nrm)
    x[k], y[k], z[k] = base[:, 0], base[:, 1], w + 0.012
    # left sleeve (x < 0): swung out and up from the shoulder
    d, a = beyond(-1)
    k = (x < -0.2) & (d > 0.0)
    f = np.clip(d[k] / 0.12, 0, 1)
    th = 0.62 * f * f * (3 - 2 * f)
    px, py = -x[k] - 0.255, y[k] - 0.51
    c, s_ = np.cos(th), np.sin(th)
    x[k], y[k] = -(0.255 + px * c - py * s_), 0.51 + px * s_ + py * c
    # the left front (x < 0, front layer) turned back on itself, its lining up
    k = (L > 0.5) & left & (P[:, 0] > -0.235)
    fold = -0.125 - 0.05 * (y[k] - 0.3)
    s = x[k] - fold                                             # > 0 toward the opening
    on = s > 0
    R = 0.024
    ang = np.minimum(s / R, math.pi)
    rest = np.maximum(s - R * math.pi, 0)
    xx, zz = x[k], z[k]
    z[k] = np.where(on, zz + R - R * np.cos(ang) + rest * 0.12, zz)
    x[k] = np.where(on, fold + R * np.sin(ang) - rest, xx)
    # gather the whole of it
    ph = 2.2 * np.sin(x * 5.0 + 0.6) + 0.9 * np.sin(x * 11.0 + y * 4.0)
    A, kk = 0.030, 2 * math.pi / 0.215
    z = z + A * np.sin(kk * y + ph) * (0.7 + 0.5 * np.sin(x * 4.0 + 1.0)) + 0.018 * np.sin(2 * math.pi / 0.17 * (x * 0.8 + y * 0.45) + 1.0)
    y = y * 0.80
    x = x * 0.90
    z = z - z.min() + 0.012
    return np.stack([x, y - 0.27, z], 1)


def _settle(V0, F, frames=72):
    """Blender's cloth: heavy cotton, self-collision, friction on the concrete."""
    me = bpy.data.meshes.new("jacket_sim")
    me.from_pydata([tuple(v) for v in V0], [], [tuple(int(i) for i in f) for f in F])
    ob = bpy.data.objects.new("jacket_sim", me)
    bpy.context.scene.collection.objects.link(ob)
    gm = bpy.data.meshes.new("jacket_floor")
    gm.from_pydata([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("jacket_floor", gm)
    bpy.context.scene.collection.objects.link(fl)
    cm = fl.modifiers.new("col", "COLLISION")
    fl.collision.thickness_outer = 0.004
    fl.collision.cloth_friction = 14.0
    mod = ob.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality = 7
    s.mass = 0.30
    s.tension_stiffness = s.compression_stiffness = 22.0
    s.shear_stiffness = 7.0
    s.bending_model = "ANGULAR"
    s.bending_stiffness = 2.2
    s.bending_damping = 0.8
    s.tension_damping = s.compression_damping = s.shear_damping = 8.0
    s.air_damping = 2.0
    c = mod.collision_settings
    c.collision_quality = 3
    c.distance_min = 0.004
    c.use_self_collision = True
    c.self_distance_min = 0.0045
    c.self_friction = 6.0
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    sc = bpy.context.scene
    old = sc.frame_current, sc.frame_start, sc.frame_end
    sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    co = np.empty(len(ev.data.vertices) * 3, np.float32)
    ev.data.vertices.foreach_get("co", co)
    sc.frame_start, sc.frame_end = old[1], old[2]
    sc.frame_set(old[0])
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(fl)
    return co.reshape(-1, 3)


def jacket_shape():
    """The settled jacket (kept beside the stage's renders; settled again when its code changes)."""
    P, L, F, U, mi, ch = _sew()
    src = "".join(inspect.getsource(f) for f in (_half, _pattern, _sew, _pose, _settle)) + repr((H, NECK, SHO, ARM, CUF_O, CUF_I, HEM))
    key = hashlib.sha1(src.encode()).hexdigest()[:12]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "stages", "lake_town")
    p = os.path.join(d, f"cache_jacket_{key}.npz")
    if os.path.exists(p):
        V = np.load(p)["V"]
    else:
        V = _settle(_pose(P, L, ch["left"]), F)
        os.makedirs(d, exist_ok=True)
        np.savez_compressed(p, V=V.astype(np.float32))
    return V.astype(float), F, U, mi, ch


def jacket(at, turn, zfun):
    V, F, U, mi, ch = jacket_shape()
    c, s = math.cos(turn), math.sin(turn)
    cen = np.array([np.median(V[:, 0]), np.median(V[:, 1])])
    W = np.stack([(V[:, 0] - cen[0]) * c - (V[:, 1] - cen[1]) * s + at[0], (V[:, 0] - cen[0]) * s + (V[:, 1] - cen[1]) * c + at[1], V[:, 2]], 1)
    W[:, 2] += np.array([zfun(a, b) for a, b in W[:, :2]]) - 0.002
    me = g.fast_mesh("jacket", W, F, [M["jacket"], M["lining"], M["rib"], M["rib"]], tone=np.full(len(W), 0.5), mi=mi, uv=U, smooth=True)
    ob = g.obj("jacket", me)
    so = ob.modifiers.new("cloth thickness", "SOLIDIFY")
    so.thickness, so.offset, so.material_offset = 0.0024, -1.0, 1
    so.use_rim = True
    su = ob.modifiers.new("smooth", "SUBSURF")
    su.levels, su.render_levels = 1, 2
    # normals out of the cloth, for seams laid on it
    N = np.zeros_like(W)
    n = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], n)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12

    def seam(name, ids, r, m, lift=0.0, step=1):
        P = W[ids] + N[ids] * lift
        Q = P.copy()
        Q[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        g.curve(name, Q[::step], r, m, res=2)
    for nm in ("fr", "br", "fl", "bl"):
        seam(f"jacket_seam_{nm}", ch[f"{nm}_armhole"], 0.0016, M["jacket"], 0.0006)
    for nm in ("fr", "fl"):
        seam(f"jacket_zip_{nm}", ch[f"{nm}_mid"], 0.0030, M["zip"], 0.0)
        seam(f"jacket_pocket_{nm}", ch[f"{nm}_pocket"], 0.0042, M["jacket"], 0.0012)
        seam(f"jacket_shoulder_{nm}", ch[f"{nm}_shoulder"], 0.0015, M["jacket"], 0.0006)
    seam("jacket_collar_edge", ch["collar_top"], 0.0026, M["rib"], 0.0)
    seam("jacket_neck_seam", ch["neck"], 0.0018, M["jacket"], 0.0006)
    for k in ("collar_fr", "collar_fl"):
        seam(f"jacket_zip_{k}", ch[k], 0.0030, M["zip"], 0.0)
    lo, hi = W.min(0), W.max(0)
    print(f"LAKE_TOWN jacket: {len(W)} points, {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} m, {hi[2] - lo[2]:.2f} m high", flush=True)
    return ob


# ---------------------------------------------------------------- the SUV
def suv(cars):
    """A plain dark unmarked SUV, parked, everything off: a slim dark light bar on its roof, a blank plate, dark glass."""
    paint = mt.car_paint("suv paint", mt.P("suv"), cars.SPEC["suv"])
    h = cars.vehicle("suv", "suv", paint)
    s = cars.SPEC["suv"]
    zr = s["gh"]["zr"] + s["gh"]["crown"]
    b = g.Buf()
    x = -0.35
    for sy in (-1, 1):
        b.box((x - 0.05, sy * 0.60 - 0.03, zr - 0.05), (x + 0.05, sy * 0.60 + 0.03, zr + 0.045))
    b.box((x - 0.14, -0.62, zr + 0.035), (x + 0.14, 0.62, zr + 0.060))
    base = b.obj("suv_bar_base", M["black_trim"], bevel=0.008)
    b = g.Buf()
    b.box((x - 0.135, -0.615, zr + 0.060), (x + 0.135, 0.615, zr + 0.105))
    lens = b.obj("suv_bar_lens", M["bar_lens"], bevel=0.016, segs=4)
    for o in (base, lens):
        o.parent = h
    cars.place(h, *SUV_AT, lambda a, b_: -0.135)
    return h


def build(cars, car):
    import lake_town_set as st
    with g.into("driveway"):
        def dz(x, y):
            return 0.014 + (0.118 - 0.014) * min(1.0, max(0.0, (y + 10.2) / 11.12))
        jacket(JACKET["at"], JACKET["turn"], dz)
    if car:
        with g.into("suv"):
            suv(cars)


def window_branch(kit):
    """A street tree whose near boughs come in, soft, at the right edge of the window camera's frame."""
    T, _ = kit
    with g.into("window_fg"):
        g.instance("fg_w", T[0][1], (14.1, -11.4, -0.05), rot_z=2.2, scale=0.85)
        g.instance("fg_l", T[0][2], (14.1, -11.4, -0.05), rot_z=2.2, scale=0.85)
