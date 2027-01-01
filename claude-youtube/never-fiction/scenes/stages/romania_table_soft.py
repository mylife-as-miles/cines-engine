"""romania_table's cloth things and small furniture: napkins, the cloth over the warm bowl, the cream cushion, a shawl left on a chair, an apron, the rolled towel that stops
the draught, the Christmas cactus on the sill, the lamp and its low cupboard. Whatever hangs was hung by the cloth solver.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_shape as sh
import romania_table_ware as ware
from romania_table_kit import M, GOLD, fractal, smooth


CUSHION, COVER = 0.345, 0.385                                     # the sides of her cushion and of the cloth over the bowl


# ---------------------------------------------------------------- materials
def homespun(name, size=None, band="line", at=0.030, deep=11 * sh.BAND_DEPTH / 45, repeat=sh.BAND_REPEAT * sh.BAND_REPEATS, white=((0.770, 0.735, 0.655), (0.700, 0.660, 0.575)), coarse=1.0, sheen=0.12, hem=True):
    """The same homespun as the cloth, in its own flat metres. `size` (w, h): a woven band runs round all four sides `at` from the edge, its
    corners mitred; without a size one band runs along x at v = `at`; `band` None: plain."""
    m, nt, b = k.new(name)
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    t = sh.LINEN_TILE * coarse
    lin, _ = k.image(nt, "linen", k.moved(nt, uv, scale=(1 / t, 1 / t, 1), loc=(0.2, 0.7, 0)), data=True)
    tone, lh, _ = k.xyz(nt, lin)
    c = k.shade(nt, k.mix(nt, k.ramp(nt, k.nz(nt, uv, 6.0, 3), 0.35, 0.7), *white), k.ramp(nt, tone, 0.55, 1.0, 0.74, 1.06))
    h = k.mul(nt, lh, 0.55)
    if size:
        W, H = size
        du, dv = k.math_(nt, "MINIMUM", u, k.sub(nt, W, u)), k.math_(nt, "MINIMUM", v, k.sub(nt, H, v))
        e = k.math_(nt, "MINIMUM", du, dv)
        short = k.math_(nt, "LESS_THAN", du, dv)
        along = k.add(nt, k.mul(nt, short, k.sub(nt, v, H / 2)), k.mul(nt, k.sub(nt, 1.0, short), k.sub(nt, u, W / 2)))
    else:
        e, along = v, u
    if band:
        y = k.math_(nt, "DIVIDE", k.sub(nt, e, at), deep)
        p = k.vec(nt, k.math_(nt, "DIVIDE", along, repeat), y)
        col, al = k.image(nt, band, p)
        hb, _ = k.image(nt, band + "_h", p, data=True)
        al = k.mul(nt, al, k.mul(nt, k.math_(nt, "GREATER_THAN", y, 0.0), k.math_(nt, "LESS_THAN", y, 1.0)))
        c = k.mix(nt, al, c, col)
        h = k.add(nt, k.mul(nt, h, k.sub(nt, 1.0, al)), k.mul(nt, k.mul(nt, hb, al), 1.25))
    if size and hem:
        c = k.mix(nt, k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, e, 0.0090)), 0.0010, 0.0004), 0.35), c, (0.30, 0.26, 0.20))
        h = k.add(nt, h, k.mul(nt, k.ramp(nt, e, 0.0098, 0.0090), 1.2))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.86, spec=0.22, sheen=sheen, sheen_rough=0.45)
    k.bump(nt, b, h, 0.7, 0.00060 * coarse)
    return m


def knit(name, rgb, rgb2, pitch=0.0052):
    """Plain knitting: columns of little Vs, fuzz over them. Flat metres; the columns run along v."""
    m, nt, b = k.new(name)
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    wob = k.mul(nt, k.sub(nt, k.nz(nt, uv, 60.0, 2), 0.5), 0.0016)
    a = k.math_(nt, "FRACT", k.math_(nt, "DIVIDE", k.add(nt, u, wob), pitch))
    d = k.math_(nt, "ABSOLUTE", k.sub(nt, a, 0.5))                 # 0 in the middle of a column .. 0.5 between two
    vv = k.math_(nt, "FRACT", k.add(nt, k.math_(nt, "DIVIDE", v, pitch * 0.78), k.mul(nt, d, 1.5)))
    strand = k.mul(nt, k.math_(nt, "SINE", k.mul(nt, vv, math.pi)), k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, d, 0.25)), 0.25, 0.02, 0.0, 1.0))
    fuzz = k.nz(nt, uv, 900.0, 3, 0.7)
    slow = k.nz(nt, uv, 9.0, 3)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), rgb, rgb2)
    c = k.shade(nt, c, k.add(nt, k.ramp(nt, strand, 0.0, 0.8, 0.28, 1.05), k.mul(nt, k.sub(nt, fuzz, 0.5), 0.5)))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.95, spec=0.10, sheen=0.55, sheen_rough=0.45)
    k.bump(nt, b, k.add(nt, strand, k.mul(nt, fuzz, 0.25)), 0.9, 0.0022)
    return m


def wool(name, rgb, scale=1.0):
    """A felted wool: fine fibres, a soft edge of light round it."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    f, s = k.nz(nt, o, 700.0 * scale, 4, 0.75), k.nz(nt, o, 24.0 * scale, 3)
    c = k.shade(nt, k.mix(nt, k.ramp(nt, s, 0.3, 0.7), tuple(q * 0.80 for q in rgb), tuple(q * 1.15 for q in rgb)), k.ramp(nt, f, 0.3, 0.7, 0.70, 1.22))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.95, spec=0.12, sheen=0.5, sheen_rough=0.4)
    b.inputs["Sheen Tint"].default_value = (*[min(1, 0.35 + q) for q in rgb], 1)
    k.bump(nt, b, k.add(nt, f, s), 0.45, 0.0009)
    return m


