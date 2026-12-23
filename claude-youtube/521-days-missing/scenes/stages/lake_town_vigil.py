"""lake_town's vigil: a low brick wall beside a town pavement at night, two dozen candles in plain glass jars on its cap and
on the ground, flowers in pink, magenta, yellow, purple and white laid along its foot. Behind the wall stand the people who came, seen from the knees
to the shoulders: the frame's upper edge keeps every face out. No photograph, no poster, no card, no writing. The flames are pale gold (never the signal's orange); behind the wall a dark planted slope, trees, two lamps far off.

World here is its own: x along the wall, y into the park, z up; only this camera shows it.
"""
import math

import bpy
import numpy as np

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
from lake_town_geo import Buf, Frame

M = mt.M
WT = 0.505                 # top of the bricks
CT = 0.572                 # top of the cap
WD = 0.33                  # the wall's depth

CAMERA = dict(loc=(-1.62, -1.72, 0.80), aim=(0.62, 0.0, 0.60), lens=36, focus=None, focus_m=2.05, fstop=2.5, clip_end=30000.0, shift_y=0.0)

rs = np.random.RandomState(521 % 97)


# ---------------------------------------------------------------- flowers as arrays: (V, F, material, tone)
def _petal(L, w, lift, curl, nu=3, nv=5, cup=0.35):
    """One petal along +x from the origin: width w, rising by lift, its tip curling by curl; cupped across."""
    V = []
    for j in range(nv + 1):
        t = j / nv
        hw = w / 2 * (math.sin(math.pi * min(1.0, 0.12 + 0.80 * t)) ** 0.7)
        for i in range(nu + 1):
            s = 2 * i / nu - 1
            V.append((L * t * math.cos(curl * t * t), s * hw, lift * t + L * curl * -0.5 * t * t + cup * hw * s * s))
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return np.array(V), np.array(F)


def _rotz(V, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([V[:, 0] * c - V[:, 1] * s, V[:, 0] * s + V[:, 1] * c, V[:, 2]], 1)


def _join(parts):
    V, F, Mi, T, n = [], [], [], [], 0
    for v, f, m, t in parts:
        V.append(v)
        F.append(np.asarray(f) + n)
        Mi.append(np.full(len(f), m))
        T.append(np.broadcast_to(t, (len(v),)))
        n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(Mi), np.concatenate(T)


def _dome(r, h, n=12, k=3):
    V = [(r * math.sin(a) * math.cos(b), r * math.sin(a) * math.sin(b), h * math.cos(a)) for a in np.linspace(0.05, 1.57, k + 1) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k) for j in range(n)]
    return np.array(V), np.array(F)


def daisy(seed, m=0):
    r = np.random.RandomState(seed)
    P = []
    n = 17
    for ring, (L, z) in enumerate(((0.034, 0.0), (0.029, 0.003))):
        for k in range(n):
            v, f = _petal(L * r.uniform(0.88, 1.08), 0.0095, r.uniform(-0.002, 0.008), r.uniform(0.0, 0.35), 2, 4, 0.25)
            v[:, 0] += 0.006
            P.append((_rotz(v, 2 * math.pi * (k + 0.5 * ring) / n + r.normal(0, 0.05)) + (0, 0, z), f, m, r.uniform(0.35, 1)))
    v, f = _dome(0.0095, 0.006)
    P.append((v + (0, 0, 0.003), f, 2, 0.5))
    return _join(P)


def mum(seed, m=0):
    """A chrysanthemum: many narrow petals in whorls, closing toward the middle."""
    r = np.random.RandomState(seed)
    P = []
    for ring in range(7):
        q = ring / 6
        n = int(24 - 13 * q)
        for k in range(n):
            v, f = _petal((0.040 - 0.021 * q) * r.uniform(0.9, 1.1), 0.0085 - 0.002 * q, 0.004 + 0.040 * q, 0.5 - 0.9 * q, 2, 4, 0.45)
            v[:, 0] += 0.004 * (1 - q)
            P.append((_rotz(v, 2 * math.pi * (k + 0.5 * (ring % 2)) / n + r.normal(0, 0.08)) + (0, 0, 0.003 * ring), f, m, r.uniform(0.3, 1) * (1 - 0.35 * q)))
    return _join(P)


