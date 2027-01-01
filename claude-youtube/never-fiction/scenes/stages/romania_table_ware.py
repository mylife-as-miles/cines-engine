"""romania_table's furniture and tableware: chairs, the table and its cloth (draped by the solver), plates, glasses, cutlery, candles.

A chair stands at its own origin on the floor and faces +y (whoever sits on it looks along +y). Things for the table stand at z = 0.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_layers as la
import romania_table_shape as sh
from romania_table_kit import M, CANDLE, smooth, fractal, noise

TABLE = dict(at=(0.04, -0.06), l=1.56, w=0.86, h=0.752)


# ---------------------------------------------------------------- materials
def varnish(name, light=(0.300, 0.140, 0.055), dark=(0.085, 0.031, 0.0125), rough=0.34, worn=(0.400, 0.235, 0.120), scale=1.0, wear=1.0):
    """Turned and planed beech or cherry under an old varnish: long grain along the piece's own longest way (attribute-free: along z for
    what stands, along x for what lies, through the 'grain' of its name), darker where hands have been, rubbed pale on the corners."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    r = k.rand(nt)
    st = (26.0, 26.0, 1.6) if "up" in name else (1.6, 26.0, 26.0)
    warp = k.nz(nt, o, 2.2 * scale, 3, 0.55, offset=r)
    g = k.nz(nt, k.moved(nt, o, loc=(0, 0, 0)), 2.6 * scale, 6, 0.62, stretch=st, offset=k.add(nt, r, k.mul(nt, warp, 0.02)))
    pore = k.nz(nt, o, 9.0 * scale, 3, 0.7, stretch=tuple(q * 1.8 for q in st), offset=r)
    c = k.mix(nt, k.ramp(nt, g, 0.32, 0.68), dark, light)
    c = k.mix(nt, k.ramp(nt, pore, 0.56, 0.72, 0.0, 0.55), c, tuple(q * 0.45 for q in dark))
    c = k.shade(nt, c, k.ramp(nt, r, 0, 1, 0.78, 1.18))
    edge = k.ramp(nt, k.ao(nt, 0.010, 4), 0.99, 0.80, 0.0, 1.0)
    rub = k.mul(nt, k.ramp(nt, warp, 0.42, 0.60), k.ramp(nt, g, 0.35, 0.55, 0.3, 1.0))
    c = k.mix(nt, k.mul(nt, rub, 0.35 * wear), c, worn)
    c = k.mix(nt, k.mul(nt, edge, 0.45), c, tuple(q * 0.35 for q in dark))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, warp, 0.3, 0.7, rough - 0.06, rough + 0.12), k.mul(nt, pore, 0.06)), b.inputs["Roughness"])
    k.set_(b, spec=0.45, coat=0.25, coat_rough=0.22)
    k.bump(nt, b, k.add(nt, k.mul(nt, g, 0.5), k.mul(nt, pore, -0.6)), 0.30, 0.0008)
    return m


def cloth_mat(spots=()):
    """The white cloth: uneven homespun, the woven bands laid on by distance from the hem, the creases of the cupboard, and a few spots
    [(u, v, radius, 'ring' | 'drop'), ...] in the cloth's own metres."""
    W, H = sh.CLOTH
    m, nt, b = k.new("table cloth")
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    du, dv = k.math_(nt, "MINIMUM", u, k.sub(nt, W, u)), k.math_(nt, "MINIMUM", v, k.sub(nt, H, v))
    e = k.math_(nt, "MINIMUM", du, dv)
    short = k.math_(nt, "LESS_THAN", du, dv)
    along = k.add(nt, k.mul(nt, short, k.sub(nt, v, H / 2)), k.mul(nt, k.sub(nt, 1.0, short), k.sub(nt, u, W / 2)))
    # the ground: two looks at the same weave, one turned, so that no slub comes round again in a row
    t = sh.LINEN_TILE
    a1, _ = k.image(nt, "linen", k.moved(nt, uv, scale=(1 / t, 1 / t, 1)), data=True)
    a2, _ = k.image(nt, "linen", k.moved(nt, uv, scale=(1 / t, 1 / t, 1), loc=(0.37, 0.61, 0), rot=(0, 0, math.pi / 2)), data=True)
    pick = k.ramp(nt, k.nz(nt, uv, 5.0, 2), 0.46, 0.54)
    lin = k.mix(nt, pick, a1, a2)
    tone, lh, _ = k.xyz(nt, lin)
    low, _ = k.image(nt, "cloth_low", k.moved(nt, uv, scale=(1 / W, 1 / H, 1)), data=True, extend="EXTEND")
    fold, _, _ = k.xyz(nt, low)
    slow = k.nz(nt, uv, 2.6, 3, 0.6)
    white = k.mix(nt, k.ramp(nt, slow, 0.35, 0.7), (0.760, 0.725, 0.640), (0.690, 0.650, 0.560))
    c = k.shade(nt, white, k.ramp(nt, tone, 0.55, 1.0, 0.72, 1.06))
    hgt = k.mul(nt, lh, 0.55)
    for name, at, depth in (("band", sh.BAND_AT, sh.BAND_DEPTH), ("line", sh.LINE_AT, 11 * sh.BAND_DEPTH / 45)):
        y = k.math_(nt, "DIVIDE", k.sub(nt, e, at), depth)
        p = k.vec(nt, k.math_(nt, "DIVIDE", along, sh.BAND_REPEAT * sh.BAND_REPEATS), y)
        col, al = k.image(nt, name, p)
        hb, _ = k.image(nt, name + "_h", p, data=True)
        inside = k.mul(nt, k.math_(nt, "GREATER_THAN", y, 0.0), k.math_(nt, "LESS_THAN", y, 1.0))
        al = k.mul(nt, al, inside)
        c = k.mix(nt, al, c, col)
        hgt = k.add(nt, k.mul(nt, hgt, k.sub(nt, 1.0, al)), k.mul(nt, k.mul(nt, hb, al), 1.25))
    # the hem: turned over and sewn
    hem = k.ramp(nt, e, 0.0125, 0.0115)
    c = k.mix(nt, k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, e, 0.0115)), 0.0011, 0.0004), 0.35), c, (0.30, 0.26, 0.20))
    hgt = k.add(nt, hgt, k.mul(nt, hem, 1.2))
    for su, sv, r, kind in spots:
        q = k.math_(nt, "SQRT", k.add(nt, k.math_(nt, "POWER", k.sub(nt, u, su), 2.0), k.math_(nt, "POWER", k.sub(nt, v, sv), 2.0)))
        q = k.add(nt, q, k.mul(nt, k.sub(nt, k.nz(nt, uv, 60.0 if kind == "drop" else 30.0, 3), 0.5), 0.35 * r))
        if kind == "ring":
            f = k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, q, r)), 0.0022, 0.0004), k.ramp(nt, k.nz(nt, uv, 24.0, 2), 0.40, 0.62, 0.05, 0.62))
            c = k.mix(nt, f, c, (0.230, 0.020, 0.050))
        elif kind == "wine":
            c = k.mix(nt, k.ramp(nt, q, r, r * 0.72, 0.0, 0.50), c, (0.290, 0.040, 0.075))
            c = k.mix(nt, k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, q, r * 0.93)), r * 0.13, 0.0), 0.35), c, (0.190, 0.018, 0.042))
        else:
            c = k.mix(nt, k.ramp(nt, q, r, r * 0.55, 0.0, 0.42), c, (0.420, 0.200, 0.060))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.86, spec=0.22, sheen=0.12, sheen_rough=0.5)
    n = k.bump(nt, None, fold, 1.0, 0.0140)
    k.bump(nt, b, hgt, 0.75, 0.00060, under=n)
    return m


