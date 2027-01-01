"""Cloth of the bay, settled by Blender's own cloth solver and kept in out/stages/hospital_bay/cache:
the half-drawn curtain, the crumpled sheet, the pillow with the dent of a head, the folded blanket.

    heavy <bpy python> -I scenes/stages/hospital_bay_cloth.py        settles everything that is missing

Trolley space: middle of the trolley on the floor, +y to the head, +x to the patient's left.
"""
import math
import os
import sys

if __name__ == "__main__":
    H_ = os.path.dirname(os.path.abspath(__file__))
    sys.path[:0] = [H_, os.path.join(H_, "..", "..", "..", "noir-kit")]

import bpy
import numpy as np

from hospital_bay_kit import Noise, cache, quads, smooth

STAGE = "hospital_bay"


# ---------------------------------------------------------------- the solver
def simulate(V0, F, frames=60, pins=None, end=None, move=(1, 20), release=None, rest=None, colliders=(), mass=0.25, tension=20.0, shear=6.0, bend=0.4,
             damping=6.0, bend_damp=0.5, air=1.5, quality=8, dist=0.004, self_dist=0.0028, self_friction=6.0, friction=14.0, pressure=0.0, gravity=1.0):
    """Cloth from V0 (n, 3) and faces F: pins {index: weight} travel from V0 to `end` during frames `move` and let go at frame
    `release`; `rest` is the shape it would like to have; colliders [(V, F)]."""
    sc = bpy.context.scene
    me = bpy.data.meshes.new("sim")
    me.from_pydata([tuple(v) for v in V0], [], [tuple(int(i) for i in f) for f in F])
    ob = bpy.data.objects.new("sim", me)
    sc.collection.objects.link(ob)
    ob.shape_key_add(name="Basis")
    if rest is not None:
        kr = ob.shape_key_add(name="rest")
        kr.data.foreach_set("co", np.asarray(rest, np.float32).ravel())
        kr.value = 0.0                                                              # a wish, not where it starts
    if end is not None:
        kb = ob.shape_key_add(name="end")
        kb.data.foreach_set("co", np.asarray(end, np.float32).ravel())
        for f, v in ((move[0], 0.0), (move[1], 1.0)):
            kb.value = v
            kb.keyframe_insert("value", frame=f)
    cols = []
    for k, (cv, cf) in enumerate(colliders):
        cm = bpy.data.meshes.new(f"col{k}")
        cm.from_pydata([tuple(v) for v in cv], [], [tuple(int(i) for i in f) for f in cf])
        co = bpy.data.objects.new(f"col{k}", cm)
        sc.collection.objects.link(co)
        co.modifiers.new("col", "COLLISION")
        co.collision.thickness_outer = 0.004
        co.collision.thickness_inner = 0.05
        co.collision.cloth_friction = friction
        cols.append(co)
    mod = ob.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality, s.mass = quality, mass
    s.tension_stiffness = s.compression_stiffness = tension
    s.shear_stiffness, s.bending_model, s.bending_stiffness = shear, "ANGULAR", bend
    s.tension_damping = s.compression_damping = s.shear_damping = damping
    s.bending_damping, s.air_damping = bend_damp, air
    s.effector_weights.gravity = gravity
    if rest is not None:
        s.rest_shape_key = me.shape_keys.key_blocks["rest"]
    if pins:
        vg = ob.vertex_groups.new(name="pin")
        for i, w in pins.items():
            vg.add([int(i)], float(w), "REPLACE")
        s.vertex_group_mass = "pin"
        s.pin_stiffness = 1.0
        if release:
            s.keyframe_insert("pin_stiffness", frame=release)
            s.pin_stiffness = 0.0
            s.keyframe_insert("pin_stiffness", frame=release + 2)
    if pressure:
        s.use_pressure, s.uniform_pressure_force = True, pressure
    c = mod.collision_settings
    c.collision_quality, c.distance_min = 4, dist
    c.use_self_collision, c.self_distance_min, c.self_friction = True, self_dist, self_friction
    c.friction = friction
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    old = sc.frame_current, sc.frame_start, sc.frame_end
    sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(ev.data.vertices) * 3, np.float32)
    ev.data.vertices.foreach_get("co", co)
    sc.frame_start, sc.frame_end = old[1], old[2]
    sc.frame_set(old[0])
    for o in [ob] + cols:
        bpy.data.objects.remove(o)
    return co.reshape(-1, 3)


