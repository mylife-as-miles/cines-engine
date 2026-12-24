"""Shapes of the game table: ten heavy stone figures and the round slab with the light in it.

Everything is computed here with numpy, nothing is imported. Lengths in metres; the slab's top is z = 0.

    figure(name, at, seed, material)   a carved pawn (a ball on a tapering body on a foot), hewn, chipped, cracked, worn by fingers
    block(i, ...), disc(...)           ten stones in a ring, one for each figure, and the round one in the middle; the gap between them
    curtain(...)                       the light that stands over the gap, thin shells that only the camera sees
    tube(...), box(...), ring_strip()  a thread along a path, the air, the light in the gap
"""
import math

import bpy
import numpy as np

H = 0.40                       # a figure's height
RING_R = 0.72                  # where they stand
R_DISC, R_IN, R_OUT = 0.470, 0.492, 0.985   # the disc in the middle, the ring of blocks round it
SLAB_T = 0.125
N = 10

# half of the figure's outline, in heights: a foot, a long body that tapers, a small collar; the head is a ball. A small head on a
# long body stands like something big; a big one like a toy
OUTLINE = [(0.000, 0.000), (0.204, 0.000), (0.217, 0.010), (0.219, 0.044), (0.210, 0.057), (0.189, 0.063), (0.181, 0.086),
           (0.157, 0.175), (0.137, 0.290), (0.120, 0.410), (0.107, 0.530), (0.099, 0.640), (0.099, 0.662), (0.121, 0.674),
           (0.134, 0.685), (0.135, 0.708), (0.125, 0.721), (0.095, 0.729), (0.085, 0.752)]
HEAD_C, HEAD_R = 0.862, 0.138


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)


# ---------------------------------------------------------------- numbers

class Noise:
    """Gradient noise in space, about -0.7 .. 0.7."""
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        self.p = np.tile(rng.permutation(256), 3).astype(np.int64)
        g = rng.normal(size=(256, 3))
        self.g = (g / np.linalg.norm(g, axis=1, keepdims=True)).astype(np.float32)

    def __call__(self, q):
        shape = q.shape[:-1]
        q = q.reshape(-1, 3)
        i = np.floor(q).astype(np.int64)
        f = (q - i).astype(np.float32)
        i &= 255
        u = f * f * f * (f * (f * 6 - 15) + 10)
        out = 0.0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    h = self.p[self.p[self.p[i[:, 0] + dx] + i[:, 1] + dy] + i[:, 2] + dz]
                    d = (self.g[h] * (f - np.array([dx, dy, dz], np.float32))).sum(1)
                    out = out + d * (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
        return out.reshape(shape)

    def fbm(self, q, octaves=4, gain=0.5):
        out, a, k = 0.0, 1.0, 1.0
        for o in range(octaves):
            out = out + a * self(q * k + 17.3 * o)
            a, k = a * gain, k * 2.03
        return out


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _outline():
    """The outline with its corners rubbed off, as evenly spaced points that crowd where it turns."""
    p = [np.array(q, float) for q in OUTLINE]
    f0 = math.asin((OUTLINE[-1][1] - HEAD_C) / HEAD_R)
    for i in range(1, 40):
        f = f0 + (math.pi / 2 - f0) * i / 39
        p.append(np.array((HEAD_R * math.cos(f), HEAD_C + HEAD_R * math.sin(f))))
    p = np.array(p)
    n = len(OUTLINE)
    a = p[:n]
    for _ in range(3):                                      # corner cutting
        q = np.empty((2 * len(a) - 2, 2))
        q[0::2], q[1::2] = 0.78 * a[:-1] + 0.22 * a[1:], 0.22 * a[:-1] + 0.78 * a[1:]
        a = np.vstack([a[:1], q, a[-1:]])
    return np.vstack([a, p[n:]])


def _resample(p, rows):
    d = np.diff(p, axis=0)
    s = np.hypot(d[:, 0], d[:, 1])
    ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    turn = np.abs(np.gradient(ang))
    w = np.concatenate([[0.0], np.cumsum(s + 0.020 * np.minimum(turn, 0.8))])
    t = np.linspace(0, w[-1], rows)
    return np.stack([np.interp(t, w, p[:, 0]), np.interp(t, w, p[:, 1])], 1)


def _mesh(name, co, quads, tris, material, attributes):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    q, t = np.asarray(quads, np.int32).reshape(-1, 4), np.asarray(tris, np.int32).reshape(-1, 3)
    me.loops.add(q.size + t.size)
    me.loops.foreach_set("vertex_index", np.concatenate([q.ravel(), t.ravel()]))
    me.polygons.add(len(q) + len(t))
    me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(q)) * 4, q.size + np.arange(len(t)) * 3]).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(q) + len(t), bool))
    for k, v in attributes.items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def _round_quads(rows, segs, first=0):
    """Faces of a grid that closes on itself in the second direction."""
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(segs), indexing="ij")
    k = (j + 1) % segs
    return np.stack([i * segs + j, i * segs + k, (i + 1) * segs + k, (i + 1) * segs + j], -1).reshape(-1, 4) + first