def porcelain(name, pic="plate", size=0.26, rough=0.10, gold=True, soil=0.0):
    """Glazed ware seen from above, its picture laid over x, y. `soil`: what has been eaten off it."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    x, y, z = k.xyz(nt, o)
    p = k.vec(nt, k.add(nt, k.math_(nt, "DIVIDE", x, size), 0.5), k.add(nt, k.math_(nt, "DIVIDE", y, size), 0.5))
    c, _ = k.image(nt, pic, p, extend="EXTEND")
    ro = k.ramp(nt, k.nz(nt, o, 40.0, 4, 0.65), 0.35, 0.72, rough, rough + 0.11)
    if gold:
        q, _ = k.image(nt, pic + "_m", p, data=True, extend="EXTEND")
        au, _, _ = k.xyz(nt, q)
        k.put(nt, k.mul(nt, au, 0.9), b.inputs["Metallic"])
        ro = k.add(nt, ro, k.mul(nt, au, 0.12))
    if soil:
        r = k.math_(nt, "SQRT", k.add(nt, k.math_(nt, "POWER", x, 2.0), k.math_(nt, "POWER", y, 2.0)))
        s = k.nz(nt, o, 21.0, 5, 0.62, offset=k.rand(nt))
        f = k.mul(nt, k.ramp(nt, k.add(nt, s, k.mul(nt, r, -1.6)), 0.34, 0.46), soil)
        c = k.mix(nt, k.mul(nt, f, 0.62), c, (0.420, 0.140, 0.030))
        c = k.mix(nt, k.mul(nt, k.ramp(nt, s, 0.58, 0.64), 0.8 * soil), c, (0.640, 0.560, 0.420))
        ro = k.add(nt, ro, k.mul(nt, f, 0.06))
    # years of use: a hairline from the rim inwards that has taken up tea, on most plates, each at its own place
    w = k.rand(nt)
    a = k.mul(nt, w, 62.8)
    ca, sa = k.math_(nt, "COSINE", a), k.math_(nt, "SINE", a)
    along, across = k.add(nt, k.mul(nt, x, ca), k.mul(nt, y, sa)), k.sub(nt, k.mul(nt, y, ca), k.mul(nt, x, sa))
    way = k.add(nt, across, k.mul(nt, k.sub(nt, k.nz(nt, o, 34.0, 3, 0.6), 0.5), 0.020))
    hair = k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", way), 0.00018, 0.00050, 1.0, 0.0), k.mul(nt, k.ramp(nt, along, 0.050, 0.074), k.ramp(nt, w, 0.30, 0.31)))
    c = k.mix(nt, k.mul(nt, hair, 0.60), c, (0.230, 0.150, 0.085))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, ro, b.inputs["Roughness"])
    k.set_(b, spec=0.5, coat=0.5, coat_rough=0.05)
    k.bump(nt, b, k.nz(nt, o, 16.0, 2), 0.10, 0.0012)
    return m


def clear(name, tint=(1.0, 1.0, 1.0), ior=1.5, rough=0.0, smear=0.06, shadow=0.955):
    """Glass or a drink: what is behind it is seen bent, its own shadow is thin (light goes through)."""
    m, nt, b = k.new(name)
    b.inputs["Base Color"].default_value = (*tint, 1)
    k.set_(b, ior=ior, glass=1.0)
    k.put(nt, k.add(nt, rough, k.ramp(nt, k.nz(nt, k.obj(nt), 55.0, 4, 0.66), 0.52, 0.72, 0.0, smear)), b.inputs["Roughness"])
    lp, tr, mx = k.node(nt, "ShaderNodeLightPath"), k.node(nt, "ShaderNodeBsdfTransparent"), k.node(nt, "ShaderNodeMixShader")
    tr.inputs[0].default_value = (*[shadow * q ** 0.7 for q in tint], 1)
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def thin_glass(name="thin glass", tint=(0.955, 0.965, 0.955)):
    """Glass too thin to bend what stands behind it (the foot of a wine glass): seen through, brighter at its rim, with its own highlights."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, g, mx, fr = (k.node(nt, q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeFresnel"))
    t.inputs[0].default_value = (*tint, 1)
    g.inputs["Roughness"].default_value = 0.035
    fr.inputs["IOR"].default_value = 1.45
    k.put(nt, k.ramp(nt, fr.outputs[0], 0.0, 1.0, 0.0, 0.62), mx.inputs[0])
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(g.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def metal(name, rgb, rough=0.25, tarnish=(0.10, 0.06, 0.03), age=0.5, scratch=True):
    m, nt, b = k.new(name)
    o = k.obj(nt)
    s, f = k.nz(nt, o, 18.0, 5, 0.65), k.nz(nt, o, 900.0, 3, 0.6, stretch=(1, 0.06, 1) if scratch else None)
    old = k.mul(nt, k.ramp(nt, s, 0.44, 0.70), age)
    c = k.mix(nt, old, rgb, tarnish)
    c = k.mix(nt, k.ramp(nt, k.ao(nt, 0.006), 0.4, 0.95, 0.75, 0.0), c, tuple(q * 0.3 for q in tarnish))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, f, 0.3, 0.7, rough - 0.05, rough + 0.06), k.mul(nt, old, 0.28)), b.inputs["Roughness"])
    k.set_(b, metal=1.0)
    k.bump(nt, b, f, 0.06, 0.0002)
    return m


def wax():
    """Beeswax and paraffin: light sinks in and comes out near the flame, so the top of the candle glows."""
    m, nt, b = k.new("wax")
    o = k.obj(nt)
    _, _, z = k.xyz(nt, o)                                         # a candle's own z = 0 is its top
    n = k.nz(nt, o, 30.0, 3)
    k.put(nt, k.mix(nt, n, (0.740, 0.520, 0.310), (0.800, 0.610, 0.400)), b.inputs["Base Color"])
    k.set_(b, rough=0.38, spec=0.4, sss=0.85, sss_scale=0.006)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.55, 0.26)
    k.put(nt, k.mix(nt, k.ramp(nt, z, -0.034, 0.002), (1.0, 0.22, 0.030), (1.0, 0.44, 0.115)), b.inputs["Emission Color"])
    g = k.math_(nt, "POWER", k.ramp(nt, z, -0.052, 0.0), 2.2)
    k.put(nt, k.mul(nt, g, 1.35), b.inputs["Emission Strength"])
    k.bump(nt, b, n, 0.15, 0.002)
    m.cycles.emission_sampling = "NONE"
    return m