# ---------------------------------------------------------------- the curtain
def _curtain(seed, rail, cloth, high, hooks):
    """Hung on `hooks` gliders along `rail` metres, `cloth` metres wide: x 0 at its free edge, running to -rail; y to the bay."""
    rng = np.random.RandomState(seed)
    nu, nv = int(cloth / 0.0125) + 1, int(high / 0.0145) + 1
    step = rng.uniform(0.70, 1.30, hooks - 1)
    step[rng.choice(hooks - 1, 3, replace=False)] *= 1.45                          # pulled along by hand: some gliders hang back
    at = np.concatenate([[0.0], np.cumsum(step)])
    at = at / at[-1] * rail
    s_h = np.linspace(0.0, cloth, hooks)
    s = np.linspace(0, cloth, nu)
    x, y = np.zeros(nu), np.zeros(nu)
    side = 1.0
    for k in range(hooks - 1):
        L, c = s_h[k + 1] - s_h[k], at[k + 1] - at[k]
        t = np.linspace(0, 1, 200)
        lo, hi = 0.0, 0.2                                                           # depth of a fold with the cloth's own length
        for _ in range(40):
            a = (lo + hi) / 2
            n = np.sum(np.hypot(np.diff(c * t), np.diff(a * np.sin(np.pi * t))))
            lo, hi = (a, hi) if n < L else (lo, a)
        px, py = c * t, side * a * np.sin(np.pi * t)
        d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))])
        m = (s >= s_h[k] - 1e-9) & (s <= s_h[k + 1] + 1e-9)
        q = (s[m] - s_h[k]) / L * d[-1]
        x[m], y[m] = at[k] + np.interp(q, d, px), np.interp(q, d, py)
        side = -side if rng.rand() > 0.14 else side
    v = np.linspace(0, high, nv)
    N, N2 = Noise(seed + 1), Noise(seed + 2)
    U, W = np.meshgrid(s, v)
    low = smooth(high, 0.0, W)
    X = -x[None] + low * 0.020 * N.fbm(U * 2.2, W * 1.1)
    Y = y[None] * (1 + 0.25 * low * N2.fbm(U * 1.4 + 9, W * 0.7)) + low * 0.035 * N2.fbm(U * 1.8, W * 0.9 + 4)
    P = np.stack([X, Y, W], -1)
    row = (nv - 1) * nu
    pins = {row + int(round(h / cloth * (nu - 1))): 1.0 for h in s_h}
    end = P.copy()
    for k, h in enumerate(s_h):                                                     # the last pull that left it half open
        j = int(round(h / cloth * (nu - 1)))
        end[-1, j] = (-at[k], 0.0, high)
    V = simulate(P.reshape(-1, 3), quads(nv, nu), frames=110, pins=pins, end=end.reshape(-1, 3), move=(1, 12), mass=0.22, tension=22.0, shear=5.0, bend=0.35,
                 damping=5.0, bend_damp=0.6, air=2.2, quality=8, self_dist=0.0035)
    uv = np.stack([U, W], -1)
    return dict(P=V.reshape(nv, nu, 3).astype(np.float32), uv=uv.astype(np.float32), hooks=np.array([(-a, high) for a in at], np.float32))


def curtain(seed=4, rail=1.40, cloth=2.55, high=1.90, hooks=18):
    return cache(STAGE, "curtain", _curtain, seed, rail, cloth, high, hooks)


HOLD = {}                                                                          # V, F of the hand and the arm that hold it: read from the placed figure, never kept here