def shade_mat():
    """The lamp's shade: waxed linen, the bulb's light coming through it."""
    m = bpy.data.materials.new("lamp shade")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = k.obj(nt)
    n = k.nz(nt, o, 260.0, 3, 0.6, stretch=(1, 1, 0.12))
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.560, 0.430, 0.270), (0.700, 0.570, 0.390))
    d, t, s = (k.node(nt, q) for q in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader"))
    k.put(nt, c, d.inputs[0])
    k.put(nt, c, t.inputs[0])
    s.inputs[0].default_value = 0.60
    nt.links.new(d.outputs[0], s.inputs[1])
    nt.links.new(t.outputs[0], s.inputs[2])
    nt.links.new(s.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def leaf(name, rgb, rgb2, rough=0.4):
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n = k.nz(nt, o, 60.0, 3)
    k.put(nt, k.mix(nt, k.ramp(nt, n, 0.3, 0.7), rgb, rgb2), b.inputs["Base Color"])
    k.set_(b, rough=rough, spec=0.45, sss=0.3, sss_scale=0.004)
    return m


def materials():
    import romania_table_room as room
    k.textures(["linen", "line", "border"])
    M.update({
        "napkin": homespun("napkin"), "napkin plain": homespun("napkin plain", band=None), "cover": homespun("cover", (COVER, COVER), at=0.026),
        "cream wool": homespun("cream wool", (CUSHION, CUSHION), "border", 0.017, 0.0345, 6 * 0.0432, ((0.760, 0.675, 0.520), (0.690, 0.595, 0.440)), 1.9, 0.35, hem=False), "shawl": knit("shawl", (0.330, 0.245, 0.150), (0.430, 0.330, 0.215)), 
        "apron": room.cloth("apron", (0.165, 0.215, 0.270), (0.560, 0.540, 0.480), ((0.020, 0.024), (0.030, 0.034)), pitch=0.0014, sheen=0.1),
        "sill towel": room.cloth("sill towel", (0.420, 0.320, 0.200), (0.240, 0.060, 0.040), ((0.10, 0.14),), pitch=0.0030, bump=0.8), "shade": shade_mat(), "piping": wool("piping", (0.690, 0.590, 0.430)),
        "cactus": leaf("christmas cactus", (0.030, 0.085, 0.022), (0.060, 0.130, 0.035)), "bloom": leaf("cactus flower", (0.620, 0.045, 0.110), (0.720, 0.130, 0.190), 0.5),
        "pot": room.iron("plant pot", (0.330, 0.130, 0.065), 0.8), "soil": ware.k_plain("soil", (0.022, 0.015, 0.010), 0.95, scale=120.0, bump=0.9, dist=0.004),
        "cupboard": room.paint("cupboard paint", (0.088, 0.150, 0.155), (0.24, 0.15, 0.085), 0.36, 0.25), "enamel": room.glaze("enamel", (0.620, 0.600, 0.520), (0.520, 0.500, 0.420), 0.16),
        "lamp base": room.glaze("lamp base", (0.060, 0.150, 0.130), (0.020, 0.062, 0.056), 0.12), "lamp bulb": k.glow_mat("lamp bulb", GOLD, 30.0)})
    M["pot"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.0


# ---------------------------------------------------------------- napkins
def folded_napkin(name, loc, turn, w=0.150, d=0.098, parent=None, lift=0.0, m="napkin"):
    """Folded in four and laid down with care: a sheet carried back and forth over itself, its folds round, the top layer with a little air
    under it. The band lies along the front edge."""
    t, gap = 0.00085, 0.0010
    nx = 44
    path, flat = [], []                                            # (y, z) along the fold, and how far along the cloth
    z, s = 0.0005, 0.0
    layers = 4
    for i in range(layers):
        ys = np.linspace(-d / 2, d / 2, 26) if i % 2 == 0 else np.linspace(d / 2, -d / 2, 26)
        ins = 0.0006 * i
        for y in ys:
            path.append((y * (1 - ins / d), z + (0.0016 * i / 3) * (1 - (2 * y / d) ** 2)))
        if i < layers - 1:
            e = ys[-1] * (1 - ins / d)
            sg = 1 if i % 2 == 0 else -1
            for a in np.linspace(-90, 90, 9)[1:-1]:
                path.append((e + sg * (gap + t) * 0.62 * math.cos(math.radians(a)), z + (gap + t) / 2 * (1 + math.sin(math.radians(a)))))
        z += gap + t
    P = np.array(path)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    x = np.linspace(-w / 2, w / 2, nx)
    X, S = np.meshgrid(x, s)
    Y, Z = np.repeat(P[:, :1], nx, 1), np.repeat(P[:, 1:], nx, 1)
    top = Z / Z.max()
    Z = Z + 0.0016 * top * fractal(X / 0.05, Y / 0.04, 501, 2) + 0.0014 * top ** 2 * (np.abs(X) * 2 / w) ** 3
    Y = Y + 0.0009 * np.sin(X * 40 + Z * 900)
    V = np.stack([X * (1 + 0.006 * np.sin(S * 50)), Y, Z], -1).reshape(-1, 3)
    vv = s[-1] - S                                                 # the free edge with the band ends up on top, at the front
    ob = k.mesh(name, V, k.grid_faces(nx, len(s)), M[m], uv=np.stack([X + 0.3, vv], -1).reshape(-1, 2), parent=parent)
    k.solid(ob, t, 0.0)
    k.subdiv(ob)
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(turn))
    ob.location[2] += lift
    return ob


def dropped_napkin(name, loc, turn, seed=1, size=0.36, tight=0.52, z_table=0.0):
    """Used and put down by somebody getting up: gathered in a hand, let go, settled by the solver on the table."""
    V, F, uv, nu, nv = k.sheet(size, size, 0.0085)
    rng = np.random.default_rng(seed)
    q = V.copy()
    r = np.hypot(q[:, 0], q[:, 1]) / (size / 2)
    a = np.arctan2(q[:, 1], q[:, 0])
    ph = rng.uniform(0, 6.28, 3)
    fold = np.sin(7 * a + ph[0] + 1.5 * r) * 0.5 + np.sin(4 * a + ph[1]) * 0.5
    k_ = tight + 0.18 * np.sin(2 * a + ph[2])
    q[:, 0] *= k_
    q[:, 1] *= k_ * 0.9
    q[:, 2] = 0.050 + 0.030 * fold * np.minimum(1, r * 1.5) + 0.020 * (1 - r) + 0.008 * fractal(V[:, 0] / 0.05, V[:, 1] / 0.05, 510 + seed, 2)
    P = k.drape(f"napkin_{name}", q, F, [(*k.block_geo((1.0, 1.0, 0.05), (0, 0, -0.025)), 0.002, 30.0)], frames=55, rest=V,
                cloth=dict(mass=0.18, tension_stiffness=14.0, compression_stiffness=14.0, shear_stiffness=5.0, bending_stiffness=0.65, air_damping=2.5, quality=9),
                collide=dict(distance_min=0.002, use_self_collision=True, self_distance_min=0.0025, collision_quality=4))
    ob = k.mesh(name, P - (0, 0, 0.0012), F, M["napkin"], uv=uv)
    k.solid(ob, 0.0008, 0.0)
    k.subdiv(ob)
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(turn))
    return ob


# ---------------------------------------------------------------- on the chairs
def cushion(parent, seat_h=0.455, h=0.085):
    """Her cushion, undyed cream wool with a narrow woven border: stood up on the seat against the back, where the whole room sees it. Nobody
    has leaned on it today."""
    size, n = CUSHION, 90
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))    # v = -1 is the upper edge when it stands
    dome = np.clip(1 - np.abs(u) ** 2.9, 0, 1) ** 0.62 * np.clip(1 - np.abs(v) ** 2.9, 0, 1) ** 0.62
    full = h * (1.0 + 0.16 * v)                                    # the feathers have sunk a little
    pull = 1 + 0.035 * (np.abs(u) * np.abs(v)) ** 3 - 0.040 * ((1 - v * v) * np.abs(u) ** 4 + (1 - u * u) * np.abs(v) ** 4)
    x, y = u * pull * size / 2, v * pull * size / 2 + 0.010 * (1 - u * u) * smooth(-v)
    r = np.hypot(np.abs(u) - 1, np.abs(v) - 1)
    a = np.arctan2(1 - np.abs(v), 1 - np.abs(u))
    wr = 0.0060 * np.sin(a * 11 + 2.0 * np.sign(u) + np.sign(v)) * np.exp(-r / 0.42) * smooth(r / 0.10) + 0.0050 * fractal(u * 1.7, v * 1.7, 521, 3) * dome
    wr = wr - 0.0055 * np.exp(-((u - 0.25 * v - 0.1) / 0.10) ** 2) * np.exp(-((v + 0.35) / 0.5) ** 2) * dome      # one soft crease from the top
    V = np.concatenate([np.stack([x, y, full * 0.58 * dome + wr], -1).reshape(-1, 3), np.stack([x, y, -full * 0.34 * dome], -1).reshape(-1, 3)])
    f = k.grid_faces(n, n)
    uv = np.tile(np.stack([(u + 1) * size / 2, (v + 1) * size / 2], -1).reshape(-1, 2), (2, 1))
    at = k.empty("cushion_at", (0.006, -0.158, seat_h + 0.018 + 0.165), 0.0, parent=parent)
    at.rotation_euler = (math.radians(-73), 0, math.radians(1.5))
    k.mesh("cushion", V, [np.concatenate([f, f[:, ::-1] + n * n])], M["cream wool"], uv=uv, parent=at)
    e = np.concatenate([np.arange(n), np.arange(2, n + 1) * n - 1, np.arange(n * n - 2, (n - 1) * n - 1, -1), np.arange((n - 2) * n, 0, -n)])
    k.sweep("cushion_piping", V[e], k.ring(0.0036, 8), M["piping"], closed=True, parent=at)