def flame_mat():
    """A candle flame is a gas that gives light and hides nothing: as bright as it is deep along the line of sight, so its edge is soft. Blue
    and nearly clear at its foot, a dull core about the wick, pale gold in the body, orange where it thins. Own tone: 0 at the foot .. 1 at
    the tip. Every line of sight crosses the skin twice, so the strengths here are half of what is seen."""
    m = bpy.data.materials.new("flame")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    z = k.tone(nt)
    deep = k.sub(nt, 1.0, k.facing(nt, 0.5))                       # 1 where we look through the middle, 0 at the rim
    c = k.mix(nt, k.ramp(nt, deep, 0.20, 0.90), (1.0, 0.25, 0.028), (1.0, 0.56, 0.175))
    c = k.mix(nt, k.ramp(nt, z, 0.66, 1.0), c, (1.0, 0.34, 0.050))
    core = k.mul(nt, k.ramp(nt, deep, 0.62, 0.97, soft=True), k.ramp(nt, z, 0.46, 0.20, soft=True))
    c = k.mix(nt, k.mul(nt, core, 0.7), c, (0.80, 0.22, 0.040))
    c = k.mix(nt, k.ramp(nt, z, 0.24, 0.07), c, (0.080, 0.180, 1.0))
    s = k.mul(nt, k.ramp(nt, z, 0.10, 0.52, 0.085, 1.0, soft=True), k.ramp(nt, z, 1.03, 0.60, 0.10, 1.0, soft=True))
    s = k.mul(nt, k.mul(nt, s, k.sub(nt, 1.0, k.mul(nt, core, 0.62))), k.math_(nt, "POWER", deep, 1.35))
    em, tr, mx = k.node(nt, "ShaderNodeEmission"), k.node(nt, "ShaderNodeBsdfTransparent"), k.node(nt, "ShaderNodeAddShader")
    k.put(nt, c, em.inputs["Color"])
    k.put(nt, k.mul(nt, s, 2.9), em.inputs["Strength"])
    nt.links.new(tr.outputs[0], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def materials():
    k.textures(["band", "line", "linen", "cloth_low", "pottery", "plate"])
    M.update({
        "wood up": varnish("varnish up"), "wood lie": varnish("varnish lie"),
        "board": varnish("bread board lie", (0.390, 0.215, 0.100), (0.190, 0.085, 0.036), 0.62, (0.470, 0.300, 0.165), wear=1.5),
        "plate": porcelain("plate"), "plate used": porcelain("plate used", soil=1.0), "plain white": porcelain("plain white", rough=0.14),
        "pottery": porcelain("pottery", "pottery", 0.36, 0.13, gold=False),
        "glass": clear("glass"), "thin glass": thin_glass(), "green glass": clear("bottle glass", (0.330, 0.560, 0.290), smear=0.10), "water": clear("water", (0.97, 0.985, 1.0), 1.33, smear=0.0, shadow=0.95), "wine": clear("wine", (0.300, 0.0085, 0.0165), 1.34, smear=0.0, shadow=0.75),
        "steel": metal("old cutlery", (0.560, 0.540, 0.510), 0.24, (0.220, 0.190, 0.160), 0.35), "brass": metal("old brass", (0.640, 0.400, 0.140), 0.27, (0.160, 0.085, 0.035), 0.75, False),
        "wax": wax(), "wick": k_plain("wick", (0.012, 0.009, 0.008), 0.9), "flame": flame_mat(), "wick glow": k.glow_mat("wick glow", (1.0, 0.16, 0.02), 9.0),
        "cork": k_plain("cork", (0.300, 0.180, 0.090), 0.9)})


def k_plain(name, rgb, rough=0.7, spec=0.3, var=0.15, scale=40.0, bump=0.3, dist=0.001):
    m, nt, b = k.new(name)
    n = k.nz(nt, k.obj(nt), scale, 4, 0.6)
    k.put(nt, k.mix(nt, k.ramp(nt, n, 0.3, 0.7), tuple(q * (1 - var) for q in rgb), tuple(min(1, q * (1 + var)) for q in rgb)), b.inputs["Base Color"])
    k.set_(b, rough=rough, spec=spec)
    k.bump(nt, b, n, bump, dist)
    return m


# ---------------------------------------------------------------- chairs
def chair(name, at, turn, up="wood up", lie="wood lie", slats=3, high=1.03, seat_h=0.455, seat=None, lean=0.0):
    """A country dining chair: two long back posts with curved slats let into them, turned front legs, rungs, a solid seat. `at`: the middle
    of the seat on the floor; `turn`: the way it faces, degrees from +y, counter-clockwise."""
    h = k.empty(name, (*at, 0), turn, tilt=(lean, 0))
    rng = np.random.default_rng(sum(map(ord, name)))
    w, top = 0.172, high
    posts = []
    for s in (-1, 1):
        p = k.curve([(s * (w - 0.004), -0.232, 0.0), (s * w, -0.200, 0.24), (s * (w + 0.002), -0.192, seat_h), (s * (w + 0.006), -0.215, 0.66), (s * (w + 0.010), -0.262, 0.88), (s * (w + 0.012), -0.298, top)], 6)
        n = len(p)
        q = np.linspace(0, 1, n)
        sc = np.stack([np.interp(q, (0, 0.3, 0.45, 1), (0.84, 1.0, 1.0, 0.74)), np.interp(q, (0, 0.3, 0.45, 1), (0.86, 1.0, 1.0, 0.70))], 1)
        sc[-1] *= 0.55
        sc[-2] *= 0.90
        posts.append(p)
        k.sweep(f"{name}_post{s}", p, k.rrect(0.030, 0.036, 0.0075, 4), M[up], scale=sc, up=(0, 1, 0), parent=h)
    for i in range(slats):                                         # the slats: bent over steam, the top one higher and arched
        z = np.linspace(seat_h + 0.150, top - 0.072, slats)[i]
        last = i == slats - 1
        yy = np.interp(z, posts[0][:, 2], posts[0][:, 1])
        xx = np.interp(z, posts[1][:, 2], posts[1][:, 0]) - 0.008
        a = np.linspace(-1, 1, 25)
        P = np.stack([a * xx, yy - 0.030 * (1 - a * a), np.full(25, z)], 1)
        tall = (0.092 if last else 0.054) * (1.0 + (0.16 if last else 0.05) * (1 - a * a))
        P[:, 2] += (0.006 if last else 0.0) * (1 - a * a)
        sec = np.stack([k.rrect(0.0125, t, 0.0052, 4) for t in tall])
        k.sweep(f"{name}_slat{i}", P, sec, M[lie], up=(0, 0, 1), parent=h)
    # the seat: a slab with a soft hollow
    nu, nv = 34, 30
    U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv))
    sq = lambda q, p: np.sign(q) * np.abs(q) ** p
    yb = 0.008 + 0.208 * V
    half = 0.206 + 0.020 * V
    X = half * U * (1 - 0.030 * np.abs(V) ** 6) + 0
    Y = yb * 1.0 + 0.010 * (1 - U * U) * (V > 0) * V
    e = np.maximum(np.abs(U), np.abs(V))
    z_ = seat_h + 0.018 - 0.012 * np.sqrt(np.clip((e - 0.93) / 0.07, 0, 1)) ** 3 - 0.007 * (1 - U ** 2) * (1 - (V + 0.15) ** 2).clip(0)
    topv = np.stack([X, Y, z_], -1).reshape(-1, 3)
    bot = np.stack([X * 0.985, Y * 0.985, np.full_like(X, seat_h - 0.010)], -1).reshape(-1, 3)
    rim = np.concatenate([np.arange(nu), np.arange(2, nv + 1) * nu - 1, np.arange(nv * nu - 2, (nv - 1) * nu - 1, -1), np.arange((nv - 2) * nu, 0, -nu)])
    nr = np.roll(rim, -1)
    F = [np.concatenate([k.grid_faces(nu, nv), k.grid_faces(nu, nv)[:, ::-1] + nu * nv, np.stack([rim, rim + nu * nv, nr + nu * nv, nr], 1)])]
    k.mesh(f"{name}_seat", np.concatenate([topv, bot]), F, M[lie], parent=h)
    rail = []
    for a, b_ in (((-0.176, 0.178), (0.176, 0.178)), ((-0.168, -0.180), (0.168, -0.180)), ((-0.182, 0.17), (-0.170, -0.18)), ((0.182, 0.17), (0.170, -0.18))):
        a, b_ = np.array(a), np.array(b_)
        ln = np.linalg.norm(b_ - a)
        rail.append(k.block_geo((ln, 0.020, 0.052), (*((a + b_) / 2), seat_h - 0.034), (0, 0, math.atan2(*(b_ - a)[::-1]))))
    k.soften(k.mesh(f"{name}_rails", *k.join(rail), M[lie], False, parent=h), 0.003)
    prof = k.curve([(0.0135, 0.0), (0.0150, 0.02), (0.0165, 0.12), (0.0205, 0.245), (0.0205, 0.300), (0.0160, 0.318), (0.0230, 0.330), (0.0165, 0.342), (0.0195, 0.358), (0.0215, seat_h - 0.008)], 4)
    for s in (-1, 1):
        leg = k.lathe(f"{name}_leg{s}", [(0, 0)] + [tuple(q) for q in prof], M[up], 24, parent=h)
        leg.location = (s * 0.176, 0.170, 0)
        for z, r in ((0.145, 0.0092), (0.262, 0.0092)):
            y = np.interp(z, posts[0][:, 2], posts[0][:, 1])
            k.tube(f"{name}_rung{s}", [(s * 0.176, 0.170, z), (s * 0.1755, 0.0, z + 0.004), (s * (w - 0.002), y, z + 0.004)], [r * 0.8, r * 1.2, r * 0.8], M[lie], 12, parent=h)
    k.tube(f"{name}_rung_f", [(-0.176, 0.170, 0.20), (0, 0.170, 0.20), (0.176, 0.170, 0.20)], [0.008, 0.0112, 0.008], M[lie], 12, parent=h)
    k.tube(f"{name}_rung_b", [(-w, -0.208, 0.215), (0, -0.208, 0.215), (w, -0.208, 0.215)], [0.008, 0.0105, 0.008], M[lie], 12, parent=h)
    return h


