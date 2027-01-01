"""What belongs to certain hours of drive_night only: headlights coming in, the porch light, every window lit, a patrol car
and its light, the tape and the flowers of Christmas Eve, one far gold window. Only what the camera's hour needs is built
(see drive_night.NEEDS). Each maker returns the objects it made.
"""
import math

import bpy
import numpy as np

import drive_night_geo as g
import drive_night_house as hs
import drive_night_light as lt
import drive_night_mats as mt
import drive_night_street as st
from drive_night_geo import Noise, Parts, smooth
from drive_night_nodes import Mat, S, emitter

HOUSE = (-3.0, 0.0, 0.18)
PORCH = (0.93, 1.0, 0.90)                                  # a cold white bulb: gold is hers alone
POLICE = (0.020, 0.130, 1.0)
HEAD = (1.0, 0.80, 0.52)
NS = Noise(23)


# ---------------------------------------------------------------- lights with a pattern of their own
def beam(name, loc, toward, power, colour, cone, pattern=None, r=0.05):
    """A spot whose strength depends on where it looks: pattern(T, a, b) with a right and b up, both as tangents."""
    o = g.spot(name, loc, power, colour, toward, cone, 0.35, r)
    if pattern:
        li = o.data
        li.use_nodes = True
        nt = li.node_tree
        nt.nodes.clear()
        T = Mat.__new__(Mat)
        T.nt, T._c, T.m = nt, {}, li
        tc = T.n("ShaderNodeTexCoord")
        x, y, z = T.sep(S(T, tc.outputs["Normal"]))
        k = z.abs().max(0.02)
        em = T.n("ShaderNodeEmission")
        T.put(em.inputs["Strength"], pattern(T, x / k, y / k))
        em.inputs["Color"].default_value = (1, 1, 1, 1)
        out = T.n("ShaderNodeOutputLight")
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return o


def dipped(T, a, b):
    """A dipped headlamp: bright just under a sharp line that lifts to the kerb side, a soft pool below it."""
    line = (-a - 0.02).max(0.0) * 0.27 - 0.010
    cut = (b - line).ramp(-0.010, 0.007, 1.0, 0.0)
    u, v = a / 0.20, (b - line + 0.040) / 0.055
    hot = 1.0 / (1.0 + u * u + v * v) ** 1.3
    u, v = a / 0.55, (b + 0.12) / 0.20
    wide = 1.0 / (1.0 + u * u + v * v) ** 1.5
    return cut * (hot * 1.5 + wide * 0.42) + 0.006


def breath(core, wide, k=0.30, seed=0.0):
    """A warm light behind breathed-on glass: brightest in one soft place, a wide skirt round it that has died before the
    frame. core, wide: (half width, half height) at half strength, as tangents; k: how much of it is skirt. Nothing is left
    1.8 half widths of the skirt from the middle. No breath has a ruled outline: a slow noise shifts it."""
    def f(T, a, b):
        p = T.comb(a / wide[0], b / wide[1], seed)
        a, b = a + (T.noise(p, 1.15, 3, 0.55) - 0.5) * wide[0] * 0.75, b + (T.noise(T.vec("ADD", p, (7.3, 2.1, 0.0)), 1.15, 3, 0.55) - 0.5) * wide[1] * 0.75
        q1 = (a / core[0]) * (a / core[0]) + (b / core[1]) * (b / core[1])
        q2 = (a / wide[0]) * (a / wide[0]) + (b / wide[1]) * (b / wide[1])
        return (T.math("POWER", 2.0, -q1) * (1.0 - k) + T.math("POWER", 2.0, -q2) * k) * q2.sqrt().ramp(1.0, 1.8, 1.0, 0.0)
    return f


