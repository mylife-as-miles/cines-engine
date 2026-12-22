"""The cast's haircuts as growth recipes: where hair grows on the scalp, which way it is combed, how long it is and
how high it stands. numpy only and no Epic data in it: everything here is authored on the editor's mean scalp, read
from $HAIR_OUT/scalp_radius.json (written by "node hair_editor.cjs scalp"; outside Git).

    $BPY -I hair/design.py <character> <out.bin>      write the 480 guides + 20000 strands the editor imports

Beyond Engine reads that as an ordinary strand hairstyle (hair_editor.cjs applies it), binds every root to the
character's own scalp, settles it on the body and takes edits (GroomLab, brushes). hair.py uses the same functions
again in Blender for the hairline, the parting side and the lengths of the full-density strands.

Frame: the editor's head-local millimetres about the scalp centre: +x the character's left, +y up, +z the nose.
The mean scalp there is close to an ellipsoid of radii 84 x 111 x 105 mm.
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AX = np.array([84.0, 111.0, 105.0])
N = 24                      # points on every editor guide
GUIDES, FIBERS = 480, 20000


def spec(cid):
    return json.load(open(os.path.join(HERE, cid + ".json")))


# ------------------------------------------------------------------------------------------------ small maths
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Skull:
    """The scalp as a radius by direction. Beyond Engine's own mean scalp (hair_editor.cjs scalp) when that file is
    there, else the plain ellipsoid, on a 2 degree grid with smooth normals."""

    def __init__(self):
        path = os.path.join(os.environ.get("HAIR_OUT", "/home/user/BeyondEngine/Projects/521-cast/hair"),
                            "scalp_radius.json")
        self.na, self.ne, self.e0 = 180, 91, -1.15
        az = -np.pi + np.arange(self.na) * 2 * np.pi / self.na
        el = self.e0 + np.arange(self.ne) * (np.pi / 2 - self.e0) / (self.ne - 1)
        A, E = np.meshgrid(az, el)
        d = np.stack([np.cos(E) * np.sin(A), np.sin(E), np.cos(E) * np.cos(A)], -1)
        if os.path.exists(path):
            r = np.array(json.load(open(path))["mm"], float).reshape(self.ne, self.na)
        else:
            r = 1 / np.linalg.norm(d / AX, axis=-1)
        r[-1] = r[-1].mean()
        for _ in range(3):
            up, dn = np.vstack([r[1:], r[-1:]]), np.vstack([r[:1], r[:-1]])
            r = 0.4 * r + 0.15 * (np.roll(r, 1, 1) + np.roll(r, -1, 1) + up + dn)
        P = d * r[..., None]
        ta = np.roll(P, -1, 1) - np.roll(P, 1, 1)
        te = np.gradient(P, axis=0)
        n = np.cross(ta, te)
        n = n * np.sign(np.sum(n * P, -1, keepdims=True) + 1e-12)
        n[-1] = [0, 1, 0]
        n[-2] = n[-2] / np.maximum(np.linalg.norm(n[-2], axis=-1, keepdims=True), 1e-9)
        n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        n[-1] = [0, 1, 0]
        self.r, self.n = r, n

    def _at(self, p, grid):
        a = (np.arctan2(p[..., 0], p[..., 2]) + np.pi) / (2 * np.pi) * self.na
        e = np.arctan2(p[..., 1], np.hypot(p[..., 0], p[..., 2]))
        e = np.clip((e - self.e0) / (np.pi / 2 - self.e0) * (self.ne - 1), 0, self.ne - 1.0001)
        i, j = np.floor(a).astype(int), np.floor(e).astype(int)
        u, v = a - i, e - j
        i0, i1 = i % self.na, (i + 1) % self.na
        if grid.ndim == 3:
            u, v = u[..., None], v[..., None]
        return (grid[j, i0] * (1 - u) + grid[j, i1] * u) * (1 - v) + (grid[j + 1, i0] * (1 - u) + grid[j + 1, i1] * u) * v

    def radius(self, p):
        return self._at(p, self.r)

    def normal(self, p):
        return unit(self._at(p, self.n))


_skull = None


def skull():
    global _skull
    _skull = _skull or Skull()
    return _skull


def on_scalp(p):
    """The point of the scalp straight below or above p (seen from the scalp centre)."""
    return unit(p) * skull().radius(p)[..., None]


def height(p):
    return np.linalg.norm(p, axis=-1) - skull().radius(p)


def normal(p):
    return skull().normal(p)


def tangent(d, n):
    return d - n * np.sum(d * n, axis=-1, keepdims=True)


def angles(p):
    return np.arctan2(p[..., 0], p[..., 2]), np.arctan2(p[..., 1], np.hypot(p[..., 0], p[..., 2]))


def from_angles(az, el):
    d = np.stack([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)], -1)
    return on_scalp(d)


def noise3(p, scale, seed=0):
    """Smooth value noise in -1..1 (a few sines at unrelated angles: cheap and seamless)."""
    r = np.random.default_rng(seed)
    out = 0
    for i in range(6):
        k = unit(r.normal(size=3)) * (1 + 0.35 * i) / scale
        out = out + np.sin(p @ k * 2 * np.pi + r.uniform(0, 6.28)) / (1 + 0.3 * i)
    return out / 3.0


# ------------------------------------------------------------------------------------------------ hairline
def hairline_curve(s):
    """The hairline as points on the scalp, from the spec's knots [degrees round from the face, degrees above the
    ear level] for one side, mirrored, with small natural irregularities."""
    k = np.radians(np.array(s["hairline"], float))
    az, el = [], []
    for (a0, e0), (a1, e1) in zip(k[:-1], k[1:]):
        m = max(2, int(np.hypot(a1 - a0, e1 - e0) / 0.012))
        t = np.linspace(0, 1, m, endpoint=False)
        az.append(a0 + (a1 - a0) * t)
        el.append(e0 + (e1 - e0) * t)
    az, el = np.append(np.concatenate(az), k[-1, 0]), np.append(np.concatenate(el), k[-1, 1])
    # soften the corners
    for _ in range(int(s.get("hairline_soft", 6))):
        az[1:-1] = az[1:-1] * 0.5 + (az[:-2] + az[2:]) * 0.25
        el[1:-1] = el[1:-1] * 0.5 + (el[:-2] + el[2:]) * 0.25
    return az, el


class Hairline:
    def __init__(self, s):
        self.s = s
        az, el = hairline_curve(s)
        self.az, self.el = az, el
        self.poly = np.concatenate([np.stack([az, el], 1), np.stack([-az[::-1], el[::-1]], 1)])
        self.curve = np.concatenate([from_angles(az, el), from_angles(-az, el)])

    def edge(self, p):
        """Signed distance in mm from the hairline along the scalp: positive where hair grows."""
        p = np.atleast_2d(p)
        q = on_scalp(p)
        a, e = angles(q)
        a = np.abs(a)
        inside = np.zeros(len(q), bool)
        # the curve may fold back over the ear: count crossings of the ray going down from the point
        A, E = self.az, self.el
        cross = np.zeros(len(q), int)
        for i in range(len(A) - 1):
            a0, a1 = A[i], A[i + 1]
            hit = (a >= min(a0, a1)) & (a < max(a0, a1))
            if hit.any():
                ee = E[i] + (E[i + 1] - E[i]) * (a[hit] - a0) / (a1 - a0)
                cross[hit] += (ee < e[hit]).astype(int)
        inside = cross % 2 == 1
        d = np.full(len(q), 1e9)
        for i in range(0, len(q), 4096):
            dd = np.linalg.norm(q[i:i + 4096, None] - self.curve[None], axis=2)
            d[i:i + 4096] = dd.min(1)
        return np.where(inside, d, -d)


def part_x(s, z):
    """x of the parting at depth z."""
    p = s["part"]
    return p["front_x"] + (p["back_x"] - p["front_x"]) * smooth(95, p["end_z"], z)


def side_of(s, p):
    """+1 / -1: which side of the parting a root lies on (0 behind the crown whorl, where there is none)."""
    q = on_scalp(p)
    side = np.where(q[:, 0] > part_x(s, q[:, 2]), 1, -1)
    return np.where(q[:, 2] < s["part"]["end_z"] - 6, 0, side)


# ------------------------------------------------------------------------------------------------ short cuts
def short_length(s, p):
    """Clipped length in mm: longest on top, tapering down the sides and back to the hairline."""
    L = s["length"]
    q = on_scalp(p)
    a, _ = angles(q)
    a = np.abs(a)
    y, z = q[:, 1], q[:, 2]
    ridge = L.get("ridge_y", 58)
    top = L["crown"] + (L["top"] - L["crown"]) * smooth(-55, 5, z)
    top = top + (L["front"] - L["top"]) * smooth(45, 88, z)
    # the taper: from the hairline height at the side or the back up to the ridge
    low = np.interp(a, np.radians([60, 95, 125, 180]), [L.get("low_side", -14)] * 2 + [L.get("low_back", -62), L.get("low_nape", -80)])
    bottom = np.interp(a, np.radians([70, 110, 150]), [L["burn"], L["ear"], L["nape"]])
    t = np.clip((y - low) / (ridge - low), 0, 1)
    side = bottom + (L["side"] - bottom) * t ** L.get("taper_power", 1.35)
    # the top reaches further down at the front, where there is no side above the temple
    r0 = ridge - 14 * smooth(40, 80, z)
    w = smooth(r0 - 6, r0 + L.get("blend", 24), y)
    out = side * (1 - w) + top * w
    # the back is one long grade from the crown to the neck: no weight line, no ledge
    bk = smooth(2, -44, z) * smooth(np.radians(95), np.radians(140), a)
    u = np.clip((y - low) / (L.get("grade_top", 88) - low), 0, 1)
    grade = L["nape"] + (L["crown"] - L["nape"]) * u ** L.get("grade_power", 1.5)
    out = out * (1 - bk) + grade * bk
    # short round the ears
    ear = np.exp(-(((z + 6) / 30) ** 2 + ((y - 2) / 26) ** 2)) * (np.abs(q[:, 0]) > 55)
    return out * (1 - 0.55 * ear) + L["ear"] * 0.55 * ear


def short_flow(s, q):
    """Comb direction (tangent) at scalp points q."""
    f = s["flow"]
    n = normal(q)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    px = part_x(s, z)
    e = lambda v: np.broadcast_to(np.array(v, float), q.shape)  # noqa: E731
    sg = np.sign(x)[:, None]
    # over the top, away from the parting; it starts across and turns back and down
    far = np.clip((px - x) / 80.0, 0, 1)[:, None]
    over = e(f["over_near"]) * (1 - far) + e(f["over_far"]) * far
    near_side = e(f["near_side"])
    right = smooth(-3, 3, px - x)[:, None]
    fr = smooth(48, 84, z)[:, None]         # the front rows go up off the forehead before they turn
    over = over * (1 - fr) + (e(f["front_near"]) * (1 - far) + e(f["front_far"]) * far) * fr
    near_side = near_side * (1 - fr) + e(f["front_other"]) * fr
    top = over * right + near_side * (1 - right)
    side = e([0.0, -1.0, 0.0]) + e([0, 0, 1.0]) * f["side_z"] + sg * e([0.12, 0, 0])
    te = smooth(0, 52, z)[:, None]          # the temples are combed back, not down
    side = side * (1 - te) + e(f["temple"]) * te
    w = np.array(s["whorl"], float)
    back = unit(tangent(q - w, n)) * 0.9 + e([0, -0.9, 0])
    if "swirl" in f:                       # the crown turns a little round the whorl
        back = back + np.cross(n, unit(tangent(q - w, n))) * f["swirl"] * np.exp(-np.linalg.norm(q - w, axis=1) / 40)[:, None]
    ridge = s["length"].get("ridge_y", 58)
    ws = smooth(ridge + 16, ridge - 12, y)[:, None]
    wb = smooth(w[2] + 28, w[2] - 14, z)[:, None]
    d = top * (1 - ws) + side * ws
    d = d * (1 - wb) + back * wb
    return unit(tangent(d, n))


def short_paths(s, roots, rng, vary=1.0, K=36):
    root = on_scalp(roots)
    m = len(root)
    q = root.copy()
    # scissors leave the ends uneven, more so where the hair is graded into the neck
    uneven = s.get("length_vary", 0.07) + 0.12 * smooth(20, -50, root[:, 2])
    L = short_length(s, root) * np.maximum(0.35, 1 + vary * rng.normal(0, 1, m) * uneven)
    b = s["body"]
    y, z = root[:, 1], root[:, 2]
    ridge = s["length"].get("ridge_y", 58)
    topw = smooth(ridge - 8, ridge + 22, y)
    topw = topw + (smooth(-20, 100, y) ** 1.3 - topw) * smooth(0, -45, z)       # the body, too, fades down the back
    frontw = smooth(35, 85, z) * topw
    sat = b["side"] + (b["top"] - b["side"]) * topw + (b["front"] - b["top"]) * frontw
    sat = np.minimum(sat, 0.55 * L) * (1 + vary * rng.normal(0, 0.18, m))
    rise = np.radians(b["rise"]) * (1 + vary * rng.normal(0, 0.12, m))
    lam = np.maximum(sat / np.tan(np.clip(rise, 0.15, 1.35)), 0.6)
    ds = L / (K - 1)
    out = np.zeros((m, K, 3))
    out[:, 0] = root
    d = short_flow(s, q)
    for k in range(1, K):
        t = short_flow(s, on_scalp(q))
        d = unit(d * 0.6 + t * 0.4)
        run = ds * np.where(k * ds < lam, np.cos(rise * np.exp(-k * ds / lam)), 1)
        q = on_scalp(q + tangent(d, normal(q)) * run[:, None])
        h = sat * (1 - np.exp(-k * ds / lam)) * (1 - b.get("tip_drop", 0.12) * smooth(0.6, 1, k / (K - 1)))
        out[:, k] = q + normal(q) * h[:, None]
    return out


# ------------------------------------------------------------------------------------------------ long hair
def nearest_part(s, q):
    """The parting is a line over the top from the hairline to the whorl; the nearest point of it to q."""
    w = np.array(s["whorl"], float)
    z = np.linspace(96, w[2], 40)
    line = np.stack([part_x(s, z), 0 * z, z], 1)
    line[:, 1] = AX[1] * np.sqrt(np.maximum(0.02, 1 - (line[:, 0] / AX[0]) ** 2 - (line[:, 2] / AX[2]) ** 2))
    line = on_scalp(line)
    d = np.linalg.norm(q[:, None] - line[None], axis=2)
    i = d.argmin(1)
    return line[i], d[np.arange(len(q)), i]


def long_flow(s, p, side):
    f = s["flow"]
    q = on_scalp(p)
    n = normal(q)
    near, dist = nearest_part(s, q)
    away = tangent(q - near, n)
    # right on the parting the direction is decided by the side it belongs to
    away = unit(away + (side[:, None] * np.array([1.0, 0, 0]) * 3.0))
    grav = tangent(np.broadcast_to(np.array([0, -1.0, 0]), q.shape), n)
    k = np.exp(-dist / f.get("part_reach", 45))[:, None]
    back = tangent(np.broadcast_to(np.array([0, 0, -1.0]), q.shape), n) * \
        (f.get("back", 0.35) * smooth(-10, 60, q[:, 2]))[:, None]
    return unit(away * (0.25 + k) + grav * (1.2 - 0.6 * k) + back)


def layer_of(s, root):
    """0 for the lowest hair at the nape and over the ears, 1 for the hair at the parting: what lies on top."""
    y = on_scalp(root)[:, 1]
    return smooth(-75, 108, y)


def long_paths(s, roots, rng, vary=1.0, side=None):
    root = on_scalp(roots)
    m = len(root)
    side = side_of(s, root) if side is None else side
    b, L = s["body"], s["length"]
    a, _ = angles(root)
    lay = layer_of(s, root)
    end = np.interp(np.abs(a), np.radians([0, 60, 120, 180]), [L["end_front"], L["end_side"], L["end_back"], L["end_back"]])
    end = end + L.get("layers", 0) * lay + vary * rng.normal(0, L.get("jitter", 9), m)
    sat = b["low"] + (b["high"] - b["low"]) * lay * (1 + vary * rng.normal(0, 0.12, m))
    step, K = 4.0, 170
    p = root.copy()
    d = long_flow(s, p, side)
    pts = [p.copy()]
    done = np.zeros(m, bool)
    for k in range(1, K):
        run = k * step
        n = normal(p)
        on = smooth(-46, -14, p[:, 1])[:, None] * smooth(-0.32, 0.02, n[:, 1])[:, None]
        t = unit(long_flow(s, p, side) * on + np.array([0, -1.0, 0]) * (1.02 - on))
        d = unit(d * 0.72 + t * 0.28)
        q = p + d * step
        want = sat * (1 - np.exp(-run / b["rise_mm"]))
        h = height(q)
        low = h < want
        q = np.where(low[:, None], on_scalp(q) + normal(on_scalp(q)) * want[:, None], q)
        # keep off the neck: a plain cylinder under the skull
        ny = smooth(-55, -95, q[:, 1])
        c = np.stack([q[:, 0] / 58, (q[:, 2] + 22) / 62], 1)
        r = np.linalg.norm(c, axis=1)
        push = np.where(r < 1.0 + sat / 70, (1.0 + sat / 70) / np.maximum(r, 0.2), 1) * ny + (1 - ny)
        q = np.stack([q[:, 0] * push, q[:, 1], (q[:, 2] + 22) * push - 22], 1)
        q = np.where(done[:, None], p, q)
        done |= q[:, 1] < end
        pts.append(q.copy())
        p = q
    return np.stack(pts, 1)


# ------------------------------------------------------------------------------------------------ gathered hair
def gathered_paths(s, roots, rng, vary=1.0):
    """Hair combed back tight to a tie at the nape. Returns (scalp part, m x 13 x 3; free part, m x 11 x 3)."""
    root = on_scalp(roots)
    m = len(root)
    tie, b, f = np.array(s["tie"]["at"], float), s["body"], s["flow"]
    p = root.copy()
    back = np.array([0, f.get("back_y", 0.0), -1.0])
    d = unit(tangent(np.broadcast_to(back, p.shape), normal(p)) * smooth(-70, 10, p[:, 2])[:, None] +
             tangent(tie - p, normal(p)) / 60)
    pts, step = [p.copy()], 3.0
    arrived = np.zeros(m, bool)
    stop = f.get("gather_mm", 30)
    for k in range(1, 170):
        n = normal(p)
        w = smooth(f.get("turn_from", 5), f.get("turn_to", -60), p[:, 2])[:, None]
        to_tie = unit(tangent(tie - p, n))
        t = tangent(np.broadcast_to(back, p.shape), n) * (1 - w) + to_tie * (0.25 + w)
        # pass over the ear, never across it
        ear = np.exp(-((p[:, 2] + 8) / 26) ** 2) * np.exp(-((p[:, 1] - 2) / 24) ** 2) * (np.abs(p[:, 0]) > 55)
        t = t + (np.array([0, 1.0, 0]) * f.get("ear_lift", 1.3)) * ear[:, None]
        d = unit(d * 0.7 + unit(t) * 0.3)
        q = p + tangent(d, n) * step
        h = b["low"] + b["pile"] * k * step + vary * 0
        h = h * (1 - np.exp(-k * step / b["rise_mm"]))
        s0 = on_scalp(q)
        q = s0 + normal(s0) * h[:, None] if np.ndim(h) else s0 + normal(s0) * h
        near = np.linalg.norm(q - tie, axis=1) < stop + 14
        q = np.where(arrived[:, None], p, q)
        arrived |= near
        pts.append(q.copy())
        p = q
        if arrived.all():
            break
    P = np.stack(pts, 1)
    # into the tie: a soft turn onto a disc across the bundle, each strand on its own side
    o = p - tie
    o[:, 2] = 0
    ang = np.arctan2(o[:, 1], o[:, 0])
    rr = s["tie"]["radius"] * np.sqrt(rng.random(m)) * (0.55 + 0.45 * vary)
    hold = tie + np.stack([np.cos(ang) * rr, np.sin(ang) * rr * 0.9, 0 * rr], 1)
    out = []
    for i in range(m):
        path = P[i]
        keep = np.r_[True, np.linalg.norm(np.diff(path, axis=0), axis=1) > 0.3]
        path = path[keep]
        end = path[-1]
        d0 = unit(path[-1] - path[max(0, len(path) - 4)])
        gap = np.linalg.norm(hold[i] - end)
        c1 = end + d0 * gap * 0.45
        c2 = hold[i] + np.array([0, 0.25, 0.55]) * gap * 0.3
        t = np.linspace(0.12, 1, 9)[:, None]
        bez = (1 - t) ** 3 * end + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * hold[i]
        out.append(np.concatenate([path, bez]))
    scalp = np.stack([resample(x[None], 13)[0] for x in out])
    if s["tie"]["kind"] == "bun":
        free = bun_paths(s, hold, rng, 11, vary)
    else:
        free = tail_paths(s, hold, rng, vary)
    return scalp, free


def tail_line(s, n):
    """The middle of a ponytail from the tie: out and back, then down. n x 3, mm."""
    T, tie = s["tail"], np.array(s["tie"]["at"], float)
    u = np.linspace(0, 1, n)
    y = -T["length"] * u + T["arc"] * np.sin(np.pi * np.minimum(1, u * 1.6)) * (1 - u)
    z = -T["out"] * np.sin(np.pi * 0.5 * np.minimum(1, u * 2.4)) * (1 - 0.45 * u)
    return tie + np.stack([0 * u, y, z], 1)


def bundle(s, line, x_axis, o, rng, vary=1.0):
    """Strands of a ponytail round its middle line. o: where each one passes through the tie (m x 2, unit disc)."""
    T, n, m = s["tail"], len(line), len(o)
    X = np.broadcast_to(unit(np.asarray(x_axis, float)), (n, 3))
    tan = unit(np.gradient(line, axis=0))
    X = unit(X - tan * np.sum(X * tan, 1, keepdims=True))
    Y = np.cross(tan, X)                                         # up at the tie, outward where the tail hangs
    Y = Y * np.sign(Y[0, 1] + 1e-9)
    f = 1 - vary * T.get("taper", 0.25) * rng.random(m) ** 1.2    # each strand's share of the length
    u = np.linspace(0, 1, n)[None] * f[:, None] * (n - 1)
    i = np.minimum(u.astype(int), n - 2)
    w = (u - i)[..., None]
    v = u / (n - 1)
    r = s["tie"]["radius"] * (1 + T["swell"] * smooth(0, 0.3, v)) * (1 - T.get("tip", 0.5) * smooth(0.45, 1, v))
    lerp = lambda A: A[i] * (1 - w) + A[i + 1] * w  # noqa: E731
    wander = 1 + 0.12 * vary * np.sin(6 * v + rng.uniform(0, 6.28, (m, 1)))
    return lerp(line) + lerp(X) * (o[:, :1] * r * wander)[..., None] + lerp(Y) * (o[:, 1:] * r * 0.8 / wander)[..., None]


def tail_paths(s, hold, rng, vary=1.0):
    o = (hold - np.array(s["tie"]["at"], float))[:, :2] / s["tie"]["radius"]
    return bundle(s, tail_line(s, 12), [1, 0, 0], o, rng, vary)[:, 1:]


def bun_paths(s, hold, rng, n=11, vary=1.0):
    """The free length twisted into a rope and coiled in on itself against the head, ending tucked in the middle."""
    B = s["bun"]
    tie = np.array(s["tie"]["at"], float)
    m = len(hold)
    o = (hold - tie)[:, :2] / s["tie"]["radius"]
    c = tie + np.array(B["offset"], float)
    if B.get("locks"):                                  # the rope is a few thick locks wound round each other
        k = int(B["locks"])
        g = np.floor((np.arctan2(o[:, 1], o[:, 0]) / (2 * np.pi) + 0.5) * k) % k
        at = 2 * np.pi * (g + 0.5) / k - np.pi
        size = 0.56 + 0.1 * np.sin(2.4 * g + 0.7)
        q, r = rng.uniform(0, 2 * np.pi, m), np.sqrt(rng.random(m)) * size
        o = 0.5 * np.stack([np.cos(at), np.sin(at)], 1) + np.stack([np.cos(q), np.sin(q)], 1) * r[:, None]
    # every hair strays a little from its lock, a few stray far
    far = np.where(rng.random(m) < B.get("loose", 0.03), 0.3, 0.05) * vary * rng.uniform(0.5, 1.3, m)
    f1, f2, p1, p2 = rng.uniform(2, 5, m), rng.uniform(2, 5, m), rng.uniform(0, 6.28, m), rng.uniform(0, 6.28, m)
    t = np.linspace(0, 1, n + 1)[1:]
    out = np.zeros((m, n, 3))
    lag = vary * rng.normal(0, 0.012, m)
    for j, u in enumerate(t):
        v = np.clip(u + lag * smooth(0, 0.3, u), 0, 1)
        a = np.pi / 2 + 2 * np.pi * B["turns"] * v
        R = B["coil"][0] + (B["coil"][1] - B["coil"][0]) * smooth(0, 1, v)
        rope = B["rope"] * (1 - 0.35 * v) * (1 + 0.05 * vary * np.sin(9 * v + o[:, 0] * 3))
        w = 2 * np.pi * B.get("twist", 1.3) * v
        dr, dz = o[:, 0] * np.cos(w) - o[:, 1] * np.sin(w), o[:, 0] * np.sin(w) + o[:, 1] * np.cos(w)
        dr = dr + far * np.sin(2 * np.pi * f1 * v + p1)
        dz = dz + far * np.sin(2 * np.pi * f2 * v + p2)
        rad = R + dr * rope
        p = c + np.stack([np.cos(a) * rad * B.get("wide", 1.08), np.sin(a) * rad,
                          -(B["out"][0] + (B["out"][1] - B["out"][0]) * v) - dz * rope * 0.9], 1)
        k = smooth(0, 0.13, u)
        out[:, j] = hold * (1 - k) + p * k
    return out


# ------------------------------------------------------------------------------------------------ curves
def resample(P, n, first=1.0):
    """P: m x K x 3 polylines to n points evenly along their length (first < 1 packs points toward the root)."""
    m, K, _ = P.shape
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    arc = np.concatenate([np.zeros((m, 1)), np.cumsum(seg, 1)], 1)
    t = np.linspace(0, 1, n)
    t = t * (first + (1 - first) * t)
    out = np.zeros((m, n, 3))
    for i in range(m):
        x = t * arc[i, -1]
        a = arc[i] + np.arange(K) * 1e-7
        for k in range(3):
            out[i, :, k] = np.interp(x, a, P[i, :, k])
    return out


def paths(s, roots, rng, vary=1.0):
    """The haircut's path for each root: m x 24 x 3."""
    if s["family"] == "short":
        return resample(short_paths(s, roots, rng, vary), N, 0.75)
    if s["family"] == "long":
        P = resample(long_paths(s, roots, rng, vary), N, 0.6)
        return wave(s, P, roots) if "wave" in s else P
    a, b = gathered_paths(s, roots, rng, vary)
    return np.concatenate([a, b], 1)