def chair_back_geo(at, turn, high=1.03, seat_h=0.455):
    """A simple solid of a chair for cloths to fall on: its back as a curved slab, its seat. World space."""
    a = np.linspace(-1, 1, 13)
    rows = []
    for z, y in ((0.40, -0.195), (0.66, -0.222), (0.88, -0.276), (high - 0.016, -0.314), (high - 0.006, -0.310)):
        rows.append(np.stack([a * 0.196, y - 0.026 * (1 - a * a) * (z > 0.5), np.full(13, z)], 1))
    f = np.array(rows)
    bk = f + np.array((0, 0.034, 0))
    V = np.concatenate([f.reshape(-1, 3), bk.reshape(-1, 3)])
    n = 13 * 5
    g = k.grid_faces(13, 5)
    edge = np.concatenate([np.arange(13), np.arange(2, 6) * 13 - 1, np.arange(n - 2, n - 14, -1), np.arange(n - 26, 0, -13)])
    nx = np.roll(edge, -1)
    F = np.concatenate([g, g[:, ::-1] + n, np.stack([edge, edge + n, nx + n, nx], 1)])
    s = k.block_geo((0.43, 0.42, 0.03), (0, 0.008, seat_h))
    V, F = k.join([(V, [F]), s])
    return k.place(V, (*at, 0), (0, 0, math.radians(turn))), F


# ---------------------------------------------------------------- the table
def table():
    t = TABLE
    x, y = t["at"]
    L, W, h = t["l"], t["w"], t["h"]
    k.block("table_top", (L, W, 0.028), (x, y, h - 0.014), M["wood lie"], 0.006)
    for s in (-1, 1):
        k.block("table_apron", (L - 0.16, 0.022, 0.095), (x, y + s * (W / 2 - 0.055), h - 0.075), M["wood lie"], 0.003)
        k.block("table_apron", (W - 0.16, 0.022, 0.095), (x + s * (L / 2 - 0.055), y, h - 0.075), M["wood lie"], 0.003, rot=(0, 0, math.pi / 2))
        for q in (-1, 1):
            p = [(x + s * (L / 2 - 0.060), y + q * (W / 2 - 0.060), z) for z in np.linspace(h - 0.03, 0, 8)]
            k.sweep("table_leg", p, k.rrect(0.060, 0.060, 0.007, 3), M["wood up"], scale=np.linspace(1, 0.68, 8), up=(0, 1, 0))


def hanging(V, a, b, h, rho=0.014, clear_=0.007):
    """Where a cloth's points (flat, around the table's middle) are when it has just been laid: flat on the top, over the edge in a small round,
    straight down at the sides, and at each corner a cone that stands out from it. From here the solver only has to let it settle."""
    a0, b0, z0 = a + clear_ - rho, b + clear_ - rho, h + 0.005
    X, Y = V[:, 0], V[:, 1]
    sx, sy = np.sign(X), np.sign(Y)
    dx, dy = np.abs(X) - a0, np.abs(Y) - b0
    px, py = np.maximum(dx, 0), np.maximum(dy, 0)
    r = np.hypot(px, py)
    phi = np.arctan2(py, px)
    q = math.pi * rho / 2
    bend = np.minimum(r, q) / rho
    out, down, more = rho * np.sin(bend), rho * (1 - np.cos(bend)), np.maximum(r - q, 0)
    tau = math.asin(0.25)
    A = np.array((math.sin(tau) / math.sqrt(2), math.sin(tau) / math.sqrt(2), -math.cos(tau)))
    S = np.array((0.0, 0.0, -1.0))
    along = A * A.dot(S)
    psi = -4 * phi
    D = along + (S - along) * np.cos(psi)[:, None] + np.cross(A, S) * np.sin(psi)[:, None]
    one = (dx <= 0) | (dy <= 0)                                    # only one edge below: straight down, a breath outwards
    D[one] = (0, 0, -1)
    lx = np.where(dx > 0, a0 + out * np.cos(phi) + more * D[:, 0], np.abs(X))
    ly = np.where(dy > 0, b0 + out * np.sin(phi) + more * D[:, 1], np.abs(Y))
    return np.stack([sx * lx, sy * ly, z0 - down + more * D[:, 2]], 1)


