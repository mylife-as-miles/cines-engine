"""girl_room in full colour (22 Dec, design/COLOR_V2.md): the room's paint, its patchwork cover, its plants and its string of
unlit fairy lights. A warm, loved room: lavender-blue walls, cream trim, honey oak, a cover in coral, teal, yellow and white,
real green plants in terracotta-pink pots. Everything is invented; nothing here records a real room (no picture, no
lettering, no brand). There is no orange: that colour is the film's signal and there is none in this set.

`paint()` replaces the materials that girl_room_set, _props and _v2 define, by name, before the set is built; `dress()` adds
the props and gives the two pillows their colours after it. All colours are scene linear.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import girl_room_mats as mt
import girl_room_set as st

M = mt.M
CREAM = (0.74, 0.66, 0.52)
CORAL = (0.70, 0.155, 0.125)
TEAL = (0.025, 0.250, 0.255)
YELLOW = (0.80, 0.520, 0.095)
WHITE = (0.80, 0.755, 0.66)
BLUE = (0.120, 0.265, 0.560)
ROSE = (0.66, 0.270, 0.310)


# ---------------------------------------------------------------- surfaces that need more than a colour
def wall(name, a, b, scuff):
    """Matt wall paint with life in it: two neighbouring hues that drift into each other over a metre or so, the roller's
    stipple, a paler rubbed zone at hand and chair height, a little grime in the corners in the paint's own hue."""
    m, nt, bs = mt._new(name)
    o = mt._pos(nt)
    f = mt._math
    _, _, z = mt._xyz(nt, o)
    slow = mt._noise(nt, o, 0.9, 4.0, 0.6)
    broad = mt._noise(nt, o, 2.6, 4.0, 0.6)
    stip = mt._noise(nt, o, 300.0, 4.0, 0.62)
    col = mt._mix(nt, mt._maprange(nt, slow, 0.34, 0.66, 0.0, 1.0), a, b)
    col = mt._mix(nt, mt._maprange(nt, broad, 0.35, 0.68, 0.0, 0.34), col, tuple(c * 0.76 for c in a))
    rub = f(nt, "MULTIPLY", mt._band(nt, z, 0.25, 0.95, 0.18), mt._maprange(nt, mt._noise(nt, o, 9.0, 5.0, 0.7), 0.52, 0.72, 0.0, 0.40))
    col = mt._mix(nt, rub, col, scuff)
    col = mt._mix(nt, mt._maprange(nt, stip, 0.35, 0.65, 0.0, 0.08), col, tuple(c * 0.85 for c in a))
    col = mt._mix(nt, mt._maprange(nt, mt._ao(nt, 0.25), 0.35, 1.0, 0.30, 0.0), col, tuple(c * 0.40 for c in a))
    mt._link(nt, col, bs.inputs["Base Color"])
    r = mt._maprange(nt, broad, 0.3, 0.7, 0.80, 0.90)
    mt._link(nt, f(nt, "SUBTRACT", r, f(nt, "MULTIPLY", rub, 0.25)), bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.3
    wave = mt._bump(nt, bs, broad, 0.06, 0.0015)
    mt._bump(nt, bs, stip, 0.6, 0.0002, extra=wave.outputs["Normal"])
    return mt._remember(name, m)


def patchwork(name, box=0.205):
    """A hand-sewn cover, in the cloth's UV (metres): every other square is a pale print, the squares between take one of the
    four colours; within them plain cloth, narrow stripes, small dots and gingham, each a little faded by washing. The
    squares are sewn: a sunk seam, the filling puffed between."""
    m, nt, b = mt._new(name)
    f = mt._math
    o = mt._uv(nt)
    u, v, _ = mt._xyz(nt, o)
    gu, gv = f(nt, "DIVIDE", f(nt, "ADD", u, 10 * box), box), f(nt, "DIVIDE", v, box)
    iu, iv = f(nt, "FLOOR", gu), f(nt, "FLOOR", gv)
    fu, fv = f(nt, "SUBTRACT", gu, iu), f(nt, "SUBTRACT", gv, iv)
    cell = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, iu, cell.inputs["X"])
    mt._link(nt, iv, cell.inputs["Y"])
    wn = mt._n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    mt._link(nt, cell.outputs[0], wn.inputs["Vector"])
    ra, rb, rc = mt._xyz(nt, wn.outputs["Color"])
    pale = f(nt, "LESS_THAN", f(nt, "MODULO", f(nt, "ADD", iu, iv), 2.0), 0.5)

    def pick(value, colours):
        r = mt._n(nt, "ShaderNodeValToRGB")
        r.color_ramp.interpolation = "CONSTANT"
        e = r.color_ramp.elements                       # added in rising order: a ramp re-sorts itself whenever one is moved
        e[0].position, e[0].color = 0.0, (*colours[0], 1.0)
        e[1].position, e[1].color = 1 / len(colours), (*colours[1], 1.0)
        for k, c in enumerate(colours[2:], 2):
            e.new(k / len(colours)).color = (*c, 1.0)
        mt._link(nt, value, r.inputs["Fac"] if "Fac" in r.inputs else r.inputs[0])
        return r.outputs[0]
    # a walk through the colours along the diagonal, nudged by chance, so that two alike seldom meet
    walk = f(nt, "FRACT", f(nt, "ADD", f(nt, "MULTIPLY", f(nt, "ADD", f(nt, "MULTIPLY", iu, 2.0), f(nt, "MULTIPLY", iv, 3.0)), 0.1234),
                            f(nt, "MULTIPLY", ra, 0.14)))
    strong = pick(walk, (CORAL, TEAL, YELLOW, BLUE, ROSE, TEAL, CORAL, YELLOW))
    ink = pick(f(nt, "FRACT", f(nt, "ADD", walk, 0.41)), (CORAL, BLUE, TEAL, ROSE, YELLOW, CORAL, TEAL, BLUE))
    base = mt._mix(nt, pale, strong, WHITE)
    mark = mt._mix(nt, pale, tuple(c * 0.96 for c in WHITE), ink)
    # the prints
    def stripes(c, pitch, share):
        return mt._maprange(nt, f(nt, "ABSOLUTE", f(nt, "SUBTRACT", f(nt, "FRACT", f(nt, "DIVIDE", c, pitch)), 0.5)),
                            share / 2 - 0.03, share / 2 + 0.03, 1.0, 0.0)
    su, sv = stripes(u, 0.0205, 0.38), stripes(v, 0.0205, 0.38)
    ging = f(nt, "MULTIPLY", f(nt, "ADD", stripes(u, 0.041, 0.5), stripes(v, 0.041, 0.5)), 0.5)
    pu = f(nt, "SUBTRACT", f(nt, "FRACT", f(nt, "DIVIDE", u, 0.0293)), 0.5)
    row = f(nt, "FLOOR", f(nt, "DIVIDE", u, 0.0293))
    pv = f(nt, "SUBTRACT", f(nt, "FRACT", f(nt, "ADD", f(nt, "DIVIDE", v, 0.0293), f(nt, "MULTIPLY", row, 0.5))), 0.5)
    rr = f(nt, "SQRT", f(nt, "ADD", f(nt, "MULTIPLY", pu, pu), f(nt, "MULTIPLY", pv, pv)))
    dots = mt._maprange(nt, rr, 0.20, 0.26, 1.0, 0.0)
    def when(lo, hi, mask, amount):
        return f(nt, "MULTIPLY", f(nt, "MULTIPLY", f(nt, "GREATER_THAN", rb, lo), f(nt, "LESS_THAN", rb, hi)), f(nt, "MULTIPLY", mask, amount))
    p = f(nt, "MAXIMUM", when(0.38, 0.52, su, 0.85), when(0.52, 0.63, sv, 0.85))
    p = f(nt, "MAXIMUM", p, f(nt, "MAXIMUM", when(0.63, 0.83, dots, 0.9), when(0.83, 1.01, ging, 0.8)))
    col = mt._mix(nt, p, base, mark)
    # washing: each square fades by its own amount, the crowns of the puffs more
    du = f(nt, "ABSOLUTE", f(nt, "SUBTRACT", fu, 0.5))
    dv = f(nt, "ABSOLUTE", f(nt, "SUBTRACT", fv, 0.5))
    d = f(nt, "MAXIMUM", du, dv)
    puff = mt._maprange(nt, f(nt, "POWER", f(nt, "MULTIPLY", d, 2.0), 3.0), 0.0, 1.0, 1.0, 0.0)
    mott = mt._noise(nt, o, 7.0, 4.0, 0.65)
    fade = f(nt, "ADD", f(nt, "MULTIPLY", rc, 0.12), f(nt, "MULTIPLY", mt._maprange(nt, mott, 0.35, 0.7, 0.0, 0.16), puff))
    col = mt._mix(nt, fade, col, WHITE)
    valley = f(nt, "MULTIPLY", f(nt, "SUBTRACT", 1.0, puff), 0.35)
    col = mt._mix(nt, valley, col, mt._mix(nt, 1.0, col, (0.52, 0.48, 0.50), "MULTIPLY"))
    seam = mt._maprange(nt, d, 0.484, 0.497, 0.0, 0.55)
    col = mt._mix(nt, seam, col, mt._mix(nt, 1.0, col, (0.36, 0.33, 0.36), "MULTIPLY"))
    mt._link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.84
    b.inputs["Specular IOR Level"].default_value = 0.22
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Sheen Roughness"].default_value = 0.45
    weave = mt._weave(nt, o, 0.0006)
    mt._bump(nt, b, f(nt, "ADD", puff, f(nt, "MULTIPLY", weave, 0.02)), 0.55, 0.011)
    return mt._remember(name, m)