def _bend(p, wrap=True, k=3):
    """How far each point of a (rows, segs, 3) grid stands out of its surroundings, along its normal; and the normal."""
    b = p.copy()
    for _ in range(k):
        left, right = np.roll(b, 1, 1), np.roll(b, -1, 1)
        up, down = np.concatenate([b[:1], b[:-1]]), np.concatenate([b[1:], b[-1:]])
        if not wrap:
            left[:, 0], right[:, -1] = b[:, 0], b[:, -1]
        b = (left + right + up + down) / 4
    dv = np.gradient(p, axis=0)
    du = np.roll(p, -1, 1) - np.roll(p, 1, 1)
    if not wrap:
        du[:, 0], du[:, -1] = p[:, 1] - p[:, 0], p[:, -1] - p[:, -2]
    n = np.cross(du, dv)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
    return ((p - b) * n).sum(2), n


# ---------------------------------------------------------------- the figures

def _strokes(p, T, Z, rng):
    """Flat strokes of a chisel, by hand and not in rows: each takes a shallow plane off the round body, deepest in its middle.
    The factor for the radius; and for the head the same with planes round a ball."""
    f = np.ones_like(T)
    for _ in range(84):
        a, z, h, deep = rng.uniform(0, 2 * math.pi), rng.uniform(0.06, 0.66), rng.uniform(0.045, 0.150), rng.uniform(0.010, 0.046)
        rows = np.abs(Z[:, 0] - z) < h
        if not rows.any():
            continue
        u, tilt = (Z[rows] - z) / h, rng.uniform(-0.5, 0.5)
        d = (T[rows] - a - tilt * (Z[rows] - z) + math.pi) % (2 * math.pi) - math.pi
        f[rows] = np.minimum(f[rows], np.where(np.abs(d) < 0.7, (1 - deep * (1 - u * u)) / np.cos(np.clip(d, -0.7, 0.7)), 9.0))
    ball = p - np.array([0, 0, HEAD_C])
    r = np.linalg.norm(ball, axis=2)
    m = rng.normal(size=(46, 3))
    m /= np.linalg.norm(m, axis=1, keepdims=True)
    c = np.max(np.einsum("ijk,lk->ijl", ball / np.maximum(r, 1e-6)[..., None], m) / (1 - rng.uniform(0.002, 0.017, 46)), axis=2)
    return f, np.minimum(1.0, 1.0 / np.maximum(c, 1e-3))