def wave(s, P, roots):
    """A soft wave that builds down the length; neighbouring hair keeps in step, so locks form."""
    W = s["wave"]
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    arc = np.concatenate([np.zeros((len(P), 1)), np.cumsum(seg, 1)], 1)
    q = on_scalp(roots)
    ph = 3.2 * noise3(q, W.get("patch", 85), 5) + np.sign(q[:, 0]) * 0.8
    amp = W["amplitude"] * smooth(W["from"], W["from"] + 130, arc) * (1 + 0.35 * noise3(q, 50, 8))[:, None]
    u = 2 * np.pi * arc / W["length"] + ph[:, None]
    T = unit(np.gradient(P, axis=1))
    out = unit(np.concatenate([P[:, :, :1], 0 * P[:, :, :1], P[:, :, 2:] + 5], 2))
    A = unit(np.cross(T, out))
    B = np.cross(A, T)
    return P + A * (amp * np.sin(u))[..., None] + B * (amp * 0.6 * np.cos(u))[..., None] * 0.8


def scatter(s, count, rng, margin=0.0, even=False):
    """Roots inside the hairline, uniform over the scalp's area; even: spread them apart (for the guides)."""
    line = Hairline(s)
    want = count * (14 if even else 1)
    got = []
    have = 0
    while have < want:
        d = unit(rng.normal(size=(want * 3, 3)))
        # area weight of the ellipsoid against the sphere
        w = np.linalg.norm(d / AX, axis=1) * np.prod(AX)
        q = d * AX
        q = q[rng.random(len(q)) < w / w.max()]
        q = q[line.edge(q) > margin]
        got.append(q)
        have += len(q)
    q = np.concatenate(got)[:want]
    if not even:
        return q
    keep = np.zeros(count, int)
    dist = np.linalg.norm(q - q[0], axis=1)
    for i in range(1, count):
        keep[i] = dist.argmax()
        dist = np.minimum(dist, np.linalg.norm(q - q[keep[i]], axis=1))
    return q[keep]