def _held(key, wide, grip, along, width, radius, frames):
    """The curtain as it was left, drawn to `wide` metres, and its free edge gathered in a fist: `width` metres of cloth run through the
    point `grip` in the direction `along` (downward) as a bundle of `radius`. Above it the pull goes up to the hooks, below it hangs free."""
    c = curtain()
    P = c["P"].astype(float).copy()
    nv, nu = P.shape[:2]
    k = wide / 1.400
    P[..., 0] = np.maximum(P[..., 0] + 1.400, 0.006) * k
    P[..., 1] *= min(1.18, k ** -0.55)
    s = c["uv"][0, :, 0]
    g, d = np.array(grip, float), np.array(along, float)
    d /= np.linalg.norm(d)
    a = np.cross(d, (0.0, 1.0, 0.0))                                                # across the fist: the layers lie side by side along a, each runs to and fro along b
    a /= np.linalg.norm(a)
    b = np.cross(d, a)
    cols = np.nonzero(s <= width)[0]
    mid = P[:, cols, 2].mean(1)
    rows = np.nonzero(np.abs(mid - g[2]) < 0.026)[0]
    end, pins = P.copy(), {(nv - 1) * nu + int(round(h)): 1.0 for h in np.linspace(0, nu - 1, len(c["hooks"]))}
    for j in rows:
        t = (g[2] - mid[j]) / -d[2]
        for n, i in enumerate(cols):
            u = (n + 0.5) / len(cols) * 2 - 1                                       # the free edge is the layer on the far side
            r = radius * math.sqrt(max(0.0, 1 - (0.94 * u) ** 2))
            end[j, i] = g + d * t + a * (radius * 0.94 * u) * (1 if a[0] < 0 else -1) + b * r * (1 if n % 2 else -1)
            pins[int(j * nu + i)] = 1.0
    print(f"CURTAIN held: {len(cols)} columns, {len(rows)} rows at {mid[rows].round(3)}", flush=True)
    V = simulate(P.reshape(-1, 3), quads(nv, nu), frames=frames, pins=pins, end=end.reshape(-1, 3), move=(1, int(frames * 0.45)), colliders=[(HOLD["V"], HOLD["F"])] if HOLD else (),
                 mass=0.22, tension=22.0, shear=5.0, bend=0.30, damping=5.0, bend_damp=0.6, air=2.0, quality=7, self_dist=0.0016, friction=3.0)
    return dict(P=V.reshape(nv, nu, 3).astype(np.float32), uv=c["uv"])


def held(key, wide, grip, along, width=0.20, radius=0.009, frames=90):
    return cache(STAGE, "held", _held, key, round(wide, 4), tuple(round(float(q), 4) for q in grip), tuple(round(float(q), 4) for q in along), width, radius, frames)


# ---------------------------------------------------------------- the mattress the rest lies on
BED = dict(half=0.325, foot=-0.985, hinge=0.16, back=0.79, tilt=34.0, top=0.800, thick=0.090, soft=0.055)


def bed_line(n=90, drop=0.0):
    """(y, z) along the middle of the mattress top, foot to head, with the bend of the backrest rounded."""
    b = BED
    a = math.radians(b["tilt"])
    L1, L2 = b["hinge"] - b["foot"], b["back"]
    s = np.linspace(0, L1 + L2, n)
    ang = a * smooth(L1 - 0.09, L1 + 0.09, s)
    ds = np.diff(s, prepend=0.0)
    y, z = b["foot"] + np.cumsum(ds * np.cos(ang)), b["top"] + np.cumsum(ds * np.sin(ang))
    return s, y + drop * np.sin(ang), z - drop * np.cos(ang), ang


