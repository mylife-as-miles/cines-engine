"""Houses for drive_night: modest English semi-detached pairs of the 1970s and 80s, invented, with nothing on them that says
where they stand: no number, no name, a blank alarm box.

A house is built in its own frame: x along the front, the front at y = 0 facing -y, z up from its own base. The near pair
is laid brick by brick and tile by tile; the others take their brickwork from a shader and keep real tiles, frames,
gutters and doors.

    pair(name, loc, heading, spec, near=False) -> the parent empty, with the lit windows put in light groups by the caller
"""
import math

import numpy as np

import drive_night_geo as g
import drive_night_mats as mt
from drive_night_geo import Frame, Parts

BR, BH = 0.225, 0.075                              # a brick with its joint


# ---------------------------------------------------------------- brickwork
def brick_wall(B, fr, u0, u1, z0, z1, holes=(), top=None, m=0, proud=0.0, seed=1, soldier=()):
    """Stretcher bond as geometry. holes: (u0, u1, z0, z1). top(u): height of a sloping top. Bricks are cut at openings."""
    rs = np.random.RandomState(seed)
    C, H = [], []
    k0, k1 = int(round(z0 / BH)), int(math.ceil((z1 - 1e-6) / BH))
    for k in range(k0, k1):
        za, zb = k * BH, (k + 1) * BH
        spans = [(u0, u1)]
        if top is not None:                                         # the part of this course under the slope
            us = np.linspace(u0, u1, 241)
            ok = np.array([top(u) for u in us]) >= zb - 0.02
            if not ok.any():
                continue
            spans = [(us[ok].min(), us[ok].max())]
        for h in holes:
            if h[2] < zb - 0.012 and h[3] > za + 0.012:
                new = []
                for a, b in spans:
                    if h[1] <= a or h[0] >= b:
                        new.append((a, b))
                    else:
                        if h[0] > a:
                            new.append((a, h[0]))
                        if h[1] < b:
                            new.append((h[1], b))
                spans = new
        off = 0.5 * (k % 2)
        for a, b in spans:
            i0, i1 = int(math.floor(a / BR - off)), int(math.ceil(b / BR - off))
            for i in range(i0, i1):
                p, q = max(a, (i + off) * BR), min(b, (i + 1 + off) * BR)
                if q - p < 0.035:
                    continue
                C.append(((p + q) / 2, 0, (za + zb) / 2))
                H.append(((q - p) / 2 - 0.0048, 0.026, BH / 2 - 0.0048))
    C, H = np.array(C), np.array(H)
    n = len(C)
    C[:, 1] = proud - 0.026 + rs.normal(0, 0.0011, n)
    C[:, 2] += rs.normal(0, 0.0006, n)
    a = rs.normal(0, 0.0045, n)
    t = rs.normal(0, 0.004, n)
    R = np.zeros((n, 3, 3))
    R[:, 0, 0], R[:, 1, 1], R[:, 2, 2] = 1, 1, 1
    R[:, 0, 1], R[:, 1, 0], R[:, 0, 2], R[:, 2, 0] = -a, a, t, -t
    B.boxes(C @ fr.M.T + fr.o, H, m, c=rs.uniform(0.0018, 0.0042, n), R=fr.M @ R)


def backing(B, fr, u0, u1, z0, z1, holes=(), top=None, m=1, d=-0.0034):
    """The mortar: one sheet three millimetres behind the brick faces: pointed nearly flush, so it takes the light the brick takes, open where the windows are."""
    us = sorted({u0, u1, *[min(max(h[i], u0), u1) for h in holes for i in (0, 1)]} | (set(np.linspace(u0, u1, 30)) if top else set()))
    zs = sorted({z0, z1, *[min(max(h[i], z0), z1) for h in holes for i in (2, 3)]} | (set(np.linspace(z0, z1, 40)) if top else set()))
    V, Q = [], []
    for a, b in zip(us[:-1], us[1:]):
        for c, e in zip(zs[:-1], zs[1:]):
            um, zm = (a + b) / 2, (c + e) / 2
            if any(h[0] < um < h[1] and h[2] < zm < h[3] for h in holes) or (top is not None and top(um) < zm - 0.02):
                continue
            n = len(V)
            V += [fr(a, d, c), fr(b, d, c), fr(b, d, e), fr(a, d, e)]
            Q.append((n, n + 1, n + 2, n + 3))
    B.sheet(V, Q, m)


def reveal(B, fr, h, depth, m):
    """The sides of an opening."""
    u0, u1, z0, z1 = h
    P = [fr(u0, -0.004, z0), fr(u1, -0.004, z0), fr(u1, -0.004, z1), fr(u0, -0.004, z1)]
    Qd = [fr(u0, -depth, z0), fr(u1, -depth, z0), fr(u1, -depth, z1), fr(u0, -depth, z1)]
    B.sheet(P + Qd, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m)


# ---------------------------------------------------------------- windows and doors
WIN = ["frame", "pane", "sill", "dark", "curtain"]