def figure(name, at, seed, material, turn=0.0, rows=300, segs=288, damage=1.0):
    rng, nz = np.random.default_rng(seed), Noise(seed + 100)
    prof = _resample(_outline(), rows)
    prof[-1] = (0.0009, prof[-2, 1] + 1e-5)
    prof[0] = (0.02, 0.0)
    th = np.arange(segs) * 2 * math.pi / segs
    T = np.broadcast_to(th, (rows, segs))
    Rr, Z = np.broadcast_to(prof[:, :1], (rows, segs)).copy(), np.broadcast_to(prof[:, 1:], (rows, segs)).copy()
    body, head = step(Z, 0.064, 0.080) * (1 - step(Z, 0.650, 0.664)), step(Z, 0.735, 0.770)
    p = np.stack([Rr * np.cos(T), Rr * np.sin(T), Z], 2)
    f, g = _strokes(p, T, Z, rng)
    p[..., :2] *= (1 + body * (f - 1))[..., None]
    c = np.array([0, 0, HEAD_C])
    p = c + (p - c) * (1 + head * (g - 1))[..., None]
    # nothing made by hand is quite round or upright
    zero = 0 * Z[:, :1]
    axis = np.stack([nz(np.stack([Z[:, :1] * 1.6, zero, zero + 3.1], 2)), nz(np.stack([Z[:, :1] * 1.6, zero + 7.7, zero], 2))], 2)
    p[..., :2] += 0.012 * axis * step(Z, 0.05, 0.5)[..., None]
    _, n = _bend(p, k=1)
    rough = 0.0100 * nz(p * 3.1) + 0.0042 * nz.fbm(p * 10.0, 2) * (1 - 0.60 * head) + 0.0017 * nz.fbm(p * 44.0, 2) * (1 - 0.70 * head)
    p += n * (rough * step(Z, 0.004, 0.02))[..., None]
    # breaks: the stone inside a ball that touches an edge is gone; a few big ones, many small ones
    chip = np.zeros((rows, segs))
    spots = [(0.219, 0.034, 9, 0.004, 0.024, 0.11), (0.135, 0.698, 7, 0.003, 0.017, 0.08), (0.140, 0.28, 5, 0.0018, 0.008, 0.12),
             (0.204, 0.004, 4, 0.004, 0.017, 0.10), (0.136, 0.88, 3, 0.0012, 0.0034, 0.30)]
    for r0, z0, k, d0, d1, ball in spots:
        for _ in range(max(1, int(round(k * damage)))):
            a, zc = rng.uniform(0, 2 * math.pi), z0 + rng.uniform(-0.024, 0.024) * (9 if r0 == 0.140 else 1)
            rc = np.interp(zc, prof[:, 1], prof[:, 0]) if zc > 0.001 else r0
            m = np.array([math.cos(a), math.sin(a), rng.uniform(-0.6, 1.1)])
            m /= np.linalg.norm(m)
            depth, R = d0 + (d1 - d0) * rng.uniform() ** 2.2, ball * rng.uniform(0.6, 2.4)
            if r0 == 0.136:                                 # the head: only shallow scars, square to it
                m = np.array([rc * math.cos(a), rc * math.sin(a), zc - HEAD_C]) / HEAD_R
            v = p - (np.array([rc * math.cos(a), rc * math.sin(a), zc]) + m * (R - depth))
            v2 = (v ** 2).sum(2)
            near = v2 < (R + 0.010) ** 2
            if not near.any():
                continue
            q, v, v2 = p[near], v[near], v2[near]
            w = min(1.0, depth / 0.007)
            R = R + w * (0.0062 * nz(q * 26.0 + a) + 0.0026 * nz(q * 71.0 + a))
            b = (v * m).sum(1)
            t = np.where(v2 < R ** 2, np.clip(b + np.sqrt(np.maximum(b * b - v2 + R ** 2, 0.0)), 0.0, 0.09), 0.0)
            p[near] = q - m * t[:, None]
            chip[near] = np.maximum(chip[near], step(t, 0.0006, 0.0040))
    # one long crack from the foot, one short one
    crack = np.zeros((rows, segs))
    for z0, z1, w in ((0.0, rng.uniform(0.34, 0.62), 0.0026), (rng.uniform(0.2, 0.35), rng.uniform(0.5, 0.75), 0.0016)):
        a, z = rng.uniform(0, 2 * math.pi), Z[:, :1]
        line = a + 0.9 * nz(np.stack([z * 5.0 + a, zero + z0, zero], 2)) + 0.30 * nz(np.stack([z * 21.0, zero + a, zero], 2))
        d = np.abs((T - line + math.pi) % (2 * math.pi) - math.pi) * np.maximum(Rr, 0.02)
        crack = np.maximum(crack, np.exp(-(d / w) ** 2) * step(Z, z0 - 0.02, z0 + 0.01) * (1 - step(Z, z1 - 0.10, z1)))
    _, n = _bend(p, k=1)
    p -= n * (0.0060 * crack)[..., None]
    out, _ = _bend(p, k=5)
    wear = np.clip(out / 0.0010 - 0.12, 0, 1) ** 0.8
    cav = np.clip(np.clip(-out / 0.0010, 0, 1) + 0.9 * crack, 0, 1)
    P = p * H
    P[..., 2] -= 0.0012
    co = np.concatenate([P.reshape(-1, 3), [[0, 0, P[0, :, 2].mean()], [*P[-1, :, :2].mean(0), P[-1, :, 2].mean()]]])
    nv = rows * segs
    j = np.arange(segs)
    tris = np.concatenate([np.stack([np.full(segs, nv), (j + 1) % segs, j], 1),
                           np.stack([np.full(segs, nv + 1), nv - segs + j, nv - segs + (j + 1) % segs], 1)])

    def pad(v, a, b):
        return np.concatenate([np.asarray(v).ravel(), [a, b]])
    ob = _mesh(name, co, _round_quads(rows, segs), tris, material,
               {"wear": pad(wear, 0, 0), "cav": pad(cav, 0, 0), "chip": pad(chip, 0, 0), "head": pad(head, 0, 1),
                "tall": pad(Z, 0, 1)})
    ob.location = (at[0], at[1], 0.0)
    ob.rotation_euler = (0, 0, math.radians(turn))
    return ob