def covered(name, x, y, z, r=0.140, h=0.072, heap=0.036, turn=32.0, lumps=7):
    """A cloth laid over a full bowl to keep it warm for somebody who is late: it follows the heap, goes over the rim and falls in folds."""
    V, F, uv, nu, nv = k.sheet(COVER, COVER, 0.0082, (0.006, -0.004, h + heap + 0.030), shake=0.004, seed=31)
    a = math.radians(turn)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    V[:, :2] = V[:, :2] @ R.T
    prof = k.curve([(r * 0.46, 0.0), (r * 0.66, h * 0.26), (r * 0.87, h * 0.62), (r, h - 0.003), (r * 0.985, h + 0.001), (r * 0.90, h + heap * 0.20), (r * 0.66, h + heap * 0.66), (r * 0.34, h + heap * 0.95), (0.0, h + heap)], 5)
    S, G = k.lathe_geo([(max(0.0, q[0]), q[1]) for q in prof], 72)
    top = smooth((S[:, 2] - h) / (0.5 * heap))
    S[:, 2] += top * 0.011 * fractal(S[:, 0] / 0.040, S[:, 1] / 0.040, 540 + lumps, 2)
    P = k.drape("cover_" + name, V, F, [(S, G, 0.0022, 20.0), (*k.block_geo((1.2, 1.2, 0.05), (0, 0, -0.025)), 0.0022, 25.0)], frames=70,
                cloth=dict(mass=0.22, tension_stiffness=16.0, compression_stiffness=16.0, shear_stiffness=5.0, bending_stiffness=0.55, air_damping=2.0, quality=9),
                collide=dict(distance_min=0.0022, use_self_collision=True, self_distance_min=0.0028, collision_quality=4))
    ob = k.mesh(name, P - (0, 0, 0.0012), F, M["cover"], uv=uv)
    k.solid(ob, 0.0009, 0.0)
    k.subdiv(ob)
    ob.location = (x, y, z)
    return ob