def green(name, dark, lite, vein, through=0.35):
    """A living leaf (UV: u across -1..1, v along 0..1): a paler midrib, a tone that differs from leaf to leaf, a waxy face,
    and light coming through it."""
    m, nt, b = mt._new(name)
    f = mt._math
    u, v, _ = mt._xyz(nt, mt._uv(nt))
    n = mt._noise(nt, mt._pos(nt), 11.0, 3.0, 0.6)
    col = mt._mix(nt, mt._maprange(nt, n, 0.32, 0.68, 0.0, 1.0), dark, lite)
    side = f(nt, "ABSOLUTE", u)
    ribs = f(nt, "ABSOLUTE", f(nt, "SUBTRACT", f(nt, "FRACT", f(nt, "SUBTRACT", f(nt, "MULTIPLY", v, 7.0), f(nt, "MULTIPLY", side, 2.4))), 0.5))
    col = mt._mix(nt, mt._maprange(nt, ribs, 0.0, 0.10, 0.22, 0.0), col, vein)
    col = mt._mix(nt, mt._maprange(nt, side, 0.03, 0.10, 0.75, 0.0), col, vein)
    mt._link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Specular IOR Level"].default_value = 0.45
    tl = mt._n(nt, "ShaderNodeBsdfTranslucent")
    mt._link(nt, mt._mix(nt, 1.0, col, (1.0, 0.95, 0.45), "MULTIPLY"), tl.inputs["Color"])
    mx = mt._n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = through
    mt._link(nt, b.outputs[0], mx.inputs[1])
    mt._link(nt, tl.outputs[0], mx.inputs[2])
    mt._link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return mt._remember(name, m)