def table_cloth(spots=()):
    """The cloth is laid over the table a little askew and hangs by itself; its corners fall into their own folds."""
    t = TABLE
    W, H = sh.CLOTH
    V, F, uv, nu, nv = k.sheet(W, H, 0.0118, shake=0.0035, seed=14)
    a = math.radians(0.7)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    V[:, :2] = V[:, :2] @ R.T + (0.009, -0.007)
    L = hanging(V, t["l"] / 2, t["w"] / 2, t["h"]) + (0.0, 0.0, 1.0) * V[:, 2:] * 0.3 + (*t["at"], 0)
    # the solid under it: the top with rounded edges, and the frame below so that no cloth is blown under the table
    e = np.array([(0, -0.030), (0.0, -0.007), (-0.0015, -0.003), (-0.006, -0.0004), (-0.014, 0.0)])
    rows = [np.concatenate([k.rrect(t["l"] + 2 * q, t["w"] + 2 * q, 0.012 + q if q > -0.008 else 0.006, 5), np.full((24, 1), z)], 1) for q, z in e]
    S = np.array(rows) + np.array((*t["at"], t["h"]))
    f = [k.grid_faces(24, len(e), wrap=True), (np.arange(24) + 24 * (len(e) - 1))[None].astype(np.int32), np.arange(24)[::-1][None].astype(np.int32)]
    frame = k.block_geo((t["l"] - 0.036, t["w"] - 0.036, 0.360), (*t["at"], t["h"] - 0.210))
    P = k.drape("table_cloth", L, F, [(S.reshape(-1, 3), f, 0.0022, 25.0), (frame[0], frame[1], 0.0022, 5.0)], frames=64, rest=V,
                cloth=dict(mass=0.34, tension_stiffness=35.0, compression_stiffness=35.0, shear_stiffness=12.0, bending_stiffness=0.9, air_damping=2.5, quality=9), collide=dict(distance_min=0.0022, collision_quality=4, use_self_collision=True, self_distance_min=0.003))
    M["cloth"] = cloth_mat(spots)
    ob = k.mesh("table_cloth", P, F, M["cloth"], uv=uv)
    k.solid(ob, 0.0011, -1.0)
    k.subdiv(ob)
    grid = P.reshape(nv, nu, 3)

    top = P[P[:, 2] > t["h"] - 0.006]                              # not the folds that hang below the same spot

    def on(x, y):
        """The cloth's height under a thing standing at x, y."""
        q = np.argsort(np.hypot(top[:, 0] - x, top[:, 1] - y))[:9]
        return float(np.median(top[q, 2]))

    def flat(x, y):
        """A place on the table in the cloth's own metres."""
        i = int(np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y) + 10 * (P[:, 2] < t["h"] - 0.01)))
        return uv[i]
    return on, flat, grid


# ---------------------------------------------------------------- tableware
def plate_profile(r=0.125, deep=0.0):
    up = [(0.0, 0.0072), (0.040, 0.0070), (0.066, 0.0074), (0.0775, 0.0100), (0.0865, 0.0150 + deep), (0.0935, 0.0172 + deep), (0.108, 0.0196 + deep), (0.1215, 0.0228 + deep), (0.1243, 0.0236 + deep)]
    dn = [(0.1250, 0.0230 + deep), (0.1240, 0.0216 + deep), (0.108, 0.0156 + deep), (0.0935, 0.0120 + deep), (0.0840, 0.0070), (0.0745, 0.0036), (0.0735, 0.0), (0.0695, 0.0), (0.0685, 0.0032), (0.040, 0.0030), (0.0, 0.0030)]
    s = r / 0.125
    a, b = k.curve(up, 5), k.curve(dn, 4)
    return [(max(0.0, q[0]) * s, q[1]) for q in a] + [(max(0.0, q[0]) * s, q[1]) for q in b]


def plate(name, x, y, z, m="plate", r=0.125, turn=0.0, deep=0.0):
    ob = k.lathe(name, plate_profile(r, deep), M[m], 120)
    ob.location, ob.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return ob


def _fill(P, level):
    """What a glass holds: its inner side up to a level, with a meniscus. It reaches a hair into the glass, so that no film of air shines
    between the two."""
    P = np.array(P)
    keep = P[P[:, 1] < level]
    r = np.interp(level, P[:, 1], P[:, 0])
    return [(q[0] + 0.0003 if q[0] > 1e-6 else 0.0, q[1] - 0.0003) for q in keep] + [(r + 0.0003, level + 0.0009), (r - 0.0022, level), (r * 0.5, level - 0.0002), (0.0, level - 0.0002)]


def stem_glass(name, x, y, z, wine=0.0):
    """A small thick wine glass, the kind that came six to a box."""
    inner = k.curve([(0.0, 0.0600), (0.0100, 0.0608), (0.0210, 0.0665), (0.0290, 0.0790), (0.0325, 0.0960), (0.0322, 0.1130), (0.0300, 0.1330), (0.0292, 0.1400)], 6)
    outer = k.curve([(0.0300, 0.1415), (0.0309, 0.1400), (0.0318, 0.1330), (0.0341, 0.1130), (0.0345, 0.0955), (0.0308, 0.0770), (0.0220, 0.0630), (0.0110, 0.0560), (0.0052, 0.0500), (0.0041, 0.0400), (0.0039, 0.0220), (0.0050, 0.0120), (0.0046, 0.0092), (0.0, 0.0086)], 5)
    P = [(max(0.0, q[0]), q[1]) for q in np.concatenate([inner, outer])]
    ob = k.lathe(name, P, M["glass"], 72)
    ob.location = (x, y, z)
    foot = [(max(0.0, q[0]), q[1]) for q in k.curve([(0.0044, 0.0122), (0.0062, 0.0092), (0.0130, 0.0052), (0.0260, 0.0026), (0.0306, 0.0021), (0.0318, 0.0014), (0.0310, 0.0004)], 6)]
    k.lathe(name + "_foot", foot, M["thin glass"], 96).location = (x, y, z)
    if wine:
        w = k.lathe(name + "_wine", _fill(inner, 0.060 + 0.078 * wine), M["wine"], 64)
        w.location = (x, y, z)
    return ob