# ---------------------------------------------------------------- the slab

def _crowd(a, b, n, w):
    """n places from a to b that crowd at both ends (w = how wide the crowds are)."""
    m = max(5, n // 5)
    edge = w * (np.arange(m) / (m - 1)) ** 1.6
    return np.concatenate([a + edge, np.linspace(a + w, b - w, n - 2 * m + 2)[1:-1], b - edge[::-1]])


def block(i, material, seed=400, nr=150, na=170, gap=0.0055):
    """One of the ten stones of the ring: figure i stands in its middle."""
    nz, rng = Noise(seed + i), np.random.default_rng(seed + i)
    mid, half = math.radians(36.0 * i), math.radians(18.0)
    r = _crowd(R_IN, R_OUT, nr, 0.030)
    a = _crowd(-half, half, na, 0.030 / RING_R)
    R, A = np.meshgrid(r, a, indexing="ij")
    A = A * (1 - gap / (2 * R * half))                       # the joint: the same width from the inside to the outside
    da = R * (half - np.abs(A)) - gap / 2
    d = np.minimum(np.minimum(R - R_IN, R_OUT - R), np.maximum(da, 0.0))
    at = np.stack([R * np.cos(A + mid), R * np.sin(A + mid), 0 * R], 2)
    bite = 0.0045 * nz.fbm(at * 34.0, 3) + 0.030 * np.maximum(nz(at * 9.0 + 5.0) - 0.30, 0.0) + 0.012 * np.maximum(nz(at * 22.0) - 0.28, 0)
    e = d - np.maximum(bite, -0.002)
    b = 0.0050
    k = np.clip(1 - e / b, 0, 1)
    z = -b * (1 - np.sqrt(np.maximum(1 - k * k, 0.0))) - np.clip(-e, 0, 0.020) * 0.9
    z += step(d, 0.004, 0.02) * (0.0011 * nz.fbm(at * 6.5, 3) + 0.00045 * nz.fbm(at * 40.0, 2))
    z += rng.uniform(-0.0016, 0.0012) + rng.uniform(-0.0020, 0.0020) * (R - RING_R) / 0.25 + rng.uniform(-0.0014, 0.0014) * A / half
    top = np.stack([at[..., 0], at[..., 1], z], 2)
    nr, na = R.shape
    idx = np.arange(nr * na).reshape(nr, na)
    quads = [np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)]
    loop = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
    rim = top.reshape(-1, 3)[loop]
    co, first, prev = [top.reshape(-1, 3)], nr * na, loop
    for zz in (-0.030, -SLAB_T):
        low = rim.copy()
        low[:, 2] = zz
        co.append(low)
        cur = np.arange(first, first + len(loop))
        first += len(loop)
        quads.append(np.stack([prev, cur, np.roll(cur, -1), np.roll(prev, -1)], -1)[:, ::-1])
        prev = cur
    n = 2 * len(loop)
    out, _ = _bend(top, wrap=False, k=4)
    out = np.abs(out) * np.sign(top[..., 2] - np.pad(top[..., 2], 1, mode="edge")[2:, 1:-1])      # sign from the height alone
    edge = np.exp(-np.clip(e, 0, 1) / 0.008)
    return _mesh(f"slab_{i}", np.concatenate(co), np.concatenate(quads), np.zeros((0, 3)), material,
                 {"wear": np.concatenate([np.clip(0.75 * edge, 0, 1).ravel(), np.full(n, 0.2)]),
                  "cav": np.concatenate([np.clip(-out / 0.0010, 0, 1).ravel(), np.full(n, 0.5)]),
                  "chip": np.concatenate([step(-e, -0.0005, 0.003).ravel(), np.zeros(n)]),
                  "head": np.full(nr * na + n, rng.uniform(0, 1)), "tall": np.zeros(nr * na + n)})