def window(half, bar=0.022, soft=0.021, dist=5.0, seed=0.0, lean=0.0):
    """The mirror image of one lit house window lying in breathed-on glass: upright, two panes and a top light with dark bars
    between them, its edges soft; drops and the tracks they have run break it up. half: half width and height on the glass (m)."""
    hw, hh = half
    def f(T, a, b):
        p = T.comb(a * dist, b * dist, seed)
        x = a * dist + b * dist * lean + (T.noise(p, 11.0, 3, 0.6) - 0.5) * 0.012
        y = b * dist + (T.noise(T.vec("ADD", p, (3.1, 7.7, 0.0)), 11.0, 3, 0.6) - 0.5) * 0.012
        edge = lambda q, h: (h - q.abs()).ramp(-soft, soft)
        line = lambda q: 1.0 - q.abs().ramp(bar * 0.5 - soft * 0.55, bar * 0.5 + soft * 0.55, 1.0, 0.0) * 0.94
        lit = edge(x, hw) * edge(y, hh) * line(x) * line(y - hh * 0.34)
        tone = (y / hh).ramp(-1.0, 1.0, 1.0, 0.74, False) * T.noise(p, 7.0, 3, 0.6).ramp(0.2, 0.8, 0.80, 1.12)         # the room is lit from a table, not from its ceiling
        run = None                                                                            # three drops have run down through it, each its own way
        for x0, top, wide in ((-0.60, 0.72, 0.0052), (0.22, 1.20, 0.0060), (0.71, 0.10, 0.0046)):
            way = (T.noise(T.comb(y * 9.0, x0 * 7.0, seed), 1.0, 2, 0.5) - 0.5) * 0.030 + (T.noise(T.comb(y * 46.0, x0 * 5.0, seed), 1.0, 1, 0.5) - 0.5) * 0.007
            q = (a * dist - x0 * hw - way).abs().ramp(wide * 0.45, wide * 1.35, 1.0, 0.0) * (y / hh).ramp(top - 0.10, top, 1.0, 0.0)
            run = q if run is None else run.max(q)
        d, c = T.vor(p, 95.0, ("Distance", "Color"))
        r, g_, _ = T.sep(c, rgb=True)
        bead = d.ramp(0.20, 0.34, 1.0, 0.0) * g_.under(0.34) * r.ramp(0, 1, 0.5, 1.0, False)
        return lit * tone * (1.0 - run * 0.86) * (1.0 - bead * 0.55) * 1.15
    return f


def turning(T, a, b):
    """A rotating lamp caught at one moment: a tall bright blade of light, soft at its sides."""
    u, v = a / 0.42, (b + 0.02) / 0.34
    return 1.3 / ((1.0 + u * u) ** 1.6 * (1.0 + v * v) ** 1.2) + 0.010


ARRIVAL = ((-3.6, -12.9, 30.0), (-2.2, -11.3, 50.0), (-1.2, -9.5, 70.0), (-0.80, -7.6, 86.0), (-0.64, -5.5, 93.0), (-0.60, -3.90, 90.0))


def headlights():
    """Six places along her way in, each in its own light group head0 .. head5: fade from one to the next, hold, out."""
    out = []
    for i, (x, y, hd) in enumerate(ARRIVAL):
        a = math.radians(hd)
        f, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        for sg in (-1, 1):
            p = np.array((x, y, float(st.ground(x, y)) + 0.66)) + f * 1.72 + s * sg * 0.56
            o = beam(f"head{i}", tuple(p), tuple(p + f * 10 - s * sg * 0.05 - (0, 0, 0.10)), 900, HEAD, 95, dipped, 0.045)
            lt.group(f"head{i}", o)
            out.append(o)
    return out


# ---------------------------------------------------------------- the house wakes
def porch():
    """The small lamp by the door, on."""
    c = np.array(HOUSE) + (1.72, -0.085, 1.98)
    o = g.lathe("porch_glow", [(0.0420, -0.074), (0.0612, 0.074)], emitter("porch glow", PORCH, 26.0), 24, tuple(c))
    o.visible_shadow = o.visible_diffuse = False
    p = g.point("porch_light", tuple(c), 26.0, PORCH, 0.034)
    lt.group("porch", o, p)
    return [o, p]