def zones(s, q):
    a, _ = angles(q)
    a = np.degrees(np.abs(a))
    y = q[:, 1]
    name = np.where(y > 62, "Top", np.where(a < 100, "Side", "Back"))
    name = np.where((y > 40) & (q[:, 2] > 62), "Front", name)
    name = np.where((a >= 118) & (y < -38), "Nape", name)
    lr = np.where(q[:, 0] - part_x(s, q[:, 2]) * (side_of(s, q) != 0) >= 0, " left", " right")
    return np.char.add(name.astype(str), lr)


def write(cid, out):
    s = spec(cid)
    rng = np.random.default_rng(s.get("seed", 21))
    g = scatter(s, GUIDES, rng, margin=1.5, even=True)
    G = paths(s, g, rng, 0.25)
    f = scatter(s, FIBERS, rng, margin=0.0)
    F = paths(s, f, rng, 1.0)
    z = zones(s, g)
    names = sorted(set(z.tolist()))
    lock = np.array([names.index(k) for k in z.tolist()], np.int32)
    sg, sf = side_of(s, g), side_of(s, f)
    link = np.zeros(FIBERS, np.uint16)
    for i in range(0, FIBERS, 2000):
        d = np.linalg.norm(f[i:i + 2000, None] - g[None], axis=2) + 40.0 * (sf[i:i + 2000, None] * sg[None] < 0)
        link[i:i + 2000] = d.argmin(1)
    origin = np.array([0, 1.61, 0.01])
    head = json.dumps({"names": names, "guides": GUIDES, "fibers": FIBERS}).encode()
    with open(out, "wb") as fh:
        fh.write(struct.pack("<I", len(head)))
        fh.write(head + b" " * (-len(head) % 4))
        fh.write((G / 1000 + origin).astype("<f4").tobytes())
        fh.write((F / 1000 + origin).astype("<f4").tobytes())
        fh.write(lock.astype("<i4").tobytes())
        fh.write(link.astype("<u2").tobytes())
    L = np.linalg.norm(np.diff(F, axis=1), axis=2).sum(1)
    print("DESIGN", cid, "guides", len(G), "fibers", len(F), "length mm min/median/max",
          np.round([L.min(), np.median(L), L.max()], 1), "groups", names)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--"]
    write(a[0], a[1])