def carnation(seed, m=0):
    """A carnation: ruffled petals crowded into a loose ball over a green calyx."""
    r = np.random.RandomState(seed)
    P = []
    nu, nv = 8, 5
    for ring, (n, th, L) in enumerate(((9, 1.35, 0.030), (9, 1.05, 0.030), (8, 0.75, 0.029), (6, 0.45, 0.028), (4, 0.18, 0.027))):
        for k in range(n):
            tilt = th + r.normal(0, 0.10)
            wd, ph = 0.026 * r.uniform(0.85, 1.15), r.uniform(0, 6.28)
            V = []
            for j in range(nv + 1):
                t = j / nv
                for i in range(nu + 1):
                    s = 2 * i / nu - 1
                    w = wd / 2 * (0.18 + 0.82 * t ** 1.2)
                    ed = L * t * (1 - 0.16 * s * s * t) + 0.0022 * math.sin(i * 2.4 + ph) * t ** 4
                    V.append((ed, s * w, 0.0042 * math.sin(s * 7.0 + ph) * t ** 1.8 + 0.006 * s * s * t))
            V = np.array(V)
            c, q = math.cos(math.pi / 2 - tilt), math.sin(math.pi / 2 - tilt)
            V = np.stack([V[:, 0] * c - V[:, 2] * q, V[:, 1], V[:, 0] * q + V[:, 2] * c], 1)
            F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
            P.append((_rotz(V, 2 * math.pi * k / n + ring * 0.7 + r.normal(0, 0.1)), np.array(F), m, r.uniform(0.35, 1.0)))
    v, f = _dome(0.0065, 0.004, 10, 2)
    P.append((v * (1, 1, -1) + (0, 0, 0.002), f, 3, 0.4))
    t = _tube([(0, 0, -0.016), (0, 0, 0.003)], 0.0060, 3, 0.4, 8)
    P.append(t)
    return _join(P)


def _tube(P, r, m, tone_, n=5):
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    a = np.array((1.0, 0, 0)) if abs(T[0][2]) > 0.8 else np.array((0, 0, 1.0))
    V = []
    for p, t in zip(P, T):
        s = np.cross(t, a)
        s /= np.linalg.norm(s) + 1e-9
        q = np.cross(t, s)
        for b in np.linspace(0, 2 * math.pi, n, endpoint=False):
            V.append(p + (s * math.cos(b) + q * math.sin(b)) * r)
    k = len(P)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    return np.array(V), np.array(F), m, tone_


def _aim(V, d, roll):
    """Turn a head modelled facing +z to face d."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    a = np.array((1.0, 0, 0)) if abs(d[0]) < 0.8 else np.array((0, 1.0, 0))
    x = np.cross(a, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    c, s = math.cos(roll), math.sin(roll)
    x2, y2 = x * c + y * s, y * c - x * s
    return V[:, :1] * x2 + V[:, 1:2] * y2 + V[:, 2:3] * d


def spray(p0, d, L, r, m=0):
    """Baby's breath: a forked thread of a stem with a cloud of small white dots."""
    P = [_tube([p0, p0 + d * L * 0.6], 0.0009, 3, 0.4, 3)]
    tip = p0 + d * L * 0.6
    for k in range(7):
        e = d * 0.8 + r.normal(0, 0.45, 3)
        e /= np.linalg.norm(e)
        q = tip + e * L * r.uniform(0.18, 0.42)
        P.append(_tube([tip, q], 0.0006, 3, 0.4, 3))
        for _ in range(4):
            c = q + r.normal(0, 0.008, 3)
            v, f = _dome(0.0032, 0.0032, 6, 2)
            P.append((_aim(v, e + r.normal(0, 0.5, 3), 0) + c, f, m, r.uniform(0.5, 1)))
    return P


HEADS = {}


def heads():
    HEADS.clear()
    HEADS["daisy"] = [daisy(k) for k in range(3)]
    HEADS["mum"] = [mum(10 + k) for k in range(3)] + [mum(20 + k, 1) for k in range(2)]
    HEADS["carnation"] = [carnation(30 + k) for k in range(3)] + [carnation(40 + k, 1) for k in range(2)]