def inside():
    """Our half of the house with every lamp on: ceilings bright behind thin curtains, the door's glass alive."""
    fr = g.Frame(HOUSE, (1, 0, 0), (0, -1, 0))
    op = hs.openings(11.6, 0)
    out = []
    for nm, tone, power, folds, top in (("live", "#DFF2E4", 1.5, 15.0, 1.25), ("bed", "#E4F0F2", 1.2, 12.0, 1.35), ("box", "#E9F4EA", 1.9, 5.0, 1.15)):
        u0, u1, z0, z1 = op[nm]
        V = [fr(u0 - 0.05, -0.205, z0 - 0.02), fr(u1 + 0.05, -0.205, z0 - 0.02), fr(u1 + 0.05, -0.205, z1 + 0.05), fr(u0 - 0.05, -0.205, z1 + 0.05)]
        out.append(g.obj("inside_" + nm, g.mesh("inside", V, [(0, 1, 2, 3)], mats=mt.lit_curtain(tone, power, folds, top), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])))
    u0, u1, z0, z1 = op["door"]
    a, b = u0 + 0.005 + 0.063 + 0.105, u1 - 0.005 - 0.063 - 0.105
    Hh = (z1 - z0 - 0.01) - 0.063 - 0.030
    c = z0 + 0.005 + 0.030
    d0, d1 = c + Hh * 0.50, c + Hh - 0.115
    V = [fr(a, -0.0885, d0), fr(b, -0.0885, d0), fr(b, -0.0885, d1), fr(a, -0.0885, d1)]
    out.append(g.obj("inside_door", g.mesh("inside", V, [(0, 1, 2, 3)], mats=mt.lit_obscure(2.2), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])))
    for i, k in enumerate((3, 0, 1, 2)):                                                       # the hall first, then the room beside it, then upstairs: each can be switched on by itself
        lt.group(f"inside{i}", out[k])
    return out


# ---------------------------------------------------------------- the patrol car
def patrol(make, body, x, y, heading):
    """A plain marked car, squares of blue and yellow, no word on it. make(body, paint, x, y, heading, tag) copies a car."""
    c = make(body, mt.patrol_paint(), x, y, heading, "patrol")
    root = c.root
    B = Parts(77)
    z = 1.505
    B.boxes([(-0.30, 0.0, z + 0.014)], [(0.085, 0.50, 0.012)], 0, c=0.004)
    B.boxes([(-0.30, 0.0, z + 0.058)], [(0.125, 0.56, 0.034)], 1, c=0.020)
    B.boxes([(-0.30, 0.0, z + 0.058)], [(0.128, 0.13, 0.035)], 2, c=0.016)
    bar = B.obj("patrol_bar", [mt.plastic("#121316", 0.5, 0.3), mt.blue_lens(), mt.plastic("#0B0C0E", 0.25, 0.3)], shade=True, sharp=32, parent=root)
    obs = list(c.parts) + [bar]
    bpy.context.view_layer.update()
    M = np.array(root.matrix_world)
    p = M[:3, :3] @ np.array((-0.30, 0.0, z + 0.065)) + M[:3, 3]
    glow = Parts(78)
    for s in (-1, 1):
        glow.boxes([(-0.30, s * 0.36, z + 0.058)], [(0.1265, 0.15, 0.0345)], 0, c=0.020)
    gl = glow.obj("patrol_glow", emitter("patrol glow", POLICE, 26.0), shade=True, parent=root)
    gl.visible_diffuse = gl.visible_shadow = False
    lt.group("blue0", gl)
    obs.append(gl)
    for i in range(6):
        a = math.radians(90 - 60 * i)                                                     # blue0 looks at the house, then round by the east
        q = np.array((math.cos(a), math.sin(a), -0.03))
        for s in (-1, 1):
            o = beam(f"blue{i}", tuple(p + M[:3, :3] @ np.array((0, s * 0.36, 0.0))), tuple(p + q * 10), 2600, POLICE, 110, turning, 0.05)
            lt.group(f"blue{i}", o)
            obs.append(o)
    return obs