def disc(material, seed=77, nr=150, na=512):
    """The stone in the middle, a finger's breadth away from the ring."""
    nz = Noise(seed)
    r = np.concatenate([np.linspace(0.002, R_DISC - 0.03, nr - 34)[:-1], R_DISC - 0.03 * (np.arange(35)[::-1] / 34) ** 1.6])
    th = np.arange(na) * 2 * math.pi / na
    R, A = np.meshgrid(r, th, indexing="ij")
    at = np.stack([R * np.cos(A), R * np.sin(A), 0 * R], 2)
    d = R_DISC - R
    e = d - np.maximum(0.0035 * nz.fbm(at * 34.0, 3) + 0.022 * np.maximum(nz(at * 9.0) - 0.34, 0.0), -0.002)
    k = np.clip(1 - e / 0.005, 0, 1)
    z = -0.005 * (1 - np.sqrt(np.maximum(1 - k * k, 0))) - np.clip(-e, 0, 0.02) * 0.9 - 0.004
    z += step(d, 0.004, 0.02) * (0.0012 * nz.fbm(at * 6.0, 3) + 0.0004 * nz.fbm(at * 40.0, 2))
    top = np.stack([at[..., 0], at[..., 1], z], 2)
    nr, na = R.shape
    side = top[-1].copy()
    side[:, 2] = -SLAB_T
    co = np.concatenate([top.reshape(-1, 3), side, [[0, 0, z[0].mean()]]])
    j = np.arange(na)
    last = (nr - 1) * na
    quads = np.concatenate([_round_quads(nr, na)[:, ::-1], np.stack([last + j, nr * na + j, nr * na + (j + 1) % na, last + (j + 1) % na], 1)])
    tris = np.stack([np.full(na, nr * na + na), j, (j + 1) % na], 1)

    def pad(v, a, b):
        return np.concatenate([np.asarray(v).ravel(), np.full(na, a), [b]])
    return _mesh("slab_disc", co, quads, tris, material,
                 {"wear": pad(np.clip(0.75 * np.exp(-np.clip(e, 0, 1) / 0.008), 0, 1), 0.2, 0),
                  "cav": pad(0 * R, 0.5, 0), "chip": pad(step(-e, -0.0005, 0.003), 0, 0),
                  "head": pad(0 * R + 0.5, 0.5, 0.5), "tall": pad(0 * R, 0, 0)})


def ring_strip(name, r0, r1, z, material, na=256):
    """A flat ring, seen from above: the light in the gap."""
    th = np.arange(na) * 2 * math.pi / na
    co = np.concatenate([np.stack([r * np.cos(th), r * np.sin(th), 0 * th + z], 1) for r in (r0, r1)])
    j = np.arange(na)
    return _mesh(name, co, np.stack([j, na + j, na + (j + 1) % na, (j + 1) % na], 1), np.zeros((0, 3)), material, {})


def curtain(name, r, height, material, na=360, nz=24):
    th = np.arange(na) * 2 * math.pi / na
    zz = np.linspace(0, 1, nz) * height - 0.004
    co = np.concatenate([np.stack([r * np.cos(th), r * np.sin(th), 0 * th + z], 1) for z in zz])
    ob = _mesh(name, co, _round_quads(nz, na), np.zeros((0, 3)), material, {})
    ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = ob.visible_shadow = False
    return ob


def box(name, lo, hi, material):
    co = np.array([(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])], float)
    q = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    ob = _mesh(name, co, q, np.zeros((0, 3)), material, {})
    ob.data.polygons.foreach_set("use_smooth", np.zeros(6, bool))
    return ob


def tube(name, path, radius, material, segs=10):
    """A thin round thread along a path of points."""
    p = np.asarray(path, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t, [0, 0, 1.0])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, t)
    a = np.arange(segs) * 2 * math.pi / segs
    co = p[:, None] + radius * (np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * up[:, None])
    return _mesh(name, co.reshape(-1, 3), _round_quads(len(p), segs), np.zeros((0, 3)), material, {})