def over_chair(name, at, turn, w, h, m, slip=0.0, front=0.5, seed=1, high=1.03, seat_h=0.455, step=0.013, skew=0.0, t=0.0022, mass=0.35, bend=0.5, frames=75):
    """A cloth thrown over a chair's back: `front` of its length hangs on the sitter's side. `at`, `turn`: the chair's."""
    V, F, uv, nu, nv = k.sheet(w, h, step, seed=seed)
    row = int(round(front * (nv - 1)))                             # the row of threads that lies on the top rail
    s = uv[:, 1] - uv[row * nu, 1]                                 # 0 on the top rail, below 0 in front (toward +y of the chair)
    x = V[:, 0] * 0.90 + slip + skew * s
    rail = lambda q: (-0.296 - 0.028 * (1 - np.clip(q / 0.196, -1, 1) ** 2), high - 0.006 + 0.016 * np.exp(-((np.abs(q) - 0.184) / 0.022) ** 2))
    ry, _ = rail(x)
    flare = 0.020 + 0.26 * np.abs(s)
    y = ry + np.where(s < 0, flare, -flare) * (np.abs(s) > 1e-9)
    z = high + 0.020 - np.abs(s) * 0.955 + 0.004 * np.sin(x * 60 + seed)
    y = y + 0.006 * fractal(x / 0.08, s / 0.3, 530 + seed, 2)
    c = k.place(np.stack([x, y, z], 1), (*at, 0), (0, 0, math.radians(turn)))
    bV, bF = ware.chair_back_geo(at, turn, high - 0.006, seat_h)
    # three rows are held on the rail (a narrow edge would cut through a cloth that hangs on it); all the rest finds its own way
    pins = np.nonzero((np.abs(s) < 1.5 * step) & (np.abs(x) < 0.204))[0]
    px = x[pins]
    py, pz = rail(px)
    g = np.sign(np.round(s[pins] / step))
    to = np.stack([px + 0.0015 * np.sin(px * 90 + seed), py - g * 0.0125, pz + 0.0035 - 0.0050 * np.abs(g) + 0.0012 * np.sin(px * 70 + 2 * seed)], 1)
    P = k.drape("over_" + name, c, F, [(bV, bF, 0.003, 4.0)], frames=frames, pins=pins, pin_to=k.place(to, (*at, 0), (0, 0, math.radians(turn))), rest=V,
                cloth=dict(mass=mass, tension_stiffness=18.0, compression_stiffness=18.0, shear_stiffness=6.0, bending_stiffness=bend, air_damping=2.5, quality=9),
                collide=dict(distance_min=0.003, use_self_collision=True, self_distance_min=0.004, collision_quality=4))
    ob = k.mesh(name, P, F, M[m], uv=uv)
    k.solid(ob, t, 0.0)
    k.subdiv(ob)
    return ob, P, nu, nv