def terracotta(name, rgb):
    """An unglazed pink clay pot: the turning's fine rings, pale lime bloom creeping up from the foot."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    f = mt._math
    _, _, z = mt._xyz(nt, o)
    n = mt._noise(nt, o, 26.0, 5.0, 0.65)
    col = mt._mix(nt, mt._maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.82 for c in rgb), tuple(min(1.0, c * 1.12) for c in rgb))
    bloom = f(nt, "MULTIPLY", mt._maprange(nt, z, 0.0, 0.05, 0.75, 0.10), mt._maprange(nt, mt._noise(nt, o, 48.0, 4.0, 0.7), 0.44, 0.66, 0.0, 1.0))
    col = mt._mix(nt, bloom, col, (0.72, 0.58, 0.50))
    mt._link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.25
    rings = f(nt, "SINE", f(nt, "MULTIPLY", z, 2600.0))
    mt._bump(nt, b, f(nt, "ADD", f(nt, "MULTIPLY", rings, 0.25), n), 0.25, 0.0006)
    return mt._remember(name, m)


# ---------------------------------------------------------------- the paint
def paint():
    wall("wall", (0.265, 0.305, 0.600), (0.400, 0.350, 0.600), (0.52, 0.52, 0.70))
    mt.wall_paint("ceiling", (0.74, 0.68, 0.60), rough=0.92, grime=0.12)
    mt.enamel("trim", CREAM)
    mt.enamel("door", (0.75, 0.67, 0.54), rough=0.36)
    mt.enamel("desk_white", (0.75, 0.665, 0.52), rough=0.38)
    mt.plastic("vinyl", (0.74, 0.68, 0.56), rough=0.4)
    mt.plastic("switch", (0.74, 0.67, 0.55), rough=0.35)
    mt.oak_floor("floor", light=(0.50, 0.285, 0.120), dark=(0.27, 0.135, 0.050))
    mt.metal("nickel", (0.76, 0.56, 0.28), rough=0.30)                     # brushed brass
    M["chrome"] = M["nickel"]
    mt.metal("hinge", (0.55, 0.40, 0.21), rough=0.38)
    mt.curtain("curtain", (0.68, 0.360, 0.390), trans=0.45)
    mt.curtain("shade", (0.76, 0.67, 0.50), trans=0.45)
    mt.fabric("upholstery", (0.050, 0.085, 0.230), rough=0.9, pitch=0.0011, bump=0.18, sheen=0.4, cvar=0.14)
    mt.fabric("mattress", (0.72, 0.65, 0.54), rough=0.85)
    patchwork("comforter")
    mt.fabric("pillow_coral", (0.74, 0.240, 0.225), rough=0.8, pitch=0.0005, bump=0.05, sheen=0.35, slub=0.12, cvar=0.10)
    mt.fabric("pillow_blue", (0.105, 0.240, 0.540), rough=0.8, pitch=0.0005, bump=0.05, sheen=0.35, slub=0.12, cvar=0.10)
    mt.knit("throw", (0.80, 0.595, 0.330), uv=True)
    mt.rug("rug", field=(0.018, 0.150, 0.165), border=(0.72, 0.61, 0.43), size=(st.RUG["sx"], st.RUG["sy"]), lines=0.62,
           edge=(0.60, 0.17, 0.14))
    mt.enamel("chair_paint", (0.060, 0.300, 0.285), rough=0.42, grime=0.35)
    mt.pbr("bed_foot", (0.16, 0.075, 0.032), rough=(0.4, 0.55), stretch=(12, 12, 1))
    mt.powder("lamp_body", (0.74, 0.47, 0.085))                           # butter yellow
    mt.pbr("lamp_inner", (0.82, 0.76, 0.64), rough=(0.5, 0.6), spec=0.3)
    mt.glow("lamp_bulb", (1.0, 1.0, 1.0), 9.0)
    mt.frosted("hall_dome", (1.0, 1.0, 1.0), 9.0)
    mt.pbr("room_dome", (0.76, 0.70, 0.60), rough=(0.25, 0.35), spec=0.5)
    mt.pbr("cord_dark", (0.030, 0.035, 0.070), rough=(0.45, 0.55))
    # what lies about
    mt.nylon("pack", (0.060, 0.140, 0.360))                                # denim blue
    mt.nylon("pack_dark", (0.026, 0.055, 0.155), rough=(0.62, 0.74), pitch=0.0011)
    mt.fabric("pack_web", (0.34, 0.165, 0.070), rough=0.7, pitch=0.0012, bump=0.3, sheen=0.25, slub=0.1)
    mt.plastic("buckle", (0.36, 0.18, 0.08), rough=0.5)
    mt.pbr("zip_metal", (0.70, 0.50, 0.24), rough=(0.3, 0.42), metal=0.9)
    mt.pbr("cable", (0.76, 0.70, 0.60), rough=(0.38, 0.46), spec=0.4, cvar=0.03)
    mt.plastic("plug", (0.77, 0.71, 0.61), rough=0.3)
    cloth = dict(rough=(0.7, 0.86), bump=0.08, bscale=420.0, grime=0.15, cvar=0.16)
    mt.pbr("book_a", (0.025, 0.215, 0.235), **cloth)
    mt.pbr("book_b", (0.520, 0.085, 0.215), **cloth)         # raspberry: under the lamp a coral board went the signal's orange
    mt.pbr("book_c", (0.76, 0.50, 0.12), **cloth)
    mt.pbr("book_d", (0.30, 0.50, 0.36), **cloth)
    for i, rgb in enumerate(((0.58, 0.110, 0.100), (0.76, 0.53, 0.14), (0.030, 0.230, 0.245), (0.235, 0.075, 0.240), (0.72, 0.62, 0.46),
                             (0.075, 0.170, 0.450), (0.125, 0.290, 0.110))):
        mt.pbr(f"book_s{i}", rgb, **cloth)
    mt.paper("pages", (0.74, 0.66, 0.50), pages=True)
    terracotta("ceramic", (0.62, 0.245, 0.175))
    mt.pbr("soil", (0.060, 0.036, 0.022), rough=(0.85, 0.95), bump=0.3, bscale=300.0)
    mt.leaf("leaf", (0.085, 0.235, 0.065))
    green("leaf_round", (0.045, 0.190, 0.045), (0.120, 0.330, 0.070), (0.36, 0.52, 0.20))
    green("leaf_trail", (0.060, 0.215, 0.040), (0.200, 0.400, 0.070), (0.46, 0.58, 0.20))
    mt.pbr("stem", (0.17, 0.26, 0.08), rough=(0.5, 0.6))
    for nm, rgb in (("pencil_g", (0.70, 0.45, 0.07)), ("pen_w", (0.62, 0.15, 0.20)), ("pen_b", (0.05, 0.15, 0.46)),
                    ("pencil_s", (0.04, 0.32, 0.27))):
        mt.plastic(nm, rgb, rough=0.4)
    mt.pbr("pencil_wood", (0.62, 0.42, 0.22), rough=(0.6, 0.7))
    mt.plastic("phones", (0.70, 0.52, 0.44), rough=0.45)
    mt.fabric("phones_pad", (0.42, 0.17, 0.17), rough=0.6, pitch=0.0005, bump=0.05, sheen=0.3, slub=0.05)
    mt.powder("bottle", (0.045, 0.340, 0.285), rough=0.55)
    mt.fabric("folded_a", (0.64, 0.200, 0.170), rough=0.9, pitch=0.0007, bump=0.2, sheen=0.5)
    mt.fabric("folded_b", (0.070, 0.135, 0.330), rough=0.9, pitch=0.0007, bump=0.2, sheen=0.5)
    mt.fabric("folded_c", (0.72, 0.500, 0.150), rough=0.9, pitch=0.0009, bump=0.25, sheen=0.5)
    mt.plastic("hanger", (0.60, 0.290, 0.300), rough=0.4)
    mt.plastic("hanger_b", (0.070, 0.330, 0.330), rough=0.42)
    mt.pbr("drawer_box", (0.55, 0.340, 0.155), rough=(0.55, 0.7), stretch=(1, 12, 1), cvar=0.14, nscale=9.0)
    # fairy lights, unlit: a green wire, small clear bulbs with a brass foot
    mt.plastic("fairy_wire", (0.050, 0.150, 0.080), rough=0.5)
    mt.plastic("fairy_bulb", (0.80, 0.700, 0.460), rough=0.12, spec=0.7)


# ---------------------------------------------------------------- plants
def _leaf(bm, uvl, base, along, up, ln, wd, cup=0.18, droop=0.25, heart=0.0, nl=9, nw=4):
    """One leaf added to `bm`: from `base` along `along`, its face to `up`, `heart` pulling its foot into two lobes."""
    along = along.normalized()
    side = along.cross(up).normalized()
    up = side.cross(along).normalized()
    rows = []
    for i in range(nl + 1):
        t = i / nl
        half = wd / 2 * (math.sin(math.pi * min(1.0, 0.06 + 0.94 * t) ** (0.62 if heart else 0.85))) ** (0.62 if heart else 0.75)
        if i == nl:
            half = 0.0004
        row = []
        for j in range(nw + 1):
            v = -1 + 2 * j / nw
            back = heart * ln * abs(v) ** 1.5 * max(0.0, 1 - 3.2 * t)
            p = (base + along * (ln * t - back) + side * (half * v)
                 + up * (cup * half * v * v - droop * ln * t * t))
            row.append((bm.verts.new(p), (v, t)))
        rows.append(row)
    for i in range(nl):
        for j in range(nw):
            q = (rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])
            face = bm.faces.new([w[0] for w in q])
            face.smooth = True
            for loop, w in zip(face.loops, q):
                loop[uvl].uv = w[1]


def _pot(name, at, r, h):
    x, y, z = at
    st.lathe(name, [(0.0, 0.0), (r * 0.70, 0.0), (r * 0.73, 0.004), (r * 0.94, h * 0.74), (r * 0.95, h * 0.76), (r * 1.04, h * 0.765),
                    (r * 1.06, h * 0.78), (r * 1.09, h * 0.985), (r * 1.07, h), (r * 0.98, h), (r * 0.94, h * 0.93), (0.0, h * 0.93)],
             at, M["ceramic"], segs=56)
    st.lathe(name + "_dish", [(0.0, 0.0), (r * 0.98, 0.0), (r * 1.10, 0.010), (r * 1.08, 0.013), (r * 0.95, 0.005), (0.0, 0.005)], at,
             M["ceramic"], segs=48)
    st.cyl(name + "_soil", r * 0.94, 0.004, (x, y, z + h * 0.90), M["soil"], verts=36)
    return Vector((x, y, z + h * 0.90))


def round_plant(name, at, r=0.062, h=0.105, count=17, seed=5, reach=1.0):
    """A bushy round-leaved plant: a leaf like a coin on the end of each arching stem."""
    rnd = random.Random(seed)
    top = _pot(name + "_pot", at, r, h)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for k in range(count):
        a = 2.399963 * k + rnd.uniform(-0.2, 0.2)
        q = (k + 0.5) / count
        lean = math.radians(12 + 62 * q ** 0.8)
        ln = reach * rnd.uniform(0.85, 1.1) * (0.200 - 0.070 * q)
        out = Vector((math.cos(a), math.sin(a), 0.0))
        foot = top + out * (0.010 + 0.022 * q)
        mid = foot + (out * math.sin(lean * 0.55) + Vector((0, 0, math.cos(lean * 0.55)))) * ln * 0.55
        tip = mid + (out * math.sin(lean * 1.15) + Vector((0, 0, math.cos(lean * 1.15)))) * ln * 0.5
        st.tube(f"{name}_stem{k}", [tuple(foot), tuple(mid), tuple(tip)], 0.0013, M["stem"], res=2)
        face = (out * 0.55 + Vector((0, 0, 0.85))).normalized()
        size = reach * rnd.uniform(0.050, 0.074)
        down = (out - face * out.dot(face)).normalized()
        _leaf(bm, uvl, tip - down * size * 0.35, down, face, size, size * 1.02, cup=-0.10, droop=0.10)
    return st.link_bm(name + "_leaves", bm, M["leaf_round"])


def trailing_plant(name, at, edge_y, r=0.055, h=0.095, seed=8):
    """Heart-shaped leaves on long stems that climb out of the pot, cross the shelf's front edge at `edge_y` and hang."""
    rnd = random.Random(seed)
    top = _pot(name + "_pot", at, r, h)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    shelf = at[2]
    for k, (dx, drop) in enumerate(((-0.085, 0.20), (-0.030, 0.35), (0.018, 0.27), (0.060, 0.43), (0.105, 0.23))):
        x1 = at[0] + dx
        pts = [top + Vector((dx * 0.15, -0.012, 0.0)), top + Vector((dx * 0.45, -0.035, 0.040)),
               Vector((x1 - dx * 0.15, edge_y + 0.012, shelf + 0.034)), Vector((x1, edge_y - 0.022, shelf - 0.015))]
        steps = int(drop / 0.07) + 1
        for i in range(1, steps + 1):
            pts.append(Vector((x1 + 0.012 * math.sin(i * 1.7 + k), edge_y - 0.024 + 0.006 * math.cos(i * 1.3 + k), shelf - 0.015 - drop * i / steps)))
        st.tube(f"{name}_vine{k}", [tuple(p) for p in pts], 0.0014, M["stem"], res=2)
        for i in range(1, len(pts)):
            for w in ((0.35, 0.85) if i < 3 else (0.15, 0.62)):
                p = pts[i - 1].lerp(pts[i], w)
                s = 1 if (i * 2 + (w > 0.5)) % 2 else -1
                hang = i >= 3
                along = Vector((s * rnd.uniform(0.45, 0.9), -rnd.uniform(0.35, 0.7), -0.75 if hang else 0.10))
                face = Vector((s * 0.15, -0.85, 0.50)) if hang else Vector((0.0, -0.35, 0.9))
                taper = 1.0 - 0.35 * (i / len(pts))
                size = rnd.uniform(0.046, 0.060) * taper
                tip = p + along.normalized() * 0.012
                _leaf(bm, uvl, tip, along, face, size, size * 0.80, cup=0.16, droop=0.22, heart=0.16)
    return st.link_bm(name + "_leaves", bm, M["leaf_trail"])