def tumbler(name, x, y, z, fill=0.0, drink="water", r=0.034, h=0.098):
    inner = k.curve([(0.0, 0.0130), (r * 0.60, 0.0128), (r * 0.83, 0.0165), (r * 0.88, 0.030), (r * 0.94, h * 0.7), (r * 0.965, h - 0.001)], 6)
    outer = k.curve([(r * 0.985, h), (r * 1.0, h - 0.001), (r * 0.99, h * 0.7), (r * 0.955, 0.030), (r * 0.93, 0.008), (r * 0.88, 0.0012), (r * 0.80, 0.0), (r * 0.4, 0.0015), (0.0, 0.0018)], 6)
    ob = k.lathe(name, [(max(0.0, q[0]), q[1]) for q in np.concatenate([inner, outer])], M["glass"], 72)
    ob.location = (x, y, z)
    if fill:
        w = k.lathe(name + "_drink", _fill(inner, 0.013 + (h - 0.015) * fill), M[drink], 64)
        w.location = (x, y, z)
    return ob


BOTTLE_TOP = 0.297                                                 # where the cork's middle sits in the neck


def bottle(name, x, y, z, fill=0.55):
    """House wine in an old green bottle, no label."""
    inner = k.curve([(0.0, 0.0180), (0.018, 0.0130), (0.0305, 0.0085), (0.0338, 0.0200), (0.0340, 0.1000), (0.0338, 0.1750), (0.0290, 0.2050), (0.0160, 0.2300), (0.0108, 0.2500), (0.0100, 0.3010)], 6)
    outer = k.curve([(0.0118, 0.3030), (0.0146, 0.3000), (0.0146, 0.2900), (0.0130, 0.2870), (0.0134, 0.2500), (0.0190, 0.2310), (0.0325, 0.2070), (0.0368, 0.1770), (0.0370, 0.1000), (0.0368, 0.0120), (0.0340, 0.0010), (0.0290, 0.0), (0.0160, 0.0070), (0.0, 0.0120)], 6)
    ob = k.lathe(name, [(max(0.0, q[0]), q[1]) for q in np.concatenate([inner, outer])], M["green glass"], 80)
    ob.location = (x, y, z)
    w = k.lathe(name + "_wine", _fill([q for q in inner if q[1] >= 0.0085], 0.02 + 0.2 * fill), M["wine"], 72)
    w.location = (x, y, z)
    return ob


def flame(name, p, size=1.0, lean=(0.0, 0.0), seed=1):
    """One flame, its foot at p (the wick's shoulder). It moves with the scene's frame: three slow shape keys, each on its own noise."""
    h, n = 0.0300 * size, 40
    t = np.linspace(0, 1, 44)
    r = 0.0043 * size * np.sin(np.pi * t ** 0.55) ** 0.80 * (1 - 0.42 * t) * 1.30 + 0.0003
    r[0], r[-1] = 0.0010, 0.0
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V, F = k.lathe_geo([(q, z * h - 0.0035) for q, z in zip(r, t)], n)
    tn = np.clip((V[:, 2] + 0.0035) / h, 0, 1)
    V[:, 0] += lean[0] * h * tn ** 1.7
    V[:, 1] += lean[1] * h * tn ** 1.7
    ob = k.mesh(name, V, F, M["flame"], tone=tn)
    ob.location = p
    ob.visible_shadow = ob.visible_diffuse = False
    ob.shape_key_add(name="Basis")
    for i, (dx, dy, dz) in enumerate(((0.30, 0.05, 0.0), (0.0, 0.26, 0.0), (0.0, 0.0, 0.30))):
        key = ob.shape_key_add(name=f"k{i}")
        q = V.copy()
        q[:, 0] += dx * h * tn ** 1.9
        q[:, 1] += dy * h * tn ** 1.9
        q[:, 2] += dz * h * tn ** 1.4
        key.data.foreach_set("co", q.astype(np.float32).ravel())
        key.slider_min, key.slider_max = -1.0, 1.0
        alive(key, "value", 0.0, (0.16, 0.13, 0.26)[i], (21.0, 27.0, 9.0)[i], seed * 13.7 + i * 91)
    return ob


def alive(thing, path, rest, amount, period, phase):
    """Keep a value moving round `rest` with the scene's frames (an f-curve with noise), still and the same at any one frame."""
    thing.keyframe_insert(path, frame=1) if not hasattr(thing, "id_data") else thing.keyframe_insert(data_path=path, frame=1)
    owner = thing.id_data
    act = owner.animation_data.action
    curves = act.fcurves if hasattr(act, "fcurves") else [c for la in act.layers for s in la.strips for b in s.channelbags for c in b.fcurves]
    want = thing.path_from_id(path) if hasattr(thing, "path_from_id") and thing != owner else path
    for c in curves:
        if c.data_path == want:
            n = c.modifiers.new("NOISE")
            n.strength, n.scale, n.phase, n.depth = amount * 2, period, phase, 1