def mattress(nx=40, n=110):
    """Its skin as a closed tube of rings with soft edges and the hollow that years of patients left: (V, F)."""
    b = BED
    s, y, z, ang = bed_line(n)
    N = Noise(5)
    r, hw, t = b["soft"], b["half"], b["thick"]
    half = []                                                                       # section from the middle of the top to the middle below
    for u in np.linspace(0, hw - r * 0.75, nx // 4):
        half.append((u, 0.0))
    for k in range(1, 9):
        q = math.pi / 2 * k / 8
        half.append((hw - r * 0.75 + r * 0.75 * math.sin(q), -t * 0.5 * (1 - math.cos(q))))
    for k in range(1, 9):
        q = math.pi / 2 * k / 8
        half.append((hw - r * 0.4 + r * 0.4 * math.cos(q), -t * 0.5 - t * 0.5 * math.sin(q)))
    half.append((0.0, -t))
    sec = [(u, w) for u, w in half] + [(-u, w) for u, w in half[-2:0:-1]]
    L = s[-1]
    rings = []
    for i in range(n):
        e = min(s[i], L - s[i])
        k = 1.0 if e > r else math.sqrt(max(0.0, 1 - ((r - e) / r) ** 2))            # rounded foot and head ends
        ring = []
        for u, w in sec:
            top = 1.0 if w > -t * 0.3 else 0.0
            hollow = top * (0.014 * math.exp(-((s[i] - 0.98) / 0.26) ** 2 - (u / 0.20) ** 2) + 0.007 * math.exp(-((s[i] - 1.55) / 0.22) ** 2 - (u / 0.18) ** 2))
            lump = top * 0.0028 * float(N.fbm(u * 7, s[i] * 7, 3))
            ww = -t / 2 + (w + t / 2) * (0.35 + 0.65 * k) - hollow + lump
            uu = u * (1 - 0.06 * (1 - k))
            ring.append((uu, y[i] - ww * math.sin(ang[i]), z[i] + ww * math.cos(ang[i])))
        rings.append(ring)
    R = np.array(rings, np.float32)
    k, m, _ = R.shape
    F = [tuple(int(q) for q in f) for f in quads(k, m, wrap_u=True)] + [tuple(reversed(range(m))), tuple(range((k - 1) * m, k * m))]
    return R.reshape(-1, 3), F


# ---------------------------------------------------------------- the sheet
def _sheet(seed, wide, long, cell):
    """Laid, lain on, pushed down and to one side when somebody got up."""
    rng = np.random.RandomState(seed)
    nx, ny = int(wide / cell) + 1, int(long / cell) + 1
    s0, y0, z0, a0 = bed_line(200)
    L = s0[-1]
    u = np.linspace(-wide / 2, wide / 2, nx) + 0.035
    v = np.linspace(-0.13, -0.13 + long, ny)
    Uu, Vv = np.meshgrid(u, v)
    sq = 0.935
    Us = (Uu - 0.035) * sq + 0.035
    Vs = (Vv - L / 2) * sq + L / 2
    vv = np.clip(Vs, 0, L)
    Y, Z, A = np.interp(vv, s0, y0), np.interp(vv, s0, z0), np.interp(vv, s0, a0)
    over = Vs - vv
    N = Noise(seed)
    lift = 0.022 + 0.012 * N.fbm(Uu * 5, Vv * 5)
    hw = BED["half"]
    out = np.maximum(np.abs(Us) - hw - 0.012, 0)
    X = np.sign(Us) * (np.minimum(np.abs(Us), hw + 0.012) + 0.25 * out)
    P = np.stack([X, Y + over * np.cos(A) - lift * np.sin(A), Z + over * np.sin(A) + lift * np.cos(A) - 0.97 * out], -1)
    under = over < 0                                                                # beyond the foot end it hangs
    P[..., 1] = np.where(under, BED["foot"] - 0.018 + 0.25 * over, P[..., 1])
    P[..., 2] = np.where(under, P[..., 2] + 0.97 * over, P[..., 2])
    rest = np.stack([Uu, Vv, np.zeros_like(Uu)], -1)
    end = P.copy()
    pins = {}

    def grab(cu, cv, r, move):
        d = np.hypot(Uu - cu, Vv - cv)
        w = smooth(r, r * 0.4, d)
        for j, i in zip(*np.nonzero(w > 0.05)):
            pins[j * nx + i] = max(float(w[j, i]), pins.get(j * nx + i, 0.0))
        end[...] = end + w[..., None] * np.array(move)
    grab(0.14, 0.92, 0.085, (0.105, -0.050, 0.030))                                 # a hand pushing off the edge
    grab(-0.08, 0.34, 0.080, (0.070, 0.105, 0.034))                                 # heels dragged
    grab(-0.19, 1.34, 0.070, (0.055, -0.085, 0.020))                                # a shoulder
    grab(0.25, 0.20, 0.060, (-0.075, 0.065, 0.040))
    V = simulate(P.reshape(-1, 3), quads(ny, nx), frames=72, pins=pins, end=end.reshape(-1, 3), move=(4, 20), release=24, rest=rest.reshape(-1, 3),
                 colliders=[mattress()], mass=0.20, tension=16.0, shear=4.0, bend=0.10, damping=5.0, bend_damp=0.4, air=2.0, quality=9, dist=0.0035,
                 self_dist=0.0026, friction=34.0, self_friction=12.0)
    return dict(P=V.reshape(ny, nx, 3).astype(np.float32), uv=np.stack([Uu - u[0], Vv - v[0]], -1).astype(np.float32))


def sheet(seed=7, wide=1.02, long=2.05, cell=0.0105):
    return cache(STAGE, "sheet", _sheet, seed, wide, long, cell)


# ---------------------------------------------------------------- the pillow
def _pillow(seed, w, h, cell, press):
    nx, ny = int(w / cell) + 1, int(h / cell) + 1
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    N = Noise(seed)
    bulge = 0.055 * (np.clip(1 - (2 * u / w) ** 2, 0, 1) * np.clip(1 - (2 * v / h) ** 2, 0, 1)) ** 0.5
    top = np.stack([u, v, bulge * (1 + 0.3 * N.fbm(u * 6, v * 6)) + 0.001], -1).reshape(-1, 3)
    edge = np.zeros((ny, nx), bool)
    edge[0], edge[-1], edge[:, 0], edge[:, -1] = True, True, True, True
    e = edge.ravel()
    idx = np.where(e, np.arange(nx * ny), 0)
    idx[~e] = nx * ny + np.arange((~e).sum())
    low = top[~e].copy()
    low[:, 2] *= -1
    V = np.concatenate([top, low])
    Q = quads(ny, nx)
    F = np.concatenate([Q, idx[Q][:, ::-1]])
    flat = np.concatenate([np.stack([u.ravel(), v.ravel(), np.full(nx * ny, 0.0)], 1), np.stack([u.ravel(), v.ravel(), np.full(nx * ny, 0.0)], 1)[~e]])
    flat[:, :2] *= 1.02
    # the slope of the backrest, in the pillow's own space (z off the slope): a board, and a head that comes down and goes again
    board = [(-0.6, -0.5, -0.085), (0.6, -0.5, -0.085), (0.6, 0.5, -0.085), (-0.6, 0.5, -0.085)]
    kw = dict(rest=flat, colliders=[(board, [(0, 1, 2, 3)])], mass=0.002, tension=9.0, shear=3.0, bend=0.02, quality=8, self_dist=0.002, gravity=0.8)
    V1 = simulate(V, F, frames=40, pressure=press, damping=3.0, bend_damp=0.1, air=1.0, **kw)
    d = np.hypot((V1[:, 0] + 0.05) / 0.135, (V1[:, 1] + 0.01) / 0.105)
    dent = np.exp(-d ** 2)
    up = smooth(-0.01, 0.03, V1[:, 2])
    hit = V1.copy()
    hit[:, 2] -= 0.050 * dent * up
    pins = {int(i): float(dent[i]) for i in np.nonzero((dent > 0.35) & (up > 0.5))[0]}
    V2 = simulate(V1, F, frames=30, pins=pins, end=hit, move=(1, 14), release=18, pressure=press * 0.35, damping=8.0, bend_damp=0.3, air=4.0, **kw)
    uv = np.concatenate([np.stack([u.ravel(), v.ravel()], 1), np.stack([u.ravel(), v.ravel()], 1)[~e]])
    return dict(V=V2.astype(np.float32), F=F.astype(np.int32), uv=uv.astype(np.float32))


def pillow(seed=3, w=0.66, h=0.44, cell=0.0105, press=260.0, flat=0.085):
    """The settled pillow, then lain in for a night: pressed on to the slope (z = -flat), its seam down on the sheet, the filling slid to
    its lower side, the dent of a head, and creases that run from the corners into the dent."""
    r = cache(STAGE, "pillow", _pillow, seed, w, h, cell, press)
    V = r["V"].astype(float)
    N = Noise(seed + 40)
    a, b = V[:, 0] / (w / 2), V[:, 1] / (h / 2)
    e = (np.abs(a) ** 3.2 + np.abs(b) ** 3.2) ** (1 / 3.2)
    corner = smooth(0.55, 1.0, np.abs(a)) * smooth(0.45, 1.0, np.abs(b))
    s = 0.70 - 0.49 * smooth(0.42, 1.0, e) + 0.10 * corner
    s *= 1 - 0.17 * np.clip(b, -1, 1) * (1 - 0.6 * smooth(0.7, 1.0, e))
    z = (V[:, 2] + flat) * s
    top = smooth(0.25, 0.60, (V[:, 2] + flat) / (2 * flat))
    q = np.hypot((V[:, 0] + 0.045) / 0.150, (V[:, 1] - 0.012) / 0.100)
    dent = np.exp(-q ** 2)
    ang = np.arctan2((V[:, 1] - 0.012) / 0.100, (V[:, 0] + 0.045) / 0.150)
    fold = N.fbm(ang * 2.1 + 9, q * 0.9, 3) + 0.5 * N.fbm(ang * 5.5 + 30, q * 1.3, 2)
    crease = np.abs(fold) ** 0.7
    z += top * (-0.030 * dent - 0.0150 * (0.55 - crease) * smooth(0.55, 1.1, q) * smooth(1.02, 0.75, e) + 0.004 * N.fbm(a * 3.0, b * 3.0, 3))
    V[:, 2] = np.maximum(z, 0.0012) - flat
    V[:, 1] -= 0.018 * smooth(-0.2, -1.0, b) * (1 - a ** 2) * 0.6                    # the lower side sags a little between its corners
    return dict(V=V.astype(np.float32), F=r["F"], uv=r["uv"])


# ---------------------------------------------------------------- the blanket: folded in a hurry, left at the foot
def _blanket(seed, w, d, leaves, t):
    """Side view: one long strip folded back and forth, its bends round; the leaves lie a little askew and sag at the corners."""
    N, rng = Noise(seed), np.random.RandomState(seed)
    path, n = [], 46
    z = 0.0
    for k in range(leaves):
        x0, x1 = -d / 2 + rng.uniform(0, 0.014), d / 2 - rng.uniform(0, 0.016)
        xs = np.linspace(x0, x1, n) if k % 2 == 0 else np.linspace(x1, x0, n)
        path += [(x, z + t * 0.5) for x in xs]
        if k < leaves - 1:
            r = t * 0.5 * rng.uniform(1.0, 1.25)
            sx = 1 if k % 2 == 0 else -1
            path += [(xs[-1] + sx * r * 1.35 * math.sin(q), z + t * 0.5 + r - r * math.cos(q)) for q in np.linspace(0.25, math.pi - 0.25, 9)]
            z += t * rng.uniform(1.0, 1.16)
    path = np.array(path)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
    m = 64
    across = np.linspace(-w / 2, w / 2, m)
    P = np.zeros((len(path), m, 3), np.float32)
    top = path[:, 1].max()
    for j, a in enumerate(across):
        level = path[:, 1] / top
        skew = 0.012 * (level - 0.5) * N(level * 3.1, 2.0)
        P[:, j, 0] = a * (1 + 0.018 * N.fbm(level * 5, s * 0.6 + 3, 2)) + 0.014 * N(level * 4 + 5, 0.5)
        P[:, j, 1] = path[:, 0] * (1 + 0.02 * N.fbm(a * 3 + level * 4, 1.5, 2)) + skew
        edge = smooth(w / 2 - 0.07, w / 2, abs(a))
        P[:, j, 2] = path[:, 1] * (1 - 0.13 * edge * (0.6 + 0.4 * N(level * 2, a * 3))) + level * (0.010 * N.fbm(a * 5, path[:, 0] * 5 + 8, 3) + 0.006 * N.fbm(a * 14, path[:, 0] * 14, 2))
    uv = np.stack(np.broadcast_arrays(across[None] + w / 2, s[:, None]), -1)
    return dict(P=P, uv=uv.astype(np.float32))


def blanket(seed=11, w=0.52, d=0.34, leaves=7, t=0.0135):
    return cache(STAGE, "blanket", _blanket, seed, w, d, leaves, t)


if __name__ == "__main__":
    import time
    import setkit as sk
    sk.reset()
    which = [a for a in sys.argv[1:] if a in ("curtain", "sheet", "pillow", "blanket")] or ["blanket", "pillow", "sheet", "curtain"]
    for n in which:
        t0 = time.time()
        r = globals()[n]()
        P = r.get("P", r.get("V")).reshape(-1, 3)
        print(f"CLOTH {n} {time.time() - t0:.0f} s, {len(P)} points, box {P.min(0).round(3)} .. {P.max(0).round(3)}, bad {int((~np.isfinite(P)).sum())}", flush=True)