def fringe(P, nu, nv, m, every=2, length=0.055, seed=5, ends=(0, 1)):
    """Knotted threads along the two short ends of a shawl."""
    rng = np.random.default_rng(seed)
    G = P.reshape(nv, nu, 3)
    parts = []
    for e in ends:
        row, inner = (G[0], G[3]) if e == 0 else (G[-1], G[-4])
        for i in range(0, nu, every):
            d = row[i] - inner[i]
            d = d / (np.linalg.norm(d) + 1e-9)
            for _ in range(3):
                L = length * rng.uniform(0.85, 1.12)
                p0 = row[i] + rng.normal(0, 0.0012, 3)
                j = rng.normal(0, 0.006, 3)
                p = np.array([p0, p0 + d * L * 0.30 + (0, 0, -0.002), p0 + d * L * 0.45 + np.array((0, 0, -0.35)) * L + j * 0.5, p0 + d * L * 0.25 + np.array((0, 0, -0.95)) * L + j])
                parts.append(k.sweep_geo(k.curve(p, 3), k.ring(0.0010, 5)))
    k.mesh("shawl_fringe", *k.join(parts), M[m])


# ---------------------------------------------------------------- the sill
def draught_roll(y, z, x0=-1.30, x1=-0.22):
    """A rolled-up towel along the foot of the window: old houses leak."""
    n, s = 70, 44
    t = np.linspace(0, 1, n)
    a = np.linspace(0, 2 * np.pi, s, endpoint=False)
    V, uv = [], []
    for i, q in enumerate(t):
        r = 0.027 * (1 + 0.07 * math.sin(9 * q + 1)) * (1 - 0.10 * (abs(2 * q - 1) > 0.97))
        spiral = 1 + 0.07 * smooth((a - 0.6) / 0.3) * np.exp(-(a - 0.6).clip(0) / 1.6)
        rr = r * spiral + 0.0011 * fractal(q * 40 + np.cos(a), np.sin(a) * 1.5 + q * 10, 540, 3)
        cx = x0 + (x1 - x0) * q
        V.append(np.stack([np.full(s, cx) + 0.004 * np.cos(a * 2), y + 0.007 * math.sin(4 * q) + rr * np.cos(a), np.maximum(z + 0.0235 + rr * np.sin(a) * 0.92, z)], 1))
        uv.append(np.stack([a * 0.027, np.full(s, q * (x1 - x0))], 1))
    V, uv = np.concatenate(V), np.concatenate(uv)
    F = [k.grid_faces(s, n, wrap=True), np.arange(s)[::-1][None].astype(np.int32), (np.arange(s) + (n - 1) * s)[None].astype(np.int32)]
    k.mesh("draught_roll", V, F, M["sill towel"], uv=uv)