# ---------------------------------------------------------------- Christmas Eve
def tape(spans, width=0.075, seed=4):
    """Plain police tape, blue and white, nothing printed on it: it sags, twists over and shivers (shape key "air")."""
    rs = np.random.RandomState(seed)
    out = []
    for k, (a, b, drop) in enumerate(spans):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        n = int(L / 0.035) + 1
        t = np.linspace(0, 1, n)
        ends = 1 - np.minimum(1, np.minimum(t, 1 - t) * L / 0.5)

        def line(air):
            p = a + (b - a) * t[:, None]
            p[:, 2] -= drop * 4 * t * (1 - t) + 0.010 * np.sin(t * L * 2.3 + k)
            side = np.cross((b - a) / L, (0, 0, 1.0))
            p += side * (0.05 * np.sin(t * L * 1.1 + k * 2) * np.sin(math.pi * t) + air * np.sin(math.pi * t) * (0.16 + 0.07 * np.sin(t * L * 1.9 + 1)))[:, None]
            p[:, 2] += air * 0.06 * np.sin(math.pi * t) * np.sin(t * L * 1.4)
            th = 0.5 + 3.0 * (NS.at(t * L * 0.50 + k * 9, np.full(n, 3.0)) - 0.5) + 2.4 * smooth(0.55, 0.62, t) * (k % 2 == 0) + air * 0.8 * np.sin(t * L * 2.6)
            th = th * (1 - ends) + (math.pi / 2) * ends
            w = side[None] * np.cos(th)[:, None] + np.array((0, 0, 1.0))[None] * np.sin(th)[:, None]
            rows = [p + w * width * (v - 0.5) + np.cross(w, (b - a) / L) * 0.004 * math.sin(v * math.pi) for v in np.linspace(0, 1, 5)]
            return np.stack(rows, 1)
        P = line(0.0)
        uv = np.stack([np.repeat((t * L)[:, None], 5, 1), np.repeat(np.linspace(0, 1, 5)[None], n, 0)], -1)
        o = g.obj("tape", g.mesh("tape", P.reshape(-1, 3), g.grid_quads(n, 5), mats=mt.tape_cloth(), uv=uv.reshape(-1, 2), shade=True))
        o.shape_key_add(name="still")
        key = o.shape_key_add(name="air")
        key.data.foreach_set("co", line(1.0).astype(np.float32).ravel())
        key.value = 0.15
        out.append(o)
        for q in (a, b):                                                                   # the knot: a few turns, an end hanging
            m = 46
            s = np.linspace(0, 1, m)
            r = 0.062
            c = np.stack([q[0] + r * np.cos(s * 9), q[1] + r * np.sin(s * 9), q[2] + 0.03 * (s - 0.5) + rs.normal(0, 0.002, m)], 1)
            V = np.stack([c - (0, 0, width * 0.30), c + (0, 0, width * 0.30)], 1)
            uv = np.stack([np.repeat((s * 0.56)[:, None], 2, 1), np.repeat(np.array((0.0, 1.0))[None], m, 0)], -1)
            out.append(g.obj("tape_knot", g.mesh("tape_knot", V.reshape(-1, 3), g.grid_quads(m, 2), mats=mt.tape_cloth(), uv=uv.reshape(-1, 2), shade=True)))
            h = np.linspace(0, 1, 16)
            e = np.stack([q[0] + r + 0.03 * np.sin(h * 3), q[1] - r * 0.4 + 0.02 * h, q[2] - 0.30 * h], 1)
            V = np.stack([e - (0.5 * width, 0, 0), e + (0.5 * width, 0.02, 0)], 1)
            uv = np.stack([np.repeat((h * 0.3)[:, None], 2, 1), np.repeat(np.array((0.0, 1.0))[None], 16, 0)], -1)
            out.append(g.obj("tape_end", g.mesh("tape_end", V.reshape(-1, 3), g.grid_quads(16, 2), mats=mt.tape_cloth(), uv=uv.reshape(-1, 2), shade=True)))
    return out