def window(B, Gl, fr, h, lay, rs, depth=0.085, fw=0.056, sill=True):
    """A plastic casement: lay = [(share of the width, top light height or 0, opens), ...]. B: frame parts (slot 0 frame,
    slot 1 sill); Gl: panes."""
    u0, u1, z0, z1 = h
    d = -depth
    bx = lambda a, b, c, e, d0, d1, m=0, ch=0.004: B.box((a, d0, c), (b, d1, e), m, ch, fr)
    bx(u0, u1, z0, z0 + fw, d - 0.03, d + 0.03)                                         # outer frame
    bx(u0, u1, z1 - fw, z1, d - 0.03, d + 0.03)
    bx(u0, u0 + fw, z0 + fw, z1 - fw, d - 0.03, d + 0.03)
    bx(u1 - fw, u1, z0 + fw, z1 - fw, d - 0.03, d + 0.03)
    x = u0 + fw
    W = u1 - u0 - 2 * fw
    for i, (share, tl, opens) in enumerate(lay):
        a, b = x, x + share * W
        x = b
        if i:
            bx(a - 0.034, a + 0.034, z0 + fw, z1 - fw, d - 0.028, d + 0.028)
            a += 0.034
        if i < len(lay) - 1:
            b -= 0.034
        lights = [(z0 + fw, z1 - fw, opens)]
        if tl:
            zt = z1 - fw - tl
            bx(a, b, zt - 0.03, zt + 0.03, d - 0.028, d + 0.028)
            lights = [(z0 + fw, zt - 0.03, opens == 2), (zt + 0.03, z1 - fw, True)]
        for c, e, op in lights:
            k = 0.0
            if op:                                                                      # an opening light: its own frame, proud
                s = 0.052
                for p, q, r, t in ((a, b, c, c + s), (a, b, e - s, e), (a, a + s, c + s, e - s), (b - s, b, c + s, e - s)):
                    bx(p + 0.003, q - 0.003, r + 0.003, t - 0.003, d - 0.012, d + 0.042, 0, 0.006)
                k = s
            p, q, r, t = a + k - 0.004, b - k + 0.004, c + k - 0.004, e - k + 0.004
            w = rs.normal(0, 0.0016, 2)
            V = [fr(p, d - w[0] * (q - p), r), fr(q, d + w[0] * (q - p), r), fr(q, d + w[0] * (q - p) + w[1] * (t - r), t), fr(p, d - w[0] * (q - p) + w[1] * (t - r), t)]
            Gl.sheet(V, [(0, 1, 2, 3)], 0)
            s = 0.012                                                                   # glazing bead
            for p_, q_, r_, t_ in ((p, q, r, r + s), (p, q, t - s, t), (p, p + s, r, t), (q - s, q, r, t)):
                bx(p_, q_, r_, t_, d - 0.002, d + 0.010, 0, 0.003)
    if sill:
        B.box((u0 - 0.055, -depth + 0.02, z0 - 0.052), (u1 + 0.055, 0.046, z0 + 0.004), 1, 0.006, fr)


def curtain(name, fr, h, m, parent, d=-0.24, folds=11, drawn=1.0, side=0, seed=0, uv=True):
    """A gathered curtain behind a window. drawn: how far across (1 closed); side -1 / 1: from the left / right."""
    u0, u1, z0, z1 = h
    w = (u1 - u0 + 0.16) * drawn
    a = u0 - 0.08 if side <= 0 else u1 + 0.08 - w
    rs = np.random.RandomState(seed)
    n, k = folds * 12, 9
    t = np.linspace(0, 1, n + 1)
    ph = np.cumsum(rs.uniform(0.7, 1.3, n + 1)) / n * folds * 2 * math.pi
    V, UV = [], []
    for j in range(k):
        zz = z1 + 0.10 - (z1 - z0 + 0.28) * j / (k - 1)
        amp = 0.018 + 0.014 * j / (k - 1)
        for i in range(n + 1):
            V.append(fr(a + w * t[i] + 0.006 * math.sin(ph[i] * 0.5 + j), d + amp * math.sin(ph[i]) + 0.008 * math.sin(ph[i] * 0.37 + 2), zz))
            UV.append((t[i], 1 - j / (k - 1)))
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    Q = np.stack([i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j], -1).reshape(-1, 4)
    return g.obj(name, g.mesh(name, V, Q, mats=m, uv=np.array(UV), shade=True), parent=parent)


