"""romania_table's small fir, on a stool in the corner by the window, decorated out of one family's box: old glass balls with the silver going,
sweets in twisted foil, a few crocheted stars, straw, one short string of small warm lights. Not a shop's tree: it leans, it has a gap, and
what the children could reach hangs low and close together.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
from romania_table_kit import M, fractal, smooth


# ---------------------------------------------------------------- materials
def needle():
    m, nt, b = k.new("fir needle")
    r, t = k.rand(nt), k.tone(nt)                                  # tone: 0 at the wood .. 1 at the needle's tip
    c = k.mix(nt, r, (0.0185, 0.0480, 0.0230), (0.0420, 0.0900, 0.0330))
    c = k.mix(nt, k.ramp(nt, t, 0.2, 1.0, 0.0, 0.45), c, (0.085, 0.150, 0.060))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.46, spec=0.45)
    return m


def old_glass(name, rgb, worn=0.35):
    """A thin glass ball silvered inside: bright, its colour lacquered on, rubbed off in places, the silver clouded."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n, f = k.nz(nt, o, 46.0, 5, 0.66), k.nz(nt, o, 180.0, 4, 0.66)
    c = k.mix(nt, k.ramp(nt, n, 0.56, 0.72, 0.0, worn), rgb, (0.540, 0.500, 0.420))
    c = k.mix(nt, k.ramp(nt, f, 0.62, 0.72, 0.0, 0.6 * worn), c, (0.075, 0.050, 0.035))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.35, 0.72, 0.10, 0.30), b.inputs["Roughness"])
    k.set_(b, metal=0.88, coat=0.6, coat_rough=0.04)
    return m


def foil(name, rgb):
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n = k.cells(nt, o, 260.0)
    k.put(nt, k.mix(nt, k.ramp(nt, n, 0.1, 0.6), rgb, tuple(q * 0.7 for q in rgb)), b.inputs["Base Color"])
    k.set_(b, metal=0.9, rough=0.24)
    k.bump(nt, b, n, 0.8, 0.0016)
    return m


def materials():
    from romania_table_ware import k_plain
    from romania_table_room import iron
    M.update({
        "needle": needle(), "fir wood": k_plain("fir bark", (0.095, 0.058, 0.034), 0.85, var=0.4, scale=90.0, bump=0.8, dist=0.002),
        "ball red": old_glass("old ball red", (0.420, 0.018, 0.022)), "ball gold": old_glass("old ball gold", (0.560, 0.330, 0.085)), "ball blue": old_glass("old ball blue", (0.030, 0.110, 0.290)),
        "ball silver": old_glass("old ball silver", (0.560, 0.545, 0.520), 0.5), "ball plum": old_glass("old ball plum", (0.170, 0.022, 0.110)),
        "foil red": foil("foil red", (0.480, 0.022, 0.030)), "foil gold": foil("foil gold", (0.640, 0.390, 0.095)), "foil green": foil("foil green", (0.030, 0.230, 0.085)), "foil silver": foil("foil silver", (0.600, 0.600, 0.610)),
        "thread": k_plain("crochet thread", (0.700, 0.660, 0.570), 0.9, scale=300.0), "straw": k_plain("straw", (0.520, 0.360, 0.130), 0.55, scale=120.0),
        "bulb": k.glow_mat("tiny bulb", (1.0, 0.60, 0.22), 34.0), "cord": k_plain("cord", (0.012, 0.030, 0.014), 0.6), "cap": iron("ball cap", (0.420, 0.330, 0.190), 0.35)})