def _bloom(B, c, axis, r, rs, m, rings=5):
    """One chrysanthemum: rings of narrow cupped petals round a tight heart."""
    ax = np.asarray(axis, float) / np.linalg.norm(axis)
    u = np.cross(ax, (0.3, 0.9, 0.2))
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    for k in range(rings):
        f = k / (rings - 1)
        n = int(9 + 13 * f)
        L, W = r * (0.34 + 0.72 * f), r * (0.16 + 0.10 * f)
        up = math.radians(82 - 74 * f)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n + rs.normal(0, 0.09)
            d = u * math.cos(a) + v * math.sin(a)
            e = up + rs.normal(0, 0.10)
            t = np.linspace(0, 1, 5)
            bend = e - 0.85 * t * (0.4 + 0.6 * f)
            p = np.zeros((5, 3)) + c + ax * (0.06 * r * (rings - k))
            step = L / 4
            for j in range(1, 5):
                p[j] = p[j - 1] + (d * math.cos(bend[j]) + ax * math.sin(bend[j])) * step
            s = np.cross(d, ax)
            w = W * np.array((0.30, 0.80, 1.0, 0.86, 0.24))[:, None] * 0.5
            lift = (ax * math.cos(e) - d * math.sin(e)) * W * 0.16
            V = np.stack([p - s * w + lift, p, p + s * w + lift], 1).reshape(-1, 3)
            uv = np.stack([np.repeat(t[:, None], 3, 1), np.repeat(np.array((0, 0.5, 1.0))[None], 5, 0)], -1)
            B.sheet(V, g.grid_quads(5, 3), m, rnd=(rs.uniform(), f, rs.uniform(), 0.0), uv=uv.reshape(-1, 2))


