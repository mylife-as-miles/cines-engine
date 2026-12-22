"""Stage window_tiles: ordinary, worn windows at night, one from each seed, photographed straight on for gfx3/shots_windows.py
(v2-04-03b: thousands of windows in the snow; v2-09-02: the same windows in autumn, phones lighting up in dark rooms).
Every window is another house: its own wall, frame, curtain, lamp, and one or two plain things of the one who lived there.
Nobody is in any of them.

    bash gate.sh <bpy python> -I scenes/stages/window_tiles.py -- 0,1,5-8 [--pass snow|dry] [--size 1024] [--spp 20]

Written to out/stages/window_tiles as linear half floats (premultiplied alpha), one npz per window and pass set:
  wNN_snow.npz   front, night (the front in the blue of the night, one channel), mid, room     December
  wNN_dry.npz    front, night (no snow), midp, roomp (a phone alight in the dark room, one channel)   autumn
front and mid are T x T metres (mid stands MID metres behind the front), room is R x R metres, ROOM metres behind it.
No text, no numbers, no brands, no people. The signal's orange is used nowhere here: lamps are pale gold or paler.
Mesh and paint helpers come from lake_town_geo.py and lake_town_mats.py (read only).
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ((HERE, "..", "..", "..", "noir-kit"), (HERE, ".."), (HERE,)):
    sys.path.insert(0, os.path.join(*p))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import setkit as sk  # noqa: E402
import lake_town_geo as g  # noqa: E402
import lake_town_mats as mt  # noqa: E402
from lake_town_mats import _bump, _link, _maprange, _math, _mix, _n, _new, _noise, _world, _xyz, lin, tone  # noqa: E402

T, R, MID, ROOM = 2.6, 3.4, 0.13, 1.3
FR = g.Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))            # u right, d out of the wall, z up; the middle of the glass is (0, 0, 0)
GOLD, CREAM, WHITE, TUBE = (1.0, 0.74, 0.44), (1.0, 0.82, 0.58), (1.0, 0.90, 0.76), (0.86, 1.0, 0.86)
GLOW = []


# ------------------------------------------------------------------------------------------------ materials
def paint(name, c, rough=(0.5, 0.7), bump=0.2, cvar=0.16):
    return mt.pbr(name, lin(c) if isinstance(c, str) else c, rough=rough, cvar=cvar, nscale=6.0, bump=bump, bscale=70.0, spec=0.35)


def worn(name, c, axis="x", peel=0.35, dirt=0.55, fine=1.0, under="#5C544A"):
    """Old paint on wood: a tone per board, grain, runs of dirt, peeled in places down to grey wood."""
    m, nt, b = _new(name)
    o, c, u = _world(nt), lin(c), lin(under)
    col = _mix(nt, tone(nt), tuple(v * 0.78 for v in c), tuple(min(1, v * 1.08) for v in c))
    gr = _noise(nt, o, 42.0, 6.0, 0.62, mapping={"x": (0.05, 1, 1), "z": (1, 1, 0.05)}[axis])
    col = _mix(nt, _maprange(nt, gr, 0.54, 0.74, 0.0, 0.35), col, tuple(v * 0.55 for v in c))
    run = _noise(nt, o, 5.0, 5.0, 0.7, mapping=(2.4, 1.0, 0.15))
    col = _mix(nt, _maprange(nt, run, 0.46, 0.72, 0.0, dirt), col, tuple(v * 0.34 for v in c))
    p = _math(nt, "ADD", _noise(nt, o, 13.0 * fine, 8.0, 0.72), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", gr, 0.5), 0.35))
    k = _maprange(nt, p, 0.665 - 0.085 * peel, 0.69 - 0.085 * peel, 0.0, 1.0)
    col = _mix(nt, k, col, _mix(nt, gr, tuple(v * 0.35 for v in u), u))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, run, 0.3, 0.7, 0.5, 0.85), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    _bump(nt, b, _math(nt, "SUBTRACT", gr, _math(nt, "MULTIPLY", k, 0.9)), 0.4, 0.0026)
    return m


def plaster(name, c, bare="#6E5346"):
    m, nt, b = _new(name)
    o, c, u = _world(nt), lin(c), lin(bare)
    st = _noise(nt, o, 2.2, 6.0, 0.68, mapping=(2.4, 1.0, 0.45))
    col = _mix(nt, _maprange(nt, st, 0.35, 0.72, 0.0, 1.0), tuple(min(1, v * 1.1) for v in c), tuple(v * 0.42 for v in c))
    k = _maprange(nt, _noise(nt, o, 3.1, 8.0, 0.72), 0.615, 0.625, 0.0, 1.0)
    col = _mix(nt, k, col, u)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    h = _math(nt, "ADD", _noise(nt, o, 26.0, 5.0, 0.7), _math(nt, "MULTIPLY", _noise(nt, o, 130.0, 3.0, 0.7), 0.5))
    _bump(nt, b, _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", k, 0.8)), 0.75, 0.012)
    return m


def snow_mat():
    m, nt, b = _new("snow")
    o = _world(nt)
    _link(nt, _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 4.0), 0.35, 0.7, 0.0, 1.0), (0.80, 0.83, 0.90), (0.46, 0.48, 0.52)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.15
    _bump(nt, b, _noise(nt, o, 60.0, 5.0, 0.72), 0.6, 0.008)
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.82, 0.86, 0.92, 1)
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.18
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def film_mat(wet):
    """What years and a warm room leave on a pane: a thin grey film, damp rising from the lower edge."""
    m, nt, b = _new("film")
    nt.nodes.remove(b)
    x, y, _ = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["UV"])
    n = _math(nt, "SUBTRACT", _noise(nt, _world(nt), 8.0, 6.0, 0.68), 0.5)
    low = _maprange(nt, _math(nt, "ADD", y, _math(nt, "MULTIPLY", n, 1.3)), 0.0, 0.62, 0.17 * wet, 0.0, smooth=True)
    ed = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, 0.5)), 2.0)
    side = _maprange(nt, _math(nt, "ADD", ed, _math(nt, "MULTIPLY", n, 0.6)), 0.75, 1.2, 0.0, 0.09 * wet)
    f = _math(nt, "ADD", _math(nt, "ADD", low, side), _maprange(nt, n, -0.2, 0.25, 0.010, 0.040))
    tl, df, tr = _n(nt, "ShaderNodeBsdfTranslucent"), _n(nt, "ShaderNodeBsdfDiffuse"), _n(nt, "ShaderNodeBsdfTransparent")
    tl.inputs["Color"].default_value = df.inputs["Color"].default_value = (0.70, 0.74, 0.78, 1)
    a, c = _n(nt, "ShaderNodeMixShader"), _n(nt, "ShaderNodeMixShader")
    a.inputs[0].default_value = 0.45
    _link(nt, tl.outputs[0], a.inputs[1])
    _link(nt, df.outputs[0], a.inputs[2])
    _link(nt, f, c.inputs[0])
    _link(nt, tr.outputs[0], c.inputs[1])
    _link(nt, a.outputs[0], c.inputs[2])
    _link(nt, c.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def cloth(name, c, pat=None, c2="#D8D0C0", through=0.5):
    """Old curtain cloth with the lamp behind it: faded in streaks. pat: stripe, check, flowers (faint)."""
    m, nt, b = _new(name)
    nt.nodes.remove(b)
    uv = _n(nt, "ShaderNodeTexCoord").outputs["UV"]
    u, v, _ = _xyz(nt, uv)
    a, c2 = lin(c), lin(c2)

    def wave(q, period, duty):
        f = _math(nt, "FRACT", _math(nt, "DIVIDE", q, period))
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", f, 0.5)), duty / 2 - 0.03, duty / 2 + 0.03, 0.7, 0.0)
    fade = _maprange(nt, _noise(nt, uv, 3.0, 5.0, 0.65, mapping=(3.0, 0.5, 1.0)), 0.3, 0.7, 0.0, 1.0)
    col = _mix(nt, fade, tuple(x * 0.72 for x in a), tuple(min(1, x * 1.12) for x in a))
    if pat == "stripe":
        col = _mix(nt, wave(u, 0.085, 0.36), col, c2)
    elif pat == "check":
        col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "ADD", wave(u, 0.07, 0.5), wave(v, 0.07, 0.5)), 0.5), col, c2)
    elif pat == "flowers":
        n = _n(nt, "ShaderNodeTexVoronoi")
        n.inputs["Scale"].default_value = 9.0
        _link(nt, uv, n.inputs["Vector"])
        col = _mix(nt, _maprange(nt, n.outputs["Distance"], 0.24, 0.40, 0.6, 0.0), col, c2)
    tl, df = _n(nt, "ShaderNodeBsdfTranslucent"), _n(nt, "ShaderNodeBsdfDiffuse")
    _link(nt, col, tl.inputs["Color"])
    _link(nt, col, df.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 1 - min(through, 0.8)
    _link(nt, tl.outputs[0], mx.inputs[1])
    _link(nt, df.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if through > 0.8:                                             # a net: the room shows through the weave
        tr, m2 = _n(nt, "ShaderNodeBsdfTransparent"), _n(nt, "ShaderNodeMixShader")
        m2.inputs[0].default_value = 0.36
        _link(nt, out, m2.inputs[1])
        _link(nt, tr.outputs[0], m2.inputs[2])
        out = m2.outputs[0]
    _link(nt, out, nt.nodes["Material Output"].inputs["Surface"])
    return m


def glow(name, c, k):
    m = mt.emit(name, c, k, sampling="NONE")
    GLOW.append((next(n for n in m.node_tree.nodes if n.type == "EMISSION"), k))
    return m


# ------------------------------------------------------------------------------------------------ the front
def drift(name, x0, x1, d0, d1, z, h, m, rs, ends=0.05, prof=None):
    """Old snow lying on a ledge: uneven, gone in places, thin at the ends."""
    nu, nv = max(10, int((x1 - x0) / 0.02)), 10
    U, Q = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)
    ph = rs.uniform(0, 6.3, 6)
    X = x0 + (x1 - x0) * U
    n = 0.72 + 0.34 * np.sin(X * 4.3 + ph[0]) + 0.20 * np.sin(X * 10.7 + ph[1]) + 0.10 * np.sin(X * 29 + ph[2]) + 0.07 * np.sin(X * 67 + ph[3])
    e = np.clip(np.minimum(X - x0, x1 - X) / max(ends, 1e-3), 0, 1)
    n = np.clip(n, 0.0, 2) * np.sqrt(1 - (1 - e) ** 2 + 1e-6) * (1 if prof is None else prof(U))
    V = []
    for j, w in enumerate(Q):
        q = (1 - abs(2 * w - 1) ** 3.0) ** 0.6
        for i in range(nu + 1):
            V.append((X[i], d0 + (d1 - d0) * w * (0.86 + 0.14 * min(1, n[i])) + 0.004 * math.sin(X[i] * 23 + ph[4]) * w, z + h * n[i] * q - (0.004 if j in (0, nv) else 0)))
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    with g.into("snow"):
        return g.obj(name, g.fast_mesh(name, FR.pts(np.array(V)), F, m, smooth=True))


def walls(s, hole, rs):
    kind, c = s["wall"][0], s["wall"][1:]
    a, b, z0, z1 = hole
    E = T / 2 + 0.12
    around = ((-E, a, -E, E), (b, E, -E, E), (a, b, -E, z0), (a, b, z1, E))
    buf = g.Buf(rs.randint(1000000))
    peel = s.get("peel", 0.35)
    if kind == "boards":
        g.lap_wall(buf, FR, -E, E, -E, E, [hole], expo=c[1] if len(c) > 1 else 0.118)
        buf.obj("wall", worn("wall paint", c[0], peel=peel))
    elif kind == "batten":
        x = -E
        while x < E:
            w = 0.19 + rs.uniform(-0.008, 0.008)
            for lo, hi in (((-E, E),) if x + w < a or x > b else ((-E, z0), (z1, E))):
                buf.box((x, 0, lo), (x + w - 0.005, 0.012 + rs.uniform(0, 0.003), hi), 0, FR)
                if not (a - 0.05 < x < b + 0.03):
                    buf.box((x - 0.022, 0.012, lo), (x + 0.022, 0.032, hi), 0, FR)
            x += w
        buf.obj("wall", worn("wall paint", c[0], axis="z", peel=peel), bevel=0.002)
    elif kind == "ribs":                                          # the thin ribbed metal of a mobile home
        def sheet(p, q, lo, hi):
            n = max(4, int((q - p) / 0.006))
            X = np.linspace(p, q, n + 1)
            D = 0.006 + 0.006 * np.clip(np.sin(X * 2 * math.pi / 0.075) * 2.2, -1, 1) + 0.0025 * np.sin(X * 3.1)
            V = [(x, d, z) for z in (lo, hi) for x, d in zip(X, D)]
            buf.add(FR.pts(V), [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], tone=0.5)
        for A in around:
            sheet(*A)
        buf.obj("wall", worn("wall paint", c[0], axis="z", peel=peel * 0.6, under="#6B4A38"), smooth=True, angle=60)
    elif kind in ("brick", "stone", "block"):
        z, k = -E, 0
        while z < E:
            bh, gap = {"brick": (0.0625, 0.0105), "stone": (rs.uniform(0.10, 0.20), 0.016), "block": (0.190, 0.010)}[kind]
            x = -E - ((0.105 if kind == "brick" else 0.2) if k % 2 else 0) - (rs.uniform(0, 0.2) if kind == "stone" else 0)
            while x < E:
                bw = {"brick": 0.200, "stone": rs.uniform(0.15, 0.42), "block": 0.390}[kind]
                p, q = x, x + bw
                x = q + gap
                for lo, hi in ([(p, q)] if z + bh < z0 or z > z1 else [(p, min(q, a)), (max(p, b), q)]):
                    if hi - lo < 0.03:
                        continue
                    r = 0.006 if kind == "stone" else 0.0016
                    buf.box((lo, -0.09, z), (hi, rs.normal(0, r), z + bh), 0, FR, twist=tuple(rs.normal(0, r * 2, 3)))
            z += bh + gap
            k += 1
        if kind == "brick":
            m = mt.brick("brick", lin(c[0]), lin(c[1]), lin(c[2]))
        else:
            m, nt, bs = _new(kind)
            o = _world(nt)
            col = _mix(nt, tone(nt), lin(c[0]), lin(c[1]))
            col = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 6.0, 0.7), 0.42, 0.7, 0.0, 0.6), col, tuple(v * 0.4 for v in lin(c[0])))
            col = _mix(nt, _maprange(nt, _noise(nt, o, 2.4, 5.0, 0.7, mapping=(2.0, 1, 0.3)), 0.45, 0.7, 0.0, 0.6), col, tuple(v * 0.35 for v in lin(c[0])))
            _link(nt, col, bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value = 0.9
            _bump(nt, bs, _math(nt, "ADD", _noise(nt, o, 22.0, 6.0, 0.7), _noise(nt, o, 90.0, 4.0, 0.7)), 0.8, 0.014 if kind == "stone" else 0.005)
        buf.obj("wall", m, bevel=0.014 if kind == "stone" else 0.003)
        mo = g.Buf(3)
        for A in around:
            mo.box((A[0], -0.010, A[2]), (A[1], -0.03, A[3]), 0, FR)
        mo.obj("mortar", mt.mortar("mortar", lin(c[-1])))
    elif kind == "shingle":
        g.shingle_plane(buf, FR(-E, 0.004, -E), (1, 0, 0), (0, 0, 1), (0, -1, 0), 2 * E, 2 * E, expo=0.135, tab=0.15, clip=lambda u, v: not (a < u - E < b and z0 < v - E < z1))
        buf.obj("wall", worn("shingles", c[0], axis="z", peel=peel, dirt=0.7))
    else:                                                         # plaster
        for A in around:
            buf.add(FR.pts([(A[0], 0, A[2]), (A[1], 0, A[2]), (A[1], 0, A[3]), (A[0], 0, A[3])]), [(0, 1, 2, 3)])
        for A, B in (((a - 0.02, -0.16, z0), (a, 0, z1)), ((b, -0.16, z0), (b + 0.02, 0, z1)), ((a, -0.16, z1), (b, 0, z1 + 0.02)), ((a, -0.16, z0 - 0.02), (b, 0, z0))):
            buf.box(A, B, 0, FR)
        buf.obj("wall", plaster("plaster", c[0]))


def sash(buf, u0, u1, z0, z1, d, nx, nz, rail=0.045, bar=0.020, foot=None):
    """A frame with nx x nz panes; returns the panes [(u0, u1, z0, z1, d)]."""
    foot, th = foot or rail, 0.034
    buf.box((u0, d - th, z0), (u1, d, z0 + foot), 0, FR)
    buf.box((u0, d - th, z1 - rail), (u1, d, z1), 0, FR)
    buf.box((u0, d - th, z0), (u0 + rail, d - 0.0012, z1), 0, FR)
    buf.box((u1 - rail, d - th, z0), (u1, d - 0.0012, z1), 0, FR)
    U, Z = np.linspace(u0 + rail, u1 - rail, nx + 1), np.linspace(z0 + foot, z1 - rail, nz + 1)
    for u in U[1:-1]:
        buf.box((u - bar / 2, d - 0.028, z0), (u + bar / 2, d - 0.004, z1), 0, FR)
    for z in Z[1:-1]:
        buf.box((u0, d - 0.028, z - bar / 2), (u1, d - 0.004, z + bar / 2), 0, FR)
    q = bar / 2
    return [(U[i] + (q if i else 0), U[i + 1] - (q if i < nx - 1 else 0), Z[j] + (q if j else 0), Z[j + 1] - (q if j < nz - 1 else 0), d) for i in range(nx) for j in range(nz)]


def front(s, rs):
    w, h = s["w"], s["h"]
    a, b, z0, z1 = -w / 2, w / 2, -h / 2, h / 2
    snow = snow_mat()
    trim = worn("trim", s["trim"], peel=s.get("peel", 0.35) + 0.25, dirt=0.6, fine=2.2)
    walls(s, (a - 0.02, b + 0.02, z0 - 0.02, z1 + 0.02), rs)
    tr, c = g.Buf(5), s.get("casing", 0.095)
    masonry = s["wall"][0] in ("brick", "stone", "plaster", "block")
    p = 0.0 if masonry else 0.036
    if masonry:
        lt = g.Buf(8)
        if s["wall"][0] == "brick":                               # a soldier course over the window
            x = a - 0.10
            while x < b + 0.09:
                lt.box((x, -0.08, z1 + 0.012), (x + 0.0625, 0.004, z1 + 0.212), 0, FR, twist=tuple(rs.normal(0, 0.005, 3)))
                x += 0.073
            lt.obj("lintel", bpy.data.materials["brick"], bevel=0.003)
        elif s["wall"][0] in ("stone", "block"):
            lt.box((a - 0.16, -0.08, z1 + 0.01), (b + 0.16, 0.016, z1 + 0.20), 0, FR, tone=0.7)
            lt.obj("lintel", bpy.data.materials[s["wall"][0]], bevel=0.012, segs=3)
        sl = g.Buf(9)
        sl.box((a - 0.07, -0.13, z0 - 0.075), (b + 0.07, 0.060, z0 - 0.004), 0, FR, tone=0.8)
        sl.obj("sill", plaster("sill stone", s.get("sillc", "#A49A88"), "#6A6258"), bevel=0.010)
        for A, B in (((a - 0.01, -0.13, z0), (a + 0.028, -0.055, z1)), ((b - 0.028, -0.13, z0), (b + 0.01, -0.055, z1)), ((a, -0.13, z1 - 0.028), (b, -0.0565, z1 + 0.01))):
            tr.box(A, B, 0, FR)
        d1, d2 = -0.075, -0.105
    else:
        k = rs.normal(0, 0.004, 4)
        tr.box((a - c, 0, z0), (a, p, z1), 0, FR, twist=(0, k[0], 0))
        tr.box((b, 0, z0), (b + c, p, z1), 0, FR, twist=(0, k[1], 0))
        tr.box((a - c - 0.012, 0, z1), (b + c + 0.012, p + 0.006, z1 + c * 1.25), 0, FR, twist=(0, k[2], 0))
        tr.box((a - c - 0.03, 0, z1 + c * 1.25), (b + c + 0.03, p + 0.030, z1 + c * 1.25 + 0.022), 0, FR, twist=(0, k[2], 0))
        tr.box((a - c - 0.035, -0.10, z0 - 0.042), (b + c + 0.035, p + 0.052, z0), 0, FR, twist=(0, k[3], 0))
        tr.box((a - c, 0, z0 - 0.13), (b + c, p, z0 - 0.042), 0, FR)
        for A, B in (((a - 0.02, -0.14, z0), (a, 0.004, z1)), ((b, -0.14, z0), (b + 0.02, 0.004, z1)), ((a, -0.14, z1), (b, 0.004, z1 + 0.02))):
            tr.box(A, B, 0, FR)
        d1, d2 = -0.045, -0.082
    sb, k = g.Buf(6), s["win"]
    if k.startswith("dh"):                                        # two sashes, one behind the other
        nx, nzu, nxl, nzl = {"dh31": (3, 1, 1, 1), "dh11": (1, 1, 1, 1), "dh22": (2, 1, 2, 1), "dh66": (3, 2, 3, 2), "dh41": (4, 1, 1, 1)}[k]
        up = s.get("up", 0.0)
        panes = sash(sb, a, b, z0 + up, 0.02 + up, d2, nxl, nzl, foot=0.072) + sash(sb, a, b, -0.02, z1, d1, nx, nzu)
    elif k.startswith("case"):                                    # two leaves
        nx, nz = int(k[4]), int(k[5])
        panes = sash(sb, a, 0.004, z0, z1, d1, nx, nz, rail=0.052) + sash(sb, -0.004, b, z0, z1, d1, nx, nz, rail=0.052)
        sb.box((-0.018, d1, z0), (0.018, d1 + 0.014, z1), 0, FR)
    elif k == "slide":                                            # aluminium, one half behind the other
        panes = sash(sb, a, 0.02, z0, z1, d2, 1, 1, rail=0.030) + sash(sb, -0.02, b, z0, z1, d1, 1, 1, rail=0.030)
    else:                                                         # one leaf
        panes = sash(sb, a, b, z0, z1, d1, int(k[3]), int(k[4]), rail=0.055)
    sb.obj("sashes", paint("alu", "#8E9296", rough=(0.35, 0.5)) if k == "slide" else worn("sash", s.get("sash", s["trim"]), peel=s.get("peel", 0.35) + 0.2, dirt=0.6, fine=2.6), bevel=0.003)
    tr.obj("trim", trim, bevel=0.005)
    fm = film_mat(s.get("wet", 0.8))
    for i, (ua, ub, za, zb, d) in enumerate(panes):
        if i == s.get("boarded", -1):                             # a broken pane, closed with cardboard
            g.bx("card", ua, ub, -(d - 0.018), -(d - 0.024), za, zb, plaster("card", "#8A6A48", "#7A5C3E"))
            continue
        g.obj("film", g.fast_mesh("film", FR.pts([(ua, d - 0.016, za), (ub, d - 0.016, za), (ub, d - 0.016, zb), (ua, d - 0.016, zb)]), [(0, 1, 2, 3)], fm, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    # what hangs on an old wall
    for q in s.get("on", ()):
        if q[0] == "pipe":
            pm = worn("pipe", q[2], axis="z", peel=0.7, under="#5A3626")
            g.tube("pipe", (q[1], -0.085, -1.6), (q[1], -0.085, 1.6), 0.042, pm, verts=20)
            for z in (-0.95, 0.72):
                g.tube("clip", (q[1], -0.085, z), (q[1], -0.085, z + 0.03), 0.047, pm, verts=20)
        elif q[0] == "cable":
            g.curve("cable", [(q[1] + 0.012 * math.sin(z * 5.0) + 0.006 * math.sin(z * 17), -0.045, z) for z in np.linspace(-1.5, 1.5, 60)], 0.0045, paint("cable", "#1C1D20"))
        elif q[0] == "shutter":
            x0 = b + 0.05 if q[1] > 0 else a - 0.05 - w * 0.46
            sh = g.Buf(12)
            tl = q[3] if len(q) > 3 else 0.0
            fr = g.Frame((x0 + w * 0.23, 0, 0), (math.cos(tl), 0, math.sin(tl)), (0, -1, 0), (-math.sin(tl), 0, math.cos(tl)))
            hw = w * 0.23
            for A, B in (((-hw, 0.012, z0), (-hw + 0.05, 0.048, z1)), ((hw - 0.05, 0.012, z0), (hw, 0.048, z1)), ((-hw, 0.012, z0), (hw, 0.048, z0 + 0.07)), ((-hw, 0.012, -0.035), (hw, 0.048, 0.035)), ((-hw, 0.012, z1 - 0.07), (hw, 0.048, z1))):
                sh.box(A, B, 0, fr)
            for z in np.arange(z0 + 0.09, z1 - 0.09, 0.041):
                if rs.uniform() > 0.06:
                    sh.box((-hw + 0.045, 0.016, z), (hw - 0.045, 0.028, z + 0.036), 0, fr, twist=(0.5, rs.normal(0, 0.012), 0))
            sh.obj("shutter", worn("shutter", q[2], peel=0.6, dirt=0.6, fine=1.6), bevel=0.003)
    # snow: a thin old layer on the sill, a little on the rails and in the corners of the panes
    H = s.get("snow", 0.034)
    drift("sill_snow", a - (0.05 if masonry else c + 0.02), b + (0.05 if masonry else c + 0.02), d2 + 0.004, 0.058 if masonry else p + 0.052, z0 - 0.003, H * 1.2, snow, rs, ends=0.07)
    if not masonry:
        drift("head_snow", a - c - 0.02, b + c + 0.02, 0.0, p + 0.030, z1 + c * 1.25 + 0.020, H * 0.7, snow, rs)
    for i, (ua, ub, za, zb, d) in enumerate(panes):
        if ub - ua > 0.05 and rs.uniform() < 0.8:
            sd = rs.uniform() < 0.7
            drift(f"pane{i}", ua, ub, d - 0.022, d + 0.004, za - 0.002, H * 0.45, snow, rs, ends=0.004,
                  prof=lambda U, sd=sd: 0.15 + 1.6 * np.exp(-(U if sd else 1 - U) * 6.5) + 0.5 * np.exp(-(1 - U if sd else U) * 9.0))


# ------------------------------------------------------------------------------------------------ things
def orb(name, r, loc, m, sc=(1, 1, 1), rot=(0, 0, 0)):
    o = sk.sphere(name, r, loc, m, segs=28)
    o.scale, o.rotation_euler = sc, rot
    return o


def plant(x, y, z, rs, kind="bush", k=1.0, pot="#8E5A44", leaf=("#24401F", "#6E8A48")):
    g.lathe("pot", np.array([(0, 0), (.050, 0), (.063, .088), (.069, .090), (.069, .108), (.060, .108), (.056, .094), (0, .094)]) * k, (x, y, z), paint("pot", pot, bump=0.5, cvar=0.3))
    n = {"bush": 70, "snake": 9, "tall": 46, "dry": 26}[kind]
    P = np.c_[rs.normal(0, .020, n), rs.normal(0, .016, n), np.full(n, .095)] * k
    if kind == "snake":
        D, size, droop = np.c_[rs.normal(0, .16, n), rs.normal(0, .12, n), np.ones(n)], rs.uniform(.14, .32, n) * k, 0.0
    else:
        P[:, 2] += rs.uniform(0, {"bush": .13, "tall": .32, "dry": .22}[kind], n) * k
        P[:, :2] *= 1 + 9 * (P[:, 2:3] / k - .09)
        D = np.c_[P[:, 0] * 14 / k + rs.normal(0, .5, n), P[:, 1] * 14 / k + rs.normal(0, .5, n), rs.uniform(-.9 if kind == "dry" else 0, .9, n)]
        size, droop = rs.uniform(.045, .09, n) * k * (.7 if kind == "dry" else 1), .5
    D /= np.linalg.norm(D, axis=1)[:, None]
    a, c = ("#5A4326", "#9A7F4E") if kind == "dry" else leaf
    g.leaves_obj("leaves", P + np.array((x, y, z)), D, size, mt.foliage("leaf", lin(a), lin(c)), rs.randint(1000000), droop=droop)
    if kind != "snake":
        st = g.Buf(4)
        for q in P[::3]:
            st.cyl((x, y, z + .085 * k), tuple(q + np.array((x, y, z + .004))), .0024, .0012, n=5)
        st.obj("stems", paint("stem", "#4F5A34"))


BOOKC = ["#5E2B30", "#2A4458", "#A89A78", "#3C5444", "#8F7638", "#4A4258", "#7E4A50", "#BDB4A0", "#33585A"]


def books(x, y, z, rs, n=6, stack=False):
    b, ms = g.Buf(rs.randint(1000000)), [paint(f"book{i}", c, rough=(.65, .85)) for i, c in enumerate(BOOKC)]
    u, zz = x, z
    for i in range(n):
        t = rs.uniform(.016, .036)
        if stack:
            l = rs.uniform(.17, .24)
            b.box((x - l / 2 + rs.uniform(-.02, .02), y - .07, zz), (x + l / 2, y + .07, zz + t), rs.randint(9), twist=(0, 0, rs.uniform(-.15, .15)))
            zz += t + .001
        else:
            hh = rs.uniform(.15, .235)
            b.box((u, y - .07, z), (u + t, y + .07, z + hh), rs.randint(9), twist=(0, rs.uniform(-.012, .012) if i < n - 1 else -.19, 0))
            u += t + .0015
    b.obj("books", ms, bevel=.0015)


def cup(x, y, z, c="#A9A08C"):
    m = paint("cup", c, rough=(.25, .4), bump=0)
    g.lathe("cup", [(0, .004), (.032, 0), (.038, .010), (.040, .090), (.037, .092), (.035, .012), (0, .010)], (x, y, z), m)
    g.curve("handle", [(x + .038 + .026 * math.sin(t), y, z + .048 - .028 * math.cos(t)) for t in np.linspace(.15, 3.0, 10)], .0055, m)


def ball(x, y, z, c, r=.10):
    m, nt, b = _new("ball")                                       # an old leather or rubber ball
    o = _world(nt)
    a = lin(c)
    _link(nt, _mix(nt, _maprange(nt, _noise(nt, o, 18.0, 6.0, .7), .42, .66, 0, 1), a, tuple(v * .4 for v in a)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .7
    orb("ball", r, (x, y, z + r), m)
    dk = paint("seam", "#1F1C1A")
    for q in range(3):
        g.curve("seam", [(x + r * 1.004 * math.cos(t), y + r * 1.004 * math.sin(t) * math.cos(.5 + q), z + r + r * 1.004 * math.sin(t) * math.sin(.5 + q)) for t in np.linspace(0, 6.283, 40)], .0022, dk, closed=True)


def boat(x, y, z, s=1.1):
    hull, sail, wood = paint("hull", "#3A5566", cvar=.3), cloth("sail", "#B9B09A", through=.6), paint("mast", "#7A5A3C")
    V, F = [], []
    for i in range(13):
        t = i / 12 * 2 - 1
        w = .034 * (1 - abs(t) ** 2.6) + .001
        V += [(x + t * .14 * s, y + a * w * s, z + (.022 + dz * (1 + .35 * t * t)) * s) for a, dz in ((-1, .045), (-.75, .016), (0, 0), (.75, .016), (1, .045))]
    for i in range(12):
        F += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)] + [(i * 5 + 4, i * 5, i * 5 + 5, i * 5 + 9)]
    g.obj("hull", g.fast_mesh("hull", V, F, hull, smooth=True))
    g.tube("mast", (x + .015 * s, y, z + .05 * s), (x + .015 * s, y, z + .335 * s), .0035 * s, wood)
    for P in ([(.008, .085), (-.115, .085), (.008, .325)], [(.024, .085), (.120, .080), (.020, .300)]):
        g.obj("sail", g.fast_mesh("sail", [(x + p * s, y + .004, z + q * s) for p, q in P], [(0, 1, 2)], sail))
    g.bx("stand", x - .05 * s, x + .05 * s, y - .02, y + .02, z, z + .024 * s, wood, bevel=.003)


def sill_thing(k, x, s, rs):
    y, z = .235, -s["h"] / 2 + .004
    if k in ("bush", "snake", "tall", "dry"):
        plant(x, y, z, rs, k, pot=str(rs.choice(["#8E5A44", "#A8A08E", "#4A6070", "#77705F"])))
    elif k == "books":
        books(x, y, z, rs)
    elif k == "stack":
        books(x, y, z, rs, 4, True)
    elif k == "cup":
        cup(x, y, z, str(rs.choice(["#A9A08C", "#6F3A3C", "#4F6B78", "#C3BBA8"])))
    elif k == "ball":
        ball(x, y, z, str(rs.choice(["#A08F72", "#6B2F2A", "#5F6B74"])))
    elif k == "boat":
        boat(x, y, z)
    elif k == "frame":                                            # a picture frame that faces the room: only its back shows
        m, b = paint("frame back", "#5A4432"), g.Buf(2)
        b.box((x - .075, y - .008, z), (x + .075, y + .004, z + .20), 0, twist=(-.16, 0, .12))
        b.box((x - .012, y - .062, z), (x + .012, y - .056, z + .15), 0, twist=(.36, 0, .12))
        b.obj("frame", m, bevel=.003)
    elif k == "hat":
        m = paint("hat", str(rs.choice(["#33485C", "#5E3634", "#4A5444"])), rough=(.85, .95))
        orb("crown", .080, (x, y, z + .004), m, (1, 1.05, .85))
        orb("brim", .068, (x - .06, y - .05, z + .008), m, (1.1, 1.1, .10))
    elif k == "radio":
        m = paint("radio", "#6B5240", rough=(.35, .5))
        g.bx("radio", x - .14, x + .14, y - .05, y + .04, z, z + .15, m, bevel=.012)
        g.bx("grille", x - .12, x + .03, y - .053, y - .048, z + .02, z + .13, paint("grille", "#2A2622"))
        orb("knob", .015, (x + .085, y - .052, z + .05), paint("knob", "#BBB19C"), (1, .5, 1))
        g.tube("aerial", (x + .11, y, z + .15), (x + .20, y + .02, z + .46), .0018, paint("aerial", "#8E9296"))
    elif k == "bottle":
        m = paint("bottle", str(rs.choice(["#2F4A38", "#5A3A26"])), rough=(.1, .2))
        g.lathe("bottle", [(0, 0), (.034, 0), (.036, .01), (.036, .15), (.014, .20), (.013, .26), (0, .26)], (x, y, z), m)


def panel(name, u0, u1, z0, z1, y, m, rs, folds=7, amp=.026, slip=0.0):
    """One curtain panel in soft folds; slip: how far its outer corner has come off the rod."""
    nu, nv = int(26 * folds), 30
    ph = rs.uniform(0, 6.3, 4)
    V, UV = [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            t = i / nu
            q = t + .012 * math.sin(t * 17 + ph[1])
            am = amp * (.55 + .5 * v)
            dy = am * math.sin(q * folds * 2 * math.pi + ph[0] + .5 * math.sin(v * 2.4 + ph[2])) + am * .35 * math.sin(q * folds * 4.6 * math.pi + ph[3] + v)
            sag = slip * max(0.0, 1 - t * 3.2) ** 1.6 * (1 - v)
            V.append((u0 + (u1 - u0) * t + .005 * math.sin(v * 9 + t * 30) + .02 * v * math.sin(ph[1]), y + dy, z1 - (z1 - z0) * v - sag))
            UV.append((t * abs(u1 - u0) * 1.9, v * (z1 - z0)))
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return g.obj(name, g.fast_mesh(name, V, F, m, uv=UV, smooth=True))


def middle(s, rs):
    w, h = s["w"], s["h"]
    a, b, z0, z1 = -w / 2 - .10, w / 2 + .10, -h / 2, h / 2 + .06
    g.bx("stool", -w / 2 - .03, w / 2 + .03, .12, .36, z0 - .025, z0 + .003, worn("stool", s.get("sash", s["trim"]), peel=.3, fine=2), bevel=.006)
    q = list(s["curt"]) + [None, None, None]
    kind, y = q[0], .13
    m = cloth("curtain", q[1], q[2], q[3] or "#D8D0C0", through=.9 if kind == "net" else .5)
    if kind in ("open", "half", "one", "drawn"):
        sh = {"open": .24, "half": .37, "one": .46, "drawn": .515}[kind]
        for sd in (-1, 1):
            if kind == "one" and sd > 0:
                continue
            k = sh * rs.uniform(.88, 1.08) if kind != "drawn" else sh
            u = (a, a + (b - a) * k) if sd < 0 else (b, b - (b - a) * k)
            panel(f"panel{sd}", *u, z0 - .16, z1, y, m, rs, folds={"open": 5, "half": 7, "one": 8, "drawn": 9}[kind], slip=s.get("slip", 0) if sd > 0 else 0)
        g.tube("rod", (a - .05, y - .01, z1 + .005), (b + .05, y - .01, z1 + .005), .011, paint("rod", "#5E4630"))
    elif kind == "net":
        panel("net", a, b, z0 - .16, z1, y + .02, m, rs, folds=15, amp=.016, slip=s.get("slip", 0))
    elif kind == "roller":
        d, tl = h * s.get("drop", .42), s.get("tilt", .012)
        za, zb = h / 2 - d - tl, h / 2 - d + tl
        g.obj("roller", g.fast_mesh("roller", [(a, y, za), (b, y, zb), (b, y, z1), (a, y, z1)], [(0, 1, 2, 3)], m, uv=[(0, 0), (b - a, 0), (b - a, d), (0, d)]))
        bt = g.Buf(2)
        bt.beam((a, y, za), (b, y, zb), .012, .018)
        bt.obj("batten", paint("batten", "#B9AF9A"))
        g.tube("pull", (.03, y - .004, za), (.03, y - .004, za - .09), .0012, paint("cord", "#B9AF9A"))
    elif kind == "slats":
        bt, z, i = g.Buf(4), h / 2, 0
        while z > h / 2 - h * s.get("drop", .6):
            e = .16 if i in s.get("bent", ()) else rs.normal(0, .004)
            bt.box((a, y - .012, z - .0012), (b, y + .012, z + .0012), 0, twist=(.55, e * .4, e * .2))
            z -= .024
            i += 1
        bt.obj("slats", paint("slats", q[1], rough=(.4, .6)))
        for x in (a + .2, b - .2):
            g.tube("tape", (x, y - .014, h / 2 + .05), (x, y - .014, z), .0016, paint("tape", "#B9AF9A"))
    elif kind == "cafe":                                          # a half curtain on a rod
        panel("half", a, b, z0 - .1, -.03, y, m, rs, folds=13, amp=.016)
        g.tube("rod", (a, y - .006, -.025), (b, y - .006, -.025), .006, mt.pbr("brass rod", (.50, .38, .20), rough=(.35, .5), metal=1.0))
    for k, x in s.get("sill", ()):
        sill_thing(k, x, s, rs)


# ------------------------------------------------------------------------------------------------ the room
def guitar(x, y, z, c="#7A4A28", tilt=.16):
    m, dk = paint("guitar", c, rough=(.25, .4), bump=0), paint("guitar neck", "#2A1C14", rough=(.35, .5))
    th = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    zz = .245 * np.cos(th)
    r = np.sqrt(np.clip(1 - (zz / .245) ** 2, 0, 1)) * (.178 - .050 * zz / .245) - .050 * np.exp(-((zz - .055) / .055) ** 2)
    n = 64
    V = [(np.sign(math.sin(t)) * max(q, 0), yy, .25 + v) for yy in (-.045, .045) for t, q, v in zip(th, r, zz)]
    me = bpy.data.meshes.new("guitar")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))])
    me.materials.append(m)
    obs = [g.obj("guitar", me)]
    g.bevel(obs[0], .008)
    obs += [orb("hole", .046, (0, -.047, .285), dk, (1, .08, 1)), g.bx("bridge", -.06, .06, -.056, -.045, .135, .150, dk), g.bx("neck", -.026, .026, -.062, -.040, .33, .98, dk, bevel=.006), g.bx("head", -.034, .034, -.060, -.042, .97, 1.13, dk, bevel=.008)]
    c_, s_ = math.cos(tilt), math.sin(tilt)
    for ob in obs:
        v = ob.location.copy()
        ob.rotation_euler = (-.10, tilt, 0)
        ob.location = (x + v.x * c_ + v.z * s_, y + v.y - .10 * v.z, z - v.x * s_ + v.z * c_)


def shelf(x, y, z, rs, w=.80, h=1.5, n=4, full=.55):
    b = g.Buf(3)
    b.box((x - w / 2, y - .26, z), (x - w / 2 + .024, y, z + h))
    b.box((x + w / 2 - .024, y - .26, z), (x + w / 2, y, z + h))
    b.box((x - w / 2, y - .02, z), (x + w / 2, y, z + h))
    for i in range(n + 1):
        b.box((x - w / 2, y - .26, z + h * i / n - .012), (x + w / 2, y, z + h * i / n + .012))
    b.obj("shelf", paint("shelf wood", str(rs.choice(["#6E4E36", "#8F8674", "#4A382A"])), cvar=.25), bevel=.003)
    for i in range(n):
        u = x - w / 2 + .04
        while u < x + w / 2 - .20:
            if rs.uniform() < full:
                k = rs.randint(3, 7)
                books(u, y - .15, z + h * i / n + .013, rs, k)
                u += k * .029
            u += rs.uniform(.05, .22)


def back_thing(k, x, s, rs, D, z0):
    y = D - .02
    if k == "guitar":
        guitar(x, y - .12, z0 + .55)
    elif k == "shelf":
        shelf(x, y, z0 + .02, rs, h=1.72, n=5)
    elif k == "low":
        shelf(x, y, z0 + .02, rs, w=.9, h=.95, n=3)
    elif k in ("pic", "pics"):
        for q in ((x,) if k == "pic" else (x - .30, x + .22)):
            w, h, z = rs.uniform(.22, .38), rs.uniform(.24, .42), rs.uniform(.12, .30)
            g.bx("pframe", q - w / 2, q + w / 2, y - .025, y, z - h / 2, z + h / 2, paint("pframe", str(rs.choice(["#2E221A", "#A89F8C", "#6E5232"]))), bevel=.004)
            g.bx("pic", q - w / 2 + .026, q + w / 2 - .026, y - .028, y - .024, z - h / 2 + .026, z + h / 2 - .026, plaster("picture", str(rs.choice(["#8E9A98", "#A8987A", "#7E8C74"])), "#4E5A5A"))
    elif k == "bed":
        q = str(rs.choice(["#5E7480", "#7E4E4E", "#6E7A5E", "#8A7E9A"]))
        g.bx("head", x - .55, x + .55, y - .06, y, z0 + .3, z0 + 1.06, paint("bedwood", str(rs.choice(["#A89F8C", "#5E4632"]))), bevel=.02)
        g.bx("mattress", x - .52, x + .52, y - 1.8, y - .06, z0 + .34, z0 + .64, paint("blanket", q, rough=(.9, 1.0), bump=.8, cvar=.25), bevel=.05)
        orb("pillow", .24, (x, y - .27, z0 + .74), paint("pillow", "#B9B2A2", rough=(.9, 1)), (1.25, .5, .75), (.5, 0, 0))
    elif k in ("door", "ajar"):                                   # shut, or ajar on a lit hall
        fm = paint("doorframe", "#A8A08E")
        g.bx("frame1", x - .47, x - .40, y - .03, y, z0, z0 + 2.12, fm, bevel=.004)
        g.bx("frame2", x + .40, x + .47, y - .03, y, z0, z0 + 2.12, fm, bevel=.004)
        g.bx("frame3", x - .47, x + .47, y - .03, y, z0 + 2.05, z0 + 2.12, fm, bevel=.004)
        leaf = paint("leaf", "#9A917E", cvar=.2)
        if k == "door":
            g.bx("leaf", x - .40, x + .40, y - .02, y + .02, z0 + .01, z0 + 2.05, leaf, bevel=.004)
        else:
            o = g.bx("leaf", 0, .80, -.02, .02, z0 + .01, z0 + 2.04, leaf, bevel=.004)
            o.location, o.rotation_euler = (x - .40, y - .02, 0), (0, 0, -1.05)
    elif k == "wardrobe":
        m = paint("wardrobe", str(rs.choice(["#8E8068", "#5F6E78", "#5E4632"])), cvar=.2)
        for q in (-1, 1):
            g.bx("leaf", x + (.004 if q > 0 else -.45), x + (.45 if q > 0 else -.004), y - .50, y - .46, z0 + .08, z0 + 1.95, m, bevel=.008)
        g.bx("carcase", x - .47, x + .47, y - .46, y, z0, z0 + 2.0, m, bevel=.01)
    elif k == "hook":                                             # a coat nobody has moved
        g.bx("rail", x - .26, x + .26, y - .02, y, .36, .42, paint("rail", "#5E4630"), bevel=.004)
        m = paint("coat", str(rs.choice(["#33485C", "#4A5444", "#5E3634"])), rough=(.9, 1.0), bump=.6)
        orb("coat", .16, (x + .04, y - .10, .05), m, (.95, .5, 2.1))
        orb("sleeve", .055, (x + .17, y - .10, -.02), m, (1, 1, 4.2), (0, .10, 0))
        orb("sleeve", .055, (x - .10, y - .10, -.02), m, (1, 1, 4.2), (0, -.10, 0))
    elif k == "chair":
        w = paint("chair", str(rs.choice(["#5E4632", "#A8A08E"])))
        for q in (-.19, .19):
            g.tube("post", (x + q, 1.0, z0), (x + q * .94, 1.05, z0 + .95), .017, w)
        for zz in (.60, .74, .88):
            g.bx("slat", x - .19, x + .19, 1.02, 1.045, z0 + zz, z0 + zz + .075, w, bevel=.006)
    elif k == "cupboard":                                         # a kitchen wall: cupboards, a counter, a kettle
        m = paint("cupboard", "#A8A48E", cvar=.2)
        kn = paint("knob", "#3A3530")
        for i in range(3):
            q = x - .62 + i * .42
            g.bx("cup door", q, q + .41, y - .34, y - .31, .28, .92, m, bevel=.006)
            orb("knob", .012, (q + (.36 if i % 2 else .05), y - .35, .34), kn)
        g.bx("counter", x - .9, x + .9, y - .6, y, z0 + .86, z0 + .90, paint("counter", "#6E6250"), bevel=.004)
        g.bx("base", x - .9, x + .9, y - .56, y, z0, z0 + .86, m)
        g.lathe("kettle", [(0, 0), (.085, 0), (.095, .05), (.075, .13), (.03, .16), (0, .165)], (x + .45, y - .3, z0 + .90), paint("kettle", "#54606A", rough=(.2, .35)))


def lamp(s, rs, D, z0):
    """The lamp that was left on."""
    kind, x, c = s["lamp"][:3]
    P = lambda loc, e, r=.05: g.light("lamp", "POINT", loc, e, c, "lamp", size=r)
    wood = paint("lampfoot", str(rs.choice(["#8E8674", "#46606C", "#6E4636", "#5A4A38"])), rough=(.3, .5), bump=0)
    zt = -s["h"] / 2 - .02
    if kind == "desk":                                            # an arm lamp on the desk before the window
        y, zt = .72, zt + .04
        g.bx("desk", -1.1, 1.1, .42, 1.05, zt - .04, zt - .012, paint("desk", "#8E7450", cvar=.25), bevel=.006)
        body, q = paint("arm lamp", "#A8904E", rough=(.3, .45), bump=0), -1 if x > 0 else 1
        e, hd = np.array((x - q * .05, y, zt + .30)), np.array((x + q * .17, y - .05, zt + .47))
        g.lathe("foot", [(0, 0), (.075, 0), (.072, .018), (.012, .026), (0, .026)], (x, y, zt - .012), body)
        g.tube("arm1", (x, y, zt), e, .0075, body)
        g.tube("arm2", e, hd, .0075, body)
        dr = np.array((q * .42, -.10, -.90))
        dr /= np.linalg.norm(dr)
        g.tube("head", hd - dr * .035, hd + dr * .125, .026, body, verts=32, r2=.082)
        orb("bulb", .034, hd + dr * .110, glow("bulb", c, 8.0))
        a = P(hd + dr * .145, 11.0, .035)
        from mathutils import Vector
        a.data.type = "SPOT"
        a.data.energy, a.data.spot_size, a.data.spot_blend = 60.0, math.radians(150), .7
        a.rotation_euler = Vector(dr).to_track_quat("-Z", "Y").to_euler()
        P((x + q * .2, y + .55, zt + .75), 4.5, .3)               # what the desk throws back into the room
    elif kind in ("table", "bedside"):
        y = 1.05 if kind == "table" else D - .32
        zt = zt if kind == "table" else z0 + .62
        g.bx("table", x - .30, x + .30, y - .20, y + .20, zt - .035, zt, paint("table", "#5E4632", cvar=.25), bevel=.006)
        g.lathe("foot", [(0, 0), (.060, 0), (.062, .012), (.020, .030), (.042, .085), (.050, .130), (.030, .185), (.010, .205), (.009, .250), (0, .250)], (x, y, zt), wood)
        g.lathe("shade", [(.150, .235), (.098, .425)], (x, y, zt), glow("shade", c, 0.42), n=48, rot=(0, rs.uniform(-.09, .09), 0)).visible_shadow = False
        P((x, y, zt + .33), 24.0, .07)
    elif kind == "floor":
        y = D - .55
        g.tube("pole", (x, y, z0), (x, y, .30), .010, wood)
        g.lathe("shade", [(.190, .22), (.125, .46)], (x, y, 0), glow("shade", c, 0.42), n=48).visible_shadow = False
        P((x, y, .36), 34.0, .08)
    elif kind == "bulb":                                          # a bare bulb on its wire
        y = 1.5
        g.tube("wire", (x, y, .42), (x, y, 1.36), .003, paint("wire", "#1C1D20"))
        orb("bulb", .032, (x, y, .39), glow("bulb", c, 7.0), (1, 1, 1.25)).visible_shadow = False
        P((x, y, .385), 30.0, .03)
    elif kind == "globe":                                         # an old glass shade under the ceiling
        y = 1.5
        g.lathe("glass", [(.02, .33), (.12, .35), (.17, .42), (.15, .50), (.06, .54), (.05, .56)], (x, y, 0), glow("glass", c, 0.5), n=40).visible_shadow = False
        g.tube("cord", (x, y, .55), (x, y, 1.36), .004, paint("cord", "#8E8674"))
        P((x, y, .43), 36.0, .12)
    elif kind == "tube":                                          # a kitchen tube
        g.bx("tube", x - .6, x + .6, 1.50, 1.54, 1.28, 1.32, glow("tube", c, 2.4))
        g.light("lamp", "AREA", (x, 1.5, 1.26), 32.0, c, "lamp", size=(1.2, .06))
    elif kind == "hall":                                          # the room is dark; a door stands ajar on a lit hall
        g.bx("hallwall", x - 1.4, x + 1.4, D + 1.1, D + 1.15, z0, 1.36, paint("hallwall", "#A89A7C"))
        g.bx("hallfloor", x - 1.4, x + 1.4, D, D + 1.1, z0 - .05, z0, paint("hallfloor", "#6E5236"))
        P((x + .1, D + .62, .8), 150.0, .08)
    elif kind == "night":                                         # a small night light at the socket, the rest dark
        orb("nl", .035, (x, D - .05, z0 + .92), glow("nl", c, 1.6), (1, .5, 1.3)).visible_shadow = False
        P((x, D - .16, z0 + .94), 5.0, .04)


def room(s, rs):
    D, z0, z1, X = 2.9, -1.25, 1.36, 1.78
    m, nt, b = _new("room paint")
    o, a = _world(nt), lin(s["room"])
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.6, 6.0, .65), .3, .7, 0, 1), tuple(v * .66 for v in a), tuple(min(1, v * 1.06) for v in a))
    if s.get("paper"):                                            # an old wallpaper
        x, _, z = _xyz(nt, o)
        k = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", x, .16)), .5)), .22, .25, 0, .55)
        col = _mix(nt, k, col, lin(s["paper"]))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .85
    white, ajar = paint("ceiling", "#B9B2A2", rough=(.85, .95)), [x for k, x in s.get("back", ()) if k == "ajar"]
    if ajar:
        q = ajar[0]
        for A in ((-X, q - .40, z0, z1), (q + .40, X, z0, z1), (q - .40, q + .40, z0 + 2.05, z1)):
            g.bx("back", A[0], A[1], D, D + .05, A[2], A[3], m)
    else:
        g.bx("back", -X, X, D, D + .05, z0, z1, m)
    g.bx("left", -X - .05, -X, .18, D, z0, z1, m)
    g.bx("right", X, X + .05, .18, D, z0, z1, m)
    g.bx("ceil", -X, X, .18, D, z1, z1 + .05, white)
    g.bx("floor", -X, X, .18, D, z0 - .05, z0, paint("floor", "#5E4632", cvar=.3))
    w, h = s["w"], s["h"]
    for A in ((-X, -w / 2, z0, z1), (w / 2, X, z0, z1), (-w / 2, w / 2, z0, -h / 2), (-w / 2, w / 2, h / 2, z1)):    # the inside of the front wall
        g.bx("inner", A[0], A[1], .165, .18, A[2], A[3], white)
    for k, x in s.get("back", ()):
        back_thing(k, x, s, rs, D, z0)
    lamp(s, rs, D, z0)
    # a phone read in the dark: a small bright sheet low in the room, its light on the ceiling, the wall and the curtain
    x, y, z, t = s.get("phone", (rs.uniform(-.35, .35), rs.uniform(1.0, 1.7), rs.uniform(-.62, -.40), rs.uniform(172, 200)))
    g.light("phone", "AREA", (x, y, z), 5.0, (1, 1, 1), "phone", rot=(math.radians(t), 0, 0), size=(.075, .15))
    g.light("phone2", "POINT", (x, y - .05, z + .75), .35, (1, 1, 1), "phone", size=.25)    # the ceiling gives some back


# ------------------------------------------------------------------------------------------------ the windows
def W(**k):
    d = dict(w=1.02, h=1.18, wall=("boards", "#B9A778"), win="dh31", trim="#CFC6B2", room="#B5A684", curt=("open", "#BDB4A0"), lamp=("table", .3, GOLD), sill=(), back=(), on=())
    d.update(k)
    return d


BRICK, SOOT, OCHRE = ("brick", "#3A1D19", "#8A4636", "#A87A62", "#7E7264"), ("brick", "#2A2222", "#5E3A32", "#7E6458", "#5E584E"), ("brick", "#5E4630", "#947248", "#B09468", "#8A806C")
WINDOWS = [
    # 0: hers, in case the picture of her house is not there yet: butter-yellow boards, an arm lamp behind half open curtains
    W(wall=("boards", "#E0C68C"), trim="#E9DFC8", room="#8E8CB0", curt=("half", "#D9D0BC"), lamp=("desk", .20, GOLD), sill=(("bush", -.33),), back=(("low", -.75), ("pics", .35)), peel=.1),
    # 1..11: the ring round hers, seen large
    W(w=.96, h=1.26, wall=BRICK, win="dh22", trim="#B9B2A2", room="#5E7E78", curt=("open", "#A88C4C"), lamp=("table", .26, GOLD), sill=(("books", -.40),), back=(("shelf", -.7), ("pic", .5)), on=(("pipe", .92, "#4A5048"),)),
    W(w=1.08, h=1.16, wall=("boards", "#7E8C74", .15), win="dh11", trim="#C3BBA8", room="#A88478", curt=("net", "#CFC6B0"), lamp=("globe", -.2, CREAM), sill=(("dry", .30),), back=(("wardrobe", .55),), peel=.7),
    W(w=1.04, h=1.22, wall=("shingle", "#6E7A82"), win="dh66", trim="#BDB6A6", room="#9A8E6C", paper="#7E7050", curt=("half", "#8E6A6A"), lamp=("bedside", -.45, GOLD), sill=(("cup", .22),), back=(("bed", .45),), peel=.5),
    W(w=1.14, h=1.14, wall=("plaster", "#B5A484"), win="case13", trim="#54402E", room="#A89668", curt=("open", "#6E7E6A"), lamp=("floor", .55, GOLD), sill=(("stack", .28),), back=(("guitar", -.30),), on=(("shutter", -1, "#44604E"), ("shutter", 1, "#44604E", .035)), sillc="#857A6A"),
    W(w=.90, h=1.10, wall=("stone", "#57534C", "#8E8474", "#6E675A"), win="case22", trim="#46584E", room="#5F7484", curt=("one", "#4A5E70", "stripe", "#A8A08C"), lamp=("table", -.10, CREAM), sill=(("ball", .20),), back=(("shelf", .6),)),
    W(w=1.00, h=1.20, wall=("boards", "#7E3A32"), win="dh11", trim="#C3B9A4", room="#8E8C6E", curt=("open", "#C3BBA8", "flowers", "#8E5E5E"), lamp=("hall", 0, GOLD), sill=(("snake", -.28),), back=(("ajar", .25),), peel=.8),
    W(w=1.02, h=1.12, wall=("batten", "#54687A"), win="one23", trim="#B5AE9C", room="#A8966C", curt=("half", "#94783E"), lamp=("bulb", .12, GOLD), sill=(("hat", -.20),), back=(("chair", -.1), ("pic", -.5)), peel=.6, on=(("cable", .78),)),
    W(w=1.10, h=1.20, wall=OCHRE, win="dh41", trim="#A8A08C", room="#7A6E86", curt=("roller", "#B5A67E"), drop=.40, tilt=.022, lamp=("table", .30, CREAM), sill=(("radio", -.18),), back=(("pic", -.6),), sillc="#8E8470"),
    W(w=1.16, h=1.00, wall=("ribs", "#A8A694"), win="slide", trim="#9AA0A2", room="#86765A", curt=("slats", "#B5AE98"), drop=.62, bent=(9, 10), lamp=("tube", 0, TUBE), sill=(("bottle", .38), ("cup", .22)), back=(("cupboard", -.1),), peel=.4),
    W(w=.98, h=1.10, wall=("plaster", "#A07A6E"), win="case12", trim="#B9B2A0", room="#6E8E80", curt=("open", "#B0A070"), lamp=("night", -.45, GOLD), sill=(("boat", .12),), back=(("bed", .2),), on=(("pipe", -.98, "#5A4A40"),)),
    W(w=1.06, h=1.18, wall=("shingle", "#7E705E"), win="dh22", trim="#3E5C5E", room="#B09C7A", curt=("open", "#7E4650"), lamp=("floor", -.50, CREAM), sill=(("tall", .28),), back=(("pics", .2),), slip=.16, peel=.6),
    # 12..27: the crowd
    W(w=.90, h=1.30, wall=SOOT, win="dh11", trim="#A8A290", room="#6E8474", curt=("roller", "#A89A74"), lamp=("table", -.16, GOLD), sill=(("dry", .24),), back=(("door", .4),)),
    W(w=1.20, h=1.08, wall=("block", "#6E7274", "#8E9292", "#6A6A66"), win="slide", trim="#A8ACAC", room="#A8946E", curt=("slats", "#B0A894"), bent=(6,), lamp=("floor", .5, WHITE), back=(("shelf", -.5),)),
    W(w=1.00, h=1.20, wall=("boards", "#6F8696", .10), win="dh22", trim="#C6C0B2", room="#7E7490", curt=("half", "#54707E"), lamp=("bulb", 0.1, CREAM), sill=(("ball", .18),), back=(("hook", -.3),), peel=.5),
    W(w=.92, h=1.00, wall=("stone", "#4E463E", "#7E7262", "#5E564A"), win="one22", trim="#5E2E30", room="#A8905E", curt=("cafe", "#8E8470", "check", "#6E3E40"), lamp=("table", .20, GOLD), sill=(("cup", -.24),), back=(("pic", -.3),)),
    W(w=1.04, h=1.16, wall=("batten", "#9A8E76"), win="dh31", trim="#46586A", room="#5F7E80", curt=("drawn", "#54807A"), lamp=("table", -.1, CREAM)),
    W(w=1.08, h=1.14, wall=BRICK, win="case23", trim="#C0B8A6", room="#A8966E", curt=("open", "#7A4048"), lamp=("bedside", .45, GOLD), sill=(("frame", -.22),), back=(("bed", -.4),), on=(("cable", -.80),)),
    W(w=.96, h=1.18, wall=("shingle", "#64785E"), win="dh66", trim="#B9B29E", room="#A8928A", curt=("net", "#C3BBA8"), slip=.12, lamp=("globe", .1, GOLD), sill=(("stack", -.24),), back=(("low", .7),)),
    W(w=1.02, h=1.12, wall=("plaster", "#7E8C7E"), win="case13", trim="#A89E88", room="#86564E", curt=("net", "#C3B6A4"), lamp=("hall", -.15, CREAM), back=(("ajar", -.2),)),
    W(w=1.06, h=1.20, wall=("boards", "#B5AE9E", .15), win="dh31", trim="#46604E", room="#74889A", curt=("open", "#A8945E"), lamp=("table", .0, GOLD), sill=(("bush", -.30),), back=(("shelf", -.65),), peel=.9),
    W(w=.90, h=1.14, wall=SOOT, win="dh22", trim="#33485A", room="#A88C56", curt=("one", "#33586A"), lamp=("floor", .30, GOLD), back=(("pics", -.3),)),
    W(w=1.12, h=1.02, wall=("ribs", "#7E94A0"), win="slide", trim="#A8ACAC", room="#9C8860", curt=("half", "#948A76", "stripe", "#4E6070"), lamp=("tube", .1, TUBE), sill=(("bottle", -.40),), back=(("cupboard", .2),)),
    W(w=1.00, h=1.22, wall=("boards", "#7E6E7C"), win="dh22", trim="#C6BEAC", room="#A8A28A", curt=("open", "#544870"), lamp=("table", -.28, WHITE), back=(("pics", .3),), up=.10),
    W(w=1.10, h=1.12, wall=("stone", "#66605A", "#948A78", "#766E62"), win="case23", trim="#AAA08A", room="#627E68", curt=("open", "#A89C7E", "flowers", "#7E4650"), lamp=("table", .0, GOLD), sill=(("tall", .34),), back=(("wardrobe", -.6),), on=(("shutter", -1, "#5A6444"),)),
    W(w=.90, h=1.08, wall=("block", "#7A7468", "#948C7E", "#6E685C"), win="one23", trim="#B0A894", room="#A89868", curt=("roller", "#6E8E98"), drop=.30, lamp=("night", -.1, CREAM), back=(("bed", .3),)),
    W(w=1.04, h=1.24, wall=("batten", "#5E3029"), win="dh11", trim="#BDB49E", room="#54707E", curt=("half", "#A89E88"), lamp=("floor", -.35, GOLD), sill=(("ball", .30),), back=(("guitar", .30),), boarded=1, peel=.8),
    W(w=1.00, h=1.10, wall=("shingle", "#848E90"), win="dh41", trim="#6A4636", room="#96706A", curt=("drawn", "#A88884"), lamp=("bedside", .1, CREAM), slip=.10),
    # 28: the far kitchen of v2-09-02 (a phone lies on its table)
    W(w=1.12, h=1.12, wall=("boards", "#A9A697", .13), win="dh22", trim="#C0B9A8", room="#7E8A86", curt=("cafe", "#B9B09A"), lamp=("bulb", -.25, GOLD), sill=(("cup", -.32), ("dry", .34)), back=(("cupboard", .1), ("chair", -.30)), peel=.5, phone=(.10, .92, -.50, 180)),
]


# ------------------------------------------------------------------------------------------------ the photograph
def build(i):
    sk.reset()
    g.LIGHTS.clear()
    GLOW.clear()
    s, rs, sc = WINDOWS[i], np.random.RandomState(100 + i), bpy.context.scene
    O = (13.7 * (i % 9), 7.9 * (i % 7), 40.0 + 3.1 * i)           # another place in the noise for every house
    with g.into("front"):
        front(s, rs)
    with g.into("mid"):
        middle(s, rs)
    with g.into("room"):
        room(s, rs)
    with g.into("out"):                                           # the lamp thrown back by the ground outside; the night
        c = s["lamp"][2]
        g.light("spill", "AREA", (0, -1.05, -1.35), 4.0, tuple(.6 * q + .4 * w for q, w in zip(c, (1, .8, .62))), "spill", rot=(math.radians(128), 0, 0), size=(1.5, .7))
        g.light("night", "AREA", (-2.6, -2.8, 3.4), 60.0, (1, 1, 1), "night", rot=(math.radians(42), 0, math.radians(-40)), size=(2.6, 2.6))
    root = bpy.data.objects.new("root", None)
    sc.collection.objects.link(root)
    for ob in list(sc.objects):
        if ob.parent is None and ob is not root:
            ob.parent = root
    root.location = O
    w = bpy.data.worlds.new("night")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.12, .12, .12, 1)
    return s, O


def shoot(O, layer, light, scale, size, spp, snow, path):
    sc = bpy.context.scene
    for c in bpy.data.collections:
        for ob in c.objects:
            if c.name == "snow":
                ob.hide_render = not snow
            if ob.type != "LIGHT":
                ob.visible_camera = c.name == layer or (layer == "front" and c.name == "snow")
    for q in g.LIGHTS:
        q["ob"].hide_render = q["group"] not in {"lamp": ("lamp", "spill"), "night": ("night",), "phone": ("phone",)}[light]
    for n, k in GLOW:
        n.inputs["Strength"].default_value = k if light == "lamp" else 0.0
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0 if light == "night" else 0.0
    cam = bpy.data.objects.get("eye")
    if cam is None:
        cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", scale
    cam.location, cam.rotation_euler = (O[0], O[1] - 9.0, O[2]), (math.pi / 2, 0, 0)
    cam.data.clip_end = 40.0
    sc.camera = cam
    r, cy = sc.render, sc.cycles
    r.engine, cy.device, cy.samples = "CYCLES", "CPU", spp
    cy.use_adaptive_sampling, cy.adaptive_threshold, cy.use_denoising = True, .04, True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 5, 3, 2, 12
    cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 4.0, False, False
    r.film_transparent = True
    r.use_persistent_data = True
    r.resolution_x = r.resolution_y = size
    r.threads_mode, r.threads = "FIXED", 4
    f = r.image_settings
    f.file_format, f.color_mode, f.color_depth = "OPEN_EXR", "RGBA", "16"
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path, check_existing=False)
    a = np.empty(size * size * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    os.remove(path)
    a = a.reshape(size, size, 4)[::-1]
    return a.astype(np.float16) if light == "lamp" else (a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)).astype(np.float16)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    ids = [j for q in a[0].split(",") for j in range(int(q.split("-")[0]), int(q.split("-")[-1]) + 1)]
    size, spp, sets = int(opt("--size", 0)), int(opt("--spp", 20)), opt("--pass", "snow,dry").split(",")
    out = os.path.abspath(opt("--out", os.path.join(HERE, "..", "..", "out", "stages", "window_tiles")))
    os.makedirs(out, exist_ok=True)
    for i in ids:
        t = time.time()
        s, O = build(i)
        tb, n, p = time.time() - t, size or (1024 if i < 12 or i == 28 else 512), os.path.join(out, f".w{i:02d}.exr")
        meta = dict(size=np.array((s["w"], s["h"]), np.float32))
        for q in sets:
            sn = q == "snow"
            lay = dict(front=shoot(O, "front", "lamp", T, n, spp, sn, p), night=shoot(O, "front", "night", T, n, max(8, spp // 2), sn, p))
            if sn:
                lay.update(mid=shoot(O, "mid", "lamp", T, n, spp, sn, p), room=shoot(O, "room", "lamp", R, n * 5 // 8, spp + 8, sn, p))
            else:
                lay.update(midp=shoot(O, "mid", "phone", T, n // 2, spp, sn, p), roomp=shoot(O, "room", "phone", R, n // 2, spp + 8, sn, p))
            np.savez(os.path.join(out, f".tmp{i:02d}_{q}.npz"), **lay, **meta)
            os.replace(os.path.join(out, f".tmp{i:02d}_{q}.npz"), os.path.join(out, f"w{i:02d}_{q}.npz"))
        print(f"WINDOW {i} built {tb:.1f} s, {time.time() - t:.1f} s in all", flush=True)