# ---------------------------------------------------------------- twigs
def twig_geo(seed, L=0.15, fork=2):
    """A spray of fir: a stem with side shoots, needles set round it and combed forward, shorter toward the tip. Along +x, its flat side up."""
    rng = np.random.default_rng(seed)
    wood, tips = [], []
    V, F, T = [], [], []
    count = 0
    shoots = [(np.zeros(3), np.array((1.0, 0, 0)), L)]
    for i in range(fork):
        for s in (-1, 1):
            t = 0.22 + 0.55 * (i + 0.5 * rng.random()) / max(1, fork)
            a = s * rng.uniform(0.62, 0.86)
            shoots.append((np.array((L * t, 0, 0.0)), np.array((math.cos(a), math.sin(a), rng.normal(0, 0.05))), L * (0.62 - 0.45 * t) * rng.uniform(0.85, 1.15)))
    for p0, d, ln in shoots:
        n = 7
        q = np.linspace(0, 1, n)[:, None]
        sag = np.array((0, 0, -0.10 * ln))
        pts = p0 + d * ln * q + sag * q ** 2
        wood.append(k.sweep_geo(pts, k.ring(1.0, 5), scale=np.linspace(0.0017, 0.0007, n) * (ln / 0.15) ** 0.5))
        m = int(ln / 0.00135)
        t = (np.arange(m) + rng.random(m)) / m
        base = p0 + d * ln * t[:, None] + sag * t[:, None] ** 2
        side = np.cross(d, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        up = np.cross(side, d)
        a = rng.uniform(-0.55, np.pi + 0.55, m)                     # few needles grow straight down
        out = np.cos(a)[:, None] * side + np.sin(a)[:, None] * up * 0.75
        fwd = 0.55 + 0.55 * t
        v = out + fwd[:, None] * d + rng.normal(0, 0.10, (m, 3))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        nl = (0.0155 - 0.0055 * t) * rng.uniform(0.8, 1.15, m)
        w = np.cross(v, rng.normal(0, 1, (m, 3)))
        w /= np.linalg.norm(w, axis=1, keepdims=True)
        w *= 0.00062
        mid = base + v * (nl * 0.55)[:, None] + up * 0.0006
        end = base + v * nl[:, None]
        q = np.stack([base - w * 0.7, base + w * 0.7, mid + w, mid - w, end + w * 0.35, end - w * 0.35], 1).reshape(-1, 3)
        i = np.arange(m)[:, None] * 6 + count
        V.append(q)
        F.append(np.concatenate([i + (0, 1, 2, 3), i + (3, 2, 4, 5)]))
        T.append(np.tile((0.0, 0.0, 0.5, 0.5, 1.0, 1.0), m))
        count += len(q)
        tips.append(pts[-1])
    return np.concatenate(V), [np.concatenate(F).astype(np.int32)], np.concatenate(T), k.join(wood)


def fir(at, height=1.18, turn=0.0, lean=1.6, seed=3):
    """The tree, its foot at `at`. Returns the ends of its branches [(x, y, z, outward angle, level), ...] to hang things on."""
    rng = np.random.default_rng(seed)
    h = k.empty("fir", at, turn, tilt=(lean, -0.8))
    sprays = []
    for s in range(4):
        V, F, T, (wv, wf) = twig_geo(40 + s, 0.155, 3)
        me = k.mesh(f"spray_{s}", V, F, M["needle"], tone=T)
        wo = k.mesh(f"spray_wood_{s}", wv, wf, M["fir wood"])
        sprays.append((me.data, wo.data))
        for o in (me, wo):
            bpy.data.objects.remove(o)

    def spray(p, yaw, pitch, roll, size):
        i = int(rng.integers(4))
        for d in sprays[i]:
            o = k.link(bpy.data.objects.new("fir_spray", d), h)
            o.location, o.rotation_euler, o.scale = p, (roll, pitch, yaw), (size,) * 3
    trunk = np.array([(0.012 * math.sin(3.0 * t), 0.010 * math.sin(2.2 * t + 1), t * height) for t in np.linspace(-0.09, 1, 24)])
    k.sweep("fir_trunk", trunk, k.ring(1.0, 12), M["fir wood"], scale=np.linspace(0.0195, 0.0030, 24), parent=h)
    ends, boughs = [], []
    levels = 11
    for lv in range(levels):
        t = (lv + 0.35) / levels
        z = height * (0.10 + 0.86 * t)
        reach = (0.40 * (1 - t) ** 0.86 + 0.035) * (height / 1.18)
        n = int(round(8 - 3.5 * t))
        a0 = rng.uniform(0, 6.28)
        for i in range(n):
            a = a0 + 2 * math.pi * i / n + rng.normal(0, 0.16)
            L = reach * rng.uniform(0.78, 1.14)
            if lv == 4 and i == 1:                                   # the gap they turned to the wall, not quite far enough
                L *= 0.45
            rise = 0.10 + 0.55 * t
            d = np.array((math.cos(a), math.sin(a), 0))
            q = np.linspace(0, 1, 8)[:, None]
            zz = z + rng.normal(0, 0.014)
            pts = np.array((trunk[int(t * 21)][0], trunk[int(t * 21)][1], zz)) + d * L * q + np.array((0, 0, 1)) * (L * rise * q - L * 0.34 * q ** 2 + 0.05 * L * q ** 4)
            boughs.append(k.sweep_geo(pts, k.ring(1.0, 6), scale=np.linspace(0.0062 * (1 - 0.6 * t), 0.0018, 8)))
            tang = np.gradient(pts, axis=0)
            size = 0.92 * (0.72 + 0.30 * (1 - t))
            steps = max(2, int(L / 0.052))
            for j in range(steps):
                u = 0.20 + 0.80 * (j + rng.random() * 0.5) / steps
                f = u * 7
                i0 = min(6, int(f))
                p = pts[i0] * (1 - (f - i0)) + pts[i0 + 1] * (f - i0)
                v = tang[i0] / np.linalg.norm(tang[i0])
                pitch = -math.asin(np.clip(v[2], -1, 1))
                for s in (-1, 1):
                    spray(p, a + s * rng.uniform(0.55, 0.95), pitch * 0.5 + rng.normal(0.05, 0.10), s * 0.10 + rng.normal(0, 0.14), size * (1.0 - 0.42 * u) * rng.uniform(0.85, 1.1))
            v = tang[-1] / np.linalg.norm(tang[-1])
            spray(pts[-2], a + rng.normal(0, 0.1), -math.asin(np.clip(v[2], -1, 1)), rng.normal(0, 0.15), size * 0.80)
            ends.append((*pts[-1], a, lv))
            ends.append((*pts[5], a, lv + 0.5))
    for i in range(5):                                             # the leader and the shoots about it
        a = i * 1.26
        spray((0, 0, height * 0.93), a, -1.15, 0, 0.62)
    spray((0, 0, height * 0.965), 0, -math.pi / 2, 0, 0.72)
    k.mesh("fir_boughs", *k.join(boughs), M["fir wood"], parent=h)
    return h, ends


# ---------------------------------------------------------------- what hangs on it
def ball(h, p, r, m, drop=0.028):
    V, F = k.ball_geo(r, 40, 26)
    o = k.mesh("bauble", V, F, M[m], parent=h)
    c = (p[0], p[1], p[2] - drop - r)
    o.location = c
    cap = k.lathe("bauble_cap", [(0.0, r + 0.0040), (r * 0.17, r + 0.0040), (r * 0.19, r + 0.0030), (r * 0.20, r * 0.965)], M["cap"], 20, parent=h)
    cap.location = c
    k.tube("bauble_thread", [(p[0], p[1], p[2] + 0.002), (p[0] + 0.001, p[1], p[2] - drop * 0.5), (c[0], c[1], c[2] + r + 0.004)], 0.00045, M["thread"], 5, parent=h)
    return o


def sweet(h, p, m, rng, drop=0.020):
    """A sweet in a twist of foil with a paper frill each end, hung by its waist."""
    t = np.linspace(-1, 1, 30)
    r = np.where(np.abs(t) < 0.52, 0.0078 * (1 - (t / 0.60) ** 6 * 0.5), 0.0)
    r = np.where(np.abs(t) >= 0.52, 0.0024 + 0.0105 * smooth((np.abs(t) - 0.58) / 0.42), r)
    n = 28
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    fr = smooth((np.abs(t) - 0.56) / 0.3)[:, None]
    R = r[:, None] * (1 + 0.30 * fr * np.sin(9 * a)[None] + 0.03 * np.sin(5 * a + 3 * t[:, None]))
    V = np.stack([np.repeat((t * 0.030)[:, None], n, 1), R * np.cos(a)[None] * (1 - 0.55 * fr), R * np.sin(a)[None]], -1).reshape(-1, 3)
    o = k.mesh("foil_sweet", V, k.grid_faces(n, 30, wrap=True), M[m], parent=h)
    o.location = (p[0], p[1], p[2] - drop - 0.008)
    o.rotation_euler = (rng.normal(0, 0.3), rng.normal(0, 0.45), rng.uniform(0, 3.1))
    k.tube("sweet_thread", [(p[0], p[1], p[2] + 0.002), (p[0], p[1], p[2] - drop)], 0.00045, M["thread"], 5, parent=h)


def star(h, p, rng, r=0.034, m="thread", drop=0.018):
    """A crocheted star, starched; or one of straw tied in the middle."""
    parts = []
    if m == "straw":
        for i in range(4):
            a = math.pi * i / 4 + 0.1
            d = np.array((math.cos(a), 0, math.sin(a)))
            parts.append(k.sweep_geo([-d * r, d * 0, d * r], np.column_stack([k.ring(0.0021, 6)[:, 0], k.ring(0.0007, 6)[:, 1]])))
        parts.append(k.lathe_geo([(0.0, -0.0025), (0.0032, -0.0015), (0.0032, 0.0015), (0.0, 0.0025)], 12))
    else:
        for q, w in ((1.0, 6), (0.60, 6), (0.28, 6)):
            a = np.linspace(0, 2 * np.pi, 120, endpoint=False)
            rr = r * q * (0.80 + 0.20 * np.cos(w * a) + 0.05 * np.cos(3 * w * a))
            parts.append(k.sweep_geo(np.stack([rr * np.cos(a), 0 * a, rr * np.sin(a)], 1), k.ring(0.0009, 5), closed=True, up=(0, 1, 0)))
        for i in range(12):
            a = math.pi * i / 6
            d = np.array((math.cos(a), 0, math.sin(a)))
            parts.append(k.sweep_geo([d * 0.1 * r, d * 0.5 * r, d * r * (0.98 if i % 2 == 0 else 0.62)], k.ring(0.0008, 5), up=(0, 1, 0)))
    o = k.mesh("star", *k.join(parts), M[m], parent=h)
    o.location, o.rotation_euler = (p[0], p[1], p[2] - drop - r), (rng.normal(0, 0.12), rng.normal(0, 0.2), p[3] + math.pi / 2 + rng.normal(0, 0.4))
    k.tube("star_thread", [(p[0], p[1], p[2] + 0.002), (p[0], p[1], p[2] - drop)], 0.00045, M["thread"], 5, parent=h)


def dressed(at, height=1.18, turn=0.0, seed=3, lights=42):
    """The fir with everything on it."""
    h, ends = fir(at, height, turn, seed=seed)
    rng = np.random.default_rng(seed + 100)
    outer = [e for e in ends if e[4] == int(e[4])]
    rng.shuffle(outer)
    low = sorted(outer, key=lambda e: e[2] + rng.normal(0, 0.10))
    kinds = ["ball red", "ball gold", "ball silver", "ball red", "ball blue", "ball gold", "ball plum", "ball red", "ball silver", "ball gold"]
    for i, e in enumerate(low[::3]):
        ball(h, e, rng.uniform(0.0200, 0.0310) * (1.0 - 0.018 * e[4]), kinds[i % len(kinds)], rng.uniform(0.018, 0.034))
    for i, e in enumerate(low[1::3]):
        sweet(h, e, ("foil red", "foil gold", "foil silver", "foil green", "foil gold")[i % 5], rng)
    for i, e in enumerate(low[2::3]):
        if i % 2 == 0:
            star(h, e, rng, m="thread" if i % 4 else "straw")
    # the lights: one cord wound up the tree, a bulb every few centimetres, half of them lost among the needles
    n = 420
    t = np.linspace(0, 1, n)
    a = 2 * math.pi * 4.6 * t + 0.7
    rad = (0.40 * (1 - t) ** 0.9 + 0.03) * (height / 1.18) * (0.70 + 0.10 * np.sin(9 * a / 2))
    z = height * (0.16 + 0.76 * t) + 0.020 * np.sin(5.3 * a)
    P = np.stack([rad * np.cos(a), rad * np.sin(a), z], 1)
    k.tube("fir_cord", P, 0.0011, M["cord"], 5, parent=h)
    V, F = k.lathe_geo([(0.0, -0.0048), (0.0018, -0.0036), (0.0026, 0.0), (0.0018, 0.0042), (0.0, 0.0070)], 10)
    parts, cups = [], []
    for i in range(lights):
        p = P[int((i + 0.5) / lights * (n - 1))]
        rot = tuple(rng.normal(0, 0.7, 3))
        out = np.array((math.cos(math.atan2(p[1], p[0])), math.sin(math.atan2(p[1], p[0])), 0.3)) * 0.008
        parts.append((k.place(V, p + out, rot), F))
        cups.append(k.sweep_geo([p, p + out * 0.6], k.ring(0.0022, 6)))
    k.mesh("fir_bulbs", *k.join(parts), M["bulb"], parent=h)
    k.mesh("fir_sockets", *k.join(cups), M["cord"], parent=h)
    return h