def room(B, fr, h, m, depth=2.6, pad=0.5):
    """A dark room behind an opening: back, sides, ceiling and floor."""
    u0, u1, z0, z1 = h[0] - pad, h[1] + pad, h[2] - 0.9, h[3] + 0.3
    a, b = -0.13, -depth
    P = [fr(u, d, z) for d in (a, b) for (u, z) in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
    B.sheet(P, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)


def door(B, Gl, fr, u, z0, w=0.92, hgt=2.06, depth=0.09, rs=None, style=0, sill=True):
    """A panelled front door with a patterned glass light, its frame, letter plate, handle and threshold.
    Slots of B: 0 frame, 1 sill, 2 door paint, 3 metal, 4 rubber. Gl: slot 0 the patterned glass."""
    u0, u1, z1 = u - w / 2, u + w / 2, z0 + hgt
    fw, d = 0.060, -depth
    bx = lambda a, b, c, e, d0, d1, m=0, ch=0.003: B.box((a, d0, c), (b, d1, e), m, ch, fr)
    bx(u0, u0 + fw, z0, z1, d - 0.035, d + 0.045)
    bx(u1 - fw, u1, z0, z1, d - 0.035, d + 0.045)
    bx(u0 + fw, u1 - fw, z1 - fw, z1, d - 0.035, d + 0.045)
    a, b, c, e = u0 + fw + 0.003, u1 - fw - 0.003, z0 + 0.030, z1 - fw - 0.003
    bx(a, b, z0, z0 + 0.026, d - 0.02, d + 0.062, 3, 0.004)                                 # threshold bar
    st, W, Hh = 0.105, b - a, e - c
    gz0, gz1 = c + Hh * 0.50, e - 0.115                                                     # the glass light
    lz = c + Hh * 0.40
    bx(a, a + st, c, e, d - 0.022, d + 0.022, 2)                                            # stiles and rails
    bx(b - st, b, c, e, d - 0.022, d + 0.022, 2)
    bx(a + st, b - st, e - 0.115, e, d - 0.022, d + 0.022, 2)
    bx(a + st, b - st, c, c + 0.20, d - 0.022, d + 0.022, 2)
    bx(a + st, b - st, lz, gz0, d - 0.022, d + 0.022, 2)
    m0 = (a + b) / 2
    bx(m0 - 0.045, m0 + 0.045, c + 0.20, lz, d - 0.022, d + 0.022, 2)                        # the middle muntin, two lower panels
    for p, q in ((a + st, m0 - 0.045), (m0 + 0.045, b - st)):
        bx(p, q, c + 0.20, lz, d - 0.014, d + 0.004, 2, 0.001)
        bx(p + 0.030, q - 0.030, c + 0.23, lz - 0.03, d - 0.014, d + 0.014, 2, 0.008)
    panes = [(a + st, b - st)] if style == 0 else [(a + st, m0 - 0.02), (m0 + 0.02, b - st)]
    if style:
        bx(m0 - 0.02, m0 + 0.02, gz0, gz1, d - 0.022, d + 0.022, 2)
    for p, q in panes:
        V = [fr(p, d, gz0), fr(q, d, gz0), fr(q, d, gz1), fr(p, d, gz1)]
        Gl.sheet(V, [(0, 1, 2, 3)], 0)
        for p_, q_, r_, t_ in ((p, q, gz0, gz0 + 0.014), (p, q, gz1 - 0.014, gz1), (p, p + 0.014, gz0, gz1), (q - 0.014, q, gz0, gz1)):
            bx(p_, q_, r_, t_, d, d + 0.018, 2, 0.004)
    lm = (lz + gz0) / 2                                                                     # letter plate, lock, pull, bell
    bx(m0 - 0.135, m0 + 0.135, lm - 0.033, lm + 0.033, d + 0.02, d + 0.028, 3, 0.003)
    bx(m0 - 0.112, m0 + 0.112, lm - 0.019, lm + 0.019, d + 0.02, d + 0.034, 3, 0.004)
    bx(b - 0.078, b - 0.030, lm - 0.07, lm + 0.10, d + 0.02, d + 0.028, 3, 0.004)
    B.rod(fr(b - 0.054, d + 0.028, lm + 0.055), fr(b - 0.054, d + 0.042, lm + 0.055), 0.013, None, 3, 16)
    B.rod(fr(b - 0.054, d + 0.026, lm - 0.03), fr(b - 0.054, d + 0.062, lm - 0.03), 0.009, None, 3, 12)
    B.beam(fr(b - 0.060, d + 0.060, lm - 0.03), fr(b - 0.165, d + 0.064, lm - 0.032), 0.018, 0.014, 3, c=0.005)
    bx(u1 + 0.055, u1 + 0.087, lm + 0.07, lm + 0.14, 0.0, 0.018, 0, 0.006)                   # bell push on the wall
    if sill:                                                                               # the step
        B.box((u0 - 0.10, -0.06, z0 - 0.15), (u1 + 0.10, 0.36, z0 - 0.002), 1, 0.014, fr)
    return dict(glass=(a + st, b - st, gz0, gz1), d=d)


# ---------------------------------------------------------------- roofs
def _tile(profile, nu):
    """One interlocking tile, 1 wide, 1 long: points across and along with a front lip."""
    u = np.linspace(0, 1, nu)
    if profile == "roman":
        h = 0.030 * (np.exp(-((u - 0.06) / 0.075) ** 2) + np.exp(-((u - 0.56) / 0.075) ** 2)) + 0.004 * np.cos(u * 4 * math.pi)
    elif profile == "pan":
        h = 0.022 * (0.5 - 0.5 * np.cos((u - 0.25) * 2 * math.pi)) ** 2
    else:
        h = 0.0 * u + 0.006 * ((np.abs(u - 0.5) > 0.47))
    return u, h


def tile_roof(B, x0, x1, eave, ridge, rs, m=0, cover=0.295, gauge=0.335, profile="roman", nu=13, sag=0.012):
    """Tiles on a slope from eave (y, z) up to ridge (y, z), x from x0 to x1."""
    e, r = np.array(eave, float), np.array(ridge, float)
    L = np.linalg.norm(r - e)
    s = (r - e) / L
    nrm = np.array((-s[1], s[0]))
    if nrm[1] < 0:
        nrm = -nrm
    nc, nr = int(round((x1 - x0) / cover)), int(math.ceil(L / gauge))
    cw = (x1 - x0) / nc
    u, h = _tile(profile, nu)
    long_ = gauge + 0.070
    # rows along the tile: under the lip, lip bottom, top of lip, top back
    al = np.array((0.012, 0.0, 0.004, long_))
    lift = np.array((0.010, 0.016, 0.030, 0.004))
    n = nc * nr
    ci, ri = np.meshgrid(np.arange(nc), np.arange(nr), indexing="ij")
    ci, ri = ci.ravel(), ri.ravel()
    dx, dl, dh, tw = rs.normal(0, 0.0016, n), rs.normal(0, 0.003, n), np.abs(rs.normal(0, 0.0022, n)), rs.normal(0, 0.004, n)
    slip = rs.uniform(0, 1, n) > 0.992
    dl = np.where(slip, dl - rs.uniform(0.01, 0.05, n), dl)
    U = x0 + (ci[:, None, None] + u[None, None, :]) * cw + dx[:, None, None]
    A = ri[:, None, None] * gauge + al[None, :, None] + dl[:, None, None]
    keep = ((ri * gauge) < L - 0.05)
    A = np.minimum(A, L)
    Hh = lift[None, :, None] + h[None, None, :] * np.array((0.6, 0.9, 1.0, 1.0))[None, :, None] + dh[:, None, None] + tw[:, None, None] * (u[None, None, :] - 0.5)
    dip = -sag * np.sin(np.pi * (U - x0) / (x1 - x0)) * np.sin(np.pi * A / L) + 0.006 * np.sin(U * 1.7 + 1)
    Hh = Hh + dip
    U, A, Hh = np.broadcast_arrays(U, A, Hh)
    V = np.stack([U, e[0] + s[0] * A + nrm[0] * Hh, e[1] + s[1] * A + nrm[1] * Hh], -1)[keep]
    n = len(V)
    k = 4 * nu
    i, j = np.meshgrid(np.arange(3), np.arange(nu - 1), indexing="ij")
    Q1 = np.stack([i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j], -1).reshape(-1, 4)
    Q = (Q1[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4)
    if s[0] < 0:
        Q = Q[:, ::-1]
    B.sheet(V.reshape(-1, 3), Q, m, rnd=np.repeat(rs.uniform(0, 1, (n, 4)), k, 0))


def ridge_tiles(B, x0, x1, y, z, rs, m=0, r=0.115, L=0.45):
    """Half-round ridge tiles bedded in mortar."""
    n = int(round((x1 - x0) / L))
    a = np.linspace(-0.15, math.pi + 0.15, 11)
    for i in range(n):
        p, q = x0 + (x1 - x0) * i / n + 0.004, x0 + (x1 - x0) * (i + 1) / n - 0.004
        dz, rr = rs.normal(0, 0.004), r + rs.normal(0, 0.001)
        V = [(p, y + math.cos(t) * k, z + math.sin(t) * k * 0.92 + dz) for k in (rr,) for t in a] + [(q, y + math.cos(t) * rr, z + math.sin(t) * rr * 0.92 + dz) for t in a]
        V += [(p, y + math.cos(t) * (rr - 0.016), z + math.sin(t) * (rr - 0.016) * 0.92 + dz) for t in a]
        Q = [(j, j + 1, 12 + j, 11 + j) for j in range(10)] + [(22 + j, 23 + j, j + 1, j) for j in range(10)]
        B.sheet(V, Q, m)


# ---------------------------------------------------------------- a whole pair
SPEC = dict(W=11.6, D=8.0, eaves=5.10, pitch=32.0, kind="red", tile="brown", profile="roman", door=("#14352B", "#4A1E22"), upper=None, chimney=True,
            lay=3, frame="#D9DBD7", canopy="flat", over=0.28)


def openings(W, half):
    """The front's openings for one half (0 left, 1 right, mirrored): door, living room, bedroom, small room over the door."""
    a = dict(door=(0.545, 1.495, 0.15, 2.25), live=(2.70, 5.10, 0.87, 2.175), bed=(2.925, 4.875, 3.27, 4.50), box=(0.57, 1.47, 3.495, 4.50))
    if half:
        a = {k: (W - v[1], W - v[0], v[2], v[3]) for k, v in a.items()}
    return a


def pair(name, loc, heading, near=False, lit=None, seed=0, **kw):
    """A semi-detached pair. heading: the way the front faces, in degrees from -y (0 = south). lit: {(half, room): material}
    for windows with a lamp behind the curtain. Returns (empty, {(half, room): curtain object})."""
    s = dict(SPEC, **kw)
    rs = np.random.RandomState(seed + 5)
    root = g.empty(name, loc)
    root.rotation_euler = (0, 0, math.radians(heading))
    W, D, ev = s["W"], s["D"], s["eaves"]
    rise = (D / 2 + s["over"]) * math.tan(math.radians(s["pitch"]))
    zr = ev + rise
    top = lambda y: ev + (D / 2 + s["over"] - abs(y - D / 2)) * math.tan(math.radians(s["pitch"])) - 0.16
    fronts = Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))
    wall_m = [mt.brick(s["kind"]), mt.mortar(), mt.render_coat(s["upper"] or "#C9C3B4")] if near else [mt.brickwork(s["kind"], seed * 3.1), mt.brickwork(s["kind"], seed * 3.1), mt.render_coat(s["upper"] or "#C9C3B4")]
    B = Parts(seed + 11)                                                                   # walls
    F, Gl, Ob = Parts(seed + 12), Parts(seed + 13), Parts(seed + 14)                        # joinery, panes, patterned glass
    K = Parts(seed + 15)                                                                   # the dark rooms
    op = [openings(W, 0), openings(W, 1)]
    holes = [h for o in op for h in o.values()]
    gable = [Frame((0, 0, 0), (0, 1, 0), (-1, 0, 0)), Frame((W, 0, 0), (0, 1, 0), (1, 0, 0)), Frame((0, D, 0), (1, 0, 0), (0, 1, 0))]
    zup = 2.70 if s["upper"] else ev + 0.02                                                 # above this line: render
    if near:
        brick_wall(B, fronts, 0, W, 0, zup, holes, seed=seed + 1)
        brick_wall(B, gable[0], 0, D, 0, zr, (), top, seed=seed + 2)
        brick_wall(B, gable[1], 0, D, 0, zr, (), top, seed=seed + 3)
        backing(B, fronts, 0, W, 0, zup, holes)
        backing(B, gable[0], 0, D, 0, zr, (), top)
        backing(B, gable[1], 0, D, 0, zr, (), top)
    else:
        backing(B, fronts, 0, W, 0, zup, holes, None, 0, 0.0)
        for f in gable[:2]:
            backing(B, f, 0, D, 0, zr, (), top, 0, 0.0)
    backing(B, gable[2], 0, W, 0, ev + 0.02, (), None, 1, 0.0)
    if s["upper"]:
        backing(B, fronts, 0, W, zup, ev + 0.02, holes, None, 2, 0.022)
        F.box((0, 0.0, zup - 0.05), (W, 0.045, zup + 0.005), 0, 0.006, fronts)
    for h in holes:
        reveal(B, fronts, h, 0.14, 0 if not near else 1)
    lays = [[(0.27, 0.30, 0), (0.46, 0, 0), (0.27, 0.30, 0)], [(0.5, 0, 1), (0.5, 0.30, 0)], [(0.34, 0, 1), (0.33, 0, 0), (0.33, 0, 1)]]
    shown = {}
    for k, o in enumerate(op):
        for nm in ("live", "bed", "box"):
            h = o[nm]
            lay = lays[(s["lay"] + k) % 3] if nm == "live" else ([(0.5, 0.28, 0), (0.5, 0, 1)] if nm == "bed" else [(1.0, 0.27, 2 if k else 0)])
            window(F, Gl, fronts, h, lay, rs)
            room(K, fronts, h, 0)
            mat = (lit or {}).get((k, nm))
            tone = ("#57525A", "#4C5560", "#6A5D58", "#58614F", "#615A6B")[(seed * 3 + k * 2 + len(nm)) % 5]
            drawn = 1.0 if (mat or rs.uniform() < 0.72) else 0.30
            c = curtain(f"{name}_curtain{k}{nm}", fronts, h, mat or mt.cloth(tone), root, drawn=drawn, folds=int(4 + 9 * drawn * (h[1] - h[0]) / 1.6), seed=seed + k * 7 + len(nm))
            if drawn < 1:
                curtain(f"{name}_curtain{k}{nm}b", fronts, h, mt.cloth(tone), root, drawn=0.28, side=1, folds=5, seed=seed + 3)
            if mat:
                shown[k, nm] = c
        h = o["door"]
        uc = (h[0] + h[1]) / 2
        door(F, Ob, fronts, uc, h[2] + 0.005, h[1] - h[0] - 0.01, h[3] - h[2] - 0.01, rs=rs, style=k)
        room(K, fronts, h, 0, 3.5, 0.2)
        if s["canopy"] == "flat":                                                          # a flat canopy on two gallows brackets
            z = h[3] + 0.16
            F.box((uc - 0.86, 0.0, z), (uc + 0.86, 0.74, z + 0.150), 0, 0.006, fronts)
            F.box((uc - 0.88, 0.0, z + 0.150), (uc + 0.88, 0.765, z + 0.172), 5, 0.004, fronts)
            for q in (-0.72, 0.72):
                F.beam(fronts(uc + q, 0.03, z - 0.42), fronts(uc + q, 0.52, z - 0.02), 0.044, 0.044, 0)
                F.box((uc + q - 0.022, 0.0, z - 0.50), (uc + q + 0.022, 0.044, z), 0, 0.003, fronts)
        else:                                                                              # a small lean-to of tiles
            z = h[3] + 0.12
            tile_roof(B, uc - 0.95, uc + 0.95, (-0.72, z), (0.0, z + 0.44), rs, 3, profile=s["profile"], nu=9)
            F.box((uc - 0.93, 0.0, z - 0.03), (uc + 0.93, 0.70, z + 0.06), 0, 0.004, fronts)
    # eaves: soffit, fascia, gutter with its brackets and joints, downpipes
    ov = s["over"]
    F.box((-0.06, 0.0, ev - 0.03), (W + 0.06, ov, ev - 0.018), 0, 0.002, fronts)
    F.box((-0.06, ov - 0.018, ev - 0.03), (W + 0.06, ov, ev + 0.155), 0, 0.003, fronts)
    a = np.linspace(math.pi, 2 * math.pi, 11)
    for y0, sgn in ((-ov - 0.058, 1), (D + ov + 0.058, 1)):
        prof = [(y0 + 0.056 * math.cos(t), ev + 0.115 + 0.056 * math.sin(t)) for t in a] + [(y0 + 0.052 * math.cos(t), ev + 0.115 + 0.052 * math.sin(t)) for t in a[::-1]]
        n = len(prof)
        xs = np.linspace(-0.05, W + 0.05, 25)
        V = [(x, y, z - 0.014 * abs(x - W / 2) / W * 2 + 0.002 * math.sin(x * 3)) for x in xs for y, z in prof]
        F.sheet(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(24) for j in range(n)], 6)
        for x in np.arange(0.3, W, 0.9):
            F.box((x - 0.012, y0 - 0.060, ev + 0.050), (x + 0.012, y0 + 0.058, ev + 0.066), 6, 0.002)
    for x in (0.16, W - 0.16):
        y0 = -ov - 0.058
        for p, q in (((x, y0, ev + 0.07), (x, y0, ev - 0.03)), ((x, y0, ev - 0.03), (x, -0.062, ev - 0.34)), ((x, -0.062, ev - 0.34), (x, -0.062, 0.10)), ((x, -0.062, 0.10), (x, -0.16, 0.02))):
            F.rod(p, q, 0.034, None, 6, 14)
        for z in (0.5, 2.0, 3.5):
            F.rod((x, -0.062, z - 0.02), (x, -0.062, z + 0.02), 0.040, None, 6, 14)
            F.box((x - 0.06, -0.03, z - 0.018), (x + 0.06, 0.0, z + 0.018), 6, 0.003)
    # roof
    Rf = Parts(seed + 16)
    e0 = (-ov - 0.03, ev + 0.135)
    nu = 13 if near else 9
    tile_roof(Rf, -0.07, W + 0.07, e0, (D / 2, zr + 0.135), rs, 0, profile=s["profile"], nu=nu)
    tile_roof(Rf, -0.07, W + 0.07, (D + ov + 0.03, ev + 0.135), (D / 2, zr + 0.135), rs, 0, profile="flat", nu=5)
    ridge_tiles(Rf, -0.07, W + 0.07, D / 2, zr + 0.115, rs, 0)
    slope = math.atan2(rise, D / 2 + ov)
    for x in (-0.055, W + 0.055):                                                          # barge boards on the gables
        for sg in (-1, 1):
            p = (x, D / 2 + sg * (D / 2 + ov + 0.02), ev + 0.040)
            q = (x, D / 2, zr + 0.040)
            F.beam(p, q, 0.022, 0.170, 0, c=0.003)
    if s["chimney"]:
        x, y = (W / 2 if s["chimney"] is True else s["chimney"]), D / 2 + 0.35
        zt = zr + 1.05
        cb = Parts(seed + 17)
        hx, hy = 0.5625, 0.3375
        z0 = zr - 0.55
        if near:
            for f, L in ((Frame((x - hx, y - hy, 0), (1, 0, 0), (0, -1, 0)), 2 * hx), (Frame((x - hx, y - hy, 0), (0, 1, 0), (-1, 0, 0)), 2 * hy), (Frame((x + hx, y - hy, 0), (0, 1, 0), (1, 0, 0)), 2 * hy)):
                brick_wall(cb, f, 0, L, z0, zt, m=0, seed=seed + 4)
                backing(cb, f, 0, L, z0, zt, m=1)
                brick_wall(cb, f, 0, L, zt - 0.15, zt, m=0, proud=0.028, seed=seed + 6)
        else:
            cb.box((x - hx, y - hy, z0), (x + hx, y + hy, zt), 0, 0.004)
            cb.box((x - hx - 0.03, y - hy - 0.03, zt - 0.15), (x + hx + 0.03, y + hy + 0.03, zt), 0, 0.004)
        cb.box((x - hx - 0.01, y - hy - 0.01, zt), (x + hx + 0.01, y + hy + 0.01, zt + 0.06), 2, 0.02)
        for q in (-0.27, 0.27):
            cb.rod((x + q, y, zt + 0.05), (x + q, y, zt + 0.36), 0.105, 0.088, 3, 20)
            cb.rod((x + q, y, zt + 0.33), (x + q, y, zt + 0.37), 0.100, 0.100, 3, 20)
        cb.obj(f"{name}_chimney", [wall_m[0], wall_m[1], mt.concrete("#7E7A72", 0.5, True, "haunch"), mt.painted("#7A3F2C", 0.8, 0.0)], parent=root)
    B.obj(f"{name}_walls", wall_m + [mt.rooftile(s["tile"])], parent=root)
    F.obj(f"{name}_joinery", [mt.upvc(s["frame"]), mt.concrete("#8B877E", 0.55, True, "sill"), mt.painted(s["door"][0]), mt.galvanised("#9A9DA0", 0.8), mt.dark(), mt.rooftile("grey", 0.72), mt.plastic("#1C1D1F" if seed % 2 else "#5A554C", 0.45, 0.6)],
          shade=True, sharp=32, parent=root)
    Gl.obj(f"{name}_panes", mt.pane(), parent=root)
    Ob.obj(f"{name}_doorglass", mt.obscure(), parent=root)
    K.obj(f"{name}_rooms", mt.dark(), parent=root)
    Rf.obj(f"{name}_roof", mt.rooftile(s["tile"]), shade=True, sharp=40, parent=root)
    return root, shown