def candle(name, x, y, z, h=0.20, r=0.0108, seed=1, watts=1.0, size=1.0, lean=(0.0, 0.0), turn=0.0, low=0.0, run=None):
    """A burning candle standing at x, y, z (its foot), some of it run down its side. Returns the flame's place. `low`: one more lamp so many metres
    further down, for a shot in which it burns down (romania_table_move: burn)."""
    rng = np.random.default_rng(seed)
    n, rows = 64, 90
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    q = np.linspace(0, 1, rows)
    Z = q * h
    R = np.repeat((r * (1.10 - 0.10 * q))[:, None], n, 1)
    for _ in range(int(rng.integers(3, 6))):                       # runs of wax, each ending in a bead
        an, L, w = rng.uniform(0, 6.28), rng.uniform(0.25, 0.85) * min(h, 0.13), rng.uniform(0.16, 0.30)
        d = np.angle(np.exp(1j * (a - an - 0.10 * np.sin(Z[:, None] / 0.02))))
        end = h - L
        bead = 1 + 1.3 * np.exp(-((Z - end - 0.002) / 0.0035) ** 2)
        R = R + 0.0014 * np.exp(-(d / w) ** 2) * (smooth((Z - end) / 0.003) * bead)[:, None]
    if run:                                                        # one that everybody sees: (which way, how long), wandering a little, thin above and fat where it stopped
        an, end = math.radians(run[0]), h - run[1]
        d = np.angle(np.exp(1j * (a - an - 0.16 * np.sin(Z[:, None] / 0.014) - 0.05 * np.sin(Z[:, None] / 0.0047))))
        w = 0.15 + 0.13 * np.exp(-((Z - end - 0.004) / 0.006) ** 2) + 0.10 * smooth((Z - h + 0.012) / 0.010)
        R = R + (0.0021 + 0.0022 * np.exp(-((Z - end - 0.0032) / 0.0042) ** 2))[:, None] * np.exp(-(d / w[:, None]) ** 2) * smooth((Z - end) / 0.0030)[:, None]
    R = R * (1 + 0.012 * noise(a[None] * 2.0, Z[:, None] / 0.012, seed))
    lip = 0.0020 * np.maximum(0, np.sin(a * 2 + rng.uniform(0, 6))) + 0.0012 * np.sin(a * 3 + rng.uniform(0, 6))
    V = [np.stack([R[i] * np.cos(a), R[i] * np.sin(a), np.full(n, Z[i] - h) + lip * smooth((q[i] - 0.93) / 0.07)], 1) for i in range(rows)]
    for f, dz in ((0.94, 0.0010), (0.84, 0.0002), (0.72, -0.0022), (0.50, -0.0036), (0.20, -0.0040)):
        V.append(np.stack([R[-1] * f * np.cos(a), R[-1] * f * np.sin(a), lip * max(0, (f - 0.6) / 0.4) + dz], 1))
    V = np.concatenate(V)
    m = rows + 5
    F = [k.grid_faces(n, m, wrap=True), (np.arange(n) + (m - 1) * n)[None].astype(np.int32)]
    ob = k.mesh(name, V, F, M["wax"])
    ob.location, ob.rotation_euler = (x, y, z + h), (0, 0, math.radians(turn))
    pool = k.mesh(name + "_pool", *k.lathe_geo([(R[-1].min() * 0.86, 0.0), (R[-1].min() * 0.5, -0.0006), (0.0, -0.0006)], 40), M["wax"])
    pool.location = (x, y, z + h - 0.0012)
    w = k.curve([(0, 0, -0.005), (0.0002, 0, 0.003), (0.0010, 0.0004, 0.0078), (0.0026, 0.0008, 0.0108)], 6)
    k.tube(name + "_wick", w + np.array((x, y, z + h)), np.linspace(0.00085, 0.00065, len(w)), M["wick"], 8)
    k.tube(name + "_ember", w[-5:] + np.array((x, y, z + h)), 0.00078, M["wick glow"], 8)
    p = (x, y, z + h + 0.0052)
    flame(name + "_flame", p, size, lean, seed)                    # this one is for mirrors and glasses; the one we look at is drawn by romania_table_alive
    la.moving("flame", name, at=p, size=size, lean=lean, seed=seed, light=name, pair=True, wide=0.060 * size, low=0.007, high=0.066 * size)
    for n, s, down in (("_light", 1, 0.0), ("_light2", -1, 0.0)) + ((("_light3", 0, low),) if low else ()):      # two places the flame leans to: shadows move when one gives way to the other
        w_ = watts * (0.5 if s else 1.0)
        li = k.light(name + n, "POINT", (x + lean[0] * 0.01 + s * 0.0075, y + lean[1] * 0.01 + s * 0.0045, z + h + 0.022 * size - down), CANDLE, w_, shadow_soft_size=0.0095)
    return (x, y, z + h + 0.020 * size)


def stick(name, x, y, z, h=0.115, turn=0.0):
    """A plain turned brass candlestick. Returns the height its candle stands at."""
    P = k.curve([(0.0, h - 0.020), (0.0112, h - 0.019), (0.0114, h + 0.001), (0.0134, h + 0.002), (0.0180, h - 0.001), (0.0182, h - 0.004), (0.0136, h - 0.0075), (0.0122, h - 0.018), (0.0085, h - 0.026), (0.0070, h - 0.036),
                 (0.0125, h - 0.046), (0.0075, h - 0.056), (0.0062, h * 0.42), (0.0080, h * 0.30), (0.0150, h * 0.24), (0.0110, h * 0.20), (0.0200, h * 0.13), (0.0385, 0.0080), (0.0420, 0.0050), (0.0425, 0.0010), (0.0410, 0.0), (0.0, 0.0012)], 5)
    ob = k.lathe(name, [(max(0.0, q[0]), q[1]) for q in P], M["brass"], 72)
    ob.location = (x, y, z)
    return z + h - 0.018


def saucer_stick(name, x, y, z, turn=0.0):
    """A chamber candlestick: a dish with a turned-up edge, a socket, a ring for the finger."""
    P = k.curve([(0.0, 0.0050), (0.0100, 0.0052), (0.0104, 0.0060), (0.0108, 0.0300), (0.0122, 0.0318), (0.0158, 0.0310), (0.0154, 0.0292), (0.0126, 0.0270), (0.0122, 0.0080), (0.0160, 0.0042), (0.0300, 0.0034), (0.0430, 0.0044), (0.0505, 0.0105), (0.0528, 0.0125), (0.0540, 0.0115),
                 (0.0518, 0.0085), (0.0440, 0.0015), (0.0400, 0.0), (0.0, 0.0006)], 5)
    h = k.empty(name + "_at", (x, y, z), turn)
    k.lathe(name, [(max(0.0, q[0]), q[1]) for q in P], M["brass"], 84, parent=h)
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    k.tube(name + "_ring", np.stack([0.0640 + 0.0135 * np.cos(a), np.zeros(30), 0.0115 + 0.0115 * np.sin(a)], 1), 0.0023, M["brass"], 10, parent=h, closed=True)
    return z + 0.0062


def fork(name, x, y, z, turn, tilt=0.0, m="steel"):
    """Lies with its handle toward -y of its own."""
    h = k.empty(name + "_at", (x, y, z), turn, tilt=(tilt, 0))
    s = np.linspace(0, 1, 40)
    P = np.stack([np.zeros(40), -0.098 + 0.135 * s, 0.0016 + 0.0062 * np.sin(np.pi * np.clip(s * 1.05, 0, 1)) ** 1.3], 1)
    w = np.interp(s, (0, 0.05, 0.12, 0.35, 0.62, 0.80, 0.92, 1.0), (0.0085, 0.0165, 0.0180, 0.0120, 0.0066, 0.0070, 0.0150, 0.0215))
    t = np.interp(s, (0, 0.5, 0.8, 1.0), (0.0019, 0.0026, 0.0025, 0.0017))
    k.sweep(name, P, np.stack([k.rrect(a, b, b * 0.45, 3) for a, b in zip(w, t)]), M[m], parent=h)
    for i in range(4):
        x0 = (i - 1.5) * 0.0058
        q = k.curve([(x0 * 0.96, 0.034, 0.0019), (x0, 0.050, 0.0012), (x0, 0.068, 0.0022), (x0 * 0.98, 0.0860, 0.0070)], 6)
        u = np.linspace(0, 1, len(q))
        k.sweep(f"{name}_tine{i}", q, np.stack([k.rrect(0.0034 * (1 - 0.45 * a ** 3), 0.0018 * (1 - 0.5 * a ** 3), 0.0007, 2) for a in u]), M[m], parent=h)
    return h