def cactus(x, y, z, seed=4):
    """A Christmas cactus in a clay pot with its saucer, in flower as it should be."""
    P = k.curve([(0.0, 0.006), (0.040, 0.004), (0.043, 0.006), (0.052, 0.072), (0.0565, 0.073), (0.058, 0.090), (0.053, 0.091), (0.050, 0.080), (0.0, 0.078)], 5)
    o = k.lathe("pot", [(max(0.0, q[0]), q[1]) for q in P], M["pot"], 56)
    o.location = (x, y, z + 0.004)
    o = k.lathe("pot_soil", [(0.0, 0.0805), (0.030, 0.0815), (0.0505, 0.079)], M["soil"], 40)
    o.location = (x, y, z + 0.004)
    o = k.lathe("pot_saucer", [(0.0, 0.0), (0.056, 0.0), (0.064, 0.010), (0.061, 0.011), (0.054, 0.004), (0.0, 0.004)], M["pot"], 56)
    o.location = (x, y, z)
    rng = np.random.default_rng(seed)
    # one joint: flat, widest past the middle, two soft teeth each side
    nj, nk = 14, 9
    t = np.linspace(0, 1, nj)
    half = 0.0105 * np.sin(np.pi * np.clip(0.06 + 0.84 * t, 0, 1)) ** 0.7 * (1 + 0.16 * np.sin(t * 19))
    c = np.linspace(-1, 1, nk)
    J = np.stack([np.repeat(c[None], nj, 0) * half[:, None], 0.0011 * (1 - c ** 2)[None] * np.ones((nj, 1)) + 0.0010 * np.exp(-(c / 0.15) ** 2)[None], np.repeat(t[:, None], nk, 1) * 0.036], -1)
    JF = k.grid_faces(nk, nj)
    green, red = [], []
    for s in range(34):
        a = rng.uniform(0, 6.28)
        r0 = 0.030 * math.sqrt(rng.random())
        p = np.array((x + r0 * math.cos(a), y + r0 * math.sin(a), z + 0.083))
        el, tw = rng.uniform(1.0, 1.5), rng.uniform(-0.6, 0.6)
        n = int(rng.integers(4, 8))
        for j in range(n):
            d = np.array((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            side = np.array((-math.sin(a), math.cos(a), 0))
            side = side * math.cos(tw) + np.cross(d, side) * math.sin(tw)
            nrm = np.cross(side, d)
            sc = rng.uniform(0.85, 1.1)
            Q = p + sc * (J[..., :1] * side + J[..., 1:2] * nrm + J[..., 2:] * d)
            green.append((Q.reshape(-1, 3), [JF]))
            p = p + d * 0.034 * sc
            el -= rng.uniform(0.22, 0.48)
            tw += rng.normal(0, 0.25)
        if s % 3 != 2:                                             # a flower at the end: a hanging tube of petals turned back in two tiers
            d = np.array((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            sd = np.array((-math.sin(a), math.cos(a), 0))
            nr = np.cross(sd, d)
            open_ = rng.uniform(0.35, 1.0)
            for tier, m_ in ((0.006, 6), (0.019, 7)):
                for i in range(m_):
                    b = 2 * math.pi * i / m_ + rng.normal(0, 0.1)
                    o_ = sd * math.cos(b) + nr * math.sin(b)
                    w_ = np.cross(d, o_)
                    u = np.linspace(0, 1, 6)[:, None]
                    mid = p + d * (tier + 0.011 * u - 0.006 * open_ * u ** 2) + o_ * (0.0020 + 0.0100 * open_ * u ** 1.6)
                    wd = 0.0026 * np.sin(np.pi * (0.15 + 0.80 * u)) + 0.0002
                    V = np.stack([mid - w_ * wd, mid + o_ * 0.0006, mid + w_ * wd], 1).reshape(-1, 3)
                    red.append((V, [k.grid_faces(3, 6)]))
            red.append(k.sweep_geo([p, p + d * 0.022], k.ring(0.0022, 8)))
    k.solid(k.mesh("cactus", *k.join(green), M["cactus"]), 0.0012, 0.0)
    k.mesh("cactus_flowers", *k.join(red), M["bloom"])


# ---------------------------------------------------------------- the near wall: a low cupboard and the lamp
def cupboard(x0=-1.92, x1=-0.62, y0=-2.285, y1=-1.86, h=0.86):
    """An old painted kitchen cupboard, two doors, two drawers."""
    w = x1 - x0
    k.span("cupboard", (x0, x1), (y0, y1), (0.07, h - 0.030), M["cupboard"], 0.004)
    k.span("cupboard_top", (x0 - 0.020, x1 + 0.020), (y0, y1 + 0.022), (h - 0.030, h), M["wood lie"], 0.006)
    k.span("cupboard_foot", (x0 + 0.02, x1 - 0.02), (y0, y1 - 0.03), (0.0, 0.07), M["cupboard"], 0.002)
    for i in range(2):
        a, b = x0 + 0.030 + i * (w - 0.045) / 2, x0 + 0.015 + (i + 1) * (w - 0.045) / 2
        k.span("cupboard_drawer", (a, b), (y1 - 0.002, y1 + 0.014), (h - 0.185, h - 0.055), M["cupboard"], 0.004)
        k.span("cupboard_door", (a, b), (y1 - 0.002, y1 + 0.014), (0.090, h - 0.200), M["cupboard"], 0.004)
        k.span("cupboard_panel", (a + 0.065, b - 0.065), (y1 + 0.014, y1 + 0.020), (0.155, h - 0.265), M["cupboard"], 0.005)
        for q, z in (((a + b) / 2, h - 0.120), (b - 0.028 if i == 0 else a + 0.028, h - 0.330)):
            o = k.mesh("cupboard_knob", *k.lathe_geo([(0.0, 0.0), (0.006, 0.0), (0.006, 0.010), (0.0125, 0.016), (0.0125, 0.022), (0.0, 0.027)], 20), M["brass"])
            o.location, o.rotation_euler = (q, y1 + 0.013, z), (-math.pi / 2, 0, 0)
    return h


def lamp(x, y, z, watts=14.0):
    """A small table lamp: green glazed foot, linen shade, one warm bulb."""
    P = k.curve([(0.0, 0.0), (0.052, 0.0), (0.056, 0.006), (0.050, 0.016), (0.030, 0.030), (0.046, 0.065), (0.058, 0.100), (0.046, 0.140), (0.020, 0.165), (0.013, 0.180), (0.014, 0.200), (0.0, 0.200)], 7)
    o = k.lathe("lamp_base", [(max(0.0, q[0]), q[1]) for q in P], M["lamp base"], 64)
    o.location = (x, y, z)
    k.tube("lamp_stem", [(x, y, z + 0.195), (x, y, z + 0.255)], 0.006, M["brass"], 12)
    n = 90
    V, F = k.lathe_geo([(0.128, 0.215), (0.115, 0.265), (0.100, 0.325), (0.086, 0.385)], n, jitter=lambda a, h: 1 + 0.010 * np.sin(30 * a))
    s = k.mesh("lamp_shade", V, F, M["shade"])
    s.location = (x, y, z)
    k.solid(s, 0.0012, 0.0)
    for r, h in ((0.1285, 0.215), (0.0865, 0.385)):
        a = np.linspace(0, 2 * np.pi, 60, endpoint=False)
        k.tube("lamp_rim", np.stack([x + r * np.cos(a), y + r * np.sin(a), np.full(60, z + h)], 1), 0.0026, M["thread"] if "thread" in M else M["brass"], 8, closed=True)
    b = k.mesh("lamp_bulb", *k.ball_geo(0.026, 24, 16), M["lamp bulb"])
    b.location = (x, y, z + 0.290)
    b.visible_shadow = False
    return k.light("lamp_light", "POINT", (x, y, z + 0.290), GOLD, watts, shadow_soft_size=0.026)


def stool(x, y, h=0.40, r=0.155):
    """The stool the fir stands on, a cloth tacked round its bucket."""
    k.mesh("stool_top", *k.lathe_geo([(0.0, h - 0.028), (r, h - 0.028), (r + 0.004, h - 0.022), (r + 0.004, h - 0.006), (r - 0.002, h), (0.0, h)], 64), M["wood lie"]).location = (x, y, 0)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        k.tube("stool_leg", [(x + 0.100 * math.cos(a), y + 0.100 * math.sin(a), h - 0.02), (x + 0.155 * math.cos(a), y + 0.155 * math.sin(a), 0.0)], [0.017, 0.013], M["wood up"], 14)
    for i in range(4):
        a, b = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2
        z = 0.15
        q = 0.155 - 0.055 * z / h
        k.tube("stool_rung", [(x + q * math.cos(a), y + q * math.sin(a), z), (x + q * math.cos(b), y + q * math.sin(b), z)], 0.0085, M["wood lie"], 10)


def bucket(x, y, z, h=0.17, r=0.105):
    """An enamel bucket with sand for the fir."""
    P = k.curve([(0.0, 0.010), (r * 0.80, 0.008), (r * 0.985, h - 0.006), (r * 1.01, h + 0.002), (r * 1.035, h), (r * 1.03, h - 0.007), (r * 1.00, h - 0.012), (r * 0.83, 0.004), (r * 0.80, 0.0), (0.0, 0.002)], 5)
    o = k.lathe("bucket", [(max(0.0, q[0]), q[1]) for q in P], M["enamel"], 72)
    o.location = (x, y, z)
    o = k.lathe("bucket_sand", [(0.0, h * 0.80), (r * 0.5, h * 0.79), (r * 0.955, h * 0.77)], M["soil"], 40)
    o.location = (x, y, z)
