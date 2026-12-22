"""Materials for the quiet hospital room (Cycles, Principled BSDF): two-tone oil paint with scuffs, worn marbled lino, a
washed polyester curtain with its net at the top, cotton sheets, a cellular blanket, enamelled steel, a paper-white lamp
shade, plum fleece. A plain, used room: nothing shines like new, no surface is one flat colour, nothing carries a mark or a
letter. Node helpers are basement_room_mats' own."""
import math

import bpy  # noqa: F401  (first)

import basement_room_mats as bm

_n, _link, _maprange, _math, _mul, _add, _inv, _mix, _noise = bm._n, bm._link, bm._maprange, bm._math, bm._mul, bm._add, bm._inv, bm._mix, bm._noise
_vor, _bump, _world, _obj, _xyz, _comb, _spec = bm._vor, bm._bump, bm._world, bm._obj, bm._xyz, bm._comb, bm._spec
M = {}


def _new(name):
    m = bpy.data.materials.new("sr " + name)
    m.use_nodes = True
    M[name] = m
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def wall(name, upper=(0.46, 0.41, 0.32), lower=(0.105, 0.205, 0.205), line=1.18):
    """Old gloss paint to shoulder height, matt distemper over it, a painted line between; roller marks, rubbed patches where
    beds and chairs have knocked, a few filled holes."""
    m, nt, b = _new(name)
    p = _world(nt)
    x, y, z = _xyz(nt, p)
    low = _maprange(nt, _add(nt, z, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, p, 7.0, 3.0), 0.5), 0.006)), line - 0.002, line + 0.002, 1.0, 0.0)
    rub = _maprange(nt, _noise(nt, p, 5.5, 6.0, 0.7, mapping=(1.0, 1.0, 2.6)), 0.56, 0.72, 0.0, 1.0)
    rub = _mul(nt, rub, _maprange(nt, z, 0.15, 1.0, 1.0, 0.25))
    big = _noise(nt, p, 1.1, 4.0, 0.6)
    up = _mix(nt, _maprange(nt, big, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.80 for c in upper), tuple(c * 1.10 for c in upper))
    up = _mix(nt, _maprange(nt, _noise(nt, p, 3.0, 6.0, 0.7, offset=(4.0, 2.0, 1.0)), 0.55, 0.75, 0.0, 0.35), up, (upper[0] * 0.62, upper[1] * 0.58, upper[2] * 0.50))
    lo = _mix(nt, _maprange(nt, big, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.78 for c in lower), tuple(c * 1.14 for c in lower))
    lo = _mix(nt, _math(nt, "MULTIPLY", rub, 0.55), lo, (0.24, 0.27, 0.22))
    col = _mix(nt, low, up, lo)
    stripe = _mul(nt, _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", z, line + 0.012)), 0.011, 0.013, 1.0, 0.0), 0.8)
    col = _mix(nt, stripe, col, (0.050, 0.085, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _mix(nt, low, (0.82, 0.82, 0.82), _mix(nt, rub, (0.36, 0.36, 0.36), (0.62, 0.62, 0.62))), b.inputs["Roughness"])
    _spec(b, 0.32)
    n0 = _bump(nt, None, _noise(nt, p, 160.0, 3.0, 0.6), 0.16, 0.0006)
    _bump(nt, b, _noise(nt, p, 6.0, 3.0, 0.5), 0.30, 0.004, normal=n0)
    return m


def lino(name="lino", a=(0.150, 0.088, 0.050), c2=(0.225, 0.150, 0.092)):
    """Marbled linoleum the colour of strong tea, polished for years: a dull shine with the lanes beds were wheeled along,
    black scuffs, welded joints."""
    m, nt, b = _new(name)
    p = _world(nt)
    x, y, z = _xyz(nt, p)
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    n3 = _n(nt, "ShaderNodeTexNoise")
    n3.inputs["Scale"].default_value = 2.2
    _link(nt, p, n3.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.55
    _link(nt, n3.outputs["Color"], sc.inputs[0])
    _link(nt, p, warp.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    q = warp.outputs[0]
    veins = _noise(nt, q, 9.0, 8.0, 0.72, mapping=(1.0, 0.35, 1.0))
    col = _mix(nt, _maprange(nt, veins, 0.35, 0.65, 0.0, 1.0), a, c2)
    col = _mix(nt, _maprange(nt, _noise(nt, q, 24.0, 6.0, 0.7, mapping=(1.0, 0.4, 1.0)), 0.58, 0.70, 0.0, 0.6), col, (0.070, 0.045, 0.032))
    worn = _maprange(nt, _noise(nt, p, 0.9, 5.0, 0.62), 0.42, 0.66, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", worn, 0.35), col, (0.25, 0.19, 0.13))
    sm = _maprange(nt, _noise(nt, p, 1.0, 2.0, 0.4, mapping=(3.0, 34.0, 1.0)), 0.735, 0.76, 0.0, 1.0)           # heel and rubber marks
    sm = _mul(nt, sm, _maprange(nt, _noise(nt, p, 1.7, 2.0), 0.48, 0.56, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", sm, 0.7), col, (0.030, 0.024, 0.020))
    fx = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", _add(nt, x, 10.35), 2.0)), 0.5))
    joint = _maprange(nt, fx, 0.0012, 0.0019, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.75), col, (0.060, 0.040, 0.028))
    _link(nt, col, b.inputs["Base Color"])
    ro = _add(nt, _maprange(nt, _noise(nt, p, 2.3, 6.0, 0.65), 0.3, 0.7, 0.24, 0.40), _math(nt, "MULTIPLY", worn, 0.14), _math(nt, "MULTIPLY", sm, 0.2))
    _link(nt, ro, b.inputs["Roughness"])
    _spec(b, 0.5)
    n0 = _bump(nt, None, _noise(nt, p, 1.4, 3.0, 0.5), 0.25, 0.010)                 # it lies on boards that are not quite level
    _bump(nt, b, _noise(nt, p, 95.0, 3.0, 0.6), 0.05, 0.0005, normal=n0)
    return m


def plain(name, rgb, rough=0.55, spec=0.4, var=0.16, scale=6.0, metal=0.0, wear=None, bump=0.0, clear=0.0):
    """One pigment that is never quite one: tone and shine wander; `wear`: a second colour that comes through in patches."""
    m, nt, b = _new(name)
    o = _obj(nt)
    k = _noise(nt, o, scale, 5.0, 0.62)
    col = _mix(nt, _maprange(nt, k, 0.3, 0.7, 0.0, 1.0), tuple(c * (1 - var) for c in rgb), tuple(c * (1 + var) for c in rgb))
    if wear:
        col = _mix(nt, _maprange(nt, _noise(nt, o, scale * 5.0, 6.0, 0.72), 0.62, 0.68, 0.0, 1.0), col, wear)
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, k, 0.3, 0.7, rough * 0.88, min(1.0, rough * 1.14)), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = clear
    _spec(b, spec)
    if bump:
        _bump(nt, b, _noise(nt, o, 260.0, 3.0, 0.6), bump, 0.0006)
    return m


def cloth(name, rgb, pitch=0.0007, rough=0.92, sheen=0.25, tint=None, var=0.10, bump=0.25, through=0.0, uv=True):
    """Woven cotton in its own UV metres; `through`: how much light comes through it."""
    m, nt, b = _new(name)
    if uv:
        tc = _n(nt, "ShaderNodeUVMap")
        v = tc.outputs["UV"]
    else:
        v = _obj(nt)
    x, y, _ = _xyz(nt, v)
    k = 2 * math.pi / pitch
    w = _add(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", x, k)), _math(nt, "SINE", _math(nt, "MULTIPLY", y, k)))
    n = _noise(nt, v, 9.0, 5.0, 0.6)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * (1 - var) for c in rgb), tuple(min(0.95, c * (1 + var)) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _spec(b, 0.2)
    b.inputs["Sheen Weight"].default_value = sheen
    if tint:
        b.inputs["Sheen Tint"].default_value = (*tint, 1.0)
    n0 = _bump(nt, None, _noise(nt, v, 60.0, 4.0, 0.6), bump, 0.0016)
    _bump(nt, b, _maprange(nt, w, -2, 2, 0, 1), bump, 0.00018, normal=n0)
    if through:
        t = _n(nt, "ShaderNodeBsdfTranslucent")
        _link(nt, col, t.inputs["Color"])
        mx = _n(nt, "ShaderNodeMixShader")
        mx.inputs[0].default_value = through
        _link(nt, b.outputs[0], mx.inputs[1])
        _link(nt, t.outputs[0], mx.inputs[2])
        _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def curtain(name="curtain", rgb=(0.200, 0.395, 0.375), lit=(0.56, 0.66, 0.53), net_from=1.45):
    """The bed curtain: washed-out green-blue polyester, its light side and its lit-through side not quite the same colour,
    a white net along the top (v above `net_from`) so that air and light come over it. UV in metres: u along, v up."""
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeUVMap")
    x, y, _ = _xyz(nt, tc.outputs["UV"])
    n = _noise(nt, tc.outputs["UV"], 2.2, 5.0, 0.6)
    fade = _maprange(nt, n, 0.3, 0.7, 0.0, 1.0)
    thread = _noise(nt, tc.outputs["UV"], 1.0, 3.0, 0.6, mapping=(900.0, 14.0, 1.0))
    col = _mix(nt, fade, tuple(c * 0.86 for c in rgb), tuple(c * 1.12 for c in rgb))
    col = _mix(nt, _maprange(nt, thread, 0.35, 0.7, 0.0, 0.28), col, tuple(c * 0.62 for c in rgb))
    hem = _maprange(nt, y, 0.052, 0.056, 1.0, 0.0)
    tr = _mix(nt, fade, tuple(c * 0.90 for c in lit), tuple(min(1, c * 1.08) for c in lit))
    tr = _mix(nt, _maprange(nt, thread, 0.35, 0.7, 0.0, 0.35), tr, tuple(c * 0.60 for c in lit))
    tr = _mix(nt, _math(nt, "MULTIPLY", hem, 0.65), tr, tuple(c * 0.30 for c in lit))
    seam = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", x, 1.37)), 0.5)), 0.0030, 0.0046, 1.0, 0.0)
    tr = _mix(nt, _math(nt, "MULTIPLY", seam, 0.5), tr, tuple(c * 0.35 for c in lit))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    _spec(b, 0.25)
    b.inputs["Sheen Weight"].default_value = 0.15
    _bump(nt, b, _noise(nt, tc.outputs["UV"], 14.0, 4.0, 0.6, mapping=(1.0, 0.25, 1.0)), 0.25, 0.004)
    t = _n(nt, "ShaderNodeBsdfTranslucent")
    _link(nt, tr, t.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.52
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, t.outputs[0], mx.inputs[2])
    # the net: a white mesh, two thirds holes (as a share, since its threads are finer than a pixel)
    net = _maprange(nt, y, net_from - 0.002, net_from + 0.002, 0.0, 1.0)
    band = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", y, net_from)), 0.016, 0.018, 1.0, 0.0)
    nb = _n(nt, "ShaderNodeBsdfDiffuse")
    nb.inputs["Color"].default_value = (0.52, 0.56, 0.52, 1.0)
    cl = _n(nt, "ShaderNodeBsdfTransparent")
    nm = _n(nt, "ShaderNodeMixShader")
    nm.inputs[0].default_value = 0.40
    _link(nt, cl.outputs[0], nm.inputs[1])
    _link(nt, nb.outputs[0], nm.inputs[2])
    top = _n(nt, "ShaderNodeMixShader")
    _link(nt, _math(nt, "MULTIPLY", net, _inv(nt, band)), top.inputs[0])
    _link(nt, mx.outputs[0], top.inputs[1])
    _link(nt, nm.outputs[0], top.inputs[2])
    _link(nt, top.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def shade(name="lamp shade", rgb=(1.0, 0.74, 0.44), strength=5.0):
    """A paper shade with the bulb behind it: brightest in its middle, a darker rim, a seam."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _, _, z = _xyz(nt, o)
    k = _maprange(nt, _math(nt, "ABSOLUTE", _add(nt, z, 0.012)), 0.015, 0.105, 1.0, 0.42, smooth=True)
    k = _mul(nt, k, _maprange(nt, _noise(nt, o, 28.0, 4.0, 0.6), 0.3, 0.7, 0.92, 1.05))
    b.inputs["Base Color"].default_value = (0.62, 0.52, 0.36, 1)
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    _link(nt, _math(nt, "MULTIPLY", k, strength), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"                                 # the lamp in it does the lighting
    return m


def evening(name="evening", y0=0.6, y1=3.4):
    """Outside: a deep blue sky an hour after sunset, a last pale band low down, the black shapes of trees and one far roof,
    three far windows out of focus."""
    m = bpy.data.materials.new("sr " + name)
    m.use_nodes = True
    M[name] = m
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    p = _world(nt)
    x, y, z = _xyz(nt, p)
    ramp = _n(nt, "ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.085, 0.165, 0.300, 1)
    e[1].position, e[1].color = 1.0, (0.012, 0.030, 0.120, 1)
    for at, c in ((0.18, (0.070, 0.150, 0.330, 1)), (0.55, (0.026, 0.066, 0.215, 1))):
        q = e.new(at)
        q.color = c
    _link(nt, _maprange(nt, z, y0 + 0.5, y1, 0.0, 1.0), ramp.inputs[0])
    trees = _add(nt, y0 + 0.62, _math(nt, "MULTIPLY", _noise(nt, _comb(nt, x, 0.0, 0.0), 0.55, 2.0, 0.5), 0.9),
                 _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, _comb(nt, x, z, 0.0), 5.5, 6.0, 0.75), 0.5), 0.75))
    dark = _maprange(nt, _math(nt, "SUBTRACT", z, trees), -0.03, 0.05, 1.0, 0.0)
    col = _mix(nt, dark, ramp.outputs[0], (0.0045, 0.010, 0.022))
    em = _n(nt, "ShaderNodeEmission")
    _link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def glass(name="glass", rough=0.0, ior=1.45, rgb=(0.96, 0.985, 0.98)):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = 1.0
    return m


def pane(name="window pane"):
    """The window's glass: mostly clear, with the room's lamp lying faintly in it."""
    m = bpy.data.materials.new("sr " + name)
    m.use_nodes = True
    M[name] = m
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.03
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    fr = _n(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.5
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, _math(nt, "MULTIPLY", fr.outputs[0], 1.6, clamp=True), mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def fleece(name="plum fleece", rgb=(0.200, 0.050, 0.122)):
    """Her hooded jacket's cotton fleece: the plum her figure wears, washed soft, pilled a little."""
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 14.0, 5.0, 0.62)
    f = _noise(nt, o, 900.0, 3.0, 0.7)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.80 for c in rgb), tuple(c * 1.18 for c in rgb))
    col = _mix(nt, _maprange(nt, f, 0.40, 0.70, 0.0, 0.5), col, tuple(c * 1.6 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _spec(b, 0.15)
    b.inputs["Sheen Weight"].default_value = 0.45
    b.inputs["Sheen Tint"].default_value = (*(0.45 + 0.55 * min(1, c * 3) for c in rgb), 1)
    n0 = _bump(nt, None, _noise(nt, o, 34.0, 5.0, 0.65), 0.35, 0.004)
    _bump(nt, b, f, 0.5, 0.0007, normal=n0)
    return m


def rib(name="plum rib", rgb=(0.155, 0.038, 0.095)):
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeUVMap")
    x, _, _ = _xyz(nt, tc.outputs["UV"])
    r = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", x, 2 * math.pi / 0.0052)), -1, 1, 0, 1)
    _link(nt, _mix(nt, r, tuple(c * 0.55 for c in rgb), tuple(c * 1.15 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.35
    _bump(nt, b, r, 0.7, 0.0016)
    return m


def blanket(name="hospital blanket", rgb=(0.50, 0.455, 0.335), stripe=(0.115, 0.250, 0.260)):
    """A cellular cotton blanket, cream, one faded green-blue band near its ends (UV metres of a 1.4 x 2.0 m cloth)."""
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeUVMap")
    x, y, _ = _xyz(nt, tc.outputs["UV"])
    k = 2 * math.pi / 0.0085
    cell = _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", x, k)), _math(nt, "SINE", _math(nt, "MULTIPLY", y, k)))
    h = _maprange(nt, cell, -0.55, 0.65, 0.0, 1.0, smooth=True)
    n = _noise(nt, tc.outputs["UV"], 6.0, 5.0, 0.6)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.86 for c in rgb), tuple(c * 1.10 for c in rgb))
    end = _math(nt, "MINIMUM", y, _math(nt, "SUBTRACT", 2.0, y))
    band = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", end, 0.17)), 0.042, 0.045, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", band, 0.85), col, stripe)
    col = _mix(nt, _maprange(nt, h, 0.0, 0.5, 0.45, 0.0), col, tuple(c * 0.40 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _spec(b, 0.15)
    b.inputs["Sheen Weight"].default_value = 0.3
    n0 = _bump(nt, None, _noise(nt, tc.outputs["UV"], 24.0, 5.0, 0.62), 0.45, 0.004)
    _bump(nt, b, h, 0.8, 0.0022, normal=n0)
    return m


def build():
    wall("wall")
    lino()
    plain("ceiling", (0.40, 0.385, 0.33), 0.9, 0.2, 0.10, 1.2)
    plain("cove", (0.075, 0.060, 0.045), 0.45, 0.4, 0.2, 5.0)
    plain("rail wood", (0.180, 0.092, 0.040), 0.42, 0.45, 0.25, 9.0, wear=(0.30, 0.19, 0.10))
    plain("enamel", (0.47, 0.44, 0.345), 0.34, 0.5, 0.08, 7.0, wear=(0.155, 0.120, 0.090))
    plain("steel", (0.36, 0.37, 0.36), 0.34, 0.5, 0.16, 30.0, metal=0.85)
    plain("alu", (0.42, 0.44, 0.43), 0.42, 0.5, 0.10, 20.0, metal=0.8)
    plain("rubber", (0.022, 0.022, 0.024), 0.7, 0.3, 0.3, 30.0)
    plain("laminate", (0.330, 0.215, 0.115), 0.40, 0.45, 0.12, 5.0, wear=(0.22, 0.14, 0.08))
    plain("laminate edge", (0.120, 0.075, 0.042), 0.5, 0.4, 0.2, 9.0)
    plain("seat vinyl", (0.085, 0.140, 0.135), 0.42, 0.45, 0.2, 12.0, bump=0.3)
    plain("panel", (0.44, 0.42, 0.345), 0.42, 0.4, 0.07, 4.0)
    plain("dark", (0.010, 0.013, 0.018), 0.9, 0.2, 0.3, 5.0)
    plain("jamb", (0.060, 0.050, 0.040), 0.5, 0.4, 0.2, 5.0)
    plain("window paint", (0.50, 0.485, 0.41), 0.45, 0.45, 0.10, 8.0, wear=(0.24, 0.20, 0.15))
    plain("radiator", (0.44, 0.42, 0.35), 0.40, 0.45, 0.08, 6.0, wear=(0.26, 0.17, 0.11))
    plain("lamp base", (0.150, 0.215, 0.195), 0.38, 0.45, 0.14, 25.0, wear=(0.30, 0.29, 0.25))
    plain("cord", (0.055, 0.050, 0.045), 0.6, 0.35, 0.1, 30.0)
    cloth("sheet", (0.66, 0.655, 0.62), pitch=0.0008, var=0.05, bump=0.35, through=0.10)
    cloth("pillowcase", (0.68, 0.67, 0.63), pitch=0.0008, var=0.05, bump=0.35, through=0.06, uv=False)
    cloth("mattress", (0.170, 0.255, 0.265), pitch=0.002, var=0.1, bump=0.3, uv=False)
    cloth("blind", (0.42, 0.415, 0.36), pitch=0.0012, var=0.06, bump=0.2, through=0.35, uv=False)
    curtain()
    shade()
    evening()
    glass()
    glass("water", ior=1.333, rgb=(0.97, 0.99, 0.985))
    pane()
    fleece()
    rib()
    blanket()
    return M