def spoon(name, x, y, z, turn, tilt=0.0, m="steel", size=1.0):
    h = k.empty(name + "_at", (x, y, z), turn, tilt=(tilt, 0))
    h.scale = (size,) * 3
    s = np.linspace(0, 1, 36)
    P = np.stack([np.zeros(36), -0.098 + 0.130 * s, 0.0016 + 0.0068 * np.sin(np.pi * np.clip(s * 1.02, 0, 1)) ** 1.3], 1)
    w = np.interp(s, (0, 0.05, 0.12, 0.35, 0.70, 0.93, 1.0), (0.0085, 0.0165, 0.0180, 0.0120, 0.0062, 0.0072, 0.0120))
    t = np.interp(s, (0, 0.5, 0.8, 1.0), (0.0019, 0.0026, 0.0028, 0.0018))
    k.sweep(name, P, np.stack([k.rrect(a, b, b * 0.45, 3) for a, b in zip(w, t)]), M[m], parent=h)
    nu, nv = 40, 16
    a, r = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, 1, nv))
    c, q = np.cos(a), np.sin(a)
    bx, by = 0.0205 * c * (1 - 0.10 * q), 0.030 * q
    zz = 0.0050 - 0.0078 * (1 - r ** 2.1)
    top = np.stack([bx * r, 0.060 + by * r, zz + 0.0026], -1).reshape(-1, 3)
    low = np.stack([bx * r, 0.060 + by * r, zz + 0.0014], -1).reshape(-1, 3)
    f = k.grid_faces(nu, nv, wrap=True)
    e = np.arange(nu) + (nv - 1) * nu
    F = np.concatenate([f, f[:, ::-1] + nu * nv, np.stack([e, e + nu * nv, np.roll(e, -1) + nu * nv, np.roll(e, -1)], 1)])
    k.mesh(name + "_bowl", np.concatenate([top, low]), F, M[m], parent=h)
    return h


def knife(name, x, y, z, turn, m="steel"):
    h = k.empty(name + "_at", (x, y, z), turn)
    s = np.linspace(0, 1, 30)
    P = np.stack([np.zeros(30), -0.105 + 0.098 * s, np.full(30, 0.0042)], 1)
    w = np.interp(s, (0, 0.05, 0.2, 0.8, 1.0), (0.0110, 0.0185, 0.0180, 0.0125, 0.0120))
    t = np.interp(s, (0, 0.05, 0.9, 1.0), (0.0052, 0.0080, 0.0066, 0.0040))
    k.sweep(name, P, np.stack([k.rrect(a, b, b * 0.42, 4) for a, b in zip(w, t)]), M[m], parent=h)
    u = np.linspace(0, 1, 26)
    edge, back = -0.0085 * np.sin(np.pi * np.clip(0.18 + 0.66 * u, 0, 1)) ** 0.7 * (1 - u ** 7 * 0.45), 0.0070 - 0.0035 * u ** 4
    yy = -0.008 + 0.112 * u
    V, low = [], 0.0034 - 0.0031 * u                             # the blade comes down to the cloth at its tip: the handle is the thick end
    for dz in (0.0, 0.0012):
        V += [np.stack([edge, yy, low + dz * 0.5], 1), np.stack([back, yy, low + dz], 1)]
    V = np.concatenate(V)
    i = np.arange(25)
    F = np.concatenate([np.stack([i + 52, i + 78, i + 79, i + 53], 1), np.stack([i, i + 1, i + 27, i + 26], 1), np.stack([i, i + 52, i + 53, i + 1], 1), np.stack([i + 26, i + 27, i + 79, i + 78], 1), np.array([[25, 77, 103, 51], [0, 26, 78, 52]])])
    k.soften(k.mesh(name + "_blade", V, F, M[m], False, parent=h), 0.0003, 2)
    return h


def bowl(name, x, y, z, r=0.155, h=0.080, m="pottery", turn=0.0, foot=0.45, lip=0.006):
    """A thick country bowl."""
    inner = k.curve([(0.0, 0.0140), (r * 0.30, 0.0150), (r * 0.58, h * 0.34), (r * 0.82, h * 0.68), (r * 0.955, h * 0.96)], 7)
    outer = k.curve([(r * 0.985, h), (r, h - 0.003), (r * 0.985, h - 0.010), (r * 0.87, h * 0.62), (r * 0.66, h * 0.26), (r * (foot + 0.03), 0.0110), (r * foot, 0.0040), (r * foot, 0.0), (r * (foot - 0.07), 0.0), (r * (foot - 0.09), 0.0045), (0.0, 0.0045)], 6)
    ob = k.lathe(name, [(max(0.0, q[0]), q[1]) for q in np.concatenate([inner, outer])], M[m], 110, jitter=lambda a, z_: 1 + 0.004 * np.sin(2 * a + 1) + 0.002 * np.sin(5 * a))
    ob.location, ob.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return ob


def spectacles(name, x, y, z, turn, m="brass"):
    """Somebody's reading glasses, folded and laid down on their rims."""
    h = k.empty(name + "_at", (x, y, z), turn)
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    for s in (-1, 1):
        c, q = np.cos(a), np.sin(a)
        P = np.stack([s * 0.0335 + 0.0245 * np.sign(c) * np.abs(c) ** 0.82, np.full(48, 0.0), 0.0195 + 0.0185 * np.sign(q) * np.abs(q) ** 0.86], 1)
        P[:, 1] = 0.0016 * (1 - ((P[:, 0] - s * 0.0335) / 0.0245) ** 2)
        k.tube(f"{name}_rim{s}", P, 0.00085, M[m], 8, parent=h, closed=True)
        c0 = P.mean(0)
        V = np.concatenate([P * 1.0, c0[None], P + (0, 0.0016, 0), (c0 + (0, 0.0016, 0))[None]])
        i = np.arange(48)
        j = (i + 1) % 48
        F = [np.concatenate([np.stack([i, j, np.full(48, 48)], 1), np.stack([j + 49, i + 49, np.full(48, 97)], 1)]), np.stack([j, i, i + 49, j + 49], 1)]
        k.mesh(f"{name}_lens{s}", V, F, M["glass"], parent=h)
        arm = k.curve([(s * 0.0585, 0.0006, 0.0265), (s * 0.0612, 0.0050, 0.0265), (s * 0.0560, 0.0088 + 0.0022 * (s > 0), 0.0255), (s * 0.0100, 0.0102 + 0.0026 * (s > 0), 0.0200), (-s * 0.0420, 0.0108 + 0.0026 * (s > 0), 0.0130), (-s * 0.0600, 0.0110 + 0.0026 * (s > 0), 0.0040)], 8)
        k.tube(f"{name}_arm{s}", arm, np.interp(np.linspace(0, 1, len(arm)), (0, 0.6, 0.72, 1), (0.0008, 0.0008, 0.0016, 0.0018)), M[m], 8, parent=h)
    b = np.linspace(-1, 1, 12)
    k.tube(name + "_bridge", np.stack([b * 0.0095, 0.0012 * (1 - b * b), 0.0235 + 0.0042 * (1 - b * b)], 1), 0.0009, M[m], 8, parent=h)
    return h