def bouquet(name, seed, kinds, n, wrap=True, spread=0.42, length=0.30, petals=("petal", "petal_b"), ribbon=0):
    """A hand-tied bunch along +z, tied at the origin: heads on a dome, leaves, stems below; loosely wrapped or not."""
    r = np.random.RandomState(seed)
    P = []
    for k in range(n):
        f = math.sqrt((k + 0.5) / n)
        az = k * 2.39996 + r.normal(0, 0.2)
        th = spread * f + r.normal(0, 0.03)
        d = np.array((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)))
        L = length * r.uniform(0.86, 1.08) * (1.0 - 0.12 * f)
        kind = kinds[r.randint(len(kinds))]
        hv, hf, hm, ht = HEADS[kind][r.randint(len(HEADS[kind]))]
        tip = d * L
        bend = r.normal(0, 0.012, 3)
        P.append(_tube([tip * t + bend * math.sin(math.pi * t) for t in np.linspace(0, 1, 6)], 0.0021, 3, r.uniform(0.2, 0.9)))
        e = d + r.normal(0, 0.22, 3)
        s = r.uniform(0.88, 1.15)
        for m_ in np.unique(hm):
            q = hf[hm == m_]
            P.append((_aim(hv * s, e, r.uniform(0, 6)) + tip, q, int(m_), ht))
        for _ in range(3):                                         # leaves on the stem
            t = r.uniform(0.35, 0.85)
            v, fc = _petal(r.uniform(0.045, 0.075), 0.018, 0.01, r.uniform(0, 0.8), 2, 4, 0.3)
            P.append((_aim(_rotz(v, r.uniform(0, 6.28)), d + r.normal(0, 0.3, 3), 0) + tip * t, fc, 3, r.uniform()))
        # the stem's foot below the tie
        q = np.array((-d[0] * 0.5, -d[1] * 0.5, -1.0)) * r.uniform(0.10, 0.15)
        P.append(_tube([(0, 0, 0), q], 0.0021, 3, r.uniform(0.2, 0.9)))
    for _ in range(max(2, n // 3)):
        az, th = r.uniform(0, 6.28), spread * r.uniform(0.3, 1.1)
        d = np.array((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)))
        P += spray(d * 0.05, d, length * 1.05, r)
    if wrap:
        nu, nv = 60, 10
        V = []
        for j in range(nv + 1):
            t = j / nv
            z = -0.045 + (length * 0.56 + 0.045) * t
            rad = 0.021 + (math.tan(spread * 1.02) * length * 0.62) * t ** 1.1
            for i in range(nu + 1):
                a = -2.55 + 5.1 * i / nu
                fold = 1 + (0.05 + 0.09 * t) * math.sin(a * 7 + seed) + 0.03 * math.sin(a * 17 + t * 4)
                V.append((rad * fold * math.cos(a), rad * fold * math.sin(a), z + 0.025 * t * math.sin(a * 5 + seed * 2)))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        P.append((np.array(V), np.array(F), 4, 0.5))
    a = np.linspace(0, 6.283, 16)
    P.append(_tube(np.stack([0.021 * np.cos(a), 0.021 * np.sin(a), np.full(16, 0.0)], 1), 0.0042, 5, 0.5, 5))
    for sg in (-1, 1):
        t = np.linspace(0, 1, 8)
        P.append(_tube(np.stack([0.021 + 0.05 * t, sg * 0.022 * np.sin(t * 2.4), -0.05 * t * t + 0.02 * np.sin(t * 3)], 1), 0.0022, 5, 0.5, 4))
    V, F, Mi, T = _join(P)
    return g.fast_mesh(name, V, F, [M[petals[0]], M[petals[1]], M["stamen"], M["stem"], M["paper"], M[f"ribbon{ribbon}"]], tone=T, mi=Mi, smooth=True)


def lay(name, me, x, y, z, heading, pitch, roll=0.0, scale=1.0):
    """Lay a bunch down: heading of its heads in the plan (degrees from +x), pitch up from the ground."""
    from mathutils import Matrix
    ob = g.obj(name, me)
    a, p = math.radians(heading), math.radians(pitch)
    d = np.array((math.cos(a) * math.cos(p), math.sin(a) * math.cos(p), math.sin(p)))
    s = np.array((-math.sin(a), math.cos(a), 0.0))
    u = np.cross(d, s)
    R = Matrix((tuple(s), tuple(u), tuple(d))).transposed()
    ob.matrix_world = Matrix.Translation((x, y, z)) @ (R @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_4x4() @ Matrix.Scale(scale, 4)
    # rest it on the ground: the lowest point (petals may press a little)
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    W = V.reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3()).T
    ob.location.z = z - np.percentile(W[:, 2], 0.6)
    return ob


# ---------------------------------------------------------------- candles
JARS = [   # half profiles (r, z), metres: straight, shouldered, low and wide
    [(0.0, 0.004), (0.036, 0.004), (0.0405, 0.010), (0.0415, 0.020), (0.0415, 0.095), (0.0405, 0.104), (0.0425, 0.106), (0.0428, 0.111), (0.0405, 0.113)],
    [(0.0, 0.004), (0.034, 0.004), (0.0395, 0.010), (0.0405, 0.022), (0.0405, 0.088), (0.037, 0.099), (0.0325, 0.105), (0.0325, 0.121), (0.0342, 0.123), (0.0330, 0.127)],
    [(0.0, 0.004), (0.043, 0.004), (0.0480, 0.011), (0.0495, 0.022), (0.0495, 0.066), (0.0480, 0.073), (0.0500, 0.075), (0.0502, 0.080), (0.0480, 0.082)],
]


def candle(k, x, y, z, jar, s, fill, lean=0.0):
    r = np.random.RandomState(900 + k)
    prof = [(a * s, b * s) for a, b in JARS[jar]]
    ob = g.lathe(f"jar{k}", prof, (x, y, z), M["jar"], n=48)
    ob.visible_shadow = False
    R = max(a for a, b in prof)
    base = g.lathe(f"jar_foot{k}", [(0.0, 0.0), (R * 0.86, 0.0), (R * 0.97, 0.004), (R * 0.95, 0.0075), (0.0, 0.0065)], (x, y, z), M["jar_base"], n=40)
    base.visible_shadow = False
    cr = min(a for a, b in prof[1:]) * 0.86 if jar == 1 else R * 0.80
    zt = 0.0075 + fill
    g.lathe(f"wax{k}", [(cr, 0.0075), (cr, zt - 0.002), (cr * 0.95, zt), (cr * 0.72, zt - 0.0035), (0.0, zt - 0.005)], (x, y, z), M["wax"], n=40)
    zf = z + zt - 0.005
    g.curve(f"wick{k}", [(x, y, zf), (x + 0.0004, y, zf + 0.006), (x + 0.0015, y + 0.0006, zf + 0.0105)], 0.0008, M["wick"], res=1)
    h, w = r.uniform(0.027, 0.036), r.uniform(0.0056, 0.0066)
    t = np.linspace(0, 1, 14)
    pr = [(max(1e-4, w * math.sin(math.pi * min(1, q ** 0.62)) ** 0.9 * (1.0 - 0.25 * q)), q * h) for q in t]
    fl = g.lathe(f"flame{k}", pr, (x + 0.001, y, zf + 0.0055), M["flame"], n=16)
    fl.rotation_euler = (lean + r.normal(0, 0.03), r.normal(0, 0.05), 0)
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy"):   # glossy: the jar's far side drew a second flame
        setattr(fl, a, False)
    p = (x + 0.001, y, zf + 0.0055 + h * 0.5)
    g.light(f"candle{k}", "POINT", p, 1.15 * r.uniform(0.85, 1.15), mt.FLAME, "candles", size=0.006, falloff=0.45)
    if y < 0:                                                      # a ground candle also warms the bricks right behind it
        g.light(f"candle_spill{k}", "SPOT", p, 2.0 * r.uniform(0.85, 1.15), (1.0, 0.60, 0.26), "candles", size=0.012,
                rot=(math.radians(97.0), 0.0, 0.0), spot=128, blend=1.0)
    g.halo(f"flame_halo{k}", p, 0.040, M["halo_flame"])


CANDLES = [   # x, y, on the wall (1) or the ground (0), jar, size, wax height
    (-0.86, 0.15, 1, 0, 1.0, 0.052), (-0.28, 0.12, 1, 1, 1.0, 0.040), (-0.08, 0.20, 1, 2, 1.0, 0.034), (0.10, 0.10, 1, 0, 1.12, 0.066), (0.42, 0.16, 1, 1, 0.94, 0.060),
    (0.62, 0.09, 1, 0, 0.92, 0.036), (0.93, 0.18, 1, 2, 1.05, 0.030), (1.34, 0.12, 1, 0, 1.05, 0.058), (1.62, 0.18, 1, 1, 1.0, 0.044), (2.25, 0.12, 1, 0, 1.0, 0.050), (2.95, 0.16, 1, 2, 1.0, 0.036),
    (-0.74, -0.60, 0, 0, 1.05, 0.056), (-0.33, -0.44, 0, 2, 1.0, 0.030), (-0.20, -0.62, 0, 1, 1.05, 0.062), (0.02, -0.50, 0, 0, 0.95, 0.040), (0.20, -0.68, 0, 0, 1.10, 0.070),
    (0.34, -0.46, 0, 1, 0.95, 0.036), (0.60, -0.60, 0, 2, 1.0, 0.036), (0.80, -0.42, 0, 0, 1.0, 0.060), (1.04, -0.56, 0, 1, 1.0, 0.048), (1.38, -0.44, 0, 0, 1.0, 0.036), (1.66, -0.58, 0, 2, 1.05, 0.034),
    (2.10, -0.46, 0, 0, 1.0, 0.055), (2.62, -0.52, 0, 1, 1.0, 0.045), (3.40, -0.48, 0, 0, 1.0, 0.050), (0.98, -0.86, 0, 0, 0.92, 0.030)]


# ---------------------------------------------------------------- the people
NAVY, COAL, OLIVE, WINE, SAND, PINE, DENIM, GREY = ((0.020, 0.032, 0.085), (0.034, 0.034, 0.040), (0.060, 0.064, 0.026), (0.130, 0.020, 0.038), (0.300, 0.185, 0.090),
                                                    (0.018, 0.075, 0.055), (0.050, 0.100, 0.230), (0.150, 0.150, 0.165))
PEOPLE = [   # who, x, y, turn (0 faces the wall), mirrored, coat, trousers, shirt. The tall ones stand far off: the frame's edge cuts all of them at the shoulders
    ("mother", 0.02, 0.92, 14, 0, PINE, COAL, GREY), ("agent_c", 0.80, 0.96, -10, 0, NAVY, COAL, GREY), ("agent_b", 1.52, 0.92, 12, 0, WINE, NAVY, SAND),
    ("agent_c", 2.26, 1.00, 16, 1, OLIVE, DENIM, SAND), ("agent_b", 2.92, 0.90, -8, 1, GREY, COAL, NAVY), ("agent_c", 3.72, 1.05, -14, 0, SAND, NAVY, GREY),
    ("mother", 0.42, 1.72, -12, 1, WINE, DENIM, SAND), ("agent_c", 1.18, 1.80, 9, 1, COAL, NAVY, DENIM), ("agent_c", 1.98, 1.86, -6, 0, PINE, COAL, SAND), ("agent_c", 3.05, 1.90, 5, 1, NAVY, OLIVE, GREY)]
SKIP = ("hair", "brow", "lash", "eye", "teeth")


def people(zg):
    """Neighbours at the wall. Each figure's meshes are read once and shared; every one of the people has cloth of its own colours."""
    import os
    import sys
    from mathutils import Matrix
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import cast_link
    sheet, kit = cast_link._sheet(), {}
    for cid in sorted({q[0] for q in PEOPLE}):
        who = cast_link.place(cid, "stand")
        dg = bpy.context.evaluated_depsgraph_get()
        parts = []
        for o in who.objects:
            n = o.name[len(cid) + 1:].lower()
            if o.type == "MESH" and not any(w in n for w in SKIP):
                me = o.data if not o.modifiers else bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
                parts.append((n, me, o.matrix_world.copy(), [s.material for s in o.material_slots]))
        for o in list(who.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        kit[cid] = parts
    for k, (cid, x, y, turn, mirrored, coat, trousers, shirt) in enumerate(PEOPLE):
        root = Matrix.Translation((x, y, zg(x, y))) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((-1.0 if mirrored else 1.0, 1.0, 1.0, 1.0))
        own = {}
        for n, me, mw, mats in kit[cid]:
            ob = g.obj(f"neighbour{k}_{n}", me)
            ob.matrix_world = root @ mw
            for i, m in enumerate(mats):
                rgb = next((c for w, c in (("jacket", coat), ("coat", coat), ("trousers", trousers), ("shirt", shirt), ("top", shirt)) if m and m.name[len(cid) + 1:].startswith(w)), None)
                if rgb is None:
                    continue
                if m.name not in own:
                    own[m.name] = c = m.copy()
                    b = sheet.principled(c)
                    ln = b.inputs["Base Color"].links
                    if ln and ln[0].from_node.type == "HUE_SAT" and not ln[0].from_node.inputs["Color"].links:
                        ln[0].from_node.inputs["Color"].default_value = (*rgb, 1)
                    else:
                        for q in list(ln):
                            c.node_tree.links.remove(q)
                        b.inputs["Base Color"].default_value = (*rgb, 1)
                    if not b.inputs["Sheen Tint"].links:
                        b.inputs["Sheen Tint"].default_value = (*(0.5 + 0.5 * v for v in rgb), 1)
                ob.material_slots[i].link = "OBJECT"
                ob.material_slots[i].material = own[m.name]


def ground(x, y):
    return 0.012


def build():
    global rs
    rs = np.random.RandomState(36)
    heads()
    with g.into("vigil"):
        # ---------------- the wall
        br, co = Buf(81), Buf(82)
        g.brick_face(br, Frame((0, 0, 0), (1, 0, 0), (0, -1, 0)), -6.0, 11.0, -0.045, WT - 0.004, depth=0.10)
        co.box((-6.0, 0.0065, -0.2), (11.0, WD, WT))
        br.obj("vigil_bricks", M["brick"], bevel=0.0035, segs=2)
        co.obj("vigil_mortar", M["mortar"])
        cp = Buf(83)
        x = -6.05
        while x < 11.0:
            w = 0.905 + cp.rs.normal(0, 0.003)
            j = cp.rs.normal(0, 0.0015, 2)
            cp.box((x + 0.004, -0.045 + j[0], WT), (x + w - 0.004, WD + 0.045 + j[0], CT + j[1] * 0.4))
            x += w
        cp.obj("vigil_cap", M["cap"], bevel=0.009, segs=3)
        # ---------------- pavement, kerb strip, the planted slope behind
        sl = Buf(84)
        x = -7.0
        while x < 14.0:
            for y0, y1 in ((-1.36, -0.012), (-2.72, -1.372)):
                t = sl.rs.normal(0, 0.0016, 2)
                sl.box((x + 0.0055, y0, -0.12), (x + 1.3645, y1, 0.012 + t[0]), twist=(t[1] * 0.5, t[0] * 0.5, 0))
            x += 1.37
        sl.obj("vigil_pavement", M["walk"], bevel=0.007)
        g.bx("vigil_bedding", -8, 15, -3.2, 0.1, -0.2, 0.003, M["soil"])
        g.grid("vigil_slope", -9, 34, WD - 0.02, 40, 0.5, lambda X, Y: 0.36 + 0.035 * np.maximum(Y - 0.4, 0) + 0.03 * np.sin(X * 1.7) * np.sin(Y * 1.3), M["soil"])
        g.grid("vigil_front", -9, 34, -30, -2.7, 1.0, lambda X, Y: 0.0 * X - 0.02, M["soil"])
        pats = [g.grass_mesh(f"vgrass{k}", 170 + k, 0.7, 2300, (0.04, 0.11), M["blade"]) for k in range(4)]
        g.grass_field("vgrass", pats, 0.7, [(-3.0, 9.6, WD + 0.05, 4.95)], lambda x, y: 0.345 + 0.035 * max(y - 0.4, 0) + 0.03 * math.sin(x * 1.7) * math.sin(y * 1.3), seed=4)
        big = [g.shrub_mesh(f"vshrub{k}", 0.5, 0.75, M["leaf_shrub"], 120 + k, n=3600, leaf=0.044, lumps=7) for k in range(2)]
        for k, (x, y, s) in enumerate(((0.9, 1.75, 1.0), (2.1, 2.1, 1.2), (3.3, 1.7, 1.0), (4.4, 2.2, 1.3), (5.9, 1.9, 1.15), (7.4, 2.4, 1.3), (-0.5, 2.4, 1.1), (9.4, 2.3, 1.3), (11.5, 2.6, 1.4))):
            y += 2.7                                                # behind the people
            g.instance(f"vshrub_i{k}", big[k % 2], (x, y, 0.36 + 0.035 * y), rot_z=k * 1.9, scale=s)
        people(lambda x, y: 0.35 + 0.035 * max(y - 0.4, 0) + 0.03 * math.sin(x * 1.7) * math.sin(y * 1.3))
        import lake_town_set as st
        T, S = st.tree_kit()
        for k, (x, y, t, s) in enumerate(((9.5, 8.0, 0, 0.8), (16.0, 6.0, 2, 1.0), (14.0, 14.0, 1, 0.9), (22.0, 11.0, 0, 1.0), (28.0, 16.0, 2, 1.2), (6.0, 15.0, 2, 1.0), (32.0, 7.0, 1, 1.0))):
            st.plant(f"vtree{k}", T[t], x, y, s, k * 1.3, 0.036 * y + 0.3)
        for k, (x, y, t, s) in enumerate(((19.0, 17.0, 0, 1.0), (11.0, 20.0, 1, 1.0))):
            st.plant(f"vspruce{k}", S[t], x, y, s, k, 0.036 * y + 0.3)
        # far cold lamps, out of focus: three low path lights in the park and one street lamp behind the camera's right
        for k, (x, y, h) in enumerate(((22.5, 8.0, 2.75), (33.0, 9.5, 3.6))):
            zg = 0.36 + 0.035 * y
            g.tube(f"path_lamp{k}", (x, y, zg), (x, y, h - 0.10), 0.045, M["lamp_body"], verts=14)
            s = sk.sphere(f"path_globe{k}", 0.115, (x, y, h), M["path_globe"], segs=24)
            s.visible_shadow = False
            g.light(f"path_light{k}", "POINT", (x, y, h), 160.0, mt.GOLD, "far", size=0.11, falloff=4.0)
        st.street_lamp("vlamp", 9.5, -7.5, (-0.6, 1.0), 6.6, power=520.0)
        # ---------------- the candles
        for k, (x, y, up, jar, s, fill) in enumerate(CANDLES):
            candle(k, x, y, CT + 0.0008 if up else 0.0135, jar, s, fill)
        # ---------------- the flowers
        W_, K, G_, Y_, U = "petal", "petal_b", "petal_magenta", "petal_yellow", "petal_purple"
        B = [bouquet("bq0", 1, ("carnation",), 11, petals=(K, G_)), bouquet("bq1", 2, ("mum", "daisy"), 13, petals=(Y_, W_), ribbon=1),
             bouquet("bq2", 3, ("daisy",), 15, wrap=False, petals=(W_, W_)), bouquet("bq3", 4, ("carnation", "mum"), 12, petals=(G_, K)),
             bouquet("bq4", 5, ("mum",), 10, wrap=False, spread=0.36, petals=(U, U)), bouquet("bq5", 6, ("carnation", "daisy"), 13, petals=(W_, K), ribbon=1),
             bouquet("bq6", 7, ("mum",), 11, wrap=False, spread=0.38, petals=(K, K)), bouquet("bq7", 8, ("daisy", "mum"), 12, wrap=False, spread=0.40, petals=(Y_, Y_))]
        for k, (b, x, y, hd, pt, rl, s) in enumerate((
                (6, -0.70, -0.14, 205, 16, 20, 1.0), (0, -0.44, -0.26, 74, 50, 120, 1.0), (2, 0.02, -0.16, 196, 14, 60, 1.05), (3, 0.26, -0.27, 98, 52, 200, 1.0),
                (4, 0.84, -0.17, 190, 12, 30, 1.05), (5, 1.02, -0.27, 80, 50, 90, 1.0), (7, 1.72, -0.17, 200, 14, 150, 1.0), (0, 1.86, -0.27, 96, 50, 10, 1.0), (2, 2.62, -0.17, 192, 12, 70, 1.0),
                (3, 2.80, -0.27, 78, 50, 40, 1.0), (5, 3.75, -0.20, 200, 14, 70, 1.0), (4, 4.3, -0.20, 190, 14, 90, 1.0), (6, 0.80, 0.17, 172, 8, 40, 0.9))):
            lay(f"flowers{k}", B[b], x, y, 0.013 if y < 0 else CT + 0.001, hd, pt, rl, s)
        # fallen petals
        n = 90
        P = np.column_stack([rs.uniform(-1.2, 3.2, n), rs.uniform(-0.95, -0.25, n), np.full(n, 0.0155)])
        D = g._unit(np.column_stack([rs.normal(0, 1, n), rs.normal(0, 1, n), rs.uniform(0.0, 0.25, n)]))
        g.obj("fallen_petals", g.leaves_obj("fallen_petals", P, D, rs.uniform(0.012, 0.024, n), M["petal"], 8, droop=0.02))