# ---------------------------------------------------------------- fairy lights
def fairy_lights(name, hooks, sag, gap=0.085):
    """A string of small unlit bulbs hung from `hooks` (points on the walls), sagging `sag` between each two."""
    pts = []
    for a, b in zip(hooks[:-1], hooks[1:]):
        a, b = Vector(a), Vector(b)
        n = max(6, int((b - a).length / 0.05))
        for i in range(n if b != Vector(hooks[-1]) else n + 1):
            t = i / n
            pts.append(a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))))
    st.tube(name + "_wire", [tuple(p) for p in pts], 0.0013, M["fairy_wire"], res=2)
    rnd = random.Random(2)
    s, want = 0.0, gap * 0.5
    bulb = foot = None
    for a, b in zip(pts[:-1], pts[1:]):
        ln = (b - a).length
        while want <= s + ln:
            p = a.lerp(b, (want - s) / ln)
            tilt = (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), 0.0)
            if bulb is None:
                bulb = st.lathe(name + "_bulb", [(0.0, -0.026), (0.0030, -0.0250), (0.0056, -0.0205), (0.0060, -0.0160), (0.0040, -0.0095),
                                                 (0.0, -0.0090)], tuple(p), M["fairy_bulb"], segs=16)
                foot = st.lathe(name + "_foot", [(0.0, -0.0098), (0.0036, -0.0096), (0.0036, -0.0010), (0.0, -0.0005)], tuple(p),
                                M["fairy_wire"], segs=12)
                pair = (bulb, foot)
            else:
                pair = []
                for src in (bulb, foot):
                    c = src.copy()
                    bpy.context.scene.collection.objects.link(c)
                    pair.append(c)
            for ob in pair:
                ob.location, ob.rotation_euler = p, tilt
            want += gap * rnd.uniform(0.92, 1.08)
        s += ln
    for i, p in enumerate(hooks):
        st.cyl(f"{name}_hook{i}", 0.004, 0.010, tuple(p), M["nickel"], rot=(math.radians(90), 0, 0), verts=14)


def dress():
    """After the set is built: colours the shared builders give to one name only, then the plants and the string."""
    for k, m in ((0, "pillow_coral"), (1, "pillow_blue")):
        bpy.data.objects[f"pillow{k}"].data.materials[0] = M[m]
    f = st.SHELF
    for ob in bpy.data.objects:                          # the snake plant moves in, so the trailing one hangs clear of the lamp
        if ob.name.startswith("plant_"):
            ob.location.x -= 0.215
    trailing_plant("trail", (f["x1"] - 0.115, 3.505, f["z"]), f["y0"])
    round_plant("coins", (0.185, 2.56, 0.80), reach=1.25)
    round_plant("sill", (st.WIN["cx"] - 0.43, st.R["y1"] - 0.024, st.WIN["z0"]), r=0.036, h=0.066, count=11, seed=12, reach=0.62)
    fairy_lights("fairy", [(0.012, 2.06, 2.10), (0.012, 2.85, 2.13), (0.014, 3.585, 2.10), (0.62, 3.588, 2.12), (1.20, 3.588, 2.10)], 0.13)