# ---------------------------------------------------------------- small things on the near house
def bins(places, seed=3):
    """Wheelie bins: (x, y, heading, colour, lid colour)."""
    out = []
    for n, (x, y, z, hd, body, lid) in enumerate(places):
        root = g.empty("bin", (x, y, z))
        root.rotation_euler = (0, 0, math.radians(hd))
        B = Parts(seed + n)
        # a tapered, rounded body from rings; front is -y
        def ring(hx, hy, zz, r, yo=0.0, k=7):
            q = []
            for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
                for t in np.linspace(a0, a0 + 90, k):
                    q.append((cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)) + yo, zz))
            return q
        B.loft([ring(0.205, 0.225, 0.06, 0.05, 0.03), ring(0.215, 0.238, 0.10, 0.05, 0.03), ring(0.235, 0.262, 0.55, 0.05, 0.015), ring(0.252, 0.290, 0.90, 0.045), ring(0.262, 0.300, 0.935, 0.045), ring(0.287, 0.330, 0.945, 0.05), ring(0.287, 0.330, 0.985, 0.05), ring(0.270, 0.312, 0.985, 0.045)], 0)
        B.loft([ring(0.290, 0.345, 0.990, 0.06, -0.01), ring(0.292, 0.350, 1.002, 0.06, -0.012), ring(0.285, 0.345, 1.022, 0.06, -0.010), ring(0.240, 0.290, 1.052, 0.06, 0.0), ring(0.150, 0.190, 1.064, 0.06, 0.01)], 1)
        B.boxes([(0, -0.372, 1.000)], [(0.11, 0.022, 0.010)], 1, c=0.006)                       # lid lip, handle bar behind, hinges
        B.rod((-0.25, 0.385, 0.985), (0.25, 0.385, 0.985), 0.014, None, 0, 14)
        for q in (-0.20, 0.0, 0.20):
            B.beam((q, 0.325, 0.975), (q, 0.392, 0.985), 0.034, 0.030, 0, c=0.006)
        for q in (-0.245, 0.245):                                                              # wheels, axle
            B.rod((q - 0.024, 0.235, 0.100), (q + 0.024, 0.235, 0.100), 0.100, None, 2, 30)
            B.rod((q - 0.028, 0.235, 0.100), (q + 0.028, 0.235, 0.100), 0.050, None, 2, 20)
        B.rod((-0.25, 0.235, 0.1), (0.25, 0.235, 0.1), 0.011, None, 3, 10)
        for q in (-0.09, 0.09):
            B.boxes([(q, -0.278 + 0.0, 0.50)], [(0.012, 0.008, 0.30)], 0, c=0.004)
        out.append(B.obj("bin", [mt.plastic(body), mt.plastic(lid), mt.plastic("#15161A", 0.7, 0.3), mt.galvanised("#6E7378", 0.8)], shade=True, sharp=38, parent=root))
    return out


