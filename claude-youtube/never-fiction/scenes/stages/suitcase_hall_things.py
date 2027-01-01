"""suitcase_hall's things: her long camel wool coat hung up by its loop, the soft cream scarf over it, a used hard suitcase with a strip of
woven band tied to its handle, a parcel in plain brown paper.

The coat is cut from flat pieces and sewn (front and back of one outline), filled out as a worn coat is, then hung from the loop and left to
the cloth solver; its lapels, belt, pockets and cuffs are laid on the hanging cloth afterwards, by the pattern's own measures, so they follow
every fold. Hall space: the left wall stands at x = X0, its coat hangs in front of it.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_shape as sh
import romania_table_soft as soft
import suitcase_hall_room as room
from romania_table_kit import M, fractal, noise, smooth

CAMEL = (0.430, 0.255, 0.112)


# ---------------------------------------------------------------- materials
def coat_wool():
    """Heavy camel wool: a brushed face with a lean to it, pale hairs, a little darker where hands and straps have been."""
    m, nt, b = k.new("camel wool")
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    hair = k.nz(nt, k.moved(nt, uv, rot=(0, 0, 0.22)), 1.0, 4, 0.70, stretch=(1500.0, 260.0, 1.0))
    nap, slow = k.nz(nt, uv, 75.0, 4, 0.62), k.nz(nt, uv, 7.0, 3, 0.6)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), tuple(q * 0.88 for q in CAMEL), tuple(q * 1.08 for q in CAMEL))
    c = k.shade(nt, c, k.add(nt, k.ramp(nt, hair, 0.30, 0.70, 0.74, 1.20), k.mul(nt, k.sub(nt, nap, 0.5), 0.30)))
    c = k.mix(nt, k.ramp(nt, hair, 0.66, 0.78, 0.0, 0.45), c, (0.620, 0.430, 0.250))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.92, spec=0.14, sheen=0.42, sheen_rough=0.38)
    b.inputs["Sheen Tint"].default_value = (0.95, 0.78, 0.55, 1)
    k.bump(nt, b, k.add(nt, k.mul(nt, hair, 0.8), nap), 0.55, 0.0011)
    return m


def satin():
    m, nt, b = k.new("coat lining")
    uv = k.uvs(nt)
    n = k.nz(nt, uv, 1.0, 3, 0.6, stretch=(900.0, 60.0, 1.0))
    k.put(nt, k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.170, 0.070, 0.034), (0.230, 0.105, 0.052)), b.inputs["Base Color"])
    k.set_(b, rough=0.36, spec=0.5, aniso=0.4)
    return m


def shell_mat():
    """Hard plastic, deep teal, a pebble grain in it; years of baggage belts on its corners, hair scratches everywhere."""
    m, nt, b = k.new("suitcase shell")
    o = k.obj(nt)
    worn = k.tone(nt)                                              # 0 on a face .. 1 at the corners
    n, mid = k.nz(nt, o, 7.0, 4, 0.6), k.nz(nt, o, 46.0, 5, 0.68)
    grain = k.cells(nt, o, 900.0)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.0140, 0.0680, 0.0760), (0.0230, 0.0950, 0.1010))
    for rot, st, lo in (((0.2, 0.5, 0.3), (900.0, 9.0, 9.0), 0.690), ((0.1, -0.9, 0.2), (700.0, 7.0, 7.0), 0.700), ((0.4, 1.5, 0.1), (1100.0, 14.0, 14.0), 0.700)):
        s = k.ramp(nt, k.nz(nt, k.moved(nt, o, rot=rot), 1.0, 2, 0.5, stretch=st), lo, lo + 0.03, 0.0, 0.55)
        c = k.mix(nt, k.mul(nt, s, k.ramp(nt, n, 0.40, 0.62, 0.15, 1.0)), c, (0.130, 0.230, 0.235))
    scuff = k.mul(nt, k.ramp(nt, k.add(nt, k.mul(nt, worn, 0.75), k.mul(nt, mid, 0.9)), 0.86, 1.02), 0.85)
    c = k.mix(nt, scuff, c, (0.270, 0.300, 0.285))
    _, _, z = k.xyz(nt, k.world_pos(nt))
    c = k.mix(nt, k.mul(nt, k.ramp(nt, z, 0.22, 0.04), k.ramp(nt, mid, 0.42, 0.62, 0.1, 0.6)), c, (0.120, 0.105, 0.085))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, mid, 0.3, 0.7, 0.26, 0.42), k.mul(nt, scuff, 0.35)), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    k.bump(nt, b, k.add(nt, k.mul(nt, grain, 0.5), k.mul(nt, scuff, -0.5)), 0.35, 0.0006)
    return m


def kraft():
    """Brown paper: fibres, creases that caught the light when it was folded round the box."""
    m, nt, b = k.new("brown paper")
    o = k.obj(nt)
    f, slow = k.nz(nt, o, 1.0, 4, 0.7, stretch=(420.0, 90.0, 260.0)), k.nz(nt, o, 9.0, 3)
    web = k.cells(nt, k.moved(nt, o, scale=(1, 1, 1), loc=(0.3, 0.1, 0.2)), 17.0, "DISTANCE_TO_EDGE")
    crease = k.mul(nt, k.ramp(nt, web, 0.030, 0.0), k.ramp(nt, slow, 0.45, 0.62))
    c = k.mix(nt, k.ramp(nt, f, 0.3, 0.7), (0.330, 0.190, 0.090), (0.430, 0.265, 0.140))
    c = k.mix(nt, k.mul(nt, crease, 0.45), c, (0.520, 0.350, 0.210))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, f, 0.3, 0.7, 0.52, 0.70), b.inputs["Roughness"])
    k.set_(b, spec=0.35)
    k.bump(nt, b, k.add(nt, k.mul(nt, slow, 1.3), k.add(nt, k.mul(nt, crease, 0.55), k.mul(nt, f, 0.06))), 0.8, 0.0040)
    return m


def band_mat():
    """A strip cut off a woven band: the pattern of the table in the last picture of the film."""
    m, nt, b = k.new("woven ribbon")
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    w = 0.026
    p = k.vec(nt, k.math_(nt, "DIVIDE", v, sh.BAND_REPEAT * sh.BAND_REPEATS * 0.62), k.math_(nt, "DIVIDE", k.sub(nt, u, 0.0035), w - 0.007))
    col, al = k.image(nt, "line", p)
    hb, _ = k.image(nt, "line_h", p, data=True)
    y = k.math_(nt, "DIVIDE", k.sub(nt, u, 0.0035), w - 0.007)
    al = k.mul(nt, al, k.mul(nt, k.math_(nt, "GREATER_THAN", y, 0.0), k.math_(nt, "LESS_THAN", y, 1.0)))
    k.put(nt, k.mix(nt, al, k.shade(nt, (0.700, 0.640, 0.520), k.ramp(nt, k.nz(nt, uv, 900.0, 3), 0.3, 0.7, 0.75, 1.1)), col), b.inputs["Base Color"])
    k.set_(b, rough=0.88, spec=0.2, sheen=0.2)
    k.bump(nt, b, hb, 0.6, 0.0006)
    return m


def materials():
    M.update({
        "coat": coat_wool(), "lining": satin(), "case": shell_mat(), "paper": kraft(), "ribbon": band_mat(), "scarf": soft.knit("cream scarf", (0.640, 0.560, 0.420), (0.740, 0.665, 0.530), 0.0062),
        "case trim": room.kr.plastic("case trim", (0.016, 0.018, 0.020), 0.38, 0.5), "zip": room.ware.k_plain("zip tape", (0.014, 0.016, 0.018), 0.85, scale=500.0), "zip metal": room.ware.metal("zip metal", (0.480, 0.470, 0.440), 0.25, (0.16, 0.14, 0.11), 0.6, False),
        "twine": room.ware.k_plain("twine", (0.440, 0.320, 0.170), 0.9, var=0.35, scale=900.0, bump=0.9, dist=0.0012), "wheel": room.kr.plastic("wheel", (0.022, 0.022, 0.024), 0.5, 0.9)})
    M["scarf"].node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.7
    M.update({"moss scarf": soft.knit("moss scarf", (0.060, 0.078, 0.034), (0.090, 0.108, 0.050), 0.0060), "hanger": room.ware.varnish("hanger wood", (0.420, 0.250, 0.115), (0.190, 0.090, 0.036), 0.32, (0.520, 0.350, 0.190), 1.6, 1.3),
              "thread red": room.ware.k_plain("red thread", (0.330, 0.020, 0.018), 0.85, scale=900.0), "thread white": room.ware.k_plain("white thread", (0.720, 0.690, 0.610), 0.85, scale=900.0)})


# ---------------------------------------------------------------- the coat
HALF = [(0.330, 0.0), (0.282, 0.780), (0.492, 0.470), (0.628, 0.548), (0.300, 1.062), (0.085, 1.134), (0.045, 1.116)]
OUTLINE = [(-0.330, 0.0)] + HALF + [(0.0, 1.108)] + [(-x, y) for x, y in HALF[:0:-1]]
#          0 hem, 1 side, 2 under the sleeve, 3 cuff, 4 sleeve top, 5 shoulder, 6..9 neck, 10 shoulder, 11 sleeve top, 12 cuff, 13, 14
OPEN = {0, 3, 6, 7, 8, 9, 12}


class Hung:
    """The coat as it hangs: looks up where a place on the pattern has come to lie."""

    def __init__(s, U, L, F, P):
        s.P = P
        s.all = F
        front = (L[F] >= -1e-6).all(1)
        s.F = F[front]
        s.U = U
        a, b, c = (U[s.F[:, i]] for i in range(3))
        s.a, s.e0, s.e1 = a, b - a, c - a
        s.det = s.e0[:, 0] * s.e1[:, 1] - s.e0[:, 1] * s.e1[:, 0]
        good = np.abs(s.det) > 1e-8                                # slivers along a straight edge tell nothing
        s.F, s.a, s.e0, s.e1, s.det = (q[good] for q in (s.F, s.a, s.e0, s.e1, s.det))
        n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        N = np.zeros_like(P)
        for i in range(3):
            np.add.at(N, F[:, i], n)
        s.N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

    def at(s, x, y):
        """Places and outward directions on the front for pattern points x, y (any shape)."""
        q = np.stack([np.ravel(x), np.ravel(y)], 1)
        out, nor = np.empty((len(q), 3)), np.empty((len(q), 3))
        for i, p in enumerate(q):
            d = p - s.a
            u = (d[:, 0] * s.e1[:, 1] - d[:, 1] * s.e1[:, 0]) / s.det
            v = (s.e0[:, 0] * d[:, 1] - s.e0[:, 1] * d[:, 0]) / s.det
            j = int(np.argmin(np.maximum(np.maximum(-u, -v), u + v - 1)))
            w = np.clip((1 - u[j] - v[j], u[j], v[j]), 0, 1)
            w = w / w.sum()
            out[i], nor[i] = w @ s.P[s.F[j]], w @ s.N[s.F[j]]
        sh_ = np.shape(x)
        return out.reshape(*sh_, 3), nor.reshape(*sh_, 3)

    def patch(s, name, X, Y, lift, m="coat", t=0.0032, soft_=2):
        """A piece of cloth lying on the coat: a grid of pattern places, each `lift` off the cloth below."""
        P, N = s.at(X, Y)
        for _ in range(soft_):                                     # a thick piece bridges the small folds under it
            Q = np.pad(P, ((1, 1), (1, 1), (0, 0)), "edge")
            R = np.pad(N, ((1, 1), (1, 1), (0, 0)), "edge")
            P = 0.5 * P + 0.125 * (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:])
            N = 0.5 * N + 0.125 * (R[:-2, 1:-1] + R[2:, 1:-1] + R[1:-1, :-2] + R[1:-1, 2:])
        N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
        V = P + N * np.broadcast_to(lift, X.shape)[..., None]
        nv, nu = X.shape
        F = k.grid_faces(nu, nv)
        c = np.cross(V[1:, :-1] - V[:-1, :-1], V[:-1, 1:] - V[:-1, :-1]).reshape(-1, 3).sum(0) @ N.reshape(-1, 3).mean(0)
        ob = k.mesh(name, V.reshape(-1, 3), F if c < 0 else F[:, ::-1], M[m], uv=np.stack([X, Y], -1).reshape(-1, 2))
        k.solid(ob, t, 0.0)
        bv = ob.modifiers.new("round", "BEVEL")
        bv.width, bv.segments, bv.limit_method = t * 0.42, 2, "ANGLE"
        k.subdiv(ob)
        return ob


def ruled(a, b, nu, nv, bow=0.0):
    """A grid of pattern places between two lines a and b (each a list of points), nv along them, nu across."""
    def along(p):
        p = k.curve(p, 10)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        q = np.linspace(0, s[-1], nv)
        return np.stack([np.interp(q, s, p[:, i]) for i in range(2)], 1)
    A, B = along(a), along(b)
    t = np.linspace(0, 1, nu)[None, :, None]
    G = A[:, None] * (1 - t) + B[:, None] * t
    return G[..., 0], G[..., 1]


def behind(p):
    """What hangs there leans on: the wall, the board with the hooks, the dado rail (in the coat's own frame)."""
    parts = [k.block_geo((1.8, 0.10, 2.2), (0, -0.050, -0.7)), k.block_geo((1.8, 0.026, 0.116), (0, 0.011, room.RAIL["z"] - p[2])), k.block_geo((1.8, 0.030, 0.050), (0, 0.012, 0.930 - p[2]))]
    return [(*k.join(parts), 0.003, 12.0)]


def coat(p):
    """Hang the coat on the place `p`. Returns the settled surface for what lies over it."""
    U, L, F, _, _ = k.sewn(OUTLINE, OPEN, 0.0165, 5)
    F = F[:, ::-1]                                                 # the pattern's y becomes up, its front looks into the hall (+y here)
    x, y = U.T
    E = np.asarray(OUTLINE, float)
    d = np.full(len(U), 9.0)                                       # how far inside the outline
    for i, (a, b) in enumerate(zip(E, np.roll(E, -1, 0))):
        if i in OPEN:
            continue
        s = np.clip(((U - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.linalg.norm(U - a - s[:, None] * (b - a), axis=1))
    full = np.sqrt(np.clip(d / 0.115, 0, 1))
    body = smooth((0.33 - np.abs(x)) / 0.12)
    swell = (0.040 + 0.055 * body) * full
    V = np.stack([x * 0.965, 0.030 + 0.045 * full + np.where(L > 0, swell, -0.30 * swell * (L < 0)), y - 1.108], 1)
    V[:, 1] += 0.012 * np.sin(x * 21 + 0.8) * full * smooth((0.9 - y) / 0.4) * (0.6 + 0.4 * L) + 0.006 * fractal(x / 0.15, y / 0.20, 620, 2)
    V[:, 1] = np.maximum(V[:, 1], 0.006)
    back = np.nonzero((L < 0) & (y > 1.095) & (np.abs(x) < 0.040))[0]
    nape = back[np.argsort(np.abs(x[back]))[:5]]
    to = np.stack([x[nape] * 0.55, np.full(len(nape), 0.046), np.full(len(nape), 0.004)], 1)
    V = V.astype(float)
    P = k.drape("coat", V, F, behind(p), frames=110, pins=nape, pin_to=to,
                cloth=dict(mass=0.55, tension_stiffness=42.0, compression_stiffness=42.0, shear_stiffness=18.0, bending_stiffness=4.5, air_damping=2.5, quality=10),
                collide=dict(distance_min=0.003, use_self_collision=True, self_distance_min=0.0055, collision_quality=4))
    return U, L, F, P


def to_hall(P, p):
    """From the coat's own frame (x along the wall, y out of it, z up from the hook) into the hall, on the left wall: out = +x, along = -y."""
    P = np.asarray(P, float)
    return np.stack([room.X0 + P[..., 1], p[1] - P[..., 0], p[2] + P[..., 2]], -1)


def hang_coat(p):
    U, L, F, P = coat(p)
    W = to_hall(P, p)
    uv = np.stack([U[:, 0] + 1.0 * (L < 0), U[:, 1]], 1)
    ob = k.mesh("coat", W, F, M["coat"], uv=uv)
    ob.data.materials.append(M["lining"])
    s = k.solid(ob, 0.0036, -1.0)
    s.material_offset = 1
    s.material_offset_rim = 0
    k.subdiv(ob)
    h = Hung(U, L, F, W)
    ln = np.linspace
    # the front edge: his or her left over right, a hand's width of overlap
    X, Y = ruled([(-0.020, 0.004), (-0.020, 0.40), (-0.014, 0.735)], [(0.078, 0.004), (0.078, 0.40), (0.070, 0.735)], 9, 56)
    h.patch("coat_overlap", X, Y, 0.0012 + 0.0042 * ln(0, 1, 9)[None] ** 0.6)
    # lapels, turned back from the roll line, standing off a little at their edge
    for s_, top in ((1, 0.0), (-1, 0.004)):
        a = [(s_ * 0.050, 0.700), (s_ * 0.056, 0.860), (s_ * 0.070, 1.000), (s_ * 0.084, 1.095)]
        b = [(s_ * 0.066, 0.690), (s_ * 0.150, 0.850), (s_ * 0.205, 0.960), (s_ * 0.176, 1.020)]
        X, Y = ruled(a, b, 12, 40)
        q = ln(0, 1, 12)[None]
        h.patch(f"coat_lapel{s_}", X, Y, 0.0050 + top + 0.0100 * np.sin(q * math.pi * 0.62) + 0.0010 * np.sin(Y * 60))
        a = [(s_ * 0.080, 1.060), (s_ * 0.086, 1.095), (s_ * 0.070, 1.122)]
        b = [(s_ * 0.190, 0.998), (s_ * 0.205, 1.045), (s_ * 0.190, 1.085)]
        X, Y = ruled(a, b, 10, 16)
        h.patch(f"coat_collar{s_}", X, Y, 0.0075 + top + 0.0120 * np.sin(ln(0, 1, 10)[None] * math.pi * 0.60))
    # patch pockets
    for s_ in (-1, 1):
        X, Y = np.meshgrid(ln(s_ * 0.130, s_ * 0.275, 14), ln(0.330, 0.520, 18))
        X = X + s_ * 0.010 * (Y - 0.33)
        h.patch("coat_pocket", X, Y, 0.0036 + 0.0040 * smooth((Y - 0.49) / 0.03))
        X, Y = np.meshgrid(ln(s_ * 0.126, s_ * 0.279, 14), ln(0.484, 0.524, 6))
        X = X + s_ * 0.010 * (Y - 0.33)
        h.patch("coat_pocket_top", X, Y, 0.0078 + 0.0036 * smooth((Y - 0.49) / 0.03))
    # cuffs
    for s_ in (-1, 1):
        ax = np.array((s_ * 0.520, -0.816)) / math.hypot(0.520, 0.816)
        a, b = np.array((s_ * 0.495, 0.474)), np.array((s_ * 0.624, 0.546))
        t, q = np.meshgrid(ln(0.03, 0.97, 12), ln(0.004, 0.072, 7))
        G = a + (b - a) * t[..., None] - ax * q[..., None]
        h.patch("coat_cuff", G[..., 0], G[..., 1], 0.0044)
    belt(h)
    return h


def belt(h):
    """The belt through its loops, tied once in front and let hang."""
    ln = np.linspace
    w = 0.046
    for s_ in (-1, 1):                                             # from the side seam to the knot, sagging
        t, q = np.meshgrid(ln(0, 1, 26), ln(-0.5, 0.5, 7))
        X = s_ * (0.285 + (0.018 - 0.285) * t)
        Y = 0.742 - 0.030 * np.sin(t * math.pi * 0.5) + w * (1 - 0.35 * smooth((t - 0.75) / 0.25)) * q
        h.patch("coat_belt", X, Y, 0.0085 + 0.0060 * smooth((t - 0.6) / 0.4), t=0.0042)
        X, Y = np.meshgrid(ln(s_ * 0.262, s_ * 0.273, 4), ln(0.700, 0.778, 9))
        h.patch("coat_loop", X, Y, 0.0150 * np.ones_like(X), t=0.0022, soft_=0)
    # the knot and its ends
    C, N = h.at(np.array([0.012]), np.array([0.712]))
    C, N = C[0], N[0] / np.linalg.norm(N[0])
    up = np.array((0, 0, 1.0))
    side = np.cross(up, N)
    side /= np.linalg.norm(side)
    up = np.cross(N, side)
    a = ln(0, 2 * np.pi, 40, endpoint=False)
    P = C + N * (0.016 + 0.014 * np.cos(a))[:, None] + up * (0.027 * np.sin(a))[:, None] + side * (0.006 * np.sin(2 * a))[:, None]
    sec = np.stack([k.rrect(0.040 * (1 - 0.10 * math.cos(q * 2)), 0.0100, 0.0042, 4) for q in a])
    V, F = k.sweep_geo(P, sec, up=tuple(N), closed=True)
    o = k.mesh("coat_knot", V, F, M["coat"], uv=np.stack([V @ side, V[:, 2]], 1))
    k.subdiv(o)
    for s_, L, x1 in ((1, 0.360, 0.060), (-1, 0.285, -0.022)):
        t, q = np.meshgrid(ln(0, 1, 7), ln(0, 1, 34))
        xc = 0.012 + (x1 - 0.012) * q ** 0.8 + 0.006 * np.sin(q * 7 + s_)
        wd = w * (0.62 + 0.38 * smooth(q / 0.16))
        X, Y = xc + (t - 0.5) * wd, 0.690 - q * L
        h.patch("coat_belt_end", X, Y, 0.0120 + 0.0045 * s_ + 0.0050 * np.sin(q * 5.0 + 1.0) * (1 - q) + 0.004 * (t - 0.5) * s_, t=0.0042)


def scarf(p, h=None, m="scarf", w=0.300, L=1.780, slip=0.13):
    """A long soft scarf thrown over a hook, its halves hanging unevenly; `h`: the coat it lies on, or nothing but the wall."""
    V, F, uv, nu, nv = k.sheet(w, L, 0.0125, seed=41)
    u, s = V[:, 0] / w, V[:, 1] + slip                             # s = 0 on the hook; the long half below it
    fold = 0.0105 * np.sin(u * 2 * math.pi * 3.5)
    a = np.abs(s)
    sg = np.where(s < 0, -1.0, 1.0)
    open_ = smooth((a - 0.05) / 0.40)
    x = sg * (0.014 + 0.070 * smooth(a / 0.25)) + u * w * (0.10 + 0.34 * open_)
    y = (0.150 if h else 0.072) + 0.020 * open_ + u * 0.040 * (1 - open_) + fold * (1 - 0.3 * open_) + 0.014 * sg
    z = 0.040 - np.sqrt(a ** 2 + 0.014 ** 2) * 0.985
    q = np.stack([x, y, z], 1)
    row = np.argsort(np.abs(s))[:nu]                               # the row over the hook
    row = row[np.argsort(u[row])]
    to = np.stack([np.zeros(nu), 0.066 + 0.030 * np.linspace(-1, 1, nu) + 0.004 * np.sin(np.linspace(0, 1, nu) * 2 * math.pi * 4), 0.012 + 0.005 * np.cos(np.linspace(0, 1, nu) * 2 * math.pi * 4)], 1)
    own = [(np.stack([p[1] - h.P[:, 1], h.P[:, 0] - room.X0, h.P[:, 2] - p[2]], 1), h.all, 0.0050, 18.0)] if h else []      # the coat, back in its own frame
    P = k.drape(m.replace(" ", "_"), q, F, own + behind(p), frames=80, pins=row, pin_to=to, rest=V,
                cloth=dict(mass=0.30, tension_stiffness=14.0, compression_stiffness=10.0, shear_stiffness=3.0, bending_stiffness=0.7, air_damping=2.5, quality=9),
                collide=dict(distance_min=0.0040, use_self_collision=True, self_distance_min=0.0055, collision_quality=4))
    W = to_hall(P, p)
    ob = k.mesh("scarf", W, F, M[m], uv=uv)
    k.solid(ob, 0.0052, 0.0)
    k.subdiv(ob)
    soft.fringe(W, nu, nv, m, every=2, length=0.070, seed=9)
    return ob


# ---------------------------------------------------------------- the case
def loop(w, h, r, nw, nh, nc):
    """A rounded rectangle with the same number of points on each side whatever its size, so that rings of it can be joined."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    out = []
    for (cx, cy), a0, (ex, ey), n in (((w / 2 - r, h / 2 - r), 0, (-w / 2 + r, h / 2), nw), ((-w / 2 + r, h / 2 - r), 90, (-w / 2, -h / 2 + r), nh), ((-w / 2 + r, -h / 2 + r), 180, (w / 2 - r, -h / 2), nw), ((w / 2 - r, -h / 2 + r), 270, (w / 2, h / 2 - r), nh)):
        for i in range(nc + 1):
            a = math.radians(a0 + 90 * i / nc)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        a = np.array(out[-1])
        for i in range(1, n):
            out.append(tuple(a + (np.array((ex, ey)) - a) * i / n))
    return np.array(out)


CASE = dict(w=0.440, h=0.600, d=0.245, foot=0.062, pull=0.360)


def suitcase(x, y, turn):
    """A cabin case that has been about: two ribbed shells and a zip between them, four small wheels, a strip of woven
    band round the grip so that she finds it on the belt. Its own front looks along -y, its handle is drawn out at the back."""
    c = CASE
    W, H, D = c["w"], c["h"], c["d"] / 2
    g = k.empty("case_at", (x, y, c["foot"]), turn)
    edge, big = 0.036, 0.060
    nx, nz = 200, 150
    a, b, r0 = W / 2 - edge, H / 2 - edge, big - edge
    X, Z = np.meshgrid(np.linspace(-a, a, nx), np.linspace(-b, b, nz))
    px, pz = np.clip((np.abs(X) - (a - r0)) / r0, 0, 1), np.clip((np.abs(Z) - (b - r0)) / r0, 0, 1)
    in_ = (px > 0) & (pz > 0)                                      # a square grid whose corners are drawn in to a round
    X = np.where(in_, np.sign(X) * (a - r0 + r0 * px * np.sqrt(1 - pz ** 2 / 2)), X)
    Z = np.where(in_, np.sign(Z) * (b - r0 + r0 * pz * np.sqrt(1 - px ** 2 / 2)), Z)
    iz, ix = b + edge - np.abs(Z), a + edge - np.abs(X)
    rib = smooth((np.cos(X * 2 * math.pi / 0.0480) + 0.35) / 0.55)
    face = D + 0.0035 * smooth((np.minimum(ix, iz) - edge) / 0.10) - 0.0050 * (1 - rib) * smooth((iz - 0.042) / 0.014) * smooth((ix - 0.040) / 0.010)
    top = np.stack([X, face, Z + H / 2], -1).reshape(-1, 3)
    g_ = np.arange(nx * nz).reshape(nz, nx)
    rim = np.concatenate([g_[0, :-1], g_[:-1, -1], g_[-1, :0:-1], g_[:0:-1, 0]])
    q = top[rim]
    c_ = np.stack([np.sign(q[:, 0]) * np.minimum(np.abs(q[:, 0]), a - r0), np.sign(q[:, 2] - H / 2) * np.minimum(np.abs(q[:, 2] - H / 2), b - r0)], 1)
    out = np.stack([q[:, 0], q[:, 2] - H / 2], 1) - c_
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12      # which way is out, all round
    V, T = [top], [np.zeros(len(top))]
    turn_ = np.linspace(math.pi / 2, 0, 11)[1:]
    for o_, d in [(edge * math.cos(t), D - edge + edge * math.sin(t)) for t in turn_] + [(edge + 0.0008, D * 0.5), (edge + 0.0012, 0.020), (edge + 0.0012, 0.005)]:
        p_ = np.stack([q[:, 0], q[:, 2] - H / 2], 1) + out * o_
        V.append(np.column_stack([p_[:, 0], np.full(len(q), d), p_[:, 1] + H / 2]))
        corner = np.minimum(np.abs(out[:, 0]), np.abs(out[:, 1])) * 1.41
        T.append(np.clip(0.95 * smooth(corner / 0.7) * smooth(o_ / edge / 0.45) * (1 if d > 0.03 else 0.5) + 0.30 * math.exp(-((o_ / edge - 0.68) / 0.20) ** 2), 0, 1))
    V, T = np.concatenate(V), np.concatenate(T)
    n = len(rim)
    F = [k.grid_faces(nx, nz)]
    at_ = np.stack([rim] + [len(top) + j * n + np.arange(n) for j in range((len(V) - len(top)) // n)])
    for r1, r2 in zip(at_[:-1], at_[1:]):
        F.append(np.stack([r1, r2, np.roll(r2, -1), np.roll(r1, -1)], 1))
    F = np.concatenate(F)[:, ::-1]
    for s in (-1, 1):
        k.mesh("case_shell", V * (1, s, 1), F if s > 0 else F[:, ::-1], M["case"], parent=g, tone=T)
    o = loop(W - 0.004, H - 0.004, 0.058, 30, 40, 10)
    line = np.column_stack([o[:, 0], np.zeros(len(o)), o[:, 1] + H / 2])
    k.sweep("case_zip", line, k.rrect(0.0030, 0.0120, 0.001, 2), M["zip"], up=(0, 1, 0), closed=True, parent=g)
    k.sweep("case_teeth", line * (1, 1, 1), k.rrect(0.0052, 0.0042, 0.001, 2), M["zip metal"], up=(0, 1, 0), closed=True, parent=g)
    # the two pulls meet on the side, in a small lock plate
    k.block("case_lock", (0.013, 0.034, 0.074), (W / 2 + 0.002, 0.006, H * 0.62), M["case trim"], 0.004, parent=g)
    for dz in (-0.010, 0.012):
        k.block("case_pull", (0.0035, 0.0070, 0.028), (W / 2 + 0.0095, 0.006, H * 0.62 + dz), M["zip metal"], 0.0012, rot=(0.25 * np.sign(dz), 0, 0), parent=g)
    # grips: top and side
    def grip(a, b, rise, out):
        a, b, out = np.array(a, float), np.array(b, float), np.array(out, float)
        L = b - a
        P = k.curve([a - out * 0.004, a + out * rise * 0.72 + L * 0.03, a + out * rise + L * 0.14, a + out * rise * 1.04 + L * 0.5, a + out * rise + L * 0.86, a + out * rise * 0.72 + L * 0.97, b - out * 0.004], 6)
        k.sweep("case_grip", P, k.rrect(0.030, 0.0125, 0.0055, 4), M["case trim"], up=tuple(out) if abs(out[2]) < 0.5 else (0, 0, 1), parent=g)
        for q in (a, b):
            k.block("case_grip_foot", (0.050, 0.042, 0.010) if out[2] > 0.5 else (0.010, 0.042, 0.050), tuple(q + out * 0.002), M["case trim"], 0.004, parent=g)
        return P
    P = grip((-0.085, 0.0, H - 0.001), (0.085, 0.0, H - 0.001), 0.030, (0, 0, 1))
    grip((W / 2 - 0.001, 0.0, H * 0.30), (W / 2 - 0.001, 0.0, H * 0.53), 0.026, (1, 0, 0))
    # the pull-out handle, out: it is going somewhere
    k.block("case_well", (0.190, 0.034, 0.008), (0, D * 0.56, H - 0.001), M["case trim"], 0.003, parent=g)
    up = c["pull"]
    for s in (-1, 1):
        k.tube("case_pole", [(s * 0.066, D * 0.56, H - 0.004), (s * 0.066, D * 0.56, H + up * 0.52)], 0.0068, M["zip metal"], 16, parent=g)
        k.tube("case_pole", [(s * 0.066, D * 0.56, H + up * 0.50), (s * 0.066, D * 0.56, H + up - 0.010)], 0.0054, M["zip metal"], 16, parent=g)
        k.block("case_pole_ring", (0.018, 0.020, 0.012), (s * 0.066, D * 0.56, H + up * 0.515), M["case trim"], 0.004, parent=g)
    k.sweep("case_pullbar", k.curve([(-0.074, D * 0.56, H + up - 0.026), (-0.070, D * 0.56, H + up - 0.004), (-0.052, D * 0.56, H + up + 0.006), (0.0, D * 0.56, H + up + 0.008), (0.052, D * 0.56, H + up + 0.006), (0.070, D * 0.56, H + up - 0.004), (0.074, D * 0.56, H + up - 0.026)], 6), k.rrect(0.026, 0.021, 0.009, 4), M["case trim"], up=(0, 1, 0), parent=g)
    # wheels
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (W / 2 - 0.052), sy * (D - 0.046)
            k.lathe("case_wheel_cup", k.curve([(0.0, 0.016), (0.020, 0.015), (0.027, 0.006), (0.028, -0.006), (0.024, -0.016), (0.0, -0.018)][::-1], 4), M["case trim"], 36, parent=g).location = (cx, cy, 0.0)
            yaw = (0.7, -0.4, 1.9, 2.6)[(sx + 1) + (sy + 1) // 2]
            w = k.empty("case_fork", (cx, cy, 0), math.degrees(yaw), parent=g)
            for q in (-1, 1):
                o = k.lathe("case_wheel", k.curve([(0.0, -0.006), (0.018, -0.006), (0.0232, -0.004), (0.0236, 0.0), (0.0232, 0.004), (0.018, 0.006), (0.0, 0.006)], 3), M["wheel"], 40, parent=w)
                o.location, o.rotation_euler = (0.012, q * 0.0095, -c["foot"] + 0.0236), (math.pi / 2, 0, 0)
                k.block("case_arm", (0.030, 0.0045, 0.036), (0.005, q * 0.0175, -0.030), M["case trim"], 0.002, rot=(0, 0.35, 0), parent=w)
    # the ribbon: once round the grip, tied, two ends
    top = P[len(P) // 2] + (0.030, 0, -0.0016)                    # it lies on the grip and hangs a little loose under it
    a = np.linspace(0, 2 * np.pi * 1.02, 30)
    k.ribbon("case_ribbon", np.stack([top[0] + 0.0009 * a, 0.0185 * np.cos(a), top[2] + 0.0105 * np.sin(a)], 1), (1, 0, 0), 0.026, M["ribbon"], parent=g)
    kn = k.mesh("case_ribbon_knot", *k.place_all(*k.ball_geo(1.0, 24, 14), loc=(top[0] + 0.002, -0.0235, top[2] - 0.002), scale=(0.0125, 0.0075, 0.0100)), M["ribbon"], uv=np.tile((0.013, 0.02), (k.ball_geo(1.0, 24, 14)[0].shape[0], 1)), parent=g)
    k.subdiv(kn)
    for s, L, v0 in ((-1, 0.120, 0.0), (1, 0.088, 0.31)):
        t = np.linspace(0, 1, 26)
        px = top[0] + 0.002 + s * (0.014 + 0.018 * np.sin(t * 2.2)) * smooth(t / 0.25)
        py = -0.0270 - 0.0160 * np.sin(np.clip(t / 0.22, 0, 1) * math.pi / 2) * (1 - t) - D * 0.98 * smooth((t - 0.02) / 0.34) * (1 - 0.0) + 0.0
        pz = top[2] - 0.004 - 0.030 * smooth(t / 0.30) * 0.6 - L * np.clip((t - 0.30) / 0.70, 0, 1)
        k.ribbon("case_ribbon_end", np.stack([px, py - 0.004 * np.sin(t * 9 + s), pz], 1), (1, 0.0, 0.10 * s), 0.026, M["ribbon"], parent=g, v0=v0)
    k.empty("case_mark", (x, y, c["foot"] + H * 0.8))
    return g


# ---------------------------------------------------------------- the parcel
def parcel(x, y, turn, size=(0.285, 0.205, 0.118), lean=(0.0, 0.0), z=0.0):
    """A box in brown paper: soft edges, one end folded as people fold it, twine both ways and a bow."""
    sx, sy, sz = size
    g = k.empty("parcel_at", (x, y, z + 0.0005), turn, tilt=lean)
    V, F = k.ball_geo(1.0, 240, 120)
    u = V / np.linalg.norm(V, axis=1, keepdims=True)
    q = u / np.max(np.abs(u), axis=1, keepdims=True)               # the sphere pushed out onto a cube, then its edges let down
    e = np.sort(np.abs(q), axis=1)[:, 1]
    r = 0.0032
    P = q * np.array((sx, sy, sz)) / 2
    a = np.sort((np.array((sx, sy, sz)) / 2 - np.abs(P)), axis=1)[:, 1]
    P = P * (1 - (r / np.array((sx, sy, sz)) * np.exp(-a / r * 0.9)[:, None]))
    n = np.where(np.abs(q) > 0.999, np.sign(q), 0)
    P = P + n * (0.0020 * fractal(P[:, 0] / 0.040 + P[:, 2] / 0.05, P[:, 1] / 0.040 + P[:, 2] / 0.03, 640, 3) - 0.0012 * np.exp(-a / 0.02))[:, None]
    P[:, 2] += sz / 2
    P[:, 2] = np.maximum(P[:, 2], 0.0)
    k.mesh("parcel", P, F, M["paper"], parent=g)
    for s in (-1, 1):                                              # the folded ends: two side flaps, then the long one over them
        xx = s * (sx / 2 + 0.0008)
        b, h = sy / 2 - 0.003, sz - 0.003
        for sg in (-1, 1):
            o = k.mesh("parcel_flap", [(xx, sg * b, 0.002), (xx, sg * b, h), (xx + s * 0.0006, sg * b * 0.18, h * 0.52)], np.array([[0, 1, 2]] if s * sg < 0 else [[0, 2, 1]]), M["paper"], False, parent=g)
            k.solid(o, 0.0006, 0.0)
        o = k.mesh("parcel_flap", [(xx + s * 0.0012, -b, 0.002), (xx + s * 0.0012, b, 0.002), (xx + s * 0.0022, b * 0.30, h * 0.74), (xx + s * 0.0022, -b * 0.26, h * 0.74)], np.array([[0, 1, 2, 3]] if s > 0 else [[3, 2, 1, 0]]), M["paper"], False, parent=g)
        k.solid(o, 0.0006, 0.0)
    k.span("parcel_seam", (-sx / 2 + 0.002, sx / 2 - 0.002), (sy * 0.13, sy * 0.13 + 0.030), (sz + 0.0002, sz + 0.0012), M["paper"], 0.0004, parent=g)
    rt, z = 0.00135, sz + 0.0022
    for ax in (0, 1):
        h_ = (sx if ax == 0 else sy) / 2 + 0.0024
        o = [(-h_, 0.0), (-h_, z), (0.0, z + 0.0006), (h_, z), (h_, 0.0)]
        off = -0.030 if ax == 0 else 0.022
        pts = np.array([(a_, off, b_) if ax == 0 else (off, a_, b_) for a_, b_ in o])
        C = np.concatenate([np.linspace(p0, p1, 24) for p0, p1 in zip(pts[:-1], pts[1:])])
        C = C + 0.0005 * np.stack([noise(np.arange(len(C)) / 7.0, np.full(len(C), 3.0 * i), 650 + i) for i in range(3)], 1)
        for ph in (0, math.pi):                                    # two strands laid round each other
            s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
            w = np.stack([0.0007 * np.cos(s_ / 0.0042 + ph), 0.0007 * np.sin(s_ / 0.0042 + ph), 0.0005 * np.cos(s_ / 0.0042 + ph)], 1)
            k.tube("twine", C + w, rt * 0.75, M["twine"], 7, parent=g)
    k0 = np.array((0.022, -0.030, z + 0.0010))
    bow = [[(0, 0, 0), (0.022, 0.018, 0.012), (0.046, 0.022, 0.009), (0.050, 0.006, 0.004), (0.026, -0.002, 0.005), (0, 0, 0.002)],
           [(0, 0, 0), (-0.020, -0.020, 0.013), (-0.042, -0.030, 0.008), (-0.050, -0.014, 0.003), (-0.026, 0.000, 0.005), (0, 0, 0.002)],
           [(0, 0, 0.001), (0.014, -0.022, 0.006), (0.034, -0.040, 0.001), (0.050, -0.062, 0.000)], [(0, 0, 0.001), (-0.016, 0.020, 0.006), (-0.030, 0.044, 0.001), (-0.056, 0.058, 0.000)]]
    for b in bow:
        k.tube("twine_bow", k.curve(np.array(b) + k0, 8), rt, M["twine"], 8, parent=g)
    k.mesh("twine_knot", *k.place_all(*k.ball_geo(1.0, 20, 12), loc=tuple(k0 + (0, 0, 0.002)), scale=(0.0046, 0.0040, 0.0034)), M["twine"], parent=g)
    k.empty("parcel_mark", (x, y, z + sz))
    return g


# ---------------------------------------------------------------- where her coat was
def hanger(p, tilt=2.2, turn=5.0):
    """The wooden hanger her coat was on, left on its hook: a bent bar as thick as a thumb, a wire hook over the prong. It hangs along the wall."""
    g = k.empty("hanger_at", tuple(p), 0.0)
    g.rotation_euler = (math.radians(tilt), 0, math.radians(turn))
    t = np.linspace(-1, 1, 41)
    P = np.stack([0.010 * t ** 2, 0.212 * t, -0.078 - 0.072 * np.abs(t) ** 1.55], 1)
    w = np.interp(np.abs(t), (0, 0.12, 0.80, 1.0), (0.030, 0.034, 0.024, 0.013))
    k.soften(k.sweep("hanger_bar", P, np.stack([k.rrect(0.0125 * (1 if abs(q) < 0.9 else 0.8), w_, 0.0045, 4) for q, w_ in zip(t, w)]), M["hanger"], up=(0, 0, 1), parent=g), 0.001, 1)
    a = np.linspace(math.radians(-62), math.radians(205), 26)
    r = 0.0165
    H = np.stack([np.zeros(26), r * np.sin(a) * -1.0, 0.0022 - r + r * np.cos(a)], 1)
    H = np.concatenate([H, k.curve([H[-1], (0, 0.006, -0.040), (0, 0.0, -0.052), (0, 0.0, -0.076)], 6)[1:]])
    k.tube("hanger_hook", H, 0.00165, M["zip metal"], 10, parent=g)
    k.empty("hook_mark", tuple(np.asarray(p) + (0.0, 0.0, -0.075)))
    return g


def door_key(p):
    """The spare key on a loop of red and white thread."""
    x, y, z = p
    an = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    for c, ph in (("thread red", 0.0), ("thread white", math.pi)):
        L = np.stack([np.full(40, x) + 0.0010 * np.cos(an * 14 + ph), y + 0.0085 * np.sin(an) * (1 - 0.45 * np.cos(an)) + 0.0010 * np.sin(an * 14 + ph), z - 0.030 + 0.033 * np.cos(an)], 1)
        k.tube("key_thread", L, 0.00085, M[c], 6, closed=True)
    g = k.empty("spare_key_at", (x, y, z - 0.064), 0.0)
    g.rotation_euler = (0.06, 0, math.radians(14))
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    k.tube("spare_key_bow", np.stack([np.zeros(28), 0.0098 * np.cos(a), -0.008 + 0.0088 * np.sin(a)], 1), 0.0014, M["key"], 8, parent=g, closed=True)
    k.block("spare_key_blade", (0.0020, 0.0064, 0.034), (0, 0, -0.033), M["key"], 0.0005, parent=g)