def flowers(x, y, z, yaw=0.0):
    """On the low wall: a pot of white and pale pink flowers, and a clear folder with a few cards that nobody can read."""
    rs = np.random.RandomState(12)
    out = []
    pot = g.lathe("flower_pot", [(0.001, 0.004), (0.060, 0.004), (0.062, 0.0), (0.066, 0.0), (0.083, 0.120), (0.090, 0.121), (0.093, 0.150), (0.086, 0.151), (0.080, 0.128), (0.001, 0.126)], [mt.plastic("#6E3B2C", 0.62, 0.3), mt.soil()], 56,
                  (x, y, z), mi=[0, 0, 0, 0, 0, 0, 0, 0, 1], sharp=40)
    out.append(pot)
    B = Parts(51)
    top = np.array((x, y, z + 0.13))
    for i in range(13):
        a, q = i * 2.399963 + rs.normal(0, 0.15), math.sqrt((i + 0.5) / 13)
        d = np.array((math.cos(a) * q, math.sin(a) * q, 0))
        c = top + d * 0.125 + (0, 0, 0.165 - 0.085 * q * q + rs.normal(0, 0.010))
        ax = d * 0.95 * q + (0, 0, 1.0) + rs.normal(0, 0.06, 3)
        _bloom(B, c, ax, rs.uniform(0.030, 0.041), rs, 0 if rs.uniform() < 0.62 else 1)
        m = top + d * 0.045 + (0, 0, 0.05)
        B.rod(top + d * 0.02, m, 0.0022, 0.0021, 2, 7)
        B.rod(m, c - np.asarray(ax) / np.linalg.norm(ax) * 0.004, 0.0021, 0.0020, 2, 7)
    for i in range(70):                                                                    # lobed leaves, overlapping, some hanging over the rim
        a, q = rs.uniform(0, 2 * math.pi), math.sqrt(rs.uniform(0.05, 1))
        d = np.array((math.cos(a), math.sin(a), 0))
        p = top + d * (0.030 + 0.085 * q) + (0, 0, rs.uniform(0.02, 0.135) - 0.075 * q)
        L, W = rs.uniform(0.045, 0.070), rs.uniform(0.024, 0.036)
        e = rs.uniform(-0.5, 0.7) - 0.5 * q
        t = np.linspace(0, 1, 9)
        wd = W * np.array((0.10, 0.55, 0.42, 0.90, 0.66, 1.0, 0.62, 0.55, 0.05)) * 0.5
        f = d * math.cos(e) + np.array((0, 0, math.sin(e)))
        s = np.cross(f, (0, 0, 1.0)) + rs.normal(0, 0.25, 3)
        s -= f * (s @ f)
        s /= np.linalg.norm(s)
        n = np.cross(s, f)
        mid = p + f * (L * t)[:, None] - n * (L * 0.35 * t ** 2)[:, None]
        V = np.stack([mid - s * wd[:, None] + n * (wd * 0.35)[:, None], mid, mid + s * wd[:, None] + n * (wd * 0.35)[:, None]], 1).reshape(-1, 3)
        B.sheet(V, g.grid_quads(9, 3), 3)
    out.append(B.obj("flowers", [mt.petal("#E9E4DC"), mt.petal("#D9A3AC"), mt.painted("#3C5A2C", 0.5, 0.0), mt.leaf("laurel")], shade=True, sharp=70))
    # the folder leans on the pot: cards, then the clear sleeve over them
    cy, sy = math.cos(yaw), math.sin(yaw)
    R = np.array(((cy, -sy, 0), (sy, cy, 0), (0, 0, 1.0)))
    lean = math.radians(66)
    M = R @ np.array(((1, 0, 0), (0, math.cos(lean), -math.sin(lean)), (0, math.sin(lean), math.cos(lean))))
    o0 = np.array((x, y, z)) + R @ np.array((0.215, -0.045, 0.004))
    C = Parts(52)
    for i, (a, b, w, h, tw) in enumerate(((-0.040, 0.118, 0.128, 0.178, 0.05), (0.036, 0.128, 0.120, 0.170, -0.07), (-0.006, 0.090, 0.148, 0.105, 0.02))):
        m = 9
        X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, m), np.linspace(-h / 2, h / 2, m), indexing="ij")
        Zc = 0.0022 + 0.0024 * i + 0.004 * (X / w) ** 2 * (1 if i % 2 else -1) + 0.004 * smooth(0, 1, (Y / h + 0.5)) * (i == 1)
        ct, sn = math.cos(tw), math.sin(tw)
        V = np.stack([a + X * ct - Y * sn, b + X * sn + Y * ct, Zc], -1).reshape(-1, 3)
        C.sheet(o0 + V @ M.T, g.grid_quads(m, m), i, uv=np.stack([X / w + 0.5, Y / h + 0.5], -1).reshape(-1, 2))
    out.append(C.obj("cards", [mt.card("#E8E1D0", 1), mt.card("#C7D3DC", 2), mt.card("#EEE9E2", 3)], shade=True, sharp=70))
    m, n = 40, 50
    X, Y = np.meshgrid(np.linspace(-0.118, 0.118, m), np.linspace(0.0, 0.312, n), indexing="ij")
    belly = (1 - (X / 0.118) ** 4) * (1 - ((Y - 0.156) / 0.156) ** 4)
    wr = 0.0045 * (NS.fbm(X * 16 + Y * 7, Y * 9, 3) - 0.5) + 0.0016 * np.sin((X * 0.8 + Y) * 62 + 3 * NS.at(X * 9, Y * 9))
    Zs = 0.0005 + 0.0085 * belly + wr * (0.25 + belly)
    V = np.stack([X, Y, Zs], -1).reshape(-1, 3) @ M.T + o0
    back = np.stack([X, Y, np.zeros_like(X) - 0.0008], -1).reshape(-1, 3) @ M.T + o0
    Q = g.grid_quads(m, n)
    out.append(g.obj("folder", g.mesh("folder", np.concatenate([V, back]), np.concatenate([Q, Q[:, ::-1] + m * n]), mats=mt.sleeve(), shade=True)))
    return out


# ---------------------------------------------------------------- far off
def far_window(x, y, heading):
    """One house beyond the gardens, dark, with one gold window upstairs."""
    before = set(bpy.data.objects)
    root, lit = hs.pair("far_gold", (x, y, 1.9), heading, seed=41, kind="brown", tile="grey", profile="pan", door=("#22252A", "#20324A"), lit={(0, "bed"): mt.lit_curtain("#FF9A3C", 5.0, 13.0, 0.8)})
    obs = [o for o in bpy.data.objects if o not in before]
    for c in lit.values():
        lt.group("far", c)
    return [o for o in obs if o.type != "EMPTY"]