def fittings(root, W, D, ev):
    """What collects on a front: meter box, blank alarm box, a dead coach lamp, a dish, cables, an air brick, hose tap."""
    fr = Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))
    B = Parts(31)
    B.box((1.86, 0.0, 0.62), (2.26, 0.042, 1.22), 0, 0.010, fr)                                   # the meter box and its door
    B.box((1.875, 0.042, 0.635), (2.245, 0.050, 1.205), 0, 0.006, fr)
    B.rod(fr(2.205, 0.050, 0.92), fr(2.205, 0.058, 0.92), 0.011, None, 3, 12)
    for p, q in ((fr(1.93, 0.02, 0.60), fr(1.93, 0.02, 0.05)),):
        B.rod(p, q, 0.016, None, 1, 10)
    B.box((2.02, 0.0, 4.06), (2.30, 0.060, 4.40), 2, 0.030, fr)                                   # an alarm box with nothing on it
    q = fr(1.72, 0.0, 1.98)                                                                       # the lamp by the door: off
    B.box((1.685, 0.0, 1.90), (1.755, 0.018, 2.06), 1, 0.006, fr)
    B.rod(fr(1.72, 0.018, 2.00), fr(1.72, 0.085, 2.03), 0.009, None, 1, 10)
    B.rod(fr(1.72, 0.085, 2.055), fr(1.72, 0.085, 2.075), 0.062, 0.020, 1, 6)
    B.rod(fr(1.72, 0.085, 1.905), fr(1.72, 0.085, 2.055), 0.040, 0.058, 4, 6)
    B.rod(fr(1.72, 0.085, 1.890), fr(1.72, 0.085, 1.905), 0.030, 0.042, 1, 6)
    for u in (3.0, 4.6):                                                                          # air bricks
        for i in range(5):
            for j in range(2):
                B.box((u + 0.012 + i * 0.041, -0.004, 0.160 + j * 0.030), (u + 0.036 + i * 0.041, 0.001, 0.178 + j * 0.030), 5, 0.001, fr)
    # a cable run clipped to the wall, sagging between its clips, up to the eaves
    pts = [fr(0.36, 0.008, z) + np.array((0.004 * math.sin(z * 9), 0, 0)) for z in np.linspace(0.3, ev - 0.05, 60)]
    g.tube("cable", np.array(pts), 0.0035, mt.plastic("#1A1A1C", 0.6, 0.2), parent=root)
    pts = [fr(0.36 + (2.02 - 0.36) * t, 0.008, 4.80 - 0.012 * math.sin(t * math.pi * 4) ** 2) for t in np.linspace(0, 1, 50)] + [fr(2.10, 0.008, z) for z in np.linspace(4.79, 4.42, 8)]
    g.tube("cable", np.array(pts), 0.003, mt.plastic("#1A1A1C", 0.6, 0.2), parent=root)
    o = B.obj("fittings", [mt.upvc("#B9B4A4"), mt.metal_painted("#15171A", 0.45), mt.plastic("#C9CBC6", 0.4, 0.5), mt.galvanised(), mt.obscure(), mt.dark(0.002)], shade=True, sharp=32, parent=root)
    # the dish, high on the party wall side, looking up over the roofs
    a, r = np.linspace(0, 2 * math.pi, 48, endpoint=False), np.linspace(0.001, 1, 10)
    A, Rr = np.meshgrid(a, r, indexing="ij")
    P = np.stack([0.215 * Rr * np.cos(A), 0.055 * Rr ** 2 - 0.055, 0.245 * Rr * np.sin(A)], -1)
    N = g.grid_normals(P, True)
    d = g.Sheet(P.reshape(-1, 3), N.reshape(-1, 3), g.grid_quads(48, 10, True)).obj("dish", mt.galvanised("#8A8E92", 0.3), parent=root)
    d.location = (5.45, -0.34, 4.62)
    d.rotation_euler = (math.radians(-24), 0, math.radians(-28))
    Bd = Parts(8)
    c = np.array(d.location)
    Bd.rod((5.45, 0.0, 4.50), (5.45, -0.24, 4.50), 0.016, None, 0, 12)
    Bd.rod((5.45, -0.24, 4.49), (5.45, -0.28, 4.66), 0.014, None, 0, 12)
    Bd.beam(c + (-0.02, -0.02, -0.20), c + (-0.17, -0.36, -0.05), 0.018, 0.018, 0)
    Bd.rod(c + (-0.17, -0.36, -0.05), c + (-0.13, -0.28, -0.03), 0.026, 0.020, 1, 16)
    Bd.boxes([(5.45, -0.012, 4.50)], [(0.05, 0.012, 0.08)], 0)
    Bd.obj("dish_arm", [mt.galvanised(), mt.plastic("#B9BCB8", 0.4, 0.4)], shade=True, parent=root)
    return o
